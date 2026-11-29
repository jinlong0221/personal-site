# -*- coding: utf-8 -*-
"""2026-11-17 早班 08:00：changelog 三副本同步头插 + 知识库增量。"""
import json

ROOT = "/Users/chenjinlong/陈金龙/代码与脚本/个人知识网站/hugo-site"

REC = {
    "date": "2026-11-17 08:00",
    "content": "🤖 早班08:00全板巡检(13板·带11-17日期复搜)：4板前置当日合格稿——中药材(康美总指数1445.12·较昨-0.03%/磁石周涨20.16%、西红花周跌20.28%)、游戏主机(GDC《游戏行业现状》报告Switch2开发意愿46%超PS5的42%、仅29%计划发行)、漫威(费奇《帝国》专访复联6秘密战争'不同类型'+印度11/17预售新预告待官方确认)、射阳(江南晚报17日夜起冷空气48h降7-9℃·19日晨-2℃霜冻·射阳海区阵风8-9级)；特斯拉(柏林30亿欧Cybercab)/台风(06:18寒潮盯防)今日已刷新合法沿用；文玩手串/紫砂/FSD/养生茶/ChinaJoy/漫威票房/苹果7板无合格11-17新稿守稳未注水(沉香药材价触发主题守卫、品牌软文与爆料重发已甄别)。≥2源交叉、当日稿前置、forecast与待官方确认标注齐全。"
}

PATHS = [
    f"{ROOT}/static/changelog.json",
    f"{ROOT}/data/changelog.json",
    f"{ROOT}/static/data/changelog.json",
]

for p in PATHS:
    arr = json.load(open(p, encoding="utf-8"))
    # 防重复：同 date+content 已存在则跳过
    if any(x.get("date") == REC["date"] and x.get("content") == REC["content"] for x in arr):
        print(p, "already present, skip")
        continue
    arr.insert(0, REC)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(arr, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(p, "len=", len(arr))

# 三副本一致性校验
checks = []
for p in PATHS:
    arr = json.load(open(p, encoding="utf-8"))
    empty = sum(1 for x in arr if not isinstance(x.get("content"), str) or not x.get("content", "").strip())
    checks.append((len(arr), empty, arr[0]["date"]))
print("CHECKS(len, empty, head):", checks)
assert len(set(checks)) == 1, "三副本不一致！"
print("三副本一致 PASS")
