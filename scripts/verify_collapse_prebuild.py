#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_collapse_prebuild.py — 用真实浏览器核对预渲染的折叠态

为什么需要：
  prebuild_collapse.py 用 Python 复刻了 auto-collapse.js 的判定规则。
  两份实现只要有一处对不上（比如选择器解析、head 定位、空板判定），
  线上就会出现「HTML 说折叠、JS 说展开」或反过来的分裂状态 ——
  表现是点击折叠键没反应、或者页面自己跳一下。

  所以这里不复用 Python 的结论，而是让**真实浏览器**按 JS 的规则独立重算一遍，
  再与源文件里预渲染的值逐字段比对。任何一项不一致都报错退出。

用法：
  python3 scripts/verify_collapse_prebuild.py            # 全量核对
  python3 scripts/verify_collapse_prebuild.py --json     # 输出 JSON 供 CI 用
"""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(ROOT, "static")
PROBE = os.path.join(ROOT, "scripts", "_collapse_probe.js")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PW = "/Users/chenjinlong/.npm/_npx/e41f203b7505f1fb/node_modules/playwright"

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prebuild_collapse as pc  # noqa: E402

# 浏览器端复刻 auto-collapse.js 的显式模式判定
PROBE_JS = r"""
const { chromium } = require(process.env.PW_PATH);
const path = require('path');

