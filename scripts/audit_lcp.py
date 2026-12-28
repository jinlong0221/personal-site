#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
audit_lcp.py — 移动端「真实网络」性能实测（LCP / FCP / TBT / CLS）

为什么要有第二个审计脚本（audit_cls.py 已经能量 CLS 了）：
  · audit_cls.py **不节流** —— 它量的是「本地服务器上的布局稳定性」，
    守 CLS 正好（快、稳、可重复）；但 LCP/TBT 是**网络与主线程**的函数，
    不节流测出来的数没有意义（本机 localhost 实测 apple.html LCP 0.2s，
    而真实用户侧是 1.2s）。
  · 这一支**节流**：Lighthouse 移动端默认档 —— Slow 4G（150ms RTT、
    下行 1.6384 Mbps）+ CPU 4× 降速。

🔴 服务器必须开 gzip（scripts/serve_gzip.py 的逻辑已内联到本脚本）：
  上一轮「apple.html LCP 2.8s 不达标」的结论就是这么来的 —— 当时量的是
  **未压缩**的本地服务器（HTML 205KB + CSS 200KB 原样传输），而线上
  GitHub Pages 本来就开 gzip/brotli。同一页面同一个节流档位：
      未压缩  LCP 2.83s  ← 上一轮的数字（失真）
      开 gzip LCP 1.18s  ← 真实用户侧
  所以这个脚本**强制**走 gzip 通道，避免再测出假数字。

🔴 第三方脚本默认屏蔽（--allow-external 可放开）：
  统计/广告脚本的到达顺序不可控，会让同一页跑出不同结果 —— 进了 CI 就是
  随机红灯。本站的字体、图片都在本地，屏蔽不影响本站布局与首屏的测量。

用法：
  python3 scripts/audit_lcp.py --serve public
  python3 scripts/audit_lcp.py --serve public --fail-lcp-over 2.5 --fail-cls-over 0.1
  python3 scripts/audit_lcp.py --pages index.html,apple.html --json out.json

退出码：0 = 全部达标（或浏览器不可用，已优雅跳过）；1 = 有页面超标；2 = 用法/环境错误
"""
import argparse
import gzip
import io
import json
import os
import subprocess
import sys
import threading
import http.server
import socketserver

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROBE = os.path.join(ROOT, "scripts", "_lcp_throttle_probe.js")

# 与 audit_cls.py 同源的探针体（节流版）。
PROBE_JS = r"""
const { launch } = require('./_browser.js');

