#!/usr/bin/env python3
"""检查源码或最终产物：区分预加载与实际执行，保留域名、路径和非版本参数。"""
import argparse
from collections import defaultdict
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from sync_preload_refs import ROOT, BASE, Tags, identity, fix_text


def issues(text, page):
    tags = Tags(text)
    errors = []
    if tags.documents > 1:
        errors.append('多个 HTML 根节点')
    groups = defaultdict(list)
    for _, _, kind, url, preload, attrs in tags.refs:
        key = (kind, identity(url, page), attrs.get('media', ''), attrs.get('type', ''), 'nomodule' in attrs)
        resolved = urljoin('https://longxiong.vip/' + page, url.replace(BASE, '/')).split('#')[0]
        mode = (attrs.get('crossorigin') or 'anonymous') if 'crossorigin' in attrs else None
        groups[key].append((preload, (resolved, mode, attrs.get('integrity'))))
    used = set()
    for (kind, resource, *_), refs in groups.items():
        path = urlsplit(resource).path
        actual = [u for pre, u in refs if not pre]
        preload = [u for pre, u in refs if pre]
        if actual:
            used.add(path)
        if len(actual) > 1 or len(preload) > 1:
            errors.append('重复引用 ' + path)
        if preload and actual and preload[0] != actual[0]:
            errors.append('预加载地址、请求模式或校验值不一致 ' + path)
    required = {'ev-charge.html': ['obfuscate-email', 'bookmark'],
                'weather.html': ['pwa-register'], 'sheyang-weather.html': ['pwa-register']}
    if page == 'travel.html' and 'img/travel/' in text and 'class="tl-hero' in text:
        required[page] = ['obfuscate-email', 'bookmark']
    for script in required.get(page, []):
        if '/js/' + script + '.js' not in used:
            errors.append('缺少 ' + script)
    return errors


def test():
    from site_ux_inject import inject_chrome
    css = '<link rel="stylesheet" href="css/design-system.css?v=20260101">'
    pre = '<link rel="preload" href="js/app.js" as="script">'
    js = '<script defer src="js/app.js?v=20260101"></script>'
    assert issues(css+css.replace('20260101', '20260202'), 'test.html')
    assert issues(pre+js, 'test.html') and not issues(fix_text(pre+js), 'test.html')
    assert issues(js+js, 'test.html') and issues('<html></html><html></html>', 'test.html')
    from bump_v_hash import inject_sri
    pair = fix_text(pre+js)
    assert issues(pair.replace('<script ', '<script crossorigin="anonymous" '), 'test.html')
    built, added, _ = inject_sri(pair, str(ROOT/'static/test.html'), str(ROOT/'static'), {})
    assert added == 2 and not issues(built, 'test.html') and built.count('integrity=') == 2
    assert not issues('<!--'+js+'-->'+js+js.replace('js/', 'other/'), 'test.html')
    assert fix_text(pre+js.replace('js/', 'https://other.invalid/js/')) == pre+js.replace('js/', 'https://other.invalid/js/')
    html = '<html><head>\n'+(css+'\n')*8+'</head><body>'+js+'</body></html>'
    fixed, _ = inject_chrome(html, 'static/games/test.html')
    assert fixed.count('design-system.css') == 1 and '../css/design-system.css' in fixed
    assert inject_chrome(fixed, 'static/games/test.html')[0] == fixed and js in fixed
    print('去重、异版、不同来源、相邻脚本、嵌套路径和二次运行测试通过')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root', type=Path)
    ap.add_argument('--selftest', action='store_true')
    args = ap.parse_args()
    if args.selftest:
        test()
        return 0
    count = failures = 0
    for base in ([args.root] if args.root else [ROOT/'static', ROOT/'layouts']):
        for path in sorted(base.rglob('*.html')):
            page = path.relative_to(base).as_posix()
            count += 1
            problems = issues(path.read_text(encoding='utf-8'), page)
            if problems:
                failures += 1
                if failures <= 12:
                    print(page, '；'.join(problems))
    print('检查 %d 份 HTML，异常 %d 份' % (count, failures))
    return int(not count or failures > 0)


if __name__ == '__main__':
    raise SystemExit(main())
