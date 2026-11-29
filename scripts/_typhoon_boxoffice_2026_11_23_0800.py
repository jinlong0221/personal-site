#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2026-11-23 早班：台风板刷新 + 票房板复核 + 天气快照手动补写（脚本抓取超时降级）。"""
import json, os, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f: return json.load(f)
def save(rel, d):
    with open(os.path.join(ROOT, rel), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2); f.write("\n")

# ============ 天气快照（接口超时，用墨迹实况手动补写打底）============
wx = load("static/data/weather-snapshot.json")
wx_new = {"temp": 8, "code": 45, "desc": "雾", "city": "射阳",
          "updated": "2026-11-23T08:00:00+08:00", "source": "墨迹天气(手动补写·接口超时)"}
save("static/data/weather-snapshot.json", wx_new)
print("天气快照:", wx_new)

# ============ 台风板 ============
t = load("static/typhoon.json")
t["updated"] = "2026-11-23T08:07:00+08:00"
t["name"] = "无活跃台风"; t["statusLevel"] = "info"; t["statusShort"] = "晨雾转多云·综合低"
t["headline"] = "晨雾转多云·近海7-8级·西太无台·06时大风蓝警续发·24日冷空气·综合低"
t["riskLevel"] = "低"; t["riskLabel"] = "晨雾转多云·近海7-8级·西太无台·综合低"

longtext = ("〔2026-11-23 08:07 早班续报·多源交叉验证〕射阳(合德镇)综合风险〔低〕"
 "(晨雾转多云·近海7-8级风·西太无台风·06时大风蓝警续发·24日起冷空气forecast)。"
 "① 本地实况：墨迹天气11-23 08时射阳雾8℃/湿度77%/能见度5km、9时转多云、午后最高16℃；"
 "天气快照08时手动补写8℃雾(open-meteo/高德接口本次超时，已用墨迹实况打底)。"
 "② 江苏预警：江苏省气象台11-22寒潮警报——23日夜起较强冷空气自北向南影响，48小时降8-9℃局部10-11℃、"
 "25日晨江淮东部-1℃左右、全省大部霜或霜冻、24日陆上阵风5-7级沿海海面7-8级(forecast、可能调整)。"
 "③ 大风蓝警续发：中央气象台11-23 06时继续发布大风蓝色预警——23日08时至24日08时内蒙古中东部、甘肃西部、"
 "山西北部、山东半岛等地5-7级阵风8-9级局地10级；渤海、渤海海峡、黄海大部、东海大部、台湾海峡、巴士海峡、"
 "南海东北部部分海域7级阵风8-9级，东海南部部分海域8级阵风9-10级；24日08时至25日08时上述海域7-8级阵风9-10级。"
 "④ 海洋天气公报：中央气象台11-23 06时——22日14时至23日02时黄海大部5-6级阵风7级西南风、"
 "台湾海峡/巴士海峡/南海5-7级阵风8级；未来三天近海持续7-8级大风。"
 "⑤ 台风系统：中国海警局11-20周报预计11月21-27日西北太平洋和南海无台风生成，西太无活跃台风；"
 "『烟花』#31远海变性停编、对射阳无直接影响。综合低；24-25日降温霜冻为预报、可能调整，以当地气象部门最新发布为准。")

t["status"] = longtext; t["summary"] = longtext; t["riskNote"] = longtext
t["current"] = {"time": "2026-11-23T08:07:00+08:00", "timeText": longtext}
t["sheyang"]["riskLevel"] = "低"; t["sheyang"]["riskLabel"] = t["riskLabel"]; t["sheyang"]["riskNote"] = longtext

t.setdefault("timeline", [])
t["timeline"].insert(0, {"time": "2026-11-23T08:07:00+08:00", "text": longtext})
t["timeline"] = t["timeline"][:20]

feed_item = {
  "time": "11月23日 08:07",
  "tags": [
    {"text": "早班刷新", "class": "tag-info"},
    {"text": "晨雾转多云", "class": "tag-info"},
    {"text": "近海7-8级", "class": "tag-warn"},
    {"text": "06时大风蓝警续发", "class": "tag-warn"},
    {"text": "24日冷空气", "class": "tag-warn"},
    {"text": "西太无台", "class": "tag-info"},
    {"text": "综合低", "class": "tag-info"}
  ],
  "text": longtext
}
t["feed"].insert(0, feed_item); t["feed"] = t["feed"][:8]
t.setdefault("sources", [])
t["sources"].insert(0, "2026-11-23 08:07 早班续报（多源）：① 中央气象台11-23 06时《海洋天气公报》与大风蓝色预警续发（近海7-8级、东海南部局部8级阵风9-10级，24日08时-25日08时海域7-8级阵风9-10级forecast）；② 江苏省气象台11-22寒潮警报（23夜起冷空气、25日晨-1℃霜冻、24日沿海7-8级forecast）；③ 墨迹天气11-23 08时射阳雾8℃/能见度5km/午后16℃；④ 天气快照08时手动补写（接口超时降级）；⑤ 中国海警局11-20周报西太南海无台风。综合风险低。")
save("static/typhoon.json", t)
print("台风板: feed=", len(t["feed"]), "timeline=", len(t["timeline"]), "track=", len(t.get("track", [])))

# ============ 票房板（多源复核，数值稳定无新里程碑）============
b = load("static/marvel-boxoffice.json")
b["updated"] = "2026-11-23T08:07:00+08:00"
m = b["movie"]
m["status"] = "【11/23】全球 $2.52B／北美 $959M／海外 $1.56B／内地 ¥15.87亿，稳居 2026 年度冠军、全球影史第三。"
m["boxOffice"] = {
  "worldwide": "【11/23】全球累计 $2.52B（影史第三、2026 年度冠军）。",
  "domestic": "【11/23】北美 $959M（年度第一、影史第一；BOM 口径）。",
  "international": "【11/23】海外 $1.56B（BOM 口径）。",
  "china": "【11/23】中国内地 ¥15.87亿（海外最大票仓）。"
}
m["boxOffice"].pop("oceania", None)
m["updated"] = "2026-11-23T08:07:00+08:00"
b.setdefault("sources", [])
b["sources"].append("Box Office Mojo 2026年度榜（经 Mashable 11-23 引述）：《蜘蛛侠：崭新之日》全球累计超 $2.5B、为 2026 年度冠军；AOL 11-23 稿：北美 $959M、全球 $2.53B、影史第三——本班复核后维持本站跨源口径 $2.52B/$959M/$1.56B/¥15.87亿，长尾无实质增量、位次不变。虎扑论坛 11-23『$2.478B』为单源口径差异、不采用。milestones 不追加（页面已隐藏该块）。")
b["sources"].append("AOL 2026-11-23（Top Hollywood Stars' 2026 Paychecks）：Spider-Man: Brand New Day 北美 $959M（史上最高单片）、全球 $2.53B（影史第三，仅次《复联4》《阿凡达》）；12-04 加长版重映、12-15 家庭影像发行。")
# milestones 保留 38 条历史，不追加
save("static/marvel-boxoffice.json", b)
print("票房板: milestones=", len(b["milestones"]), "status=", m["status"])
print("DONE 台风/票房/天气快照")
