#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成全球时区数据：合并「全年时间完全相同」的时区，中文地名，按洲分组。

运行：python3 scripts/gen_world_timezones.py
输出：static/js/world-tz-data.js  (window.LX_WORLD_TZ)
纯本地生成，不联网；时区规则取自 Python zoneinfo（与浏览器 IANA 同源）。
"""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo, available_timezones

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "static" / "js" / "world-tz-data.js"
ZONE_TAB = Path("/usr/share/zoneinfo/zone.tab")
COUNTRY_JSON = ROOT / "scripts" / "world_country_names.json"


def load_zone_country():
    """tz -> 国家码（zone.tab 权威表，418 条），国家码->[中文名,英文名] 取自固化对照表。"""
    tz2cc = {}
    if ZONE_TAB.exists():
        for line in ZONE_TAB.read_text(encoding="utf-8").splitlines():
            if not line or line.startswith("#"):
                continue
            cols = line.split("\t")
            if len(cols) >= 3:
                tz2cc[cols[2]] = cols[0]
    cc2name = {}
    if COUNTRY_JSON.exists():
        cc2name = json.loads(COUNTRY_JSON.read_text(encoding="utf-8"))
    return tz2cc, cc2name


# 洲的中英文别名，供搜索命中（如「亚洲」「Asia」「欧洲」「Europe」）
CONTINENT_ALIAS = {
    "asia": "亚洲 Asia", "europe": "欧洲 Europe", "africa": "非洲 Africa",
    "namerica": "北美洲 North America 北美", "samerica": "南美洲 South America 南美",
    "oceania": "大洋洲 Oceania 澳洲", "other": "其他 Other",
}
# 15 个 IANA 别名城市不在 zone.tab 里，手工补国别码（与同组主时区一致）
ALIAS_CC = {
    "布宜诺斯艾利斯": "AR", "科尔多瓦": "AR", "门多萨": "AR", "蒙特利尔": "CA",
    "加尔各答": "IN", "乔巴山": "MN", "重庆": "CN", "哈尔滨": "CN",
    "伊斯坦布尔": "TR", "堪培拉": "AU", "维多利亚": "AU", "基辅": "UA",
    "尼科西亚": "CY", "楚克": "FM", "雅浦": "FM",
}


def build_cities(tz2cc, cc2name):
    """城市级明细：每个中文城市一条（名+国+时区+洲），供搜索时「搜谁只显示谁」。"""
    cities = {}
    for tz in sorted(available_timezones()):
        if not tz.startswith(ALLOW) or tz.startswith(SKIP_PREFIX) or ":" in tz:
            continue
        names = []
        if tz in CN:
            names.append(CN[tz])
        seg = tz.split("/")[-1]
        seg_cn = CITY_CN.get(seg)
        if seg_cn and seg_cn not in names:
            names.append(seg_cn)
        if not names:
            continue
        cc = tz2cc.get(tz)
        if not cc:
            for n in names:
                if n in ALIAS_CC:
                    cc = ALIAS_CC[n]
                    break
        pair = cc2name.get(cc) if cc else None
        co, ce = (pair[0], pair[1]) if pair else ("", "")
        cont = continent(tz)
        for n in names:
            key = (n, cc or tz)
            if key in cities:
                continue
            terms = [n, seg.replace("_", " "), tz, tz.replace("_", " "),
                     co, ce, cc or "", CONTINENT_ALIAS.get(cont, cont)]
            cities[key] = {
                "n": n, "co": co, "ce": ce, "cc": cc or "", "t": tz, "g": cont,
                "q": " ".join(x for x in terms if x),
            }
    return sorted(cities.values(), key=lambda x: (x["n"], x["co"]))

# 完整 IANA 名 -> 中文地名（优先匹配，覆盖主要城市/别名）
CN = {
    "Asia/Shanghai": "北京", "Asia/Chongqing": "重庆", "Asia/Harbin": "哈尔滨",
    "Asia/Hong_Kong": "香港", "Asia/Macau": "澳门", "Asia/Taipei": "台北",
    "Asia/Tokyo": "东京", "Asia/Osaka": "大阪", "Asia/Sapporo": "札幌",
    "Asia/Seoul": "首尔", "Asia/Pyongyang": "平壤", "Asia/Singapore": "新加坡",
    "Asia/Kuala_Lumpur": "吉隆坡", "Asia/Bangkok": "曼谷", "Asia/Ho_Chi_Minh": "胡志明市",
    "Asia/Hanoi": "河内", "Asia/Jakarta": "雅加达", "Asia/Manila": "马尼拉",
    "Asia/Phnom_Penh": "金边", "Asia/Vientiane": "万象", "Asia/Yangon": "仰光",
    "Asia/Dhaka": "达卡", "Asia/Kolkata": "加尔各答", "Asia/Calcutta": "加尔各答",
    "Asia/Mumbai": "孟买", "Asia/New_Delhi": "新德里", "Asia/Kathmandu": "加德满都",
    "Asia/Colombo": "科伦坡", "Asia/Karachi": "卡拉奇", "Asia/Lahore": "拉合尔",
    "Asia/Islamabad": "伊斯兰堡", "Asia/Kabul": "喀布尔", "Asia/Tehran": "德黑兰",
    "Asia/Baghdad": "巴格达", "Asia/Riyadh": "利雅得", "Asia/Dubai": "迪拜",
    "Asia/Abu_Dhabi": "阿布扎比", "Asia/Doha": "多哈", "Asia/Kuwait": "科威特城",
    "Asia/Bahrain": "麦纳麦", "Asia/Muscat": "马斯喀特", "Asia/Amman": "安曼",
    "Asia/Beirut": "贝鲁特", "Asia/Damascus": "大马士革", "Asia/Jerusalem": "耶路撒冷",
    "Asia/Tashkent": "塔什干", "Asia/Almaty": "阿拉木图", "Asia/Astana": "阿斯塔纳",
    "Asia/Bishkek": "比什凯克", "Asia/Dushanbe": "杜尚别", "Asia/Baku": "巴库",
    "Asia/Tbilisi": "第比利斯", "Asia/Yerevan": "埃里温", "Asia/Ulaanbaatar": "乌兰巴托",
    "Asia/Novosibirsk": "新西伯利亚", "Asia/Yekaterinburg": "叶卡捷琳堡",
    "Asia/Omsk": "鄂木斯克", "Asia/Krasnoyarsk": "克拉斯诺亚尔斯克",
    "Asia/Irkutsk": "伊尔库茨克", "Asia/Vladivostok": "符拉迪沃斯托克",
    "Asia/Khabarovsk": "哈巴罗夫斯克", "Asia/Magadan": "马加丹",
    "Asia/Kamchatka": "堪察加", "Asia/Sakhalin": "萨哈林", "Asia/Kaliningrad": "加里宁格勒",
    "Asia/Yakutsk": "雅库茨克", "Asia/Chita": "赤塔", "Asia/Samarkand": "撒马尔罕",
    "Europe/London": "伦敦", "Europe/Dublin": "都柏林", "Europe/Lisbon": "里斯本",
    "Europe/Madrid": "马德里", "Europe/Paris": "巴黎", "Europe/Brussels": "布鲁塞尔",
    "Europe/Amsterdam": "阿姆斯特丹", "Europe/Berlin": "柏林", "Europe/Copenhagen": "哥本哈根",
    "Europe/Oslo": "奥斯陆", "Europe/Stockholm": "斯德哥尔摩", "Europe/Helsinki": "赫尔辛基",
    "Europe/Reykjavik": "雷克雅未克", "Europe/Zurich": "苏黎世", "Europe/Vienna": "维也纳",
    "Europe/Prague": "布拉格", "Europe/Warsaw": "华沙", "Europe/Budapest": "布达佩斯",
    "Europe/Ljubljana": "卢布尔雅那", "Europe/Zagreb": "萨格勒布", "Europe/Belgrade": "贝尔格莱德",
    "Europe/Sarajevo": "萨拉热窝", "Europe/Skopje": "斯科普里", "Europe/Tirane": "地拉那",
    "Europe/Bucharest": "布加勒斯特", "Europe/Sofia": "索非亚", "Europe/Athens": "雅典",
    "Europe/Rome": "罗马", "Europe/Vatican": "梵蒂冈", "Europe/San_Marino": "圣马力诺",
    "Europe/Monaco": "摩纳哥", "Europe/Andorra": "安道尔", "Europe/Valletta": "瓦莱塔",
    "Europe/Nicosia": "尼科西亚", "Europe/Istanbul": "伊斯坦布尔", "Europe/Minsk": "明斯克",
    "Europe/Moscow": "莫斯科", "Europe/Riga": "里加", "Europe/Vilnius": "维尔纽斯",
    "Europe/Tallinn": "塔林", "Europe/Chisinau": "基希讷乌", "Europe/Kyiv": "基辅",
    "Europe/Kiev": "基辅", "Europe/Simferopol": "辛菲罗波尔",
    "Africa/Cairo": "开罗", "Africa/Casablanca": "卡萨布兰卡", "Africa/Algiers": "阿尔及尔",
    "Africa/Tunis": "突尼斯", "Africa/Tripoli": "的黎波里", "Africa/Khartoum": "喀土穆",
    "Africa/Nairobi": "内罗毕", "Africa/Addis_Ababa": "亚的斯亚贝巴", "Africa/Asmara": "阿斯马拉",
    "Africa/Djibouti": "吉布提", "Africa/Mogadishu": "摩加迪沙", "Africa/Kampala": "坎帕拉",
    "Africa/Dar_es_Salaam": "达累斯萨拉姆", "Africa/Kigali": "基加利", "Africa/Kinshasa": "金沙萨",
    "Africa/Brazzaville": "布拉柴维尔", "Africa/Libreville": "利伯维尔", "Africa/Yaounde": "雅温得",
    "Africa/Lagos": "拉各斯", "Africa/Abuja": "阿布贾", "Africa/Accra": "阿克拉",
    "Africa/Dakar": "达喀尔", "Africa/Bamako": "巴马科", "Africa/Ouagadougou": "瓦加杜古",
    "Africa/Nouakchott": "努瓦克肖特", "Africa/Johannesburg": "约翰内斯堡",
    "Africa/Cape_Town": "开普敦", "Africa/Maseru": "马塞卢", "Africa/Mbabane": "姆巴巴内",
    "Africa/Maputo": "马普托", "Africa/Harare": "哈拉雷", "Africa/Lusaka": "卢萨卡",
    "Africa/Gaborone": "哈博罗内", "Africa/Windhoek": "温得和克",
    "Africa/Antananarivo": "塔那那利佛", "Africa/Moroni": "莫罗尼",
    "America/New_York": "纽约", "America/Detroit": "底特律", "America/Toronto": "多伦多",
    "America/Montreal": "蒙特利尔", "America/Vancouver": "温哥华", "America/Calgary": "卡尔加里",
    "America/Edmonton": "埃德蒙顿", "America/Winnipeg": "温尼伯", "America/Halifax": "哈利法克斯",
    "America/St_Johns": "圣约翰斯", "America/Chicago": "芝加哥", "America/Denver": "丹佛",
    "America/Phoenix": "菲尼克斯", "America/Los_Angeles": "洛杉矶",
    "America/San_Francisco": "旧金山", "America/Seattle": "西雅图", "America/Las_Vegas": "拉斯维加斯",
    "America/Anchorage": "安克雷奇", "America/Honolulu": "檀香山", "America/Mexico_City": "墨西哥城",
    "America/Tijuana": "蒂华纳", "America/Havana": "哈瓦那", "America/Panama": "巴拿马城",
    "America/Guatemala": "危地马拉城", "America/Buenos_Aires": "布宜诺斯艾利斯",
    "America/Argentina/Buenos_Aires": "布宜诺斯艾利斯", "America/Santiago": "圣地亚哥",
    "America/Lima": "利马", "America/Bogota": "波哥大", "America/Quito": "基多",
    "America/Caracas": "加拉加斯", "America/Sao_Paulo": "圣保罗",
    "America/Rio_de_Janeiro": "里约热内卢", "America/Brasilia": "巴西利亚",
    "America/Montevideo": "蒙得维的亚", "America/Asuncion": "亚松森", "America/La_Paz": "拉巴斯",
    "America/Georgetown": "乔治敦", "America/Cayenne": "卡宴", "America/Paramaribo": "帕拉马里博",
    "Australia/Sydney": "悉尼", "Australia/Melbourne": "墨尔本", "Australia/Brisbane": "布里斯班",
    "Australia/Perth": "珀斯", "Australia/Adelaide": "阿德莱德", "Australia/Hobart": "霍巴特",
    "Australia/Darwin": "达尔文", "Australia/Canberra": "堪培拉",
    "Pacific/Auckland": "奥克兰", "Pacific/Wellington": "惠灵顿", "Pacific/Suva": "苏瓦",
    "Pacific/Port_Moresby": "莫尔兹比港", "Pacific/Guam": "关岛", "Pacific/Noumea": "努美阿",
    "Pacific/Papeete": "帕皮提", "UTC": "协调世界时", "Etc/UTC": "协调世界时",
}
# 城市段 -> 中文（IANA 名未命中时兜底）
CITY_CN = {
    "Shanghai":"上海","Beijing":"北京","Chongqing":"重庆","Harbin":"哈尔滨","Urumqi":"乌鲁木齐",
    "Hong_Kong":"香港","Macau":"澳门","Taipei":"台北","Kaohsiung":"高雄","Tokyo":"东京",
    "Osaka":"大阪","Sapporo":"札幌","Nagoya":"名古屋","Fukuoka":"福冈","Seoul":"首尔",
    "Pyongyang":"平壤","Singapore":"新加坡","Kuala_Lumpur":"吉隆坡","Bangkok":"曼谷",
    "Ho_Chi_Minh":"胡志明市","Hanoi":"河内","Jakarta":"雅加达","Manila":"马尼拉","Dili":"帝力",
    "Phnom_Penh":"金边","Vientiane":"万象","Yangon":"仰光","Naypyidaw":"内比都","Dhaka":"达卡",
    "Kolkata":"加尔各答","Mumbai":"孟买","Delhi":"新德里","Chennai":"金奈","Bangalore":"班加罗尔",
    "Kathmandu":"加德满都","Thimphu":"廷布","Colombo":"科伦坡","Male":"马累","Karachi":"卡拉奇",
    "Lahore":"拉合尔","Islamabad":"伊斯兰堡","Kabul":"喀布尔","Tehran":"德黑兰","Baghdad":"巴格达",
    "Riyadh":"利雅得","Jeddah":"吉达","Dubai":"迪拜","Abu_Dhabi":"阿布扎比","Doha":"多哈",
    "Kuwait":"科威特城","Manama":"麦纳麦","Muscat":"马斯喀特","Sanaa":"萨那","Amman":"安曼",
    "Beirut":"贝鲁特","Damascus":"大马士革","Jerusalem":"耶路撒冷","Gaza":"加沙","Tashkent":"塔什干",
    "Samarkand":"撒马尔罕","Almaty":"阿拉木图","Astana":"阿斯塔纳","Bishkek":"比什凯克",
    "Dushanbe":"杜尚别","Ashgabat":"阿什哈巴德","Baku":"巴库","Tbilisi":"第比利斯",
    "Yerevan":"埃里温","Ulaanbaatar":"乌兰巴托","Hovd":"科布多","Choibalsan":"乔巴山",
    "Novosibirsk":"新西伯利亚","Yekaterinburg":"叶卡捷琳堡","Omsk":"鄂木斯克",
    "Krasnoyarsk":"克拉斯诺亚尔斯克","Irkutsk":"伊尔库茨克","Vladivostok":"符拉迪沃斯托克",
    "Khabarovsk":"哈巴罗夫斯克","Magadan":"马加丹","Kamchatka":"堪察加","Sakhalin":"萨哈林",
    "Kaliningrad":"加里宁格勒","Moscow":"莫斯科","Kyiv":"基辅","Kiev":"基辅","Minsk":"明斯克",
    "London":"伦敦","Dublin":"都柏林","Lisbon":"里斯本","Madrid":"马德里","Barcelona":"巴塞罗那",
    "Paris":"巴黎","Brussels":"布鲁塞尔","Amsterdam":"阿姆斯特丹","Berlin":"柏林","Munich":"慕尼黑",
    "Hamburg":"汉堡","Frankfurt":"法兰克福","Copenhagen":"哥本哈根","Oslo":"奥斯陆",
    "Stockholm":"斯德哥尔摩","Helsinki":"赫尔辛基","Reykjavik":"雷克雅未克","Zurich":"苏黎世",
    "Geneva":"日内瓦","Vienna":"维也纳","Prague":"布拉格","Warsaw":"华沙","Budapest":"布达佩斯",
    "Bratislava":"布拉迪斯拉发","Ljubljana":"卢布尔雅那","Zagreb":"萨格勒布","Belgrade":"贝尔格莱德",
    "Sarajevo":"萨拉热窝","Skopje":"斯科普里","Tirana":"地拉那","Bucharest":"布加勒斯特",
    "Sofia":"索非亚","Athens":"雅典","Rome":"罗马","Milan":"米兰","Vatican":"梵蒂冈",
    "San_Marino":"圣马力诺","Monaco":"摩纳哥","Valletta":"瓦莱塔","Nicosia":"尼科西亚",
    "Istanbul":"伊斯坦布尔","Ankara":"安卡拉","Riga":"里加","Vilnius":"维尔纽斯",
    "Tallinn":"塔林","Chisinau":"基希讷乌","Cairo":"开罗","Alexandria":"亚历山大",
    "Casablanca":"卡萨布兰卡","Rabat":"拉巴特","Algiers":"阿尔及尔","Tunis":"突尼斯",
    "Tripoli":"的黎波里","Khartoum":"喀土穆","Nairobi":"内罗毕","Mombasa":"蒙巴萨",
    "Addis_Ababa":"亚的斯亚贝巴","Asmara":"阿斯马拉","Djibouti":"吉布提","Mogadishu":"摩加迪沙",
    "Kampala":"坎帕拉","Dar_es_Salaam":"达累斯萨拉姆","Kigali":"基加利","Bujumbura":"布琼布拉",
    "Kinshasa":"金沙萨","Brazzaville":"布拉柴维尔","Libreville":"利伯维尔","Yaounde":"雅温得",
    "Lagos":"拉各斯","Abuja":"阿布贾","Accra":"阿克拉","Lome":"洛美","Dakar":"达喀尔",
    "Bamako":"巴马科","Ouagadougou":"瓦加杜古","Nouakchott":"努瓦克肖特","Niamey":"尼亚美",
    "Windhoek":"温得和克","Johannesburg":"约翰内斯堡","Cape_Town":"开普敦","Pretoria":"比勒陀利亚",
    "Durban":"德班","Maseru":"马塞卢","Mbabane":"姆巴巴内","Maputo":"马普托","Harare":"哈拉雷",
    "Lusaka":"卢萨卡","Gaborone":"哈博罗内","Antananarivo":"塔那那利佛","Moroni":"莫罗尼",
    "New_York":"纽约","Detroit":"底特律","Toronto":"多伦多","Montreal":"蒙特利尔",
    "Vancouver":"温哥华","Victoria":"维多利亚","Calgary":"卡尔加里","Edmonton":"埃德蒙顿",
    "Winnipeg":"温尼伯","Halifax":"哈利法克斯","St_Johns":"圣约翰斯","Chicago":"芝加哥",
    "Denver":"丹佛","Phoenix":"菲尼克斯","Los_Angeles":"洛杉矶","San_Francisco":"旧金山",
    "Seattle":"西雅图","Portland":"波特兰","Las_Vegas":"拉斯维加斯","Anchorage":"安克雷奇",
    "Honolulu":"檀香山","Mexico_City":"墨西哥城","Distrito_Federal":"墨西哥城","Tijuana":"蒂华纳",
    "Monterrey":"蒙特雷","Havana":"哈瓦那","Panama":"巴拿马城","San_Jose":"圣何塞",
    "Guatemala":"危地马拉城","Managua":"马那瓜","Kingston":"金斯敦","Nassau":"拿骚",
    "Buenos_Aires":"布宜诺斯艾利斯","Cordoba":"科尔多瓦","Mendoza":"门多萨","Santiago":"圣地亚哥",
    "Lima":"利马","Bogota":"波哥大","Medellin":"麦德林","Quito":"基多","Caracas":"加拉加斯",
    "Sao_Paulo":"圣保罗","Rio_de_Janeiro":"里约热内卢","Brasilia":"巴西利亚","Salvador":"萨尔瓦多",
    "Recife":"累西腓","Manaus":"马瑙斯","Montevideo":"蒙得维的亚","Asuncion":"亚松森",
    "La_Paz":"拉巴斯","Sucre":"苏克雷","Georgetown":"乔治敦","Paramaribo":"帕拉马里博",
    "Cayenne":"卡宴","Sydney":"悉尼","Melbourne":"墨尔本","Brisbane":"布里斯班","Perth":"珀斯",
    "Adelaide":"阿德莱德","Hobart":"霍巴特","Darwin":"达尔文","Canberra":"堪培拉",
    "Auckland":"奥克兰","Wellington":"惠灵顿","Christchurch":"基督城","Suva":"苏瓦",
    "Port_Moresby":"莫尔兹比港","Honiara":"霍尼亚拉","Noumea":"努美阿","Papeete":"帕皮提",
    "Guam":"关岛","Saipan":"塞班","Wake":"威克岛","Midway":"中途岛","Kwajalein":"夸贾林",
    "Majuro":"马朱罗","Palau":"帕劳","Yap":"雅浦","Chuuk":"楚克","Pohnpei":"波纳佩",
    "Kosrae":"科斯雷","Truk":"楚克","Funafuti":"富纳富提","Tarawa":"塔拉瓦","Apia":"阿皮亚",
    "Nuku_alofa":"努库阿洛法","Pago_Pago":"帕果帕果","Rarotonga":"拉罗汤加","Chatham":"查塔姆群岛",
    "Lord_Howe":"豪勋爵岛","Norfolk":"诺福克岛","Christmas":"圣诞岛","Cocos":"科科斯群岛",
}
# 地区段 -> 中文（用于三级名前缀）
AREA_CN = {
    "Argentina":"阿根廷","Indiana":"印第安纳","Kentucky":"肯塔基","North_Dakota":"北达科他",
    "South_Dakota":"南达科他","Bahia_Banderas":"巴亚尔塔","Enderbury":"恩德伯里",
}
CONTINENTS = [
    ("asia", "亚洲"), ("europe", "欧洲"), ("africa", "非洲"),
    ("namerica", "北美洲"), ("samerica", "南美洲"), ("oceania", "大洋洲"),
    ("other", "其他"),
]
ALLOW = ("Africa/", "America/", "Antarctica/", "Arctic/", "Asia/",
         "Atlantic/", "Australia/", "Europe/", "Indian/", "Pacific/")
SKIP_PREFIX = ("Etc/", "US/", "Canada/", "Brazil/", "Mexico/", "Chile/", "SystemV/", "Cuba", "Egypt", "Eire", "GB", "Iceland", "Iran", "Israel", "Jamaica", "Japan", "Libya", "Navajo", "NZ", "Poland", "Portugal", "PRC", "ROC", "ROK", "Singapore", "Turkey", "W-SU", "WET", "CET", "EET", "EST", "HST", "MST", "GMT", "UCT", "Universal", "Zulu", "UTC")


def cn_name(tz):
    if tz in CN:
        return CN[tz]
    parts = tz.split("/")
    city = parts[-1].replace("_", " ")
    if city in CITY_CN:
        name = CITY_CN[city]
    elif len(parts) >= 3 and parts[1] in AREA_CN:
        name = AREA_CN[parts[1]] + "·" + city
    else:
        name = city
    return name


def signature(tz):
    """全年每 7 天采样 UTC 偏移（分钟）；签名相同 => 全年任意时刻时间都相同。
    用周采样而非月采样，避免漏掉月中的夏令时切换（欧美多在周日凌晨切换）。"""
    z = ZoneInfo(tz)
    out = []
    for day in range(1, 366, 7):
        d = datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(days=day - 1, hours=12)
        off = d.astimezone(z).utcoffset()
        out.append(int(off.total_seconds() // 60))
    return tuple(out)


def continent(tz):
    p = tz.split("/")[0]
    if p == "Asia":
        return "asia"
    if p == "Europe":
        return "europe"
    if p == "Africa":
        return "africa"
    if p in ("Australia", "Pacific"):
        return "oceania"
    if p == "America":
        south = ("Argentina", "Bolivia", "Brazil", "Chile", "Colombia", "Ecuador",
                 "Guyana", "Paraguay", "Peru", "Suriname", "Uruguay", "Venezuela",
                 "Buenos_Aires", "Santiago", "Lima", "Bogota", "Caracas", "Sao_Paulo",
                 "Montevideo", "Asuncion", "La_Paz", "Cayenne", "Georgetown")
        return "samerica" if any(tz.startswith("America/" + s) for s in south) else "namerica"
    return "other"


def main():
    zones = []
    for tz in sorted(available_timezones()):
        if not tz.startswith(ALLOW) or tz.startswith(SKIP_PREFIX):
            continue
        if ":" in tz:  # 极少数带冒号的别名
            continue
        try:
            sig = signature(tz)
        except Exception:
            continue
        zones.append((tz, sig))

    groups = {}
    for tz, sig in zones:
        groups.setdefault(sig, []).append(tz)

    # 每组选代表时区：优先有中文映射的、优先常用城市
    priority = ["Asia/Shanghai", "Asia/Tokyo", "Europe/London", "America/New_York",
                "America/Los_Angeles", "Australia/Sydney", "Pacific/Auckland",
                "Europe/Paris", "Asia/Dubai", "Africa/Cairo", "America/Sao_Paulo"]
    tz2cc, cc2name = load_zone_country()

    def build_search(sub, cont, names):
        """搜索专用字段：中文/英文国名 + 组内全部 IANA 时区名与城市名 + 洲名。不显示在卡片上。"""
        terms = []
        for t in sub:
            terms.append(t)                       # 完整 IANA 名，如 Asia/Calcutta
            terms.append(t.replace("_", " "))     # 下划线转空格
            city = t.split("/")[-1]
            terms.append(city.replace("_", " "))  # 城市段
            # 城市段中文别名：Asia/Shanghai 显示名是「北京」，但「上海」也必须能搜到
            seg_cn = CITY_CN.get(city)
            if seg_cn:
                terms.append(seg_cn)
        terms.extend(names)                       # 中文/英文城市别名
        for t in sub:
            cc = tz2cc.get(t)
            if not cc:
                continue
            pair = cc2name.get(cc)
            if pair:
                terms.append(pair[0])             # 中文国名，如 中国
                terms.append(pair[1])             # 英文国名，如 China
            terms.append(cc)                      # ISO 国家码，如 CN
        terms.append(CONTINENT_ALIAS.get(cont, cont))
        # 去重保序、小写交给前端比较
        seen, out = set(), []
        for x in terms:
            if x and x not in seen:
                seen.add(x)
                out.append(x)
        return " ".join(out)

    by_cont = {c: [] for c, _ in CONTINENTS}
    for sig, tzs in groups.items():
        # 先按每个时区自身的洲归类：跨洲同时间（北京/珀斯）不合并，避免亚洲卡里出现珀斯
        per_cont = {}
        for t in tzs:
            per_cont.setdefault(continent(t), []).append(t)
        for cont, sub in per_cont.items():
            rep = next((p for p in priority if p in sub), None)
            if rep is None:
                rep = next((t for t in sub if cn_name(t) != t.split("/")[-1].replace("_", " ")), sub[0])
            names = []
            for t in sub:
                n = cn_name(t)
                if n and n not in names:
                    names.append(n)
            # 中文地名排前面，卡片首屏优先显示熟悉的城市
            names.sort(key=lambda n: (0 if any("\u4e00" <= ch <= "\u9fff" for ch in n) else 1, n))
            # 显示名最多列 4 个（超出在 JS 里折叠为「等 N 地」），全名存 a 供搜索
            by_cont[cont].append({
                "n": " · ".join(names[:4]),
                "a": " ".join(names),
                "t": rep,
                "c": len(sub),
                "b": 1 if "Asia/Shanghai" in sub else 0,
                "q": build_search(sub, cont, names),
            })

    for c in by_cont:
        by_cont[c].sort(key=lambda x: x["n"])

    data = {
        "groups": [{"id": cid, "name": cname, "items": by_cont[cid]}
                   for cid, cname in CONTINENTS if by_cont[cid]],
        "cities": build_cities(tz2cc, cc2name),
        "totalZones": len(zones),
        "totalGroups": sum(len(v) for v in by_cont.values()),
    }
    js = ("/* 自动生成，勿手改：python3 scripts/gen_world_timezones.py */\n"
          "window.LX_WORLD_TZ = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n")
    OUT.write_text(js, encoding="utf-8")
    print("写入", OUT.relative_to(ROOT))
    print("原始时区", data["totalZones"], "合并后卡片", data["totalGroups"], "城市明细", len(data["cities"]))
    for cid, cname in CONTINENTS:
        if by_cont[cid]:
            print("  ", cname, len(by_cont[cid]))


if __name__ == "__main__":
    main()
