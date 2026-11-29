# -*- coding: utf-8 -*-
import json, io

p = 'static/typhoon.json'
with io.open(p, encoding='utf-8') as f:
    d = json.load(f)

STAMP = '〔2026-11-15 21:00 晚班复核·多源交叉验证〕'
core = ('射阳(合德镇)综合风险〔低〕(收尾监测·大雾预警解除·夜间雾转多云·冷空气大风临境)。'
        '① 台风：西太无活跃台风(中央气象台台风网确认)、查帕卡#32停编、尼伯特#33未编号不影响我国。'
        '② 大雾预警解除：中央气象台11/15 18时解除大雾橙色预警(范围缩小强度减弱)，'
        '但15日夜间至16日上午河北南部、河南南部、安徽北部、江苏西南部、四川盆地南部等地仍有雾、局地强浓雾(能见度<200米)；'
        '射阳不在此次雾区名单，墨迹21时射阳实况雾/13℃/湿度85%/能见度4600m/西北风3级、预计22点转多云，属非预警级。'
        '③ 冷空气(官方预报·forecast待官方确认)：中央台15-16日影响长江以北、17-18日加强、'
        '中东部4-6级风阵风7-8级局地9级+、海区6-8级阵风7-9级、19日晨0℃线南压苏皖北部、'
        '17日夜间至21日白天黄海大部6-7级阵风8级；17-22日全国大部扩散条件好、无明显雾和霾。'
        '④ 射阳截至21:00零在效台风/大雾/暴雨/大风预警。综合〔低〕收尾监测，重点转17-18日冷空气大风降温；保持监测、待新系统上板。')

d['updated'] = '2026-11-15T21:00:00+08:00'

# current：只刷时间与描述字段，经纬度/气压历史值沿用
d['current']['time'] = '2026-11-15T21:00:00+08:00'
d['current']['timeText'] = STAMP + core
d['current']['intensity'] = ('大雾预警解除(中央台11/15 18时解除大雾橙警)、西太无活跃台风；'
                             '射阳21时雾转多云(非预警级)。综合〔低〕收尾监测。冷空气临境(官方预报·forecast待官方确认)。')
d['current']['intensityShort'] = '综合低·大雾预警解除·雾转多云'
d['current']['motion'] = core

# status / summary / riskNote：前置21:00段，保留历史
for k in ('status', 'summary', 'riskNote'):
    old = d.get(k, '') or ''
    d[k] = STAMP + core + '\n' + old

d['statusShort'] = '收尾监测'
d['headline'] = '射阳大雾预警解除·夜间雾转多云·西太无台·综合低'

# feed：前置21:00续报，最多8条
new_feed = {
    "time": "11月15日 21:00",
    "tags": [
        {"text": "收尾监测", "class": "tag-info"},
        {"text": "大雾橙警解除", "class": "tag-info"},
        {"text": "雾转多云", "class": "tag-info"},
        {"text": "西太无台风", "class": "tag-info"},
        {"text": "综合低", "class": "tag-info"},
        {"text": "冷空气大风", "class": "tag-warn"},
        {"text": "forecast待确认", "class": "tag-info"}
    ],
    "text": STAMP + core
}
d['feed'] = [new_feed] + [x for x in d['feed'] if x.get('time') != '11月15日 21:00']
d['feed'] = d['feed'][:8]

# sources：前置21:00权威源记录
src21 = {"name": ("多源核实（2026-11-15 21:00 晚班复核）：① 中央气象台11/15 18时环境气象公报解除大雾橙色预警"
                  "（大雾范围缩小强度减弱），15夜间至16上午河北南部、河南南部、安徽北部、江苏西南部、四川盆地南部仍有雾局地强浓雾<200米，"
                  "17-22日全国大部无明显雾和霾（nmc.cn 环境气象公报/weather.cma.cn）。② 中央气象台11/15 20时交通气象预报："
                  "江苏南部等地局地有雾（m.nmc.cn/publish/traffic.html）。③ 墨迹天气射阳21时实况：雾/13℃/湿度85%/能见度4600m/西北风3级、22点转多云。"
                  "④ 中央气象台台风网确认西太平洋无活动台风。⑤ 冷空气17-18日加强预报同前（forecast待官方确认）。")}
def _sname(s):
    return s.get('name', '') if isinstance(s, dict) else (s if isinstance(s, str) else '')

if not any('21:00 晚班复核' in _sname(s) for s in d.get('sources', [])):
    d['sources'] = [src21] + d.get('sources', [])

with io.open(p, 'w', encoding='utf-8') as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write('\n')

print('updated:', d['updated'])
print('feed len:', len(d['feed']), 'feed0:', d['feed'][0]['time'])
print('track len (unchanged):', len(d['track']))
print('current.time:', d['current']['time'])
print('DONE')
