# -*- coding: utf-8 -*-
import json, io, os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(p):
    with io.open(os.path.join(ROOT,p),encoding='utf-8') as f: return json.load(f)
def save(p,d):
    with io.open(os.path.join(ROOT,p),'w',encoding='utf-8') as f:
        json.dump(d,f,ensure_ascii=False,indent=2); f.write('\n')

def prepend(path, item, maxn=8):
    d=load(path)
    d['news']=[item]+[n for n in d['news'] if n.get('summary')!=item['summary']][:maxn-1]
    d['updated']='2026-11-21'
    save(path,d)
    print(f"[ok] {path}: {len(d['news'])} items, head {d['news'][0]['date']}")

# 1) 特斯拉：SpaceX 合并谈判 + 汇丰上调目标价（11-21 当日稿，多源）
prepend('static/tesla-news.json', {
  "date":"2026-11-21",
  "tags":[{"text":"SpaceX合并","class":"hot"},{"text":"汇丰研报","class":"info"},{"text":"待官方确认","class":"warn"}],
  "summary":"雅虎财经、雪球11-21交叉：汇丰将特斯拉评级由减持上调至持有、目标价从157美元升至359美元，采用收购/独立双情景各半估值——SpaceX按33%溢价收购合507美元、独立运营仅212美元。马斯克称两司『可能』更适合合并、已设独立董事特别委员会、需50%股东同意，交易最早12月公布，尚无协议条款（待官方确认）。",
  "content":"雅虎财经11-21《Tesla Sinks 8%…as AI Sell-Off Swamps HSBC Upgrade》、BigGo Finance 11-21、雪球11-21交叉：汇丰（HSBC）分析师Michael Tyndall于11-20（周五）将特斯拉评级从『减持』上调至『持有』，目标价从157美元大幅提升至359美元（约+129%），核心催化并非特斯拉盈利或交付改善，而是SpaceX潜在收购预期重构估值框架。新模型对收购情景与独立运营各赋50%权重：假设SpaceX按过去30日均价溢价33%收购，对应每股507美元；独立DCF估值每股212美元（较此前193美元上调，覆盖汽车、能源、FSD、Robotaxi、Dojo、Optimus与服务）。Tyndall指出两家公司客户群体不同、产业协同有限，合并更像是强化控制权：马斯克持SpaceX约39%股权但凭双层结构握约70%投票权、持特斯拉约20%，若合并完成其在合并实体持股稀释至约60%。马斯克11-18在DealBook峰会视频连线称两家公司『不一定需要合并，但合并起来大概更好』，并确认双方均已成立独立董事特别委员会研究合并；他强调任何交易须获特斯拉至少50%流通股股东支持，称这是『相当高的门槛』。报道称交易最早2026年12月或2027年初宣布，但目前无协议、无换股比例、无结构、无时间表。11-21美股AI与成长股抛售中特斯拉仍跌约5%-8%，汇丰上调未能托住股价。注：合并事项全部为媒体报道与机构情景测算，双方均未官宣具体方案，交易是否成行、条款与时点均待官方确认，勿据此做投资决策。",
  "url":"https://finance.yahoo.com/markets/stocks/articles/tesla-sinks-8-spacex-down-204555108.html",
  "sources":["雅虎财经 11-21《Tesla Sinks 8%, SpaceX Down 7%, Rivian Down 8% as AI Sell-Off Swamps HSBC Upgrade》",
             "BigGo Finance 11-21《HSBC Lifts Tesla to Hold, Sets $359 Target as SpaceX Deal Talk Reshapes Valuation》",
             "雪球 11-21《Anthropic首秀遇冷》（含汇丰上调特斯拉目标价、合并双情景估值详解）",
             "Gate 11-20《HSBC Raises Tesla Price Target to $359 on Potential SpaceX Merger》"]
})

