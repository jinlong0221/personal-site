#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2026-11-20 21:00 晚班自动更新：漫威新增1条 + 台风/票房21:00复核戳。"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load(rel):
    with open(os.path.join(ROOT, rel), encoding='utf-8') as f:
        return json.load(f)

def save(rel, d):
    with open(os.path.join(ROOT, rel), 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=2)

# ── 1. 漫威：前置新增 11-20 罗莎里奥·道森「夜护士」删减戏份首曝剧照 ──
mv = load('static/marvel-news.json')
assert mv['news'][0]['date'] == '2026-11-19', mv['news'][0]['date']
dawson = {
    "date": "2026-11-20",
    "tags": [
        {"text": "蜘蛛侠崭新之日", "class": "hot"},
        {"text": "夜护士回归", "class": "info"},
        {"text": "加长版重映", "class": "info"}
    ],
    "summary": "罗莎里奥·道森11-20在社交平台首曝《蜘蛛侠：崭新之日》剧照，正式确认回归饰演「夜护士」克莱尔·坦普尔；这段此前被正片剪掉的医院戏份将随12月4日加长版重映放回，同批还有数段未公开画面。属11-19加长版开票消息的演员本人续报，档期以官方为准。",
    "content": "网易11-20 19:08、腾讯搜索11-20多源交叉：罗莎里奥·道森（Rosario Dawson）在Instagram晒出剧照——她身着护士服站在汤姆·赫兰德饰演的蜘蛛侠身旁，后者穿病号服、戴蜘蛛侠面罩。她配文『这是属于我们友好邻居蜘蛛侠的崭新崭新的一天』，并称很期待12月4日起在大银幕欣赏这部创纪录影片的加长版新场景。这段戏此前被剪出院线版，道森曾在8月《夜魔侠》粉丝问答中证实客串被删；如今随加长版重映被放回，同批新增约10分钟未曝光镜头与数个惊喜。剧情位置指向影片结尾医院场景——蜘蛛侠如何不暴露身份被治好，答案很可能是道森角色直接照料了他。克莱尔·坦普尔2015年首现《夜魔侠》第一季，横跨《杰西卡·琼斯》《卢克·凯奇》《铁拳》《捍卫者联盟》，2018年《卢克·凯奇》第二季后暂别；随着查理·考克斯、乔·博恩瑟相继回归MCU，道森复出补上Netflix捍卫者阵营最后一块拼图。影片由德斯汀·丹尼尔·克雷顿执导，全球票房已约25亿美元。此为11-19『加长版定档开票含Dawson回归』的演员本人实证续报，非独立新片定档；12月4日重映档期以索尼/漫威官方最终公告为准（待官方确认）。",
    "url": "https://www.163.com/dy/article/LC6UMPPT05561FZ0_pdya11y.html",
    "sources": [
        "网易 11-20 19:08《被删戏份回归！罗莎里奥·道森晒蜘蛛侠新片段，护士克莱尔回来了》",
        "网易《罗莎里奥·道森回归漫威，戏份曾被正片删掉》（夜护士医院戏份/加长版新场景交叉）",
        "腾讯搜索 11-20《罗莎里奥·道森回归〈蜘蛛侠：崭新之日〉，夜护士删减片段终于回来了》"
    ]
}
mv['news'].insert(0, dawson)
mv['news'] = mv['news'][:8]
mv['updated'] = '2026-11-20'
save('static/marvel-news.json', mv)
print(f'[ok] 漫威 +1 条 11-20 道森稿，news={len(mv["news"])}, updated={mv["updated"]}')

# ── 2. 台风：21:00 晚班复核戳（只刷时戳字段，track 41 点历史不动）──
ty = load('static/typhoon.json')
STAMP = '2026-11-20 21:00'
ISO = '2026-11-20T21:00:00+08:00'
BASE = ('〔2026-11-20 21:00 晚班复核·多源交叉验证〕射阳(合德镇)综合风险〔低〕'
        '(收尾监测·本地海区大风黄警已到期·寒潮蓝警已解除·近海5-7级风·西太无活跃台风)。'
        '① 本地海区大风黄警：射阳县气象台11-19 11:08续发、今天白天到期，盐城市/大丰同步；晚班复检未见新预警，随冷空气减弱过程结束。'
        '② 国家级预警：中央气象台11-19 06时已解除寒潮蓝警、盐城市气象台11-19 09:37同步解除；大风蓝警续发。'
        '③ 海洋天气公报：中央气象台11-20 18时《海洋天气公报》——20日20时至21日20时渤海/渤海海峡/黄海大部/东海北部5-6级阵风7级偏北到西北风，台湾海峡/巴士/北部湾/南海6-7级阵风8级；'
        '11-20 08时同源公报东海北部6-7级阵风8级西北风。未来4~7天11月23日夜至27日白天东海大部/南海大部6-8级阵风9级、台湾海峡8-9级阵风10级减弱至6-7级(forecast、可能调整)。'
        '④ 台风本体：中央气象台11-20 10时全球热带气旋公报——南太平洋『泽维尔』(XAVIER，4级15级48m/s、940hPa、向偏南移动逐渐减弱)与孟加拉湾『阿克万』(AKVAN，末报、登陆印度)均远离我国；西太平洋无活跃台风，对射阳零直接影响。'
        '⑤ 射阳实况(天气快照21时/open-meteo)：晴、约8℃；昨日午后晴10-11℃、能见度约30公里。天气晴好、无降雨预警。海上作业/渔业/港口注意近海5-7级风过程；未来4-7天远海大风与可能的降温为预报，可能调整(forecast待官方确认)。')
