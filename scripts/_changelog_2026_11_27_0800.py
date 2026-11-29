#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2026-11-27 早班 08:00 changelog 三副本头插（全量历史保留）。"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATHS = ["static/changelog.json", "data/changelog.json", "static/data/changelog.json"]
RECORD = {
    "date": "2026-11-27 08:16",
    "content": ("🤖 早班 08:16 巡检13板：10板实质更新——特斯拉（柏林30亿欧元扩建Cybercab·11-27刊发）、"
                "中药材（11-27产地快讯黄精蝉蜕·康美指数已在板）、紫砂（武汉茶博会11-27开幕·紫砂展区千件）、"
                "游戏主机（GTA6日本首周20万份·PS5反超Switch2）、漫威（终极预告三阵营集结解析·新浪11-27两篇）、"
                "养生茶（草本进商超·25-45岁成主力）、射阳（11-27晨雾转晴·冷空气在途）、苹果（iPhone18竖排双摄机模"
                "+Air2双摄·待官方确认）、台风（08:16复核·无新公报·track41点不动）、票房（08:16复核·$2.52B稳定）；"
                "3板守稳板当日核验补入真实交叉来源、条目刊发日诚实保留11-26并刷新updated——文玩手串（星月菩提鉴别/"
                "盘玩科普）、FSD（欧盟12-15同事件英文交叉）、ChinaJoy（补录影之刃零11-28日文假名更新）。"
                "天气快照08:13成功（射阳晴11℃/open-meteo）。")
}
for rel in PATHS:
    p = os.path.join(ROOT, rel)
    d = json.load(open(p, encoding="utf-8"))
    assert isinstance(d, list), f"{rel} 非数组格式"
    assert all(isinstance(x.get("content"), str) and x["content"].strip() for x in d), f"{rel} 有空记录"
    d.insert(0, RECORD)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"[ok] {rel} count={len(d)}")
