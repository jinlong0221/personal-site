#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2026-11-18 早班 08:20 台风板续报：冷空气大风/寒潮在效、西太无台、综合低。"""
import json, io, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, 'static/typhoon.json')
with io.open(P, encoding='utf-8') as f:
    d = json.load(f)

T = '2026-11-18T08:20:00+08:00'
LEAD = ('〔2026-11-18 08:20 早班续报·多源交叉验证〕射阳(合德镇)综合风险〔低〕'
        '(冷空气大风蓝警续发·本地寒潮蓝警+海区大风黄警在效·西太无活跃台风)。'
        '① 中央气象台11/18 06时继续发布大风蓝色预警：18日08时至19日08时江苏等地有5-6级风、阵风7-9级，'
        '黄海大部海域7级、阵风8-9级，中部和南部部分海域8级、阵风9-10级；19日08时至20日08时黄海海域7-8级、阵风9-10级。'
        '② 海洋天气公报（中央气象台11/18 06时）：我国近海海域将有6-8级风，18日08时至19日08时黄海海域7级、阵风8-9级大风。'
        '③ 本地预警在效：射阳县气象台11/17 09:59寒潮蓝警（17-19日48小时降9-10℃、19-21日晨0-1℃）与11/17 11:01海区大风黄警'
        '（18-19日我县海区8-9级阵风）继续有效；盐城市09:52寒潮蓝警、10:35海区大风黄警同步在效。'
        '④ 台风本体：中央气象台11/18海洋天气公报及全球热带气旋监测确认，南海与西太平洋无活跃台风、今年第32号未生成；'
        '孟加拉湾风暴影响印度/斯里兰卡，远离我国，射阳零台风直接影响。'
        '⑤ 时段内影响（forecast·预报/可能调整，以官方为准）：18日射阳上午阴有零星小雨、中午到夜里多云，西北风4-5级阵风6-7级、6~14℃；'
        '18-19日海区8-9级阵风、19-21日晨0-1℃低温霜冻。海上作业、渔业养殖、港口航运重点防范18-19日海区大风与低温霜冻。')

d['updated'] = T
d['status'] = LEAD
d['summary'] = LEAD
d['statusShort'] = '预警在效'
d['statusLevel'] = 'warn'
d['headline'] = '冷空气大风蓝警续发·本地寒潮蓝警+海区大风黄警在效·西太无台·综合低'
d['riskLevel'] = '低'
d['riskLabel'] = '大风蓝警·寒潮蓝警·海区大风黄警·综合低'
d['riskNote'] = LEAD
d['current'] = {'time': T, 'timeText': LEAD}

sy = d['sheyang']
sy['riskLevel'] = '低'
sy['riskLabel'] = '冷空气大风蓝警·本地寒潮蓝警·海区大风黄警·综合低'
sy['riskNote'] = LEAD
sy['status'] = '预警在效'

# 前置 feed（最多 8 条）
feed_item = {
    'time': '11月18日 08:20',
    'tags': [
        {'text': '早班续报', 'class': 'tag-info'},
        {'text': '大风蓝警', 'class': 'tag-warn'},
        {'text': '寒潮蓝警', 'class': 'tag-warn'},
        {'text': '海区大风黄警', 'class': 'tag-warn'},
        {'text': '西太无台', 'class': 'tag-info'},
        {'text': '综合低', 'class': 'tag-info'}
    ],
    'text': LEAD
}
d['feed'] = [feed_item] + [x for x in d['feed'] if x.get('time') != '11月18日 08:20'][:7]

# 前置 timeline（最多 14 条）
d['timeline'] = [{'time': T, 'text': LEAD}] + [x for x in d['timeline'] if x.get('time') != T][:13]

# sources 追加当日复核留痕
src = d.get('sources', [])
tag = '2026-11-18 08:20 早班复查'
if not any(tag in str(s) for s in src):
    src.append('多源核实（2026-11-18 08:20 早班复查续报）：① 中央气象台11/18 06时大风蓝色预警续发（江苏5-6级阵风7-9级、黄海7-8级阵风9-10级）；② 中央气象台11/18 06时海洋天气公报（我国近海6-8级风、黄海7级阵风8-9级）；③ 射阳县11/17 09:59寒潮蓝警与11:01海区大风黄警、盐城市对应双预警继续在效；④ 中央气象台11/18海洋/热带气旋监测确认西太与南海无活跃台风。预报段（18-19日海区风力、19日晨低温）为forecast、可能调整，以官方最新发布为准。')
d['sources'] = src

with io.open(P, 'w', encoding='utf-8') as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write(u'\n')
print(f"OK typhoon: updated={d['updated']}, feed={len(d['feed'])}, timeline={len(d['timeline'])}, sources={len(d['sources'])}")
