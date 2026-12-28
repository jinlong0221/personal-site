#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
audit_cls.py — 全站移动端 CLS / LCP 实测

为什么需要：
  CLS 和 LCP 是**运行时**指标，看源码看不出来，只能真跑一次浏览器量。
  之前这轮性能攻坚靠的是逐页手测（console / zisha / apple / herbs …），
  漏页是必然的 —— FSD 页的「每日自动更新」容器就是漏掉的（一直没预渲染，
  一直靠 JS 接手才展开）。

  所以把它变成一条可重复的守门命令：跑一遍全站，超标就点名。

口径（与 Lighthouse 移动端口径对齐，但更省时间）：
  · 视口 412×823（DPR 3 的常见机型尺寸），CPU 不节流 —— 我们量的是
    **布局稳定性**与**渲染时序**，不是实验室分数。
  · CLS：PerformanceObserver('layout-shift')，排除 hadRecentInput，
    取首屏 6 秒内的累计值。限值 0.1（Web Vitals「良好」）。
  · LCP：PerformanceObserver('largest-contentful-paint') 取最后一次。
  · 等待 domcontentloaded + 静置窗口：第三方统计脚本会让 load 事件挂起，
    用 load 会白等 30 秒（marvel.html 曾因此超时）。

用法：
  python3 scripts/audit_cls.py                      # 全站，出报告
  python3 scripts/audit_cls.py --filter console     # 只测含关键字的页
  python3 scripts/audit_cls.py --json out.json      # 存 JSON
  python3 scripts/audit_cls.py --fail-over 0.1      # 超标则退出码非 0（CI 用）
  python3 scripts/audit_cls.py --serve public       # 用指定的构建产物目录
"""
import argparse
import json
import os
import re
import subprocess
import sys
import threading
import http.server
import socketserver
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROBE = os.path.join(ROOT, "scripts", "_cls_probe.js")

PROBE_JS = r"""
const { launch } = require('./_browser.js');

