# -*- coding: utf-8 -*-
import json

BASE = "/Users/chenjinlong/陈金龙/代码与脚本/个人知识网站/hugo-site/"

# ---------- BOARD_KNOWLEDGE 增量追加 ----------
kb_add = """

## 2026-11-26 21:00 晚班巡检（实际 22:06 补跑）增量

- **开工体检**：13 板 updated 均已到 11-26（早/午班已铺头条），台风 21:38、票房 21:00 已复核戳。晚班补跑逐板带 11-26 日期复搜，重点找 14:00 后独立新稿。本班真实新增仅养生茶 1 条，其余守稳不造假。
- **养生茶·麦冬产业大会（+1 当日稿）**：三台县政府网 11-26 刊发稿 + 中国中药协会会议通知（会期 11/25-27）+ 三台发布公众号 11-26『今日隆重启幕』三源交叉——第五届药食同源发展大会暨首届麦冬产业大会 11月26日在四川绵阳三台县潼禧云晶酒店开幕，绵阳市副秘书长李武恃/三台县长李韦/中药协会常务副会长吴宪致辞；《麦冬药食同源研究与应用》新书发布 + 5 个产学研签约（农科院农产品加工所-生猪麦冬精深加工、新荷花饮片-全产业、易能生物-经典名方新药3.0、食品发酵工业研究院-液态发酵、成都中医药大学李敏-生脉胶囊欧盟保健品注册）；三台种植 9.2万余亩、产量占全国70%+、出口占80%+、全产业链年产值破60亿；2024-08 麦冬入药食同源目录后食品化加速。聚焦药食同源消费品、与中药材行情分板，date 取刊发日 11-26。
- **守稳板（复搜无合格独立当日稿/与在板同事件）**：特斯拉（合并传闻+星链已在板，意大利FSD/欧盟12-15归FSD板）、中药材（康美指数1442.46同口径、麦冬涨跌幅综述非当日行情）、文玩手串（星月菩提仅evergreen盘玩科普/销量榜，沉香系HARD禁词）、紫砂（省党代表圆桌11-26稿与11-25徐曲同事件同稿源）、游戏主机（NateTheHate独占转向/PS5 Pro涨价已在板，PS Plus 12月会免为11-25公布→各区落地非独立新事件）、漫威（新海报已在板[0]，贺岁档盘点为综述）、FSD（V15实景视图/欧盟推迟/何小鹏评论已在板，Gate/Sina均同事件续报）、射阳（人才科创/低碳园定标/商务局稳外促内为政务稿，83米光伏栈桥已在板[1]，不与天气混写）、ChinaJoy（影之刃零7GB更新已在板[0]、梦华建模在板[1]）、苹果（RAM分层为郭明錤旧预测重述、官方广告已在板[0]）、票房（BOM/The Numbers/维基三源数值稳定$2.52B）。guard_date_honesty 禁纯 bump，均诚实保留。
- **台风 22:06 复核戳**：中央气象台 18时海洋公报 + 18时大风蓝警仍为最新时次、无新升级；天气快照 22:00 射阳晴12℃；刷新 updated/current(dict)/headline/status/summary/riskNote/sheyang.riskLabel/statusShort/statusLevel/riskLevel/timeline0/feed0/sources0，feed 前置 1 条保 8、track 41 点不动、current 保持 dict。综合中低。
- **票房 22:06 复核戳**：Box Office Mojo $2,523,147,515／The Numbers $2,521,329,852／维基 $2,523,911,242 三源交叉，均指全球$2.52B、2026年度冠军、影史第三；status 严格单行【11/26】、四字段 22:06 覆盖不追加、oceania 已删、顶层 milestones 38 条留底不动。
- **天气快照**：fetch_weather_snapshot.py 两解释器均 SSL handshake timeout（本机已知问题），沿用 22:00 open-meteo 直取有效快照（射阳晴12℃、source 白名单 open-meteo），不伪造实时数据，已在 changelog 注明。
- **护栏**：guard_changelog（三副本全量历史 MD5 一致）、guard_news_length（新增 summary155<180/content500>summary）、guard_news_topic（星月板守稳）、guard_marvel_status（status 单行）、guard_typhoon_fields（current dict/track41）、guard_date_honesty、guard_weather_theme 提交前统一复核。
"""
with open(BASE + "BOARD_KNOWLEDGE.md", "a", encoding="utf-8") as f:
    f.write(kb_add)
print("BOARD_KNOWLEDGE 已追加", len(kb_add), "字符")

# ---------- changelog 三副本头部插入 ----------
entry = {
    "date": "2026-11-26",
    "content": "🤖 21:00 晚班巡检（13 板·实际 22:06 补跑）：养生茶 +1（第五届药食同源发展大会暨首届麦冬产业大会 11-26 四川三台开幕、《麦冬药食同源研究与应用》新书发布+5 项产学研签约，三台县政府网/中国中药协会/三台发布三源交叉）；台风 22:06 复核戳（18 时大风蓝警+海洋公报仍最新、27 日下午冷空气、28 日海区 7-9 级、29 晨 0℃、西太无台、综合中低，track 41 点不动）；票房 22:06 复核（全球 $2.52B／北美 $959M／海外 $1.56B／内地 ¥15.87 亿，BOM/The Numbers/维基三源一致）；其余 10 板（特斯拉/中药材/文玩手串/紫砂/游戏主机/漫威/FSD/射阳/ChinaJoy/苹果）晚间复搜无独立新稿、updated 已由早午班刷至 11-26，守稳不造假。天气快照脚本 SSL 超时，沿用 22:00 open-meteo 有效快照（射阳晴 12℃）。",
}
paths = ["static/changelog.json", "data/changelog.json", "static/data/changelog.json"]
for rel in paths:
    p = BASE + rel
    d = json.load(open(p, encoding="utf-8"))
    assert d[0]["date"] == "2026-11-26", rel + " 首条日期异常"
    d = [entry] + d
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(rel, "条数=", len(d))

# 校验三副本一致
objs = [json.load(open(BASE + r, encoding="utf-8")) for r in paths]
assert objs[0] == objs[1] == objs[2], "三副本内容不一致"
print("三副本全量一致，条数=", len(objs[0]))
