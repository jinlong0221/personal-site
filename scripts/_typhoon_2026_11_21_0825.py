#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2026-11-21 早班 08:25 台风板刷新：西太无台、近海5-7级风、射阳晨雾转晴、综合低。"""
import json, io, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, 'static/typhoon.json')
with io.open(P, encoding='utf-8') as f:
    d = json.load(f)

T = '2026-11-21T08:25:00+08:00'
LEAD = ('〔2026-11-21 08:25 早班刷新·多源交叉验证〕射阳(合德镇)综合风险〔低〕'
        '(海区大风黄警已到期·寒潮蓝警已解除·近海5-7级风·西太无活跃台风·晨雾转晴)。'
        '① 本地预警：射阳县气象台11-19 11:08续发的海区大风黄警已于20日白天到期、随冷空气减弱过程结束，'
        '晚班/早班复检未见新预警；国家级寒潮蓝警11-19 06时已解除、盐城市气象台09:37同步解除。'
        '② 海洋天气公报（中央气象台11-20 18时）：20日20时至21日20时渤海/渤海海峡/黄海大部/东海北部5-6级阵风7级偏北到西北风，'
        '巴士海峡/南海东北部与中部6-7级阵风8级东北风；21日20时至22日20时渤海5-6级西南风、'
        '巴士海峡/南海东北部和中东部6-7级阵风8级偏东到东北风。'
        '未来4~7天（11/23夜-27日白天）东海大部/南海大部6-8级阵风9级、台湾海峡8-9级阵风10级减弱至6-7级(forecast、可能调整)。'
        '③ 台风本体：中国海警局11-20《未来一周海洋环境预警报（11/21-11/27）》——预计未来一周西北太平洋和南海海域无台风生成、'
        '我国沿海无台风风暴潮过程；射阳零台风直接影响。'
        '④ 射阳实况(墨迹天气11-21/中国气象局11-21 08:05)：晨雾、能见度约5公里、约1-6℃、湿度87%，预计9时转晴、白天最高约12℃，'
        '未来24日最低探至0℃、28日有降雨(forecast、可能调整)。天气晴好、无降雨预警。'
        '海上作业/渔业/港口注意近海5-7级风过程；未来远海大风与降温为预报、可能调整(forecast待官方确认)。')

d['updated'] = T
d['status'] = LEAD
d['summary'] = LEAD
d['statusShort'] = '黄警到期'
d['statusLevel'] = 'warn'
d['headline'] = '海区黄警到期·寒潮解除·近海5-7级风·西太无台·晨雾转晴·综合低'
d['riskLevel'] = '低'
d['riskLabel'] = '海区黄警到期·寒潮解除·近海5-7级风·西太无台·综合低'
d['riskNote'] = LEAD
d['current'] = {'time': T, 'timeText': LEAD}

sy = d['sheyang']
sy['riskLevel'] = '低'
sy['riskLabel'] = '海区黄警到期·寒潮解除·近海5-7级风·综合低'
sy['riskNote'] = LEAD
sy['status'] = '黄警到期'

feed_item = {
    'time': '11月21日 08:25',
    'tags': [
        {'text': '早班刷新', 'class': 'tag-info'},
        {'text': '海区黄警到期', 'class': 'tag-info'},
        {'text': '寒潮解除', 'class': 'tag-info'},
        {'text': '近海5-7级风', 'class': 'tag-warn'},
        {'text': '西太无台', 'class': 'tag-info'},
        {'text': '晨雾转晴', 'class': 'tag-info'},
        {'text': '综合低', 'class': 'tag-info'}
    ],
    'text': LEAD
}
d['feed'] = [feed_item] + [x for x in d['feed'] if x.get('time') != '11月21日 08:25'][:7]

d['timeline'] = [{'time': T, 'text': LEAD}] + [x for x in d['timeline'] if x.get('time') != T][:13]

srcs = d.get('sources', [])
tag = '2026-11-21 08:25 早班刷新'
add = [s for s in [
    tag + '｜中国海警局《未来一周海洋环境预警报（11月21日-11月27日）》：西北太平洋和南海无台风生成。',
    tag + '｜中央气象台11-20 18时《海洋天气公报》：近海5-7级风、未来4-7天东海/南海6-8级阵风9级(forecast)。',
    tag + '｜墨迹天气11-21射阳实况：晨雾、能见度约5km、1-6℃、9时转晴。'
] if s not in srcs]
d['sources'] = srcs + add

with io.open(P, 'w', encoding='utf-8') as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write('\n')
print('[ok] 台风早班刷新完成：updated=%s feed=%d timeline=%d track=%d(不动) sources +%d' % (
    d['updated'], len(d['feed']), len(d['timeline']), len(d['track']), len(add)))
