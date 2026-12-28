#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
guard_csp_hashes.py — CSP 内联脚本哈希白名单一致性守卫（退出码 1 = 失败，0 = 通过）

为什么需要这个守卫（2026-12-28 新增）：
  站点用 strict CSP（script-src 不含 'unsafe-inline'），页面里的每个可执行内联 <script>
  都必须把自身内容的 sha256 写进本页 CSP 的 script-src 白名单，否则会被浏览器静默拦截。
  现有守卫存在两个盲区，导致真实故障长期没被发现：
    1) guard_csp_hygiene.py 只检查「CSP 里还有没有 'unsafe-inline'」，不核对哈希与脚本是否对得上；
    2) verify_csp_headless.cjs 的拒绝文案正则只认旧版 Chrome 的双引号格式
       （"...directive: \"script-src"），新版 Chrome 用单引号（"directive 'script-src"），
       结果 headless 验证一直报「0 拒绝」，实际每次都漏。
  2026-12-28 的真实故障：站内搜索 / 灯箱 / 分享 / 更新日志 4 个脚本，
  因延迟加载器内联了 {{ .Site.BaseURL }}（渲染后哈希随部署域名漂移）而被全站拦截。

本守卫做什么：
  扫描 public/（Hugo 模板页的真实产物）与 static/（静态页，源即产物）下每个 HTML，
  把该页「可执行内联脚本」的 sha256 与「本页 CSP script-src 白名单」逐一比对，
  任一缺失即 FAIL 并打印缺失的哈希与脚本片段。

为什么扫产物而不扫模板源码：
  Hugo minify 会改写内联 JS 的引号（'x' → "x"），模板里的字节与产物不同，
  拿源码算哈希必然对不上（假阳性）。CSP 白名单本来就是针对产物生效的。

哈希算法说明：
  Chrome 对 inline script 计算 CSP 哈希时取 script 元素的文本内容；
  不同版本对首尾空白的处理略有差异，故 raw 与 strip 两种都算，任一命中即视为通过
  （实测绝大多数脚本两者相同，只有带缩进换行的多行脚本才有差别）。

动态脚本处理：
  内容里含 Hugo 模板变量（{{ ... }}）的脚本，渲染后才定稿，静态无法计算哈希，
  这类脚本一律跳过（并在 --verbose 下提示），它们由 verify_csp_headless.cjs 运行时兜底。

用法：
  python3 scripts/guard_csp_hashes.py            # 人类可读报告
  python3 scripts/guard_csp_hashes.py --verbose  # 额外列出跳过的动态脚本
  python3 scripts/guard_csp_hashes.py --json     # 机器可读输出
