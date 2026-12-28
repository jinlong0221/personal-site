#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
prebuild_news.py — 构建期把「每日自动更新」区块预渲染成静态 HTML

背景（2026-12-28，移动端性能攻坚）：
  板块页（apple / bracelet / chinajoy / console / health-tea / herbs / marvel /
  tesla / zisha / tesla-fsd 共 10 页）的新闻区块原本长这样：

      <div class="home-collapsible" id="hc-auto-news" style="display:none;...">
        <div class="home-collapsible-header" ...>每日自动更新</div>
        <div class="home-collapsible-body" id="autoNewsBody"></div>
      </div>

  三个问题叠在一起：
    ① 容器内联 display:none —— 首次绘制时它根本不在文档流里；
    ② 折叠体靠 CSS 的 grid-template-rows: auto 0fr 压扁，且带
       transition: grid-template-rows .4s —— 从 0fr 走到 1fr 是**动画**；
    ③ 内容要等 auto_news_loader.js fetch 到 JSON 才由 JS 注入。

  于是「首绘之后」容器从 0 高度一路长到内容全高，这 0.4 秒里下方内容
  被顶得上下抖 —— 消融实验（拦掉 auto_news_loader.js）证实 console.html 的
  CLS 从 0.2509 掉到 0.0089，去掉的正是这一项。

修法：构建期就把内容渲染好写进页面，容器初始即展开（display:grid + .open）。
  首绘 = 最终态，JS 接手时若数据没变就一个字节都不动 → 位移归零。

  · 内容 HTML 由 scripts/render_news_html.cjs 用**站点自己的渲染函数**
    （auto_news_loader.js 里的 renderNews）产出，不另写一套 Markdown 规则，
    保证与运行时渲染逐字节一致 —— 不一致的话 JS 一渲染又把高度改了。
  · 预埋版本记在容器的 data-updated 上；JS 取回数据后比对这个日期，
    相同就不动 DOM，不同才替换（那是真实的内容更新，位移可接受）。

用法：
  python3 scripts/prebuild_news.py            # 预渲染（写入 static 页）
  python3 scripts/prebuild_news.py --check    # 只体检
