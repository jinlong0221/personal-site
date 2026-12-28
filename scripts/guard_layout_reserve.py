#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
guard_layout_reserve.py — 异步填充容器的「布局预留」守卫

背景
----
有些页面的内容块是**运行时**由 JS 填进空容器的。比如 static/fitness-share.html：
`static/js/fitness-share.js`（defer）在运行时把 7 个星期标签和当天的动作卡片
写进 `#tabs` / `#days`，而 HTML 里这两个容器是空的。

容器为空 ⇒ 首绘时它高 0px ⇒ 脚本一跑，内容从 0 长到 3000+px，把首屏里下方的
「说明 + 版权 + 完整版入口」一次性顶出视口 ⇒ 布局位移（CLS）0.1457，超出
Web Vitals 的 0.1 限值。实测四种视口（360/412/768/1024 宽）都复现。

修法是给容器**预留高度**（`min-height`），让下方信息块从首绘起就落在折线以下 ——
视口之外的元素移动不计入布局位移，位移归零。

为什么要一个守卫
---------------
预留规则写在页内 `<style>` 里。任何一次「顺手清理 CSS / 改版式」都可能把它删掉，
而删掉之后：
  · 页面不会变白、不会报错、不会 404；
  · 只是 CLS 悄悄涨回 0.14，没有任何一个既有守卫会响。
这类「静默回退」正是这轮性能攻坚要根治的东西 —— A36（预渲染区块留存）堵的是
同一类洞的另一半：那边是预渲染被冲掉，这边是预留高度被删掉。

检查方式
--------
源码级、无浏览器、毫秒级（和 A36 同一个套路）：
  1. 从页面引用的 JS 里找出**运行时用 innerHTML 填充**的容器 id；
  2. 在页面的内联样式里找这些容器（按 id 或它身上的 class）的规则；
  3. 要求这些规则里存在 `min-height` 且值 > 0 —— 没有预留 = 没有守卫 = 会回退。

用法：python3 scripts/guard_layout_reserve.py
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# (页面 html, 页面引用的 js) —— 一页一条，以后别页出现同类问题就往这里加
TARGETS = [
    ("static/fitness-share.html", "static/js/fitness-share.js"),
]


def read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as fh:
        return fh.read()


def inline_css(html):
    """取页面里所有 <style> 块的内容。"""
    return "\n".join(m.group(1) for m in re.finditer(
        r"<style[^>]*>(.*?)</style>", html, re.S | re.I))


def css_rules(css):
    """产出 (选择器文本, 声明块)。注释先剥掉；@media 的外层会被跳过，
    内层规则照常取到 —— 本守卫只关心「有没有设 min-height」，不关心断点归属。"""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", css):
        sel = " ".join(m.group(1).split())
        if sel.startswith("@"):
            continue
        yield sel, m.group(2)


def selectors_of(sel):
    """把选择器文本拆成单个选择器（逗号分隔）。"""
    return [s.strip() for s in sel.split(",") if s.strip()]


def filled_ids(js):
    """JS 里用 innerHTML 填充的容器 id。

    只认「先 getElementById 拿引用、后面再 .innerHTML = 」这一种最常见的写法，
    认错了宁可少报也不要误报 —— 这个守卫宁可漏也不该乱响。
    """
    ids = []
    for m in re.finditer(r"getElementById\(\s*['\"]([A-Za-z0-9_-]+)['\"]\s*\)", js):
        ids.append(m.group(1))
    # 只保留确实被写过 innerHTML 的那些变量
    out = []
    for i in ids:
        var = None
        for m in re.finditer(r"var\s+(\w+)\s*=\s*document\.getElementById\(\s*['\"]%s['\"]\s*\)" % re.escape(i), js):
            var = m.group(1)
        if var is None:
            continue
        if re.search(r"\b%s\s*\.\s*innerHTML\s*=" % re.escape(var), js):
            out.append(i)
    return out


def element_meta(html, elem_id):
    """取 HTML 里 id=elem_id 的那个元素身上的 class 列表。"""
    m = re.search(r"<([a-zA-Z][\w-]*)\b[^>]*\bid\s*=\s*['\"]%s['\"][^>]*>" % re.escape(elem_id), html)
    if not m:
        return None
    tag = m.group(0)
    classes = re.search(r"\bclass\s*=\s*['\"]([^'\"]*)['\"]", tag)
    return {
        "tag": m.group(1),
        "classes": classes.group(1).split() if classes else [],
    }


def reserved_min_height(rules, elem_id, classes):
    """这个容器（或它的 class）上，有没有设 min-height。返回 (值, 来源选择器) 或 (None, None)。"""
    wanted = {"#" + elem_id} | {"." + c for c in classes}
    for sel, body in rules:
        for one in selectors_of(sel):
            if one not in wanted:
                continue
            m = re.search(r"(?<!-)min-height\s*:\s*([^;}]+)", body)
            if not m:
                continue
            raw = m.group(1).strip()
            num = re.match(r"^([0-9.]+)\s*(px|vh|dvh|svh|lvh|%)?", raw)
            if not num:
                continue
            val = float(num.group(1))
            if val <= 0:
                continue
            return raw, one
    return None, None


def main():
    problems = []
    checked = 0
    for page_rel, js_rel in TARGETS:
        page_p = os.path.join(ROOT, page_rel)
        js_p = os.path.join(ROOT, js_rel)
        for p in (page_p, js_p):
            if not os.path.exists(p):
                problems.append("文件不存在：%s" % os.path.relpath(p, ROOT))
        if problems:
            continue
        html = read(page_rel)
        js = read(js_rel)
        rules = list(css_rules(inline_css(html)))
        ids = filled_ids(js)
        if not ids:
            problems.append("%s：没在 %s 里认出 innerHTML 填充的容器 —— "
                            "守卫本身可能已失效（JS 写法变了？）" % (page_rel, js_rel))
            continue
        for elem_id in ids:
            checked += 1
            meta = element_meta(html, elem_id)
            if meta is None:
                problems.append("%s：HTML 里找不到 id=%s 的元素" % (page_rel, elem_id))
                continue
            raw, sel = reserved_min_height(rules, elem_id, meta["classes"])
            if raw is None:
                problems.append(
                    "%s：容器 #%s（运行时由 %s 用 innerHTML 填充）没有预留 min-height ——\n"
                    "        删掉预留后页面不会报错，只是 CLS 会涨回 0.1 以上（fitness-share.html 曾是 0.1457）"
                    % (page_rel, elem_id, os.path.basename(js_rel)))
            else:
                print("  ✓ %s  #%s（%s）预留高度 %s" % (page_rel, elem_id, sel, raw))

    if problems:
        print("✗ 布局预留守卫未通过：")
        for p in problems:
            print("  - %s" % p)
        return 1
    print("✓ 布局预留守卫通过（%d 个异步填充容器都有预留高度）" % checked)
    return 0


if __name__ == "__main__":
    sys.exit(main())
