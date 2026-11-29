#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""二米·海外动态 2026-11-20 追更：插入 3 条真实新动态（事件日 11-19，录入日 11-20）。"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "static", "data", "global.json")

NEW = [
    {
        "date": "2026-11-19",
        "who": "musk",
        "title": "马斯克24小时中国行会见贸促会会长并访上海超级工厂，称继续提高在华产量、赞中国团队执行力",
        "summary": "11月19日，马斯克结束深圳APEC相关行程后会见中国贸促会会长任鸿斌，并专程飞往上海到访临港特斯拉超级工厂，多家媒体11月20日报道。在深圳，据央视系账号「玉渊谭天」等，马斯克称自己是中国的「超级粉丝」，点赞中国城市建设与铁路系统，并表示特斯拉将继续提高在华产量，但未透露具体扩产规模与时间表。随后他于当晚飞抵上海，据特斯拉全球副总裁陶琳微博，这是其「短短24小时的中国行」中专程安排的一站，目的是当面感谢亚太及中国团队；马斯克与员工交流辅助驾驶技术、人形机器人等进展，称这些分享「让大家兴奋不已」，并赞赏上海超级工厂的制造实力与中国团队的执行力、制造水准，称该厂是「创新与效率的最佳实践」。他对员工表示，「一切时间资源都应该用来让自己成为真正有用的人，研发制造真正对人类有用的产品，摒弃短期投机思维」。据上海证券报，2026年前10个月上海超级工厂交付Model 3和Model Y约81.09万辆、同比增长21.4%，其中出口约42.1万辆、同比翻倍。此为已确认的工厂到访与内部交流，未见FSD在华全面放开或新扩建项目公告；事实与表态引媒体及当事人公开表述。",
        "sources": [
            {"name": "腾讯新闻/中国报道杂志社", "url": "https://news.qq.com/rain/a/20261120A0D3RD00"},
            {"name": "东方网·纵相（第一财经）", "url": "https://nw.eastday.com/bjzx/20261120/7d1eab904c844d588ee2a6ac19ae04eb.html"},
        ],
    },
    {
        "date": "2026-11-19",
        "who": "musk",
        "title": "特斯拉Cybercab登陆达拉斯成第二个运营城市，V1.5车型出厂集成星链天线",
        "summary": "11月19日（北京时间20日凌晨），特斯拉Robotaxi官方账号宣布「Howdy Dallas，Cybercab已来到你的城市」，专用自动驾驶出租车Cybercab正式在达拉斯向公众开放，成为继9月奥斯汀之后第二个投入该无方向盘、无踏板双座车型的城市。达拉斯此前已于今年4月启动基于Model Y的Robotaxi服务、覆盖约81平方英里，Cybercab加入标志当地从改装车向专用Robotaxi升级；用户可通过Robotaxi应用预约。新一批车辆采用V1.5版本，配备出厂集成式星链天线及新增的后备箱摄像头；特斯拉AI负责人阿肖克·埃卢斯瓦米称此次扩展「几乎不需要额外的工程投入」。奥斯汀自9月4日起开放Cybercab预约，官方10月披露当时已有逾300辆在运营，目前得州登记的Cybercab总量约773辆。特斯拉称将持续优化覆盖范围并推进向个人买家开放销售的计划（此前公布的私人购买价为29990美元）。事实引官方账号与媒体报道。",
        "sources": [
            {"name": "腾讯新闻", "url": "https://news.qq.com/rain/a/20261120A03JAD00"},
            {"name": "InsideEVs", "url": "https://insideevs.com/news/816139/tesla-cybercab-robotaxi-expands-to-dallas"},
        ],
    },
    {
        "date": "2026-11-19",
        "who": "huang",
        "title": "穆迪下调英伟达信用评级展望至「稳定」，指黄仁勋离任引发治理担忧",
        "summary": "据环球时报援引彭博社11月19日报道，国际信用评级机构穆迪将英伟达的信用评级展望从「正面」下调至「稳定」，理由是长期担任CEO的黄仁勋离任后，公司出现治理层面的担忧。穆迪声明称，此次下调意味着英伟达信用评级在未来12至18个月内不太可能获得上调；其分析师认为黄仁勋的退出「给公司的业务战略和财务政策带来了不确定性」。此为黄仁勋11月12日辞任、11月17日表态愿回归、11月18日董事会明确不打算复职并推进内外部继任者搜寻之后的信用评级连锁反应。市场方面，据媒体报道，北京时间11月20日英伟达收报145.98美元、市值约3.52万亿美元，已连跌6日；路透社引述分析师称，尽管公司业务依然强劲，但对未来股价走势趋于谨慎，折射出黄仁勋离职与AI巨额开支背后的风险。评级展望调整与股价数据引媒体及评级机构声明，观点归属原作者。",
        "sources": [
            {"name": "腾讯新闻/法治日报（环球时报）", "url": "https://news.qq.com/rain/a/20261120A07ZSQ00"},
            {"name": "网易/极目新闻", "url": "https://www.163.com/dy/article/LC68I0K8053469LG.html"},
        ],
    },
]


def main():
    with open(PATH, encoding="utf-8") as f:
        d = json.load(f)

    existing_titles = {it.get("title") for it in d["items"]}
    added = []
    for it in NEW:
        if it["title"] not in existing_titles:
            added.append(it)
    if not added:
        print("无新增（标题已存在），退出")
        return

    # 三条事件日均为 2026-11-19，与现有最新条目同日，按降序插在最前
    d["items"] = added + d["items"]
    d["updated"] = "2026-11-20"

    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"已插入 {len(added)} 条，updated={d['updated']}，items 共 {len(d['items'])} 条")
    for it in added:
        print(f"  [{it['who']}] {it['date']} {it['title'][:40]}...")


if __name__ == "__main__":
    main()
