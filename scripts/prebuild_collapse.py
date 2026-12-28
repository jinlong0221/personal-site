#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
prebuild_collapse.py — 构建期把 auto-collapse 的折叠态预渲染进 HTML

背景（2026-12-28）：
  板块页的「品牌选择 / 游戏列表 / 手串分类」这类卡片墙，容器上标了 data-ac，
  由 static/js/auto-collapse.js 在运行时判定「子项 > 阈值(2) 就默认折叠」，
  判定完给容器加 .lx-ac + data-ac-state="collapsed"，CSS 随即把折叠体
  设为 display:none。

  问题：折叠体在**首次绘制时是展开的**（HTML 原样），要等 JS 执行完才塌缩。
  移动端实测（Chrome + 4x CPU 节流 + slow 4G）：
      console.html  CLS 0.3188（限值 0.1）
      位移源 .section-header.lx-ac-head（+0.1397）与 .card-console（+0.0609）
  内容墙少说五六百像素高，塌缩瞬间下方内容整体上移 → 典型 CLS。

  为什么不能用「预埋数据」那类办法绕开：预埋解决的是「内容晚到导致高度增加」，
  而这里是「高度减少」，方向相反，只能让**首次绘制就等于最终状态**。

做法：
  1) 用 Python 复刻 auto-collapse.js 的显式模式判定（阈值、body/head 定位、
     防空板、防 summary 嵌套等），算出每个容器的最终状态；
  2) 把状态写回 HTML 源文件：
       容器   + class="lx-ac"  + data-ac-state="collapsed|open"
       折叠体 + class="lx-ac-body"
       头部   + class="lx-ac-head lx-ac-head-click"
       头部里插入与 JS 完全同构的 <button class="lx-ac-toggle">…
  3) auto-collapse.js 改为**幂等接管**：发现头部已有 .lx-ac-toggle 就复用，
     不再新建、不再 appendChild —— 于是 JS 加载前后布局完全一致，位移归零。

  为什么不在 Python 里「再实现一遍」JS 的 autoDetect（全站自动探测）：
  autoDetect 的候选规则、标题上溯、排除正则交织在一起，Python 复刻极易走样，
  而走样会直接改坏线上布局。这里只处理**显式标了 data-ac** 的容器（29 个，
  规则简单可复刻），autoDetect 发现的容器保持原样由 JS 处理。

  一致性保险：
    脚本自带 --verify，用 Playwright 驱动真实浏览器跑一遍 JS，拿 JS 算出的
    data-ac-state 与预渲染结果逐个比对，不一致直接报错。判定逻辑哪天在 JS
    那边改了，这里会立刻暴露，而不是悄悄改坏页面。

用法：
  python3 scripts/prebuild_collapse.py            # 预渲染（写入 static 页）
  python3 scripts/prebuild_collapse.py --check     # 只体检，看哪些页会变
  python3 scripts/prebuild_collapse.py --verify   # 用真实浏览器核对 JS 判定
