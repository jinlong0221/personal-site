#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2026-12-04 晚班 21:00 收尾：BOARD_KNOWLEDGE 增量 + changelog 三副本一致。"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

KB = """

## 2026-12-04 晚班运营要点增量

- **开工体检**：13 板 updated 全 12-04（早/午班铺头条＋20:04 海外追更＋20:10 台风续报）；逐板带 12-04 晚间时点复搜，3 板新增当日稿、10 板守稳、台风与票房晚班复核戳。
- **FSD·实际开通≠获批（关键红线）**：12-04 晚特斯拉官方 OTA 公告 2026.26.300.12/2026.14.300.5 分批推送，『特斯拉辅助驾驶』（对应 FSD V14）在中国大陆开通、EAP 3.2 万入口下架仅留 6.4 万套件，属已发生的开通事件；与马斯克股东大会『本月或获批』（预测、仍待官方）分两条写，不混为『全量开放/完全自动驾驶』。限 AI4(HW4.0)、HW3 老车主不可软件升级获得、Model Y L 未纳入、当前版本不支持过高速收费站，均按官方公告写足限定语。
- **中药材·周指数与期号口径**：康美 12-04 数据周报监测期 11-28~12-04、周指数 1439.6（周跌 0.10%、涨 10 跌 26、涨跌比 1:6→1:3），配药通网第 241 期威灵仙/板蓝根报价交叉；指数均价≠货主报价≠成交价，不可横比。
- **漫威·彩蛋稿多源与待确认**：加长版 12-04 重映片尾彩蛋（奇异博士镜面脱困、惊奇队长被抓、连班纳/旺达成四人组）取腾讯新闻＋17173（法国重映版疑似偷拍）＋Archynewsy＋自媒体解析交叉；来源为观众偷拍/早期放映描述，逐条标待官方确认，不与票房板混写；票房板 status 仍严格单行、四字段覆盖不追加、milestones 不动。
- **守稳 10 板**：特斯拉（股东大会机器人 80%／合并／董事连任已入）、文玩手串（星月菩提仅常青科普、HARD 禁词零命中）、紫砂（丁蜀数字游民与荆州茶博会已入）、游戏主机（怪猎 NS2 同捆／钥匙卡成本／PS5 更新已入）、养生茶（定西指数与岭南膏方节已入）、射阳（人工增雨试验与晨雾已入）、ChinaJoy（梁其伟专访与烽火十四已入）、苹果（iPhone 18 电池/内存口径与 Prosser 诉讼已入）——合法沿用未刷假日期。
- **台风 21:05 晚班复核**：合德镇 21:00 阴 13.9℃/湿度 96%/体感 13.3℃/风速 10.4km/h/能见度约 10680 米/气压 1014.6hPa，较 17:45 气温续降、湿度升破 95%、夜间转凉；中央 18 时海洋公报黄海中部和南部 6～7 阵 8 偏南风（含射阳外海、较 06 时上调、forecast），交通部 20 时近海黄海南部 5～6 级浪 2 米、后 12 小时 6～7 级浪 2.5 米（forecast）；中央 18 时大雾黄警落区不含江苏、强对流蓝警江苏中北部局地 8 级以上雷暴大风（射阳不在核心落区）；全国在效预警以皖豫鲁为主、江苏/盐城/射阳 0 条；4—8 日中东部雨雪、6 日后降温（远期 forecast）；西太无台。只刷 updated/current(dict)/status/summary/riskNote/headline/statusShort/statusLevel/riskLevel/riskLabel/sheyang 各字段/timeline0/feed0/sources0，track 41 点不动、feed 保 8。
- **票房 21:05 复核**：The Numbers $2,524,006,105/$959,082,733/$1,564,923,372＋维基与 movieopinions 引 BOM $2,523,911,242/$959,075,158＋rankings.watch 引 BOM $2.52B 全球影史第三＋Archynewsy 12-04 加长版重映稿重申原版口径交叉；数值位次稳定无新里程碑；status 严格单行【12/04】、四字段覆盖不追加、milestones 留底不动、oceania 已删。
- **天气快照**：fetch_weather_snapshot.py 本班直取成功（射阳 14℃ 阴、open-meteo、21:03:12），无 SSL 超时、无需降级。
"""

with open(os.path.join(ROOT, "BOARD_KNOWLEDGE.md"), "a", encoding="utf-8") as f:
    f.write(KB)

entry = {
    "date": "2026-12-04 21:05",
    "content": "🤖 21:00 晚班巡检 13 板（逐板带 12-04 晚间时点复搜+交叉验证）：FSD 新增特斯拉中国大陆 OTA 开通稿（12-04 晚官方分批推送、辅助驾驶对应 FSD V14、EAP 下架仅留 6.4 万套件、限 AI4 硬件、属 L2）、中药材新增康美 12-04 数据周报（周指数 1439.6 周跌 0.10%、涨 10 跌 26、徐长卿马鞭草反弹）、漫威新增加长版片尾彩蛋四人组稿（多源、细节待官方确认）；特斯拉/文玩手串/紫砂/游戏主机/养生茶/射阳/ChinaJoy/苹果 8 板守稳未刷假日期；台风 21:05 晚班复核（合德 21:00 阴 13.9℃湿度 96%、外海 6～7 阵 8 forecast、江苏本级预警 0、西太无台、综合低）；票房 21:05 复核数值位次稳定；天气快照直取成功（射阳 14℃ 阴、open-meteo）。",
}

paths = ["static/changelog.json", "data/changelog.json", "static/data/changelog.json"]
counts = []
for rel in paths:
    p = os.path.join(ROOT, rel)
    with open(p, encoding="utf-8") as f:
        d = json.load(f)
    assert isinstance(d, list), f"{rel} 非数组"
    d.insert(0, dict(entry))
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
        f.write("\n")
    counts.append(len(d))
    assert all(isinstance(x.get("content"), str) and x.get("content").strip() for x in d), f"{rel} 有空 content"

print("changelog counts:", counts)
assert len(set(counts)) == 1, "三副本条数不一致"

# 校验三份字节完全一致
import hashlib
h = []
for rel in paths:
    raw = open(os.path.join(ROOT, rel), "rb").read()
    h.append(hashlib.md5(raw).hexdigest())
print("md5:", h)
assert len(set(h)) == 1, "三副本内容不一致"
print("done")
