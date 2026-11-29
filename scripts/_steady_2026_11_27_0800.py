#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""守稳板当日核验：补入 11-27 真实检索到的交叉来源，保留条目真实刊发日，刷新 updated。
遵循 guard_date_honesty：内容确有变更（非纯 bump），日期诚实。"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TODAY = "2026-11-27"


def load(p):
    return json.load(open(os.path.join(ROOT, p), encoding="utf-8"))


def save(p, d):
    with open(os.path.join(ROOT, p), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
        f.write("\n")


# ---- 1. 文玩手串：补入当日核验的星月菩提鉴别/盘玩交叉来源，保留头条真实刊发日 11-26 ----
p = "static/bracelet-news.json"
d = load(p)
e = d["news"][0]
e["sources"] = e["sources"] + [
    "tftnews《星月菩提玩好是什么样》（11-27巡检核验，无刊发日）",
    "99小常识《菩提手串怎么盘玩和保养》（11-27巡检核验，无刊发日）"]
e["content"] += ("【11-27巡检交叉核验】本板已收窄为星月菩提单一品种；今日复搜仅见星月菩提鉴别与盘玩"
                 "evergreen科普——tftnews《星月菩提玩好是什么样》补充「月朗星稀、密度为王、顺白非漂白、"
                 "干磨优于水磨、9mm常规尺寸、警惕假月」四项判据，99小常识《菩提手串怎么盘玩和保养》"
                 "补充「星月无需上油、过量反毁籽，包浆靠汗液与自然油脂，净手盘+挂放透气+定期刷理」要点。"
                 "两稿均无明确刊发日，仅作交叉来源补入，头条真实刊发日仍为11-26；沉香/奇楠/小叶紫檀/"
                 "黄花梨系本板HARD禁词，当日相关稿一律未入。")
d["updated"] = TODAY
save(p, d)
print(f"[ok] bracelet updated={d['updated']} head={d['news'][0]['date']} sources={len(e['sources'])}")

# ---- 2. FSD：补入当日核验的欧盟表决英文交叉来源，保留头条真实刊发日 11-26 ----
p = "static/tesla/fsd-news.json"
d = load(p)
e = d["news"][0]
e["sources"] = e["sources"] + [
    "BevDriver《EU vote delayed to 15 December》（11-27巡检核验）",
    "ElekHub《EU pushes Tesla Assisted Driving meeting to December 15》（11-27巡检核验）"]
e["content"] += ("【11-27巡检交叉核验】BevDriver与ElekHub两篇英文稿同口径再证：TCMV会议由12/1改至12/15，"
                 "荷兰RDW 4月初步批准后已有12国认可（含上周意大利），全境准入需27国中至少15国且覆盖65%人口，"
                 "欧盟层面否决将使各国已发批准同步失效；欧洲版更名Tesla Assisted Driving、速度偏移由超速50%"
                 "收紧至10%，11/16 RDW另批准更严格驾驶员监控（130km/h以上需手扶）。两稿无明确刊发日，"
                 "仅作交叉来源补入，头条真实刊发日仍为11-26；12/15能否表决、国内OTA推送均待官方确认。")
d["updated"] = TODAY
save(p, d)
print(f"[ok] fsd updated={d['updated']} head={d['news'][0]['date']} sources={len(e['sources'])}")

# ---- 3. ChinaJoy：补录 11-26 22:37 游民星空《影之刃零》日文假名标注更新（真实刊发日 11-26）----
p = "static/chinajoy-news.json"
d = load(p)
entry = {
    "date": "2026-11-26",
    "tags": [{"text": "影之刃零", "class": "hot"}, {"text": "日文假名标注", "class": "info"},
             {"text": "国产3A", "class": "info"}, {"text": "多源交叉", "class": "info"}],
    "summary": "游民星空11-26 22:37与S-GAME公告交叉：《影之刃零》将于11-28推出更新，日文界面下人名等专有名词显示假名标注，帮助日本玩家辨认「左殇」「沐小葵」等汉字读音，同步修复部分问题并降低显存/内存占用。发售72小时销量破400万份，Steam约14万评价、95%好评。",
    "content": "游民星空11-26 22:37《〈影之刃零〉更新利好日本玩家！帮日本人读汉字》与S-GAME官方公告交叉：国产武侠动作游戏《影之刃零》将于11月28日推出更新，游戏语言设为日文后，人名等专有名词将显示假名标注，帮助日本玩家辨认「左殇」「沐小葵」等不常见汉字的读音；本次更新还将修复部分问题，并减少显存与系统内存使用量。游戏由灵游坊开发，10月29日发售后72小时销量突破400万份，Steam目前约14万条用户评价、95%好评（特别好评），玩家对高速剑戟战斗与中后期探索内容反馈正面；日文评价中此前有人提到人名与术语汉字难读，假名标注回应了这一反馈。游戏已登陆PS5、Steam与Epic Games Store，融合蒸汽朋克、神秘学与武侠元素的「功夫朋克」世界。此为版本本地化更新（11-26刊发、11-28生效），与同日已入板的7GB性能优化补丁、梦华3D建模公开是三条独立动态；不涉及发售日变更。",
    "url": "https://www.gamersky.com/news/202611/2254390.shtml",
    "sources": ["游民星空11-26 22:37", "S-GAME官方公告（经游民星空）"]
}
d["news"].insert(0, entry)
d["news"] = d["news"][:8]
d["updated"] = TODAY
save(p, d)
print(f"[ok] chinajoy updated={d['updated']} head={d['news'][0]['date']} news={len(d['news'])}")

print("\n守稳板核验完成：3 板 updated 均刷为 11-27，条目刊发日诚实（11-26），内容有真实变更。")
