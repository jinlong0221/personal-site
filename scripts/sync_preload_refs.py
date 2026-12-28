#!/usr/bin/env python3
"""只处理本站已知的公共资源。按标签位置替换，不序列化页面或修改内联代码。"""
import argparse
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin

ROOT = Path(__file__).resolve().parents[1]
BASE = '{{ .Site.BaseURL }}'
STAMP = re.compile(r'(?:\?v=(?:[0-9]+|h[0-9a-f]+))?$')


class Tags(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=False)
        self.refs = []
        self.documents = 0
        self.offsets = [0] + [m.end() for m in re.finditer('\n', text)]
        self.feed(text)
        self.close()

    def handle_starttag(self, name, attrs):
        if name == 'html':
            self.documents += 1
        if name not in ('link', 'script'):
            return
        attrs = dict(attrs)
        preload = False
        if name == 'script':
            kind, url = 'script', attrs.get('src')
        else:
            rel = (attrs.get('rel') or '').lower().split()
            url = attrs.get('href')
            if 'stylesheet' in rel:
                kind = 'style'
            elif 'preload' in rel:
                kind, preload = attrs.get('as'), True
            else:
                return
        if kind not in ('style', 'script') or not url or url.startswith(('data:', '#')):
            return
        line, column = self.getpos()
        self.refs.append((self.offsets[line-1] + column, self.get_starttag_text(),
                          kind, url, preload, attrs))


def identity(url, page):
    # 不能把不同目录、域名或非版本查询参数合并。模板仅识别本站的 BaseURL。
    absolute = urljoin('https://longxiong.vip/' + page, url.replace(BASE, '/'))
    return STAMP.sub('', absolute.split('#')[0])


def fix_text(text, page='index.html'):
    tags = Tags(text)
    if tags.documents > 1:
        raise ValueError('多份 HTML 文档，停止改写：' + page)
    edits = []
    actual = {}
    for start, raw, kind, url, preload, attrs in tags.refs:
        if not preload:
            actual.setdefault((kind, identity(url, page)), []).append(url)
    for start, raw, kind, url, preload, attrs in tags.refs:
        if not preload or kind != 'script':
            continue
        key = identity(url, page)
        if key not in ('https://longxiong.vip/js/app.js', 'https://longxiong.vip/js/site-bundle.js'):
            continue
        targets = actual.get((kind, key), [])
        if len(targets) != 1 or targets[0] == url or STAMP.sub('', url) != STAMP.sub('', targets[0]):
            continue
        match = re.search(r'''\shref\s*=\s*(["'])(.*?)\1''', raw, re.I)
        if match and match[2] == url:
            edits.append((start+match.start(2), start+match.end(2), targets[0]))
    for a, b, replacement in reversed(edits):
        text = text[:a] + replacement + text[b:]
    return text


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    changed = 0
    for base in (ROOT/'static', ROOT/'layouts'):
        for path in sorted(base.rglob('*.html')):
            if path.name == 'travel.html':
                continue
            text = path.read_text(encoding='utf-8')
            new = fix_text(text, path.relative_to(base).as_posix())
            if new != text:
                changed += 1
                if args.write:
                    path.write_text(new, encoding='utf-8')
    print('预加载地址对齐：%d 个文件，%s' % (changed, '写回' if args.write else '预览'))
    return int(not args.write and changed > 0)


if __name__ == '__main__':
    raise SystemExit(main())
