#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2026-11-23 早班 changelog 三副本头部插总记录（全量历史保留不截断）。"""
import json, os, hashlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATHS = ["static/changelog.json", "data/changelog.json", "static/data/changelog.json"]

content = ("🤖 早班巡检13板（08:07，多源交叉）：7板前置11-23当日稿——特斯拉(Cybercab强制$299/月订阅)、"
 "中药材(综合200指数2193.29近一年新低)、紫砂(长三角文博会数字身份证)、漫威(新预告11-23上线+罗素确认片长约2.5h)、"
 "FSD(v15北美正式推送+订阅174万)、苹果(古尔曼2027上半年双波发布+iPhone18设计)、射阳(晨雾转多云+24日寒潮预报)；"
 "台风08:07早班续报(06时大风蓝警续发+海洋公报近海7-8级+射阳雾8℃·综合低)、漫威票房复核($2.52B稳定无新里程碑、milestones不追加)；"
 "守稳4板(文玩/主机/养生茶/ChinaJoy无合格当日稿不注水)。天气快照脚本两次超时+curl无返回，已用墨迹11-23 08时实况(射阳8℃雾)手动补写打底并标注。"
 "护栏全通过，push触发自动部署。")

for rel in PATHS:
    p = os.path.join(ROOT, rel)
    with open(p, encoding="utf-8") as f: d = json.load(f)
    before = len(d)
    d.insert(0, {"date": "2026-11-23", "content": content})
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2); f.write("\n")
    print(f"{rel}: {before} -> {len(d)}")

# 校验三副本条数一致且字节一致
raws = [open(os.path.join(ROOT, p), "rb").read() for p in PATHS]
counts = [len(json.loads(r)) for r in raws]
hashes = [hashlib.md5(r).hexdigest() for r in raws]
print("条数:", counts, "一致:", len(set(counts)) == 1)
print("md5 :", [h[:10] for h in hashes], "字节一致:", len(set(hashes)) == 1)
assert len(set(counts)) == 1 and len(set(hashes)) == 1, "三副本不一致!"
assert all(len(json.loads(r)) == 1645 for r in raws), "条数不是1645!"
print("CHANGELOG DONE")
