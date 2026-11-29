#!/usr/bin/env python3
# 2026-11-29 21:00 晚班自动更新（临时脚本，不进交付）
import json, os, re, copy

ROOT = "/Users/chenjinlong/陈金龙/代码与脚本/个人知识网站/hugo-site"
TODAY = "2026-11-29"
STAMP = "2026-11-29T21:03:08+08:00"
TIME_TEXT = "11-29 21:03"

def path(rel):
    return os.path.join(ROOT, rel)

def load(rel):
    with open(path(rel), encoding="utf-8") as f:
        return json.load(f)

def save(rel, obj):
    with open(path(rel), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")

def prepend(news, items, limit=8):
    out = list(news) + list(items)
    return out[:limit]

def zh_len(s):
    return len(re.sub(r"\s+", "", str(s or "")))

entries = {}

entries["static/tesla-news.json"] = [{
    "date": TODAY,
    "tags": [{"text": "特斯拉", "class": "hot"}, {"text": "SpaceX合并", "class": "info"},
             {"text": "马斯克", "class": "info"}, {"text": "待官方确认", "class": "warn"}],
    "summary": "央视财经11-29（腾讯新闻转载）与凤凰网科技、腾讯新闻周末要闻同日交叉：SpaceX与特斯拉合并谈判进入实操阶段，双方设五人特别委员会、聘高盛与摩根士丹利任顾问；马斯克称SpaceX远期市值或达全球经济百万倍，无时间表，条款未定、待官方确认。",
    "content": "腾讯新闻11-29转央视财经、凤凰网科技11-29深度稿与腾讯新闻11-29周末要闻三源交叉：① 合并谈判据媒体披露已设五人特别委员会协商交易条件，高盛、摩根士丹利等任财务顾问，双方希望年底前敲定协议；换股模型仍在搭建，条款未谈妥，须经股东表决与监管审查，尚未官宣。② 马斯克11-26在X发文称，若人类实现多行星生存并捕获哪怕百万分之一太阳能，SpaceX远期市值可达2026年全球经济规模（IMF口径约128万亿美元）的约100万倍；截至11-27收盘SpaceX市值约1.8万亿美元，相当于约7100万倍。他本人承认难度极大、未给时间表与可证伪路径。③ 凤凰网科技拆解协同逻辑：特斯拉现金流承接航天资本开支、星链订阅对冲汽车周期、AI推理/芯片/热管理底座共用、Terafab晶圆厂共同出资。④ 特斯拉11-27收盘约400美元、涨5.22%。以上均为谈判进展与设想，交易与市值目标均待官方确认。",
    "url": "https://news.qq.com/rain/a/20261129A04XFT00",
    "sources": ["央视财经（腾讯新闻11-29转载）", "凤凰网科技11-29", "腾讯新闻11-29周末要闻"]
}]

entries["static/herbs-news.json"] = [{
    "date": TODAY,
    "tags": [{"text": "中药材", "class": "hot"}, {"text": "产地快讯", "class": "info"},
             {"text": "猪苓", "class": "info"}, {"text": "白术", "class": "info"}],
    "summary": "药通网11-29《今日视点》第240期与安国药市网同日产地快讯交叉：猪苓产新价格平稳、汉中统货约80元／大统100元，亳州辛集二年生白术采挖基本结束、行情平稳，陵川黄芩走动不快、潞党参中条约70元价稳，嵩县桔梗新货量小、去皮统条20至22元。",
    "content": "药通网11-29《中药材今日视点》第240期（王一帆整理）与安国药市网11-29《产地中药材收购价格行情》（综合药通网、中药材天地网）同日交叉：① 猪苓正值产新，汉中产区小统货70元、统货80元、大统100元，今年产量不大但库存拖累、市场人气低落，短期振荡为主。② 亳州辛集二年生白术采挖基本结束、干品大量上市，一年生陆续采挖、上货偏少，商家关注度高、货源正常消化，行情平稳。③ 山西陵川黄芩鲜货收购1.7元/单斤（药厂货）、切片货2.2元/单斤，药厂货个子约12元、五指条21至22元，走动不快；潞党参中条约70元、小条约40元、大条走空。④ 河南嵩县车村镇桔梗鲜货约1.2元/单斤、去皮统条20至22元，受价低影响新货产出不大、价格小幅下滑。⑤ 其他交叉品种：洛南蝉蜕半沙半淤药厂货约600元、水洗大壳620至640元；嵩县山茱萸鲜果升至5至5.5元、药厂货约28元。整体仍为产新期横盘，未注明的单位均为元/公斤。",
    "url": "https://www.yt1998.com/scdt/6eMC8rX4.html",
    "sources": ["药通网11-29《中药材今日视点》第240期", "安国药市网11-29产地收购价行情"]
}]

entries["static/console-news.json"] = [{
    "date": TODAY,
    "tags": [{"text": "游戏主机", "class": "hot"}, {"text": "PS6", "class": "info"},
             {"text": "索尼", "class": "info"}, {"text": "待官方确认", "class": "warn"}],
    "summary": "腾讯新闻11-29与新浪财经11-29交叉引Game Rant分析：索尼称下一代主机研发按计划推进、不打算大幅亏本销售；爆料人KeplerL2估PS6整机物料成本由760美元升至约960美元，2027或2028年推出仍不确定，售价与档期均未官宣、待官方确认。",
    "content": "腾讯新闻11-29（引Game Rant）与新浪财经11-29同日交叉：① 索尼首席财务官在近期财报电话会确认下一代游戏平台开发按计划推进，下一个财年继续投入硬件研发；新浪稿指出这是投入口径（2027年4月至2028年3月）而非发售口径，2027年底假期档仅为最乐观爆料。② 索尼明确不打算为压低售价大幅亏本销售，正观察市场并评估销售策略。③ 硬件爆料人KeplerL2估算：仅内存与NAND闪存物料成本已超680美元，整机物料成本从2026年3月约760美元涨至7月约960美元，尚未计入APU、主板、散热、外壳、手柄与物流关税；主要推手是AI数据中心需求带动DRAM涨价。④ 前PlayStation高管吉田修平接受The Verge采访称，零部件涨价与预算有限使延长PS5生命周期有理由，也质疑玩家是否急需性能大幅提升的新硬件。⑤ Push Square 2026年投票超3300人参与、逾六成表示若售价超1000美元不会买。所有定价与发售日均未获索尼官宣，待官方确认。",
    "url": "https://news.qq.com/rain/a/20261129A0C7FW00",
    "sources": ["腾讯新闻11-29（引Game Rant）", "新浪财经11-29", "索尼FY2026 Q2财报电话会（官方口径）"]
}]

entries["static/marvel-news.json"] = [{
    "date": TODAY,
    "tags": [{"text": "漫威宇宙", "class": "hot"}, {"text": "复联5", "class": "info"},
             {"text": "想看榜", "class": "info"}, {"text": "内地定档", "class": "info"}],
    "summary": "腾讯新闻11-29与新浪娱乐同日交叉：《复仇者联盟5》猫眼、淘票票想看人数各破100万，登顶2026年上映影片想看榜第一；单日新增想看连续霸榜天数居猫眼影史第一、淘票票影史第二，内地12月16日全球领先上映。",
    "content": "腾讯新闻11-29与新浪娱乐11-29两稿交叉：① 猫眼、淘票票两大平台《复仇者联盟5》想看人数各突破100万，登顶2026年上映影片想看榜第一；比较的是单日新增想看连续霸榜天数——猫眼影史第一、淘票票影史第二（仅次于《复仇者联盟4：终局之战》），并非单日新增人数纪录。② 影片内地定档12月16日、全球领先上映，北美12月18日；今年贺岁档11月27日至12月31日共35天、超50部影片定档，本片处于档期中段，后续还有《沙丘3》。③ 罗素兄弟执导、凯文·费奇制片，复仇者、X战警、神奇四侠三宇宙英雄集结对抗毁灭博士（小罗伯特·唐尼饰）；片长口径有约150分钟与166分钟两种说法，待官方确认。④ 提供2D、IMAX、杜比影院与CINITY等制式。想看数属平台实时热度，不是票房或预售承诺。",
    "url": "https://news.qq.com/rain/a/20261129A0CGA800",
    "sources": ["腾讯新闻11-29", "新浪娱乐11-29", "猫眼/淘票票平台数据（腾讯新闻引述）"]
}]

entries["static/tesla/fsd-news.json"] = [{
    "date": TODAY,
    "tags": [{"text": "特斯拉FSD", "class": "hot"}, {"text": "荷兰RDW", "class": "info"},
             {"text": "欧洲监管", "class": "info"}, {"text": "待官方确认", "class": "warn"}],
    "summary": "Drive Tesla 11-29（读懂马斯克汇总转引）与欧洲电动车门户同日交叉：荷兰车辆管理局RDW称4月批准特斯拉辅助驾驶以来未发生需介入的安全事件，荷兰近4万辆车累计约2400万公里、报告频率改为月度；欧盟统一准入12月15日表决待官方确认。",
    "content": "读懂马斯克11-29汇总（引Drive Tesla 11-29 02:07稿）与tesla-fsd.elektro-auto-portal.com 11-29（引Tesla North对RDW车辆型式认证负责人Bernd van Nieuwenhoven的BNR Nieuwsradio采访）交叉：① RDW称自2026年4月批准特斯拉受监督辅助驾驶以来，未发生需要其介入的安全相关事件；监管几乎实时盯防，并把强制报告频率从每年一次提高到每月一次。② 荷兰约有近4万辆特斯拉车辆使用该系"
              "统、累计行驶约2400万公里；欧洲官方名称为Tesla Assisted Driving（TAD），北美仍称FSD（Supervised），更名由特斯拉主动申请，以区别于自动驾驶。③ 荷兰审查历时18个月；意大利近日获批，按Tesla North统计含荷兰共12国获批，德国尚未开放，奔驰已在本土拿到点对点驾驶助手许可。④ 欧盟层面TCMV委员会仍在审议全境准入，表决多次推迟、最近一次为12月15日，是否再延期未知。⑤ RDW只确认无事件需正式介入，未披露接管频率或事故数，不能等同零风险。欧盟统一准入与中国落地时点均待官方确认。",
    "url": "https://tesla-fsd.elektro-auto-portal.com/en/article/tesla-fsd-in-europe-dutch-authority-rdw-has-not-had-to-intervene-since-approval",
    "sources": ["Drive Tesla 11-29（读懂马斯克汇总转引）", "electro-auto-portal 11-29（引Tesla North/BNR Nieuwsradio）"]
}]

entries["static/health-tea-news.json"] = [{
    "date": TODAY,
    "tags": [{"text": "养生茶", "class": "hot"}, {"text": "药食同源", "class": "info"},
             {"text": "天冬", "class": "info"}, {"text": "成都消博会", "class": "info"}],
    "summary": "川观新闻11-29 17时与中新网11-28交叉：2026成都国际大健康消费博览会上，内江东兴区携天冬杯中茶、天冬啤酒等40余款创新产品参展，4家本土企业集中亮相，围绕药食同源与外籍客商对接原料直供、联合研发。",
    "content": "川观新闻11-29 17时稿（记者田珊）与中新网11-28（记者单鹏）交叉：① 2026成都国际大健康消费博览会11月27日至29日在成都举行，由四川省贸促会指导、四川国际商会等主办，主题为科技赋能健康、消费助推产业，展览面积近1万平方米、129家企业参展，同期举办国际大健康产业合作大会与药食同源产业链对接会。② 内江东兴区组织4家天冬企业集中参展，展区36平方米，陈列道地干鲜天冬原料、天冬休闲食品、酒水饮品、护肤文创等40余款产品；天冬杯中茶、天冬啤酒、天冬皇后鸡汤等吸引智利、巴西、西班牙、葡萄牙、韩国等客商品鉴。③ 东兴区中医药大健康中心负责人刘雄伟在产业推介环节从1400余年种植史讲到现代科研验证的润肺、抗衰老等功效，强调内江天冬清甜无苦涩、可鲜食。④ 现场药企与食品采购商咨询原料直供与定制化联合研发；同展会上南充杜氏中医把家传方做成元气五福茶茶包、谈下多个合作意向。功效表述为会展方宣传口径，非医疗结论。",
    "url": "https://cbgc.scol.com.cn/news/8182426",
    "sources": ["川观新闻11-29", "中国新闻网11-28"]
}]

entries["static/apple-news.json"] = [{
    "date": TODAY,
    "tags": [{"text": "苹果新品", "class": "hot"}, {"text": "iPhone 18", "class": "info"},
             {"text": "量产推迟", "class": "info"}, {"text": "待官方确认", "class": "warn"}],
    "summary": "腾讯新闻11-29引博主@定焦数码爆料：iPhone 18与18e持续跳票，量产时间由10月底再改至2027年元旦，推测为Pro机型让出存储产能；同日海外报道称苹果2027年或分两批推出六款机型，上市时间与规格均待官方确认。",
    "content": "腾讯新闻11-29（引博主@定焦数码）与9to5Mac相关报道（dearborn.org 11-29转述）、GadgetsArchive 11-29交叉：① 爆料称iPhone 18与18e持续跳票，量产时间从10月底再次改到2027年元旦，推测原因是存储产能优先留给Pro机型。② 爆料口径下，iPhone 18配6.3英寸1.5K 120Hz OLED屏、常规灵动岛、2nm A20芯片、Face ID、48MP双摄、电池加大、价格或上调；iPhone 18e为6.12英寸60Hz LTPS OLED、48MP单摄、前摄或升至24MP。③ 9to5Mac报道称苹果2027年可能分两批推出六款机型：春季为iPhone 18、18e与iPhone Air 2，秋季为iPhone 20 Pro/Pro Max与第二代折叠屏iPhone Duo 2；20周年旗舰或采用玻璃机身、四边极窄曲屏，尺寸或6.4与7英寸，均为泄露预测。④ GadgetsArchive提示价格与上市节奏需以苹果官方公告为准，当前所有量产时点、配置与定价均未获苹果确认，待官方确认。",
    "url": "https://news.qq.com/rain/a/20261129A0CX2U00",
    "sources": ["腾讯新闻11-29（引@定焦数码）", "9to5Mac（dearborn.org 11-29转述）", "GadgetsArchive 11-29"]
}]

# ── 写入板块新稿（前置 + 截 8）───────────────────────────────────────────
for rel, items in entries.items():
    d = load(rel)
    for it in items:
        s, c = zh_len(it["summary"]), zh_len(it["content"])
        assert 50 <= s <= 180, (rel, "summary", s)
        assert c > s, (rel, "content", c, s)
    d["news"] = prepend(items, d.get("news", []), limit=8)
    d["updated"] = TODAY
    save(rel, d)
    print("[WROTE] %-32s +%d -> %d 条 (摘要 %s 字)" %
          (rel, len(items), len(d["news"]), "/".join(str(zh_len(i["summary"])) for i in items)))

# ── 台风 21:03 复核戳（不造假、不重判，只把时次推进）──────────────────────
rel = "static/typhoon.json"
t = load(rel)
assert isinstance(t["current"], dict)
t["updated"] = STAMP
t["current"] = {"time": STAMP, "timeText": TIME_TEXT,
                "lat": 33.48, "lon": 120.27,
                "intensity": "晴", "intensityShort": "晴",
                "pressure": "—", "pressureShort": "—"}
t["status"] = ("〔2026-11-29 21:03 晚班复核·多源交叉〕射阳综合风险维持〔低〕常态盯防。"
               "① 21时复看中央气象台官网：18时《海洋天气公报》与18时大风蓝警解除仍为最新时次，21时无新公报/升级；"
               "公报29日20时至30日20时黄海南部（射阳外海）5-6级阵7（forecast待官方确认）。"
               "② 12月2日夜间至6日白天黄海大部6-7级阵8属远期预报（forecast待确认）。"
               "③ 盐城09:02解除寒潮蓝警、江苏预警0个，射阳无新发预警；20时晴约9℃、夜间气温续降。"
               "④ 西太无台风、编号止2632。蓝警解除后本轮过程收尾，维持〔低〕。")
t["statusLevel"] = "info"
t["statusShort"] = "21时无新预警·综合低"
t["headline"] = "21时复核·18时公报仍最新·蓝警解除·射阳外海5-6级阵7·远期阵8待确认·综合低（21:03刷新）"
t["summary"] = ("2026-11-29 21:03 晚班复核：21时中央气象台无新公报/预警，18时海洋公报与大风蓝警解除仍为最新口径，"
                "射阳外海29日20时至30日20时5-6级阵7（forecast待官方确认）；盐城寒潮蓝警已解除、江苏预警0个，"
                "射阳晴约9℃、西太无台风，综合维持〔低〕常态盯防。")
t["riskLevel"] = "低"
t["riskLabel"] = "21时无新预警·蓝警解除·海区阵7·综合低"
t["riskNote"] = ("射阳(合德镇)综合风险〔低〕：21时中央气象台无新公报/预警；18时海洋公报射阳外海29日20时至30日20时"
                 "5-6级阵7（forecast待官方确认），12月2日夜间至6日白天黄海大部6-7级阵8属远期forecast。"
                 "盐城09:02解除寒潮蓝警、江苏预警0个，射阳陆上非预警级；西太无台风，本轮过程收尾，常态盯防。")
t["sheyang"] = dict(t["sheyang"])
t["sheyang"]["riskLabel"] = "21时无新预警·射阳外海阵7·综合低"
t["sheyang"]["riskNote"] = ("射阳(合德镇)综合风险〔低〕：21时中央气象台无新发布，18时海洋公报射阳外海5-6级阵7（forecast待确认）；"
                             "12/2-6黄海大部阵8属远期forecast。盐城寒潮蓝警解除、江苏预警0个，射阳陆上非预警级；西太无台风，常态盯防。")
t["sheyang"]["alerts"] = [
    "〔2026-11-29 21:03 晚班复核〕21时复看中央气象台：18时《海洋天气公报》与大风蓝警解除仍为最新时次，无新发布；射阳外海29日20时至30日20时5-6级阵7（forecast待官方确认），远期12/2-6阵8待确认。盐城09:02解除寒潮蓝警、江苏预警0个，射阳无新发预警。"
] + list(t["sheyang"].get("alerts", []))[:7]
t["timeline"] = [{"time": STAMP, "text": t["status"]}] + list(t.get("timeline", []))[:20]
feed0 = {
    "time": TIME_TEXT,
    "tags": [{"text": "21时复核", "class": "tag-info"}, {"text": "无新公报", "class": "tag-info"},
             {"text": "海区5-6级阵7", "class": "tag-warn"}, {"text": "综合低", "class": "tag-info"}],
    "text": ("2026-11-29 21:03 晚班复核：中央气象台21时无新公报/预警，18时海洋公报与18时大风蓝警解除仍为最新口径；"
             "射阳外海29日20时至30日20时5-6级阵7（forecast待官方确认），12/2-6远期阵8待确认。"
             "盐城寒潮蓝警已解除、江苏预警0个，射阳晴约9℃、西太无台风，综合维持〔低〕。")
}
t["feed"] = [feed0] + list(t.get("feed", []))[:7]
t["sources"] = [
    "2026-11-29 21:03 晚班复核：中央气象台海洋天气公报页（11-29 18时，最新时次）+ 大风预警页（18时解除据本板20:31核实留痕）+ 中国天气网海区预报；21时无新发布，forecast段均待官方确认。"
] + list(t.get("sources", []))[:9]
save(rel, t)
assert isinstance(load(rel)["current"], dict) and len(load(rel)["feed"]) <= 8
print("[WROTE] typhoon.json 21:03 复核戳，feed %d 条，track %d 点不动" % (len(t["feed"]), len(t["track"])))

# ── 漫威票房 21:03 复核（单行 status + 四字段覆盖，milestones 留底）──────
rel = "static/marvel-boxoffice.json"
b = load(rel)
b["updated"] = STAMP
b["movie"]["status"] = "【11/29】全球 $2.52B／北美 $959M／海外 $1.56B／内地 ¥15.87亿，稳居 2026 年度冠军、全球影史第三。"
b["movie"]["boxOffice"] = {
    "worldwide": "【11/29】全球累计 $2.52B（影史第三、2026 年度冠军）。",
    "domestic": "【11/29】北美 $959M（年度第一、影史第一）。",
    "international": "【11/29】海外 $1.56B。",
    "china": "【11/29】中国内地 ¥15.87亿（海外最大票仓）。"
}
b["movie"].pop("oceania", None)
b["sources"] = [
    "2026-11-29 21:03 晚班复核（≥2源交叉）：FindThisMovie引Box Office Mojo 2026年度榜全球$2,523,911,242／北美$959,075,158／海外$1,564,836,084，The Numbers同值；AOL/Men's Journal 11-29稿全球$2.524B、影史第三；新浪网11-29北美年度榜蜘蛛侠9.59亿美元居首。虎扑第七周末$2.452B为旧快照、与跨源口径冲突，留痕不采。数值稳定无新里程碑；status严格单行【11/29】、四字段21:03覆盖不追加、milestones历史留底不动、oceania已删。"
] + list(b.get("sources", []))[:9]
save(rel, b)
print("[WROTE] marvel-boxoffice.json 21:03 复核, milestones %d 条不动" % len(b["milestones"]))
