#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""晚班 21:00 自动巡检增量更新（2026-11-14）。仅写入本班经交叉验证、确实全新的 11-14 动态；其余板块当日稿已由早/午班覆盖或确无独立新动态，不编造、不空刷 updated。"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load(p):
    with open(os.path.join(ROOT, p), encoding="utf-8") as f:
        return json.load(f)

def dump(p, obj):
    with open(os.path.join(ROOT, p), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")

# ---- 新增条目（均 date=2026-11-14，summary 50-180 字单段，content 更长）----
tesla_entry = {
    "date": "2026-11-14",
    "tags": [{"text": "Cybercab", "class": "hot"}, {"text": "Robotaxi", "class": "info"}, {"text": "个人购买", "class": "tag-blue"}],
    "summary": "特斯拉11-14官宣向受邀个人用户开放Cybercab无人车购买：税前29990美元(约21.6万元),首批2026年12月奥斯汀交付,须绑定每月299美元自动驾驶订阅,无方向盘无踏板;国内受机动车登记法规限制暂无销售计划(待官方确认)。",
    "content": "据新京报贝壳财经、环球网、网易、腾讯新闻11-14交叉确认：特斯拉Robotaxi官方X账号称部分受邀客户可购买Cybercab供个人使用。车辆税前29990美元,需1000美元不可退定金,首批12月奥斯汀交付;须持续订阅每月299美元FSD(含首月),中断订阅车辆无法行驶,电子围栏限Robotaxi覆盖区。该车无方向盘、无踏板、双座,2026年9月3日已在奥斯汀上线Robotaxi服务。国内受机动车登记法规约束,无方向盘/踏板车型短期无引进、上牌或落地无人出租运营计划(待官方确认)。",
    "url": "https://www.163.com/dy/article/LBMLUQP605198UNI.html",
    "sources": [
        "新京报贝壳财经 2026-11-14《Cybercab无人车向部分个人开放购买》",
        "环球网科技 2026-11-14《特斯拉Cybercab向部分个人用户开放购买》",
        "网易/智通财经 2026-11-14 11:28《特斯拉Cybercab限量开订》",
    ],
}

apple_entry = {
    "date": "2026-11-14",
    "tags": [{"text": "iPhone 18", "class": "hot"}, {"text": "古尔曼", "class": "info"}, {"text": "2027春季", "class": "tag-blue"}],
    "summary": "彭博社古尔曼(Mark Gurman)在11-14最新一期PowerOn中重申：iPhone 18与iPhone 18e将于2027年春季发布,搭载普通版A20芯片;与此前「标准版缺席、本季仅售Pro/Duo」的错峰策略一致(待官方确认)。",
    "content": "IT之家/凤凰网11-14 10:34转引彭博社PowerOn：古尔曼在访谈约36:43–37:00处重申「iPhone 18和iPhone 18e将于明年春季搭载普通版A20芯片」。外界据称iPhone 18配6.3英寸1.5K 120Hz OLED、2nm A20、FaceID、48MP双摄、电池加大(价格或涨);18e配6.12英寸60Hz、A20、48MP单摄、前摄或升24MP。以上均系媒体/网友渲染图与爆料,未获苹果证实,最终以苹果发布会为准(待官方确认)。",
    "url": "https://tech.ifeng.com/c/8y2f4HO0DJ2",
    "sources": [
        "IT之家/凤凰网 2026-11-14 10:34《配A20芯片:古尔曼重申苹果iPhone 18/18e明年春季将登场》",
        "彭博社 PowerOn(Mark Gurman)2026-11-14 访谈",
    ],
}

marvel_entry = {
    "date": "2026-11-14",
    "tags": [{"text": "钢铁侠4", "class": "hot"}, {"text": "小罗伯特·唐尼", "class": "info"}, {"text": "传闻", "class": "tag-red"}],
    "summary": "外媒FandomWire援引好莱坞业内Jeff Sneider播客爆料：漫威或正秘密开发《钢铁侠4》,小罗伯特·唐尼有望回归饰演钢铁侠(或先于《秘密战争》亮相);导演人选仅为推测,项目尚未官宣(传闻·待官方确认)。",
    "content": "腾讯新闻11-14引FandomWire：好莱坞业内人士Jeff Sneider在播客《The Hot Mic》透露,漫威影业可能正在秘密开发《钢铁侠4》,小罗伯特·唐尼有望回归出演钢铁侠;他推测唐尼或先在《复仇者联盟：秘密战争》中以钢铁侠身份亮相,再推个人续作。Sneider同时提到《铁血战士》导演丹·特拉亨伯格可能是合适人选,但强调仅是个人推测、无官方谈判信息。需明确：唐尼目前唯一确认MCU新角色是《毁灭之日》《秘密战争》中的毁灭博士,而非钢铁侠;漫威官方尚未公布《钢铁侠4》项目、导演、剧本或上映时间(传闻·理性看待,待官方确认)。《复仇者联盟5：毁灭之日》定于2026-12-16中国内地抢先上映。",
    "url": "https://news.qq.com/rain/a/20261114A0DNGY00",
    "sources": [
        "腾讯新闻 2026-11-14《漫威〈钢铁侠4〉正在秘密开发!唐尼回归主演》",
        "FandomWire / Jeff Sneider 播客《The Hot Mic》爆料(未官宣)",
    ],
}

console_entry = {
    "date": "2026-11-14",
    "tags": [{"text": "Switch 2", "class": "hot"}, {"text": "价格", "class": "info"}, {"text": "降价", "class": "tag-green"}],
    "summary": "游民星空11-14报道：有网友晒单显示Switch 2主机实付价低至2438元(叠加平台补贴与以旧换新),较此前3099元入手价明显跳水;新加坡版限时限量可摸2666元,属特殊福利而非常驻价。",
    "content": "网易/游民星空2026-11-14 13:46：网友晒出商品截图,Switch 2主机实付价来到2438元,叠加平台补贴与以旧换新优惠后价格还能下探。有玩家回忆此前担心货源紧张、传言要涨价,以3099元入手同捆版,面对跳水价倍感无奈。另有玩家提到需抢到淘宝金刚券、新加坡版才能摸到2666元极限低价,属限时特殊福利、非日常常驻售价。多方比价显示美国沃尔玛最低约459.99美元(11-14无变化)。",
    "url": "https://www.163.com/dy/article/LBMTSNBO0526K1KN.html",
    "sources": [
        "游民星空 2026-11-14 13:46《NS2价格最低近2400元!任天堂涨价后国内反而更便宜》",
        "网易 2026-11-14 转引",
    ],
}

herbs_entry = {
    "date": "2026-11-14",
    "tags": [{"text": "苍耳子", "class": "info"}, {"text": "安国快讯", "class": "tag-blue"}, {"text": "行情平稳", "class": "tag-green"}],
    "summary": "2026-11-14安国中药材地产大集快讯：苍耳子集市上市量不大、走销按需购进,行情平稳,统货约13元;亳州市场内蒙小撞刺11元(周降15.4%)、双尖13元(周降13.3%),大货难走、持货商心焦。",
    "content": "药通网/安国市场2026-11-14(农历十月初六)地产大集快讯：今日天气多云早间有雾,集市上市量一般,白术、半夏区人气不减、走销以正常购销为主,商家多观望、价格较前期平稳。苍耳子集市上市量不大,货源走销多以按需购进为主,商家关注力度不高,行情保持平稳,现统货价格约13元。亳州市场方面,苍耳子内蒙小撞刺11.00元(周比降15.4%)、双尖13.00元(降13.3%),大货难以走动、持货商家心焦。整体新货上市、供应充足,短期升价动力不足。",
    "url": "https://zs.yt1998.com/pzxq20.html",
    "sources": [
        "药通网 2026-11-14 安国中药材地产大集快讯(苍耳子行情平稳)",
        "药通网 苍耳子品种详细页 2026-11-14 亳州市场价格",
    ],
}

updates = {
    "static/tesla-news.json": tesla_entry,
    "static/apple-news.json": apple_entry,
    "static/marvel-news.json": marvel_entry,
    "static/console-news.json": console_entry,
    "static/herbs-news.json": herbs_entry,
}

for path, entry in updates.items():
    d = load(path)
    d["news"].insert(0, entry)
    d["news"] = d["news"][:8]
    d["updated"] = "2026-11-14"
    dump(path, d)
    print("updated", path, "-> first_date=", d["news"][0]["date"], "count=", len(d["news"]))

# ---- 漫威票房：数值稳定，仅刷新监测时戳（无日期键，date_honesty 跳过，安全）----
bpo = load("static/marvel-boxoffice.json")
bpo["updated"] = "2026-11-14T21:00:00+08:00"
dump("static/marvel-boxoffice.json", bpo)
print("refreshed marvel-boxoffice updated ->", bpo["updated"])

# ---- BOARD_KNOWLEDGE.md 增量 ----
bk_path = os.path.join(ROOT, "BOARD_KNOWLEDGE.md")
bk_add = """
## 2026-11-14 晚班增量（自动巡检补录）

### 本班新增/确认要点
- **特斯拉 Cybercab 个人开售**：11-14 官宣向受邀个人用户开放购买，税前 $29,990、绑定每月 $299 FSD 订阅、首批 12 月奥斯汀交付、电子围栏限 Robotaxi 区；国内受机动车登记法规限制暂无计划（待官方确认）。注意与既有「Robotaxi 24h 运营/扩城」条目区分。
- **苹果 古尔曼 PowerOn 11-14**：重申 iPhone 18/18e 2027 春季 + 普通版 A20 芯片，与早前错峰策略一致；属权威媒体复盘，最终以苹果发布会为准。
- **漫威 钢铁侠4 传闻**：FandomWire/Jeff Sneider 播客爆料，唐尼或回归饰钢铁侠，项目未官宣、导演人选仅推测；与已确认的毁灭博士角色严格区分，标「传闻·待官方确认」。
- **游戏主机 NS2 降价**：网友晒单实付低至 2438 元（叠加补贴/以旧换新），属渠道促销非官方降价；与「黑五促销/装机量」分板。
- **中药材 苍耳子**：11-14 安国大集快讯，行情平稳统货约13元，亳州周降；属单品当日快讯，与第240期水蛭/酸枣仁等分列。
"""
with open(bk_path, "a", encoding="utf-8") as f:
    f.write(bk_add)
print("appended BOARD_KNOWLEDGE.md")

# ---- changelog 三副本同步前置总记录 ----
cl_record = {
    "date": "2026-11-14",
    "content": "21:00 晚班巡检：13 板块全量复搜（带 11-14 日期）。本班真实新增 5 条——特斯拉(Cybercab 向受邀个人用户开放购买)、苹果(古尔曼 PowerOn 重申 iPhone 18/18e 2027 春季+A20)、漫威(《钢铁侠4》秘密开发传闻·唐尼回归·待官宣)、游戏主机(Switch 2 渠道促销实付低至 2438 元)、中药材(苍耳子 11-14 安国快讯·行情平稳)。其余 8 板(手串/紫砂/养生茶/射阳/ChinaJoy/台风/FSD/中药材既有)当日稿已由早/午班覆盖或确无独立新动态，未编造；漫威票房数值稳定仅刷新监测时戳。万年历 LEGAL_HOLIDAYS 2027 数据已就位(国办发明电〔2026〕10号)，无需更新。",
}
for p in ["static/changelog.json", "data/changelog.json", "static/data/changelog.json"]:
    d = load(p)
    d.insert(0, cl_record)
    dump(p, d)
    print("changelog", p, "-> count=", len(d))
