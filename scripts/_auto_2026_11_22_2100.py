#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2026-11-22 21:00 晚班自动更新：FSD 新增1条 + 台风续报 + 票房复核 + changelog三副本 + BOARD_KNOWLEDGE"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
def load(p): return json.loads((ROOT / p).read_text(encoding="utf-8"))
def save(p, d): (ROOT / p).write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

NOW = "2026-11-22T21:00:00+08:00"
DATE = "2026-11-22"

# ── 1. FSD：新增每经18:01「中国官方回应+20国开放+订阅数据」当日独立稿 ──
fsd = load("static/tesla/fsd-news.json")
fsd_item = {
    "date": DATE,
    "tags": [
        {"text": "FSD 中国", "class": "hot"},
        {"text": "官方回应", "class": "info"},
        {"text": "入华待确认", "class": "warn"},
    ],
    "summary": "每日经济新闻11-22 18时、腾讯新闻与新浪财经多源交叉：特斯拉中国官方客服11-22回应『正根据国家近年法规积极推进辅助驾驶软件准备工作』；FSD监督版已在全球20国含中国开放，但V15本轮仅北美EAP、国内未推送，入华时间待官方确认。",
    "content": "每日经济新闻11-22 18:01（记者刘曦）、腾讯新闻11-22、新浪财经11-22、@每日经济新闻微博11-22交叉：11月22日《每日经济新闻》记者就辅助驾驶落地情况向特斯拉中国求证，官方客服回应『我们正根据国家近年的相关法规要求，积极推进特斯拉辅助驾驶软件的相关准备工作』，未给出V15入华时间表；同日一名特斯拉中国销售向记者展示FSD从2020至2026年的UI变化，并以『买车就买升级上限最高的』强调车辆后续软件升级能力。官方口径称FSD（监督版）已在美国、加拿大、中国、墨西哥、韩国、荷兰、立陶宛、意大利等20个国家和地区开放。另据新浪11-22《FSD V15在国内的推送进度如何》稿，V15本轮仅限北美早期体验计划成员（软件版本2026.38.6.11），国内无推送亦无明确时间表，仅适配HW4/AI4平台，HW3老车无法升级至完整V15。市场侧：特斯拉2026年Q3财报显示当季北美新车交付中附加FSD订阅比例超75%、环比提高近20个百分点，截至三季度末全球活跃FSD订阅174万、同比增长67%。『V15入华』『12月更大范围推送』均为预测性未来事实，待官方确认；『安全关键场景处理提升25倍』为特斯拉自有口径非第三方实测。",
    "url": "https://www.nbd.com.cn/articles/2026-11-22/4655118.html",
    "sources": [
        "每日经济新闻 11-22 18:01（记者刘曦）",
        "腾讯新闻 11-22",
        "新浪财经 11-22",
        "@每日经济新闻 微博 11-22",
        "新浪《特斯拉FSD V15在国内的推送进度如何》11-22",
    ],
}
fsd["news"] = [fsd_item] + fsd["news"]
fsd["news"] = fsd["news"][:8]
fsd["updated"] = DATE
save("static/tesla/fsd-news.json", fsd)

# ── 2. 台风：21:00 晚班续报（只刷时戳字段，track 41点不动，feed前置1条保8条） ──
t = load("static/typhoon.json")
txt = (
    "〔2026-11-22 21:00 晚班续报·多源交叉验证〕射阳(合德镇)综合风险〔低〕"
    "(晴间多云·近海7-8级风·西太无台风·江苏预警0个·18时大风蓝警续发·24日起冷空气forecast)。"
    "① 本地实况：天气快照21:02射阳11℃晴间多云(open-meteo)；午间墨迹11-22 14时晴14℃/能见度16.1km、"
    "中国天气网11-22 11:30盐城晴转多云16/6℃、射阳15/7℃。"
    "② 江苏预警：中国天气网11-22 11:30发布，江苏13市预警0个。"
    "③ 大风蓝警续发：中央气象台11-22 18时继续发布（央视网18:14转发）——22日20时至23日20时内蒙古中东部、"
    "山西北部、河北西北部、吉林中西部、辽宁西部、青海东北部5-6级风阵风7-9级，渤海、巴士海峡、南海东北部海域"
    "7级阵风8-9级、南海东北部局部8级阵风9-10级；23日20时至24日20时渤海、渤海海峡、黄海大部、东海大部、台湾海峡、"
    "巴士海峡、北部湾、南海北部海域7-8级阵风9-10级，台湾海峡局部9级阵风10-11级(forecast，可能调整)。"
    "④ 海洋天气公报：中国天气网11-22 06时——我国近海海域将有7-8级风。"
    "⑤ 台风系统：中国海警局11-20周报预计11月21-27日西北太平洋和南海无台风生成，西太无活跃台风、"
    "33号台风『尼伯特』成台可能性极低；『烟花』#31远海变性停编、对射阳无直接影响。"
    "综合低；24日起冷空气仅为预报、可能调整，以当地气象部门最新发布为准。"
)
headline = "晴间多云·近海7-8级·西太无台·江苏预警0个·18时大风蓝警续发·24日冷空气·综合低"
short = "晴间多云·综合低"
t["updated"] = NOW
t["status"] = txt
t["summary"] = txt
t["statusShort"] = short
t["headline"] = headline
t["riskLabel"] = headline
t["riskNote"] = txt
t["riskLevel"] = "低"
t["current"]["time"] = NOW
t["current"]["timeText"] = txt
if "time" in t["sheyang"]:
    t["sheyang"]["time"] = NOW
