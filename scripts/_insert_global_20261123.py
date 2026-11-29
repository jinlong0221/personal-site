#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""二米·海外动态 2026-11-23：插入 3 条合格新动态并回写 updated。"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "static", "data", "global.json")

NEW_ITEMS = [
    {
        "date": "2026-11-23",
        "who": "musk",
        "title": "马斯克称特斯拉有望2027年底前把星链内置全系车型，中国因「不合法」被排除",
        "summary": "11月23日，马斯克在X回应前PayPal总裁大卫·马库斯关于「普通特斯拉车型也应内置星链」的提议时称：「有望在明年年底前推出。这对无监督FSD很重要，可让乘客在任何地方都有高带宽网络用于工作和娱乐。」他随后补充「中国除外，因为星链在中国是违法的」。目前星链硬件已率先在Cybercab上测试集成，采用星链V5车载终端、由原厂直接整合进车顶结构而非外接配件；有行业人士称达拉斯部分测试Cybercab已完成硬件装配，但乘客目前尚无法实际连接使用。车载星链定位为无人监督版FSD的通信备份（避免车辆在网络盲区失联）及乘客高速上网，解决偏远地区蜂窝信号薄弱问题。中国被排除的核心原因是监管：星链未在中国取得卫星通信运营许可，特斯拉中国此前也明确国内在售车型仅用国内运营商地面网络、数据存储境内。需注意：这正是马斯克本人给出的「希望」时间表，并非特斯拉公布的确定发布排期，具体车型、定价、订阅方式均未披露；他今年7月财报电话会已提及星链按合法地区逐步下放，本次首次以「中国不合法」为公开理由明确排除，且首次给出「2027年底前后」时点。无监督FSD（无需驾驶员监督）与当前推送的监督版FSD（须随时接管）是不同等级，本次表态不代表无监督FSD已获批或落地。",
        "sources": [
            {"name": "腾讯新闻", "url": "https://news.qq.com/rain/a/20261123A07L6E00"},
            {"name": "新浪科技（快科技）", "url": "https://k.sina.com.cn/article_1642634100_61e89b7404001tuyl.html"},
            {"name": "Starlink News", "url": "https://starlink-news.com/2026/11/23/musk-eyes-built-in-starlink-for-more-teslas-by-late-2027"}
        ]
    },
    {
        "date": "2026-11-22",
        "who": "huang",
        "title": "美财长贝森特改口「不反对黄仁勋回归」，特朗普发文盼英伟达董事会重新聘用",
        "summary": "辞任/回归风波出现新转折。11月22日，美国财长贝森特接受哥伦比亚广播公司《面对全国》节目采访，主持人问特朗普支持黄仁勋复职是否与其一周前「须从公司外部物色CEO」的主张矛盾，贝森特答：「嗯，黄仁勋现在已经是公司外部人士了。」被追问是否认为其回归是好主意，他未直接肯定或否定，只说「我们必须先查清责任到底是谁的，是不是公司存在一些恶意违规人员」；他还称中国间谍说法是「转移焦点」，重点是英伟达内部合规文化还是个人缺失问题，仍在等公司说明。英国《金融时报》11月22日解读为贝森特「不会反对」黄仁勋重返，调门较一周前明显放软——彼时他指责英伟达存在「不守规矩的文化」、要求董事会10天内就出口管制合规作出说明。同日（11月22日）特朗普在自己的社交平台发文：「我希望英伟达董事会重新聘用黄仁勋，这对公司和美国都是最好的选择」，为其近期第二次公开挺黄（11月20日已在白宫记者会表态）。受此影响英伟达周一盘前/暗盘一度涨逾8%，但当日属科技股普涨行情，涨幅难以单独归因于表态。英伟达董事会此前已明确无意让黄复职，并聘请猎头海德思哲物色内外部候选人；临时CEO仍为克雷斯。贝森特态度转变与特朗普再度喊话均属政界表态，董事会立场未变，黄是否回归仍无定论。",
        "sources": [
            {"name": "参考消息（引金融时报）", "url": "https://ckxxapp.ckxx.net/pages/2026/11/23/7def75a912ba40638df751da7c8ac1c3.html"},
            {"name": "腾讯新闻/环球时报", "url": "https://news.qq.com/rain/a/20261123A09I2X00"},
            {"name": "网易/蓬勃新闻（引界面新闻）", "url": "https://www.163.com/dy/article/LCEAR4N10550AVKV.html"}
        ]
    },
    {
        "date": "2026-11-22",
        "who": "musk",
        "title": "马斯克称存储涨价令AI4成本翻倍、AI4.5内存缩至24GB，AI5改供Optimus、警告2027年AI「钱荒」",
        "summary": "11月22日，马斯克在X连续发帖披露特斯拉芯片路线与成本变化。他称因内存与存储芯片涨价，AI4车载系统的物料成本「已是原来的两倍」（未给具体金额与起始时间）；并称规划中的AI4.5因「RAM超级贵」把内存从32GB削减至24GB、称性能提升主要来自更快的LPDDR5X——这些均为其本人说法，未附账目。路线图关键变化：下一代AI5芯片将首先用于Optimus人形机器人及AI超算，汽车「将继续使用AI4」，他称AI4「已经足以支撑超人类驾驶」，未给出汽车切换AI5的时间表（此前外界预期2027年前后上车）。他另称AI5算力约为AI4的12倍/约一个数量级，属本人估计、未经独立测量。同日他还警告2027年AI行业将出现「非常夸张」的现金短缺：从支付算力费用到稳定产生收入即便只差数月，仅营运资金缺口就可能达数千亿美元，问题在于收付款时间差而非芯片单价。上述均为马斯克个人判断与产品规划表态，非特斯拉正式公告，「超人类驾驶」亦非监管结论；受AI服务器挤占产能影响，三星DRAM产能已被指排至2029年、客户寻求签至2031年。此条聚焦其芯片路线与成本表态，与11月22日已录的FSD V15北美推送条目属不同事件。",
        "sources": [
            {"name": "腾讯新闻/芯智讯", "url": "https://news.qq.com/rain/a/20261123A09WJ700"},
            {"name": "网易/芯智讯", "url": "https://www.163.com/dy/article/LCE9LP5M0511838M.html"},
            {"name": "BigGo Finance", "url": "https://finance.biggo.com/news/86924b49-74e2-4ef1-aa09-e5fb0f3de410"}
        ]
    }
]


def main():
    with open(PATH, encoding="utf-8") as f:
        data = json.load(f)

    existing = {(i.get("date"), i.get("title")) for i in data["items"]}
    to_add = [i for i in NEW_ITEMS if (i["date"], i["title"]) not in existing]
    if len(to_add) != len(NEW_ITEMS):
        raise SystemExit("重复条目，终止写入")

    # 按 date 降序插入，同日新条目置于最前
    for item in to_add:
        pos = 0
        for idx, old in enumerate(data["items"]):
            if old["date"] <= item["date"]:
                pos = idx
                break
        else:
            pos = len(data["items"])
        data["items"].insert(pos, item)

    data["updated"] = "2026-11-23"

    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print(f"written {len(to_add)} items; total={len(data['items'])}; updated={data['updated']}")


if __name__ == "__main__":
    main()
