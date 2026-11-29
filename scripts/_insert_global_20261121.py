import json
from pathlib import Path

P = Path("static/data/global.json")
d = json.loads(P.read_text(encoding="utf-8"))

new_items = [
    {
        "date": "2026-11-21",
        "who": "musk",
        "title": "马斯克宣布FSD V15下月全面推送，架构级升级参数增十倍、交互界面重做",
        "summary": "北京时间11月21日下午，特斯拉AI官方账号TeslaSI与AI软件负责人阿肖克·埃卢斯瓦米先后发出仅含「XV」的帖子预热，马斯克随后在X宣布「FSD V15下个月将全面推送，它会非常特别」，并称将随圣诞假期更新推出。据马斯克及特斯拉高管此前披露，V15为架构级重大升级：车端神经网络参数从约10亿提升至约100亿（约10倍），仅支持HW4/AI4硬件，早期版本已在Robotaxi车队运行；新用户界面可「以令人难以置信的方式重新渲染现实」；针对车主长期吐槽的坑洼识别、多人共乘车道使用、右转或汇入前变道过晚等问题，马斯克回复称V15「应该会修好」。他还借机贬低SFT（监督微调）「像用电锯理发」、称「系统提示词很蠢」，主张合理行为应内化进基础训练。推送时间与具体功能属公司规划目标，V15仍为L2级监督式辅助驾驶，最终以官方实际推送为准。",
        "sources": [
            {"name": "网易/瓦砾村夫", "url": "https://www.163.com/dy/article/LC9CTE0N05566Y4F.html"},
            {"name": "Basenor（引Tesla Newswire）", "url": "https://www.basenor.com/blogs/news/tesla-update-fsd-v15"}
        ]
    },
    {
        "date": "2026-11-20",
        "who": "musk",
        "title": "特斯拉辅助驾驶获意大利临时型式认证，成欧洲第12国、欧盟人口大国首个放行",
        "summary": "当地时间11月20日，意大利交通部在完成技术可行性核查后，向特斯拉辅助驾驶系统（Tesla Assisted Driving，即FSD监督版的欧洲名称，简称TAD）颁发临时型式认证。意大利副总理兼交通部长萨尔维尼在X宣布此事，称这是「向创新、技术和未来出行迈出的又一步，始终把公民安全放在首位」；马斯克回复「谢谢，非常感谢」。意大利由此成为欧洲第12个放行该系统的国家，也是德国、法国、西班牙、意大利四个欧盟人口大国中首个点头者——其约5890万人口为欧盟统一审批所需的人口权重注入分量。据行业媒体，系统将以OTA方式推送、订阅价99欧元/月，但仍属L2级驾驶辅助，驾驶员须全程保持注意并随时接管；此前11月19日意大利已承认荷兰发放、有效期至2029年4月10日的临时认证。欧盟层面的统一认可程序仍在进行，机动车辆技术委员会最早12月1日才可能投票，需至少15个成员国支持且覆盖欧盟65%以上人口。此为临时认证、非最终批准，也不等于欧洲已全面放开。",
        "sources": [
            {"name": "新能源汽车资讯", "url": "https://www.xinnengyuan100.com/news/tesla-assisted-driving-italy-approval-eu-20251121"},
            {"name": "网易/瓦砾村夫", "url": "https://www.163.com/dy/article/LC9CTE0N05566Y4F.html"}
        ]
    },
    {
        "date": "2026-11-20",
        "who": "musk",
        "title": "Neuralink发布受试者意念玩《GTA VI》视频，马斯克称Blindsight只待监管批准",
        "summary": "11月20日，Neuralink官方账号发布一段约两分钟的「Playing GTA VI with a Neuralink」视频，展示一名临床试验受试者未用手柄、仅凭意念操控脑机接口驾驶快艇、按游戏提示收集包裹，画面一角同步显示实时神经解码面板与虚拟手柄按键。公司未披露受试者身份与所用主机；该演示依托Telepathy系统读取负责手部运动的大脑区域信号、将想象的手部动作转化为光标与按键指令，部分受试者还在测试扩展至游戏手柄、键盘、轮椅和机械臂的实验功能。此前11月19日《侠盗猎车手VI》全球发售。同日马斯克在X表示「Neuralink的Blindsight产品现在只待监管批准」——Blindsight为面向严重视力丧失者的视觉植入，2024年获FDA突破性设备认定（不等同批准）。Neuralink官方随后提醒相关设备仍处临床试验、尚未获FDA或其他监管机构批准，视频为自愿参与者个人体验。技术演示与产品获批是两回事，进展与表态引官方账号与当事人公开表述。",
        "sources": [
            {"name": "The Base Principle", "url": "https://thebaseprinciple.com/en/posts/neuralink-participant-controls-gta-vi-using-brain-implant-de-317f233a"},
            {"name": "Hello Entrepreneurs", "url": "https://helloentrepreneurs.com/technology/can-you-play-video-games-with-your-mind-neuralinks-gta-vi-demonstration-raises-big-questions-103546"}
        ]
    },
    {
        "date": "2026-11-20",
        "who": "musk",
        "title": "美候任众院情报主席致函马斯克，追问星盾在乌降速并威胁扣留SpaceX资金",
        "summary": "据CNN等媒体11月20日报道，将于明年1月出任美国众议院情报委员会主席的民主党议员吉姆·海姆斯，当日致函马斯克，并要求国家情报总监克莱顿说明近几个月来军用版星链「星盾」（Starshield）在乌克兰多次降速的原因。海姆斯在信中追问：2026年10月星盾服务做了哪些改动、为何改动、是SpaceX单方面作出还是奉美国政府官员指示，并正式请求与马斯克会面；他称SpaceX「可能单方面修改美国政府合同」且对国会监督缺乏回应，「让人质疑美国政府与SpaceX的每一份合同」。在另一封发给克莱顿的机密信函中，他表示「我们的委员会不能为政府无法完全掌控的政府系统开发拨款」，暗示可用年度情报授权法案中的「资金圈定」手段附加条件或阻止拨款。背景是乌克兰总统泽连斯基多次指责星盾在乌境内限速（设备时速超过约130至161公里即断连），影响拦截与打击无人机；马斯克称星盾由美方掌控，究竟谁下令降速仍无定论。这是候任主席的施压信函与预算威胁，并非已通过的削减法案，也不代表现有合同被取消；截至报道时SpaceX尚未回应。",
        "sources": [
            {"name": "CNN", "url": "https://us.cnn.com/2026/11/20/politics/himes-ukraine-starlink-slowdown"},
            {"name": "腾讯新闻", "url": "https://news.qq.com/rain/a/20261121A09EY000"},
            {"name": "Radio New Zealand", "url": "https://rnz.co.nz/news/world/2721578/no-funding-for-musk-s-spacex-without-answers-on-ukraine-starshield-slowdown-trump-intel-chief-warned"}
        ]
    },
    {
        "date": "2026-11-20",
        "who": "huang",
        "title": "特朗普再挺黄仁勋盼其道歉复职，当日英伟达暴跌14%、SEC被曝查账",
        "summary": "当地时间11月20日，特朗普在结束亚洲访问后的白宫记者会上再次公开为黄仁勋发声，称其「做了一些糟糕的决定，但确实是杰出人才」「是世界上真正最聪明的头脑之一」，希望他「郑重道歉后重返岗位」「获得第二次机会」，并说如果英伟达足够明智就应接受道歉让其回来工作；他还透露自己曾属意苹果执行董事长库克接任，并称此前与习近平谈到黄仁勋一事、对方也赞其是人才。特朗普自述第一任期曾力排众议保护马斯克、主张保护顶尖人才。不过英伟达董事会此前已明确无意让黄仁勋复职，正由猎头物色正式CEO。市场方面，据第一财经与证券时报，11月20日美股三大股指集体重挫，英伟达收跌约14.01%、连续第7个交易日下跌，单日市值蒸发约4928亿美元至约3.03万亿美元，较10月6日高点累计回撤近48%；路透社称美国证交会（SEC）正在调查英伟达可能的会计问题，但调查启动时间与具体审查事项尚不明确，调查并不代表存在不当行为。另据科技媒体Semafor记者预测，黄仁勋日后或另创半导体公司——此为记者推测、非已公布计划。股价与调查数据引媒体报道，观点归属原作者。",
        "sources": [
            {"name": "澎湃新闻", "url": "https://www.thepaper.cn/newsDetail_forward_34527450?commTag=true"},
            {"name": "网易/第一财经", "url": "https://www.163.com/dy/article/LC8L0R9L0519DDQ2.html"}
        ]
    }
]

assert d["updated"] == "2026-11-20", d["updated"]
d["updated"] = "2026-11-21"
d["items"] = new_items + d["items"]

# 校验降序
dates = [i["date"] for i in d["items"]]
assert dates == sorted(dates, reverse=True), "date order broken"

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("OK: items =", len(d["items"]), "updated =", d["updated"])
print("top 6:", [(i["date"], i["who"]) for i in d["items"][:6]])
