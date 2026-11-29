# -*- coding: utf-8 -*-
"""压缩 11-27 晚班 3 条新稿 summary 到 50-180 字"""
import json, io
BASE = "/Users/chenjinlong/陈金龙/代码与脚本/个人知识网站/hugo-site/"

NEW_SUM = {
    "static/zisha-news.json": "中国新闻报11-27稿（云南网转载）与中国新闻网、腾讯新闻同日同题三源交叉：广东援疆牵线宜兴制陶技艺落地新疆伽师，七彩山丹霞紫砂矿做成「西域明珠壶」，镌刻十二木卡姆纹样、壶钮复刻胡杨；已研发300余款产品、多款入选「新疆礼物」，年产值破3000万元，带动500余人就业、人均月增收超2500元。属紫砂产业援疆动态，非名家壶拍卖成交。",
    "static/console-news.json": "凤凰网科技引快科技11-27、腾讯新闻11-27同日稿，援引日本GAZLOG交叉：部分Switch 2被曝冷却后无法开机、升温后恢复，怀疑英伟达SoC与主板焊锡接合不良；TV模式实测17-19W远超初代7W，冷热循环加剧焊点裂纹。重植CPU焊锡可修复部分机器，另有供电短路需换主板。任天堂11-16起上调日本维修价至37400日元，原因待官方确认。",
    "static/tesla/fsd-news.json": "新浪财经11-27与WiseVoter、WEEX英文稿（均引Benzinga）三源交叉：马斯克在X转发用户暴雨驾驶视频并称特斯拉拥有「超人视觉」——挡风玻璃积水眩光下，FSD V15可视化仍稳定追踪车辆与蓝色路径；他还类比FSD为「现实版GTA」，隔夜股价涨约2.22%至388.57美元。单条视频非独立测试，Model Y取消方向盘或出租进Robotaxi最早下月均待官方确认。",
}
for p, s in NEW_SUM.items():
    d = json.load(io.open(BASE + p, encoding="utf-8"))
    d["news"][0]["summary"] = s
    with io.open(BASE + p, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("%s sum=%d content=%d" % (p, len(s), len(d["news"][0]["content"])))