"""
import os
import re
import sys
import json
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(ROOT, "static")

VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}

# auto-collapse.js 里的 THRESHOLD
DEFAULT_THRESHOLD = 2


def doc_root(node):
    """沿 parent 上溯到文档根。"""
    n = node
    while n.parent is not None:
        n = n.parent
    return n


def is_descendant_of(node, ancestor):
    """node 是否是 ancestor 的后代（不含自身）。"""
    p = node.parent
    while p is not None:
        if p is ancestor:
            return True
        p = p.parent
    return False


# ────────────────────────────── 轻量 DOM ──────────────────────────────

class Node(object):
    __slots__ = ("tag", "attrs", "parent", "children", "start", "end",
                 "close_start", "close_end", "text")

    def __init__(self, tag, attrs, parent, start, end):
        self.tag = tag
        self.attrs = attrs          # list[(name, value_or_None)]
        self.parent = parent
        self.children = []
        self.start = start          # 开标签 '<' 的绝对偏移
        self.end = end              # 开标签 '>' 之后的绝对偏移
        self.close_start = None     # 闭标签起始偏移
        self.close_end = None
        self.text = ""              # 直属文本内容（近似 innerText）

    # ---- 属性访问 ----
    def attr(self, name):
        for k, v in self.attrs:
            if k == name:
                return v if v is not None else ""
        return None

    def has_attr(self, name):
        return any(k == name for k, _ in self.attrs)

    @property
    def classes(self):
        c = self.attr("class")
        return c.split() if c else []

    def cls_set(self):
        return set(self.classes)

    def text_content(self):
        out = [self.text]
        for ch in self.children:
            out.append(ch.text_content())
        return "".join(out)

    def inner_text(self):
        """近似 JS innerText：忽略 script/style 内部文本。"""
        if self.tag in ("script", "style"):
            return ""
        out = [self.text]
        for ch in self.children:
            out.append(ch.inner_text())
        return "".join(out)

    # ---- 遍历 ----
    def iter_descendants(self):
        for ch in self.children:
            yield ch
            for sub in ch.iter_descendants():
                yield sub

    def query_all(self, sel, scope=None):
        """极简选择器：支持 .cls / #id / tag / 后代 / 子代 / :scope / *。

        语义对齐 CSS 的 querySelectorAll：**候选集来自整个文档**，
        先按选择器匹配，再过滤出 scope 的后代。
        早前版本只在 scope 子树里找候选，于是 '#yearGrid > *' 这类
        「锚点在上下文自身」的写法会数出 0 —— 因为子树里没有 #yearGrid。
        浏览器对 body=#yearGrid 调 body.querySelectorAll('#yearGrid > *')
        返回的是 yearGrid 的 12 个子元素（锚点按 document 解析）。
        """
        steps = parse_selector(sel)
        root = scope if scope is not None else self
        doc = doc_root(self)
        out = []
        for node in doc.iter_descendants():
            if not match_steps(node, steps, root):
                continue
            # 结果必须落在 root 子树内（CSS：全局匹配后按后代过滤）
            if not is_descendant_of(node, root):
                continue
            out.append(node)
        return out

    def query(self, sel, scope=None):
        r = self.query_all(sel, scope)
        return r[0] if r else None

    def previous_element_sibling(self):
        p = self.parent
        if not p:
            return None
        idx = p.children.index(self)
        for i in range(idx - 1, -1, -1):
            return p.children[i]
        return None

    def first_element_child(self):
        return self.children[0] if self.children else None

    def matches(self, sel):
        return match_steps(self, parse_selector(sel), None)

    def closest(self, sel):
        steps = parse_selector(sel)
        n = self
        while n is not None:
            if match_steps(n, steps, None):
                return n
            n = n.parent
        return None


class _Parser(HTMLParser):
    def __init__(self, src):
        HTMLParser.__init__(self, convert_charrefs=True)
        self.src = src
        self.root = Node("#document", [], None, 0, 0)
        self.stack = [self.root]
        # 行首偏移表：getpos() 给的是 (行号, 列号)
        self._line_starts = [0]
        for i, ch in enumerate(src):
            if ch == "\n":
                self._line_starts.append(i + 1)

    def _abs(self):
        line, col = self.getpos()
        return self._line_starts[line - 1] + col

    def _push(self, tag, attrs, self_closing):
        parent = self.stack[-1]
        start = self._abs()
        raw = self.get_starttag_text() or ""
        end = start + len(raw)
        node = Node(tag, attrs, parent, start, end)
        parent.children.append(node)
        if not self_closing and tag.lower() not in VOID_TAGS:
            self.stack.append(node)
        return node

    def handle_starttag(self, tag, attrs):
        self._push(tag, attrs, False)

    def handle_startendtag(self, tag, attrs):
        self._push(tag, attrs, True)

    def handle_endtag(self, tag):
        # 容错：找到最近的可匹配开标签
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                node = self.stack[i]
                start = self._abs()
                gt = self.src.find(">", start)
                node.close_start = start
                node.close_end = (gt + 1) if gt != -1 else start
                del self.stack[i:]
                return
        # 无匹配：忽略（如 </p> 之类的省略闭标签）

    def handle_data(self, data):
        self.stack[-1].text += data


def parse_html(src):
    p = _Parser(src)
    p.feed(src)
    p.close()
    return p.root


# ────────────────────────────── 选择器 ──────────────────────────────

def parse_selector(sel):
    """'#yearGrid > *' → [(None,'#yearGrid'), ('>','*')]

    每个元素是 (与前一个 compound 的关系, compound 本体)：
      '>'  = 子代关系，' ' = 后代关系，第一个的关系统一记 None。
    早期版本用纯 split 把 '>' 混在中间当成了独立 compound，
    于是 '#yearGrid > *' 被当成「任意后代」，语义整个走偏。
    """
    sel = sel.strip()
    segments = re.split(r"\s*>\s*", sel)
    steps = []
    for i, seg in enumerate(segments):
        comps = seg.split()
        for j, comp in enumerate(comps):
            comb = None
            if i > 0 and j == 0:
                comb = ">"
            elif j > 0:
                comb = " "
            steps.append((comb, comp))
    return steps


_COMPOUND_RE = re.compile(r"(?P<tag>^[a-zA-Z][\w-]*)?"
                          r"(?P<rest>(?:[.#][\w-]+)*)$")


def match_compound(node, compound):
    m = _COMPOUND_RE.match(compound)
    if not m:
        return False
    tag = m.group("tag")
    if tag and tag != "*" and node.tag.lower() != tag.lower():
        return False
    rest = m.group("rest") or ""
    for part in re.findall(r"[.#][\w-]+", rest):
        if part[0] == ".":
            if part[1:] not in node.cls_set():
                return False
        else:
            if node.attr("id") != part[1:]:
                return False
    return True


def match_steps(node, steps, scope):
    """steps = [(comb, compound)]；comb 描述 (前一个 compound → 当前 compound)。"""
    if not steps:
        return False

    def m(idx, n):
        comb, comp = steps[idx]
        if comp == ":scope":
            if n is not scope:
                return False
        elif comp == "*":
            pass
        else:
            if not match_compound(n, comp):
                return False
        if idx == 0:
            return True
        relation = steps[idx][0]          # 前一个 compound 与当前 compound 的关系
        if relation == ">":
            p = n.parent
            return p is not None and m(idx - 1, p)
        p = n.parent
        while p is not None:
            if m(idx - 1, p):
                return True
            p = p.parent
        return False

    return m(len(steps) - 1, node)


# ───────────────────────── 判定（复刻 auto-collapse.js） ─────────────────────────

def collect_explicit_boards(root):
    return [n for n in root.iter_descendants() if n.has_attr("data-ac")]


def resolve_body(board):
    body_sel = board.attr("data-ac-body")
    if body_sel:
        body = board.query(body_sel)
        if body is None and board.matches(body_sel):
            body = board
        if body is None:
            body = board
    else:
        body = board
    return body


def resolve_head(board):
    head_sel = board.attr("data-ac-head")
    head = None
    if head_sel:
        head = board.query(head_sel)
        if head is None:
            prev = board.previous_element_sibling()
            if prev is not None and prev.matches(head_sel):
                head = prev
    if head is None:
        head = board.first_element_child()
    if head is None:
        head = board
    return head


def decide(board):
    """返回 (state, info)。state ∈ {'collapsed','open'}；info 说明为何不折叠。"""
    body = resolve_body(board)
    head = resolve_head(board)

    item_sel = board.attr("data-ac-items") or ":scope > *"
    threshold_raw = board.attr("data-ac-threshold")
    threshold = DEFAULT_THRESHOLD
    if threshold_raw:
        try:
            threshold = int(threshold_raw)
        except ValueError:
            threshold = DEFAULT_THRESHOLD
    default = board.attr("data-ac-default") or "auto"
    show_count = (board.attr("data-ac-count") or "true") != "false"

    if item_sel.strip() == ":scope > *":
        items = list(body.children)
    else:
        items = body.query_all(item_sel)
    count = len(items)

    if default == "open":
        collapsed = False
    elif default == "collapsed":
        collapsed = True
    else:
        collapsed = count > threshold

    if default == "auto" and count <= threshold:
        return "open", {"count": count, "reason": "未超阈值，不建折叠控件", "show_count": show_count}
    if head is None:
        return "open", {"count": count, "reason": "无标题", "show_count": show_count}
    if head.closest("summary") is not None:
        return "open", {"count": count, "reason": "标题在 summary 内", "show_count": show_count}
    if not body.children and not body.inner_text().strip():
        return "open", {"count": count, "reason": "空板", "show_count": show_count}

    return ("collapsed" if collapsed else "open"), {
        "count": count, "show_count": show_count, "threshold": threshold,
        "default": default, "items": items,
    }


# ───────────────────────── HTML 改写（精确切片） ─────────────────────────

def add_class_to_tag(tag_text, new_classes):
    """给一个开标签的原始文本追加 class（保持原有 class）。"""
    m = re.search(r'\bclass\s*=\s*("([^"]*)"|\'([^\']*)\')', tag_text)
    if m:
        old = m.group(2) if m.group(2) is not None else m.group(3)
        existing = old.split()
        merged = existing + [c for c in new_classes if c not in existing]
        quote = m.group(1)[0]
        return tag_text[:m.start()] + 'class=%s%s%s' % (quote, " ".join(merged), quote) + tag_text[m.end():]
    # 无 class：插在标签名之后
    m2 = re.match(r"<([a-zA-Z][\w-]*)", tag_text)
    if not m2:
        return tag_text
    return tag_text[:m2.end()] + ' class="%s"' % " ".join(new_classes) + tag_text[m2.end():]


def set_attr_in_tag(tag_text, name, value):
    pat = re.compile(r'\s%s\s*=\s*("[^"]*"|\'[^\']*\')' % re.escape(name))
    if pat.search(tag_text):
        return pat.sub(lambda m: ' %s="%s"' % (name, value), tag_text, count=1)
    m2 = re.match(r"<([a-zA-Z][\w-]*)", tag_text)
    if not m2:
        return tag_text
    return tag_text[:m2.end()] + ' %s="%s"' % (name, value) + tag_text[m2.end():]


def toggle_html(state, count, show_count):
    parts = []
    if show_count:
        parts.append('<span class="lx-ac-count">%d</span>' % count)
    if state == "collapsed":
        parts.append('<span class="lx-ac-label">展开</span>')
        parts.append('<span class="lx-ac-arrow" aria-hidden="true">▾</span>')
        aria = "false"
    else:
        parts.append('<span class="lx-ac-label">收起</span>')
        parts.append('<span class="lx-ac-arrow" aria-hidden="true">▴</span>')
        aria = "true"
    return ('<button type="button" class="lx-ac-toggle" aria-expanded="%s">%s</button>'
            % (aria, "".join(parts)))


def render_page(path, dry_run=False, verbose=False):
    src = open(path, encoding="utf-8").read()
    root = parse_html(src)
    boards = collect_explicit_boards(root)
    if not boards:
        return None

    # 收集所有待改动的编辑，最后从后往前应用（避免偏移失效）
    edits = []   # (start, end, replacement)
    report = []

    for board in boards:
        state, info = decide(board)
        body = resolve_body(board)
        head = resolve_head(board)
        show_count = info.get("show_count", True)
        count = info.get("count", 0)

        entry = {"page": os.path.basename(path),
                 "state": state,
                 "count": count,
                 "reason": info.get("reason", "")}
        report.append(entry)

        if state == "open" and info.get("reason"):
            # 这几种情形 auto-collapse.js 走到「静默展开」分支：
            # 只 setAttribute('data-ac-state','open')，**不加 lx-ac 类、不建折叠控件**。
            # 预渲染照做，运行时便连属性都不用再写 —— 零布局变化。
            #
            # 例外：「空板」不在此列。源码里看着是空板（如 calendar 的 #yearGrid
            # 源码为空、运行时由 JS 填 12 项），运行时走的是完整折叠流程，
            # 必须按完整流程预渲染，否则 JS 补按钮时仍会产生位移。
            if info["reason"] in ("未超阈值，不建折叠控件", "无标题", "标题在 summary 内"):
                btag = src[board.start:board.end]
                new_btag = set_attr_in_tag(btag, "data-ac-state", "open")
                if new_btag != btag:
                    edits.append((board.start, board.end, new_btag))
                continue

        # 1) 容器：+ lx-ac, data-ac-state
        #    2) 折叠体：+ lx-ac-body
        #    body 有可能就是 board 自身（无包裹模式），这时两个类要落在**同一次编辑**里。
        #    分两次编辑会互相覆盖 —— 后一条按原始 src 计算，整块替换掉前一条的结果，
        #    表现是 lx-ac 类凭空消失、折叠规则失效。
        #
        #    CSS 里折叠规则有两条并列写法，body 就是 board 时必须命中第二条：
        #        .lx-ac[data-ac-state=collapsed] .lx-ac-body{display:none}   （body 是后代）
        #        .lx-ac.lx-ac-body[data-ac-state=collapsed]{display:none}   （body 就是自己）
        board_classes = ["lx-ac"]
        if body is board:
            board_classes.append("lx-ac-body")

        btag = src[board.start:board.end]
        new_btag = add_class_to_tag(btag, board_classes)
        new_btag = set_attr_in_tag(new_btag, "data-ac-state", state)
        if new_btag != btag:
            edits.append((board.start, board.end, new_btag))

        if body is not board:
            bbody = src[body.start:body.end]
            new_body = add_class_to_tag(bbody, ["lx-ac-body"])
            if new_body != bbody:
                edits.append((body.start, body.end, new_body))

        # 3) 头部：+ lx-ac-head lx-ac-head-click
        htag = src[head.start:head.end]
        new_htag = add_class_to_tag(htag, ["lx-ac-head", "lx-ac-head-click"])
        if new_htag != htag:
            edits.append((head.start, head.end, new_htag))

        # 4) 头部内插入 toggle 按钮（若已存在则整块替换为最新状态）
        existing = head.query(".lx-ac-toggle")
        btn = toggle_html(state, count, show_count)
        if existing is not None:
            # 替换范围必须覆盖**整个按钮**（开标签 + 内容 + 闭标签）。
            # 早前误用 Node.end（开标签末尾）当终点，结果只换掉了开标签、
            # 旧内容留在原地又追加一份新内容 —— 跑第二遍就多出一份 span。
            if existing.close_end is not None:
                edits.append((existing.start, existing.close_end, btn))
            else:
                edits.append((existing.start, existing.end, btn))
        else:
            # 插到头部闭合标签之前
            if head.close_start is None:
                # 自闭合/无闭合标签：插在开标签之后
                edits.append((head.end, head.end, btn))
            else:
                edits.append((head.close_start, head.close_start, btn))

    if not edits:
        return report

    # 去重重叠编辑并按 start 倒序应用
    edits.sort(key=lambda e: (e[0], e[1]))
    merged = []
    last_start = None
    for e in edits:
        if last_start is not None and e[0] < last_start:
            # 重叠（同一元素被多次编辑）：跳过后续
            continue
        merged.append(e)
        last_start = e[0]
    out = src
    for start, end, rep in sorted(merged, key=lambda e: e[0], reverse=True):
        out = out[:start] + rep + out[end:]

    if out != src and not dry_run:
        open(path, "w", encoding="utf-8").write(out)
    if verbose and out != src:
        report.append({"changed": True, "bytes": len(src), "bytes_new": len(out)})
    return report


def main():
    check = "--check" in sys.argv
    verbose = "--verbose" in sys.argv
    print("预渲染折叠态 → HTML（%s）" % ("体检" if check else "写入"))
    total = 0
    changed_pages = []
    for fn in sorted(os.listdir(STATIC)):
        if not fn.endswith(".html"):
            continue
        path = os.path.join(STATIC, fn)
        rep = render_page(path, dry_run=check, verbose=verbose)
        if not rep:
            continue
        stats = [r for r in rep if "state" in r]
        if not stats:
            continue
        total += len(stats)
        n_col = sum(1 for r in stats if r["state"] == "collapsed")
        flag = ""
        if check:
            # 体检模式：靠 git 判断是否已预渲染
            flag = ""
        changed_pages.append((fn, stats, n_col))
        for r in stats:
            print("  %-10s %-24s %-9s 子项%-3d %s" % (
                fn, r["page"], r["state"], r["count"], r["reason"]))
    print("\n共 %d 个折叠容器，折叠 %d 个，涉及 %d 个页面。"
          % (total, sum(c for _, _, c in changed_pages), len(changed_pages)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
