#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_news_prebuild.py — 用真实浏览器核对「每日自动更新」区块的预渲染

为什么需要：
  prebuild_news.py 把新闻区块在构建期渲染好写进 HTML，浏览器里的
  auto_news_loader.js 随后 fetch 回同一份 JSON 比对 updated：
  一样就**一个字节都不动**（避免二次渲染造成位移），不一样才替换。

  这套机制有两处容易错位的地方：
    ① 预渲染用的 HTML 与运行时 renderNews() 产出的不是同一份 → JS 一接手
       就重渲染，高度变了，位移照旧（消融实验里 console.html 的 0.242 CLS
       就是这么来的）；
    ② 预埋的 updated 与 JSON 的 updated 对不上 → 早退失效，JS 每次都重渲染；
    ③ 顺带被 JS 改写的字段（#lastNewsUpdate、#cnStatusDate）在预渲染里漏了
       → 页面停在写死的旧日期（fsd.html 的 cnStatusDate 就停在 2026-12-20，
       而 JSON 已是 2026-12-28）。

  所以这里不用 Python 自己复述结论，而是让**真实浏览器**跑一遍脚本，
  再把「DOM 最终状态」与「源文件里预渲染的值」逐字段比对。

判定「运行时没有接手重渲染」的关键信号：
  applyNews() 一定会写 wrapper.style.display = 'grid'；
  早退（updated 相同）则这个内联 display 压根不会出现。
  所以「容器有没有 inline display:grid」就是「运行时有没有重渲染」的判据。

用法：
  python3 scripts/verify_news_prebuild.py            # 全量核对
  python3 scripts/verify_news_prebuild.py --json     # 输出 JSON 供 CI 用
"""
import json
import os
import re
import subprocess
import sys
import threading
import http.server
import socketserver

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(ROOT, "static")
PROBE = os.path.join(ROOT, "scripts", "_news_probe.js")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PW = "/Users/chenjinlong/.npm/_npx/e41f203b7505f1fb/node_modules/playwright"

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prebuild_news import load_manifest, rel_day  # noqa: E402

PROBE_JS = r"""
const { chromium } = require(process.env.PW_PATH);

