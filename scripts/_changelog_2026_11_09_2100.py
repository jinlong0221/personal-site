# -*- coding: utf-8 -*-
import json, os

ROOT = "/Users/chenjinlong/陈金龙/代码与脚本/个人知识网站/hugo-site"

# ---------- changelog 三副本同步前置 ----------
record = {
    "date": "2026-11-09 21:00",
    "content": "🌙 21:00 晚班巡检：复搜全 13 板。已更新→苹果(11-08→11-09，+2：iPhone 18/18e 共用模具代号 Taycan/Nevera·均配4430mAh钢壳电池对比iPhone17的3671mAh +20%/17e的4005mAh +10%；摩根大通第9周追踪·Pro交付正常化·Duo交付延至1月底·目标价355美元)、特斯拉(+2：第九届进博会本土化率98%·Cybercab美商业运营约500万公里；Robotaxi扩至圣安东尼奥+2027年中停产Cybertruck转产Cybercab)、漫威票房(BOM 11-09刷新·全球$2,521,214,671/北美$958,944,095/海外$1,562,270,576·长尾稳定)。文玩板无合格11-09星月菩提新闻(仅常青科普、无可验证发布日)，updated保留11-08不刷。其余10板已于早/午班及20:00轮上板11-09，轻量复核无新增独立动态。"
}
for f in ["static/changelog.json", "data/changelog.json", "static/data/changelog.json"]:
    p = os.path.join(ROOT, f)
    d = json.load(open(p, encoding="utf-8"))
    d.insert(0, record)
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f, "->", len(d), "条")

# ---------- BOARD_KNOWLEDGE.md 第13节增量补记 ----------
bk = os.path.join(ROOT, "BOARD_KNOWLEDGE.md")
s = open(bk, encoding="utf-8").read()
needle = "- **易错点**：所有配色/涨价/规格均为爆料 → 标「待官方确认」；发布会日期为传闻（9/9 或 9/10 待定）；折叠屏量产筹备（招工/备货）为供应链信号非官宣。"
add = ("\n- **🔴 2026-11-09 踩坑补记（未来发布日/上市策略类传闻必须官方核验）**：检索 iPhone 18 时，cloudnewsasia 一篇《蘋果iPhone 18上市策略大轉彎!美國發表時程傳延至2027年》声称美版发表延至 2027 年，但该文自承「仍屬市場分析、供應鏈消息及外界推測」「Apple尚未正式證實」，且与站内已落地事实（iPhone 18 Pro 已于 2026 年 9 月 9–10 日秋季发布会正式发布、新任 CEO 特努斯首秀）直接冲突，属不可采信的推测稿；Mashable 同日多篇（iPhone 20 redesign、iPhone Duo 2 等）亦属未来臆测，勿当已发生事实写入。写入未上映/未发布内容前务必 ≥2 独立来源交叉确认，无法确认则省略或标「待官方确认」。")
if needle in s:
    s = s.replace(needle, needle + add, 1)
    open(bk, "w", encoding="utf-8").write(s)
    print("BOARD_KNOWLEDGE.md 第13节已补记")
else:
    print("WARN: 未找到第13节易错点锚点，未改动 BOARD_KNOWLEDGE.md")
