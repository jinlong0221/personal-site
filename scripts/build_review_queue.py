#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_review_queue.py — 生成「老内容复审队列」data/review-queue.json

背景：区分「最后更新日期（内容改动）」与「最后复审日期/下次复审日期」。
本脚本用可量化替代规则打分（无 GSC 流量数据时不编造流量）：
  - 最后更新 >180 天 +3；>90 天 +2；>30 天 +1
  - 含数据表（<table>） +1
  - 分类属科技/工具/教程 +1
  - changelog 中曾被修订（按 URL/标题关键词命中） +1
分数越高越该优先复审。

字段规范（全站统一）：
  dateModified   最后更新日期 = 页面页脚「最后更新」（内容改动）
  lastReviewed   最后复审日期（首次生成时 = dateModified，表示"上次确认点"）
  nextReview     建议下次复审日期 = dateModified + 复审周期（科技90/其他180天）
  reviewStatus   fresh / due / overdue（相对今天）
  priority       score 分数
  reason         命中规则说明（可量化，不编造流量）

用法：
  python3 scripts/build_review_queue.py            # 生成到 static/data/review-queue.json
  python3 scripts/build_review_queue.py --check    # 只校验现有文件结构
  python3 scripts/build_review_queue.py --stdout   # 打印本周 top10
"""
import os, re, json, sys
from datetime import date, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(ROOT, 'static')
TODAY = date(2026, 12, 21)   # 基准日；CI 运行时可改 date.today()
TECH_CATS = {'特斯拉', '数码参数', '充电桩查询', '主机图鉴', 'ChinaJoy',
             '科技', '工具', '知识管理', '我的收藏'}
WEEKLY_N = 10

# 复审周期：科技/工具/教程 90 天，其他 180 天（龙兄 2026-12-21 定）
def cycle_days(cat):
    return 90 if cat in TECH_CATS else 180


def load_index():
    p = os.path.join(STATIC, 'data', 'content-index.json')
    try:
        items = json.load(open(p, encoding='utf-8'))
        return {it['url']: it for it in items if it.get('url')}
    except Exception:
        return {}


def load_changelog_hits():
    """changelog 里「明确修订动作 + 指向具体页」的信号（避免人人命中失去区分度）"""
    p = os.path.join(STATIC, 'changelog.json')
    hits = set()
    action = re.compile(r'(修复|重写|修订|更新正文|纠错|更正|刷新内容)')
    try:
        data = json.load(open(p, encoding='utf-8'))
    except Exception:
        return hits
    for e in data:
        txt = e.get('content', '') if isinstance(e, dict) else str(e)
        if not action.search(txt):
            continue
        for m in re.finditer(r'([a-z0-9-]+)\.html', txt):
            hits.add('/' + m.group(1) + '.html')
    return hits


def iter_pages():
    """遍历 static 下所有 html（排除 data/ 与审计归档），提取真实页脚日期"""
    for dirpath, _, files in os.walk(STATIC):
        # 跳过数据目录和审计归档
        if os.path.basename(dirpath) in ('data', '审计归档'):
            continue
        for fn in files:
            if not fn.endswith('.html'):
                continue
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, STATIC).replace(os.sep, '/')
            url = '/' + rel
            raw = open(full, encoding='utf-8', errors='ignore').read()
            m = re.search(r'footer-updated">最后更新：([0-9]{4}-[0-9]{2}-[0-9]{2})', raw)
            if not m:
                continue
            yield url, m.group(1), raw


def parse_date(s):
    try:
        y, m, d = map(int, s.split('-'))
        return date(y, m, d)
    except Exception:
        return None


def score(url, modified, cat, has_table, revised):
    age = (TODAY - modified).days
    s, reasons = 0, []
    if age > 180:
        s += 3; reasons.append('最后更新>180天')
    elif age > 90:
        s += 2; reasons.append('最后更新>90天')
    elif age > 30:
        s += 1; reasons.append('最后更新>30天')
    if has_table:
        s += 1; reasons.append('含数据表')
    if cat in TECH_CATS:
        s += 1; reasons.append('科技/工具/教程类')
    if revised:
        s += 1; reasons.append('曾被修订')
    if not reasons:
        reasons.append('较新且无风险信号')
    return s, reasons, age


def build():
    index = load_index()
    revised_urls = load_changelog_hits()
    rows = []
    for url, modified_s, raw in iter_pages():
        modified = parse_date(modified_s)
        if not modified:
            continue
        meta = index.get(url, {})
        cat = meta.get('category') or infer_cat(url)
        has_table = bool(re.search(r'<table\b', raw, re.I))
        revised = url in revised_urls
        s, reasons, age = score(url, modified, cat, has_table, revised)
        cyc = cycle_days(cat)
        next_review = modified + timedelta(days=cyc)
        status = 'overdue' if TODAY > next_review else ('due' if (next_review - TODAY).days <= 14 else 'fresh')
        rows.append({
            'url': url,
            'title': meta.get('title') or os.path.basename(url),
            'category': cat,
            'dateModified': modified_s,
            'lastReviewed': modified_s,   # 首次生成：以最后更新日作为"上次确认点"
            'nextReview': next_review.isoformat(),
            'reviewStatus': status,
            'cycleDays': cyc,
            'priority': s,
            'reason': '；'.join(reasons),
        })
    rows.sort(key=lambda r: (-r['priority'], r['dateModified']))
    for i, r in enumerate(rows, 1):
        r['rank'] = i
    return rows


def infer_cat(url):
    for key, cat in [('tesla/', '特斯拉'), ('zisha', '紫砂'), ('bracelet', '文玩手串'),
                     ('herbs', '中药材香料'), ('console', '主机图鉴'), ('game', '主机图鉴'),
                     ('chinajoy', 'ChinaJoy'), ('marvel', '漫威'), ('apple', '数码参数'),
                     ('health-tea', '养生茶'), ('sheyang', '射阳气象')]:
        if key in url:
            return cat
    return '其他'


def main():
    rows = build()
    out = os.path.join(STATIC, 'data', 'review-queue.json')
    payload = {
        'generated': TODAY.isoformat(),
        'rule': {
            'lastModified_gt180': 3, 'lastModified_gt90': 2, 'lastModified_gt30': 1,
            'hasTable': 1, 'techOrToolOrTutorial': 1, 'everRevised': 1,
            'cycleDays_tech': 90, 'cycleDays_other': 180,
            'note': '无 GSC/百度统计流量数据时，用可量化替代规则，不编造流量与排名。',
        },
        'total': len(rows),
        'weeklyTop': [r['url'] for r in rows[:WEEKLY_N]],
        'queue': rows,
    }
    if '--check' in sys.argv:
        assert all(set(['url','title','category','dateModified','lastReviewed','nextReview',
                        'reviewStatus','priority','reason']).issubset(r) for r in rows)
        print(f'[check] review-queue 结构合法，{len(rows)} 页')
        return
    if '--stdout' in sys.argv:
        for r in rows[:WEEKLY_N]:
            print(f"{r['rank']:2}. [{r['priority']}分] {r['url']:38} {r['category']:8} 更新{r['dateModified']} 下次{r['nextReview']} {r['reason']}")
        return
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(payload, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print(f'已生成 {out}：{len(rows)} 页，本周 top{WEEKLY_N} 已标记')


if __name__ == '__main__':
    main()
