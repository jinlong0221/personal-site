#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
prebuild_dynamic.py — 构建期把「运行时才填上的静态数据区块」预渲染进 HTML

背景（2026-12-28，移动端性能攻坚·第二轮）：
  全站 CLS 实测（scripts/audit_cls.py）抓出 4 页超过 0.1 限值，其中
  3 页的根因是同一类：**容器在 HTML 里是空的（只有一句「加载中…」），
  内容要等 JS 取到数据才注入**。注入那一刻容器从 0 高度长到内容全高，
  下方内容被顶得上下抖。

    status-history.html  0.4066  ← XHR 取 status-history.json 后填 #historyList
    global.html          0.4394  ← 内联脚本用硬编码数组填 #glFeed
    ev-charge.html       0.2663  ← 地图就绪时整块 38vh 的地图栏凭空出现（已单独修）

  上一轮的新闻区块（scripts/prebuild_news.py）也是这个问题，用「构建期渲染好写进页面」
  解决，容器首绘即最终态 → 位移归零。

这个脚本做的是同一件事，但**不复刻任何渲染逻辑**：
  用**真实浏览器**把页面跑起来，等容器被填满，把浏览器里的 innerHTML 原样取回来，
  写回源 HTML。运行时那套 JS 照跑不误 —— 它重新渲染出来的 HTML 与预埋的**逐字节一致**
  （同一个浏览器、同一份数据、同一段代码），所以 DOM 虽然被换了一遍，**布局一动不动**，
  自然没有位移。

  为什么这样最稳：
    · 不另写一套 Markdown / 模板规则（写一遍就多一处会走样的地方）；
    · 不改页面自己的 JS（运行时行为一字不改，交互、筛选、兜底全照旧）；
    · 预埋内容与运行时产出天然一致 —— 因为它就是运行时产出。

用法：
  python3 scripts/prebuild_dynamic.py           # 预渲染（写入 static 页）
  python3 scripts/prebuild_dynamic.py --check   # 只体检（与源不一致就退出码 1）
"""
import argparse
import json
import os
import subprocess
import sys
import threading
import http.server
import socketserver

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prebuild_collapse as pc  # noqa: E402  （复用它的轻量 DOM 解析器）

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(ROOT, "static")
PROBE = os.path.join(ROOT, "scripts", "_dynamic_probe.js")

# 页面 → 待预渲染的容器（一个页面可以有多个目标）。
#   selector：容器选择器（要取 innerHTML 的那个元素）
#   ready   ：判定「填好了」的表达式，在浏览器里对容器求值，返回 true 才算填好
#   marker  ：填好后容器里必须出现的类名/文本片段（防止抓到半成品）
#
# 为什么 global.html 只挑三个小容器、**不预渲染 #glFeed**：
#   global.json 有 217 条，渲染成 HTML 是 255KB（gzip 后 157KB），
#   而这个 JSON 运行时**本来就要下载**（筛选功能要用），预渲染等于把
#   下载量翻倍 —— 与本轮「移动端性能攻坚」的目标背道而驰。
#   实测（scripts/audit_cls.py）该页 CLS 0.4168 的**唯一**成因是
#   `#glPeople` 首绘为空（0 高度），运行时填入 2 张人物卡后长到 321px，
#   把下面的 #glFeed 整体顶下 321px，.page-meta / .lx-related / #glNote
#   被挤出视口。把 #glPeople / #glFilter / #glNote 这三个小容器预渲染好，
#   首屏布局就定住了；feed 自己往下长不推动任何视口内元素。
MANIFEST = {
    "status-history.html": {
        "targets": [
            {
                "selector": "#historyList",
                "ready": "h=>h && h.children.length>0 && !h.querySelector('.empty-history')",
                "marker": "history-item",
            },
        ],
    },
    "global.html": {
        "targets": [
            {
                "selector": "#glPeople",
                "ready": "h=>h && h.querySelectorAll('.gl-card').length>0",
                "marker": "gl-card",
            },
            {
                # 筛选按钮的条数 + 「更新至 …」日期，都在同一次 fetch 回调里写
                "selector": "#glFilter",
                "ready": ("h=>h && h.querySelector('.gl-cnt') && h.querySelector('#glUpdated')"
                          " && h.querySelector('#glUpdated').textContent.trim().length>0"),
                "marker": "gl-cnt",
            },
            {
                "selector": "#glNote",
                "ready": "h=>h && h.textContent.trim().length>0",
                "marker": "※",
            },
            {
                # global-overview.js 会在 .page-header 末尾追加一个「数据概览」盒子，
                # 页头因此长高 35px，把首屏整体顶下去（残留 CLS 0.0178 的唯一来源）。
                # 该脚本自带守卫 `if (document.querySelector('.gl-overview')) return;`，
                # 所以这里预渲染一份，运行时就会自动跳过 —— 不会重复，也不会再顶。
                "selector": ".gl-overview",
                "capture": "outer",
                "insert_into": ".page-header",
                "ready": "h=>!!h",
                "marker": "gl-ov-sep",
            },
        ],
    },
    "ask.html": {
        "targets": [
            {
                # 分类筛选条：ask.js 取到 ask-kb.json 后把分类逐个渲染成按钮。
                # 容器首绘是空的，填充后长高，把下方的「回答说明」顶出视口。
                "selector": "#askChips",
                "ready": "h=>h && h.querySelectorAll('.ask-chip').length>0",
                "marker": "ask-chip",
            },
            {
                # 默认热门问答（6 张卡）：同样是运行时才填进来的。
                "selector": "#askResult",
                "ready": "h=>h && h.querySelectorAll('.ask-card').length>0",
                "marker": "ask-card",
            },
        ],
    },
}

PROBE_JS = r"""
const { launch } = require('./_browser.js');

