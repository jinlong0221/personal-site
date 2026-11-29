#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""二米·海外动态 2026-11-17 追更：新增 2 条 + 并入黄仁勋 11-16 条目后续 + updated 回写。"""
import json

P = "static/data/global.json"
d = json.load(open(P, encoding="utf-8"))

# 幂等：若已插入则跳过
if any(it.get("title", "").startswith("马斯克发帖确认再度访华") for it in d["items"]):
    print("ALREADY INSERTED")
    raise SystemExit(0)

item_visit = {
    "date": "2026-11-17",
    "who": "musk",
    "title": "马斯克发帖确认再度访华，11月18日随特朗普赴深圳APEC，FSD落地成关键议题",
    "summary": "11月17日，马斯克在社交平台X一条关于纽约DealBook峰会的帖文下留言称「我会在中国，所以届时将由数字版的我出席（这个峰会）」，确认缺席11月18日的纽约峰会。据《南华早报》及多家媒体报道，马斯克将于11月18日随特朗普访华团抵达深圳、参加APEC工商领导人峰会，这是继今年5月之后他第二次随团访华；白宫官员向媒体确认马斯克将参加中国行程，并称其「是国家安全的重要部分」。报道指FSD（完全自动驾驶能力）在中国更大规模落地是此行关键议题：特斯拉5月宣布监督版FSD已完成技术与地图层面的配套准备，但面向普通车主的完整版至今未推送、仍需监管审批；马斯克在10月财报电话会上称中国本土车企竞争激烈、特斯拉尚未建立明显优势，正与监管部门沟通争取更广泛许可，但未给出开放日期。马斯克此访亦与其旗下特斯拉、SpaceX的合并谈判交织——知情人士称交易有望12月对外公布、最晚推迟至2027年初落地（媒体引述知情人士，合并尚未官宣）。事实与观点引媒体及马斯克公开表态；FSD落地时点与合并均未获官方确认。",
    "sources": [
        {"name": "网易/CNMO科技（南华早报）", "url": "https://www.163.com/dy/article/LBUQ68H3051191D6.html"},
        {"name": "腾讯新闻", "url": "https://news.qq.com/rain/a/20261117A0A8E800"},
        {"name": "中评网", "url": "https://bj.crntt.com/doc/1_0_107257348_1_1117151858.html"},
    ],
}

item_berlin = {
    "date": "2026-11-16",
    "who": "musk",
    "title": "特斯拉拟投30亿欧元扩建德国柏林工厂，2029年生产Cybercab、规划年产最高100万辆",
    "summary": "当地时间11月16日，特斯拉宣布计划投资约30亿欧元（约33亿美元）扩建位于德国柏林附近格伦海德的超级工厂，为在欧洲生产Cybercab无人驾驶出租车布局生产设施。特斯拉德国工厂负责人安德烈·蒂里希（André Thierig）确认，Cybercab德国生产线预计2029年首次投产；公司计划于年底前提交建设许可申请、2027年上半年动工，新厂房位于现有主厂房北侧、占地约50万平方米（约70个足球场、约为现有主车间两倍），远期目标年产最高100万辆Cybercab，但官方未给出达产时间表。投资还包括附属建筑与新增污水处理设施，特斯拉已开始为项目招聘数百名建设与生产规划人员。该厂现生产Model Y（周产量已由约5000辆提升至约7000辆），并计划2027年年中启动18吉瓦时电池电芯生产；勃兰登堡州州长沃伊德克对此表示欢迎。报道同时指出，Cybercab能否在欧洲大规模运营仍取决于监管——其无方向盘、无踏板设计在美国的合规性正被NHTSA调查，受监督版FSD目前仅获荷兰等11个欧盟国家认可、覆盖全欧盟的统一审批仍在审议。事实与观点引媒体，百万辆产能属公司规划目标。",
    "sources": [
        {"name": "环球网（TechCrunch）", "url": "https://3w.huanqiu.com/a/c36dc8/4U3vzxXO9qP?agt=23"},
        {"name": "中国金融信息网/财联社", "url": "https://m.cnfin.com/gs-lb//zixun/20261117/4496394_1.html"},
    ],
}

# 把柏林工厂条目插到 11-16 黄仁勋条目之后
idx_huang = next(i for i, it in enumerate(d["items"])
                 if it.get("date") == "2026-11-16" and it.get("who") == "huang")
d["items"].insert(idx_huang + 1, item_berlin)
# 访华条目置顶（11-17）
d["items"].insert(0, item_visit)

# 黄仁勋 11-16 条目：并入「董事会否认回归」新进展 + 追加 2 源
for it in d["items"]:
    if it.get("date") == "2026-11-16" and it.get("who") == "huang":
        addendum = (
            "11月16—17日事件出现新转折：路透社与CNBC援引三名知情人士报道，英伟达董事会目前并未考虑让黄仁勋复职、"
            "当前重点是独立调查（已聘沃奇尔·立普顿律所牵头）；加拿大广播公司称「与黄仁勋站在一起」联署截至16日已超18万人"
            "（另据联合早报报道含约9.4万名股东、逾8800名自称现任员工，身份均自行申报、未经独立核实）。特朗普16日启程访亚洲前"
            "公开表态「不介意」黄回归、称其「吸取了深刻教训」，OpenAI的奥特曼称黄「一直是我的英雄，英雄也有缺点」；"
            "但财长贝森特仍主张从外部物色继任者。据新浪财经，多家家族办公室三季度减持英伟达（含索罗斯家族办公室），"
            "自丑闻曝光以来市值累计蒸发约8000亿美元。事实与观点引媒体，回归与否、联署身份均未获官方证实。"
        )
        if "事件出现新转折" not in it["summary"]:
            it["summary"] += addendum
        existing_urls = {s["url"] for s in it["sources"]}
        for s in [
            {"name": "腾讯新闻/环球时报", "url": "https://news.qq.com/rain/a/20261117A05IL400"},
            {"name": "参考消息/联合早报", "url": "https://ckxxapp.ckxx.net/pages/2026/11/17/f37e3934879c43be920cfd5b9051f1dc.html"},
        ]:
            if s["url"] not in existing_urls:
                it["sources"].append(s)
        break

d["updated"] = "2026-11-17"
json.dump(d, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
open(P, "a", encoding="utf-8").write("\n")
print("items:", len(d["items"]), "| updated:", d["updated"])