"""
import base64
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SCAN_DIRS = [
    # 1) 构建产物 public/ —— Hugo 模板页的真实上线内容。
    #    必须扫产物而非模板源码：Hugo minify 会改写内联 JS 的引号（'x' → "x"），
    #    模板里的写法与产物里的最终字节不同，哈希自然对不上（那是假阳性）。
    os.path.join(ROOT, "public"),
    # 2) static/ —— 静态页由 Hugo 原样复制（不做改写），源文件即产物。
    os.path.join(ROOT, "static"),
]
# 本地即使尚未构建 public，也可独立检查真正发布的加密外壳。
# 仅显式启用；不改变既有定时发布前的阻断范围。
if "--with-travel" in sys.argv:
    SCAN_DIRS.append(os.path.join(ROOT, "travel-dist"))
EXCLUDE = ("/public/pagefind/", "/node_modules/", "/.git/",
           "/.workbuddy/", "/.design/", "/resources/", "/outputs/", "/data/")

# 非可执行的数据块：浏览器不会执行，script-src 不管它们，不需要哈希
SKIP_TYPES = {"application/ld+json", "application/json", "text/plain", "text/template"}

# 这些 type 属于可执行脚本家族，需要哈希
EXEC_TYPES = {"", "text/javascript", "application/javascript", "module",
              "text/ecmascript", "application/ecmascript"}

SCRIPT_RE = re.compile(r"<script\b([^>]*)>(.*?)</script>", re.DOTALL | re.IGNORECASE)
# CSP meta 的属性顺序在站内不统一：既有 <meta http-equiv=... content=...>，
# 也有 <meta content=... http-equiv=...>（static 页多为后者）。
# 因此先定位整个 meta 标签，再在标签内部取 content，避免漏判。
META_TAG_RE = re.compile(r"<meta\b[^>]*Content-Security-Policy[^>]*>", re.IGNORECASE)
CONTENT_RE = re.compile(r'content\s*=\s*"([^"]*)"', re.IGNORECASE)
HASH_RE = re.compile(r"'sha256-([A-Za-z0-9+/=]+)'")


def extract_csp(text):
    """返回该页 CSP 字符串；找不到返回 None。"""
    tm = META_TAG_RE.search(text)
    if not tm:
        return None
    cm = CONTENT_RE.search(tm.group(0))
    return cm.group(1) if cm else None


def b64sha(text):
    return base64.b64encode(hashlib.sha256(text.encode("utf-8")).digest()).decode("ascii")


def collect_files():
    out = []
    for d in SCAN_DIRS:
        if not os.path.isdir(d):
            continue
        for dp, _, fns in os.walk(d):
            if any(seg in dp for seg in EXCLUDE):
                continue
            for fn in fns:
                if fn.endswith(".html"):
                    out.append(os.path.join(dp, fn))
    return sorted(out)


def script_type(attrs):
    m = re.search(r"\btype\s*=\s*[\"']?([^\"'\s>]+)", attrs, re.IGNORECASE)
    return (m.group(1).lower() if m else "")


def check_file(path):
    """返回 (missing, skipped_dynamic) 两个列表。"""
    try:
        text = open(path, encoding="utf-8").read()
    except Exception:
        return [], []

    csp = extract_csp(text)
    allowed = set()
    if csp:
        allowed = set(HASH_RE.findall(csp))
    has_csp = bool(csp)

    missing, skipped = [], []
    for attrs, content in SCRIPT_RE.findall(text):
        if re.search(r"\bsrc\s*=", attrs, re.IGNORECASE):
            continue
        st = script_type(attrs)
        if st in SKIP_TYPES:
            continue
        if st not in EXEC_TYPES:
            continue
        if not content.strip():
            continue
        if "{{" in content or "{%" in content:
            # Hugo 模板变量：渲染后才定稿，静态算不出哈希，交给 headless 验证器
            skipped.append(content.strip()[:90])
            continue
        h_raw, h_strip = b64sha(content), b64sha(content.strip())
        if h_raw in allowed or h_strip in allowed:
            continue
        missing.append({
            "hash_raw": h_raw,
            "hash_strip": h_strip,
            "sample": content.strip()[:110],
            "has_csp": has_csp,
        })
    return missing, skipped


def main():
    args = sys.argv[1:]
    verbose = "--verbose" in args or "-v" in args
    as_json = "--json" in args

    files = collect_files()
    total_missing = []
    total_skipped = []
    pages_with_missing = 0

    has_public = os.path.isdir(os.path.join(ROOT, "public"))
    if not has_public and not as_json:
        print("提示：public/ 不存在，本次只扫描 static/（Hugo 模板页未覆盖）。")
        print("      构建产物后再跑一次可覆盖模板页：hugo --gc --minify -d public")

    for f in files:
        missing, skipped = check_file(f)
        rel = os.path.relpath(f, ROOT)
        if missing:
            pages_with_missing += 1
            total_missing.append((rel, missing))
        total_skipped.append((rel, skipped))

    if as_json:
        print(json.dumps({
            "scanned_files": len(files),
            "pages_with_missing": pages_with_missing,
            "missing_total": sum(len(m) for _, m in total_missing),
            "details": [
                {"page": p, "missing": m} for p, m in total_missing
            ],
        }, ensure_ascii=False, indent=2))
        return 1 if total_missing else 0

    print(f"扫描文件: {len(files)}（layouts/ + static/）")
    if verbose:
        dyn = [(p, s) for p, sk in total_skipped for s in sk]
        if dyn:
            print(f"\n跳过含 Hugo 模板变量的动态内联脚本 {len(dyn)} 处（由 verify_csp_headless.cjs 运行时兜底）：")
            for p, s in dyn[:10]:
                print(f"  · {p}: {s[:80]}")

    if not total_missing:
        print("\n✓ PASS：所有页面的可执行内联脚本哈希均已在本页 CSP 白名单中。")
        return 0

    print(f"\n✗ FAIL：{pages_with_missing} 个页面存在未登记哈希的内联脚本，"
          f"合计 {sum(len(m) for _, m in total_missing)} 处 —— 这些脚本会被 strict CSP 静默拦截：\n")
    for rel, missing in total_missing[:40]:
        print(f"  {rel}")
        for m in missing:
            print(f"    · sha256-{m['hash_strip']}")
            print(f"      {m['sample'][:100]}")
    if len(total_missing) > 40:
        print(f"\n  ...（另有 {len(total_missing) - 40} 个页面未列出）")
    print("\n修复方式：")
    print("  1) 先构建最新产物：hugo --gc --minify -d public")
    print("  2) 再同步白名单：python3 scripts/compute_csp_hashes.py --inject")
    print("  3) 重新构建并复验：hugo --gc --minify -d public && python3 scripts/verify_csp_headless.cjs")
    print("  若某脚本内嵌了 {{ .Site.BaseURL }} 等模板变量（哈希随域名漂移，永远对不上），")
    print("  应改为同源外部 <script src=...>（走 CSP 的 'self'），而非往白名单里补哈希。")
    return 1


if __name__ == "__main__":
    sys.exit(main())
