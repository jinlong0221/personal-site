# -*- coding: utf-8 -*-
"""2026-11-19 21:00 晚班 changelog 三副本同步 + BOARD_KNOWLEDGE.md 增量。"""
import json, io, os

ROOT = "/Users/chenjinlong/陈金龙/代码与脚本/个人知识网站/hugo-site"
ENTRY = {
    "date": "2026-11-19 21:00",
    "content": (
        "🤖 晚班21:00巡检13板块（早/午班已将特斯拉/中药材/主机/漫威/FSD/射阳/ChinaJoy覆盖至11-19，本班补强4处+2复核）："
        "① 苹果+1 iPhone18配置抢先看（C2基带/N1芯片/4430mAh/起售6799元·待官方确认）；"
        "② 养生茶+1 亳州花茶200亿产业·双十一占出港六成·2030养生之都3000亿目标；"
        "③ ChinaJoy+1 国产科幻单机《时空低语》11-19全球首发预告（UE5·投入超3亿·2028上线待官方确认）；"
        "④ 台风21:00晚班续报（海区大风黄警续发明天·寒潮蓝警解除·大风蓝警在效·西太无台·综合低）；"
        "⑤ 票房21:00复核（$2.52B稳定·加长版12-4重映11-19开票多源再证·milestones不追加）；"
        "⑥ 天气快照21:03刷新（射阳9°晴）。文玩/紫砂经复搜无明确当日稿按铁律守稳未刷。"
    ),
}
FILES = ["static/changelog.json", "data/changelog.json", "static/data/changelog.json"]
for p in FILES:
    fp = os.path.join(ROOT, p)
    with io.open(fp, encoding="utf-8") as f:
        arr = json.load(f)
    assert all(isinstance(x, dict) and isinstance(x.get("content"), str) and x["content"].strip() for x in arr), p
    arr.insert(0, ENTRY)
    with io.open(fp, "w", encoding="utf-8") as f:
        json.dump(arr, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(p, "->", len(arr))

# 校验三副本完全一致
data = []
for p in FILES:
    with io.open(os.path.join(ROOT, p), "rb") as f:
        data.append(f.read())
print("THREE_IDENTICAL:", data[0] == data[1] == data[2])

# BOARD_KNOWLEDGE.md 增量
kb_path = os.path.join(ROOT, "BOARD_KNOWLEDGE.md")
note = """

## 2026-11-19 21:00 晚班增量要点

- **苹果板**：11-19 iPhone18 配置爆料密集（C2 5G基带支持毫米波/降功耗约15%、N1无线芯片 Wi-Fi7/蓝牙6/Thread、6.3寸 OLED 120Hz、回退三星M12+发光材料、4800万双摄/自拍2400万、18与18e共用4430mAh、起售6799元）。与 11-18 OLED 面板量产条目分条；档期规格价格一律「待官方确认」。数据源：腾讯新闻/PConline/PChome(ETNews)/MyMobileIndia。
- **养生茶板**：亳州花茶产业稿（亳州市政府网11-19 07:06＋网易同题）——双十一花茶占出港快件六成、2025年寄递超8亿件/产能约占全国九成/年销售额200亿、2030养生之都3000亿目标、中药奶茶全国超120店。属药食同源消费品、与中药材行情分板。数据源偏好地方政府官网＋党报。
- **ChinaJoy板**：国产科幻单机《时空低语》11-19 全球首发预告（九游/腾讯新闻金融界稿/网易，制作人濮冠楠·星辰无双·UE5·投入超3亿·纯买断·计划2028上线「待官方确认」）。聚焦国产单机/PC大作，与主机硬件分板。
- **守稳经验复用**：文玩手串（沉香选购榜/品牌软文、FX农业网行情科普）与紫砂（惜鱼拍卖11/29预展无明确发布日、品牌软文）晚班复搜无「明确当日发布日＋独立新闻事件」稿，按 guard_date_honesty 铁律维持原 updated 不刷，避免「只改日期不加内容＝造假」。
- **票房板写法复盘**：status 固定单行【日期】全球/北美/海外/内地＋一位次；boxOffice 四字段覆盖不追加、oceania 不渲染已删、milestones 顶层38条历史留底不追加；加长版重映/开票属发行事件非院线票房增量，仅入 sources 不入数值。
"""
with io.open(kb_path, "a", encoding="utf-8") as f:
    f.write(note)
print("OK BOARD_KNOWLEDGE.md appended")
