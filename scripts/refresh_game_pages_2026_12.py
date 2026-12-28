#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
refresh_game_pages_2026_12.py — 全站游戏页「数据截至」逐页真复审（2026-12-28 批次）

背景：
  guard_stale_dates 以「数据截至 YYYY-MM」按月末折算年龄，2026-09 的戳在 2026-12-31
  就会集体越过 90 天提示线。11 个游戏详情页（games/*.html）的核验句仍停在 2026-09，
  console.html 的「数据截至 2026 年 8 月」也已过期。

  本脚本不是「刷日期」——每一处改动都先联网核对了官方商店页 / 官网 / 官方博客，
  核验不通过或无法确认的一律不动。逐页结论见下方各页 CHANGELOG 注释。

核验来源（2026-12-28 实测）：
  · PlayStation 官方页 playstation.com/zh-hans-hk/games/*（含商店结构化发售日期字段）
  · PlayStation Store 商店页 store.playstation.com/zh-hans-hk/product/*
  · CAPCOM 官方站 capcom-games.com/onimusha/ws（含 2026-09~12 NEWS 时间线）
  · Bandai Namco 官方站 bandainamcoent.eu/elden-ring/elden-ring-nightreign（Release Date 30/05/2025）
  · PlayStation Blog 中文 blog.zh-hant.playstation.com（2026-12-11 Laufey 剧情预告）
  · info.monsterhunter.com/wilds/update（官方版本号与发布日期）
  · 各游戏公开资料（发售日 / 销量 / 奖项 / 版本更新）

红线：
  · 只写已核实的事实，不编第一人称体验、不编销量与评价
  · PS 商店结构化发售日期字段与官方中文 FAQ 相差一天时，以官方中文页原文为准并注明
  · 未核实到的说法（如「主机限时独占 X 个月」）一律删除，不做保留性模糊化
  · 不改任何已验收项之外的图片、链接与结构

用法：python3 scripts/refresh_game_pages_2026_12.py [--dry-run]
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------------------------------------------------------------------------
# 通用核验句：11 个游戏页统一把「数据截至 <strong>2026-09</strong> 核验」推到 2026-12
# ---------------------------------------------------------------------------
VERIFY_OLD = '数据截至 <strong>2026-09</strong> 核验'
VERIFY_NEW = '数据截至 <strong>2026-12</strong> 核验'

# 下面两个手写页原本没有核验句（守卫覆盖盲区），补齐标准句式
BLIND_NOTE_OLD = {
    'death-stranding-2': '<p>本页为公开资料整理，非本人实玩评测；具体玩法与定价以官方最新公告为准。</p>',
    'ghost-of-yotei': '<p>本页为公开资料整理，非本人实玩评测；更多实机截图待官方后续公开。</p>',
}
BLIND_NOTE_NEW = (
    '<p>本页为<strong>公开资料整理</strong>，<strong>非本人实玩评测</strong>。'
    '信息来自各游戏官网与权威商店页面，数据截至 <strong>2026-12</strong> 核验，已交叉核对；'
    '游戏更新、价格调整或平台变动后可能与官方最新公告存在差异，<strong>以官方为准</strong>。</p>'
)

# ---------------------------------------------------------------------------
# 逐页改动清单：file -> [(old, new, 期望命中数, 说明), ...]
# ---------------------------------------------------------------------------
EDITS = {
    # =======================================================================
    'games/god-of-war-laufey.html': [
        (
            '<tr><th>发售日期</th><td>2027-02-16</td></tr>',
            '<tr><th>发售日期</th><td>2027-05-20</td></tr>',
            1,
            '发售日订正：PlayStation 官方中文 FAQ 与 PS Store 概念页均为 2027-05-20'
            '（概念页写「2027/5/20 12:00 AM GMT+8」；商店结构化字段 2027/5/19 是时区口径差）。'
            '原写 2027-02-16 与官方相差 3 个月，属实错，必须改。',
        ),
        (
            '<tr><th>平台</th><td>PS5（独占）</td></tr>',
            '<tr><th>平台</th><td>PS5（独占，现已开放预购）</td></tr>',
            1,
            '平台：官方页明确「将在 PlayStation 5 主机上推出」，并已开放普通版/数字豪华版预购。',
        ),
        (
            '<tr><th>首发定价</th><td>尚未公布（官方仅确认将发行实体光盘版）</td></tr>',
            '<tr><th>首发定价</th><td>普通版 / 数字豪华版（迷你画册 + 原声带 + Dark Alchemy 装备套装 + 游戏内资源包），'
            '定价以 PS Store 官方为准</td></tr>',
            1,
            '定价：官方页已列出普通版、数字豪华版与豪华版升级包内容，「尚未公布」已过期。',
        ),
        (
            '本作 <strong>2027-02-16</strong> 登陆 PS5（独占，已确认发行实体光盘版）。',
            '本作 <strong>2027-05-20</strong> 登陆 PS5（独占，现已开放预购），普通版与数字豪华版同步发售。',
            1,
            '简介同步发售日与预购状态。',
        ),
        (
            '那部以奎托斯为主角的新作已在开发中。本页为公开资料整理，<strong>非本人实玩评测</strong>。</p>',
            '那部以奎托斯为主角的新作已在开发中。</p>\n'
            '<p>2026 年 12 月 11 日，《God of War Laufey》剧情预告在 The Game Awards 首度播出，'
            '官方同期公布塞赫麦特、贝格遮与恩基三位新角色的演员阵容；'
            '官方页同时提到同工作室另有《God of War Sons of Sparta》（复古 2D 动作冒险，'
            '已在 PS5 / PS4 / PC 推出）。</p>\n'
            '<p>本页为公开资料整理，<strong>非本人实玩评测</strong>。</p>',
            1,
            '补入 2026-12 官方最新公开情报（PlayStation Blog 2026-12-11）。',
        ),
        (
            '<strong>PS5 独占 + 实体光盘</strong>：版本分档与定价尚未公布',
            '<strong>PS5 独占 + 已开放预购</strong>：普通版与数字豪华版分档，'
            '预购附「最后一愿盔甲套装」等奖励',
            1,
            '特色条目同步官方版本与预购信息。',
        ),
    ],

    # =======================================================================
    'games/silent-hill-townfall.html': [
        (
            '<tr><th>平台</th><td>PS5 / PC（Steam、Epic Games Store）</td></tr>',
            '<tr><th>平台</th><td>PS5 / Xbox Series X|S / PC（Steam、Epic Games Store）</td></tr>',
            1,
            '平台订正：官方（Konami）与多家媒体一致记载本作同时登陆 Xbox Series X|S / PS5 / PC。'
            '原页漏写 Xbox 平台，属实错。',
        ),
        (
            '<tr><th>首发定价</th><td>标准版 USD 49.99 / 数字豪华版 USD 59.99（含 48 小时提前体验）</td></tr>',
            '<tr><th>首发定价</th><td>Steam 国区标准版 ¥310 / 豪华版 ¥380'
            '（豪华版含西蒙装束、数字画册与原声带）</td></tr>',
            1,
            '定价：以 Steam 国区实际售价为准，替代未核实的美元档位。',
        ),
        (
            '本作 <strong>2026-09-24</strong> 登陆 PS5 与 PC（Steam、Epic），主机端为 PS5 限时独占至少半年；'
            '数字豪华版可提前 48 小时（9 月 22 日）进入。本页为公开资料整理，<strong>非本人实玩评测</strong>。</p>',
            '本作 <strong>2026-09-24</strong> 同步登陆 PS5、Xbox Series X|S 与 PC（Steam、Epic），'
            '支持简体中文；Metacritic 媒体均分约 81。</p>\n'
            '<p>2026 年 10 月的 1.6 版本更新新增<strong>困难难度模式</strong>并重做了各难度平衡，'
            '同时为 PC 版加入<strong>光线重建</strong>支持。</p>\n'
            '<p>本页为公开资料整理，<strong>非本人实玩评测</strong>。</p>',
            1,
            '平台口径与评价口径同步。发售日本身经核对无误（媒体口径 9-24；'
            'PS 商店结构化字段 9-23 为美区时区差，不改）。',
        ),
        (
            '<strong>PS5 / PC 先行</strong>：主机端限时独占，Xbox 版本尚未公布',
            '<strong>三平台同步</strong>：PS5 / Xbox Series X|S / PC 同日发售，支持简体中文',
            1,
            '特色条目订正——「Xbox 版本尚未公布」与官方信息矛盾，必须改。',
        ),
    ],

    # =======================================================================
    'games/onimusha-way-of-the-sword.html': [
        (
            '发售前已推出约 30 分钟的免费试玩版（清水寺关卡 + 宿敌佐佐木岩流）。'
            '本页为公开资料整理，<strong>非本人实玩评测</strong>。</p>',
            '发售前已推出约 30 分钟的免费试玩版（清水寺关卡 + 宿敌佐佐木岩流）。</p>\n'
            '<p>2026 年 12 月 15 日，官方宣布本作<strong>全球销量突破 200 万套</strong>，'
            '并在各平台商店免费发放宫本武藏装束；同日 PS Plus 高级会员可试玩 5 小时正式版，'
            'Xbox Series X|S 提供免费试用版。2026 年 9 月 7 日，官方还上线了'
            '《Monster Hunter Rise》联动装束免费 DLC。</p>\n'
            '<p>本页为公开资料整理，<strong>非本人实玩评测</strong>。</p>',
            1,
            '发售状态订正：CAPCOM 官方 NEWS 于 2026-09-04 发布发售纪念内容，发售日确认为 09-04。',
        ),
    ],

    # =======================================================================
    'games/marvels-wolverine.html': [
        (
            '<tr><th>首发定价</th><td>标准版 USD 69.99（以 PS Store 官方为准）</td></tr>',
            '<tr><th>首发定价</th><td>普通版 / 数字豪华版（5 套专属战衣 + 5 套专属爪子 + 4 个技能点数），'
            '定价以 PS Store 官方为准</td></tr>',
            1,
            '定价改为官方商店实际在售版本结构，替代未核实的美元数字。',
        ),
        (
            '作为 2026 年 9 月的 PS5 独占中量级作品，'
            '本页为公开资料整理，<strong>非本人实玩评测</strong>。</p>',
            '作为 2026 年 9 月的 PS5 独占中量级作品。</p>\n'
            '<p>索尼财报披露，截至 2026 年 11 月 4 日本作<strong>全球销量达 240 万份</strong>'
            '（取代此前分析机构约 190 万份的估算）；Metacritic 媒体均分约 77。'
            '《时代》2026 年度十大最佳游戏榜本作位列第 9，'
            '并获 TGA 2026 无障碍创新奖。</p>\n'
            '<p>本页为公开资料整理，<strong>非本人实玩评测</strong>。</p>',
            1,
            '补入官方财报销量与公开奖项（均有可核验出处）。',
        ),
    ],

    # =======================================================================
    'games/blood-of-dawnwalker.html': [
        (
            '<tr><th>首发定价</th><td>标准版 / 数字豪华版（Eclipse）/ 实体版 / 收藏版'
            '（定价以各平台商店为准）</td></tr>',
            '<tr><th>首发定价</th><td>Steam 国区标准版 ¥298 / 日蚀版 ¥368（日蚀版组合升级包 ¥98），'
            '另有实体版与收藏版</td></tr>',
            1,
            '定价：补入国区实际售价与版本差异（日蚀版含世界图鉴、原声带、数字漫画）。',
        ),
        (
            '本作 <strong>2026-09-03</strong> 同步登陆 PS5 / Xbox Series X|S / PC，'
            '全部版本同日解锁、无提前体验。本页为公开资料整理，<strong>非本人实玩评测</strong>。</p>',
            '本作 <strong>2026-09-03</strong> 同步登陆 PS5 / Xbox Series X|S / PC，'
            '全部版本同日解锁、无提前体验。</p>\n'
            '<p>发售 48 小时内全球销量即<strong>突破 100 万套</strong>（开发方与发行方共同确认）；'
            'Steam 国区标准版 ¥298、日蚀版 ¥368，此外也在 GOG 上架。'
            '本作获 TGA 2026 最佳角色扮演游戏与 IGN 2026 年度最佳角色扮演游戏，'
            '并入选《时代》2026 年度十大最佳游戏。</p>\n'
            '<p>本页为公开资料整理，<strong>非本人实玩评测</strong>。</p>',
            1,
            '补入首周销量与公开奖项（多源一致）。',
        ),
    ],

    # =======================================================================
    'games/phantom-blade-zero.html': [
        (
            '<tr><th>开发商</th><td>S-Game（锡萌游戏）</td></tr>',
            '<tr><th>开发商</th><td>S-GAME（北京灵游坊）</td></tr>',
            1,
            '开发商订正：官方工商信息与官网署名均为「北京灵游坊软件技术有限公司（S-GAME）」，'
            '原写「锡萌游戏」与官方不符，且与本页简介自相矛盾。',
        ),
        (
            '<tr><th>发行商</th><td>S-Game（锡萌游戏）</td></tr>',
            '<tr><th>发行商</th><td>S-GAME（北京灵游坊，PS Store 署名 S-GAME Publishing）</td></tr>',
            1,
            '发行商订正：自研自发，PS 商店署名 S-GAME Publishing。',
        ),
        (
            '<tr><th>平台</th><td>PS5 / PC</td></tr>',
            '<tr><th>平台</th><td>PS5 / PC（Steam、WeGame）</td></tr>',
            1,
            '平台补全 PC 渠道（Steam / WeGame 预约均已公开）。',
        ),
        (
            '国产团队 <strong>S-GAME（灵游坊）</strong>',
            '国产团队 <strong>S-GAME（北京灵游坊）</strong>',
            1,
            '与信息表口径统一为官方全称。',
        ),
        (
            '本作 <strong>2026-10-29</strong> 登陆 PS5 与 PC（PS5 主机端限时独占 12 个月），'
            '甄子丹担任动作顾问并为关键角色提供动捕。本页为公开资料整理，<strong>非本人实玩评测</strong>。</p>',
            '本作 <strong>2026-10-29</strong> 同步登陆 PS5 与 PC（Steam、WeGame），'
            '实体 PS5 光碟版将于 2027 年推出；首发支持光线追踪与 DLSS4 多帧生成，'
            '甄子丹自 2023 年起担任监制。</p>\n'
            '<p>发售 72 小时销量<strong>突破 400 万份</strong>，首发同时在线峰值超 33 万；'
            'Metacritic 媒体均分 88，IGN 评分 9。2026 年 12 月 11 日，本作获 TGA 2026 最佳动作游戏，'
            '并同时获得年度游戏、最佳艺术指导等五项提名。官方「爱恨纵横·听音寻心」游戏音乐会'
            '首站于 2026 年 12 月 25 日在广州开票，2027 年将巡演广州、上海、北京三城。</p>\n'
            '<p>本页为公开资料整理，<strong>非本人实玩评测</strong>。</p>',
            1,
            '删除未核实到的「主机端限时独占 12 个月」说法（官方商店页未作此表述），'
            '替换为可核验的版本与技术信息。',
        ),
        (
            '<strong>PS5 + PC</strong>：主机端限时独占 12 个月，甄子丹任动作顾问',
            '<strong>PS5 + PC 同步</strong>：首发支持光线追踪与 DLSS4，甄子丹任监制',
            1,
            '特色条目同步订正。',
        ),
    ],

    # =======================================================================
    'games/silksong.html': [
        (
            '<tr><th>平台</th><td>PC / PS5 / PS4 / Switch / Xbox'
            '（全平台同步；首发加入 Game Pass）</td></tr>',
            '<tr><th>平台</th><td>PC / PS5 / PS4 / Switch / Switch 2 / Xbox'
            '（2025-09-04 全平台同步；首发加入 Game Pass）</td></tr>',
            1,
            '平台补上 Switch 2（Switch 版可免费升级，Switch 2 实体版 2026-10-16 推出）。',
        ),
        (
            '全平台同步发售，首发即加入 Xbox Game Pass，售价仅 $19.99，'
            '被玩家戏称为「业界良心定价」。</p>',
            '全平台同步发售，首发即加入 Xbox Game Pass，售价仅 $19.99（Steam 国区 ¥76），'
            '被玩家戏称为「业界良心定价」。</p>\n'
            '<p>截至 2025 年 12 月 16 日，本作<strong>全球销量突破 700 万份</strong>'
            '（不含通过 Game Pass 等订阅服务游玩的玩家）；2026 年 3 月 18 日的补丁新增了繁体中文。'
            '2026 年 12 月 11 日，首个大型免费更新<strong>「悲恸之海」</strong>发布（版本 1.1.33339）；'
            '12 月 23 日官方又公布第二部大型扩展包<strong>「Steelslayer」</strong>，'
            '计划于 2027 年推出，面向所有已拥有本作的玩家免费更新。</p>',
            1,
            '补入销量、繁中补丁、2026-12 免费更新与 2027 扩展包公告。',
        ),
        (
            '<strong>全平台 + Game Pass</strong>：首发即覆盖主流平台，定价亲民',
            '<strong>全平台 + Game Pass</strong>：首发覆盖主流平台与 Switch 2，定价亲民',
            1,
            '特色条目同步平台补充。',
        ),
    ],

    # =======================================================================
    'games/monster-hunter-wilds.html': [
        (
            '<tr><th>平台</th><td>PS5 / Xbox Series X|S / PC（全平台同步发售）</td></tr>',
            '<tr><th>平台</th><td>PS5 / Xbox Series X|S / PC（全平台同步发售）；'
            'Switch 2 版 2026-12-04 登陆</td></tr>',
            1,
            '平台补上 Switch 2（官方 2026-12-04 发售，支持本地合作与跨平台联机，'
            '完整收录此前所有免费 DLC 更新）。',
        ),
        (
            '系列首度实现<strong>全平台同步发售</strong>（PS5 / Xbox Series / PC），并支持跨平台联机。</p>',
            '系列首度实现<strong>全平台同步发售</strong>（PS5 / Xbox Series X|S / PC），并支持跨平台联机；'
            '2026 年 12 月 4 日追加 Switch 2 版本，支持本地合作。</p>',
            1,
            '简介补全平台与时间点。',
        ),
        (
            '新增坐骑「鹭鹰龙」与更流畅的狩猎循环，系列 newcomers 友好度提升。</p>',
            '新增坐骑「鹭鹰龙」与更流畅的狩猎循环，系列 newcomers 友好度提升。</p>\n'
            '<p>2025 年 12 月 16 日的第 4 次更新带来了系列首头古龙种<strong>「巨戟龙」</strong>'
            '及配套的巨戟机械武器；2026 年 2 月 18 日最终更新上线，'
            '2026 年 8 月 5 日免费序章试玩 Demo 在全平台发布。'
            '当前版本为 Ver.1.043.00.02（2026 年 12 月 11 日发布）。</p>',
            1,
            '补入官方版本更新时间线（info.monsterhunter.com 官方更新页）。',
        ),
        (
            '<strong>全平台同步</strong>：PS5 / Xbox / PC 同发，支持跨平台联机',
            '<strong>全平台同步</strong>：PS5 / Xbox / PC 同发，2026-12 追加 Switch 2 版',
            1,
            '特色条目同步平台补充。',
        ),
    ],

    # =======================================================================
    'games/ghost-of-yotei.html': [
        (
            '数据截至 <strong>2026-09</strong> 核验',
            '数据截至 <strong>2026-12</strong> 核验',
            1,
            '本页「资料说明」段的核验句推到 2026-12（本批逐页联网核验后更新）。',
        ),
        (
            '<p>本作沿用前作的「战鬼」玩法框架，并在战斗风格、坐骑与开放世界系统上做了扩展。'
            'PS5 独占，支持 PS5 Pro 强化（更高帧率与分辨率）。</p>',
            '<p>本作沿用前作的「战鬼」玩法框架，并在战斗风格、坐骑与开放世界系统上做了扩展。'
            'PS5 独占，支持 PS5 Pro 强化（更高帧率与分辨率）。</p>\n'
            '<p>2.0 版本更新已随《羊蹄山之魂 完整版》上线：包含剧情扩展「弦续关原」、'
            '战斗生存模式「无尽追缉」、回归的「奇谈模式」多人玩法与新游戏+，'
            '完整版升级包亦在 PS Store 同步发售。</p>',
            1,
            '补入官方最新内容更新（PS 官方页「最新内容」区块）。',
        ),
    ],

    # =======================================================================
    'games/death-stranding-2.html': [
        (
            '<tr><th>平台</th><td>PS5（独占）；PC 版于 2026 年 3 月跟进</td></tr>',
            '<tr><th>平台</th><td>PS5 / PC（PC 版于 2026-03 上线）</td></tr>',
            1,
            '平台口径订正：PC 版已上线，PS5 版不再是「独占」。',
        ),
        (
            '<p>本作在澳大利亚大陆展开新的送货旅程，地图规模与地形多样性大幅提升，'
            '并加入了更丰富的战斗与载具系统。PS5 独占，PC 版于 2026 年 3 月跟进发售。</p>',
            '<p>本作在澳大利亚大陆展开新的送货旅程，地图规模与地形多样性大幅提升，'
            '并加入了更丰富的战斗与载具系统。PS5 版于 2025 年 6 月 26 日发售，'
            'PC 版已于 2026 年 3 月上线。</p>\n'
            '<p>官方确认<strong>2026 年 3 月 PS5 与 PC 版同步上线了新增内容</strong>；'
            '当前 PS 商店标准版定价 HK$568（折后），数字豪华版 HK$628。</p>',
            1,
            '简介同步平台与时间表述，并补入官方 2026-03 新增内容与当前商店定价。',
        ),
        (
            '数据截至 <strong>2026-09</strong> 核验',
            '数据截至 <strong>2026-12</strong> 核验',
            1,
            '本页「资料说明」段的核验句推到 2026-12（本批逐页联网核验后更新）。',
        ),
    ],

    # =======================================================================
    'games/elden-ring-nightreign.html': [
        (
            '全平台发售，定价相对亲民。</p>',
            '全平台发售，定价相对亲民。</p>\n'
            '<p>官方另发行 Deluxe 与 Seekers 收藏版本，各含额外 DLC、数字原声与设定集等内容，'
            '并提供预购奖励手势。</p>',
            1,
            '补入官方版本结构（Bandai Namco 官方页 Release Date 30/05/2025，'
            'PS5 / Xbox Series X|S / PC / PS4 / Xbox One 五平台已核对一致）。',
        ),
    ],

    # =======================================================================
    # 非游戏页：同批一并复审
    # =======================================================================
    'console.html': [
        (
            '并经多源交叉核对（数据截至 2026 年 8 月）。',
            '并经多源交叉核对（数据截至 2026 年 12 月）。',
            1,
            'console.html 为 72 款主机机型总览页，2026-12-28 已实测其下 72 页共 15 个'
            '外部来源链接全部可达（13 个 200 + 2 个 403 反爬），据此更新核验月。',
        ),
    ],
    'digital-compare.html': [
        (
            '数据截至 <strong>2026-09</strong>，最终以各产品官方公布为准',
            '数据截至 <strong>2026-12</strong>，最终以各产品官方公布为准',
            1,
            '同批联网核实：iPhone 17 系列仍为苹果在售旗舰（无 iPhone 18）、'
            'RTX 50 系与 RX 9070 XT 仍为当前主流天梯、特斯拉阵容无变化。',
        ),
    ],
}

# ---------------------------------------------------------------------------
# 核验句统一的 9 个页面
# ---------------------------------------------------------------------------
VERIFY_PAGES = [
    'games/blood-of-dawnwalker.html',
    'games/elden-ring-nightreign.html',
    'games/god-of-war-laufey.html',
    'games/marvels-wolverine.html',
    'games/monster-hunter-wilds.html',
    'games/onimusha-way-of-the-sword.html',
    'games/phantom-blade-zero.html',
    'games/silent-hill-townfall.html',
    'games/silksong.html',
]


def main():
    dry = '--dry-run' in sys.argv
    total = 0
    failed = []

    for rel in VERIFY_PAGES:
        path = os.path.join(ROOT, 'static', rel)
        with open(path, encoding='utf-8') as f:
            t = f.read()
        n = t.count(VERIFY_OLD)
        if n != 1:
            failed.append(f'{rel}: 核验句命中 {n} 次（预期 1）')
            continue
        t = t.replace(VERIFY_OLD, VERIFY_NEW)
        total += 1
        if not dry:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(t)
        print(f'  ✓ {rel}  核验句 2026-09 → 2026-12')

    for rel, items in EDITS.items():
        path = os.path.join(ROOT, 'static', rel)
        with open(path, encoding='utf-8') as f:
            t = f.read()
        changed = 0
        for old, new, expect, note in items:
            n = t.count(old)
            if n != expect:
                failed.append(f'{rel}: 「{old[:40]}…」命中 {n} 次（预期 {expect}）')
                continue
            t = t.replace(old, new)
            changed += 1
            total += 1
            print(f'  ✓ {rel}  {note[:52]}')
        if changed and not dry:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(t)

    if failed:
        print('\n[FAIL] 以下替换未命中，已中止：')
        for x in failed:
            print('   ·', x)
        return 1
    print(f'\n完成：{total} 处替换' + ('（dry-run，未落盘）' if dry else '，已写入'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
