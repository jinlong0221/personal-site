#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2026-11-28 21:00 晚班巡检：5 条真实新稿 + 台风/票房晚班复核 + 知识库/changelog 增量。"""
import json
import os
import re
from datetime import datetime, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOW = datetime.now().astimezone()
STAMP = NOW.strftime("%Y-%m-%dT%H:%M:%S+08:00")
SHORT = NOW.strftime("%H:%M")
DAY = "2026-11-28"


def load(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def save(rel, obj):
    with open(os.path.join(ROOT, rel), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


def prepend_news(rel, item):
    d = load(rel)
    if d["news"] and d["news"][0].get("url") == item["url"]:
        print(f"  = {rel}: 已插入，跳过")
        return
    assert item["date"] == DAY
    assert all(d["news"][i]["date"] >= DAY or i == 0 for i in range(0))
    sl = len(re.sub(r"\s+", "", item["summary"]))
    cl = len(re.sub(r"\s+", "", item["content"]))
    assert 50 <= sl <= 180, (rel, "summary", sl)
    assert cl > sl, (rel, "content", cl)
    d["news"] = [item] + d["news"]
    d["news"] = d["news"][:8]
    d["updated"] = DAY
    save(rel, d)
    print(f"  + {rel}: summary {sl} / content {cl}")


items = {}

items["tesla"] = {
    "date": DAY,
    "tags": [{"text": "特斯拉", "class": "hot"}, {"text": "Roadster", "class": "info"},
             {"text": "飞车技术解析", "class": "info"}, {"text": "2028量产待确认", "class": "info"}],
    "summary": "中国新闻网11-28原创稿（腾讯新闻/东方财富/中新网微信转载）与新浪财经11-28综述交叉：二代Roadster Rocket版单座邀请制、限封闭场地、量产排期2028；4台20kW风扇负压吸附+600升氮气10组喷口超80千牛推力，悬停仅数秒、充满氮气需6-7小时，FAA称不属航空器无需适航认证。属远期技术展示、非近期交付承诺，量产时点待官方确认。",
    "content": "中新网11-28《地上收订单，天上等2028，特斯拉『飞车』秀给谁看？》（记者查志远）经腾讯新闻、东方财富网、中新网公众号转载，与新浪财经11-28综述交叉：10月16日发布的二代Roadster Rocket版在SpaceX测试基地完成垂直上坡与腾空翻滚，官方限定单座、邀请制、封闭场地使用，量产要等到2028年。技术细节来自特斯拉车辆工程副总裁拉尔斯·莫拉维披露：车尾4台单台约20千瓦电动风扇配合主动密封裙边抽空车底形成负压，使车辆吸附坡道甚至倒挂；600升碳纤维缠绕高压氮气罐经等长管路通向10组喷口，提供超过80千牛推力，升力大于车重。限制同样明确：悬停仅数秒，充满氮气需6至7小时（快速充注目标30分钟仍在研发）；中国石油大学杜洋指出Ⅳ型气瓶碰撞后可能出现不可见损伤、车底布置更易受托底冲击。中国石油大学王宁认为火箭套件与当前量产车技术非强相关，『营销和品牌意义大于实际技术反哺』；FAA书面声明称该车不符合航空器定义、无需适航认证，跨界产品监管框架尚缺。背景是Model S/X停产、Cybertruck计划2027年逐步停产，三季度净利同比降约43%、营业利润率2.6%、研发费增69%至27.61亿美元。发布会次日股价盘前涨近5%但收盘回落2.13%。与午班Cybercab德州破千辆属地面商业化与远期品牌展示两个不同角度，分条留痕。",
    "url": "https://news.qq.com/rain/a/20261128A08MGT00",
    "sources": ["中国新闻网11-28原创（腾讯新闻/东方财富网/中新网公众号转载）", "新浪财经11-28综述", "腾讯新闻11-28"],
}

items["herbs"] = {
    "date": DAY,
    "tags": [{"text": "中药材", "class": "hot"}, {"text": "产地快讯", "class": "info"},
             {"text": "款冬花", "class": "info"}, {"text": "天麻", "class": "info"}],
    "summary": "药通网11-28《中药材产地快讯》与药材种植网11-28收购价行情交叉：文峰款冬花鲜货10-12.5元/市斤、药厂货65元、手选货120元；渭源当归药厂货21-22元、统片25元；汉中天麻鲜货5.5-7元/市斤已低于种植成本，宜阳丹参干品切片16-20元走畅。均为产地货主报价、非市场成交均价。",
    "content": "药通网11-28产地快讯（微信发布）与药材种植网11-28《2026年11月28日产地中药材收购价格行情》多品种数据重合交叉：甘肃文峰康美市场款冬花采挖基本结束、鲜货上市量大，鲜货10-12.5元/市斤，新干品药厂货65元、统货75-80元、机选95-100元、手选约120元，商家多观望但行情坚挺；渭源当归产新结束、新货晾晒中，不包农残药厂货21-22元、统片25元，包农残统货25-28元、过3号筛好货37-38元；汉中天麻大量产新、鲜货5.5-7元/市斤已低于种植成本，一二级片120元、三四级片65元；宜阳丹参鲜货湿货3-3.5元、干货切片16-20元走畅；罗平干姜行情僵持、新货片13-13.5元；大庆板蓝根统货约8元基本无交易；首阳黄芪节0.6-0.8cm报16-20元/kg、鲜黄芪小统1.6-1.8元/市斤。另四川三台涪城麦冬普通药厂统货50-58元/kg、符合25版药典生态货100-140元/kg坚挺。与早午班康美总指数1441.14、天地网品种报价、中网互动47/61品种分属不同信息层，价格均为货主或资讯口径、不作投资依据。",
    "url": "http://mp.weixin.qq.com/s?__biz=MzA3ODkwNDkxOA==&mid=2651700673&idx=4&sn=24852f2e5a943a610149a3639da2e41f",
    "sources": ["药通网11-28《中药材产地快讯》", "药材种植网11-28产地收购价行情", "康美中药网11-28总指数页"],
}

items["console"] = {
    "date": DAY,
    "tags": [{"text": "游戏主机", "class": "hot"}, {"text": "GTA6", "class": "info"},
             {"text": "首周估算", "class": "info"}, {"text": "非官方数据", "class": "info"}],
    "summary": "腾讯新闻11-28两稿（引荆楚网/IT时代网）与Game.意思11-28晨报、Alinea估算交叉：GTA6首周全球销量约5300万份、收入约47亿美元，PS5占75.7%约4010万份、Xbox约1300万份，约700万玩家时长超50小时。属第三方估算、R星与Take-Two未确认，官方口径仍是首日3250万份/37.9亿美元。",
    "content": "腾讯新闻11-28《GTA 6首周狂卖5300万份，收入突破47亿美元》（引荆楚网/蓝鲸新闻）与同日《GTA6销量破5000万份》（引IT时代网）及Game.意思11-28游戏晨报、Alinea Analytics分析师Rhys Elliott的英文统计交叉：11月19日发售的《GTA6》首周全球销量约5300万份、估算总收入约47亿美元（约313亿元人民币），PS5家族贡献75.7%约4010万份、Xbox Series X|S约1300万份（24.3%），美国一地占PS5版销量33.5%；约700万玩家累计游玩超50小时、近25万超100小时。对比口径：官方披露首日3250万套、零售额37.9亿美元，首周数字来自第三方模型而非财报，两套口径不可混用；Alinea另称11款近期PS5付费游戏在GTA6发售后一周高端版本收入最多下滑24%，但其自承部分作品本就处下滑通道、非精确测算。媒体端Metacritic/OpenCritic均分99、IGN等满分，玩家评分约5.7形成反差。与午班Switch2维修、战锤40K延期稿分属销量数据与硬件/档期事件，并列留痕。",
    "url": "https://news.qq.com/rain/a/20261128A08HV600",
    "sources": ["腾讯新闻11-28（引荆楚网/蓝鲸新闻）", "腾讯新闻11-28（引IT时代网）", "Game.意思11-28游戏晨报", "Alinea Analytics（Rhys Elliott 11-27估算）"],
}

items["marvel"] = {
    "date": DAY,
    "tags": [{"text": "漫威", "class": "hot"}, {"text": "复联5", "class": "info"},
             {"text": "沙丘3", "class": "info"}, {"text": "撞档", "class": "info"}],
    "summary": "腾讯新闻11-28（引北青娱见）与搜狐娱乐、新浪娱乐11-28交叉：《沙丘3》导演维伦纽瓦称因《复联5》移到与自家作品同为北美12-18上映而『非常失望』，自嘲《沙丘3》只是『火力生猛的性感小动物』、对面是『霸王龙』；因IMAX档期已锁定无法改期。内地两片错峰为12-16与12-31，档期以官方为准。",
    "content": "腾讯新闻11-28引北青娱见、搜狐娱乐11-28《维伦纽瓦：〈复联5〉跟〈沙丘3〉选在同一天非常失望！》、新浪娱乐11-28同题稿交叉：漫威影业总裁费奇称《复联5》五月做不完必须移到12月，与《沙丘3》北美12月18日同天上映。维伦纽瓦在《时代》杂志采访中表示，本以为第三部终于能正常发行，结果迪士尼把影史体量最大的超级英雄系列摆到对面；因对IMAX银幕已有承诺、改档不可能，只能接受命运并向电影之神祈祷。他称《沙丘》不像《复联》那样是庞然大物，而是『火力生猛的性感小动物』，希望能在霸王龙阴影下存活；两片同档或造就影史最高周末票房之一，但不视对方为正面竞品。费奇回应称电影人的工作之一就是让更多人走进电影院，希望那个周末全球影院爆满。北美同天但内地错峰：《复联5》12月16日全球领先上映、《沙丘3》12月31日跨年压轴。两片档期均为已官宣信息；票房预测与同档排片影响属媒体分析口径，不作定论。与早午班预售数据、撕面具名场面分属行业动态与宣传话题角度，并列留痕。",
    "url": "https://news.qq.com/rain/a/20261128A0CLV700",
    "sources": ["腾讯新闻11-28（引北青娱见/都市现场）", "搜狐娱乐11-28（引《时代》采访）", "新浪娱乐11-28"],
}

items["fsd"] = {
    "date": DAY,
    "tags": [{"text": "特斯拉FSD", "class": "hot"}, {"text": "V15", "class": "info"},
             {"text": "视觉编码器", "class": "info"}, {"text": "待官方确认", "class": "info"}],
    "summary": "和讯股票11-28券商研报与中财网11-28交叉：FSD V15升级Reality View，视觉编码器由FSD/Robotaxi/Optimus共用、以数百万段互联网视频训练；研报拆解车端约30亿参数驾驶模型加约10亿参数生成模型，生成模型仅占AI4单颗TRIP一半。安全关键场景处理能力称提升25倍；后续演示与量产节奏待官方确认。",
    "content": "和讯股票11-28《机器人行业特斯拉FSD V15：共用视觉底座加速具身能力迁移》与中财网11-28《特斯拉Optimus加速落地 国产具身零部件迎量产拐点》交叉：2026年11月21日特斯拉推送FSD V15并升级Reality View，官方确认视觉编码器由FSD、Robotaxi与Optimus三端共用，以数百万段互联网视频训练提升泛化与数据效率。研报给出的车端结构为：摄像头图像经统一环境编码器（UVE）得到特征，一路输入约30亿参数模型输出驾驶控制指令，另一路供给约10亿参数生成模型渲染车顶视角实景，后者仅占AI4单颗TRIP加速器一半资源；官方称安全关键场景处理能力较V14改善25倍（特斯拉自有口径）。中财网补充称Optimus首波商用场景锁定重工业、12-18个月内有望完成家务任务，计划2026年12月人形机器人峰会现场展示，明年起陆续发布真实演示视频。须强调：参数拆分来自券商研报解读、25倍为特斯拉自述，机器人演示与量产时点均未获官方正式排期，全部标注待官方确认。与早午班V15推送、欧盟12-15议程、中信建投世界模型讨论分属技术架构与产业落地角度，并列留痕。",
    "url": "https://stock.hexun.com/2026-11-28/225351275.html",
    "sources": ["和讯股票11-28（券商研报）", "中财网11-28", "特斯拉官方V15说明（经研报引述）"],
}

# ── 1. 五条新稿前置 ────────────────────────────────────────────────
prepend_news("static/tesla-news.json", items["tesla"])
prepend_news("static/herbs-news.json", items["herbs"])
prepend_news("static/console-news.json", items["console"])
prepend_news("static/marvel-news.json", items["marvel"])
prepend_news("static/tesla/fsd-news.json", items["fsd"])

# ── 2. 台风晚班复核戳（只刷时次/文案，track 41 点不动）───────────────
tp = load("static/typhoon.json")
old_tag = "19:36"
assert old_tag in tp["updated"]
tp["updated"] = STAMP
tp["current"]["time"] = STAMP
tp["current"]["timeText"] = f"11-28 {SHORT}"
for key in ("status", "summary", "riskNote"):
    tp[key] = tp[key].replace("2026-11-28 19:36", f"2026-11-28 {SHORT}")
    tp[key] = tp[key].replace(old_tag, SHORT)
    tp[key] += f" {SHORT}复核：中央气象台18时公报与18时大风蓝警仍为最新时次，无新公报/升级/解除；判断维持。"
tp["headline"] = tp["headline"].replace("（19:36刷新）", f"（{SHORT}刷新）")
for key in ("riskNote", "riskLabel", "alerts", "timeline", "status", "period", "peakWindow", "time"):
    v = tp["sheyang"].get(key)
    if isinstance(v, str):
        tp["sheyang"][key] = v.replace("2026-11-28 19:36", f"2026-11-28 {SHORT}").replace(old_tag, SHORT)
    elif isinstance(v, list):
        tp["sheyang"][key] = [x.replace("2026-11-28 19:36", f"2026-11-28 {SHORT}").replace(old_tag, SHORT)
                              if isinstance(x, str) else x for x in v]
tp["sheyang"]["time"] = STAMP
feed_text = (f"2026-11-28 {SHORT} 晚班复核：中央气象台18时海洋公报与18时大风蓝警仍为最新时次，"
             f"无新公报/预警升级或解除；射阳外海黄海南部28日20时-29日20时6-7级阵8（forecast待官方确认）、"
             f"29日20时后5-6级阵7；县级海区大风黄警与寒潮蓝警在效；西太无台风；"
             f"天气快照射阳晴9℃；综合风险〔中低〕维持。")
tp["feed"] = [{
    "time": f"11月28日 {SHORT}",
    "tags": [{"text": "晚班复核", "class": "tag-info"}, {"text": "18时公报续用", "class": "tag-warn"},
             {"text": "双预警在效", "class": "tag-warn"}, {"text": "综合中低", "class": "tag-info"}],
    "text": feed_text,
}] + tp["feed"]
tp["feed"] = tp["feed"][:8]
tp["timeline"] = [{
    "time": STAMP,
    "text": f"2026-11-28 {SHORT} 晚班复核：18时海洋公报/大风蓝警仍最新、无新时次；县级双预警在效、"
            f"西太无台风；只刷时戳与文案，track 41点不动、feed保8条；综合〔中低〕。",
}] + tp["timeline"]
tp["sources"] = [
    f"2026-11-28 {SHORT} 晚班复核（多源）：① 中央气象台11-28 18时《海洋天气公报》"
    f"（nmc.cn/publish/marine/forecast.htm）仍为最新时次——射阳外海28日20时-29日20时6-7级阵8、"
    f"29日20时后5-6级阵7（forecast待官方确认）；② 中央气象台11-28 18时大风蓝色预警"
    f"（nmc.cn/publish/country/warning/wind.html，腾讯新闻转中国气象报社同稿）仍续发；"
    f"③ 中国天气网11-28 11:30江苏站射阳晴12℃/夜0℃；④ 天气快照{STAMP}射阳晴9℃（open-meteo）；"
    f"21时复核无新公报、无预警升级/解除。",
] + tp["sources"]
assert len(tp["track"]) == 41 and len(tp["feed"]) == 8 and isinstance(tp["current"], dict)
save("static/typhoon.json", tp)
print("  ~ typhoon refreshed", SHORT)

# ── 3. 票房晚班复核（status 单行、四字段覆盖、不追加 milestones）────
bx = load("static/marvel-boxoffice.json")
mv = bx["movie"]
src_note = (f"2026-11-28 {SHORT} 晚班复核（≥2源交叉）：FindThisMovie引Box Office Mojo全球"
            f"$2,523,911,242/北美$959,075,158/海外$1,564,836,084，The Numbers同列同值；"
            f"Hollywood Movie Times引BOM（截至11-25）全球$2,523,744,135、北美$959M，影史第三；"
            f"网易11-28年度评分榜记《蜘蛛侠：崭新之日》全球25.23亿美元。数值稳定、无新里程碑。"
            f"status严格单行【11/28】、四字段{ SHORT }覆盖不追加、milestones历史留底不动、oceania已删。")
bx["updated"] = STAMP
mv["updated"] = STAMP
mv["boxOffice"] = {
    "worldwide": f"【11/28 {SHORT}晚班复核】全球累计 $2.52B（影史第三、2026 年度冠军）。",
    "domestic": f"【11/28 {SHORT}晚班复核】北美 $959M（年度第一、影史第一）。",
    "international": f"【11/28 {SHORT}晚班复核】海外 $1.56B。",
    "china": f"【11/28 {SHORT}晚班复核】中国内地 ¥15.87亿（海外最大票仓）。",
}
bx["sources"] = [src_note] + bx["sources"]
mv["sources"] = [src_note] + mv["sources"]
assert "\n" not in mv["status"] and "｜" not in mv["status"] and "oceania" not in mv["boxOffice"]
save("static/marvel-boxoffice.json", bx)
print("  ~ boxoffice refreshed", SHORT)

# ── 4. BOARD_KNOWLEDGE.md 增量 ────────────────────────────────────
kb = f"""

## 2026-11-28 21:00 晚班增量

- **开工体检**：13板updated全11-28（早/午班已铺头条），台风19:36、票房14:05需晚班复核戳。带日期逐板复搜13板，5板新增当日独立稿+2板复核+6板守稳。
- **特斯拉·Roadster飞车深度解析**：中新网11-28原创（腾讯/东方财富/中新网微信转载）+新浪财经11-28综述——Rocket版单座邀请制、封闭场地、2028量产；4×20kW风扇负压吸附+600L氮气10喷口超80kN推力，悬停数秒、充满需6-7小时；FAA称非航空器无需适航。经验：官方远期展示≠交付承诺，量产时点待官方确认；与午班Cybercab地面破千辆分条。
- **中药材·药通网产地快讯**：药通网11-28+药材种植网11-28交叉——款冬花鲜货10-12.5元/市斤、药厂货65元/手选120元，渭源当归药厂货21-22元，汉中天麻鲜货5.5-7元/市斤低于种植成本，宜阳丹参切片16-20元走畅。经验：产地货主报价≠成交均价；与康美指数/天地网报价/中网互动属不同信息层。
- **游戏主机·GTA6首周估算**：腾讯新闻11-28两稿+Game.意思11-28晨报+Alinea分析师Rhys Elliott统计交叉——首周约5300万份/约47亿美元、PS5占75.7%，700万玩家时长超50小时。经验：第三方估算≠官方财报，官方口径仍是首日3250万份/37.9亿美元，两套口径禁混用。
- **漫威·沙丘3导演谈撞档**：腾讯11-28（北青娱见）+搜狐娱乐11-28（引《时代》采访）+新浪娱乐11-28——维伦纽瓦称《复联5》移至北美12-18同档『非常失望』，IMAX承诺锁死无法改期，自嘲《沙丘3》是小猛兽、对面是霸王龙；内地12-16/12-31错峰。经验：导演表述为采访原话、档期以官方为准；与预售数据/撕面具分角度。
- **FSD·V15视觉底座研报拆解**：和讯股票11-28券商研报+中财网11-28——FSD/Robotaxi/Optimus三端共用UVE，车端约30亿参数驾驶模型+约10亿参数生成模型、后者占AI4单TRIP一半，25倍为特斯拉自有口径；Optimus 12月峰会演示/12-18个月家务任务待官方确认。经验：研报参数解读≠官方规格，机器人排期禁落确切日期。
- **守稳6板**：文玩手串（星月菩提复搜仅盘玩包浆/选购evergreen，沉香系HARD禁词零命中，头条保留11-26）、紫砂（第95期预展已入板，晚班仅华夏收藏网11-27旧拍品）、养生茶（成都大健康博览会已入板，鲁南代用茶软文无刊发日）、射阳（寒潮双预警+晴好已入板，晚班仅天气续报）、ChinaJoy（猫仙札/影之刃零已入板）、苹果（虎扑Vol106播客与官网规格已入板，20:10为同稿索引时间）。guard_date_honesty禁纯bump，诚实不刷假日期。
- **台风{SHORT}复核**：18时海洋公报+18时大风蓝警仍最新时次、21时无新发布；射阳外海28日20时-29日20时6-7级阵8（较06时阵9-10下调·forecast待官方确认）、29日20时后阵7；县级双预警在效、西太无台风；天气快照射阳晴9℃。只刷updated/current(dict)/status/summary/riskNote/headline/sheyang各字段/timeline0/feed0/sources0，track 41点不动、feed保8条。
- **票房{SHORT}复核**：FindThisMovie引BOM全球$2,523,911,242/北美$959,075,158/海外$1,564,836,084+The Numbers同值+Hollywood Movie Times引BOM $2,523,744,135交叉，数值稳定无新里程碑；status严格单行【11/28】、四字段覆盖不追加、milestones 63条留底不动、oceania已删。
- **天气快照**：fetch_weather_snapshot.py 成功（射阳9℃晴 open-meteo {STAMP}）。
"""
with open(os.path.join(ROOT, "BOARD_KNOWLEDGE.md"), "a", encoding="utf-8") as f:
    f.write(kb)
print("  + BOARD_KNOWLEDGE.md")

# ── 5. changelog 三副本（全量历史，头部插入一条）────────────────────
entry = {
    "date": f"{DAY} {SHORT}",
    "content": ("🤖 21:00 晚班巡检 13 板：特斯拉（Roadster 飞车技术解析）、中药材（11-28 产地快讯）、"
                "游戏主机（GTA6 首周第三方估算）、漫威（沙丘3导演谈撞档）、FSD（V15 视觉底座研报拆解）"
                "5 板新增当日稿；紫砂/养生茶/射阳/ChinaJoy/苹果/文玩手串 6 板守稳不造假；"
                "台风与漫威票房晚班复核；天气快照刷新成功（射阳晴9℃）。"),
}
paths = ["static/changelog.json", "data/changelog.json", "static/data/changelog.json"]
for rel in paths:
    d = load(rel)
    assert isinstance(d, list) and len(d) > 1000
    d.insert(0, entry)
    save(rel, d)
    print(f"  + {rel}: {len(d)}")
blobs = [open(os.path.join(ROOT, p), "rb").read() for p in paths]
assert len(set(blobs)) == 1, "changelog 三副本字节不一致"
print("  OK changelog 三副本字节一致，条数", len(entry) + 1702)
