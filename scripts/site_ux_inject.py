#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
site_ux_inject.py — 全站体验层幂等注入器（2026-12-15）

把 site-ux.css / site-ux.js 注入所有 static/*.html，并补齐：
  1. 缺面包屑的正文页（首页 / 跳转壳 / App 独立法律页 / 加密旅行页豁免）
  2. 页脚「最后更新：YYYY-MM-DD · 查看更新日志」入口（不覆盖已有 .update-time）
  3. 图片 width/height + loading + decoding + 首屏 fetchpriority（只读真实图片尺寸）

设计原则：
  - 不改核心文案 / 数据 / 链接；只加体验性结构与属性。
  - 幂等：重复运行不产生重复行；CI 可在所有生成器之后重跑一遍。
  - 回滚：删掉两行资源引用 + 新增的 footer-updated 行即可，原始页面不受损。

用法：
  python3 scripts/site_ux_inject.py            # 写回
  python3 scripts/site_ux_inject.py --check    # 只报告会改哪些文件
"""
import argparse
import datetime
import os
import re
import subprocess
import sys

from pathlib import Path

try:
    from PIL import Image
except Exception:  # pragma: no cover - CI 已有 Pillow（guard_images.py 依赖）
    Image = None

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "static"
from v_param import version_for

# 版本号只用于生成 URL，不用于判断某个资源是否已挂载。
DESIGN_REF = 'css/design-system.css?v=' + version_for('static/css/design-system.css')
CSS_REF = 'css/site-ux.css?v=' + version_for('static/css/site-ux.css')
JS_REF = 'js/site-ux.js?v=' + version_for('static/js/site-ux.js')
CSS_TAG = '<link href="{p}{css}" rel="stylesheet">'
JS_TAG = '<script src="{p}{js}" defer></script>'

SKIP_FILES = {
    "404.html", "offline.html", "travel.html",
    "privacy.html", "shesi-landing.html", "shesi-privacy.html",
}
SKIP_PREFIX = ("shesi-",)

IMG_RE = re.compile(r"<img\b[^>]*>", re.I)
from sync_preload_refs import Tags, STAMP


def clean_managed(text, rel):
    # 只匹配生成器管理的标签，保留最后一个样式声明所在的层叠顺序。
    # 不碰条件样式、预加载、注释、内联脚本、外站同名文件和任意业务查询参数。
    tags = Tags(text)
    if tags.documents > 1:
        raise ValueError('多个 HTML 根节点，拒绝写回 ' + rel)
    edits = []
    seen = set()
    for start, raw, kind, url, preload, attrs in reversed(tags.refs):
        if preload:
            continue
        path = re.sub(r'^(?:/|(?:\.\.?/)*)', '', STAMP.sub('', url))
        if url.startswith('//'):
            continue
        end = start + len(raw)
        if kind == 'style' and path in ('css/design-system.css', 'css/site-ux.css', 'css/style.css'):
            if set(attrs) != {'href', 'rel'} or attrs['rel'].lower() != 'stylesheet':
                continue
            if path == 'css/style.css' and path not in seen:
                seen.add(path)
                continue
        elif kind == 'script' and path in ('js/site-ux.js', 'js/pwa-register.js', 'js/bookmark.js'):
            if set(attrs) != {'src', 'defer'} or not text.startswith('</script>', end):
                continue
            end += len('</script>')
            if path != 'js/site-ux.js' and path not in seen:
                seen.add(path)
                continue
        else:
            continue
        if text.startswith('\n', end):
            end += 1
        edits.append((start, end))
    for start, end in edits:
        text = text[:start] + text[end:]
    return text
MAIN_OPEN_RE = re.compile(r"<main\b[^>]*>", re.I)
TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.I | re.S)
H1_RE = re.compile(r"<h1\b[^>]*>(.*?)</h1>", re.I | re.S)
TAG_RE = re.compile(r"\s([a-z][a-z0-9_-]*)\s*=\s*([\"'])(.*?)\2", re.I | re.S)

CAT_RULES = [
    (lambda r: r.startswith("console-") or r == "console.html", "游戏影游", "主机图鉴"),
    (lambda r: r.startswith("games/") or r == "games.html", "游戏影游", "玩过的游戏"),
    (lambda r: r.startswith("tesla/") or r == "tesla.html", "车与数码", "特斯拉"),
    (lambda r: r.startswith("pages/zisha/") or r == "zisha.html", "风物志", "紫砂艺术"),
    (lambda r: r.startswith("herbs/") or r == "herbs.html", "生活工具", "中药材"),
    (lambda r: r.startswith("bracelet/") or r == "bracelet.html", "风物志", "文玩手串"),
    (lambda r: r in ("marvel.html", "chinajoy.html", "apple.html", "global.html"), "车与数码", None),
    (lambda r: r in ("calendar.html", "clock.html", "screensaver.html", "tags.html", "bookmarks.html"), "生活工具", None),
    (lambda r: r in ("notes.html", "about.html", "methodology.html", "reading.html", "pitfalls.html", "changelog.html"), "关于我", None),
]


def rel_prefix(rel):
    # rel 是相对仓库根的路径（如 static/games/foo.html）；资源实际根目录是 static/。
    local = Path(rel)
    if local.parts and local.parts[0] == "static":
        local = Path(*local.parts[1:])
    depth = len(local.parent.parts)
    return "../" * depth


def attr(tag, name):
    m = re.search(r"\s" + re.escape(name) + r"\s*=\s*([\"'])(.*?)\1", tag, re.I | re.S)
    return m.group(2).strip() if m else None


def set_attr(tag, name, value):
    m = re.search(r"\s" + re.escape(name) + r"\s*=\s*([\"'])(.*?)\1", tag, re.I | re.S)
    new = ' %s="%s"' % (name, value)
    if m:
        return tag[:m.start()] + new + tag[m.end():]
    close = tag.rfind("/>")
    if close != -1:
        return tag[:close].rstrip() + new + " />"
    close = tag.rfind(">")
    if close == -1:
        return tag + new
    return tag[:close].rstrip() + new + tag[close:]


def git_date(rel):
    try:
        out = subprocess.run(
            ["git", "log", "-1", "--format=%cd", "--date=format:%Y-%m-%d", "--", rel],
            cwd=str(ROOT), capture_output=True, text=True, timeout=20,
        )
        if out.returncode == 0 and out.stdout.strip():
            return out.stdout.strip()
    except Exception:
        pass
    try:
        return datetime.datetime.fromtimestamp((STATIC / rel).stat().st_mtime).strftime("%Y-%m-%d")
    except Exception:
        return datetime.date.today().isoformat()


def strip_tags(s):
    return re.sub(r"<[^>]+>", "", s or "").strip()


def guess_crumb(rel, text):
    name = ""
    m = H1_RE.search(text)
    if m:
        name = strip_tags(m.group(1))
    if not name:
        m = TITLE_RE.search(text)
        if m:
            name = strip_tags(m.group(1)).split("｜")[0].split(" - ")[0]
    name = re.sub(r"\s+", " ", name).strip()[:24]
    cat = None
    for fn, c, _ in CAT_RULES:
        if fn(rel):
            cat = c
            break
    return cat or "本站", name or "当前页"


def inject_chrome(text, rel):
    original = text
    p = rel_prefix(rel)

    # 先归一化：旧版本可能写错了相对层级，这里统一重写成正确的 p。
    text = clean_managed(text, rel)
    text = re.sub(r'(<div class="breadcrumb"[^>]*>\s*<a href=")(?:\.\./)*index\.html(")',
                  lambda m: m.group(1) + p + "index.html" + m.group(2), text)
    text = re.sub(r'(<div class="footer-updated">.*?<a href=")(?:\.\./)*changelog\.html(")',
                  lambda m: m.group(1) + p + "changelog.html" + m.group(2), text)

    head_add = CSS_TAG.format(p=p, css=DESIGN_REF) + "\n"
    head_add += CSS_TAG.format(p=p, css=CSS_REF) + "\n"
    js = JS_TAG.format(p=p, js=JS_REF)
    idx = text.rfind("</head>")
    if idx != -1:
        text = text[:idx] + head_add + text[idx:]
    idx = text.rfind("</body>")
    if idx == -1:
        idx = text.rfind("</html>")
    if idx != -1:
        text = text[:idx] + js + "\n" + text[idx:]

    if 'class="footer-updated"' not in text:
        line = ('<div class="footer-updated">最后更新：%s · '
                '<a href="%schangelog.html">查看更新日志</a></div>' % (git_date(rel), p))
        idx = text.rfind("</footer>")
        if idx != -1:
            text = text[:idx] + line + "\n" + text[idx:]

    if 'class="breadcrumb"' not in text and 'id="breadcrumb"' not in text:
        cat, name = guess_crumb(rel, text)
        if not re.search(r"已合并|暂时下线", name):
            crumb = ('<div class="breadcrumb" id="breadcrumb" role="navigation" aria-label="面包屑导航">'
                     '<a href="%sindex.html">首页</a><span class="sep">›</span>'
                     '<span class="crumb-cat">%s</span><span class="sep">›</span>'
                     '<span class="current">%s</span></div>' % (p, cat, name))
            m = MAIN_OPEN_RE.search(text)
            if m:
                text = text[:m.end()] + "\n" + crumb + text[m.end():]

    return text, text != original


def inject_images(text, path):
    matches = list(IMG_RE.finditer(text))
    if not matches:
        return text, False

    # 先按出现顺序解析前 6 张本地图，挑面积最大的一张作为首屏主视觉。
    local_dims = {}
    for idx, m in enumerate(matches[:6]):
        t = m.group(0)
        src = attr(t, "src")
        if not src or src.startswith(("http://", "https://", "data:", "//")):
            continue
        img_path = STATIC / src.lstrip("/") if src.startswith("/") else (path.parent / src).resolve()
        local_dims[idx] = img_path

    hero_idx = -1
    hero_area = 0
    for idx, ip in local_dims.items():
        if not ip.exists() or Image is None:
            continue
        try:
            with Image.open(ip) as im:
                w, h = im.size
        except Exception:
            continue
        if w * h > hero_area:
            hero_area = w * h
            hero_idx = idx
    if hero_area < 40000:
        hero_idx = next(iter(local_dims), -1)

    changed = [False]
    counter = [0]

    def repl(m):
        idx = counter[0]
        counter[0] += 1
        old = m.group(0)
        nt = old
        src = attr(old, "src")

        dims = local_dims.get(idx)
        if dims is None and src and not src.startswith(("http://", "https://", "data:", "//")):
            dims = STATIC / src.lstrip("/") if src.startswith("/") else (path.parent / src).resolve()
        if (not attr(nt, "width") or not attr(nt, "height")) and dims and dims.exists() and Image is not None:
            try:
                with Image.open(dims) as im:
                    w, h = im.size
                nt = set_attr(set_attr(nt, "width", str(w)), "height", str(h))
            except Exception:
                pass

        if idx == hero_idx:
            nt = set_attr(set_attr(nt, "loading", "eager"), "fetchpriority", "high")
        elif not attr(nt, "loading"):
            nt = set_attr(nt, "loading", "lazy")
        if not attr(nt, "decoding"):
            nt = set_attr(nt, "decoding", "async")

        if nt != old:
            changed[0] = True
        return nt

    text = IMG_RE.sub(repl, text)
    return text, changed[0]


def should_skip(rel):
    base = os.path.basename(rel)
    return base in SKIP_FILES or base.startswith(SKIP_PREFIX)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="只报告，不写回")
    args = ap.parse_args()

    files = sorted(STATIC.rglob("*.html"))
    changed = []
    for path in files:
        rel = path.relative_to(ROOT).as_posix()
        srel = path.relative_to(STATIC).as_posix()
        if should_skip(srel):
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        before = text
        text, c1 = inject_chrome(text, rel)
        text, c2 = inject_images(text, path)
        if c1 or c2:
            changed.append(srel)
            if not args.check:
                path.write_text(text, encoding="utf-8")

    mode = "would change" if args.check else "updated"
    print("[site_ux_inject] %s %d files" % (mode, len(changed)))
    for f in changed[:40]:
        print("  - " + f)
    if len(changed) > 40:
        print("  ... and %d more" % (len(changed) - 40))
    return 0


if __name__ == "__main__":
    sys.exit(main())
