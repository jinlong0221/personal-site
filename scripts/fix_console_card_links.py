#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
fix_console_card_links.py — 把品牌卡片的「链接套链接」改成合规写法

起因（2026-12-28，scripts/guard_nested_anchor.py 扫出来的）：
  static/console.html 的品牌卡片原本写成
      <a href="console-sony.html" class="card-console sony">
        …
        <div class="card-desc">PS2史上最畅销主机（1.55亿台）。<sup class="ref"><a href="#sources">1</a></sup>战神…</div>
      </a>
  HTML 规范不允许 <a> 里再套 <a>（内容模型 transparent，但不含 interactive content）。
  浏览器不报错，而是执行 adoption agency algorithm：遇到内层 <a> 就把外层 <a>
  提前闭合并**复制**一份 —— 于是卡片里的 .card-desc / .card-specs 被甩到卡片外面
  变成兄弟节点（.card-grid-console 是 grid 布局，这两个 div 变成独立的格子），
  索尼和世嘉两张卡在页面上被撕成三块。移动端截图可直接看到：
  卡片里只剩 logo + 标题 + 年份，描述与标签掉到了卡片外。

改法（业界通行的「卡片链接化」）：
  外层 <a> 改成 <div class="card-console">，在卡片内铺一个铺满的
  <a class="card-console-hit"> 覆盖层承担跳转；
  卡片内的脚注链接用 z-index 抬到覆盖层之上，仍然可点。

  整卡可点 ✓   脚注可点 ✓   DOM 合规 ✓   视觉不变 ✓

只处理品牌区那 6 张卡（含嵌套的 2 张）。cfGrid 里 66 张卡没有嵌套问题，
保持 <a> 不动 —— 少改一点是一点，那 66 张还要被搜索脚本按 .card-console 逐个操作。

用法：
  python3 scripts/fix_console_card_links.py            # 修复
  python3 scripts/fix_console_card_links.py --check    # 只体检
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prebuild_collapse as pc  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET = os.path.join(ROOT, "static", "console.html")

# 品牌区那个 grid（第一个），cfGrid 不在其中
GRID_CLASS = "card-grid-console"


def card_label(node, src):
    """取卡片标题当覆盖层的可访问名。"""
    for n in node.iter_descendants():
        if "card-title" in n.cls_set():
            t = n.text_content().strip()
            if t:
                return re.sub(r"\s+", " ", t)
    for n in node.iter_descendants():
        if "card-year" in n.cls_set():
            t = n.text_content().strip()
            if t:
                return re.sub(r"\s+", " ", t)
    return "品牌详情"


def main():
    check = "--check" in sys.argv
    src = open(TARGET, encoding="utf-8").read()

    root = pc.parse_html(src)
    # 第一个 .card-grid-console（品牌区）
    grid = None
    for n in root.iter_descendants():
        if GRID_CLASS in n.cls_set():
            grid = n
            break
    if grid is None:
        print("没找到品牌区网格容器")
        return 1

    edits = []
    count = 0
    for a in grid.iter_descendants():
        if a.tag != "a" or "card-console" not in a.cls_set():
            continue
        href = a.attr("href")
        if not href:
            continue
        label = card_label(a, src)
        tag_text = src[a.start:a.end]

        # ① 开标签：<a ...> → <div ...>（去掉 text-decoration，去掉 href）
        new_tag = re.sub(r"^<a\b", "<div", tag_text)
        new_tag = re.sub(r'\s+href="[^"]*"', "", new_tag, count=1)
        new_tag = re.sub(r'\s+style="text-decoration:none;"', "", new_tag, count=1)
        new_tag = re.sub(r'\s+style="text-decoration: none;"', "", new_tag, count=1)
        edits.append((a.start, a.end, new_tag))

        # ② 开标签之后插入覆盖层
        hit = ('<a class="card-console-hit" href="%s" aria-label="%s"></a>'
               % (href, label))
        edits.append((a.end, a.end, hit))

        # ③ 闭标签 </a> → </div>
        if a.close_start is None:
            print("  ！卡片 <a> 没有闭合标签，跳过")
            continue
        edits.append((a.close_start, a.close_end, "</div>"))
        count += 1

    if not edits:
        print("品牌区卡片已全部是合规写法，无需处理。")
        return 0

    # 从后往前应用
    for start, end, rep in sorted(edits, key=lambda e: e[0], reverse=True):
        src = src[:start] + rep + src[end:]

    if check:
        print("体检：品牌区 %d 张卡片需要改成合规写法。" % count)
        return 1
    open(TARGET, "w", encoding="utf-8").write(src)
    print("已修复品牌区 %d 张卡片（<a> 套 <a> → 卡片链接化）。" % count)
    return 0


if __name__ == "__main__":
    sys.exit(main())
