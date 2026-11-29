import json
from pathlib import Path

p = Path('static/data/global.json')
d = json.loads(p.read_text(encoding='utf-8'))

new_items = [
    {
        "date": "2026-11-27",
        "who": "musk",
        "title": "马斯克再加码：承诺每年向全美儿童再赠一股SpaceX股票，首次将赠股描述为年度持续行为",
        "summary": "当地时间11月26日（周四），马斯克在X回复科技博主Steven Mark Ryan「很难说出比这更棒的慈善之举」的帖子时表示：「今后每年，我都会向美国所有的孩子再捐赠一股SpaceX股票」（原话：I will be donating another share of SpaceX to all kids in America every year.）。这是他首次把赠股描述为按年度进行的持续行为，区别于11月25日宣布的「公司、个人各赠一股」的一次性安排；他未说明年度计划何时开始、是否通过「特朗普账户」、哪些儿童符合资格及持续多久。此前安排为：SpaceX向每个活跃的「特朗普账户」捐一股新发行A类普通股，马斯克个人等额配捐一股，公司股下月划转、个人股明年6月锁定期届满后过户；按约7200万儿童及SpaceX周三127.44美元收盘价估算，首轮合计近180亿美元（媒体测算，随股价波动）。马斯克本人称「把代表未来经济权益的股票直接交到人民手中，才是正道」；分析人士认为此举意在为「特朗普账户」造势、缓冲算力扩张引发的政治阻力并培育长期散户股东（观点归分析师）。",
        "sources": [
            {"name": "财联社", "url": "https://www.cls.cn/detail/2546031"},
            {"name": "新浪财经/环球市场播报", "url": "https://finance.sina.com.cn/stock/usstock/c/2026-11-27/doc-inkacksq7915920.shtml"},
            {"name": "腾讯新闻", "url": "https://news.qq.com/rain/a/20261127A06X2Q00"}
        ],
        "quoteEn": "I will be donating another share of SpaceX to all kids in America every year.",
        "quoteZh": "今后每年，我都会向美国所有的孩子再捐赠一股SpaceX股票。",
        "quoteSrc": "Elon Musk 在 X 的帖子（财联社、新浪财经/环球市场播报、腾讯新闻，2026-11-27）"
    },
    {
        "date": "2026-11-27",
        "who": "musk",
        "title": "墨西哥总统称就星舰使用领空寻求与美方会谈，必要时可讨论迁移发射场",
        "summary": "当地时间11月26日，墨西哥总统辛鲍姆在新闻发布会表示，墨政府正通过大使馆寻求与美国会面，讨论SpaceX火箭使用墨西哥领空问题：「我们正通过大使馆，寻求让美国和墨西哥航天机构进行一次会面，以确定使用墨西哥领空的许可、允许的频率以及在必要时迁移发射场，然后还有碎片清理问题。」美国国务院和SpaceX暂未回应。背景是SpaceX位于得州南部、靠近美墨边境的发射基地高频发射引发两国矛盾：11月13日星舰第15次试飞的「超级重型」助推器未按计划返回发射场、在墨西哥湾溅落爆炸，数日后墨官员称塔毛利帕斯州海滩出现疑似火箭碎片。SpaceX否认碎片造成环境污染，称内部材料独立测试证实「不构成任何化学、生物或毒理学风险」。「迁移发射场」仅为墨方提出拟讨论的议题之一，并非已作决定；会面安排、碎片来源与责任认定均无定论。",
        "sources": [
            {"name": "腾讯新闻/观察者网", "url": "https://news.qq.com/rain/a/20261127A09X2R00"},
            {"name": "新浪财经·7x24快讯", "url": "https://wap.cj.sina.cn/pc/7x24/5241106"}
        ]
    },
    {
        "date": "2026-11-27",
        "who": "huang",
        "title": "特朗普感恩节记者会再挺黄仁勋：首认幕后推动复职，称其「第二任期」会更好",
        "summary": "当地时间11月26日（感恩节，美股休市），特朗普在佛罗里达州海湖庄园回答记者提问时再次力挺黄仁勋：称其回归英伟达「对美国和世界都是一件大好事」、黄「非常高兴能回去」并「把它叫作自己的『第二任期』」，称这个「第二任期」会比第一任期做得更好。他首次明确承认自己和政府官员一直在幕后推动英伟达董事会让黄复职，形容这是美国政府对顶尖企业决策「一次极不寻常的干预」；被问如何确信黄不构成安全威胁时称「基于我掌握的信息和判断，我认为他完全没问题」「我掌握的信息很多」，但未给出具体信息，司法部亦未证实已完成彻底调查。据现场问答实录，他还称黄对英伟达「非常重要」、并称黄除Blackwell外「还有两款新芯片要出来，会把Blackwell远远甩在后面」（属特朗普个人说法，旁证见财联社对其「脑子里还有别的芯片构想」的报道）；对周三盘中大跌称「有点担心，但收盘又涨回来了」。被问复职后是否与黄通话，他称尚未交谈、可能稍后沟通。黄定于12月1日接受众议院三个委员会闭门问询、12月3日出席参议院银行委员会公开听证（未来排期不单列）；英伟达复职后两日累计跌逾9.5%属股价延续。",
        "sources": [
            {"name": "中国新闻网", "url": "https://www.chinanews.com/gj/2026/11-27/10738926.shtml"},
            {"name": "财联社", "url": "https://www.cls.cn/detail/2546152"},
            {"name": "新浪财经/环球市场播报", "url": "https://finance.sina.com.cn/stock/usstock/c/2026-11-27/doc-inkacqys5658241.shtml"}
        ]
    }
]

d['items'] = new_items + d['items']
d['updated'] = '2026-11-27'
p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('items:', len(d['items']), 'updated:', d['updated'])