(async () => {
  const browser = await chromium.launch({
    executablePath: process.env.CHROME_PATH,
    args: ['--no-sandbox', '--disable-gpu'],
  });
  const out = {};
  for (const url of process.argv.slice(2)) {
    const ctx = await browser.newContext({ viewport: { width: 412, height: 823 } });
    const page = await ctx.newPage();
    // ① 记录网络请求 —— 用 Playwright 的 request 事件，不用 window.fetch 包装：
    //    包装会被页面跳转重置（init 脚本重跑 → 数组清空），实测偶发丢记录。
    const reqs = [];
    page.on('request', r => reqs.push(r.url()));
    // ② 盯住 #autoNewsBody 有没有被改写 —— 这是「运行时有没有接手重渲染」
    //    最直接的判据：renderNews() 走的是 container.innerHTML = html，
    //    一定会留下 childList 变更记录。
    await page.addInitScript(() => {
      window.__newsMutations = 0;
      const mo = new MutationObserver((list) => {
        for (const m of list) {
          const t = m.target;
          if (t && t.id === 'autoNewsBody') { window.__newsMutations++; continue; }
          if (t && t.closest && t.closest('#autoNewsBody')) window.__newsMutations++;
        }
      });
      mo.observe(document.documentElement, { childList: true, subtree: true });
    });
    await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 25000 })
             .catch(() => {});
    // 等到运行时真的把新闻 JSON 取回来为止（最多 10 秒）。
    // 固定 sleep 不可靠：本地 HTTP 服务器同时要服务十几个资源，
    // 慢一点就会错过 fetch 的发生（实测因此偶发误报）。
    const jname = url.split('/').pop().replace('.html', '');
    const deadline = Date.now() + 10000;
    while (Date.now() < deadline) {
      if (reqs.some(q => q.includes(jname + '-news.json'))) break;
      await page.waitForTimeout(150);
    }
    await page.waitForTimeout(600);
    out[url] = await page.evaluate(() => {
      const w = document.getElementById('hc-auto-news');
      const body = document.getElementById('autoNewsBody');
      const cnt = document.getElementById('autoNewsCount');
      const upd = document.getElementById('lastNewsUpdate');
      const cn  = document.getElementById('cnStatusDate');
      const hdr = w ? w.querySelector('.home-collapsible-header') : null;
      return {
        hasWrapper: !!w,
        wrapperClass: w ? w.className : null,
        wrapperInlineStyle: w ? (w.getAttribute('style') || '') : null,
        dataUpdated: w ? w.getAttribute('data-updated') : null,
        // 内联 display 被 JS 写过 → 说明 applyNews 跑过（运行时接手了）
        inlineDisplayGrid: w ? /display\s*:\s*grid/i.test(w.getAttribute('style') || '') : false,
        // #autoNewsBody 的子树被改写过几次 —— 0 才说明 JS 没碰过内容
        newsMutations: window.__newsMutations || 0,
        ariaExpanded: hdr ? hdr.getAttribute('aria-expanded') : null,
        bodyHtml: body ? body.innerHTML : null,
        itemCount: body ? body.querySelectorAll('.news-item').length : -1,
        countText: cnt ? cnt.textContent.trim() : null,
        updText: upd ? upd.textContent.trim() : null,
        updTitle: upd ? upd.getAttribute('title') : null,
        cnText: cn ? cn.textContent.trim() : null,
        visible: w ? (getComputedStyle(w).display !== 'none') : false,
        bodyHeight: body ? Math.round(body.getBoundingClientRect().height) : -1,
      };
    });
    out[url].requests = reqs;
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
    # 必须用**多线程**服务器：单线程的 TCPServer 一次只处理一个请求，
    # 浏览器要同时取十几个资源（CSS/JS/JSON），排队慢了就等不到新闻 JSON，
    # 核对会偶发误报「运行时没有取 xxx-news.json」。
    handler = lambda *a, **kw: QuietHandler(*a, directory=directory, **kw)  # noqa: E731
    httpd = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
    httpd.daemon_threads = True
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port


def main():
    as_json = "--json" in sys.argv
    pages = load_manifest()

    # 每次都重写探针：Python 里的 PROBE_JS 才是唯一事实来源，
    # 留着一个上次跑剩的 .js 文件在磁盘上，改了探针却不生效，最容易误判。
    with open(PROBE, "w", encoding="utf-8") as fh:
        fh.write(PROBE_JS)
    env = dict(os.environ)
    env["PW_PATH"] = PW
    env["CHROME_PATH"] = CHROME

    httpd, port = serve(STATIC)
    try:
        urls = ["http://127.0.0.1:%d/%s" % (port, meta["html"]) for meta in pages.values()]
        res = subprocess.run(["node", PROBE] + urls, capture_output=True,
                             text=True, env=env, timeout=420)
    finally:
        httpd.shutdown()

    if res.returncode != 0:
        print("探针执行失败：")
        print(res.stderr[-3000:])
        return 2
    try:
        browser_data = json.loads(res.stdout)
    except Exception as e:
        print("探针输出解析失败：%s\n%s" % (e, res.stdout[:800]))
        return 2

    problems = []
    notes = []
    total = 0
    for page, meta in pages.items():
        total += 1
        url = "http://127.0.0.1:%d/%s" % (port, meta["html"])
        d = browser_data.get(url)
        if not d:
            problems.append("%s: 浏览器没拿到页面数据" % page)
            continue
        jf = os.path.join(STATIC, meta["json"])
        if not os.path.isfile(jf):
            problems.append("%s: 缺少数据文件 %s" % (page, meta["json"]))
            continue
        data = json.load(open(jf, encoding="utf-8"))
        updated = data.get("updated", "")
        n = len(data.get("news") or [])

        if not d["hasWrapper"]:
            problems.append("%s: 页面里没有 #hc-auto-news 容器" % page)
            continue
        if d["dataUpdated"] != updated:
            problems.append("%s: 容器 data-updated=%r，JSON updated=%r"
                            % (page, d["dataUpdated"], updated))
        if "open" not in (d["wrapperClass"] or "").split():
            problems.append("%s: 容器没有 open 类（首绘仍是折叠态 → 0.4s 动画位移）"
                            % page)
        if not d["visible"]:
            problems.append("%s: 容器在浏览器里不可见" % page)
        if d["inlineDisplayGrid"]:
            problems.append("%s: 运行时仍接手重渲染了（inline display:grid）—— "
                            "updated 比对没生效或预渲染与 renderNews 不一致" % page)
        if d["newsMutations"] > 0:
            problems.append("%s: #autoNewsBody 被改写了 %d 次（预渲染的内容被 JS 换掉了）"
                            % (page, d["newsMutations"]))
        if d["itemCount"] != n:
            problems.append("%s: DOM 里 %d 条，JSON 里 %d 条"
                            % (page, d["itemCount"], n))
        if d["countText"] != "%d条" % n:
            problems.append("%s: 条数徽标是 %r，应为 %r"
                            % (page, d["countText"], "%d条" % n))
        # 「最后更新」元素：有的页面（如 herbs）本来就没有这一行 —— 那就不检查，
        # 但记一条提示，免得「以为有、其实没有」被当成通过。
        if d["updText"] is None:
            notes.append("%s: 页面没有 #lastNewsUpdate 元素（无「最后更新」时间）" % page)
        else:
            if d["updText"] != rel_day(updated):
                problems.append("%s: 「最后更新」是 %r，应为 %r"
                                % (page, d["updText"], rel_day(updated)))
            if d["updTitle"] != "板块资讯更新日：%s" % updated:
                problems.append("%s: 「最后更新」title 是 %r" % (page, d["updTitle"]))
        # FSD 页特有：状态卡日期
        if d["cnText"] is not None and d["cnText"] != "状态更新：%s" % updated:
            problems.append("%s: 状态卡日期是 %r，应为 %r"
                            % (page, d["cnText"], "状态更新：%s" % updated))
        if not d["bodyHtml"]:
            problems.append("%s: 新闻正文是空的" % page)
        if d["bodyHeight"] <= 0:
            problems.append("%s: 新闻正文高度为 %d（容器被压扁）"
                            % (page, d["bodyHeight"]))
        # 运行时确实取回了这份 JSON（别让 fetch 失败悄悄通过）。
        # 页面里的 fetch 是**相对路径**（相对当前页所在目录），所以子目录页
        # （/tesla/fsd.html）请求的是 fsd-news.json 而不是 tesla/fsd-news.json，
        # 这里按文件名匹配。
        jname = os.path.basename(meta["json"])
        if not any(jname in q for q in d.get("requests") or []):
            problems.append("%s: 运行时没有取 %s（早退无从谈起，页面是静态快照）"
                            % (page, meta["json"]))

    result = {"pages": total, "problems": problems, "notes": notes}
    if as_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("新闻预渲染一致性核对：%d 个页面" % total)
        if notes:
            print("提示：")
            for n in notes:
                print("  · " + n)
        if problems:
            print("\n发现 %d 处问题：" % len(problems))
            for p in problems[:40]:
                print("  ✗ " + p)
            if len(problems) > 40:
                print("  … 另有 %d 处" % (len(problems) - 40))
        else:
            print("预渲染状态与运行时行为全部一致 ✓（容器初始展开、JS 不再接手重渲染）")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