(async () => {
  const urls = JSON.parse(process.argv[2]);
  const blockExternal = process.env.BLOCK_EXTERNAL !== '0';
  const L = await launch();
  if (!L.ok) {
    process.stdout.write(JSON.stringify({ __error: L.reason, __detail: L.detail || '' }));
    return;
  }
  const browser = L.browser;
  const out = {};
  for (const url of urls) {
    const ctx = await browser.newContext({ viewport: { width: 412, height: 823 }, deviceScaleFactor: 1.75 });
    const page = await ctx.newPage();
    const cdp = await ctx.newCDPSession(page);
    await cdp.send('Network.enable');
    // Lighthouse 移动端 Slow 4G + 4× CPU
    await cdp.send('Network.emulateNetworkConditions', {
      offline: false, latency: 150, downloadThroughput: 209715, uploadThroughput: 96000,
    });
    await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
    if (blockExternal) {
      await page.route('**/*', (route) => {
        const u = route.request().url();
        if (u.startsWith('http://127.0.0.1') || u.startsWith('http://localhost') || u.startsWith('data:')) {
          return route.continue();
        }
        return route.abort();
      });
    }
    await page.addInitScript(() => {
      window.__lcp = null; window.__cls = 0; window.__tbt = 0; window.__fcp = 0;
      try {
        new PerformanceObserver((l) => {
          const es = l.getEntries();
          if (!es.length) return;
          const e = es[es.length - 1];
          const el = e.element;
          window.__lcp = {
            t: Math.round(e.startTime), size: e.size, url: e.url || '',
            desc: el ? (el.tagName + (el.id ? '#' + el.id : '') + '.' + String(el.className || '').slice(0, 50)) : '(none)',
            anc: (() => { const a = []; let p = el; while (p && a.length < 4) {
                a.push(p.tagName + (p.id ? '#' + p.id : '') +
                  (p.className && typeof p.className === 'string'
                    ? '.' + p.className.trim().split(/\s+/).slice(0, 3).join('.') : ''));
                p = p.parentElement; } return a.join(' < '); })(),
          };
        }).observe({ type: 'largest-contentful-paint', buffered: true });
      } catch (e) {}
      try {
        new PerformanceObserver((l) => {
          for (const e of l.getEntries()) { if (!e.hadRecentInput) window.__cls += e.value; }
        }).observe({ type: 'layout-shift', buffered: true });
      } catch (e) {}
      try {
        new PerformanceObserver((l) => {
          for (const e of l.getEntries()) {
            if (e.name === 'first-contentful-paint') window.__fcp = e.startTime;
          }
        }).observe({ type: 'paint', buffered: true });
      } catch (e) {}
      try {
        new PerformanceObserver((l) => {
          for (const e of l.getEntries()) {
            if (e.startTime > 0 && e.startTime < 60000) window.__tbt += Math.max(0, e.duration - 50);
          }
        }).observe({ type: 'longtask', buffered: true });
      } catch (e) {}
    });
    let err = null;
    try {
      await page.goto(url, { waitUntil: 'load', timeout: 90000 });
    } catch (e) { err = String(e).slice(0, 140); }
    await page.waitForTimeout(5000);
    const m = await page.evaluate(() => {
      const nav = performance.getEntriesByType('navigation')[0];
      const res = performance.getEntriesByType('resource');
      let bytes = 0;
      for (const r of res) bytes += (r.transferSize || 0);
      return {
        lcp: window.__lcp, fcp: Math.round(window.__fcp || 0),
        cls: Number((window.__cls || 0).toFixed(4)), tbt: Math.round(window.__tbt || 0),
        dcl: nav ? Math.round(nav.domContentLoadedEventEnd) : 0,
        load: nav ? Math.round(nav.loadEventEnd) : 0,
        bytes,
      };
    });
    out[url] = Object.assign({ err }, m);
    await ctx.close();
  }
  await browser.close();
  process.stdout.write(JSON.stringify(out));
})();
"""

COMPRESSIBLE = {
    ".html": "text/html; charset=utf-8", ".htm": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8", ".js": "application/javascript; charset=utf-8",
    ".mjs": "application/javascript; charset=utf-8", ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml", ".xml": "application/xml; charset=utf-8",
    ".txt": "text/plain; charset=utf-8", ".webmanifest": "application/manifest+json",
}
MIME = {
    ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif",
    ".webp": "image/webp", ".avif": "image/avif", ".ico": "image/x-icon",
    ".woff": "font/woff", ".woff2": "font/woff2", ".ttf": "font/ttf",
    ".mp4": "video/mp4", ".webm": "video/webm", ".pdf": "application/pdf",
}


class GzipHandler(http.server.SimpleHTTPRequestHandler):
    """带 gzip 的静态服务器（与 scripts/serve_gzip.py 同款逻辑）。

    为什么必须内联一份而不是 import：serve_gzip.py 是给命令行用的脚本
    （__main__ 里直接起服务），没有可复用的 server 工厂。
    这里保持两边行为一致：**任何时候都不允许测出未压缩的假数字**。
    """

    root = "."

    def __init__(self, *a, **kw):
        super().__init__(*a, directory=self.root, **kw)

    def guess_type(self, path):
        ext = os.path.splitext(path)[1].lower()
        if ext in COMPRESSIBLE:
            return COMPRESSIBLE[ext]
        return MIME.get(ext, "application/octet-stream")

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def do_GET(self):
        path = self.translate_path(self.path)
        if not os.path.isfile(path):
            self.send_error(404)
            return
        ext = os.path.splitext(path)[1].lower()
        ctype = self.guess_type(path)
        with open(path, "rb") as fh:
            raw = fh.read()
        if ext in COMPRESSIBLE and len(raw) > 1024 and "gzip" in self.headers.get("Accept-Encoding", ""):
            buf = io.BytesIO()
            with gzip.GzipFile(fileobj=buf, mode="wb", compresslevel=6) as gz:
                gz.write(raw)
            data = buf.getvalue()
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Encoding", "gzip")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(data)
            return
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(raw)

    def log_message(self, *a):
        pass


class Server(socketserver.ThreadingTCPServer):
    daemon_threads = True
    allow_reuse_address = True

    def handle_error(self, request, client_address):
        """浏览器关掉连接时的 BrokenPipe 属于正常收尾，别把栈打到日志里。

        每次量完一页就 ctx.close()，正在传输的资源会被掐断 —— 不静音的话
        CI 日志里会刷出一片红字，看着像出错，其实什么都没坏。
        """
        exc = sys.exc_info()[1]
        if isinstance(exc, (BrokenPipeError, ConnectionResetError)):
            return
        super().handle_error(request, client_address)


def list_pages(served_dir):
    out = []
    for dirpath, _dirs, files in os.walk(served_dir):
        for fn in files:
            if fn.endswith(".html"):
                rel = os.path.relpath(os.path.join(dirpath, fn), served_dir)
                out.append(rel.replace(os.sep, "/"))
    return sorted(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--serve", default=os.path.join(ROOT, "public"))
    ap.add_argument("--pages", default="", help="逗号分隔页面清单；不给就量全站（很慢）")
    ap.add_argument("--filter", default="")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--json", default="")
    ap.add_argument("--fail-lcp-over", type=float, default=0.0,
                    help="LCP 超过这个秒数就非 0 退出（0=不检查）")
    ap.add_argument("--fail-cls-over", type=float, default=0.0)
    ap.add_argument("--fail-tbt-over", type=float, default=0.0, help="TBT 超过这个毫秒数就非 0 退出")
    ap.add_argument("--allow-external", action="store_true",
                    help="不屏蔽第三方脚本（默认屏蔽，理由见文件头）")
    args = ap.parse_args()

    served = os.path.abspath(args.serve)
    if not os.path.isdir(served):
        print("目录不存在：%s（先跑 hugo 构建）" % served)
        return 2

    if args.pages:
        pages = [p.strip().lstrip("/") for p in args.pages.split(",") if p.strip()]
    else:
        pages = list_pages(served)
    if args.filter:
        pages = [p for p in pages if args.filter in p]
    if args.limit:
        pages = pages[:args.limit]
    if not pages:
        print("没有匹配的页面。")
        return 2

    with open(PROBE, "w", encoding="utf-8") as fh:
        fh.write(PROBE_JS)

    GzipHandler.root = served
    srv = Server(("127.0.0.1", 0), GzipHandler)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    env = dict(os.environ)
    env["BLOCK_EXTERNAL"] = "0" if args.allow_external else "1"
    urls = ["http://127.0.0.1:%d/%s" % (port, p) for p in pages]
    try:
        res = subprocess.run(["node", PROBE, json.dumps(urls)],
                             capture_output=True, text=True, env=env,
                             cwd=os.path.join(ROOT, "scripts"), timeout=3600)
    finally:
        srv.shutdown()
    if res.returncode != 0:
        print("探针执行失败：")
        print(res.stderr[-3000:])
        return 2
    try:
        data = json.loads(res.stdout)
    except Exception:
        print("探针输出无法解析：", res.stdout[:800])
        return 2
    if data.get("__error"):
        # 优雅降级：缺浏览器是「这台机器没装」，不是代码坏了。
        # 龙兄原话「所有按照时间节点更新的，千万不能有网站改动，就有出错的可能」——
        # 任何新守卫都不能让每天的自动部署停摆。
        print("⚠ 无法启动浏览器：%s" % data["__error"])
        print("  跳过节流性能审计（不阻断构建）。")
        return 0

    rows = []
    for p in pages:
        u = "http://127.0.0.1:%d/%s" % (port, p)
        m = data.get(u) or {}
        lcp = m.get("lcp") or {}
        rows.append({
            "page": p,
            "lcp": (lcp.get("t", 0) / 1000.0) if lcp else -1,
            "lcp_desc": lcp.get("desc", ""),
            "lcp_anc": lcp.get("anc", ""),
            "fcp": (m.get("fcp", 0) / 1000.0),
            "tbt": m.get("tbt", 0),
            "cls": m.get("cls", -1),
            "dcl": m.get("dcl", 0),
            "kb": m.get("bytes", 0) / 1024.0,
            "err": m.get("err"),
        })
    rows.sort(key=lambda r: -r["lcp"])

    print("移动端节流实测（Slow 4G + 4×CPU + gzip，%d 页）" % len(rows))
    print("─" * 84)
    print("%-34s %8s %8s %8s %8s %9s" % ("页面", "LCP(s)", "FCP(s)", "TBT(ms)", "CLS", "传输KB"))
    print("─" * 84)
    for r in rows:
        flag = ""
        if args.fail_lcp_over and r["lcp"] > args.fail_lcp_over:
            flag += " ⚠LCP"
        if args.fail_cls_over and r["cls"] > args.fail_cls_over:
            flag += " ⚠CLS"
        if args.fail_tbt_over and r["tbt"] > args.fail_tbt_over:
            flag += " ⚠TBT"
        print("%-34s %8.2f %8.2f %8d %8.4f %9.0f%s"
              % (r["page"][:34], r["lcp"], r["fcp"], r["tbt"], r["cls"], r["kb"], flag))
    print("─" * 84)
    if rows:
        print("LCP 最差：%s = %.2fs ｜ 传输最重：%s = %.0fKB"
              % (rows[0]["page"], rows[0]["lcp"],
                 max(rows, key=lambda r: r["kb"])["page"],
                 max(r["kb"] for r in rows)))
        lcp_el = rows[0]
        if lcp_el["lcp_desc"]:
            print("最差页 LCP 元素：%s  （%s）" % (lcp_el["lcp_desc"], lcp_el["lcp_anc"]))

    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(rows, fh, ensure_ascii=False, indent=2)
        print("\nJSON 已写入 %s" % args.json)

    bad = []
    if args.fail_lcp_over:
        bad += [(r["page"], "LCP %.2fs > %.2fs" % (r["lcp"], args.fail_lcp_over))
                for r in rows if r["lcp"] > args.fail_lcp_over]
    if args.fail_cls_over:
        bad += [(r["page"], "CLS %.4f > %.4f" % (r["cls"], args.fail_cls_over))
                for r in rows if r["cls"] > args.fail_cls_over]
    if args.fail_tbt_over:
        bad += [(r["page"], "TBT %dms > %dms" % (r["tbt"], args.fail_tbt_over))
                for r in rows if r["tbt"] > args.fail_tbt_over]
    if bad:
        print("\n超标：")
        for p, why in bad:
            print("  ! %s  %s" % (p, why))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