ty['updated'] = ISO
ty['status'] = BASE
ty['summary'] = BASE
ty['riskNote'] = BASE
ty['headline'] = '海区黄警到期·寒潮解除·近海5-7级风·西太无台·综合低'
ty['riskLabel'] = '海区黄警到期·寒潮解除·近海5-7级风·综合低'
ty['statusShort'] = '黄警到期'
ty['current'] = {"time": ISO, "timeText": BASE}
ty['sheyang']['riskLevel'] = '低'
ty['sheyang']['riskLabel'] = '海区黄警到期·寒潮解除·综合低'
ty['sheyang']['riskNote'] = BASE
ty['timeline'].insert(0, {"time": STAMP, "text": BASE})
ty['timeline'] = ty['timeline'][:16]
feed0 = {
    "time": "11月20日 21:00",
    "tags": [
        {"text": "晚班复核", "class": "tag-info"},
        {"text": "海区黄警到期", "class": "tag-info"},
        {"text": "寒潮解除", "class": "tag-info"},
        {"text": "近海5-7级风", "class": "tag-warn"},
        {"text": "西太无台", "class": "tag-info"},
        {"text": "综合低", "class": "tag-info"}
    ],
    "text": BASE
}
ty['feed'].insert(0, feed0)
ty['feed'] = ty['feed'][:8]
ty['sources'].insert(0, '多源核实（2026-11-20 21:00 晚班复核）：① 中央气象台11-20 18时《海洋天气公报》(20日20时-21日20时黄海大部/东海北部5-6级阵风7、台湾海峡/巴士/北部湾/南海6-7级阵风8)与11-20 08时公报(东海北部6-7级阵风8西北)，未来4-7天23夜-27日东海/南海6-8级阵风9、台湾海峡8-9级阵风10减弱(forecast)；② 中央气象台11-20 10时全球热带气旋公报(泽维尔南太平洋4级15级减弱、阿克万末报登陆印度、均远离我国)+RainViewer 08:32UTC确认中国附近无活跃热带气旋；③ 射阳县气象台11-19 11:08海区大风黄警(今天白天到期)、盐城/大丰同步；④ 中央气象台11-19 06时与盐城市气象台11-19 09:37解除寒潮蓝警；⑤ 天气快照21时射阳晴8℃(open-meteo)。预报段标forecast可能调整。')
ty['sources'] = ty['sources'][:67]
save('static/typhoon.json', ty)
print(f'[ok] 台风 21:00 复核戳，track={len(ty["track"])}, feed={len(ty["feed"])}, current={type(ty["current"]).__name__}')

# ── 3. 漫威票房：21:00 复核戳（status单行、四字段覆盖不追加、milestones留底不动、oceania已删）──
bx = load('static/marvel-boxoffice.json')
bx['updated'] = ISO
bx['movie']['updated'] = ISO
bx['movie']['status'] = '【11/20】全球 $2.52B／北美 $959M／海外 $1.56B／内地 ¥15.87亿，稳居 2026 年度冠军、全球影史第三。'
b = bx['movie']['boxOffice']
b['worldwide'] = '【11/20】全球累计 $2.52B（影史第三、2026 年度冠军）。'
b['domestic'] = '【11/20】北美 $959M（年度第一、影史第一；BOM 口径）。'
b['international'] = '【11/20】海外 $1.56B（BOM 口径）。'
b['china'] = '【11/20】中国内地 ¥15.87亿（海外最大票仓）。'
b.pop('oceania', None)
bx['sources'].insert(0, '21:00 晚班复核（票房数值稳定：KinoBusiness 11-19全球榜 $2,519,622,776／北美 $958,886,996／海外 $1,560,735,770 三源与站内 $2.52B/$959M/$1.56B 一致；新浪11-20汤姆·赫兰德累计票房榜稿再证蜘蛛侠单片约$2.4B量级属演员累计口径非单片增量；网易11-20道森夜护士删减戏份回归加长版属发行事件非票房增量。status严格单行、boxOffice四字段覆盖不追加、milestones历史留底不追加、oceania已删）。')
bx['sources'] = bx['sources'][:80]
save('static/marvel-boxoffice.json', bx)
print(f'[ok] 票房 21:00 复核戳，milestones={len(bx.get("milestones", []))}, status={bx["movie"]["status"][:20]}...')

print('=== ALL JSON UPDATES DONE ===')
