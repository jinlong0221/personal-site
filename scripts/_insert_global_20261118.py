#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""二米·海外动态 2026-11-18 追更：新增 1 条（英伟达 Q3 财报落地 + 黄仁勋首度发声愿回归/董事会拒绝）+ updated 回写。"""
import json

P = "static/data/global.json"
d = json.load(open(P, encoding="utf-8"))

TITLE_PREFIX = "英伟达Q3财报落地单季营收破千亿"
if any(it.get("title", "").startswith(TITLE_PREFIX) for it in d["items"]):
    print("ALREADY INSERTED")
    raise SystemExit(0)

item = {
    "date": "2026-11-18",
    "who": "huang",
    "title": "英伟达Q3财报落地单季营收破千亿，黄仁勋卸任后首度发声愿回归、董事会明确拒绝并首披离任原因",
    "summary": (
        "北京时间11月18日凌晨，英伟达发布2027财年第三季度财报（截至10月25日），这是黄仁勋11月12日辞任CEO后的首份财报："
        "单季营收1158亿美元、同比增长103%、环比增长20%，首次突破千亿美元，连续第17个季度超出华尔街营收预期；"
        "数据中心业务营收1076亿美元、同比增长110%，约占总营收93%；GAAP净利润653亿美元、同比增长105%；调整后毛利率74.9%。"
        "公司给出的第四财季营收指引约1300亿美元（正负3%）高于市场预期，且未计入来自中国的数据中心收入；"
        "临时CEO兼CFO克雷斯上调2028财年营收增速预期至约75%（此前约70%），称云厂商积压订单已达2.5万亿美元、三个月前为2万亿美元，"
        "Vera Rubin NVL72与Vera CPU已于三季度开始量产出货、采用台积电技术。财报发布前，黄仁勋在社交平台发布卸任后首次公开声明，"
        "称收到来自员工、投资者、商业伙伴与客户要求其回归的强烈呼声，表示「如果董事会认定我的回归符合股东、员工、公司及美国的最大利益，"
        "我将很荣幸重返CEO岗位」，并就其「不忠行为」向家人和员工道歉、承认在私生活中犯了「严重错误」；"
        "但在财报电话会上，董事会主席哈维·琼斯明确表示董事会不打算让黄仁勋复职、正同步考察内部与外部CEO候选人，"
        "并首次披露其离任原因——被发现存在不符合公司行为准则、标准和文化规范的个人行为后自愿辞去总裁、CEO及董事职务，董事会一致接受辞呈，"
        "称希望尽快任命正式CEO但不会仓促决定。克雷斯称对新云厂商的融资支持将转为「有选择、更审慎」、承诺仅在项目投产验收后生效，"
        "公司同日宣布与三星电子等在基板、封装领域的新协议，CPO（共封装光学）路线图按计划推进；财报发布后英伟达盘后涨约5%，"
        "带动台积电、美光等AI硬件与芯片股走高。事实与观点引媒体、公司财报及电话会，正式CEO继任人选尚未确定。"
    ),
    "sources": [
        {"name": "证券时报网", "url": "https://www.stcn.com/article/detail/4341237.html"},
        {"name": "腾讯新闻/新京报", "url": "https://news.qq.com/rain/a/20261118A05TJ300"},
        {"name": "中青在线/第一财经", "url": "https://news.cyol.com/gb/keji/articles/2026-11/18/content_WV7AY5f7xM.html"},
    ],
}

# 按 date 降序：新条目 2026-11-18 为最新，插数组头部
d["items"].insert(0, item)
d["updated"] = "2026-11-18"

json.dump(d, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
open(P, "a", encoding="utf-8").write("\n")
print("items:", len(d["items"]), "| updated:", d["updated"])
