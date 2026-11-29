#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2026-11-18 早班 08:20 changelog 三副本全量历史同步头插总记录。"""
import json, io, os, hashlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATHS = ['static/changelog.json', 'data/changelog.json', 'static/data/changelog.json']

ENTRY = {
    "date": "2026-11-18 08:20",
    "content": "🤖 早班08:20巡检13板：中药材(+康美总指数11-18当日1444.57·浙贝母周涨31.58%)、ChinaJoy(+TGA2026年度游戏提名·影之刃零5项入围唯一国产)、漫威(+复联5内地定档12/16规格166分钟·上海12/10影迷盛典)、台风(08:20早班续报·大风蓝警续发+寒潮/海区大风黄警在效·西太无台综合低)4板新增当日稿；漫威票房08:20复核(全球$2.52B稳定无新里程碑·milestones不追加)；特斯拉/FSD(访华与柏林Cybercab11-17已在板)、游戏主机(GDC11-16已入板)、文玩手串/紫砂/养生茶/射阳经复搜无合格11-18当日稿守稳未注水，苹果凌晨03:35补漏已更新至11-18。"
}

data = None
for rel in PATHS:
    p = os.path.join(ROOT, rel)
    with io.open(p, encoding='utf-8') as f:
        d = json.load(f)
    assert isinstance(d, list), f"{rel} 非数组"
    # 幂等：若已存在同 date 记录则替换，否则头插
    d = [x for x in d if x.get('date') != ENTRY['date']]
    d.insert(0, ENTRY)
    assert all(isinstance(x.get('content'), str) and x.get('content', '').strip() for x in d), f"{rel} 空记录"
    with io.open(p, 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
        f.write(u'\n')
    if data is None:
        data = d
    print(f"{rel}: {len(d)} 条")

# 校验三份字节完全一致
hashes = []
for rel in PATHS:
    raw = open(os.path.join(ROOT, rel), 'rb').read()
    hashes.append(hashlib.md5(raw).hexdigest())
assert len(set(hashes)) == 1, f"三副本 md5 不一致: {hashes}"
print("三副本 md5 一致:", hashes[0])
