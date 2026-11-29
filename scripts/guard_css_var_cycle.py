#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""guard_css_var_cycle.py — CSS 变量循环引用守卫（2026-11-29 新增）

事故前科（A30）：2026-11-29 修 fitness.html 星期标签栏透明问题时，在页内
`--gt:var(--text)` 的别名映射里顺手加了 `--text-color:var(--text)`，
而全站 `style.css` 的 :root 已有 `--text:var(--text-color)` —— 形成 2 元环。
结果：**浅色主题下 --text / --text-color 都解析为空值**，依赖它们的文字
回退成纯黑；深色主题因 --text-color 在 :root 另有字面量来源而侥幸正常，
只有切到浅色才暴露。grep 看不出、深色看不出，只有解析变量依赖才发现。

判据（精确、低误报）：
  从全局 css/style.css 与每个 HTML 的页内 <style>（跳过 id="critical-css"）
  收集变量定义。模拟浏览器层叠：**页内定义覆盖全局同名定义**。
  对覆盖后的「有效定义」建图（--A 的值若是纯 var(--B) 则连边 A→B），
  检测有向环；环上无任何字面量兜底 → 该环变量会解析为空 → FAIL。

  这样：
  - fitness 的 --text↔--text-color（页内 --text-color:var(--text) 覆盖了全局
    字面量 --text-color:#EDE6D6）→ 真环 → 拦截。
  - weather 的 --text-primary:var(--text) 单向指向全局别名链、无回边 → 无环 → 放行。
  - 全局自身 --border↔--border-color / --gold↔--accent-color 因环上有字面量
    （如 :root --border-color:#2E281E）→ 良性 → 放行。

用法：
  python3 scripts/guard_css_var_cycle.py              # 真环 exit 1
  python3 scripts/guard_css_var_cycle.py -q           # 静默
  python3 scripts/guard_css_var_cycle.py --selftest   # 正反自证
