#!/bin/sh
# audit_regression.sh — 一键跑完所有【自动化】审计回归项，并打印必须【人工复核】的清单。
#
# 背景（2026-09-19，龙兄定规）：
#   历次审计「这轮漏这个、下轮漏那个」，根因是没有把历史问题带着一起查。
#   本脚本 + scripts/AUDIT_REGRESSION.md 就是那个「带着一起查」的机制。
#
# 用法：
#   bash scripts/audit_regression.sh                  # 默认：只读源码级（无副作用、无误报）
#   bash scripts/audit_regression.sh --with-artifact  # 追加产物级（会先跑 unify_quotes --ci 自愈 + 构建到临时目录）
#
# 为什么默认不跑产物级：
#   ① 本地 public/ 常是陈旧产物 → 会得出过期结论（假警报）；
#   ② 产物审计要求先跑 unify_quotes（CI 就是这么排的），否则新闻 JSON 的引号残留会误报。
#   要本地也准，用 --with-artifact（它按 CI 顺序补上这两步）。
#
# 注意：全部通过 ≠ 审计完成。务必再看输出末尾的 C1–C6 人工清单（AUDIT_REGRESSION.md 第三节）。
set -u

ROOT="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
cd "$ROOT" || exit 1

WITH_ARTIFACT=0
for a in "$@"; do
  [ "$a" = "--with-artifact" ] && WITH_ARTIFACT=1
done

PY3=""
for c in python3 /usr/bin/python3 /Users/chenjinlong/.workbuddy/binaries/python/versions/3.13.12/bin/python3; do
  if command -v "$c" >/dev/null 2>&1; then PY3="$c"; break; fi
done
[ -z "$PY3" ] && PY3=python3

pass=0
fail=0
FAILED=""

run() {
  name="$1"; shift
  printf "  %-44s" "$name"
  if out="$("$@" 2>&1)"; then
    printf "PASS\n"
    pass=$((pass + 1))
  else
    printf "FAIL\n"
    fail=$((fail + 1))
    FAILED="$FAILED
     ✗ $name"
    printf '%s\n' "$out" | tail -14 | sed 's/^/        /'
  fi
}

note() {
  printf "  %-44sINFO\n" "$1"
  [ -n "${2:-}" ] && printf '%s\n' "$2" | sed 's/^/        /'
}

echo "══════════════════════════════════════════════════════════════"
echo " 审计回归 · 自动化项"
echo "══════════════════════════════════════════════════════════════"
echo "[A] 源码守卫（与 CI 同一批，全只读）"
run "A2  overflow-x 安全 (sticky)"   "$PY3" scripts/guard_overflow.py
run "A3  主题变量作用域"             "$PY3" scripts/guard_theme_scope.py
run "A4  CSP 卫生"                   "$PY3" scripts/guard_csp_hygiene.py
run "A4b CSP 内联脚本哈希白名单一致性"  "$PY3" scripts/guard_csp_hashes.py
# 链接嵌套（2026-12-28）：<a> 里再套 <a> 违反 HTML 规范，浏览器会执行
# adoption agency algorithm 把外层链接提前闭合并复制一份 —— console.html 的
# 索尼/世嘉两张品牌卡因此在页面上被撕成三块（描述与标签掉到卡片外）。
# 这类畸形 DOM 不报控制台错，只能靠规范检查发现。
run "A4c 链接嵌套 (<a> 套 <a>)"        "$PY3" scripts/guard_nested_anchor.py
# 构建期预渲染与源一致（2026-12-28）：
#   新闻区块与折叠态改成构建期预渲染进 HTML 后，仓库里的 static 页与
#   *-news.json / 折叠判定之间就有了「谁新谁旧」的关系。--check 只体检不改，
#   红了就说明该重跑 scripts/prebuild_news.py / prebuild_collapse.py。
run "A4d 构建期预渲染与源一致"          "$PY3" scripts/prebuild_news.py --check
run "A4e 构建期折叠态预渲染与源一致"    "$PY3" scripts/prebuild_collapse.py --check
run "A5  ?v 缓存版本一致"            "$PY3" scripts/guard_v_param.py
run "A6  编辑器注入元数据"           "$PY3" scripts/guard_editor_noise.py
run "A8  深色容器文字对比度"         "$PY3" scripts/guard_dark_container_text.py
run "A13 动效安全 (变量撞名/填充)"     "$PY3" scripts/guard_motion_safety.py
run "A14 行内 Markdown 记号成对"       "$PY3" scripts/guard_markdown_marks.py
run "A16 页内样式花括号平衡"            "$PY3" scripts/guard_css_balance.py -q
run "A17 配图自检 (缺失/比例/透明)"       "$PY3" scripts/guard_images.py -q
run "A19 台风数据字段契约"             "$PY3" scripts/guard_typhoon_fields.py
run "A20 板块更新日期真实性"           "$PY3" scripts/guard_date_honesty.py -q
run "A22 全站导航一致性 (partial 单一源)" "$PY3" scripts/guard_nav_sync.py
run "A23 文案精华化 (重复/口水话/元叙述/超长段)" "$PY3" scripts/guard_concise_copy.py
run "A24 漫威票房展示字段清爽度"       "$PY3" scripts/guard_marvel_status.py
run "A25 天气快照+主题统一"            "$PY3" scripts/guard_weather_theme.py
run "A26 科技动态原话字段结构"         "$PY3" scripts/guard_global_quotes.py
run "A27 核验日期/最后更新过期"        "$PY3" scripts/guard_stale_dates.py -q
run "A28 来源核验日防覆盖标记"        "$PY3" scripts/guard_source_date.py -q
run "A29 彩票数据新鲜度/真实开奖日"   "$PY3" scripts/guard_lottery_freshness.py -q
run "A30 CSS 变量循环引用"            "$PY3" scripts/guard_css_var_cycle.py -q
run "A35 全局设计系统合规"            "$PY3" scripts/guard_design_system.py
run "A11 标题四字段一致"             "$PY3" scripts/sync_titles.py --check