(async () => {
  const browser = await chromium.launch({
    executablePath: process.env.CHROME_PATH,
    args: ['--no-sandbox', '--disable-gpu'],
  });
  const out = {};
  for (const file of process.argv.slice(2)) {
    const page = await browser.newPage();
    const url = 'file://' + path.resolve(file);
    // 用 domcontentloaded 而不是 load：页面里有第三方统计脚本，
    // load 事件可能迟迟不触发（marvel.html 曾因此 30s 超时）。
    // auto-collapse.js 是 defer + DOMContentLoaded，domcontentloaded 后已执行。
    await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 20000 })
             .catch(() => {});
    // 等 auto-collapse.js（defer + DOMContentLoaded）跑完
    await page.waitForTimeout(400);
    out[file] = await page.evaluate(() => {
      function collect(board) {
        const bodySel = board.getAttribute('data-ac-body');
        let body = null;
        if (bodySel) {
          body = board.querySelector(bodySel);
          if (!body && board.matches(bodySel)) body = board;
        }
        if (!body) body = board;

        const itemSel = board.getAttribute('data-ac-items') || ':scope > *';
        const headSel = board.getAttribute('data-ac-head');
        let head = null;
        if (headSel) {
          head = board.querySelector(headSel);
          if (!head && board.previousElementSibling && board.previousElementSibling.matches(headSel)) {
            head = board.previousElementSibling;
          }
        }
        if (!head) head = board.firstElementChild;
        if (!head) head = board;

        const threshold = parseInt(board.getAttribute('data-ac-threshold') || '2', 10);
        const def = board.getAttribute('data-ac-default') || 'auto';
        const items = (itemSel === ':scope > *')
          ? Array.prototype.slice.call(body.children)
          : Array.prototype.slice.call(body.querySelectorAll(itemSel));
        const count = items.length;

        let collapsed;
        if (def === 'open') collapsed = false;
        else if (def === 'collapsed') collapsed = true;
        else collapsed = count > threshold;

        const skipAuto = (def === 'auto' && count <= threshold);
        const hasSummary = !!(head && head.closest && head.closest('summary'));
        const bodyEmpty = body.children.length === 0 && (body.innerText || '').trim().length === 0;
        const noHead = !head;
        return {
          count, def, threshold, collapsed, skipAuto, hasSummary, bodyEmpty, noHead,
          // JS 跑完后容器上的真实状态
          domState: board.getAttribute('data-ac-state'),
          hasToggle: !!head.querySelector('.lx-ac-toggle'),
        };
      }
      const boards = Array.prototype.slice.call(document.querySelectorAll('[data-ac]'));
      return boards.map(collect);
    });
    await page.close();
  }
  await browser.close();
  process.stdout.write(JSON.stringify(out));
})();
"""


def main():
    as_json = "--json" in sys.argv
    # 找出所有含 data-ac 的静态页
    pages = []
    for dirpath, _dirs, files in os.walk(STATIC):
        for fn in sorted(files):
            if fn.endswith(".html"):
                p = os.path.join(dirpath, fn)
                with open(p, encoding="utf-8") as fh:
                    if "data-ac" in fh.read():
                        pages.append(p)
    if not pages:
        print("没有含 data-ac 的静态页。")
        return 0

    if not os.path.exists(PROBE):
        with open(PROBE, "w", encoding="utf-8") as fh:
            fh.write(PROBE_JS)
    env = dict(os.environ)
    env["PW_PATH"] = PW
    env["CHROME_PATH"] = CHROME
    res = subprocess.run(["node", PROBE] + pages, capture_output=True,
                         text=True, env=env, timeout=300)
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
    for path in pages:
        src = open(path, encoding="utf-8").read()
        root = pc.parse_html(src)
        boards = pc.collect_explicit_boards(root)
        bdata = browser_data.get(path) or []
        if len(boards) != len(bdata):
            problems.append("%s: 容器数量不一致（源 %d / 浏览器 %d）"
                            % (os.path.basename(path), len(boards), len(bdata)))
            continue
        for i, (board, bd) in enumerate(zip(boards, bdata)):
            total += 1
            state, info = pc.decide(board)
            py_count = info.get("count", 0)
            js_count = bd["count"]
            # 预渲染写入的 state（直接读源文件属性，避免受 decide() 逻辑影响）
            rendered = board.attr("data-ac-state")
            js_state = bd["domState"]

            # 折叠结论（两边各自的守卫都算上）
            js_will_collapse = (bd["collapsed"] and not bd["skipAuto"]
                                and not bd["hasSummary"] and not bd["bodyEmpty"]
                                and not bd["noHead"])
            py_will_collapse = (state == "collapsed")

            if py_count != js_count:
                # 计数口径差异：Python 看的是**源码**，浏览器看的是**运行时 DOM**。
                # 运行时多出来的部分来自两种情况，都不改折叠结论：
                #   ① JS 运行时才填充的容器（calendar 的 #yearGrid 源码为空、运行时 12 项）
                #   ② <a> 套 <a> 造成的畸形 DOM（console 的脚注链接，浏览器会复制一份卡片）
                notes.append("%s#%d: 子项数 源码 %d / 运行时 %d"
                             % (os.path.basename(path), i, py_count, js_count))

            if py_will_collapse != js_will_collapse:
                problems.append("%s#%d: 折叠结论不一致（Python %s / JS %s，"
                                "子项 %d，def=%s）"
                                % (os.path.basename(path), i,
                                   "折叠" if py_will_collapse else "展开",
                                   "折叠" if js_will_collapse else "展开",
                                   js_count, bd["def"]))
            elif rendered != js_state:
                problems.append("%s#%d: 预渲染状态 %s / JS 实测 %s（子项 %d，def=%s）"
                                % (os.path.basename(path), i, rendered, js_state,
                                   js_count, bd["def"]))

            # JS 判定为折叠时，预渲染必须已带折叠态与折叠控件
            if js_will_collapse:
                if not bd["hasToggle"]:
                    problems.append("%s#%d: JS 会折叠，但头部没有 .lx-ac-toggle"
                                    % (os.path.basename(path), i))

    result = {"pages": len(pages), "boards": total,
              "problems": problems, "notes": notes}
    if as_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("折叠态一致性核对：%d 页 / %d 个容器" % (len(pages), total))
        if notes:
            print("口径提示（不影响折叠结论）：")
            for n in notes:
                print("  · " + n)
        if problems:
            print("\n发现 %d 处不一致：" % len(problems))
            for p in problems[:40]:
                print("  ✗ " + p)
            if len(problems) > 40:
                print("  … 另有 %d 处" % (len(problems) - 40))
        else:
            print("折叠结论与预渲染状态全部一致 ✓")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
