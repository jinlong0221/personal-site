#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2026-11-20 21:00 晚班 changelog 三副本头部插入总记录（全量历史保留）。"""
import json, os, hashlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = ['static/changelog.json', 'data/changelog.json', 'static/data/changelog.json']

rec = {
    "date": "2026-11-20 21:00",
    "content": "🤖 21:00 晚班巡检13板块：漫威+1（罗莎里奥·道森11-20 19:08晒夜护士删减戏份首曝剧照·12-4加长版重映待官方确认·演员本人实证续报）；台风/漫威票房21:00复核戳（中央气象台18时海洋公报近海5-7级、西太无台、全球$2.52B数值稳定）；其余10板早午班已更新至11-20无独立新稿守稳。天气快照21时射阳晴8℃已刷新，三副本全量历史一致。"
}
assert rec['content'].strip(), 'content 不得为空'

for rel in FILES:
    p = os.path.join(ROOT, rel)
    with open(p, encoding='utf-8') as f:
        d = json.load(f)
    assert isinstance(d, list), f'{rel} 必须是数组'
    before = len(d)
    # 防重复：同日同内容已存在则跳过
    if d and d[0].get('date') == rec['date'] and d[0].get('content') == rec['content']:
        print(f'[skip] {rel} 已存在同条')
        continue
    d.insert(0, rec)
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
    print(f'[ok] {rel}: {before} -> {len(d)}')

# 校验三份条数一致 + 内容完全一致 + 字节 md5
counts, md5s, contents = [], [], []
for rel in FILES:
    raw = open(os.path.join(ROOT, rel), 'rb').read()
    d = json.loads(raw.decode('utf-8'))
    counts.append(len(d))
    md5s.append(hashlib.md5(raw).hexdigest())
    contents.append(d)
print('=== 校验 ===')
print('条数:', counts, '一致?', len(set(counts)) == 1)
print('内容完全一致?', contents[0] == contents[1] == contents[2])
print('md5:', md5s)
print('空content数:', [sum(1 for x in c if not str(x.get('content','')).strip()) for c in contents])
assert len(set(counts)) == 1 and contents[0] == contents[1] == contents[2], '三副本不一致'
assert all(not any(not str(x.get('content','')).strip() for x in c) for c in contents), '存在空记录'
print('[PASS] 三副本全量历史一致、无空记录')
