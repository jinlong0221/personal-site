#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2026-11-23 21:00 晚班：漫威/养生茶新增当日稿 + 台风续报 + 票房复核 + 天气快照 + changelog 三副本。"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def save(rel, d):
    with open(os.path.join(ROOT, rel), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
        f.write("\n")


# ============ 天气快照（脚本抓取超时，WebFetch 直取 open-meteo API 21:00 实况）============
wx = load("static/data/weather-snapshot.json")
wx_new = {"temp": 12, "code": 3, "desc": "阴", "city": "射阳",
          "updated": "2026-11-23T21:00:00+08:00", "source": "open-meteo"}
save("static/data/weather-snapshot.json", wx_new)
print("天气快照:", wx_new)

# ============ 漫威（11-23 19:08 晚间爆料稿，前置+截 8）============
mv = load("static/marvel-news.json")
marvel_new = {
    "date": "2026-11-23",
    "tags": [{"text": "复联5", "class": "tag-info"},
             {"text": "开场爆料", "class": "tag-warn"},
             {"text": "待官方确认", "class": "tag-warn"}],
    "summary": "腾讯新闻11-23 19:08与虎扑/新浪娱乐交叉：今晚爆料账号放出约1分半动画，称是《复联5》开场前十分钟——托比蜘蛛侠率X战警出场、万磁王/金刚狼/死侍登场；同日网传两版终极预告描述，上线时点各源说法不一（待官方确认）。",
    "content": "腾讯新闻11-23 19:08《复联5开场片段疑曝光！阵容炸裂 史上从未有过的同框》、腾讯新闻同日《网传〈复仇者联盟：毁灭日〉的终极预告片描述被泄露》与虎扑11-23 13:01《漫威电影〈复仇者联盟5〉发布新正式预告》、新浪娱乐11-23《三美队同框具体剧情》交叉：今晚知名漫威爆料账号MyTimeToShineHello放出约1分半动画，称呈现《复仇者联盟5：毁灭之日》开场前十分钟情节——托比·马奎尔版蜘蛛侠面对一众X战警、在民众注视下捍卫宇宙不被对撞摧毁，并称万磁王、蜘蛛侠、金刚狼与死侍在开场登场、提醒别期待所有X战警角色出场；该账号曾精准爆料三虫同框、旺达黑化，但本次动画并非官方画面、开场剧情未经证实。同日网传两版终极预告文字描述（含史蒂夫/雷神/神奇先生大战毁灭博士、夜行者/野兽/哨兵等），其中『托比虫与金刚狼并肩』被指可信度低；虎扑称新预告已上线、新浪娱乐描述三美队同框与蚁人称呼梗，但腾讯新闻当晚稿仍称预告或於今晚至明晨发布，上线时点各源说法不一。以上均属爆料/网传，档期12-16内地/12-18北美与片长口径以漫威官方为准（待官方确认）。",
    "url": "https://news.qq.com/rain/a/20261123A0DGYI00",
    "sources": ["腾讯新闻", "虎扑", "新浪娱乐"]
}
assert len(marvel_new["summary"].replace(" ", "")) <= 180
assert len(marvel_new["content"]) > len(marvel_new["summary"])
mv["news"] = [marvel_new] + mv["news"][:7]
save("static/marvel-news.json", mv)
print("漫威 news:", len(mv["news"]), "summary_len:", len(marvel_new["summary"]))

# ============ 养生茶（11-23 20:39 中新网晚稿，前置+截 8）============
ht = load("static/health-tea-news.json")
tea_new = {
    "date": "2026-11-23",
    "tags": [{"text": "食药物质", "class": "tag-info"},
             {"text": "科普展览", "class": "tag-info"},
             {"text": "合规提示", "class": "tag-warn"}],
    "summary": "中新网上海11-23 20:39与中国网/新京报11-23交叉：上海社区今日办『食药物质』科普展，专家提醒药食同源不等同药品、106种目录物质非泡水即安全；国家自然博物馆『本草厨房』特展同日报道，百年野山参与106种基原标本亮相（展至2027年5月）。",
    "content": "中国新闻网上海站11-23 20:39（记者陈静）《『食药物质』科普主题展览进社区》、中国新闻网总网11-23同稿、中国网11-23《『药食同源特展』在国家自然博物馆开幕》与新京报11-23《百年野山参、大型肉桂标本亮相》多源交叉：11月23日，上海杨浦区大桥社区卫生服务中心举行『食药物质』主题展览与科普讲座，上海市中医文献馆专家张晶滢强调药食物质兼具食养作用但不等同药品、不可替代药物治疗，高血压/糖尿病等慢病患者及孕妇老人儿童需谨慎；现行食药物质目录共106种，作为普通食品原料时标签宣传不得明示暗示治疗功效，作保健食品原料须按保健食品管理。专家石云提醒5年以内人参可作食物、5年以上视为中药材，湿热阴虚火旺者慎用人参；中心计划探索在家庭医生签约中纳入贵细药材使用问询。另据中国网/新京报11-23报道，国家自然博物馆与国家中医药博物馆11月22日联合主办『本草厨房——药食同源特展』，以琥珀板封存展示106种药食同源物质基原标本，展出百年陈皮、百年阿胶、百年野山参与广东肇庆大型肉桂标本，展期至2027年5月9日。两馆侧重科普与消费认知，非中药材行情（待官方口径以卫健委公告为准）。",
    "url": "https://www.sh.chinanews.com.cn/shms/2026-11-23/151454.shtml",
    "sources": ["中国新闻网", "中国网", "新京报"]
}
assert len(tea_new["summary"].replace(" ", "")) <= 180
assert len(tea_new["content"]) > len(tea_new["summary"])
ht["news"] = [tea_new] + ht["news"][:7]
save("static/health-tea-news.json", ht)
print("养生茶 news:", len(ht["news"]), "summary_len:", len(tea_new["summary"]))

# ============ 台风（21:00 晚班续报，只刷时戳字段，track 41 点不动）============
t = load("static/typhoon.json")
longtext = (
    "〔2026-11-23 21:00 晚班续报·多源交叉验证〕射阳(合德镇)综合风险〔中低〕"
    "(本地寒潮蓝警+海区大风黄警在效·23夜-24日陆上6-7级/海区8-9级偏北大风·25日晨-1到0℃霜冻·西太无台风)。"
    "① 本地预警(在效)：射阳县气象台11-23 09:19寒潮蓝警(23-25日48小时降8-10℃、25日晨-1到0℃、陆上6-7级/海区8-9级)"
    "与09:38海区大风黄警(23夜-24日海区8-9级阵风)；盐城市09:13/09:26、江苏省09:06同步在效。"
    "② 晚班核心增量：中央气象台11-23 18时《海洋天气公报》与大风蓝警续发——23日20时至24日20时渤海、渤海海峡、"
    "黄海大部、东海、台湾海峡、巴士海峡、南海北部与北部湾7级阵风8-9级，东海南部、台湾海峡、巴士海峡、南海东北部局部"
    "8-9级阵风10-11级；24日20时至25日20时黄海北部中部、东海南部、台湾海峡、巴士海峡、南海中北部等7级阵风8-9级、局部"
    "8-9级阵风10-11级；25日20时至26日20时减弱为5-7级。未来4-7天11月26日夜至30日白天黄海大部/东海大部/南海大部"
    "6-8级阵风9级、台湾海峡7-8级阵风9级、巴士海峡增至8-9级阵风10级(forecast、可能调整)。"
    "③ 海浪警报：国家海洋预报台11-23上午发布海浪蓝色警报，23日夜至24日上午渤海、黄海出现2.5-3.5米大浪区，"
    "山东北部/东部近岸2-2.8米中浪到大浪(澎湃新闻11-23引央视新闻)。"
    "④ 21时实况：墨迹天气11-23 21时射阳霾10℃/湿度60%/能见度5000m/体感5℃，22时转多云、夜间7℃；"
    "天气快照21时12℃阴(open-meteo，接口超时改由API直取)。"
    "⑤ 台风系统：西太无活跃台风，『烟花』#31远海变性停编、对射阳无直接影响。综合中低；"
    "26-30日海区大风与24-25日降温霜冻均为预报、可能调整，以当地气象部门最新发布为准。")

stamp = "2026-11-23T21:00:00+08:00"
t["updated"] = stamp
t["status"] = longtext
t["summary"] = longtext
t["riskNote"] = longtext
t["headline"] = "寒潮蓝警+海区黄警在效·18时近海7-9级阵风10-11级·25日晨霜冻·海浪蓝警·综合中低"
t["statusShort"] = "寒潮大风在效·综合中低"
t["riskLabel"] = "寒潮蓝警+海区黄警在效·降温8-10℃·综合中低"
t["riskLevel"] = "中低"
t["statusLevel"] = "warn"
t["current"] = {"time": stamp, "timeText": longtext}
t["sheyang"]["riskLevel"] = "中低"
t["sheyang"]["riskLabel"] = "寒潮蓝警+海区黄警在效·降温8-10℃·综合中低"
t["sheyang"]["riskNote"] = longtext
t["sheyang"]["time"] = stamp
t["timeline"] = [{"time": stamp, "text": longtext}] + t["timeline"][:11]
t["feed"] = [{
    "time": "11月23日 21:00",
    "tags": [{"text": "晚班续报", "class": "tag-info"},
             {"text": "寒潮蓝警在效", "class": "tag-warn"},
             {"text": "18时大风蓝警", "class": "tag-warn"},
             {"text": "海浪蓝警", "class": "tag-warn"},
             {"text": "西太无台", "class": "tag-info"},
             {"text": "综合中低", "class": "tag-warn"}],
    "text": longtext
}] + t["feed"][:7]
t["sources"] = [
    "2026-11-23 21:00 晚班续报（多源）：① 中央气象台11-23 18时《海洋天气公报》（nmc.cn/中国天气网双源：近海7级阵风8-9级、东海南部/台湾海峡/巴士/南海东北部8-9级阵风10-11级；26夜-30日6-8级阵风9级forecast）；② 腾讯新闻11-23转中国气象报社18时大风蓝警续发；③ 澎湃新闻11-23引央视新闻国家海洋预报台海浪蓝警（23夜-24上午渤海黄海2.5-3.5米大浪）；④ 射阳县气象台09:19寒潮蓝警/09:38海区大风黄警在效；⑤ 墨迹21时射阳霾10℃能见度5km；⑥ 天气快照21时12℃阴(open-meteo API直取)；⑦ 海警局周报西太无台。综合中低。",
] + t["sources"][:9]
assert len(t["track"]) == 41
save("static/typhoon.json", t)
print("台风 updated:", t["updated"], "track:", len(t["track"]), "feed:", len(t["feed"]))

# ============ 漫威票房（21:00 复核时戳，status 单行不动、四字段覆盖不追加、milestones 不追加）============
b = load("static/marvel-boxoffice.json")
b["updated"] = stamp
b["movie"]["updated"] = stamp
assert "；" not in b["movie"]["status"] and "重映" not in b["movie"]["status"]
src = ("21:00 晚班复核（票房数值稳定无实质增量）：FilmiBeat 11-23《2026好莱坞票房前十》列《蜘蛛侠：崭新之日》"
       "全球约 $2.52B、年度冠军；Yahoo新加坡11-23 GTA6对比稿引 $2.5B、中华网11-23年度榜 25.21 亿美元、"
       "腾讯新闻11-23演员片酬稿称全球破 25 亿美元，与站内 $2.52B/$959M/$1.56B/¥15.87亿 一致。"
       "status 严格单行【11/23】、四字段各单行覆盖不追加、milestones 38条历史留底不追加、oceania 已删。")
b["sources"] = [src] + b["sources"][:11]
save("static/marvel-boxoffice.json", b)
print("票房 updated:", b["updated"], "milestones:", len(b["milestones"]))

# ============ changelog 三副本（全量历史，头部插 21:00 总记录）============
entry = {
    "date": "2026-11-23 21:00",
    "content": "🤖 自动更新 2026-11-23 21:00 晚班：全量巡检13板块，新增2条当日晚间稿——漫威（19:08爆料账号1分半《复联5》开场动画+两版终极预告网传，未官宣待确认）、养生茶（20:39中新网上海食药物质科普展+国家自然博物馆本草厨房特展，106种目录）；台风21:00续报（18时海洋天气公报近海7-9级阵风10-11级+海浪蓝警+射阳21时霾10℃，综合中低）；蜘蛛侠票房21:00复核数值稳定（$2.52B）。特斯拉/中药材/文玩/紫砂/主机/FSD/射阳/ChinaJoy/苹果早午班已覆盖11-23，晚班复搜无独立新稿合法沿用。天气快照：脚本抓取超时，改由 open-meteo API 直取21时射阳12℃阴打底、source 保持合法白名单。守卫全绿后推送触发部署。"
}
paths = ["static/changelog.json", "data/changelog.json", "static/data/changelog.json"]
base = load(paths[0])
assert all(len(load(p)) == len(base) for p in paths)
for p in paths:
    d = load(p)
    d = [entry] + d
    save(p, d)
print("changelog 三副本条数:", [len(load(p)) for p in paths])
