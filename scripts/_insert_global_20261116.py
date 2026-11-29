#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""二米·海外动态 2026-11-16 追更：插入 2 条新条目并回写 updated。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FP = ROOT / "static/data/global.json"

new_items = [
    {
        "date": "2026-11-16",
        "who": "huang",
        "title": "黄仁勋考虑重返英伟达CEO，硅谷盟友组建「作战室」争取白宫支持，超16万人联署促复职",
        "summary": "11月15—16日，英国《金融时报》援引多名知情人士报道，辞任仅数日的黄仁勋正与亲信商讨重返英伟达担任CEO的可能性；其一位盟友称正组建由硅谷高管组成的「作战室」，游说黄回归并争取白宫支持，并称这些努力得到黄本人认可（英伟达及黄仁勋方面尚未证实回归计划，报道属匿名知情人士消息）。与此同时，法新社报道的一封「与黄仁勋站在一起」公开信签名持续攀升，截至11月16日北京时间上午已达约16.4万人（另有媒体统计超17万），其中英伟达现任及前员工9000多人、股东近9万人；马斯克、Epic CEO斯威尼、YC总裁陈嘉兴、Uber前CEO卡兰尼克、YouTube联合创始人史蒂夫·陈等科技界人士联署，要求董事会在独立调查查明事实期间让黄回归、给予「正当程序而非舆论审判」（签名者身份均自行申报、未经独立核实）。13日，两大股东Altimeter Capital的格斯特纳与Atreides Management的贝克已联名要求董事会「保留所有选项」、包括黄回归的可能。但华盛顿方面存在反对声音：美财长贝森特15日在福克斯新闻称英伟达需要「大刀阔斧的改组」、继任者「须从公司外部物色」，并希望相关调查10天内给出初步结论。11月16日，英伟达机器人学习工程师戴士钦（Darrell Dai）发文宣布离职，称黄离开使其决定结束在英伟达的职业篇章；汇丰将英伟达评级下调至「持有」、目标价由365美元大幅砍至170美元。英伟达股价上周累跌约12.75%，16日凌晨暗盘一度涨超4%后回落、报162.85美元、市值约3.92万亿美元，将于11月17日发布2027财年Q3业绩（黄预计首次缺席财报电话会）。事实与观点均引媒体，人物去向与回归计划均未获官方证实。",
        "sources": [
            {"name": "澎湃新闻/科技日报（金融时报）", "url": "https://www.thepaper.cn/newsDetail_forward_34488813"},
            {"name": "腾讯新闻/中国经济网", "url": "https://news.qq.com/rain/a/20261116A0BJJL00"},
            {"name": "参考消息/云南网（法新社）", "url": "https://news.yunnan.cn/system/2026/11/16/034196284.shtml"},
            {"name": "中国青年报/网易", "url": "https://www.163.com/dy/article/LBSFBS3H0514CDBK.html"}
        ]
    },
    {
        "date": "2026-11-15",
        "who": "musk",
        "title": "马斯克：SpaceX通信卫星最终将超10万颗，多数为V4或V5版本",
        "summary": "11月15日，马斯克在回应「星舰单次发射可增加50Tbps星链带宽」的评价时表示，该数据对全球国际带宽总量的实际提升「没有听起来那么好」，因为星链需在近地轨道部署大量卫星、才能在全球范围实现这样的带宽提升；他预计SpaceX通信卫星最终将超过10万颗，其中大多数为V4或V5版本。作为背景，星舰第15次试飞搭载26颗第三代星链（V3）卫星，每颗可为星座增加约1Tbps通信容量、合计约26Tbps；马斯克所称单次发射超50Tbps是指未来任务的预期。这一表态勾勒出以海量低轨卫星叠加实现带宽规模化的长期路径，被视为星链向全球通信基础设施演进的规划信号。事实与观点引媒体及马斯克公开表态。",
        "sources": [
            {"name": "腾讯新闻/财联社", "url": "https://news.qq.com/rain/a/20261115A0153B00"},
            {"name": "澎湃新闻", "url": "https://www.thepaper.cn/newsDetail_forward_34484504"},
            {"name": "每日经济新闻", "url": "https://www.mrjjxw.com/articles/2026-11-16/4648172.html"}
        ]
    }
]

data = json.loads(FP.read_text(encoding="utf-8"))

# 防重复：以 title 去重
existing_titles = {i["title"] for i in data["items"]}
to_add = [i for i in new_items if i["title"] not in existing_titles]
if not to_add:
    print("NO_NEW: all titles already present")
else:
    data["items"] = to_add + data["items"]
    data["updated"] = "2026-11-16"
    FP.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"INSERTED {len(to_add)} items; total={len(data['items'])}; updated={data['updated']}")
    for i in to_add:
        print("  -", i["date"], i["who"], i["title"][:50])