# A12 只做「提示」不计入成败：新闻 JSON 的引号残留由 CI 的 unify_quotes --ci 自动清洗，
# 本地为「未收敛」状态属正常，不应算审计失败。
echo ""
echo "[A'] 提示项（CI 会自动清洗，不计成败）"
if uq="$("$PY3" scripts/unify_quotes.py --check 2>&1)"; then
  note "A12 引号统一（已收敛）"
else
  note "A12 引号待统一（CI 构建时会 unify_quotes --ci 清洗）" "$(printf '%s\n' "$uq" | tail -5)"
fi

echo ""
echo "[F] 时效审计（板块更新时效性；报告模式，不拦 CI。要 CI 阻断加 --strict）"
"$PY3" scripts/check_freshness.py || true

echo ""
echo "[B] 源码审计"
[ -f scripts/audit_strict.py ] && run "B1  死链/缺图/薄弱页/断锚点" "$PY3" scripts/audit_strict.py

if [ "$WITH_ARTIFACT" = "1" ]; then
  echo ""
  echo "[C] 产物级（按 CI 顺序：unify_quotes 自愈 → 构建到临时目录 → 冒烟 + 骨架）"
  run "C0  引号自愈 (unify_quotes --ci)" "$PY3" scripts/unify_quotes.py --ci
  rm -rf /tmp/lx_audit_pub
  run "C0  构建 (hugo --gc --minify)"    hugo --gc --minify --baseURL "http://127.0.0.1:8932/" -d /tmp/lx_audit_pub
  run "A9  冒烟解析"                     "$PY3" scripts/smoke_test.py /tmp/lx_audit_pub
  run "B2  产物骨架/H1/页尾"             "$PY3" scripts/audit_live_artifact.py --root /tmp/lx_audit_pub
else
  echo ""
  echo "  (产物级未跑：加 --with-artifact 走完整 CI 镜像链；默认只跑只读源码项，避免陈旧 public/ 误报)"
fi

echo ""
echo "══════════════════════════════════════════════════════════════"
echo " 结果：PASS $pass / FAIL $fail"
[ -n "$FAILED" ] && echo " 未通过：$FAILED"
echo "══════════════════════════════════════════════════════════════"
echo ""
echo "⚠️  自动化只兜住「已机械化」的问题。以下必须人工过（详见 scripts/AUDIT_REGRESSION.md 第三节）:"
echo "     C1 双主题（浅色 + 深色）渲染复核 —— 深色容器里的标题/角标/徽章逐个看"
echo "     C2 浅色主题下金/浅强调色小字对比度（小字 ≥ 4.5:1，大字 ≥ 3:1）"
echo "     C3 脚本挂掉后内容是否全平铺（判可见性 getClientRects()，别数类名）"
echo "     C4 运行时注入组件的样式在 app.js，不在 style.css"
echo "     C5 移动端横向滚动（长/宽表格）"
echo "     C6 配图红线（禁 AI 图 / 保清晰度）"
echo ""
echo " 本轮若有新修的问题 → 必须补进 scripts/AUDIT_REGRESSION.md。"
echo ""

[ "$fail" -eq 0 ]