# 2) 中药材：11-21 产地快讯（康美甘肃西部中药城 + 药植车间）
prepend('static/herbs-news.json', {
  "date":"2026-11-21",
  "tags":[{"text":"产地快讯","class":"hot"},{"text":"款冬花","class":"info"},{"text":"行情平稳","class":"tag-green"}],
  "summary":"康美甘肃西部中药城、药植车间11-21产地快讯交叉：甘肃西部逢集款冬花鲜货上市约138吨、8-12元/市斤成交走快，干货药厂货55-65元/公斤基本稳定；安国瓜蒌产新结束全瓜蒌统丝25-26元转稳，三台川麦冬因产大于销30-65元下行，岷县当归上货60-65吨、药厂货20-21元成交平稳。",
  "content":"康美甘肃西部中药城11-21逢集快讯与药植车间11-21《产地中药材收购价格行情》多源交叉：甘肃西部中药城当日货源上市量有所增加、外地商家询货，款冬花受关注——鲜货上市约138吨、成交8-12元/市斤（按含杆比例与花苞颜色定价，13元/11.3元/11元/10.5元各档均有成交），干货以新货为主、多数干度不足，药厂货55-65元/公斤、统货70-90元、选货100-120元，行情基本稳定、走动一般。柴胡切片55-61元/kg、药厂用1-3公分42-46元、5-10公分26-27元；地骨皮统货50-56元、淫羊藿统货135-150元、黄芩二三年生统货9-11元。其他产地：河北安国瓜蒌产新结束、全瓜蒌统丝25-26元转稳、选货28-35元，瓜蒌子饮片统货约23元；四川三台川麦冬产大于销、常规统货30-65元、生态统货65-110元，行情下行；甘肃西峰柴胡一年半切片好货约45元、药厂货37元；文峰康美市场黄芩寻货商家不减、二三年生统货约10元、暂稳；黑龙江绥化菟丝子净度95%上车价15.5-16元、产新后关注减弱；河南信阳蜈蚣16公分2.8元/条；岷县当归上货60-65吨、成交占上货20-25%、药厂货20-21元/kg、小条22-25元、中条26-31元、大条32-38元、特大条约42元，价格基本稳定。报价为产地参考口径、以实际成交为准，不作为投资依据。",
  "url":"http://mp.weixin.qq.com/s?__biz=MzI2NDI4NDIwMg==&mid=2247517303&idx=1&sn=97e86fa5c64c24684ba7702980c4d270",
  "sources":["康美甘肃西部中药城 2026-11-21《康美甘肃西部中药城市场快讯》",
             "药植车间 2026-11-21《2026年11月21日产地中药材收购价格行情》"]
})

# 3) 游戏主机：GTA6 带火线下主机游戏馆 + PS5 Pro 涨价（11-21 当日稿）
prepend('static/console-news.json', {
  "date":"2026-11-21",
  "tags":[{"text":"GTA6","class":"hot"},{"text":"主机游戏馆","class":"info"},{"text":"PS5 Pro涨价","class":"info"}],
  "summary":"蓝鲸新闻11-21走访＋Take-Two官方交叉：《GTA6》发售带火线下主机游戏馆，工作日包间基本全满、需提前预约，每小时约50-58元，有商家称日营业额3000多元、营业额翻倍；PS5 Pro持续走高，天猫港版数字版报15999元、国行11499元，较发售当天普涨1000-2000元、官方渠道一度售罄。",
  "content":"蓝鲸新闻11-21原创走访、Take-Two/Rockstar 11-20官方公告交叉：北京时间11-21凌晨Rockstar宣布《GTA6》首日零售额达37.9亿美元、创跨媒介娱乐首发纪录，超过影史票房冠军《复联4》全球总票房（约29亿美元）。游戏11-19发售、仅登陆PS5与Xbox Series X|S、无PC版，硬件门槛把部分玩家推向线下主机游戏馆。蓝鲸记者走访多家门店发现，即便工作日包间也基本全满、不预约难入内，黄金时段所剩无几、周末提前订完；定价普遍每小时五六十元（小包约58元/小时、大包两小时178元），有老板称『一天能做到3000多营业额、差不多翻一倍』，商家多不接待未成年人。硬件端同步走高：索尼今年4月上调PS5全系零售价、PS5 Pro国行建议零售价从5599元升至6299元；受GTA6拉动，国行PS5 Pro一度溢价至1.4万元、官方渠道售罄，截至发稿天猫自营国行PS5 Pro数字版报11499元、港版15999元，得物App国行数字版8899元、港版12056元，各平台较发售当天普涨1000-2000元。文章指出主机游戏馆二十万元上下即可开店、模式标准化，但爆款红利能否转化为回头客仍是新业态的考题。价格数据为电商/二手平台实时报价、波动较大，以官方渠道为准。",
  "url":"https://mp.weixin.qq.com/s?__biz=MzU2MDQwOTc2Mw==&mid=2247624674&idx=1&sn=a005f747bba8756522a874d8688a50e7",
  "sources":["蓝鲸新闻 11-21《PS5 Pro涨至1.6万元，《GTA6》带火主机游戏馆：工作日一座难求，有商家称营业额翻倍》",
             "Take-Two Interactive/Rockstar 11-20官方公告（GTA6首日零售额37.9亿美元）",
             "Time News 11-21《GTA VI launches November 19, shaping Black Friday promotions》（Frandroid/GamesRadar 转述主机bundle与价格）"]
})

