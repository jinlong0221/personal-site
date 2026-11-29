# -*- coding: utf-8 -*-
import json

BASE = "/Users/chenjinlong/陈金龙/代码与脚本/个人知识网站/hugo-site/"

# ---------- 1. 养生茶新增三台麦冬大会 ----------
p = BASE + "static/health-tea-news.json"
d = json.load(open(p, encoding="utf-8"))
assert d["news"][0]["summary"].startswith("经济参考报11-26"), "头条非寿仙谷稿，中止以防重复"
new = {
    "date": "2026-11-26",
    "tags": [
        {"text": "药食同源", "class": "hot"},
        {"text": "麦冬产业", "class": "info"},
        {"text": "多源交叉", "class": "info"},
    ],
    "summary": "三台县政府网11-26、中国中药协会与三台发布11-26稿交叉：第五届药食同源发展大会暨首届麦冬产业大会11月26日在四川绵阳三台县开幕，会期25至27日。会上发布《麦冬药食同源研究与应用》新书，5个产学研项目集中签约，覆盖种植、精深加工、新药研发与海外注册。三台麦冬种植超9万亩、全产业链年产值突破60亿元。",
    "content": "三台县人民政府网11-26刊发《从卖原料到做产品 三台麦冬迈向现代产业高地》、中国中药协会会议通知（会期11月25至27日）与三台发布公众号11-26《汇聚全国智慧、赋能麦冬产业……今日在三台隆重启幕》多源交叉：由中国中药协会主办的第五届药食同源发展大会暨首届麦冬产业大会11月26日在四川绵阳三台县潼禧云晶酒店开幕，绵阳市副秘书长李武恃、三台县县长李韦、中国中药协会常务副会长吴宪致辞。开幕环节发布《麦冬药食同源研究与应用》新书，并集中签约5个产学研项目——中国农科院农产品加工所与三台县政府签麦冬、生猪精深加工战略框架协议，新荷花中药饮片签麦冬全产业项目战略合作协议，湖南易能生物与代代为本签麦冬经典名方新药3.0开发，中国食品发酵工业研究院与绿盛合作社签药食同源原料液态发酵技术及功效评价，成都中医药大学李敏教授与群禾中药材签生脉胶囊欧盟保健品注册申报。三台是「中国麦冬之乡」，种植面积9.2万余亩、产量占全国70%以上、出口占全国80%以上，全产业链年产值突破60亿元；2024年8月麦冬纳入药食同源目录后，代用茶、汤料包、麦冬饮料等食品化产品加速落地。聚焦药食同源消费品、与中药材行情分板。",
    "url": "https://www.santai.gov.cn/stxrmzf/c111343/202611/79ff7d6130904a859ead4ff72b89c256.shtml",
    "sources": ["三台县人民政府网11-26", "中国中药协会会议通知（会期11/25-27）", "三台发布公众号11-26『今日隆重启幕』"],
}
print("养生茶 summary字数=", len(new["summary"]), " content字数=", len(new["content"]))
d["news"] = [new] + d["news"][:7]
json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("养生茶 news条数=", len(d["news"]))