"""
import argparse
import glob
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(ROOT, 'static')
GLOBAL_CSS = os.path.join(STATIC, 'css', 'style.css')

DECL = re.compile(r'(--[\w-]+)\s*:\s*([^;{}]*)[;}]', re.S)
VAR_ONLY = re.compile(r'^\s*var\(\s*(--[\w-]+)\s*\)\s*$')
STYLE_BLOCK = re.compile(r'<style\b([^>]*)>(.*?)</style>', re.S | re.I)


def strip_comments(t):
    return re.sub(r'/\*.*?\*/', '', t, flags=re.S)


def collect():
    """返回全局定义 + 每个页面各自的页内定义。
    注意：浏览器里每个 HTML 独立加载全局 CSS，**页与页之间定义互不覆盖**，
    因此环检测必须逐页进行，不能把所有页内定义合并成一个大字典（否则 A 页的
    字面量会假性打断 B 页的环，造成漏报——2026-11-29 实测 checkin/index.html
    把 --text 写成字面量，掩盖了 fitness.html 的 --text↔--text-color 环）。"""
    g = {}
    if os.path.exists(GLOBAL_CSS):
        css = strip_comments(io.open(GLOBAL_CSS, encoding='utf-8', errors='replace').read())
        for m in DECL.finditer(css):
            g.setdefault(m.group(1), []).append((m.group(2).strip(), 'static/css/style.css'))
    per_page = {}
    for p in glob.glob(os.path.join(STATIC, '**', '*.html'), recursive=True):
        text = io.open(p, encoding='utf-8', errors='replace').read()
        rel = os.path.relpath(p, ROOT)
        pdefs = {}
        for m in STYLE_BLOCK.finditer(text):
            attrs, body = m.group(1), strip_comments(m.group(2))
            if re.search(r'id\s*=\s*["\']critical-css["\']', attrs, re.I):
                continue
            for d in DECL.finditer(body):
                pdefs.setdefault(d.group(1), []).append((d.group(2).strip(), rel))
        if pdefs:
            per_page[rel] = pdefs
    return g, per_page


def effective_defs(g, pages):
    """页内定义覆盖全局：每个变量取页内全部定义（若有），否则取全局。"""
    eff = {}
    for var in set(g) | set(pages):
        eff[var] = pages[var] if var in pages else g[var]
    return eff


def find_harmful_cycles(eff):
    """建有效定义图，找有害环。
    判据：只要环上有任一变量的有效定义来自页内 HTML（覆盖全局别名的 var 重定义），
    就判有害——浏览器层叠里同名变量以最后定义为准，全局的字面量初值未必兜底
    （2026-11-29 实测 fitness 浅色主题下 --text 解析为空，尽管全局有 #EDE6D6）。
    纯全局环（无页内参与）用字面量兜底放行：全局 --border↔--border-color、
    --gold↔--accent-color 等都靠 :root 字面量正常工作，属良性。"""
    edge = {}       # var -> set(target)
    page_touch = {} # var -> bool（有效定义里含页内 HTML）
    literal = {}    # var -> bool（含非 var 字面量定义）
    for var, defs in eff.items():
        targets, has_lit, from_page = set(), False, False
        for value, src in defs:
            m = VAR_ONLY.match(value)
            if m:
                targets.add(m.group(1))
            elif value:
                has_lit = True
            if src != 'static/css/style.css':
                from_page = True
        edge[var] = targets
        literal[var] = has_lit
        page_touch[var] = from_page

    harmful = []
    cycles = set()

    def canon(nodes):
        n = len(nodes)
        return min(tuple(nodes[i:] + nodes[:i]) for i in range(n))

    def dfs(start, node, path, visiting):
        for tgt in edge.get(node, ()):
            if tgt == start and len(path) >= 1:
                cycles.add(canon(path[:]))
            elif tgt not in visiting and tgt in edge:
                visiting.add(tgt)
                dfs(start, tgt, path + [tgt], visiting)
                visiting.discard(tgt)

    for node in list(edge):
        dfs(node, node, [node], {node})

    for cyc in cycles:
        if any(page_touch.get(v, False) for v in cyc):
            # 环上有页内 var 重定义参与 → 有害（全局字面量初值未必兜底）
            harmful.append(list(cyc))
        elif not any(literal.get(v, False) for v in cyc):
            # 纯全局环，且环上无任何字面量兜底 → 同样会解析为空 → 有害
            harmful.append(list(cyc))
        # 纯全局环且环上有字面量 → 良性放行
    return harmful, eff


def selftest():
    g = {'--text': [('var(--text-color)', 'static/css/style.css')], '--text-color': [('#EDE6D6', 'static/css/style.css')]}
    p = {'--text-color': [('var(--text)', 'static/fitness.html')]}
    harmful, _ = find_harmful_cycles(effective_defs(g, p))
    ok1 = any(set(c) == {'--text', '--text-color'} for c in harmful)
    # 反例1：良性别名链，无环
    g2 = {'--text': [('#EDE6D6', 'static/css/style.css')], '--primary': [('var(--text)', 'static/css/style.css')]}
    h2, _ = find_harmful_cycles(effective_defs(g2, {}))
    ok2 = len(h2) == 0
    # 反例2：全局良性环（环上有字面量）
    g3 = {'--border': [('var(--border-color)', 'static/css/style.css')],
          '--border-color': [('var(--border)', 'static/css/style.css'), ('#2E281E', 'static/css/style.css')]}
    h3, _ = find_harmful_cycles(effective_defs(g3, {}))
    ok3 = len(h3) == 0
    print('[selftest] 检出有害环:', 'PASS' if ok1 else 'FAIL')
    print('[selftest] 单向别名不误报:', 'PASS' if ok2 else 'FAIL')
    print('[selftest] 有字面量兜底的良性环不误报:', 'PASS' if ok3 else 'FAIL')
    return 0 if (ok1 and ok2 and ok3) else 1


def err_detail(cycle, eff):
    lines = [' → '.join(cycle) + ' → ' + cycle[0]]
    for v in cycle:
        for value, src in eff.get(v, ()):
            lines.append(f'    {v}: {value}   ({src})')
    return lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('-q', '--quiet', action='store_true')
    ap.add_argument('--selftest', action='store_true')
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    g, per_page = collect()
    all_harmful = []
    eff_map = {}
    for rel, pdefs in per_page.items():
        harmful, eff = find_harmful_cycles(effective_defs(g, pdefs))
        for c in harmful:
            all_harmful.append((rel, c, eff))
    if all_harmful:
        if not args.quiet:
            print(f'[guard_css_var_cycle] FAIL: {len(all_harmful)} 个有害 CSS 变量环')
            for rel, c, eff in all_harmful:
                print(f'  页面 {rel}:')
                print('  环:', *err_detail(c, eff), sep='\n        ')
            print('  这类环会让相关变量解析为空值，浅色主题下文字可能回退成纯黑。')
        return 1
    if not args.quiet:
        print(f'[guard_css_var_cycle] PASS: {len(per_page)} 个含页内样式的页面，无有害 CSS 变量环')
    return 0


if __name__ == '__main__':
    sys.exit(main())
