#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
patch_jsonld_datemodified.py — 给指定页的 Article 节点补/校正 dateModified，
并清理「每页多套 JSON-LD」的残留块（保留与第一套 canonical/headline 自洽的那套）。

约束（龙兄 2026-12-21 定义）：
- dateModified 必须与页面页脚「最后更新」日期严格一致。
- 每页只保留一套合法 JSON-LD（@graph = WebSite + Article）。
- 不改原文核心观点、不加 datePublished 语义、FAQPage 不硬套。
- 幂等：已一致且单块则跳过。

安全铁律（2026-12-21 踩坑后加）：
- 绝不用「首个块 start → 末个块 end」区间删除——两页 LD 块相距很远时会吞掉中间的
  navbar / PWA / safe-bottom 等已验收组件。改为逐块精确匹配删除。
- 删除某块时连同其前导缩进换行一起删，避免留下空行堆叠。

用法：
  python3 scripts/patch_jsonld_datemodified.py --check   # 报告将改动
  python3 scripts/patch_jsonld_datemodified.py            # 写入
  python3 scripts/patch_jsonld_datemodified.py --pages a.html,b.html
"""
import os, re, json, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(ROOT, 'static')

DEFAULT_PAGES = [
    'tesla/fsd.html', 'apple.html', 'bracelet.html', 'zisha.html', 'herbs.html',
    'tesla.html', 'marvel.html', 'console.html', 'chinajoy.html', 'health-tea.html',
    'global.html', 'digital-compare.html',
]

# 捕获完整 <script...ld+json>...</script>，含前导空白，便于精确删除
LD_RE = re.compile(r'[ \t]*(<script\b[^>]*type\s*=\s*["\']application/ld\+json["\'][^>]*>)(.*?)(</script>)[ \t]*\n?', re.S | re.I)
FOOT_RE = re.compile(r'(footer-updated">最后更新：)([0-9]{4}-[0-9]{2}-[0-9]{2})')


def derive_url(rel):
    rel = rel.replace('\\', '/')
    if rel.startswith('static/'):
        rel = rel[len('static/'):]
    return 'https://longxiong.vip/' + rel


def article_url(block):
    try:
        for n in json.loads(block).get('@graph', []):
            if n.get('@type') == 'Article':
                return n.get('url', '')
    except Exception:
        pass
    return ''


def process(rel, check_only=False):
    path = os.path.join(STATIC, rel)
    if not os.path.exists(path):
        print('  ! 不存在:', rel)
        return False
    raw = open(path, encoding='utf-8').read()
    mfoot = FOOT_RE.search(raw)
    if not mfoot:
        print('  ! 无页脚日期，跳过:', rel)
        return False
    modified = mfoot.group(2)
    matches = list(LD_RE.finditer(raw))
    if not matches:
        print('  ! 无 JSON-LD:', rel)
        return False

    expected = derive_url(rel).rstrip('/')
    # 选 url 自洽的块（正常情况就是第一套）；都不自洽取第一套
    keep = 0
    for i, m in enumerate(matches):
        if article_url(m.group(2)).rstrip('/') == expected:
            keep = i
            break

    changes = []
    if len(matches) > 1:
        changes.append(f'清理 {len(matches)} 套→保留第 {keep+1} 套')

    chosen = matches[keep]
    obj = json.loads(chosen.group(2))
    graph = obj.get('@graph', [])
    art = next((n for n in graph if n.get('@type') == 'Article'), None)
    if not art:
        print('  ! 无 Article 节点:', rel)
        return False

    if art.get('dateModified') != modified:
        changes.append(f'dateModified {art.get("dateModified", "(无)")} → {modified}')
        new_art = {}
        for k, v in art.items():
            if k == 'author':
                new_art['dateModified'] = modified
            new_art[k] = v
        if 'dateModified' not in new_art:
            new_art['dateModified'] = modified
        obj['@graph'] = [new_art if n is art else n for n in graph]
        new_block = json.dumps(obj, ensure_ascii=False, indent=2)
    else:
        new_block = chosen.group(2)

    if not changes:
        print('  = 已一致，跳过:', rel)
        return False
    if check_only:
        print('  ~ 将改:', rel, '|', '；'.join(changes))
        return True

    # 精确替换：从后往前处理，避免偏移错位
    # 1) 先把保留块替换为新块（在其位置精确替换 group(2)）
    result = raw
    for i in range(len(matches) - 1, -1, -1):
        m = matches[i]
        if i == keep:
            # 只替换该块内的 JSON 内容
            start = m.start(2)
            end = m.end(2)
            result = result[:start] + new_block + result[end:]
        else:
            # 精确删除整套块（从 m.start() 到 m.end()）
            result = result[:m.start()] + result[m.end():]
    open(path, 'w', encoding='utf-8').write(result)
    print('  + 已改:', rel, '|', '；'.join(changes))
    return True


def main():
    check = '--check' in sys.argv
    pages = DEFAULT_PAGES
    if '--pages' in sys.argv:
        pages = sys.argv[sys.argv.index('--pages') + 1].split(',')
    print('patch_jsonld_datemodified', '(check-only)' if check else '(写入)')
    n = 0
    for p in pages:
        if process(p.strip(), check_only=check):
            n += 1
    print(f'完成：{n}/{len(pages)} 页将改/已改。')


if __name__ == '__main__':
    main()
