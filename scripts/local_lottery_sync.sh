#!/bin/bash
# -*- coding: utf-8 -*-
#
# local_lottery_sync.sh — 方案 A：本机抓取彩票开奖 → 校验 → 推送 GitHub
#
# 背景（2027-01-02）：
#   GitHub 海外服务器 IP 被国内福彩/体彩/中彩网接口拦截，云端 lottery-refresh.yml
#   连续多日抓不到新开奖，最后卡在 deploy.yml 的 7 天新鲜度守卫上，整站发布被拦死。
#   而这台 Mac 直连国内官方源全部正常，因此把「抓取」放在本机，「建站发布」仍留 GitHub。
#
# 流程：
#   1. python3 scripts/fetch_lottery_history.py  增量抓取（无新增则字节不变）
#   2. python3 scripts/guard_lottery_freshness.py 新鲜度/格式硬闸（失败绝不推送）
#   3. 有变化才 commit + push origin main，由 deploy.yml 自动重建并部署
#
# 由 ~/Library/LaunchAgents/com.longxiong.lottery-sync.plist 定时调用；
# 也可手动执行：bash scripts/local_lottery_sync.sh

set -u
export PATH="/usr/local/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin"

REPO="$(cd "$(dirname "$0")/.." && pwd)"
LOG="$HOME/Library/Logs/longxiong-lottery-sync.log"
LOCK="$HOME/Library/Logs/.longxiong-lottery-sync.lock"
mkdir -p "$(dirname "$LOG")"

log() { echo "[$(date '+%F %T')] $*" >> "$LOG"; }

# 简单互斥锁（macOS 无 flock），超过 15 分钟视为陈旧锁
if ! mkdir "$LOCK" 2>/dev/null; then
  mtime=$(stat -f %m "$LOCK" 2>/dev/null || echo 0)
  age=$(( $(date +%s) - mtime ))
  if [ "$age" -gt 900 ]; then
    rmdir "$LOCK" 2>/dev/null || true
    if ! mkdir "$LOCK" 2>/dev/null; then
      log "无法获取锁，跳过本轮"
      exit 0
    fi
  else
    log "上一轮仍在执行（${age} 秒），跳过本轮"
    exit 0
  fi
fi
trap 'rmdir "$LOCK" 2>/dev/null || true' EXIT

# 日志超过 2MB 时截断保留尾部
if [ -f "$LOG" ] && [ "$(stat -f %z "$LOG")" -gt 2097152 ]; then
  tail -n 400 "$LOG" > "$LOG.tmp" && mv "$LOG.tmp" "$LOG"
fi

cd "$REPO" || { log "❌ 无法进入仓库 $REPO"; exit 1; }
log "=== 开始本机彩票同步 ==="

if ! python3 scripts/fetch_lottery_history.py >> "$LOG" 2>&1; then
  log "❌ 抓取脚本异常（保留原数据，不推送）"
  exit 1
fi

if ! python3 scripts/guard_lottery_freshness.py >> "$LOG" 2>&1; then
  log "❌ 新鲜度守卫失败，拒绝提交与推送"
  exit 1
fi

if git diff --quiet -- static/data/lottery/; then
  log "无新增/修正，跳过提交"
  exit 0
fi

git add -- static/data/lottery/
if ! git commit -m "🔄 本机自动刷新彩票开奖数据（$(date +%F)）" -- static/data/lottery/ >> "$LOG" 2>&1; then
  log "❌ git commit 失败"
  exit 1
fi

# 先同步远端再推，避免 GitHub Actions 期间产生的构建期回写提交造成非快进拒绝
for attempt in 1 2 3; do
  if git pull --rebase --autostash origin main >> "$LOG" 2>&1 && \
     git push origin main >> "$LOG" 2>&1; then
    log "✅ 已推送，云端 deploy.yml 将自动重建部署"
    exit 0
  fi
  log "⚠️ 第 $attempt 次同步/推送失败，稍后重试"
  sleep $((attempt * 10))
done

log "❌ 三次推送均失败，请检查网络或 SSH"
exit 1
