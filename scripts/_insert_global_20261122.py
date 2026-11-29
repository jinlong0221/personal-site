#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""二米·海外动态 2026-11-22：插入 2 条合格新动态并回写 updated。"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "static", "data", "global.json")

NEW_ITEMS = [
    {
        "date": "2026-11-22",
        "who": "musk",
        "title": "特斯拉FSD V15北美启动首批推送，新增实景视图，马斯克称驾驶能力已超人类",
        "summary": "美国时间11月21日，特斯拉宣布FSD（监督版）V15在北美开始推送，首批安装包发给早期体验计划（EAP）用户，北京时间11月22日多家媒体报道。官方称此次升级覆盖端到端驾驶网络多个方面：视觉编码器与Robotaxi、Optimus人形机器人项目共享，以数百万条互联网视频训练；对安全关键场景的处理能力提升25倍、关键人工干预率明显改善——这是特斯拉自报口径，未公布完整测试数据，不等于事故率降低25倍。新版重点改善交通标志、小动物、道路散落物、链条与坑洼识别及深积水规避，优化学校区域和恶劣天气车速控制，增加测速摄像头主动减速、自行车架模式与戴帽子墨镜时的驾驶员注意力监测。全新Tesla Reality View（实景视图）由车载AI计算机实时生成车辆上方虚拟视角画面、非依赖游戏引擎，可点击画面目标引导行驶，支持全屏、地图与分屏；导航开始用车队路线偏好数据端到端学习（目前限于起终点附近），停车参考车主历史习惯。马斯克在X称V15「采用全新架构，值得称为超级智能，因为它的驾驶能力已超越人类智能」，并称12月向更广泛用户推送、会带来「特别的东西」。特斯拉中国客服11月22日表示正按国家法规积极推进辅助驾驶软件准备工作。V15仍是L2级监督式辅助驾驶，驾驶员须持续关注并随时接管；「超越人类」属马斯克本人评价，尚无独立第三方测试证实。",
        "sources": [
            {"name": "腾讯新闻/凤凰网科技", "url": "https://news.qq.com/rain/a/20261122A04XGO00"},
            {"name": "网易/每日经济新闻", "url": "https://www.163.com/dy/article/LCBSSL510512B07B.html"},
            {"name": "重庆日报（央视财经）", "url": "https://www.cqrb.cn/shishi/2026-11-22/2827344_pc.html"}
        ]
    },
    {
        "date": "2026-11-22",
        "who": "huang",
        "title": "纽约时报曝黄仁勋长期羞辱员工，加州检方称对英伟达调查涵盖州法刑事条款",
        "summary": "11月20日（北京时间21日凌晨）《纽约时报》刊发调查报道，11月22日多家中文媒体跟进：记者采访十余名现任及前任员工、查阅跨度20余年数百页法庭记录，称黄仁勋长期在会议等场合以当众羞辱、人身攻击及带暴力描述的言辞督促员工，视之为「磨练」，并列举2004年人资高级副总裁迈克尔·温斯顿因反对其行为被解雇、后以逾100万美元保密和解，以及2007年前律师佩蒂格鲁诉讼于2009年庭外和解两起旧案；报道还称其女儿黄敏珊亦被指效仿其管理方式，同时提到数千名员工联署希望他回归。黄仁勋发言人约翰·费舍尔回应称指控是「捏造」、来自被解雇员工的报复，英伟达拒绝置评；相关指控未经法院裁定成立。法律层面同步升级：加州总检察长罗布·邦塔在11月20日采访中表示，对英伟达芯片销售及是否误导投资者的调查同时核查是否存在州法下的刑事违规，「民事、刑事条款都包含在内」；他11月19日向英伟达发出调查传票，追查先进芯片或机密信息是否流向中国、公司是否就相关风险误导投资者，并强调调查仍处初步阶段、尚无结论或指控。此为辞任事件在职场文化与企业法律责任层面的新进展，指控与调查均未定性。",
        "sources": [
            {"name": "网易/科讯速报", "url": "https://www.163.com/dy/article/LCC0SSU00556HT8V.html"},
            {"name": "金十数据", "url": "https://flash.jin10.com/detail/20261122011740835800"},
            {"name": "中时新闻网", "url": "https://www.chinatimes.com/cn/realtimenews/20261122000650-260405"}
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

    data["updated"] = "2026-11-22"

    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print(f"written {len(to_add)} items; total={len(data['items'])}; updated={data['updated']}")


if __name__ == "__main__":
    main()