# 4) 台风：21:00 晚班续报，只刷时戳类字段，track 41 点历史不动
t=load('static/typhoon.json')
st=("〔2026-11-21 21:00 晚班续报·多源交叉验证〕射阳(合德镇)综合风险〔低〕(海区大风黄警已到期·寒潮已解除·近海5-7级风·西太无活跃台风·晴好)。"
    "① 本地预警：射阳县气象台11-19 11:08续发的海区大风黄警已于20日白天到期、晚班复检未见新预警；国家级寒潮蓝警11-19 06时已解除、盐城市气象台09:37同步解除；中国天气网11-21 11:30显示江苏预警中0个。"
    "② 海洋天气公报（交通运输部/中央气象台11-21 18时）：我国近海海域将有7~8级风——21日20时至22日20时台湾海峡/巴士海峡/南海东北部6-7级阵风8-9级偏东到东北风、渤海5-6级阵风7级西南风；22日20时至23日20时渤海6-7级阵风8-9级西北风、巴士海峡/南海东北部6-7级阵风8-9级；23日20时至24日20时台湾海峡7-8级阵风9-10级东北风、渤海/渤海海峡/黄海大部/东海大部6-7级阵风8级偏北到西北风。"
    "未来(11/24夜-28日白天)东海/南海大部6-8级阵风9级、台湾海峡8-9级阵风10级减弱至6-7级(forecast、可能调整)。"
    "③ 台风本体：中国海警局11-20《未来一周海洋环境预警报（11/21-11/27）》预计未来一周西北太平洋和南海无台风生成、我国沿海无台风风暴潮；台风网11-21西太无活跃台风。射阳零台风直接影响。"
    "④ 射阳实况（天气快照21:03、天气查17:15）：晴、约9-10℃、东北风3-4级、能见度良好，白天最高约12-13℃、夜间4℃；未来24日最低探至0℃、28日有降雨(forecast、可能调整)。天气晴好、无降雨预警。"
    "海上作业/渔业/港口注意近海5-7级风过程；远海大风与降温为预报、可能调整(forecast待官方确认)。")
t['updated']='2026-11-21T21:00:00+08:00'
t['status']=st; t['summary']=st; t['riskNote']=st
t['headline']='海区黄警到期·寒潮解除·近海5-7级风·西太无台·晴好·综合低'
t['riskLabel']='海区黄警到期·寒潮解除·近海5-7级风·西太无台·综合低'
t['statusShort']='晴好·综合低'
t['current']={"time":"2026-11-21T21:00:00+08:00","timeText":st}
t['sheyang']['riskLabel']='海区黄警到期·寒潮解除·近海5-7级风·综合低'
t['sheyang']['riskNote']=st
if t.get('timeline'): t['timeline'][0]={"time":"2026-11-21T21:00:00+08:00","text":st}
tags=[{"text":"晚班续报","class":"tag-info"},{"text":"海区黄警到期","class":"tag-info"},{"text":"寒潮解除","class":"tag-info"},
      {"text":"近海5-7级风","class":"tag-warn"},{"text":"西太无台","class":"tag-info"},{"text":"晴好","class":"tag-info"},{"text":"综合低","class":"tag-info"}]
if t.get('feed'):
    t['feed'][0]={"time":"11月21日 21:00","tags":tags,"text":st}
    t['feed']=t['feed'][:8]
if t.get('sources'):
    t['sources'][0]="多源核实（2026-11-21 21:00 晚班续报）：① 交通运输部11-21 18时《海洋天气公报》（我国近海7~8级风、台湾海峡23日夜7-8级阵风9-10级）、中央气象台11-21 08时公报；② 中国海警局11-20《未来一周海洋环境预警报（11/21-11/27）》未来一周西北太平洋和南海无台风生成；③ 台风网11-21西太无活跃台风；④ 中国天气网11-21 11:30江苏预警0个/盐城12-4℃、天气查11-21 17:15盐城晴9℃、天气快照21:03射阳晴10℃；射阳综合风险〔低〕、零台风直接影响。"
save('static/typhoon.json',t)
print(f"[ok] typhoon: track={len(t['track'])}, feed={len(t['feed'])}, updated={t['updated']}")

# 5) 漫威票房：数值稳定，仅刷时戳，status单行/boxOffice四字段/milestones均不动
b=load('static/marvel-boxoffice.json')
b['updated']='2026-11-21T21:00:00+08:00'
save('static/marvel-boxoffice.json',b)
print(f"[ok] boxoffice: updated={b['updated']}, milestones={len(b['movie'].get('milestones',[]))}, status={b['movie']['status'][:40]}")

# 6) changelog 三副本头部插总记录
msg='🤖 自动更新 2026-11-21 晚班（21:00）：巡检13板块，特斯拉(SpaceX合并/汇丰上调目标价)、中药材(11-21产地快讯)、游戏主机(GTA6带火线下主机馆/PS5 Pro涨价)各前置1条当日稿；台风21:00晚班续报(18时海洋公报/江苏预警0/西太无台/综合低)、漫威票房21:00复核($2.52B稳定)、天气快照21:03刷新；FSD越狱工具/苹果Air2机模/漫威道森回归等早午班稿合法沿用，文玩手串守稳'
for p in ['static/changelog.json','data/changelog.json','static/data/changelog.json']:
    c=load(p)
    c=[{"date":"2026-11-21","content":msg}]+c
    save(p,c)
    print(f"[ok] {p}: {len(c)} items")
