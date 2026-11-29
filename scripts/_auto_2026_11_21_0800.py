#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2026-11-21 早班 08:00 自动更新：特斯拉/漫威/射阳 前置11-21当日稿；票房复核。"""
import json, io, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load(rel):
    with io.open(os.path.join(ROOT, rel), encoding='utf-8') as f:
        return json.load(f)

def save(rel, d):
    with io.open(os.path.join(ROOT, rel), 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
        f.write('\n')

def prepend(news, item, maxn=8):
    news = [x for x in news if x.get('date') != item['date'] or x.get('summary', '')[:20] != item['summary'][:20]]
    return [item] + news[:maxn-1]

# ============ 1. 特斯拉：意大利批准辅助驾驶系统（欧盟主要市场首证） ============
p = 'static/tesla-news.json'
d = load(p)
d['updated'] = '2026-11-21'
item = {
    "date": "2026-11-21",
    "tags": [
        {"text": "FSD欧洲", "class": "hot"},
        {"text": "意大利认证", "class": "info"},
        {"text": "TAD", "class": "info"}
    ],
    "summary": "意大利交通部11-20（当地时间、周五）向特斯拉辅助驾驶系统颁发临时型式认证，成为欧洲第12个、也是欧盟四大主要汽车市场中首个放行该系统的国家；系统更名TAD（Tesla Assisted Driving）、以OTA推送、订阅价99欧元/月，欧盟层面整体审批投票预计12月进行。",
    "content": "新能源车网11-21、Metapress 11-21多源交叉：意大利交通部长萨尔维尼11-20在社交平台X确认，交通部在完成技术可行性评估后向特斯拉辅助驾驶系统（原FSD监督版、近期更名TAD）颁发临时型式认证，意大利由此成为欧洲第12个放行国、也是德法西意四大欧盟主要市场中第一个。此前该系统4月获荷兰RDW认证，后续立陶宛、爱沙尼亚、丹麦、比利时等陆续跟进，多为小规模市场；意大利城市路网密集、混合交通复杂，被视为后续德法西审批的重要参考样本。系统定位L2级驾驶辅助、驾驶员须全程监管，涵盖高速与城市导航辅助、自动变道、交通信号识别、自动泊车等，经OTA远程升级推送（无需换硬件但需特定算力平台），订阅价99欧元/月；认证为临时性质、设有效期需期满前续期。特斯拉同日在X发布车辆自主穿越罗马街道的视频致谢。马斯克回应『Thank you, much appreciated!』。注：欧盟层面整体审批投票预计12月、99欧元定价与推送节奏均以官方为准（待官方确认）。",
    "url": "https://www.xinnengyuan100.com/news/tesla-assisted-driving-italy-approval-eu-20251121",
    "sources": [
        "新能源车网 11-21《特斯拉辅助驾驶系统意大利获批：欧盟主要市场首证，99欧元月订阅即将OTA推送》",
        "Metapress 11-21《Italy Grants Provisional Approval to Tesla's Assisted Driving System Ahead of EU Decision》",
        "Not a Tesla App《Tesla FSD Jailbroken in China, Fix Already on the Way》（提及Italy became the 12th EU country to approve）"
    ]
}
d['news'] = prepend(d['news'], item)
save(p, d)
print("[ok] 特斯拉 前置11-21意大利认证稿，共%d条" % len(d['news']))

# ============ 2. 漫威：复联5内地定档12/16细节 + 印度预售（多源） ============
p = 'static/marvel-news.json'
d = load(p)
d['updated'] = '2026-11-21'
item = {
    "date": "2026-11-21",
    "tags": [
        {"text": "复联5", "class": "hot"},
        {"text": "内地定档", "class": "info"},
        {"text": "预售", "class": "info"}
    ],
    "summary": "新浪娱乐11-21、游侠网11-21多源交叉：《复仇者联盟5：毁灭之日》确定12月16日内地上映、较北美12月18日提前两天，11张竖版单人海报可拼成群像长卷、毁灭博士居中、三大宇宙英雄合围；内地以2D/3D/IMAX/中国巨幕等多制式上映，上海首映礼定12月10日。",
    "content": "新浪娱乐11-21、游侠网11-21交叉：漫威影业官博放出《复仇者联盟5：毁灭之日》英雄集结海报，11张竖版单人海报竖排可拼为一幅超长横版群像——复仇者、神奇四侠、X战警三大宇宙英雄分列两侧、毁灭博士（小罗伯特·唐尼饰）居中心；雷神闪电变金色、洛基以故事之神造型登场、红色守卫换新制服等细节引讨论。影片正片时长166分钟、为MCU第二长片，内地定档12月16日（北美12月18日，内地领先两天），以2D/3D/CINITY/CINITY LED/IMAX/中国巨幕/杜比影院多制式上映。上海首映礼（影迷盛典）定12月10日19:00于浦发银行东方体育中心举行，唐尼、埃文斯、海姆斯沃斯及费奇将出席，为内地唯一路演站。猫眼『想看』上映前69天达25.3万、接近《复联4》同期26.4万。另据Bhaskar English 11-21报道，影片印度预售已破4.2亿卢比、全球预售约1.5亿美元，为2026年度第二大超英片（仅次于《蜘蛛侠：崭新之日》）；首支完整预告24小时5.03亿观看、12月17日印度上映。预售与开画预测属行业估算、非官方定论（预测/非官方）。",
    "url": "https://ent.sina.cn/2026-11-21/detail-inizmmnr5325670.d.html",
    "sources": [
        "新浪娱乐 11-21《复仇者联盟5的上映时间和国内引进情况确定了吗？》",
        "游侠网 11-21《复仇者联盟5英雄海报出炉！内地12.16抢先上映》",
        "Bhaskar English 11-21《'Avengers: Doomsday' pre-sales cross ₹42 crore in India》"
    ]
}
d['news'] = prepend(d['news'], item)
save(p, d)
print("[ok] 漫威 前置11-21复联5定档/预售稿，共%d条" % len(d['news']))

# ============ 3. 射阳：11-21晨雾转晴实况 ============
p = 'static/sheyang-news.json'
d = load(p)
d['updated'] = '2026-11-21'
item = {
    "date": "2026-11-21",
    "tags": [
        {"text": "本地天气", "class": "info"},
        {"text": "晨雾转晴", "class": "info"},
        {"text": "降温在望", "class": "tag-green"}
    ],
    "summary": "墨迹天气11-21与永州气象信息网11-21 07:03交叉：射阳清晨现雾、能见度约5公里、气温约1℃（体感-2℃），预计9时转晴、白天最高约12℃；未来数日先升后降，24日最低探至0℃、28日有降雨。天气整体晴好，早晚寒凉注意添衣。",
    "content": "墨迹天气射阳县页11-21、永州气象信息网11-21 07:03、中国气象局射阳站11-21 08:05多源交叉：射阳11-21清晨出现雾、能见度约5000米，8时实况约1℃、湿度87%、体感-2℃；预计9时转晴，午间最高约12℃、北风转东北风3级，白天晴好、紫外线较弱、适宜出行，但早晚温差大、感冒易发。未来一周先升后降：22日晴转阴10~15℃、23日阴5~17℃、24日晴转多云0~9℃（最低温探底）、28日雨转多云；中国海警局11-20发布未来一周海洋环境预警报（11/21-11/27），西北太平洋和南海无台风生成、渤海黄海有多次6-8级大风过程，对射阳无台风直接影响（预报、可能调整）。本条为本地天气实况、与台风监测板互补成条。",
    "url": "https://qq.ip138.com/weather/jiangsu/sheyang_15tian.htm",
    "sources": [
        "墨迹天气 11-21 射阳县逐小时实况（晨雾·能见度5km·1℃）",
        "永州气象信息网 11-21 07:03《盐城天气预报15天》（射阳晴4~12℃）",
        "中国海警局 11-20《未来一周海洋环境预警报（11月21日-11月27日）》"
    ]
}
d['news'] = prepend(d['news'], item)
save(p, d)
print("[ok] 射阳 前置11-21天气实况稿，共%d条" % len(d['news']))

# ============ 4. 票房：例行复核，覆盖status/四字段日期前缀为11/21，不加milestones ============
p = 'static/marvel-boxoffice.json'
b = load(p)
b['updated'] = '2026-11-21T08:25:00+08:00'
mv = b['movie']
mv['status'] = "【11/21】全球 $2.52B／北美 $959M／海外 $1.56B／内地 ¥15.87亿，稳居 2026 年度冠军、全球影史第三。"
bo = mv['boxOffice']
bo['worldwide'] = "【11/21】全球累计 $2.52B（影史第三、2026 年度冠军）。"
bo['domestic'] = "【11/21】北美 $959M（年度第一、影史第一；BOM 口径）。"
bo['international'] = "【11/21】海外 $1.56B（BOM 口径）。"
bo['china'] = "【11/21】中国内地 ¥15.87亿（海外最大票仓）。"
bo.pop('oceania', None)
# sources 追加当日复核交叉源（去重）
srcs = b.get('sources', [])
add = [s for s in [
    "KinoBusiness 11-20 全球票房榜（蜘蛛侠崭新之日 $958,886,996 北美／$1,560,735,770 海外／$2,519,622,776 全球）",
    "飞天影业 11-19《2026全球电影票房榜》蜘蛛侠 $25.212亿登顶年度冠军",
    "虎扑 11-21（蜘蛛侠北美 $9.3517亿逼近星战7影史纪录、全球 $24.52亿、内地 ¥15.7264亿；单源口径差异留痕不采用）"
] if s not in srcs]
b['sources'] = srcs + add
save(p, b)
print("[ok] 票房 11-21复核完成（status/四字段覆盖，milestones %d条不追加，sources +%d）" % (len(b.get('milestones',[])), len(add)))
