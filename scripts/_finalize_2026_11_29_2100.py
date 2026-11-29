#!/usr/bin/env python3
# 2026-11-29 21:00 晚班收尾（临时脚本）：天气快照 + 知识库 + changelog 三副本
import json, os, hashlib, datetime

ROOT = "/Users/chenjinlong/陈金龙/代码与脚本/个人知识网站/hugo-site"
STAMP = "2026-11-29T21:06:00+08:00"
LOG_DATE = "2026-11-29 21:06"

def p(rel): return os.path.join(ROOT, rel)

def load(rel):
    with open(p(rel), encoding="utf-8") as f: return json.load(f)

def save(rel, obj):
    with open(p(rel), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")

# ── 1. 天气快照（本机脚本 SSL 超时，WebFetch 直取 open-meteo 官方 API）───
save("static/data/weather-snapshot.json", {
    "temp": 10, "code": 0, "desc": "晴", "city": "射阳",
    "updated": STAMP, "source": "open-meteo"
})

# ── 2. 板块知识增量 ───────────────────────────────────────────────────────
kb = """

## 2026-11-29 21:00 晚班运营要点增量

- **开工体检**：13 板 updated 均已到 11-29（早/午班铺头条），台风 20:31、票房 14:10 需晚班复核戳；逐板带日期复搜 13 板，7 板补当日独立稿、2 板复核、4 板守稳。
- **特斯拉·合并进入实操**：央视财经（腾讯11-29转载）＋凤凰网科技11-29＋腾讯周末要闻——五人特别委员会、高盛/摩根士丹利顾问、马斯克百万倍市值设想（11-26 帖 11-29 报道），11-26 换股传闻已入板；经验：特别委员会/顾问落地是事件进展，设想无时间表不得写成目标承诺。
- **中药材·药通网第240期**：药通网11-29《今日视点》＋安国药市网11-29——猪苓统80元/大统100元、白术二年生采挖结束平稳、黄芩潞党参走动慢；经验：产地货主报价≠成交均价，与午班三市场行情分条。
- **主机·PS6两难**：腾讯11-29（引Game Rant）＋新浪财经11-29——索尼CFO仅确认研发按计划推进（投入口径），KeplerL2估整机物料760→960美元，2027/2028档期与售价均未官宣；经验：投入年度≠发售年度，爆料成本≠官方定价。
- **漫威·想看破百万**：腾讯11-29＋新浪娱乐11-29——猫眼/淘票票想看各破100万登顶年度榜，连续霸榜天数为猫眼影史第一/淘票票第三视角；经验：想看数是实时热度、非票房，片长150/166分钟口径并存待确认。
- **FSD·荷兰RDW反馈**：Drive Tesla 11-29（转引）＋electro-auto-portal 11-29（引Tesla North/BNR采访）——RDW称4月批准以来无事件需介入、近4万辆/2400万公里、月报；经验：无正式介入≠零风险，欧盟12-15表决属预测待官方确认。
- **养生茶·天冬出川**：川观新闻11-29 17时＋中新网11-28——成都消博会内江东兴4企40余款天冬茶/啤酒/鸡汤，对接外籍客商；经验：展会功效表述为宣传口径、非医疗结论，与元气五福茶同展会不同企业分条。
- **苹果·量产跳票**：腾讯11-29（引@定焦数码）＋9to5Mac转述＋GadgetsArchive——18/18e量产10月底改至2027元旦、存储优先Pro，2027或分两批六机型；经验：爆料量产时点/规格/价格均待官方确认。
- **守稳4板**：文玩手串（星月菩提仅盘玩evergreen、HARD禁词零命中）、紫砂（第95期今日14-21时竞拍但无落槌数据，不写预告为本板新稿）、射阳（寒潮解除+晴好已入板，晚班仅招标公告非本地新闻）、ChinaJoy（年末新品盘点属手游行业稿，非展会/单机主线），guard_date_honesty禁纯bump，updated沿用早/午班今日值。
- **台风21:03复核**：21时中央气象台无新公报/预警，18时海洋公报与蓝警解除仍最新；射阳外海5-6级阵7（forecast）、12/2-6远期阵8待确认，盐城寒潮蓝警解除、江苏预警0个、西太无台风；只刷updated/current(dict)/status/summary/riskNote/headline/statusShort/statusLevel/riskLevel/riskLabel/sheyang各字段/timeline0/feed0/sources0，track 41点不动、feed保8条。
- **票房21:03复核**：FindThisMovie引BOM $2,523,911,242/$959,075,158/$1,564,836,084＋The Numbers同值＋AOL11-29 $2.524B＋新浪TNABO北美9.59亿交叉；虎扑第七周末$2.452B为旧快照不采；status严格单行【11/29】、四字段覆盖不追加、milestones 38条留底不动、oceania已删。
- **天气快照**：fetch_weather_snapshot.py SSL握手超时（本机已知），WebFetch直取open-meteo 21:00射阳9.5℃按脚本round口径落盘10℃晴、source保持白名单open-meteo，已在changelog注明、不伪造。
"""
with open(p("BOARD_KNOWLEDGE.md"), "a", encoding="utf-8") as f:
    f.write(kb)

# ── 3. changelog 三副本（全量历史、头部插入总记录）──────────────────────
entry = {
    "date": LOG_DATE,
    "content": "🤖 自动更新 21:00 晚班：巡检13板，特斯拉/中药材/游戏主机/漫威/FSD/养生茶/苹果7板前置当日新稿；文玩手串/紫砂/射阳/ChinaJoy守稳无新稿；台风21:03复核（无新公报·蓝警解除·综合低）、票房21:03复核（全球$2.52B稳定）、天气快照刷新（射阳10℃晴·脚本SSL超时API直取降级）。"
}
paths = ["static/changelog.json", "data/changelog.json", "static/data/changelog.json"]
counts = []
for rel in paths:
    d = load(rel)
    assert isinstance(d, list), rel
    assert all(isinstance(x, dict) and isinstance(x.get("content"), str) and x["content"].strip() for x in d), rel
    d.insert(0, dict(entry))
    save(rel, d)
    counts.append(len(d))

assert len(set(counts)) == 1, counts
blobs = []
for rel in paths:
    with open(p(rel), "rb") as f: blobs.append(f.read())
assert blobs[0] == blobs[1] == blobs[2], "三副本字节不一致"
print("[OK] 天气快照 射阳10℃晴 open-meteo %s" % STAMP)
print("[OK] BOARD_KNOWLEDGE.md 追加晚班增量")
print("[OK] changelog 三副本 %d 条、字节一致 md5 %s" % (counts[0], hashlib.md5(blobs[0]).hexdigest()[:16]))
