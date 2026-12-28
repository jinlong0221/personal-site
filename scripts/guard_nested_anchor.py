#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
guard_nested_anchor.py — 禁止「链接套链接」（<a> 内再放 <a>）

起因（2026-12-28 移动端性能排查）：
  console.html 的品牌卡片写成
      <a href="console-sony.html" class="card-console sony">
        …
        <div class="card-desc">…<sup class="ref"><a href="#sources" rel="noopener">1</a></sup>…</div>
      </a>
  HTML 规范里 <a> 不能嵌套 <a>（内容模型 transparent，但不允许含 interactive content）。
  浏览器解析时不会报错，而是执行「adoption agency algorithm」：
  遇到内层 <a> 就把外层 <a> 提前闭合并**复制**一份，于是：
    · 卡片里的 .card-desc / .card-specs 被甩到卡片外面，变成兄弟节点 → 卡片布局走形
    · 凭空多出 2 个 class="card-console" 伪卡片 → 折叠判定数到的条目数与源码不符
    · 伪卡片不带 reveal 类，样式与真卡片不一致
  这类畸形 DOM 不会在控制台报错，只能靠规范检查发现。

本守卫扫全站静态页，报告每个「<a> 内部还含 <a>」的位置。
只检查不改：修复要按页面逐个评估（卡片链接化 vs 脚注降级），不适合脚本自动改。

用法：
  python3 scripts/guard_nested_anchor.py            # 报告
  python3 scripts/guard_nested_anchor.py --json     # JSON 输出
  python3 scripts/guard_nested_anchor.py --selftest # 自证（造正反两例）
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(ROOT, "static")

A_OPEN = re.compile(r"<a\b", re.I)
A_CLOSE = re.compile(r"</a\s*>", re.I)
# 必须同时识别开标签与闭合标签：早前只写了 [a-zA-Z] 开头，
# 结果 </a> 完全没被识别、栈只增不减，全站误报成「19679 处嵌套」。
TAG_OPEN = re.compile(r"<\s*(/?)\s*([a-zA-Z][\w:-]*)", re.I)
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input",
        "link", "meta", "param", "source", "track", "wbr"}


def scan(src):
    """逐字符扫标签流，维护 <a> 栈；栈深度 >1 即为嵌套。"""
    hits = []
    stack = []          # [ (tag, start_offset) ]
    i = 0
    n = len(src)
    while i < n:
        lt = src.find("<", i)
        if lt < 0:
            break
        # 跳过注释
        if src.startswith("<!--", lt):
            end = src.find("-->", lt)
            i = (end + 3) if end >= 0 else n
            continue
        if src.startswith("<!", lt) or src.startswith("<?", lt):
            end = src.find(">", lt)
            i = (end + 1) if end >= 0 else n
            continue
        m = TAG_OPEN.match(src, lt)
        if not m:
            i = lt + 1
            continue
        is_close = m.group(1) == "/"
        tag = m.group(2).lower()
        # 找到标签结束（注意属性值里可能有 '>'，需逐字符跳过引号）
        gt = find_tag_end(src, lt)
        if gt < 0:
            break
        self_closing = src[gt - 1] == "/" if gt > lt else False
        if not is_close and tag in ("style", "script"):
            # 样式与脚本块里的文本不是标记 —— CSS 注释里写一句「<a> 套 <a>」
            # 就会把栈顶的 <a> 顶开，后面整页全成误报。整块跳过。
            close = src.lower().find("</%s" % tag, gt)
            if close < 0:
                break
            i = close
            continue
        if is_close:
            if tag == "a" and stack:
                stack.pop()
        elif tag == "a":
            if stack:
                # 嵌套：报告最内层外层起点
                hits.append({
                    "offset": lt,
                    "line": src.count("\n", 0, lt) + 1,
                    "outer_line": src.count("\n", 0, stack[-1][1]) + 1,
                    "snippet": _snippet(src, lt),
                })
            stack.append(("a", lt))
        i = gt + 1
    return hits


def find_tag_end(src, lt):
    """从 '<' 开始找到标签的 '>'，跳过引号内的 '>'。"""
    i = lt + 1
    n = len(src)
    quote = None
    while i < n:
        ch = src[i]
        if quote:
            if ch == quote:
                quote = None
        elif ch in ('"', "'"):
            quote = ch
        elif ch == ">":
            return i
        i += 1
    return -1


def _snippet(src, off, width=90):
    seg = src[off:off + width].replace("\n", " ")
    return seg


def selftest():
    good = '<a href="/a"><span>ok</span></a>'
    bad = '<a href="/a"><div><a href="/b">x</a></div></a>'
    assert scan(good) == [], "selftest: 合法链接被误报"
    assert len(scan(bad)) == 1, "selftest: 嵌套链接漏报"
    print("selftest 通过 ✓")
    return 0


def main():
    if "--selftest" in sys.argv:
        return selftest()

    as_json = "--json" in sys.argv
    total_pages = 0
    total_hits = 0
    detail = []
    for dirpath, _dirs, files in os.walk(STATIC):
        for fn in sorted(files):
            if not fn.endswith(".html"):
                continue
            path = os.path.join(dirpath, fn)
            src = open(path, encoding="utf-8").read()
            hits = scan(src)
            if not hits:
                continue
            total_pages += 1
            total_hits += len(hits)
            rel = os.path.relpath(path, ROOT)
            detail.append({"file": rel, "hits": hits})
    result = {"pages_with_nested_anchor": total_pages,
              "nested_anchor_count": total_hits,
              "files": detail}
    if as_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    if total_hits == 0:
        print("链接嵌套检查：全站无 <a> 套 <a> ✓")
        return 0
    print("链接嵌套检查：%d 个页面存在 %d 处 <a> 套 <a>"
          % (total_pages, total_hits))
    for d in detail:
        print("  %s" % d["file"])
        for h in d["hits"]:
            print("     第 %d 行（外层第 %d 行）: %s"
                  % (h["line"], h["outer_line"], h["snippet"]))
    return 1


if __name__ == "__main__":
    sys.exit(main())
