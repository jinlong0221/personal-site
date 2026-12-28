#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
repair_csp_meta.py — 修复 / 补齐页面的 CSP meta（退出码 1 = 失败，0 = 通过）

背景（2026-12-28）：
  1) static/ask.html 的 CSP meta 曾被某次自动化写入截断成
     `default-src 'self'; script-src 'self' ... 'sha256-...' [truncated]`：
     - script-src 段没有分号结尾 → style-src / img-src / font-src / connect-src /
       frame-src / object-src / base-uri / form-action / upgrade-insecure-requests
       全部丢失 → 这些类型退化为 default-src 'self'；
     - 页内联的 <style>（critical-css）本就需要 style-src 'unsafe-inline' 才能生效，
       指令丢失后整页样式受影响；script-src 末尾的 `[truncated]` 还是个无效 token。
  2) static/checkin/index.html 与 static/global.html 压根没有 CSP meta，
     与全站 strict CSP 基线不一致（这两页无任何外部资源依赖，补 CSP 是安全的）。
  3) compute_csp_hashes.py --inject 的正则要求 meta 上 Content-Security-Policy 属性
     出现在 content 之前，属性顺序相反的页面会被静默跳过注入（已在其内部修正）。

本脚本做什么：
  以 layouts/partials/head.html 的 CSP 为骨架（保留指令顺序与全部非哈希令牌），
  合并全站唯一内联脚本哈希，为指定页面补齐 / 重建 CSP meta。
  幂等：已一致则不改动。

用法：
  python3 scripts/repair_csp_meta.py                      # 修复默认页面清单
  python3 scripts/repair_csp_meta.py --check              # 只体检，不写文件
  python3 scripts/repair_csp_meta.py static/foo.html ...  # 指定页面
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from compute_csp_hashes import collect, rewrite_csp  # noqa: E402  复用官方收集逻辑

# 默认修复清单：既有损坏页 + 缺失 CSP 页
DEFAULT_PAGES = [
    "static/ask.html",
    "static/checkin/index.html",
    "static/global.html",
]

META_TAG_RE = re.compile(r"<meta\b[^>]*Content-Security-Policy[^>]*>", re.IGNORECASE)
CONTENT_RE = re.compile(r'content\s*=\s*"([^"]*)"', re.IGNORECASE)


def read_csp(path):
    try:
        t = open(path, encoding="utf-8").read()
    except Exception:
        return None, None
    tm = META_TAG_RE.search(t)
    if not tm:
        return None, t
    cm = CONTENT_RE.search(tm.group(0))
    return (cm.group(1) if cm else None), t


def skeleton_from_head():
    """从 head.html 取 CSP 骨架：按指令拆开，script-src 的哈希部分留空。"""
    csp, _ = read_csp(os.path.join(ROOT, "layouts/partials/head.html"))
    if not csp:
        raise SystemExit("无法从 layouts/partials/head.html 读取 CSP 骨架")
    parts = []
    for chunk in csp.split(";"):
        chunk = chunk.strip()
        if not chunk:
            continue
        toks = chunk.split()
        name, rest = toks[0], toks[1:]
        if name == "script-src":
            rest = [t for t in rest if not t.startswith("'sha256-")]
        parts.append((name, rest))
    return parts


def build_csp(parts, hashes):
    out = []
    for name, toks in parts:
        if name == "script-src":
            toks = toks + ["'sha256-%s'" % h for h in sorted(hashes)]
        out.append(" ".join([name] + toks))
    return "; ".join(out) + ";"


def page_extra_hashes(path):
    """该页自己用到的内联脚本哈希（正文专属，不在全站集里的也要算上）。"""
    import base64
    import hashlib
    SKIP = {"application/ld+json", "application/json", "text/plain", "text/template"}
    EXEC = {"", "text/javascript", "application/javascript", "module",
            "text/ecmascript", "application/ecmascript"}
    try:
        t = open(path, encoding="utf-8").read()
    except Exception:
        return []
    hs = []
    for attrs, content in re.findall(r"<script\b([^>]*)>(.*?)</script>", t, re.S | re.I):
        if re.search(r"\bsrc\s*=", attrs, re.I):
            continue
        m = re.search(r"\btype\s*=\s*[\"']?([^\"'\s>]+)", attrs, re.I)
        ty = (m.group(1).lower() if m else "")
        if ty in SKIP or ty not in EXEC or not content.strip():
            continue
        if "{{" in content:
            continue
        for s in (content, content.strip()):
            h = base64.b64encode(hashlib.sha256(s.encode("utf-8")).digest()).decode("ascii")
            if h not in hs:
                hs.append(h)
    return hs


def set_csp(path, csp_value):
    """把 CSP meta 写成给定值；不存在则插到 <head> 之后。"""
    t = open(path, encoding="utf-8").read()
    tm = META_TAG_RE.search(t)
    new_tag = ('<meta http-equiv="Content-Security-Policy" content="%s">' % csp_value)
    if tm:
        old_tag = tm.group(0)
        cm = CONTENT_RE.search(old_tag)
        if cm:
            new_tag = old_tag[:cm.start(1)] + csp_value + old_tag[cm.end(1):]
        t = t[:tm.start()] + new_tag + t[tm.end():]
    else:
        m = re.search(r"<head[^>]*>", t, re.I)
        if not m:
            raise SystemExit("%s 找不到 <head>，无法插入 CSP" % path)
        t = t[:m.end()] + "\n" + new_tag + t[m.end():]
    open(path, "w", encoding="utf-8").write(t)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    check_only = "--check" in sys.argv

    pages = args or DEFAULT_PAGES
    parts = skeleton_from_head()
    blocks = collect()  # 全站唯一内联脚本哈希（来自 public/ 构建产物）
    global_hashes = set(blocks.keys())

    print("全站唯一内联脚本哈希: %d" % len(global_hashes))
    changed = []
    for rel in pages:
        path = os.path.join(ROOT, rel)
        if not os.path.isfile(path):
            print("  [SKIP] %s 不存在" % rel)
            continue
        extra = page_extra_hashes(path)
        need = sorted(set(global_hashes) | set(extra))
        want = build_csp(parts, need)
        cur, _ = read_csp(path)
        if cur == want:
            print("  [OK]   %s CSP 已是目标形态" % rel)
            continue
        if check_only:
            print("  [DIFF] %s 需要更新（当前 %s → 目标 %s 指令）" %
                  (rel, "无 CSP" if not cur else "旧 CSP", len(parts)))
            changed.append(rel)
            continue
        set_csp(path, want)
        # 再跑一次官方 inject，确保 script-src 段与站内其它页完全一致（含本页哈希）
        rewrite_csp(path, ["'sha256-%s'" % h for h in need])
        print("  [FIX]  %s 已重建 CSP（%d 指令 / %d 哈希）" % (rel, len(parts), len(need)))
        changed.append(rel)

    if not changed:
        print("\n✓ 无需改动。")
        return 0
    print("\n%s %d 个页面。" % ("体检发现" if check_only else "已修复", len(changed)))
    if not check_only:
        print("下一步：hugo --gc --minify -d public  然后  python3 scripts/guard_csp_hashes.py")
    return 1 if check_only else 0


if __name__ == "__main__":
    sys.exit(main())
