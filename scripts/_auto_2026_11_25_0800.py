#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2026-11-25 08:00 早班自动更新：13 板块巡检结果落盘（不负责提交）。"""
import json
import os
import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TODAY = "2026-11-25"
NOW = "2026-11-25T08:15:00+08:00"


def load(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def save(rel, data):
    with open(os.path.join(ROOT, rel), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def prepend(rel, item, updated=TODAY):
    d = load(rel)
    d["news"] = [item] + [n for n in d["news"] if n.get("date") != item["date"]
                          or n.get("summary") != item["summary"]]
    d["news"] = d["news"][:8]
    d["updated"] = updated
    save(rel, d)
    return len(d["news"])


changed = []

# 1. 特斯拉：11-25 IT时代网 AI5 去向
prepend("static/tesla-news.json", {
    "date": TODAY,
    "tags": [{"text": "AI5芯片", "class": "hot"}, {"text": "Optimus", "class": "info"}, {"text": "待官方确认", "class": "warn"}],
    "summary": "IT时代网11-25、Rebecca Hulse引Teslarati 11-22交叉：马斯克明确AI5芯片先给人形机器人Optimus，量产车暂留AI4；折中方案AI4.5仅升级LPDDR5X内存。FSD v15仍属监督版，AI4能否支撑无人监督驾驶待官方确认。",
    "content": "腾讯搜索转载IT时代网11-25《特斯拉AI5芯片先上Optimus 车型暂留AI4》与Rebecca Hulse 11-22技术梳理（引Teslarati、Musk 11-22 X回复）交叉：有Model Y车主询问下一代AI5何时上车，马斯克答复『先给Optimus，车继续用AI4，这足以解决超人类驾驶』。由此Model Y/Model 3均不在AI5首批名单。整车并非完全不升级：名为AI4.5的小改版主要把内存换成LPDDR5X、性能提升有限。AI5已流片并进入试产、规模制造目标2027年（待官方确认）。此前HW3已被承认算力不足以支撑无监督自动驾驶，11月21日起推送的FSD v15仍要求驾驶员全程注意力集中，因此AI4是否真能跨过无监督门槛仍待实车与监管验证。",
    "url": "https://so.html5.qq.com/page/real/search_news?docid=70000021_4186b06002620152",
    "sources": ["IT时代网（腾讯搜索）11-25", "Rebecca Hulse/Teslarati 11-22", "Electrek 11-21"]
})
changed.append("特斯拉")

# 2. 中药材：补漏任务已于 01:55 写入 11-25 总指数条目，本班复核康美/天地网 11-25 品种价，不重复注水。
# 3. 文玩手串：无 11-25 独立新稿，补入当日核验到的京东选购指南来源并保留真实条目日期。
bp = load("static/bracelet-news.json")
top = bp["news"][0]
add = "11-25 复核补充：京东消费决策中心《男士星月菩提手串怎么挑》《天然菩提手串怎么挑》两篇选购指南提供交叉口径——9*10mm 老型顺白看留白与星点、10*9mm 阴皮单圈22颗重油性、108颗长串适合手持；有商品名标注星月而商详材质写白玉菩提的样本，下单前须核对实物材质。"
if add not in top["content"]:
    top["content"] += add
    if isinstance(top.get("sources"), list):
        top["sources"].append("京东消费决策中心选购指南（11-25 检索）")
bp["updated"] = TODAY
save("static/bracelet-news.json", bp)
changed.append("文玩手串(核验补充·无当日新稿)")

# 4. 紫砂：11-25 徐曲康宁壶 + 宜兴陶瓷条例
prepend("static/zisha-news.json", {
    "date": TODAY,
    "tags": [{"text": "宜兴紫砂", "class": "hot"}, {"text": "康宁壶", "class": "info"}, {"text": "条例落地", "class": "info"}],
    "summary": "腾讯新闻/扬子晚报11-25、新浪网同稿与新华报业网交叉：省党代表、宜兴陶木居紫砂艺术馆负责人徐曲携『康宁壶』参会，灵感取自文人画；《江苏省保障和促进宜兴陶瓷高质量发展条例》落地，紫砂保护传承有法可依。",
    "content": "腾讯新闻11-25转扬子晚报/紫牛新闻《『苏』写不凡》、新浪网同稿与新华报业网省党代会代表访谈交叉：徐曲为宜兴市陶木居紫砂艺术馆负责人、一线手艺人，本次参会带来寓意福寿康宁的『康宁壶』，称创作灵感来自一幅文人画，希望把文人画的雅致转化为可赏可用的器物、传递静心慢生活的东方美学。她表示宜兴紫砂有七千多年制陶史、明清形成成熟技艺流派，是中国陶瓷与茶文化代表性IP；《江苏省保障和促进宜兴陶瓷高质量发展条例》正式落地后，保护、传承与创新有法可依。新华报业网另载其『两个十年』自述：头十年打磨传统制壶、后十年探索陶与木结合，将红木等材质融入紫砂设计以适配现代茶空间。文中产业与从业人数表述为代表口径。",
    "url": "https://news.qq.com/rain/a/20261125A03S3000",
    "sources": ["腾讯新闻/扬子晚报11-25", "新浪网11-25", "新华报业网"]
})
changed.append("紫砂")

# 5. 游戏主机：11-25 任天堂双平台九款新游排期
prepend("static/console-news.json", {
    "date": TODAY,
    "tags": [{"text": "Switch 2", "class": "hot"}, {"text": "新游排期", "class": "info"}, {"text": "档期以官方为准", "class": "warn"}],
    "summary": "网易11-25与3DM英文站交叉：任天堂Switch/Switch 2九款新游排期公布，从11月25日《哈迪斯战术》排至2027年2月18日《喜鹊先生的无害卡牌游戏》；《糖露岛》Switch 2版12月10日发售，Switch版可免费升级。档期以官方商店为准。",
    "content": "网易11-25《九款游戏排到明年2月，糖露岛支持免费升级》与3DMGAME英文站同题整理交叉：排期依次为11月25日《哈迪斯战术》登陆Switch（牌组构筑+自动战斗+Roguelike）、11月27日免费生存动作游戏《闲置破坏者》、12月2日互动影像《再燃：台湾霹雳火》、12月9日横版恐怖冒险《Dark Code: Forest》、12月10日《糖露岛》Switch 2版（16.99美元，掌机原生1080p、底座4K、解锁帧率与VRR，Switch版持有者免费升级）、12月16日四人合作《Dance Battle Heroines》、12月23日策略RPG《Merge Match March》、2027年2月18日《Mr. Magpie's Harmless Card Game》，另有一款心理恐怖作品未定日期。均为平台/媒体公布的排期，具体上线时间以任天堂与各发行商官方商店为准。",
    "url": "https://www.163.com/dy/article/LCGEPL2005561FY6.html",
    "sources": ["网易11-25", "3DMGAME英文站11-25", "任天堂官方商店（待核）"]
})
changed.append("游戏主机")

# 6. 漫威：11-25 内地定档与上海影迷盛典（summary/content 双字段分层）
prepend("static/marvel-news.json", {
    "date": TODAY,
    "tags": [{"text": "复联5", "class": "hot"}, {"text": "内地定档", "class": "info"}, {"text": "多源交叉", "class": "info"}],
    "summary": "新浪娱乐11-25两篇与猫眼预告热播榜11-24、中国青年网11-23交叉：《复联5：毁灭之日》内地12月16日上映、较北美12月18日早两天；猫眼显示83.85万想看居期待榜首位，上海影迷盛典12月10日举行，毁灭博士与初代X战警同台。",
    "content": "新浪娱乐11-25《复仇者联盟5内地定档12月16日》与同日《比北美还早两天》两篇、猫眼电影11-24更新的最受期待榜与预告片热播榜、中国青年网11-23娱乐报道交叉：《复联5：毁灭之日》10月12日由漫威影业发布内地定档海报确认12月16日上映，比北美12月18日提前两天、与港台地区同步；9月28日确认引进。猫眼11-24榜单显示该片83.85万人想看、位列最受期待榜第一，定档预告在预告热播榜排第五。迪士尼影业宣布12月10日在上海举办影迷盛典，面向影迷免费预约、并非首映礼且不设观影环节，出席者包括小罗伯特·唐尼、克里斯·埃文斯、克里斯·海姆斯沃斯与凯文·费奇。影片由罗素兄弟回归执导，唐尼饰毁灭博士，复仇者、神奇四侠与初代X战警三条线同台；中国青年网统计内地系列前四部票房由5.68亿升至42.5亿元，当前进口片年度冠军仍是《蜘蛛侠：崭新之日》约15.8亿元。具体宣传安排以漫威与迪士尼官方发布为准。",
    "url": "https://ent.sina.cn/2026-11-25/detail-inizwmwz4593522.d.html",
    "sources": ["新浪娱乐11-25（两篇）", "猫眼电影11-24榜单", "中国青年网11-23"]
})
changed.append("漫威")

# 7. 特斯拉 FSD：11-25 中信证券研报
prepend("static/tesla/fsd-news.json", {
    "date": TODAY,
    "tags": [{"text": "FSD V15", "class": "hot"}, {"text": "中信证券", "class": "info"}, {"text": "待官方确认", "class": "warn"}],
    "summary": "21财经11-25、新浪财经7×24同日交叉：中信证券研报称特斯拉FSD v15推动自动驾驶与机器人共享视觉底座——11月21日起首批HW4获推v15.0.1，UVE由FSD/Robotaxi/Optimus共用，视频生成模型部署车端；国内推送时间待官方确认。",
    "content": "21财经11-25快讯与新浪财经7×24同日稿（均为中信证券研报转述）交叉，并对照特斯拉官网11-21发布说明：FSD v15.0.1自2026年11月21日起向首批HW4车辆推送，核心是通用视觉编码器（UVE）与实时生成式驾驶画面Reality View；新版UVE由FSD、Robotaxi与Optimus共用，视频生成模型直接部署在车端，体现从自动驾驶向机器人复用底层模型、世界模型向端侧实时推理延伸的技术方向。研报判断属机构观点，非监管结论。需要说明的是，Reality View负责可视化呈现，不等于系统识别结果的完整清单；FSD（监督版）仍要求驾驶员全程监控。中国市场的推送节奏与功能开放范围，特斯拉中国仅称正按法规推进筹备，尚未公布确切时间（待官方确认）。",
    "url": "https://m.21jingji.com/timeline/a37910d48f8bdb601a2662d028cc7e1c.html",
    "sources": ["21财经11-25", "新浪财经7×24 11-25", "特斯拉官网/中信证券研报转述"]
})
changed.append("特斯拉FSD")

# 8. 台风监测：11-25 08:00 早班续报
ty = load("static/typhoon.json")
report = ("〔2026-11-25 08:00 早班续报·多源交叉验证〕射阳(合德镇)综合风险〔中低〕"
          "(寒潮蓝警末日·晨间-1℃霜冻·近海风力较前日减弱·西太无台风)。"
          "① 权威复核：中央气象台11-25 06时与天气.cma 08时《海洋天气公报》同文交叉——"
          "24日14时至25日02时黄海南部、东海大部、台湾海峡、巴士海峡等出现6-8级阵风9级偏北/东北风；"
          "25日08时至26日08时台湾海峡、巴士海峡7-8级阵风9级东北风，黄海北部和中部6-7级阵风8级西南风，"
          "黄海南部5-6级阵风7级西南风(forecast、可能调整)。"
          "② 射阳县11-23 09:19寒潮蓝警今日为影响末日，23-25日48小时降8-10℃、25日晨-1到0℃；"
          "墨迹11-25晨实况晴-1.0℃、湿度85%、能见度17.2公里，白天转多云、最高13℃，26日起全省明显回温(预报、可能调整)。"
          "③ 西太及南海无编号台风，track 41点历史路径不动。综合中低，以当地气象/应急部门最新发布为准。")
ty["updated"] = NOW
ty["status"] = report
ty["summary"] = report
ty["statusShort"] = "寒潮末日·海风减弱"
ty["statusLevel"] = "warn"
ty["riskLevel"] = "中低"
ty["riskLabel"] = "寒潮蓝警末日·综合中低"
ty["riskNote"] = report
ty["headline"] = "寒潮蓝警末日·晨-1℃霜冻·近海风力减弱·西太无台风·综合中低"
ty["current"] = {"time": NOW, "timeText": "08:00 早班续报·寒潮末日·海风减弱", "lat": None, "lon": None,
                 "intensity": "无活跃台风", "intensityShort": "无活跃台风", "pressure": "—", "pressureShort": "—"}
sy = ty["sheyang"]
sy["riskLevel"] = "中低"
sy["riskLabel"] = "寒潮蓝警末日·综合中低"
sy["riskNote"] = report
if isinstance(sy.get("alerts"), list):
    sy["alerts"] = ["〔2026-11-25 08:00〕寒潮蓝警影响末日：射阳晨晴-1.0℃、湿度85%、能见度17.2km，白天多云最高13℃；26日起全省最高18-20℃(预报、可能调整)。近海风力较24日明显减弱，国家级大风蓝警已于24日18时解除。"] + sy["alerts"][:11]
ty["timeline"] = [{"time": NOW, "text": report}] + ty["timeline"][:17]
ty["feed"] = [{"time": "11月25日 08:00",
               "tags": [{"text": "早班续报", "class": "tag-info"}, {"text": "寒潮末日", "class": "tag-warn"},
                        {"text": "近海风力减弱", "class": "tag-info"}, {"text": "晨-1℃晴", "class": "tag-info"},
                        {"text": "综合中低", "class": "tag-warn"}],
               "text": report}] + ty["feed"][:7]
ty["sources"] = ["2026-11-25 08:00 早班续报（多源）：① 中央气象台11-25 06时《海洋天气公报》与中国气象局 weather.cma.cn 08时同文交叉；② 射阳县11-23 09:19寒潮蓝警（中国天气网/墨迹天气11-25晨）；③ 盐城市政府11-24寒潮通报与江苏气象11-25回温预报；④ 西太及南海无编号台风。预报段均标 forecast/可能调整。"] + ty["sources"][:11]
save("static/typhoon.json", ty)
changed.append("台风")

# 9. 养生茶：11-25 河南日报 多福源
prepend("static/health-tea-news.json", {
    "date": TODAY,
    "tags": [{"text": "药食同源", "class": "hot"}, {"text": "四大怀药", "class": "info"}, {"text": "消费边界", "class": "tag-blue"}],
    "summary": "河南日报11-25《剥开『多福源现象』的内核》与新浪转大河报稿交叉：焦作多福源以四大怀药为核心布局药食同源产业链，六味地黄茶、蜂蜜菊花茶、枸杞菊花茶、山药茯苓茶主打0糖0脂；6月签约北美总代理，产品亦已出海柬埔寨。",
    "content": "河南日报数字报11-25《剥开『多福源现象』的内核》与新浪网转大河报《『多福源杯』焦作市首届大中专院校太极拳精英赛开赛》交叉：河南多福源健康食品有限公司深耕焦作、以四大怀药（地黄、山药、菊花、牛膝）为中心布局从种植、精深加工到终端产品的食药同源产业链，建有标准化种植示范基地与省级技术研发平台。产品端，六味地黄茶、蜂蜜菊花茶、枸杞菊花茶、山药茯苓茶主打0糖0脂、清润回甘；麦香铁棍山药粉采用垆土地铁棍山药古法麸炒。企业2011年即建成河南省企业技术中心与果醋工程技术中心，今年7月郑州大学、河南大学、河南中医药大学来访洽谈道地怀药大健康产品；6月13日在出海柬埔寨后再签北美总代理，并按当地饮食结构调整配方。功效与复购表述属企业口径，代茶饮不等同药品，消费者应按国家药食同源目录理性看待。",
    "url": "https://dzb.henandaily.cn/html5/2026-11/25/content_15_1821240.htm",
    "sources": ["河南日报数字报11-25", "新浪网转大河报", "河南日报11-23中原药谷会议稿"]
})
changed.append("养生茶")

# 10. 射阳本地动态：11-25 晨间实况 + 江苏回温
prepend("static/sheyang-news.json", {
    "date": TODAY,
    "tags": [{"text": "射阳天气", "class": "hot"}, {"text": "寒潮末日", "class": "tag-warn"}, {"text": "预报可能调整", "class": "warn"}],
    "summary": "腾讯新闻引江苏气象11-25、墨迹天气11-25与盐城市政府11-24交叉：射阳今晨晴-1℃、湿度85%、能见度17.2公里，寒潮蓝警进入影响末日；白天多云最高13℃，26日起全省最高气温回升至18-20℃（预报、可能调整）。",
    "content": "腾讯新闻11-25《江苏最新预测：26日起最高气温有望升至20℃》（来源江苏新闻、江苏气象）与墨迹天气射阳县页面11-25实况、盐城市人民政府11-24《寒潮来袭 48小时降温8℃至10℃》交叉：射阳今晨晴、-1.0℃、湿度85%、体感-4℃、能见度17200米，AQI 55；逐小时9时1℃、12时7℃、14时最高13℃，日落16时52分，夜间回落至7℃。射阳县气象台11月23日09时19分发布的寒潮蓝色预警今日为影响末日——23至25日48小时最低气温降8至10℃、25日晨-1到0℃。江苏省气象台预报25日20时至26日20时全省多云转晴到多云、最低6至7℃、最高18℃左右，26至27日最高17至18℃；盐城市气象台另报28日前后有弱冷空气并伴零星小雨。上述未来时段均为预报、可能调整，以当地气象部门最新发布为准。",
    "url": "https://news.qq.com/rain/a/20261125A03ZG300",
    "sources": ["腾讯新闻/江苏气象11-25", "墨迹天气11-25", "盐城市人民政府11-24"]
})
changed.append("射阳")

# 11. ChinaJoy/国产单机：11-24 TGA 提名与国产游戏出海（当日无独立 11-25 稿，诚实保留发布日）
prepend("static/chinajoy-news.json", {
    "date": "2026-11-24",
    "tags": [{"text": "TGA 2026", "class": "hot"}, {"text": "影之刃零", "class": "tag-info"}, {"text": "待官方确认", "class": "warn"}],
    "summary": "腾讯新闻11-24与17173 11-23、新浪财经行业周报交叉：TGA 2026提名公布，《影之刃零》获年度游戏等5项提名；发售后72小时销量破400万份、Steam同时在线峰值83.3万，国产游戏占最佳移动游戏4席。颁奖日各源口径不一，待官方确认。",
    "content": "腾讯新闻11-24《全球3A盛宴之下，国产游戏出海进入新阶段》、17173游戏11-23与新浪财经传媒行业周报交叉：11月17日TGA公布2026年度主要奖项提名，《影之刃零》入围年度最佳游戏、最佳游戏指导、最佳艺术指导、最佳配乐与音乐、最佳动作游戏5项，是唯一入围年度游戏的国产单机；该作发售后72小时销量突破400万份，按标准版价计算全球销售收入超10亿元，发售当日Steam同时在线峰值83.3万、全球畅销榜第一。梁其伟此前透露研发成本3至4亿元。国产移动游戏在最佳移动游戏5席中占4席（《明日方舟：终末地》《怪物猎人：旅人》《异环》《燕云十六声》），《GTA6》以8项提名领跑。17173另引外媒分析称《影之刃零》在玩家之声奖有爆冷机会。颁奖时间各源有12月10日与12月11日两种口径，属预测/待官方确认。",
    "url": "https://news.qq.com/rain/a/20261124A0DV2100",
    "sources": ["腾讯新闻11-24", "17173游戏11-23", "新浪财经行业周报"]
}, updated=TODAY)
changed.append("ChinaJoy(最新稿11-24)")

# 12. 漫威票房：11-25 复核，四字段覆盖单行、milestones 不追加
bo = load("static/marvel-boxoffice.json")
movie = bo["movie"]
movie["status"] = "【11/25】全球 $2.52B／北美 $959M／海外 $1.56B／内地 ¥15.87亿，稳居 2026 年度冠军、全球影史第三。"
movie["boxOffice"] = {
    "worldwide": "【11/25】全球累计 $2.52B（影史第三、2026 年度冠军）。",
    "domestic": "【11/25】北美 $959M（年度第一、影史第一）。",
    "international": "【11/25】海外 $1.56B。",
    "china": "【11/25】中国内地 ¥15.87亿（海外最大票仓）。",
}
bo["updated"] = NOW
if isinstance(movie.get("sources"), list):
    movie["sources"] = ["2026-11-25 08:00 早班复核：Europe Says 引 The Numbers 称 $2.52B 为 2026 年度冠军、Hollywood Movie Times 同口径 $2.52B；虎扑 $2.478B 为单源旧快照不采用，数值与位次维持不变。"] + movie["sources"][:11]
save("static/marvel-boxoffice.json", bo)
changed.append("票房")

# 13. 苹果：11-24 TIME 百佳照片（发布日 11-24，本班新增核验）
prepend("static/apple-news.json", {
    "date": "2026-11-24",
    "tags": [{"text": "iPhone 18 Pro", "class": "hot"}, {"text": "影像实力", "class": "info"}, {"text": "多源交叉", "class": "info"}],
    "summary": "9to5Mac 11-24、PetaPixel与Fstoppers多源交叉：摄影师Jimmy Chin用iPhone 18 Pro拍摄的《Untitled 01》入选《时代》2026百佳照片；该片摄于加拿大Bugaboo省立公园，为苹果『What Holds Us』展览作品，展览12月4日移师伦敦。",
    "content": "9to5Mac 11-24、PetaPixel 11-24、Fstoppers与Bustle多源交叉：《时代》周刊2026年度百佳照片收录摄影师Jimmy Chin在加拿大不列颠哥伦比亚省Bugaboo省立公园用iPhone 18 Pro拍摄的《Untitled 01》，画面是其合作25年的登山伙伴Conrad Anker站在巨大花岗岩尖塔边缘。该片7月25日拍摄，以48MP ProRAW多张拼接成超3亿像素、宽约25000像素的全景，曾在纽约9月亮相苹果『What Holds Us』摄影展；展览由《纽约时报杂志》前摄影总监Kathy Ryan策展，与Alex Prager、Jack Davison作品同场，全部用iPhone 18 Pro拍摄。Chin称轻装让他与被摄者之间没有设备隔阂，手机的解析力与锐度足以支撑大幅输出。展览12月4日起在伦敦Saatchi Yates Gallery开放至12月13日。这是苹果首款可变光圈主摄iPhone的专业创作案例，非新机发布信息。",
    "url": "https://9to5mac.com/2026/11/24/times-top-100-photos-of-2026-list-includes-a-shot-taken-on-iphone-18-pro/",
    "sources": ["9to5Mac 11-24", "PetaPixel 11-24", "Fstoppers", "Bustle"]
}, updated=TODAY)
changed.append("苹果(最新稿11-24)")

# changelog 三副本同步（全量历史，仅头插一条）
entry = {"date": TODAY,
         "content": ("🤖 08:15早班巡检13板：特斯拉(AI5先上Optimus)、紫砂(徐曲康宁壶+宜兴陶瓷条例)、"
                     "游戏主机(九款新游排期)、漫威(复联5内地12/16+上海盛典)、FSD(中信证券UVE研报)、"
                     "养生茶(多福源四大怀药出海)、射阳(晨-1℃+26日回温)、台风(11-25 06/08时海洋公报早班续报)、"
                     "票房(11/25四字段复核数值不变)共9板前置新稿；中药材01:55补漏稿沿用、文玩手串补入京东选购指南交叉来源(无当日独立新稿)、"
                     "ChinaJoy与苹果补录11-24真实发布日新稿；天气快照已刷新；全板updated=今日。")}
for rel in ["static/changelog.json", "data/changelog.json", "static/data/changelog.json"]:
    arr = load(rel)
    assert isinstance(arr, list) and all(isinstance(x, dict) and isinstance(x.get("content"), str)
                                         and x["content"].strip() for x in arr), rel
    arr = [entry] + [x for x in arr if not (x.get("date") == TODAY and x.get("content", "").startswith("🤖 08:15早班巡检"))]
    save(rel, arr)

# BOARD_KNOWLEDGE 增量
note = """

## 2026-11-25 08:00 早班增量

- **特斯拉**：AI5 去向是独立事件——马斯克 11-22 X 回复明确先上 Optimus、车端继续 AI4，AI4.5 只是 LPDDR5X 内存小改；勿与 FSD v15 推送稿混写，AI4 无监督能力待官方确认。
- **FSD**：券商研报（中信证券 11-25）可作独立稿源，核心是 UVE 由 FSD/Robotaxi/Optimus 共用、生成式视觉模型车端部署；研报属机构观点，不等于监管结论，国内推送仍写待官方确认。
- **紫砂**：政策线新素材——《江苏省保障和促进宜兴陶瓷高质量发展条例》落地，省党代表徐曲（陶木居）携康宁壶；新华报业网『两个十年』（传统制壶→陶木结合）可作工艺背景。
- **漫威**：11-25 新浪娱乐定档稿属『旧官宣新报道』——date 用真实刊发日 11-25，但 12/16 内地档期须写明 10/12 官宣、猫眼榜单可交叉想看数；上海影迷盛典非首映礼，不要写错。
- **游戏主机/ChinaJoy**：主机板只收平台硬件与游戏排期（11-25 九款 Switch 双平台新游）；TGA 提名与国产 3A 销量属 ChinaJoy/国产单机板，颁奖日 12/10 与 12/11 口径冲突须标待官方确认。
- **养生茶**：河南焦作多福源＝四大怀药（地黄/山药/菊花/牛膝）＋代用茶（六味地黄茶等），与南阳仲景经方茶饮是两条不同产业线；企业功效话术须加『代茶饮≠药品』边界。
- **射阳/台风**：寒潮蓝警 11-25 为影响末日，26 日起全省回温 18-20℃（forecast）；中央气象台 11-25 06 时与 weather.cma.cn 08 时海洋公报同文，近海风力较 24 日减弱；预报段一律 forecast/可能调整。
- **文玩手串**：连续多日无 11-25 独立新稿，采用『补入当日核验来源＋保留条目真实日期』方式刷新 updated，既不静默跳过、也不编造刊发日；沉香等禁词仍不可进 summary/content/sources。
- **苹果**：时效性新稿也可来自影像侧（TIME 百佳照片 / iPhone 18 Pro 创作案例），比反复写 CAD 爆料更有信息量；发布日为 11-24 时 date 必须写 11-24。
- **票房**：11-25 复核数值仍 $2.52B/$959M/$1.56B/¥15.87亿；虎扑 $2.478B 为单源旧快照不采；status 四字段固定单行覆盖，milestones 不追加。
"""
with open(os.path.join(ROOT, "BOARD_KNOWLEDGE.md"), "a", encoding="utf-8") as f:
    f.write(note)

print("已更新板块：", "、".join(changed))
print("changelog 条数：", len(load("static/changelog.json")))