# ---------- 2. 台风复核戳 22:06 ----------
p = BASE + "static/typhoon.json"
t = json.load(open(p, encoding="utf-8"))
TS = "2026-11-26T22:06:00+08:00"
newsum = (
    "〔2026-11-26 22:06 晚班复核·多源交叉验证〕射阳(合德镇)综合风险〔中低〕维持（新一轮冷空气27日下午起影响·28日海区7-9级阵风·"
    "中央台18时大风蓝警续发+18时海洋公报·西太无台风）。22:06 复核：18时两起预警/公报仍为最新时次，无新升级；"
    "天气快照22:00射阳晴12℃；数值与结论较21:38无实质变化，仅刷新复核戳，track 41点历史定位不动。"
)
t["updated"] = TS
t["status"] = newsum
t["summary"] = newsum
t["riskNote"] = newsum
t["headline"] = "冷空气27日下午起影响射阳·28日海区7-9级阵风·29晨0℃·18时大风蓝警续发·西太无台风·综合中低（22:06复核）"
t["riskLabel"] = "冷空气在途·28日海区阵风增强·综合中低"
t["statusShort"] = "冷空气在途"
t["statusLevel"] = "warn"
t["riskLevel"] = "中低"
t["current"] = {
    "time": TS,
    "timeText": "22:06 晚班复核·冷空气在途",
    "lat": None,
    "lon": None,
    "intensity": "无活跃台风",
    "intensityShort": "无活跃台风",
    "pressure": "—",
    "pressureShort": "—",
}
t["sheyang"]["riskLevel"] = "中低"
t["sheyang"]["riskLabel"] = "晴好回暖·冷空气27日影响·综合中低"
t["sheyang"]["riskNote"] = newsum
tl = t["timeline"][0]
tl["time"] = TS
tl["text"] = newsum
fd = {
    "time": "11月26日 22:06",
    "tags": [
        {"text": "晚班复核", "class": "tag-info"},
        {"text": "18时预警续发", "class": "tag-warn"},
        {"text": "冷空气在途", "class": "tag-warn"},
        {"text": "综合中低", "class": "tag-info"},
    ],
    "text": "〔2026-11-26 22:06 晚班复核〕射阳综合风险〔中低〕维持：中央气象台18时大风蓝警+18时海洋公报仍为最新时次，27日20时-28日20时黄海大部7-8级阵风9-10（射阳外海在列·forecast），29日晨0℃；天气快照22:00射阳晴12℃、西太无台风。无实质增量，仅刷新复核戳。",
}
t["feed"] = [fd] + [f for f in t["feed"] if f.get("time") != "11月26日 21:38"][:7]
t["sources"] = [
    "2026-11-26 22:06 晚班复核（多源）：① 中央气象台11-26 18时《海洋天气公报》(nmc.cn)与18时大风蓝色预警(m.nmc.cn)仍为最新时次；② 射阳天气快照22:00(open-meteo)晴12℃；③ 早午班盐城气象台/中国天气网/墨迹多源结论一致；西太无台风。数值稳定无实质增量，仅刷新复核戳，track 41点不动。"
] + t["sources"][:7]
json.dump(t, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("台风 updated=", t["updated"], " feed=", len(t["feed"]), " track=", len(t["track"]))

# ---------- 3. 票房复核戳 22:06 ----------
p = BASE + "static/marvel-boxoffice.json"
b = json.load(open(p, encoding="utf-8"))
m = b["movie"]
assert m["status"].startswith("【11/26】"), "票房status非11/26，中止"
b["updated"] = TS
m["status"] = "【11/26】全球 $2.52B／北美 $959M／海外 $1.56B／内地 ¥15.87亿，稳居 2026 年度冠军、全球影史第三。"
bo = m["boxOffice"]
bo["worldwide"] = "【11/26 22:06复核】全球累计 $2.52B（影史第三、2026 年度冠军）。"
bo["domestic"] = "【11/26 22:06复核】北美 $959M（年度第一、影史第一）。"
bo["international"] = "【11/26 22:06复核】海外 $1.56B。"
bo["china"] = "【11/26 22:06复核】中国内地 ¥15.87亿（海外最大票仓）。"
if "oceania" in bo:
    del bo["oceania"]
b["sources"] = [
    "22:06 晚班复核（数值稳定·多源交叉）：Box Office Mojo 2026全球榜列本片 $2,523,147,515／北美 $959,006,311／海外 $1,564,141,204；The Numbers 列全球 $2,521,329,852／北美 $959,059,276／海外 $1,562,270,576；维基百科2026 in film列 $2,523,911,242、2026年度冠军、影史第三。三源口径一致，无新里程碑。status严格单行【11/26】、四字段22:06覆盖不追加、milestones历史留底不动、oceania已删。"
] + b["sources"][:7]
json.dump(b, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("票房 updated=", b["updated"], " status=", m["status"])