(async () => {
  const spec = JSON.parse(process.argv[2]);
  const L = await launch();
  if (!L.ok) {
    process.stdout.write(JSON.stringify({ __error: L.reason, __detail: L.detail || '' }));
    return;
  }
  const browser = L.browser;
  const out = {};
  for (const [page, cfg] of Object.entries(spec)) {
    const ctx = await browser.newContext({
      viewport: { width: 412, height: 823 },
      // 站点所有时间戳都以 +08:00 为准（status-history.json 的解析也写死了
      // '+08:00'）。CI 跑在 UTC 上，若不固定时区，预渲染出的时间会比国内
      // 访客浏览器里渲染出来的差 8 小时 → 运行时重渲染不一致 → 位移回潮。
      timezoneId: 'Asia/Shanghai',
      locale: 'zh-CN',
    });
    const p = await ctx.newPage();
    await p.goto(cfg.url, { waitUntil: 'domcontentloaded', timeout: 25000 }).catch(() => {});
    const got = {};
    for (const t of cfg.targets) {
      let html = null, waited = 0;
      while (waited < 15000) {
        const r = await p.evaluate(({ sel, readySrc, capture }) => {
          const el = document.querySelector(sel);
          if (!el) return { ok: false, html: null };
          // eslint-disable-next-line no-eval
          const ready = eval(readySrc)(el);
          if (!ready) return { ok: false, html: null };
          return { ok: true, html: capture === 'outer' ? el.outerHTML : el.innerHTML };
        }, { sel: t.selector, readySrc: t.ready, capture: t.capture || 'inner' });
        if (r.ok && r.html) { html = r.html; break; }
        await p.waitForTimeout(200);
        waited += 200;
      }
      got[t.selector] = { html, waited };
    }
    out[page] = got;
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


def find_by_id(root, node_id):
    for n in root.iter_descendants():
        if n.attr("id") == node_id:
            return n
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="只体检，不写文件")
    args = ap.parse_args()

    print("预渲染运行时填充的静态数据区块（%s）"
          % ("体检" if args.check else "写入"))
    with open(PROBE, "w", encoding="utf-8") as fh:
        fh.write(PROBE_JS)

    httpd, port = serve(STATIC)
    env = dict(os.environ)
    spec = {}
    for page, cfg in MANIFEST.items():
        spec[page] = dict(cfg)
        spec[page]["url"] = "http://127.0.0.1:%d/%s" % (port, page)
    try:
        res = subprocess.run(["node", PROBE, json.dumps(spec)],
                             capture_output=True, text=True, env=env, timeout=600)
    finally:
        httpd.shutdown()
    if res.returncode != 0:
        print("探针执行失败：")
        print(res.stderr[-3000:])
        return 2
    try:
        data = json.loads(res.stdout)
    except ValueError:
        print("探针输出无法解析：", res.stdout[:500])
        return 2

    # 没有浏览器 → 优雅跳过，绝不阻断部署。
    # 站点内容已经预渲染进仓库了（提交时就在），跳过的唯一后果是
    # 「构建期没刷新」——运行时 JS 仍会渲染出正确内容，最多一次轻微位移。
    # 龙兄原话：「所有按照时间节点更新的，千万不能有网站改动，就有出错的可能。」
    # 所以这里是**降级**，不是失败。
    err = data.get("__error")
    if err:
        print("⚠ 跳过预渲染：%s" % {
            "no-playwright": "找不到 playwright 驱动（CI 里需 npm install playwright-core）",
            "no-chrome": "找不到可用的 Chrome / Chromium 可执行文件",
            "launch-failed": "浏览器启动失败：%s" % (data.get("__detail") or ""),
        }.get(err, err))
        print("  仓库里已有预渲染内容，运行时 JS 会照常渲染，不影响功能。")
        return 0

    todo = 0
    problems = []
    for page, cfg in MANIFEST.items():
        got = data.get(page) or {}
        src_path = os.path.join(STATIC, page)
        src = open(src_path, encoding="utf-8").read()
        root = pc.parse_html(src)
        for t in cfg["targets"]:
            sel = t["selector"]
            res = got.get(sel) or {}
            html = res.get("html")
            if not html:
                problems.append("%s：容器 %s 在浏览器里没等到填满（等了 %sms）"
                                % (page, sel, res.get("waited")))
                continue
            if t.get("marker") and t["marker"] not in html:
                problems.append("%s：容器 %s 内容里找不到标记 %r，可能抓到了半成品"
                                % (page, sel, t["marker"]))
                continue
            limit = t.get("max_bytes", 20000)
            if len(html) > limit:
                problems.append("%s：容器 %s 抓到 %d 字节，超过上限 %d —— "
                                "预渲染这种体量等于把运行时本来就要下载的数据再存一份，"
                                "传输量会翻倍。请换一个更小的容器做预渲染。"
                                % (page, sel, len(html), limit))
                continue

            if t.get("insert_into"):
                # 模式二：捕获一个独立元素的 outerHTML，插到指定容器末尾。
                # 用于「运行时才创建并追加的元素」（如 global-overview.js 的概览盒）。
                host = root.query(t["insert_into"])
                if host is None or host.close_start is None:
                    problems.append("%s：找不到宿主容器 %s" % (page, t["insert_into"]))
                    continue
                # 已经预渲染过（宿主里已含该元素）就跳过，保证幂等
                if html in src[host.end:host.close_start]:
                    print("  [OK]   %-22s %-14s 已在 %s 内"
                          % (page, sel, t["insert_into"]))
                    continue
                todo += 1
                if args.check:
                    print("  [TODO] %-22s %-14s 需要写入 %s"
                          % (page, sel, t["insert_into"]))
                    continue
                pos = host.close_start
                new_src = src[:pos] + html + src[pos:]
                open(src_path, "w", encoding="utf-8").write(new_src)
                src = new_src
                root = pc.parse_html(src)
                print("  [FIX]  %-22s %-14s 写入 %s（%d 字节）"
                      % (page, sel, t["insert_into"], len(html)))
                continue

            node = find_by_id(root, sel.lstrip("#"))
            if node is None:
                problems.append("%s：源文件里找不到容器 %s" % (page, sel))
                continue
            if node.close_start is None:
                problems.append("%s：容器 %s 没有闭合标签" % (page, sel))
                continue
            inner = src[node.end:node.close_start]

            if inner.strip() == html.strip():
                print("  [OK]   %-22s %-14s 已是最新" % (page, sel))
                continue
            todo += 1
            if args.check:
                print("  [TODO] %-22s %-14s 需要更新" % (page, sel))
                continue
            new_src = src[:node.end] + html + src[node.close_start:]
            open(src_path, "w", encoding="utf-8").write(new_src)
            src = new_src
            # 写入后重新解析，后续目标的偏移量才准确
            root = pc.parse_html(src)
            print("  [FIX]  %-22s %-14s 写入 %d 字节" % (page, sel, len(html)))

    if problems:
        print("\n发现 %d 处问题：" % len(problems))
        for p in problems:
            print("  ✗ " + p)
        return 1
    if args.check and todo:
        print("\n%d 个页面需要更新。" % todo)
        return 1
    print("\n已更新 %d 个页面。" % todo if todo else "\n全部已是最新。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
