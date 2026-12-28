#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
guard_prerendered_blocks.py — 预渲染区块「还在不在」的源码级守卫

背景（2026-12-28，移动端性能攻坚）：
  scripts/prebuild_dynamic.py 把「运行时才填上的静态数据区块」在构建期
  渲染好写进 static/*.html，首绘即最终态 → CLS 归零。
  但这些内容是**生成物**：任何一个改写整页的脚本（注入器 / 生成器）都可能
  把它们冲掉，而冲掉之后站点不会报错、不会变白 —— 只是悄悄退回「等 JS
  接手才展开」，CLS 从 0.0068 涨回 0.417，**没有任何守卫会响**。
  这个守卫就是来堵这个洞的。

为什么是「源码级、不需要浏览器」：
  CLS/LCP 要真跑浏览器才量得到（见 scripts/audit_cls.py），但那个慢、且受
  网络影响、不适合当硬闸。本守卫只回答一个确定性的问题：
  「该预渲染的容器里，标记内容还在吗？」—— 纯字符串检查，毫秒级、
  任何环境都能跑，结果永远可复现。

判定口径：
  对 prebuild_dynamic.MANIFEST 里每个目标：
    · 普通模式：容器自身的 inner 区域必须含 marker；
    · insert_into 模式：宿主容器的 inner 区域必须含 marker。
  marker 缺失 = 预渲染被冲掉了 = FAIL。

退出码：0 = 全绿；1 = 有区块被冲掉。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prebuild_collapse as pc  # noqa: E402
import prebuild_dynamic as pd  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(ROOT, "static")


def inner_of(root, src, sel):
    """取容器 inner 区域（标签之间的内容）；找不到返回 None。"""
    node = root.query(sel)
    if node is None or node.close_start is None:
        return None
    return src[node.end:node.close_start]


def main():
    print("预渲染区块留存检查（源码级 · 无浏览器）")
    fail = 0
    checked = 0
    for page, cfg in pd.MANIFEST.items():
        path = os.path.join(STATIC, page)
        if not os.path.isfile(path):
            print("  ✗ %-22s 文件不存在：%s" % (page, path))
            fail += 1
            continue
        src = open(path, encoding="utf-8").read()
        root = pc.parse_html(src)
        for t in cfg["targets"]:
            checked += 1
            marker = t.get("marker")
            if not marker:
                continue
            # insert_into 模式：标记落在宿主容器里；普通模式：落在容器自己里
            sel = t["insert_into"] if t.get("insert_into") else t["selector"]
            region = inner_of(root, src, sel)
            if region is None:
                print("  ✗ %-22s %-14s 找不到容器 %s"
                      % (page, t["selector"], sel))
                fail += 1
                continue
            if marker in region:
                print("  ✓ %-22s %-14s 预渲染内容在位（%s）"
                      % (page, t["selector"], marker))
            else:
                print("  ✗ %-22s %-14s 预渲染内容丢失（缺 %r）——"
                      "多半被某个改写整页的脚本冲掉了"
                      % (page, t["selector"], marker))
                fail += 1
    print("─" * 72)
    if fail:
        print("✗ FAIL：%d / %d 个预渲染区块被冲掉。" % (fail, checked))
        print("  修复：python3 scripts/prebuild_dynamic.py")
        return 1
    print("✓ PASS：%d 个预渲染区块全部在位。" % checked)
    return 0


if __name__ == "__main__":
    sys.exit(main())
