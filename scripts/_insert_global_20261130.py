#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""二米·海外动态 2026-11-30 晚班：新增 2 条（musk 1 + huang 1），updated 回写 2026-11-30。"""
import json
from pathlib import Path

P = Path(__file__).resolve().parent.parent / "static/data/global.json"
d = json.loads(P.read_text(encoding="utf-8"))

NEW = [
    {
        "date": "2026-11-30",
        "who": "musk",
        "title": "SpaceX与马斯克否认伊朗用星链打击美军，要求《华盛顿邮报》撤稿，马斯克讽「该得小说奖」",
        "summary": "当地时间11月29日，SpaceX与马斯克公开否认伊朗曾利用「星链」打击美军。《华盛顿邮报》11月28日援引知情人士爆料称，伊朗于3月初使用SpaceX旗下星链辅助对美军基地的军事行动，并称马斯克当时得悉服务遭「两起未经授权的使用」。SpaceX在X发文称，没有任何内部或来自五角大楼的证据表明伊朗军方用过星链，「因为这件事从未发生过」，公司数周前已告知该报报道不实，要求撤稿并道歉；马斯克转发贴文讽刺「《华盛顿邮报》应该得小说奖」（英文原文，中文媒体一致译述）。美国国防部首席发言人帕内尔同日称，国防部没有任何记录显示美军中央司令部就此事向国防部长办公室提交过报告；五角大楼另一发言人表示不知道华邮所述机密简报的存在。《华盛顿邮报》回应称对自家报道「有信心」。路透社指星链在伊朗未获运营许可，但马斯克本人承认系统在伊朗处「活跃状态」，特朗普29日亦称伊朗「可能有星链」。华邮爆料与SpaceX否认各执一词，尚无第三方定论。与本站此前录入的星链条目均不同，本次为「伊朗使用指控+SpaceX官方否认」新事件。",
        "sources": [
            {"name": "人民网/新华社", "url": "https://world.people.com.cn/n1/2026/1130/c1002-40843111.html"},
            {"name": "新华网客户端", "url": "https://app.xinhuanet.com/news/article.html?articleId=202611308a182427c00e4a0c82e19d441c6bbeaa"},
            {"name": "央视新闻", "url": "https://ysxw.cctv.cn/article.html?toc_style_id=feeds_default&item_id=10282969411430248552&channelId=1119"},
        ],
    },
    {
        "date": "2026-11-30",
        "who": "huang",
        "title": "特朗普再挺黄仁勋并预告英伟达两款超越Blackwell的新芯片，称「要保护天才」；未给型号与时间",
        "summary": "当地时间11月29日（周日），美国总统特朗普抵达华盛顿特区后对记者称：「詹森（黄仁勋）的公司即将发布一款比Blackwell先进得多的新芯片——这是其他任何公司都无法生产的」，并说「两款性能卓越的新产品即将面世，它们将使Blackwell芯片过时」，但未透露产品名称或时间表（以上为中文媒体对特朗普英语发言的译述）。他反复强调黄仁勋的作用：「如果没有黄仁勋，这家公司无论从哪个方面来说都不会是今天的英伟达」「他是业内最伟大的人物，我们要保护我们的天才」，并以棒球传奇贝比·鲁斯作比，称本周黄仁勋的国会作证「会很有看点」。此番表态发生在美国国会正调查英伟达涉嫌违反出口管制、以及黄仁勋复职之际，被解读为一方面替英伟达下一代平台造势、维持AI基建投资周期，另一方面为黄仁勋护航。背景：英伟达GTC大会11月30日至12月3日在华盛顿举行，黄仁勋预计缺席，12月1日主题演讲改由副总裁伊恩·巴克等四名高管担纲；黄仁勋本周将出席参议院银行委员会听证会。须明确：新芯片说法出自特朗普本人，英伟达未发布产品公告，型号、性能与发布时间均无定论。与11-29已录「特朗普感恩节记者会再挺黄仁勋」不同，本次为11月29日新表态且首次预告「两款超越Blackwell的新芯片」。",
        "sources": [
            {"name": "财联社/腾讯新闻", "url": "https://news.qq.com/rain/a/20261130A065OG00"},
            {"name": "新浪财经·中国经营报", "url": "https://cj.sina.com.cn/articles/view/1650111241/625ab30901901ibp2"},
            {"name": "21财经（引央视财经）", "url": "https://m.21jingji.com/timeline/82d6ae1a2ee39663234cb77bda7c39eb.html"},
        ],
    },
]

titles = {it["title"] for it in d["items"]}
added = 0
for n in NEW:
    if n["title"] in titles:
        print("已存在，跳过：", n["title"][:30])
        continue
    d["items"].insert(0, n)
    added += 1

d["updated"] = "2026-11-30"
P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"完成：新增 {added} 条，items 共 {len(d['items'])} 条，updated={d['updated']}")