"""
import datetime
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prebuild_collapse as pc  # noqa: E402  （复用它的轻量 DOM 解析器）

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(ROOT, "static")
RENDERER = os.path.join(ROOT, "scripts", "render_news_html.cjs")

# 页面清单读 scripts/news_pages.json（与 render_news_html.cjs 共用同一份）。
# 注意 html 可能是子目录路径（如 tesla/fsd.html），json 同层。
MANIFEST = os.path.join(ROOT, "scripts", "news_pages.json")
LOADER_JS = os.path.join(STATIC, "js", "auto_news_loader.js")


def load_manifest():
    with open(MANIFEST, encoding="utf-8") as f:
        data = json.load(f)
    return data["pages"]


def runtime_page_map():
    """从 static/js/auto_news_loader.js 里抠出运行时真正的 PAGE_MAP。

    那份才是浏览器读的清单 —— 预渲染清单必须与它一致，否则会出现
    「预渲染了但运行时不去取」或「运行时去取但没预渲染」的错位。
    只抠出 '键': '值' 形式的简单字面量，够用且不引入 JS 解析器。
    """
    src = open(LOADER_JS, encoding="utf-8").read()
    m = re.search(r"PAGE_MAP\s*=\s*\{(.*?)\}", src, re.DOTALL)
    if not m:
        return {}
    out = {}
    for k, v in re.findall(r"['\"]([\w-]+)['\"]\s*:\s*['\"]([^'\"]+)['\"]", m.group(1)):
        out[k] = v
    return out


def cross_check(pages):
    """预渲染清单 vs 运行时清单 —— 对不上就直接报错，别让错位悄悄上线。"""
    rt = runtime_page_map()
    if not rt:
        return "无法从 auto_news_loader.js 解析出 PAGE_MAP（跳过交叉校验）"
    problems = []
    for page, meta in pages.items():
        if page not in rt:
            problems.append("%s：运行时 PAGE_MAP 里没有这一项" % page)
        elif os.path.basename(meta["json"]) != rt[page]:
            problems.append("%s：清单写 %s，运行时写 %s"
                            % (page, os.path.basename(meta["json"]), rt[page]))
    return "；".join(problems) if problems else ""


CONTAINER_RE = re.compile(r'<div([^>]*\bid="hc-auto-news"[^>]*)>')
BODY_RE = re.compile(
    r'(<div[^>]*\bid="autoNewsBody"[^>]*>)(.*?)(</div>)', re.DOTALL)
COUNT_RE = re.compile(
    r'(<span[^>]*\bid="autoNewsCount"[^>]*>)(.*?)(</span>)', re.DOTALL)
UPD_RE = re.compile(
    r'(<span[^>]*\bid="lastNewsUpdate"[^>]*>)(.*?)(</span>)', re.DOTALL)
CLASS_RE = re.compile(r'\bclass="([^"]*)"')
STYLE_RE = re.compile(r'\bstyle="([^"]*)"')


def rel_day(v):
    """复刻 auto_news_loader.js 的 relDay()：今天 / 昨天 / N 天前 / MM-DD。"""
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", str(v or ""))
    if not m:
        return str(v or "")
    try:
        d = datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return str(v)
    # 新闻日期按北京时间刊发，不能让 UTC 构建机在凌晨回写前一天的标签。
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).date()
    days = (today - d).days
    if days <= 0:
        return "今天"
    if days == 1:
        return "昨天"
    if days < 30:
        return "%d 天前" % days
    return "%s-%s" % (m.group(2), m.group(3))


def render_all():
    """调 Node 渲染器，拿回 {页面: {html, updated, count}}。"""
    proc = subprocess.run(["node", RENDERER], capture_output=True, text=True,
                          cwd=ROOT, timeout=180)
    if proc.returncode != 0:
        sys.stderr.write(proc.stderr[-2000:])
        raise SystemExit("渲染器执行失败")
    out = proc.stdout
    # 渲染器把日志打到 stdout，JSON 在最后一行
    idx = out.rfind("\n{")
    if idx < 0:
        raise SystemExit("渲染器输出里找不到 JSON")
    return json.loads(out[idx + 1:])


def patch_tag(tag_text, updated):
    """改写容器的开标签：去掉隐藏、加上 open、写入 data-updated。"""
    # class：去掉 ui-hidden（工具类隐藏），加上 open
    m = CLASS_RE.search(tag_text)
    if m:
        classes = [c for c in m.group(1).split() if c != "ui-hidden"]
        if "open" not in classes:
            classes.append("open")
        tag_text = tag_text[:m.start()] + 'class="%s"' % " ".join(classes) + tag_text[m.end():]
    # style：去掉 display:none（其余内联样式保留）
    m = STYLE_RE.search(tag_text)
    if m:
        decls = [d for d in m.group(1).split(";")
                 if d.strip() and not d.strip().lower().startswith("display:none")]
        if decls:
            tag_text = tag_text[:m.start()] + 'style="%s"' % ";".join(decls) + tag_text[m.end():]
        else:
            tag_text = tag_text[:m.start()] + tag_text[m.end():]
    # data-updated：记录预埋数据的日期，供运行时比对
    tag_text = re.sub(r'\s+data-updated="[^"]*"', "", tag_text)
    m = re.search(r"<([a-zA-Z][\w-]*)", tag_text)
    if not m:
        return tag_text
    return (tag_text[:m.end()] + ' data-updated="%s"' % updated
            + tag_text[m.end():])


def process(page, meta, info, check_only):
    html_path = os.path.join(STATIC, meta["html"])
    if not os.path.isfile(html_path):
        return None, "页面不存在"
    src = open(html_path, encoding="utf-8").read()
    orig = src

    # 定位全部目标节点。用 DOM 解析而不是正则 —— #autoNewsBody 里装着
    # 嵌套的 <div class="news-item">，非贪婪正则会在第一个 </div> 就收工，
    # 把内容替换成「新内容 + 旧内容的一截」，越跑越多、还不幂等。
    root = pc.parse_html(src)
    nodes = {}
    for n in root.iter_descendants():
        nid = n.attr("id")
        if nid in ("hc-auto-news", "autoNewsBody", "autoNewsCount",
                   "lastNewsUpdate", "cnStatusDate") and nid not in nodes:
            nodes[nid] = n
    for need in ("hc-auto-news", "autoNewsBody"):
        if need not in nodes:
            return None, "找不到 %s 容器" % need

    edits = []   # (start, end, replacement)

    # ① 容器开标签：去掉隐藏、加上 open 与 data-updated
    cont = nodes["hc-auto-news"]
    new_tag = patch_tag(src[cont.start:cont.end], info["updated"])
    edits.append((cont.start, cont.end, new_tag))

    # ② 新闻正文：整体替换成预渲染好的 HTML
    body = nodes["autoNewsBody"]
    if body.close_start is None:
        return None, "autoNewsBody 没有闭合标签"
    edits.append((body.end, body.close_start, info["html"]))

    # ③ 条数徽标
    cnt = nodes.get("autoNewsCount")
    if cnt is not None and cnt.close_start is not None:
        edits.append((cnt.end, cnt.close_start, "%d条" % info["count"]))

    # ④ 「最后更新」文案（相对天数 + title 提示）
    upd = nodes.get("lastNewsUpdate")
    if upd is not None and upd.close_start is not None:
        edits.append((upd.end, upd.close_start, rel_day(info["updated"])))
        head_txt = src[upd.start:upd.end]
        if "title=" not in head_txt:
            new_head = head_txt[:-1].rstrip() + \
                ' title="板块资讯更新日：%s">' % info["updated"]
            edits.append((upd.start, upd.end, new_head))

    # ⑤ FSD 页的「中国落地现状」状态卡日期。
    #    运行时 applyNews() 会把它刷成 JSON 的 updated；预渲染后 JS 发现
    #    updated 没变就直接 return，applyNews 根本不跑 —— 这里不预埋，
    #    页面就会一直停在写死的旧日期（2026-12-20 vs JSON 的 2026-12-28）。
    #    文本变了宽度也会变，所以这既是正确性问题，也是位移问题。
    cn = nodes.get("cnStatusDate")
    if cn is not None and cn.close_start is not None:
        edits.append((cn.end, cn.close_start, "状态更新：%s" % info["updated"]))

    # 从后往前应用，避免偏移失效
    for start, end, rep in sorted(edits, key=lambda e: e[0], reverse=True):
        src = src[:start] + rep + src[end:]

    if src == orig:
        return False, "已是最新"
    if not check_only:
        open(html_path, "w", encoding="utf-8").write(src)
    return True, "更新"


def main():
    check_only = "--check" in sys.argv
    print("预渲染新闻区块 → 页面（%s）" % ("体检" if check_only else "写入"))
    pages = load_manifest()

    # 清单 vs 运行时：错位就是 bug（预渲染了但运行时不去取，或反过来）
    bad = cross_check(pages)
    if bad:
        print("  [FAIL] 清单与 auto_news_loader.js 不一致：%s" % bad)
        return 2

    rendered = render_all()
    # 渲染器产出但清单里没有 → 说明清单漏了页面，直接报错不静默跳过
    orphan = sorted(set(rendered) - set(pages))
    if orphan:
        print("  [FAIL] 渲染器产出但清单缺项：%s" % "、".join(orphan))
        return 2

    todo = 0
    for page in sorted(pages):
        meta = pages[page]
        info = rendered.get(page)
        if not info:
            print("  [SKIP] %-12s 渲染器未产出（%s）" % (page, meta["json"]))
            continue
        ok, msg = process(page, meta, info, check_only)
        if ok is None:
            print("  [SKIP] %-12s %s" % (page, msg))
            continue
        if ok:
            todo += 1
            print("  [%s] %-12s %s（%d 条，%s）"
                  % ("TODO" if check_only else "FIX", page, msg,
                     info["count"], info["updated"]))
        else:
            print("  [OK]   %-12s %s" % (page, msg))
    if check_only and todo:
        print("\n%d 个页面需要更新。" % todo)
        return 1
    print("\n已更新 %d 个页面。" % todo if todo else "\n全部已是最新。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
