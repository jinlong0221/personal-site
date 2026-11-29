# -*- coding: utf-8 -*-
import json, os

ROOT = "/Users/chenjinlong/陈金龙/代码与脚本/个人知识网站/hugo-site"

# ---------- APPLE ----------
ap = os.path.join(ROOT, "static/apple-news.json")
d = json.load(open(ap, encoding="utf-8"))
news = d["news"]

new_a = {
    "date": "2026-11-09",
    "tags": ["苹果", "iPhone 18", "iPhone 18e", "爆料", "待官方确认"],
    "summary": "iPhone 18 与 18e 被曝共用机身模具（代号 Taycan 与 Nevera），均配 4430mAh 钢壳电池，较 iPhone 17 的 3671mAh 提升约 20%、较 17e 的 4005mAh 提升约 10%；18e 砍掉副摄、去掉 U2 超宽带芯片以拉开定位（爆料，待官方确认）。",
    "content": "太平洋科技、网易、Mashable 2026 年 11 月 9 日报道（多源交叉确认）：近日网络流传 iPhone 18 标准版与 iPhone 18e 的 X 光内部拆解图，两款机型内部代号分别为 Taycan（对应标准版）与 Nevera（对应 18e）。从 AXI 影像看，两机主板、电池、MagSafe 线圈位置高度重合，苹果或采用共用部分机身模具方案以优化供应链、压低生产成本。两机均配备 4430mAh 钢壳电池，较 iPhone 17 的 3671mAh 提升约 20%、较 iPhone 17e 的 4005mAh 提升约 10%，主要得益于取消实体 SIM 卡槽、重新设计扬声器与线性马达结构腾出空间。影像层面，iPhone 18 标准版保留后置双摄、模组较上代缩小，18e 仅保留单颗广角、原超广角位以塑料填充件占位；苹果还可能在 18e 主板上移除 U2 超宽带芯片，以此与标准版拉开功能差距。以上均来自供应链/爆料图，非苹果官方信息，最终配置以发布会为准。",
    "url": "https://mobile.pconline.com.cn/2185/21851908.html",
    "sources": [
        "太平洋科技 2026-11-09《苹果玩新套路!iPhone18与18e共用模具,还将安排4430mAh电池》",
        "网易 2026-11-09《iPhone 18/18e同时曝光,这回变化有点大》",
        "Mashable ME 2026-11-09《Factory X-ray leak verifies iPhone 18 specs: Battery upgrades and thermal sheets》"
    ]
}
new_b = {
    "date": "2026-11-09",
    "tags": ["苹果", "iPhone 18", "摩根大通", "交付跟踪"],
    "summary": "摩根大通发布 iPhone 18 系列可用性第 9 周追踪：Pro 系列交付时间快速正常化、Pro Max 较上周下降 7 天，iPhone Duo 交付持续至明年 1 月底；维持苹果增持评级、目标价 355 美元。",
    "content": "网易、格隆汇 2026 年 11 月 9 日报道（据格隆汇梳理）：摩根大通发布苹果 iPhone 18 系列产品可用性第 9 周追踪更新，旨在通过监测交付时间变化推断供需状况与需求强度。核心判断：Pro 系列交付时间快速正常化，表明供应不受限制；Pro Max 交付时间较此前下降 7 天，但相对去年同期仍高 1 天，反映高价位机型需求坚挺，收入增长或受此支撑；iPhone Duo 交付日期基本不变、仍持续至明年 1 月底，分析师认为在供应爬坡更清晰前苹果可能维持当前交付节奏。评级方面，摩根大通维持苹果增持（Overweight）评级，目标价 355 美元，同时提示 iPhone Duo 供应瓶颈持续的风险。",
    "url": "https://www.163.com/dy/article/LB9MFI7505198ETO.html",
    "sources": [
        "网易 2026-11-09《摩根大通:苹果高端机型需求支撑增长预期,维持增持评级》（格隆汇）"
    ]
}
d["news"] = [new_a, new_b] + news
d["news"] = d["news"][:8]
d["updated"] = "2026-11-09"
json.dump(d, open(ap, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("apple updated ->", d["updated"], "news count:", len(d["news"]))

# ---------- TESLA ----------
tp = os.path.join(ROOT, "static/tesla-news.json")
d = json.load(open(tp, encoding="utf-8"))
news = d["news"]
t1 = {
    "date": "2026-11-09",
    "tags": ["特斯拉", "进博会", "Cybercab", "本土化"],
    "summary": "特斯拉亮相第九届进博会，展出无方向盘踏板的赛博无人驾驶电动车（已在美国商业运营、无安全员车队累计行驶约 500 万公里）、人形机器人与 Model Y 高性能版；上海超级工厂零部件本土化率达 98%，截至三季度全球累计交付超千万辆。",
    "content": "文汇报、网易 2026 年 11 月 9 日报道（经交叉确认）：特斯拉携多款创新产品亮相第九届进博会，展示智能出行与人工智能领域新技术及本土化制造成果。本次展出赛博无人驾驶电动车（无方向盘、无踏板）、人形机器人、Model Y 高性能版及车型爆炸件。其中赛博无人驾驶电动车已在美国投入商业运营，无安全员自动驾驶车队累计行驶约 500 万公里、运行表现稳定；人形机器人可适配生活与工业多场景，企业正持续迭代其实操能力。作为深耕中国市场的缩影，特斯拉持续深化本土化布局，目前上海超级工厂零部件本土化率达 98%，工厂空间优先保障生产制造，并携手中国供应商联合研发车型舒适化配置、实现本土创新成果反哺全球市场。截至 2026 年三季度，特斯拉全球累计交付车辆超千万辆。",
    "url": "https://www.163.com/dy/article/LBAFTMMI05506BEH.html",
    "sources": [
        "文汇报 2026-11-09《进博时光|特斯拉携多款创新产品亮相第九届进博会,本土化率达98%》（网易转载）",
        "so.html5.qq.com 2026-11-09 同题报道"
    ]
}
t2 = {
    "date": "2026-11-09",
    "tags": ["特斯拉", "Robotaxi", "Cybercab", "圣安东尼奥"],
    "summary": "特斯拉 11 月 9 日将 Robotaxi 服务扩展至得州圣安东尼奥（与 Waymo 同场竞争），此前已在奥斯汀、达拉斯、休斯顿等地运营；马斯克同日称将于 2027 年年中前后逐步停产赛博越野旅行车、把产能转向增产赛博出租车。",
    "content": "每日经济新闻、Yahoo Finance 2026 年 11 月 9 日报道（经交叉确认）：特斯拉于 11 月 9 日通过 X 平台宣布，将 Robotaxi 服务扩展至得克萨斯州圣安东尼奥，当地时间周一早 5 点起开放，使其进入又一座得州城市，与 Alphabet 旗下 Waymo 直接竞争；Waymo 已在圣安东尼奥运营无人驾驶 Jaguar I-Pace 与 Zeekr RT 车辆。特斯拉 Robotaxi 此前已在奥斯汀（注册自动驾驶车辆超 400 辆）、达拉斯、沃斯堡（24 辆）、休斯顿、迈阿密（5 辆）及佛州的迈阿密、奥兰多运营，并在旧金山湾区以 charter 许可开展有人驾驶网约车。另据每日经济新闻，马斯克日前在社交平台表示，将于 2027 年年中前后逐步停止生产赛博越野旅行车（Cybertruck），把产能用于增产赛博出租车（Cybercab）；该调整标志企业战略重心向 Robotaxi 生态迁移，催化线控底盘与高阶智驾产业链预期。",
    "url": "https://kuaibao.qq.com/s/20261109A0351Z00?refer=cp_1009",
    "sources": [
        "每日经济新闻 2026-11-09《汽车早参：日产辟谣虚假召回短信；特斯拉将增产赛博出租车》",
        "Yahoo Finance / el-fondo 2026-11-09《Tesla expands its robotaxi service to San Antonio》",
        "piqmarkets 2026-11-09 同题报道"
    ]
}
d["news"] = [t1, t2] + news
d["news"] = d["news"][:8]
d["updated"] = "2026-11-09"
json.dump(d, open(tp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("tesla updated ->", d["updated"], "news count:", len(d["news"]))

# ---------- MARVEL BOXOFFICE ----------
mp = os.path.join(ROOT, "static/marvel-boxoffice.json")
d = json.load(open(mp, encoding="utf-8"))
bo = d["movie"]["boxOffice"]
bo["worldwide"] = (
    "【11/09 21:00 晚班复核】复搜（Box Office Mojo 2026-11-09 年度榜刷新）确认《蜘蛛侠：崭新之日》全球累计 $2,521,214,671（约$2.521B，较 11/05 口径 $2,519,512,338 微增约 $1.7M、属第15周末后长尾自然增长），与 The Numbers 10/29 口径 $2,519,458,878 同区间、数值稳定；北美 $958,944,095（约$958.9M 年度第一）、海外 $1,562,270,576（约$1.562B）、中国内地约¥15.87亿（约2.36亿美元，海外最大票仓）维持不动。稳居全球影史第三（次于《复联4》≈$2.939B、《阿凡达》≈$2.924B）、2026 全球年度冠军、北美影史第一；影片数字版已上线、4K UHD/Blu-ray/DVD 实体版 12/15 发行。本次为晚班例行复核 + BOM 11/09 刷新确认。\n"
    + bo["worldwide"]
)
bo["domestic"] = (
    "【11/09 21:00 晚班复核】Box Office Mojo 2026-11-09 年度榜刷新确认《蜘蛛侠：崭新之日》北美累计 $958,944,095（约$958.9M，年度第一），较 11/05 口径 $958,886,996 微增约 $57K、对应第15周末长尾自然衰减；全球约 $2.521B、海外 $1,562,270,576、中国内地约¥15.87亿维持不动。稳居北美影史第一、全球影史第三、2026 全球年度冠军；数值与位次自 10/07 起稳定，本次为晚班例行复核。\n"
    + bo["domestic"]
)
bo["international"] = (
    "【11/09 21:00 晚班复核】复搜（Box Office Mojo 2026-11-09）确认《蜘蛛侠：崭新之日》海外累计 $1,562,270,576（约$1.562B，= 全球 $2,521,214,671 − 北美 $958,944,095），较 11/05 口径 $1,560,735,770 微增约 $1.53M、属长尾自然增长；北美 $958,944,095、中国内地约¥15.87亿维持。稳居全球影史第三、2026 全球年度冠军、北美影史第一；本次为晚班例行复核。\n"
    + bo["international"]
)
bo["china"] = (
    "【11/09 21:00 晚班复核】复搜确认《蜘蛛侠：崭新之日》中国内地约¥15.87亿（约2.36亿美元，海外最大票仓）维持不动，影片数字版已上线、4K UHD/Blu-ray/DVD 实体版 12/15 发行；全球 $2.521B、北美 $958.9M、海外 $1.562B 数值稳定。本次为晚班例行复核。\n"
    + bo["china"]
)
d["movie"]["status"] = (
    "【11/09 21:00 晚班复核】复搜（BOM 11/09 刷新）确认全球 $2,521,214,671／北美 $958,944,095／海外 $1,562,270,576，长尾稳定；中国内地约¥15.87亿。稳居全球影史第三、2026 全球年度冠军、北美影史第一。\n"
    + d["movie"]["status"]
)
new_ms = "【11/09 21:00 晚班复核】复搜（Box Office Mojo 2026-11-09 年度榜刷新 + The Numbers 10/29 同区间）确认《蜘蛛侠：崭新之日》全球累计 $2,521,214,671（约$2.521B，较 11/05 口径微增约$1.7M、长尾自然增长）、北美 $958,944,095（约$958.9M 年度第一）、海外 $1,562,270,576（约$1.562B）、中国内地约¥15.87亿，数值与位次自 10/07 起稳定、无实质增量；稳居全球影史第三（次于《复联4》≈$2.939B、《阿凡达》≈$2.924B）、2026 全球年度冠军、北美影史第一；影片数字版已上线、4K/BD 实体版 12/15 发行。本次为晚班例行复核 + BOM 11/09 刷新确认。"
d["movie"]["milestones"].insert(0, new_ms)
d["milestones"].insert(0, new_ms)
d["updated"] = "2026-11-09T21:00:00+08:00"
d["movie"]["updated"] = "2026-11-09T21:00:00+08:00"
json.dump(d, open(mp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("marvel-boxoffice updated ->", d["updated"])
print("  worldwide:", bo["worldwide"][:40])
print("  domestic:", bo["domestic"][:40])
print("  international:", bo["international"][:40])