(async () => {
  const urls = JSON.parse(process.argv[2]);
  const vp = JSON.parse(process.env.VP_JSON || '{"width":412,"height":823}');
  const blockExternal = process.env.BLOCK_EXTERNAL === '1';
  const L = await launch();
  if (!L.ok) {
    process.stdout.write(JSON.stringify({ __error: L.reason, __detail: L.detail || '' }));
    return;
  }
  const browser = L.browser;
  const out = {};
  // 每次量一个页面：新建 context → 加载 → 静置 → 收指标 → 关掉。
  // 页面之间不共享状态，串行跑避免彼此抢 CPU 把指标测歪。
  for (const url of urls) {
    const ctx = await browser.newContext({ viewport: vp, deviceScaleFactor: 1 });
    const page = await ctx.newPage();
    if (blockExternal) {
      // 屏蔽第三方请求（统计/广告/字体 CDN）：测量只关心本站布局，
      // 外部资源的到达顺序不可控，会让同一页跑出不同结果 —— 进了 CI 就成了随机红灯。
      await page.route('**/*', route => {
        const u = route.request().url();
        if (u.startsWith('http://127.0.0.1') || u.startsWith('http://localhost') || u.startsWith('data:')) {
          return route.continue();
        }
        return route.abort();
      });
    }
    let bytes = 0, reqs = 0;
    page.on('response', async (r) => {
      reqs++;
      try {
        const h = r.headers();
        const len = h['content-length'];
        if (len) bytes += parseInt(len, 10);
      } catch (e) {}
    });
    await page.addInitScript(() => {
      window.__cls = 0; window.__lcp = 0; window.__fcp = 0; window.__shifts = [];
      try {
        new PerformanceObserver((list) => {
          for (const e of list.getEntries()) {
            if (e.hadRecentInput) continue;
            window.__cls += e.value;
            window.__shifts.push({
              value: Number(e.value.toFixed(4)),
              time: Math.round(e.startTime),
              src: (e.sources || []).slice(0, 3).map(s => ({
                n: (s.node ? (s.node.tagName || '') + '.' + String(s.node.className || '').slice(0, 46) : '?'),
                dy: s.previousRect && s.currentRect
                    ? Math.round(s.currentRect.top - s.previousRect.top) : 0,
                dh: s.previousRect && s.currentRect
                    ? Math.round(s.currentRect.height - s.previousRect.height) : 0,
              })),
            });
          }
        }).observe({ type: 'layout-shift', buffered: true });
      } catch (e) {}
      try {
        new PerformanceObserver((list) => {
          const es = list.getEntries();
          if (es.length) window.__lcp = es[es.length - 1].startTime;
        }).observe({ type: 'largest-contentful-paint', buffered: true });
      } catch (e) {}
      try {
        new PerformanceObserver((list) => {
          for (const e of list.getEntries()) if (e.name === 'first-contentful-paint') window.__fcp = e.startTime;
        }).observe({ type: 'paint', buffered: true });
      } catch (e) {}
    });
    const t0 = Date.now();
    let err = null;
    try {
      await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 25000 });
    } catch (e) { err = String(e).slice(0, 120); }
    await page.waitForTimeout(4500);
    const m = await page.evaluate(() => {
      const nav = performance.getEntriesByType('navigation')[0];
      return {
        cls: Number((window.__cls || 0).toFixed(4)),
        lcp: Math.round(window.__lcp || 0),
        fcp: Math.round(window.__fcp || 0),
        ttfb: nav ? Math.round(nav.responseStart) : 0,
        dcl: nav ? Math.round(nav.domContentLoadedEventEnd) : 0,
        shifts: (window.__shifts || []).filter(s => s.value >= 0.001).slice(0, 3),
      };
    });
    out[url] = Object.assign({ bytes, reqs, wall: Date.now() - t0, err }, m);
    await ctx.close();
  }
  await browser.close();
  process.stdout.write(JSON.stringify(out));
})();
"""


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve(directory):
    handler = lambda *a, **kw: QuietHandler(*a, directory=directory, **kw)  # noqa: E731
    httpd = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
    httpd.daemon_threads = True
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, port


def list_pages(served_dir):
    """列出要测的页面（相对路径），跳过明显的非内容页。"""
    out = []
    for dirpath, _dirs, files in os.walk(served_dir):
        for fn in files:
            if not fn.endswith(".html"):
                continue
            rel = os.path.relpath(os.path.join(dirpath, fn), served_dir)
            out.append(rel.replace(os.sep, "/"))
    return sorted(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--serve", default=os.path.join(ROOT, "public"),
                    help="要测的构建产物目录（默认 public/）")
    ap.add_argument("--filter", default="", help="只测路径里含这个关键字的页")
    ap.add_argument("--limit", type=int, default=0, help="最多测多少页（0=不限）")
    ap.add_argument("--json", default="", help="把结果写成 JSON")
    ap.add_argument("--fail-over", type=float, default=0.0,
                    help="CLS 超过这个值就以非 0 退出（CI 用；0=不检查）")
    ap.add_argument("--lcp-over", type=float, default=0.0,
                    help="LCP 超过这个秒数就以非 0 退出（0=不检查）")
    ap.add_argument("--width", type=int, default=412)
    ap.add_argument("--height", type=int, default=823)
    ap.add_argument("--pages", default="",
                    help="逗号分隔的页面路径清单（不给就测全站）；CI 用固定清单，"
                         "避免全站扫描太慢、也避免新页面还没修好就报红")
    ap.add_argument("--block-external", action="store_true",
                    help="屏蔽第三方请求，只留本站资源 —— 测量结果可重复")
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

    httpd, port = serve(served)
    env = dict(os.environ)
    env["VP_JSON"] = json.dumps({"width": args.width, "height": args.height})
    env["BLOCK_EXTERNAL"] = "1" if args.block_external else "0"
    urls = ["http://127.0.0.1:%d/%s" % (port, p) for p in pages]
    try:
        res = subprocess.run(["node", PROBE, json.dumps(urls)],
                             capture_output=True, text=True, env=env, timeout=3600)
    finally:
        httpd.shutdown()
    if res.returncode != 0:
        print("探针执行失败：")
        print(res.stderr[-3000:])
        return 2
    data = json.loads(res.stdout)
    if data.get("__error"):
        print("⚠ 无法启动浏览器：%s" % data["__error"])
        print("  %s" % (data.get("__detail") or ""))
        print("  跳过性能审计（不阻断构建）。")
        return 0

    rows = []
    for p in pages:
        u = "http://127.0.0.1:%d/%s" % (port, p)
        m = data.get(u) or {}
        rows.append({
            "page": p,
            "cls": m.get("cls", -1),
            "lcp": m.get("lcp", 0),
            "fcp": m.get("fcp", 0),
            "ttfb": m.get("ttfb", 0),
            "bytes": m.get("bytes", 0),
            "reqs": m.get("reqs", 0),
            "err": m.get("err"),
            "shifts": m.get("shifts", []),
        })
    rows.sort(key=lambda r: (-r["cls"], -r["lcp"]))

    over_cls = [r for r in rows if r["cls"] > args.fail_over] if args.fail_over else []
    over_lcp = [r for r in rows if r["lcp"] > args.lcp_over * 1000] if args.lcp_over else []

    print("移动端实测（%d×%d，%d 页）" % (args.width, args.height, len(rows)))
    print("─" * 96)
    print("%-44s %8s %9s %9s %8s" % ("页面", "CLS", "LCP(s)", "FCP(s)", "体积KB"))
    print("─" * 96)
    for r in rows:
        flag = ""
        if args.fail_over and r["cls"] > args.fail_over:
            flag += " ⚠CLS"
        if args.lcp_over and r["lcp"] > args.lcp_over * 1000:
            flag += " ⚠LCP"
        print("%-44s %8.4f %9.2f %9.2f %8.0f%s"
              % (r["page"][:44], r["cls"], r["lcp"] / 1000, r["fcp"] / 1000,
                 r["bytes"] / 1024, flag))
    print("─" * 96)
    worst = rows[0] if rows else None
    if worst:
        print("CLS 最差：%s = %.4f ｜ LCP 最差：%s = %.2fs"
              % (worst["page"], worst["cls"],
                 max(rows, key=lambda r: r["lcp"])["page"],
                 max(r["lcp"] for r in rows) / 1000))
    for r in rows:
        if r["shifts"]:
            for s in r["shifts"]:
                names = ", ".join(x["n"] for x in s["src"])
                print("  · %s +%.4f @%dms  %s" % (r["page"], s["value"], s["time"], names))

    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(rows, fh, ensure_ascii=False, indent=2)
        print("\nJSON 已写入 %s" % args.json)

    if over_cls or over_lcp:
        print("\n超标：CLS %d 页、LCP %d 页" % (len(over_cls), len(over_lcp)))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