t["sheyang"]["riskNote"] = txt
t["sheyang"]["riskLabel"] = headline
shy = t["sheyang"]
if "status" in shy and isinstance(shy["status"], str):
    shy["status"] = txt
t["timeline"][0] = {"time": NOW, "text": txt}
feed0 = t["feed"][0]
feed0["time"] = "11月22日 21:00"
feed0["text"] = txt
feed0["tags"] = [
    {"text": "晚班续报", "class": "tag-info"},
    {"text": "晴间多云", "class": "tag-info"},
    {"text": "近海7-8级", "class": "tag-warn"},
    {"text": "18时大风蓝警续发", "class": "tag-warn"},
    {"text": "西太无台", "class": "tag-info"},
    {"text": "综合低", "class": "tag-info"},
]
t["sources"][0] = (
    "2026-11-22 21:00 晚班续报（多源）：① 天气快照21:02射阳11℃晴间多云(open-meteo)、"
    "墨迹11-22 14时射阳晴14℃/能见度16.1km；② 中国天气网11-22 11:30江苏13市预警0个/盐城晴转多云16/6℃；"
    "③ 中央气象台11-22 18时大风蓝色预警续发（央视网18:14转发，22日20时-23日20时近海7级阵风8-9级、"
    "23日20时-24日20时东海/台湾海峡7-8级阵风9-10级，台湾海峡局部9级阵风10-11级forecast）；"
    "④ 中国天气网11-22 06时《海洋天气公报》我国近海7-8级；⑤ 中国海警局11-20周报西太南海无台风、"
    "33号尼伯特成台概率极低；⑥ 24日起冷空气forecast（可能调整）。综合风险低。"
)
assert len(t["track"]) == 41, f"track changed: {len(t['track'])}"
assert len(t["feed"]) == 8, f"feed changed: {len(t['feed'])}"
assert isinstance(t["current"], dict), "current must stay dict"
save("static/typhoon.json", t)

# ── 3. 漫威票房：21:00 复核戳（status单行/四字段覆盖不追加/milestones不动） ──
b = load("static/marvel-boxoffice.json")
b["updated"] = NOW
b["movie"]["updated"] = NOW
# 数值稳定($2.52B/$959M/$1.56B/¥15.87亿)，status 与 boxOffice 四字段保持单行不动、不追加
assert "｜" not in b["movie"]["status"], "status must stay single line"
assert "\n" not in b["movie"]["boxOffice"]["worldwide"], "boxOffice must stay single line"
save("static/marvel-boxoffice.json", b)

# ── 4. changelog 三副本：头部插入 21:00 总记录（全量历史，禁截断） ──
entry = {
    "date": "2026-11-22 21:00",
    "content": "🤖 自动更新 2026-11-22 晚班21:00: 逐板复搜13板块（带当日日期+多源交叉）。FSD新增1条当日稿（每经18:01特斯拉中国官方客服回应『积极推进辅助驾驶软件准备工作』+FSD监督版20国含中国开放+Q3北美75%附带率/全球174万订阅，V15入华待官方确认）；台风21:00晚班续报（18时大风蓝警续发+天气快照21:02射阳11℃晴间多云）；漫威票房21:00复核（全球$2.52B/北美$959M/海外$1.56B/内地¥15.87亿稳定）。其余10板早午班已覆盖11-22、复搜无当日独立稿守稳未造假；天气快照已刷新；changelog三副本同步。",
}
for p in ["static/changelog.json", "data/changelog.json", "static/data/changelog.json"]:
    c = load(p)
    c.insert(0, entry)
    save(p, c)
    print(f"changelog {p}: {len(c)} 条")

print("FSD news:", len(fsd["news"]), "| typhoon feed:", len(t["feed"]), "track:", len(t["track"]))
print("OK")
