# 审计回归清单（AUDIT REGRESSION CHECKLIST）

> 龙兄 2026-09-19 定规：**每次审计排查，必须把历史问题全部带着一起查**——不许这轮漏这个、下轮漏那个。
> 本文件是「已修过的问题」的唯一登记处。**修一个问题 → 在这里加一行**；**做审计 → 先跑 `scripts/audit_regression.sh`，再照本表逐条过**。
>
> 维护规则：
> 1. 任何一轮审计/修复中发现并解决的问题，都要在下表补一行（含日期、症状、涉及文件、检查方式）。
> 2. 能自动化的就加守卫脚本并登记进 CI；不能自动化的，写清「人工怎么看」。
> 3. 本表只增不删；问题确认彻底消失后可标 `(已退役)` 但保留记录。

---

## 一、已自动化（CI + pre-commit 强制，每次构建必跑，无需人工记得）

这些是「本金」——只要改动进仓库，CI 就会拦，理论上不会复发。审计时用
`bash scripts/audit_regression.sh` 一次性复跑即可。

| # | 问题（症状） | 涉及文件 | 守卫 / 命令 |
|---|---|---|---|
| A1 | changelog 三副本不一致 / 空 content 条目 / 条数暴跌（435→40 事故）/ feed 标记区过期 | `static/changelog.json` `data/changelog.json` `static/data/changelog.json` | `guard_changelog.py` |
| A2 | 任何 `overflow-x:hidden`（会让同页 sticky 失效的根因） | `static/css/style.css` 等 | `guard_overflow.py` |
| A3 | 非关键 `<style>` 块用全局选择器重定义 `--bg/--text/...`（污染全站导航） | 各 `static/*.html` | `guard_theme_scope.py` |
| A4 | CSP 卫生回潮：script-src 出现 `'unsafe-inline'`、umami 死配置、协议相对外链 | 各页 `<head>` | `guard_csp_hygiene.py` |
| A5 | `?v=` 版本戳不一致 / 指向不存在的资源（手写哈希会让它 ERROR） | 各 `static/*.html` | `guard_v_param.py` |
| A6 | IDE 注入的 `data-page-node-id` 元数据被提交 | 全站 html | `guard_editor_noise.py`（pre-commit 自动 `--fix`） |
| A7 | 旅行页分片里出现明文（加密泄漏） | `travel-dist/` | `guard_travel_dist.sh` |
| A8 | 🆕 **硬编码深色容器（hero 等）里的文字用 `var(--text)`** → 浅色主题下黑字压黑底看不见 | `static/apple.html` `chinajoy.html` `marvel.html` `typhoon.html` | `guard_dark_container_text.py` |
| A9 | 页面产物解析失败 / 骨架缺失（面包屑、`main>h1`、页尾信息块、CC 许可行） | `public/` 产物 | `smoke_test.py` + `audit_live_artifact.py` |
| A10 | 板块新闻 `*-news.json` 日期乱序 | `static/*-news.json` | `sort_news.py` |
| A11 | 标题四字段不一致（`<title>`/`og:title`/`twitter:title`/JSON-LD） | 各页 | `sync_titles.py --check`（须报 0 页） |
| A14 | 🆕 **行内 Markdown 记号不成对**：数据里的 `**加粗**` / `` `代码` `` 由渲染器的 `md()` 解析，而 `md()` 只认成对记号——落单的那一个会**原样显示在页面上**（比「全都不解析」更难发现：别处都正常，只有一处露着星号）。也拦「想在正文里引用星号本身却写了裸 `**`」这种自伤 | `static/*-news.json`、`tesla/fsd-news.json`、`home-feed.json`、`typhoon.json`、changelog 三副本 + feed | `guard_markdown_marks.py`（pre-commit + CI 双拦） |
| A15 | 🆕 **「截断」把行内 Markdown 记号切得落单**：changelog 运维留痕按 220 字截断时，`clip()` 只数字数、不管记号配对，很容易在 `…**实质数据…** …` 中间一刀切下去 → 落单的半边 `**` 被前端 `md()` 原样显示到页面上（2026-10-01：10-01 那天的巡检样本 221 字、`**` 出现 3 次，A14 守卫直接 FAIL）。**只改数据修不掉，修的是截断函数**：`scripts/build_changelog_feed.py` 的 `balance_marks()` 在截断后把奇数个 `**` / `` ` `` 的末尾那半边整段丢掉（markdown 是「遇到第二个记号才算闭合」，奇数个里落单的一定是最后那个开头） | `scripts/build_changelog_feed.py` | `guard_markdown_marks.py`（A14 会连带触发；修复后 `clip()` 恒产出成对记号） |
| A13 | 🆕 **动效/立体化三类地雷**：① JS 写的 CSS 变量名与根级令牌撞名（`--tx` 既是「文字色」别名、又被当角度写 → 悬停时卡内文字变色，JS 未介入时 3D 变换整条作废）；② 条件块（`@supports`/`@media`）里的 `animation` 用 `both`/`backwards` 填充且起始帧 `opacity≈0`（动画没跑起来就永久全透明）；③ 改 transform/filter 的 `:hover` 未做设备门控（触屏点按被当成悬停） | `static/js/*.js`、`static/css/style.css`、各 `static/*.html` | `guard_motion_safety.py`（①② 阻断；③ 只计数提示） |
| A17 | 🆕 **配图自检**：① 图片文件缺失/损坏（阻断）；② `width/height` 声明与真实**比例**不符（有 `object-fit:cover` 则无碍，没有会变形）；③ **透明 PNG 被 `convert('RGB')` 烤成纯黑底** —— 深色主题看不出、浅色主题直接一个大黑块，只有渲染后才暴露（2026-10-03 官方群像主视觉就是这么翻车的） | 各 `static/**/*.html` 的 `<img>` | `guard_images.py`（CI + pre-commit；②③ 只提示不阻断） |
| A16 | 🆕 **页内 `<style>` 块花括号不平衡** → 浏览器从失衡那行起**静默丢弃该块之后的全部规则**。2026-10-03 实测：批量替换把一条规则写成「嵌在另一条规则里」（`.lx-aa-step-no{...;.lx-aa-step-no{...}`），块内多一个未闭合 `{`，源码里规则一条不少、grep 也查不出，页面却「后半段像没写样式」（年表没轴线、FAQ 折叠失效），**只有渲染后量 computed style 才发现** | 各 `static/**/*.html` 的 `<style>` 块 | `guard_css_balance.py`（CI + pre-commit 双拦；只判花括号平衡，刻意不判「规则嵌套合法性」——那条在 `@media` 正常嵌套下误报率高） |
| A19 | 🆕 **台风数据"短字段被自动化写成长文"**：`typhoon.json` 的 `name`/`nameEn`/`riskLabel` 必须是短值（≤40/60 字）、`current` 必须是对象。2026-10-24 事故：自动刷新任务每次把整段监测续报**追加**进这些字段（name 一天内 1265→4106 字）并把 `current` 覆盖成字符串，hero 卡把长文当台风名渲染成"文字山"，移动端横向溢出（476px > 390px 视口）。双保险：① 数据侧 `guard_typhoon_fields.py`（pre-commit + 审计 A19）拦写入；② 渲染侧 `auto_typhoon_loader.js` 的 `tfShortName()` 从「」提取短名 + current 非对象时回退轨迹最新点，兜底永不退化成文字山 | `static/typhoon.json`、`static/js/auto_typhoon_loader.js` | `guard_typhoon_fields.py`（pre-commit + `audit_regression.sh` A19） |
| A20 | 🆕 **板块"更新日期"造假（只改日期不加内容）**：2026-10-24 事故，龙兄原话「网站的每一个板块，更新日期和记录一定要真实」。某次自动更新把 `bracelet-news.json` 的 `updated` 从 10-21 改成 10-24 却零新增内容，页面显示「最后更新：今天」。难点：`updated` 晚于最新内容日期有两种情况——**造假 bump**（bracelet，必须拦）与**真实刷新**（当天录入真实条目但事件发生得更早，如 `global.json` 10-24 录入 5 条 10-16~10-21 真实动态，必须放行），静态特征完全相同，只有 git 能区分。守卫判据：`updated` 变了但内容（去掉 updated 的其余部分）零变化 → FAIL；内容同变 → 放行；稳态无改动 → 只提示不拦。**同守卫还查展示层文案回归**：site-live.js / index.html 里「全站最近发布：X」被改回「本站更新于」即 FAIL——那行显示的是 CI 构建发布时刻、不是本页内容日期，2026-10-24 龙兄截图抓到它与各页写死的「最后更新：旧日期」并排造成「这页刚更新过」的误导观感 | 全部 `static/**/*.json`、`data/**/*.json`（顶层 `updated`）+ `static/js/site-live.js`、`layouts/index.html` | `guard_date_honesty.py`（pre-commit + `audit_regression.sh` A20） |
| A21 | 🆕 **iPhone Duo 折叠屏三视口适配**（2026-10-25）：展开态 7.6" 内屏（1878×2670@430ppi ≈ 626×890 CSS px）落在「>480 且 <768」的响应式真空档——比手机最窄档宽、又进不了桌面档，内容网格仍是手机单列/横滑，7.6" 大屏浪费一半。修复：全局 `static/css/style.css` 新增 `@media (min-width:600px) and (max-width:767px)` 双列层（`.lx-deck` 横滑→双列网格、`.live-grid`/`.gl-people` 恢复双列），页面级同步改 `zisha.html .works-grid`、`apple.html .ahub-cards`、`guanghui.html .gh-partner-cards`；折叠态外屏 5.4"（≈466×678）沿用既有 ≤480 档零改动。**同轮踩坑（已写进脚本自检）**：本地预览时页面 CSP 是 `default-src 'self'`，Hugo 产物的 css/js 用 `https://longxiong.vip` 绝对地址，在 127.0.0.1 上被静默拦掉 → 只剩内联 critical-css，量出的 computed style 全是假的（曾误判导航下拉菜单常开）；且后台自动化会用生产 baseURL 反复重建 `public/`，测试构建必须去 `/tmp/duo-public` 独立目录 + 同端口 baseURL | `static/css/style.css`、`static/zisha.html`、`static/apple.html`、`static/guanghui.html`、`scripts/audit_duo_viewports.py` | `audit_duo_viewports.py`（六视口 × 20 页；页面级横向滚动即 FAIL；含外链样式表加载自检） |
| A22 | 🆕 **全站导航菜单缺失/漂移**（2026-10-25，龙兄报障「顶部菜单键有缺失」）：static/*.html 不走 Hugo 模板，导航靠 sync_navbar.py 从 partial 同步，历史上出过三类漂移——① 104 个静态页「更多」下拉缺「AI 提示词库」（付费内容入口桌面端看不到）；② changelog.html 整页缺「本地生活」8 入口（424129a8 补全时漏页）；③ herbs.html / ai-prompts.html 是旧版导航且抽屉含重复项（中药材×2、台风监测×2，还有「苹果新品/农田气象」等旧文案）；④ 600–767px 区间（Duo 展开内屏 626px / iPad mini 竖屏）顶栏直达项与「更多」按钮整行 display:none，7.6 吋大屏上「顶部菜单键全消失」。根因：导航定义双轨（partial 手改 + 脚本硬编码 CATEGORIES）必然漂移。根治：sync_navbar.py 重构为**解析 partial 单一数据源**（顶栏/下拉/抽屉全从 navbar.html 读，静态页按深度加 ../ 前缀，active 按本页文件名匹配）；partial 抽屉补「付费内容/AI 提示词库」；CSS 在 600–767px 恢复桌面式顶栏（隐藏汉堡，空间不够由 site-bundle.js 区域H2 自适应收纳进「更多」，任何宽度不丢链接）；新增 `.nav-more-dropdown li{list-style:none}` 防收纳项冒列表符号。教训：**凡「模板 + 静态页双渲染路径」的站点，共享结构必须单一数据源 + 守卫**，不能两份定义 | `layouts/partials/navbar.html`、`scripts/sync_navbar.py`、`static/css/style.css`、全站 `static/*.html` | `guard_nav_sync.py`（pre-commit + audit_regression.sh A22：静态页与模板零漂移、下拉⊆抽屉、菜单无死链） |
| A18 | 🆕 **更新日志静态页把直引号 escape 成 `&quot;` 实体 → audit 解码后判为直引号残留**。根因：`build_changelog_feed.py` 的 `esc()` 先把 `"` 转义为 `&quot;`，再经 `audit_live_artifact.py` 的 `HTMLParser` 解码回 `"`，触发「正文引号残留」FAIL。`unify_quotes.py --ci` 只洗源码 JSON 里的 `"`，洗不掉已写入 HTML 的 `&quot;`。修复：在 `esc()` 里先归一 `"`/`"`/`"` 为「」，再 HTML escape。 | `scripts/build_changelog_feed.py` | `audit_live_artifact.py --root public` 必须 0 处直引号残留 |
| A30 | 🆕 **CSS 自定义变量循环引用**（2026-11-29 审计发现，上一轮修标签栏时自己引入的回归）：fitness.html 页内别名映射写了 `--text-color:var(--text)`，而全站 `style.css` 已有 `--text:var(--text-color)` → 2 元环。**浅色主题下两变量都解析为空值**，依赖它们的标题/动作名/规则框文字回退成纯黑；深色主题因 `--text-color` 另有字面量初值而侥幸正常，只有切浅色才暴露——源码 grep 看不出、深色看不出。另有 `--border-color:var(--border)` 与全局 `--border:var(--border-color)` 成同类环。修法：页内只保留 5 个全局确实缺失的 g 前缀别名（`--gb/--gbg/--gcard/--gm/--gt`），删掉 3 条多余映射（`--text-color/--card-bg/--border-color`，全局已定义）。守卫逐页建有效定义图（页内定义覆盖全局），检出有页内 var() 参与的环即 FAIL；纯全局环有字面量兜底则放行（weather 页的良性别别名不误报）。**教训：给页面补"未定义变量别名"时，先核对全局是否已定义同名变量；`--X:var(--Y)` 前必须确认 Y 不反向引用 X。** | `static/fitness.html`、`make_fitness_site.py`、`scripts/guard_css_var_cycle.py` | `guard_css_var_cycle.py`（pre-commit + CI + `audit_regression.sh` A30；带 3 项 `--selftest` 正反自证） |
| A32 | 🆕 **全屏待机无返回按钮 + 日期农历被挤出屏幕**（2026-12-02 龙兄实测反馈）：`clock.html` 待机态 `body.clock-standby .clock-toolbar{display:none}` 把含退出按钮的整条工具栏藏掉，只剩 Esc 可退；且 `.clock-stage{flex:1}` 撑满剩余空间，把 `.clock-meta`（日期/农历）顶到视口底部之外（实测 top=895、视口 900，docH=956>vh）。静态 CSS 检查看不出，Playwright 量 `getBoundingClientRect()` + 注入待机 class 才暴露。修法：新增独立 `#standbyExit` 按钮（普通态 display:none，待机态显示；`.show` 类控制 opacity/pointer-events），JS `mousemove/touchstart` 唤醒 + 5 秒 `setTimeout` 淡出，点击进入/退出全屏同 `doExitFull()`；待机布局改 `.clock-page{height:100vh;padding:16px;justify-content:center}`、`.clock-stage{flex:0 1 auto}`、`.clock-meta{margin-top:24px;flex-shrink:0}`，使日期农历回到时钟正下方且完整在视口内。**教训：全屏态的退出路径不能依赖被隐藏的工具栏；待机布局改用自然高度 + 整体居中，别让 flex:1 的舞台把页脚信息挤出去——必须渲染后量元素坐标，四种表盘逐个测。** | `static/clock.html`、`static/js/clock.js` | 无自动化守卫（页内独有样式）；人工核查方式：Playwright 注入 `clock-standby` class → 四种表盘逐个量 `#cDate/#cLunar` 的 rect 是否在视口内且在 stage 下方；真实点击进入全屏验证退出按钮「默认隐藏→进入浮现→停5秒淡出→动鼠标重现→点击退出」全链路 |
| A34 | 🆕 **左下角时间与日期文字重叠**（2026-12-02 龙兄截图反馈，线上量测确认）：`screensaver.html` 的 `.saver-time{bottom:20px}` 与 `.saver-date{bottom:8px}` 只留 12px 间距，但日期元素只写了 font-size、未写 line-height，继承 body 的 `line-height:1.8` 后实际行盒高 23.868px → 两个绝对定位文本框重叠 **11.875px**，1440/1280/390 三种视口完全复现。修法：日期显式 `line-height:1.2`（行盒 15.9px），时间上移到 `bottom:28px`，留出约 4px 空隙。源码与静态守卫均看不出（绝对定位 + 继承行高），只有渲染后量 `getBoundingClientRect()` 才能发现。**教训：绝对定位的上下两行文字，间距必须按「实际行盒高度」算，不能按字号估算；页内小字要显式写 line-height，别依赖全站 1.8 的行高。** | `static/screensaver.html` | 无自动化守卫（页内独有样式）；人工核查：Playwright 打开 screensaver.html → 量 `#svTime.bottom - #svDate.top`，1440/1280/390 三种视口均须 ≤0；再进全屏待机复量一次，截图确认视觉分层 |
| A35 | 🆕 **全局设计系统落地 + 前两页迁移 + 星月菩提页优化**（2026-12-13）：新建 `design-system.css`（8 语义令牌 + `.ui-card/.ui-tag/.ui-accordion` 组件类 + 唯一断点表 992/768/576/480），新增 `guard_design_system.py` 接入回归 A35；marvel/global 两页写死颜色/圆角/阴影/间距全部换 `var()` 并挂组件类。**坑1**：`marvel.html` 有两个 inline `<style>` 块定义旧金 `#957425`，必须在 refine.css 里以同等 specificity（`:root`、后加载）重定向 `--gold/--accent-color`，否则四页强调色不一致；**坑2**：`auto-collapse.js` 会自动折叠含 gallery/grid 类名的容器，图集区须加 `lx-ac-skip` 排除，否则 6 张实拍被折叠；**坑3**：`bracelet.html` 原 5 处 inline style 全清为工具类，脚本用 inline `style.display` 覆盖 `.ui-hidden`，该类**不可加 !important**。回归：四页浅/深主题强调色统一（浅 #A65E3F / 深 #D98A6B）、无横向溢出、守卫全绿、audit PASS 24/FAIL 0。 | `design-system.css` / `guard_design_system.py` / 三个 `*-refine.css` / 三个 static 页 | `guard_design_system.py` 自动查令牌/组件/断点/写死颜色/inline style；人工 C1/C5 双主题截图 + 横向滚动复核 |
| A33 | 🆕 **车机待机屏数据双副本与全屏布局**（2026-12-02 三轮确认后新增 `screensaver.html`）：四个标签（动态屏保/天气钟/极简钟/节日倒计时）中，天气与节日都读站内 JSON。节日清单原本只存在 Hugo 的 `data/festivals.json`（构建期数据，浏览器访问不到），若只复制一份到 `static/` 必然随每日滚动更新漂移。根治：改 `scripts/gen_festivals.py` 为**同一次生成双写** `data/festivals.json` + `static/data/festivals.json`，禁止手工维护第二份；本地无 `lunardate` 时仅做等值拷贝。屏保四种画面全部 Canvas 代码绘制（星空/极光/水墨/粒子），不加载图片、不引外部接口；天气快照页面明示「非实时」。全屏待机复用 A32 的独立退出按钮 + 鼠标唤醒 5 秒淡出，但**待机画布必须重新量尺寸**（进入全屏后 canvas 的 CSS 尺寸变化，`fullscreenchange` 里调用 `resizeCanvas()`，否则画布被拉伸模糊）。**教训：Hugo `data/` 是构建期数据，任何浏览器端 fetch 都必须有 `static/` 下的服务副本，且副本要挂在同一个生成器上；全屏后画布类元素要重算 backing store 尺寸。** | `static/screensaver.html`、`static/js/screensaver.js`、`scripts/gen_festivals.py`、`static/data/festivals.json`、`layouts/partials/navbar.html` | 无专门自动守卫；人工核查：① `cmp data/festivals.json static/data/festivals.json` 必须一致；② Playwright 打开 screensaver.html → 四个标签逐个截图 → 切换四种屏保画面确认 Canvas 非空白 → 进入全屏后量 canvas.width/height 与屏幕 DPR 匹配 → 鼠标唤醒退出按钮、停 5 秒淡出、点击退出；③ 深浅两主题下极简钟（白底黑字）与倒计时卡片文字对比度正常 |
| A31 | 🆕 **翻页钟数字上下半区错位**（2026-12-02 时钟板块审计发现，Playwright 渲染截图才暴露）：`clock.html` 翻页钟把每个数字拆成上/下两个半格渲染，原 CSS 让上格 `align-items:flex-end`（贴底）、下格 `align-items:flex-start`（贴顶），且每格只有 `height:50%` 装不下 85px 大字 → 上半格显示数字底部、下半格显示数字顶部，**每个数字断成上下颠倒的两截**，源码/CSP/guard 全看不出。修法①（12-02 上午）：两个半格都改为 `position:absolute;inset:0` 用完整卡片高度居中渲染同一个数字，再各用 `clip-path` 裁出半截，中线由 `.flip-card::after` 画 1px 线；同轮补 `<link rel="icon" href="data:image/svg+xml,...🕐...">` 消除 `/favicon.ico` 的 404。修法②（12-02 下午，龙兄嫌整卡翻身不真实，三轮确认后升级为真实 split-flap）：每数字位改四层（静止上/下半 + 翻页上/下半），`setFlip` 两段时序 0.6s——旧上半 `rotateX(0→-90)` 先翻落露出新上半，新下半 `rotateX(90→0)` 后翻入盖住旧下半，带随动阴影；咔哒声用 Web Audio 合成（首次点击/按键解锁、仅翻页面板可见时响、`prefers-reduced-motion` 下静默）；首次落位静默不翻。旧 `.flip-num/.flip-card/.flipping` 类全部移除。**教训：拆半渲染的数字，两个半格必须用同一套完整布局 + clip 裁切，不能靠 flex 对齐去"凑"半格——对齐方向极易写反且静态检查抓不到，必须渲染后看图；升级成翻转动画时四层数字的赋值时序（旧值留翻走的那片、新值进落位的那片）同样只能靠逐帧截图核对。** | `static/clock.html`、`static/js/clock.js` | 无自动化守卫（页内独有样式）；人工核查方式：Playwright 打开 clock.html → 切「翻页钟」→ 抓 animating 起止之间的多帧，确认上片先落、下片后盖、阴影随动；稳定态四层数字一致、`::before` opacity=0；深浅两主题都看 |

| A23 | 🆕 **文案浮肿回潮**（2026-10-25，龙兄定调「网站是做技术交流的，不是做文字表述的……要放取其精华的文字，让懂的人一看就懂，不喜欢各个板块的文字太多太浮肿」）。四条自动判据：① **跨页重复正文段**——同一段文字（≥40 中文字）出现在 ≥5 个页面（2026-10-25 精简前，一句「正文中的具体参数、销量与价格数据均引自上方来源…」曾复制到 **98 个页面**，另一句页尾免责复制到 89 页，全站 27 万中文字里约 1 万字是纯重复）；② **口水话黑名单**——「达到国际一线水准」「令人震撼」「发挥到极致」这类无论出现在哪都不含技术信息的评价词（2026-10-25 实测全站 39 处）；③ **元叙述黑名单**——「本页原先作为该机型的独立图鉴存在」「这是本页的核心榜单」「上面的配方讲的是…」这类描述页面本身、而非给内容的句子（2026-10-25 清理 4 个跳转壳 + 7 个板块页共 10 处）；④ **超长段落**——单个正文 `<p>` 超过 260 中文字（技术交流站不该有整屏长段，应为短段/要点/表格）。豁免：页尾信息块（`.page-meta`）与「📌 资料说明」固定块不参与重复判据（骨架要求，由 A9 把守）；跳转壳页（`meta refresh` / 带「恢复方法：」注释）整体豁免——它们天然要在多页重复同一句「本页已并入，请去目标页」提示 | 全站 `static/**/*.html` | `guard_concise_copy.py`（CI + `audit_regression.sh` A23；自带 `--selftest` 自证四类判据都能抓到） |
| A34 | 🆕 **漫威"热映/计划"栏时效性与措辞失真**（2026-12-13 数据审计发现）：`static/marvel.html` 的 `.mv-soon` 四_card 文案跟不上现实——①《蜘蛛侠：崭新之日》把布鲁斯·班纳/浩克的主演出演写成「马克·鲁法洛饰绿巨人**客串**」（多源证实鲁法洛是主要演员、有对打戏，非客串）；②《复联5：毁灭之日》待上映卡只标北美 12-18，漏掉中文站更该显示的内地 12-16 全球领先档（站内新闻已反复写 12-16）；③《X战警（重启版）》写「阵容与档期留待 2026 年 8 月 D23 公布」——D23 已于 08-14 举行并官宣 7 位主演、定档 2028-05-05，文案严重过期。修法：客串→「饰布鲁斯·班纳／浩克加盟出演」；复联5 日期改「2026-12-16（内地）」并在 note 补北美 12-18；X战警日期改 2028-05-05、note 换成 D23 已官宣阵容（辛克/康纳/德赖弗等、施赖尔执导）。**教训：正面断言（票房数字/演职员）反而多为真，错的是"客串"这类性质定语和"待 XX 公布"这类时效承诺——审计要专门找会随时间失效的悬念句和被低估的关系描述，别只盯数字；JSON 票房有今日 updated 不等于页面每句文案都新，静态 HTML 的叙事文案要单独过时效。** | `static/marvel.html` | 无自动守卫；人工核查：联网核对 `.mv-soon` 每卡日期/措辞与权威来源（票房看 The Numbers/BOM、档期看猫眼/灯塔/片方、阵容看 D23 官宣），凡「待定档/留待公布/客串」逐字确认是否仍成立 |
| A35 | 🆕 **车机待机屏沉浸可读性与全局设计系统融合**（2026-12-13 三轮确认后优化）：`static/screensaver.html` 此前自带一套深色 token、未引入全局设计系统，叠加文字对比度靠零散 text-shadow，视频加载失败仅改提示文案（黑屏）、世界时钟一进来 95 组全铺开。修法：① 新增 `static/css/screensaver-refine.css`，**只**引用 `design-system.css` 的 `:root` 令牌（`--color-primary` / `--color-on-dark` / `--border-radius-card` / `--shadow-card` 等）与 `.ui-card`/`.ui-accordion` 组件类；叠加文字加上下深色渐变 + 阴影（≥4.5:1）；陶土色只作 6px 状态灯。② 新增 `static/js/screensaver-refine.js`（外部同源，绕开 CSP 禁内联脚本）：视频失败降级到 Pexels 真实照片静态封面（`is-degraded`）、提示按钮静置 4s 淡出、角落全屏/菜单浮动按钮、Esc 退出伪待机、世界时钟基准时间常显+列表进 `<details>`、天气线条 SVG 图标。**配图红线：封面全部用站内已有 Pexels 实拍照片，无 AI 生成图。** ③ 断点只用 992/768/576/480，无写死色值、无新增 inline style。守卫：`guard_design_system.py` 已把 `screensaver-refine.css` 纳入 REFINE_FILES、`screensaver.html` 纳入 INLINE_BASELINE=0；两处改动的回滚=删 HTML 里两行 CSS + 一行 JS 引入。 |
| A36 | 🆕 **ChinaJoy 成长史 + Apple 新品两页视觉与信息层级优化**（2026-12-15 三轮确认后落地）：两页均自带旧高饱和色系（紫蓝 `#4f46e5` / 品牌金 `#c9a84c`）、未引入全局设计系统。修法：各新增一对 `*-refine.css`（只引用 design-system `:root` 令牌与 `.ui-card/.ui-accordion/.ui-tag`，断点只用 992/768/576/480、无写死色值）+ 一个外部同源 `*-refine.js`（绕开 CSP 禁内联脚本），HTML 删两行 link + 一行 script 即可整包回滚，正文/数据/链接一字未改。**ChinaJoy**：五阶段宫格→横向滑动时间轴（陶土节点由浅到深、激活态实心高亮、点击同步胶囊筛选）、24 条档案全挂 `.ui-card`、看点>3 条与游戏/品牌>8 个收进折叠、搜索 placeholder 改「游戏名、厂商、主题、年份」、胶囊激活态陶土描边、观众规模横向条重绘为陶土纵向柱状图（2022 留空）、里程碑竖线配手写 SVG 线条图标。**Apple**：概览条改浅灰卡、6 款产品挂 `.ui-card`（起售价陶土标签、看点圆点+细线分隔）、三组条形图统一陶土色、参数表/价格表用脚本转属性行卡片（原表 `ui-hidden` 兜底）、更新流卡片摘要 5 行截断、发售时间轴两关键日期陶土高亮、发展史按年份聚合成折叠时间轴（复用 `.ui-accordion`，原时期折叠 `ui-hidden` 兜底）。**配图红线：零新增图，里程碑图标为手写 SVG 线条（非 AI 生成图）。** 守卫：`guard_design_system.py` 已纳入两份 refine CSS 与两页 inline 基线（chinajoy 20/apple 22）；验收含手机竖屏+桌面双主题、时间轴滑动、卡片折叠、表格转卡、无横向溢出。 |
| A37 | 🆕 **Apple 页产品图/图库图溢出压字修复**（2026-12-15 线上验收发现）：A36 上线后线上反馈产品卡照片显示不全、压住标题。根因=**原页自带样式缺陷**（非 A36 引入）：`.ap-prod-img`/`.ap-shot-img` 固定 `height`（176/156/132px）+ `img{max-height:100%;width:auto;height:auto}`，`max-height` 百分比在 flex 容器里对带内在宽高比的 `img` 失效，图片按宽度撑到 277px、向上溢出 73px 盖住产品名。修法：在 `apple-refine.css`（只本页引入，天然隔离、不动全局 img）追加页面级规则——容器 `display:block;height:auto;aspect-ratio:16/10;box-sizing:border-box;overflow:hidden`，图片 `width:100%;height:100%;max-height:none;object-fit:contain;object-position:center`，等比完整显示不裁切不溢出；图库横滑容器 `overflow-x:auto;-webkit-overflow-scrolling:touch`、父级不截断；本页悬浮 back-to-top 半透明下移、`body{padding-bottom:80px}` 避让；条形图 `.ap-bar-row` 从 grid 改 flex（左标签 `flex:0 0 88px` 不收缩、右条形 `flex:1;min-width:0`）。验收：375/390 手机+桌面 1440 三视口，产品图/图库图 `overUp=0` 无溢出、`contain` 完整、无横向溢出，条形图标签不压条形，守卫 PASS + 回归 PASS 24/FAIL 0。 |

| A38 | 🆕 **全站 196 页自动化巡检 + 悬浮按钮遮挡修复**（2026-12-15）：从线上 sitemap 枚举 196 页，agent-browser 真实线上渲染，390/1440 双视口逐页检测（横向溢出、图片变形/裁切/超视口/超出父容器、页面留白、悬浮按钮遮挡），另对 67 个含 `max-height:100%` 的同模板页做增强溢出检测。结果：全站图片/溢出类问题 **0**（apple 已于 A37 修复；console 等 67 页 `max-height:100%` 因父级 flex-row + align-items:center 渲染正常，属虚警，无需改）。唯一确定 bug：9 页（bookmarks/console/global/guanghui/pitfalls/search/tag/tags/zisha）`padding-bottom:0`，滚到底时悬浮 back-to-top 按钮压住页脚版权文字（实测重叠 35×29px，对照 about/tools/weather 零遮挡）。修法：新增 `css/safe-bottom.css`（仅 `body{padding-bottom:120px}`），5 个 static 页在 `</head>` 前加 link、4 个 Hugo 页在 `head.html` 按 `.RelPermalink` 条件引入；产物实测仅命中这 9 页、不误伤其余 187 页。回归：本地复测 9 页遮挡文字数归零、底部空白合理，守卫 PASS + audit_regression PASS 24/FAIL 0（A5/A22 全过）。 |

| A39 | 🆕 **全站系统性视觉与体验优化（P0/P1/P2 一次落地）**（2026-12-15）：基线问题=①静态页与 Hugo 页两套外壳，部分正文页缺面包屑；②`tags.html` 只有裸标签云、无分组与筛选，结果页标签不可点；③辅助灰 `#999` 对白底仅 **2.85:1**、旧金 `#957425` 仅 **4.09:1**，均不达 4.5:1；④只有 9 页有底部避让，其余页悬浮按钮仍可能压页脚；⑤47 张图缺 `width/height`、9 张缺 `loading`，首屏无 `fetchpriority`；⑥万年历整年视图在手机端挤压；⑦页脚缺统一更新日志入口。修法：新增 `static/css/site-ux.css`（令牌归一化：浅底 `#FAFAFA`、陶土 `#A65E3F`、辅助灰提到 `#6B6B6B` 5.33:1；统一 `:focus-visible`、面包屑横滑、搜索按钮、卡片节奏、状态标签、横滑渐隐、日历折叠、页脚更新行）+ `static/js/site-ux.js`（面包屑兜底、见底隐藏回到顶部、日历包 details、横滑提示、标签可点、图片优先级兜底）；重写 `static/js/tag.js` 为分组标签云 + 即时筛选 + 可点标签 + `?tag=` 兼容；新增 `scripts/site_ux_inject.py`（幂等，208 个 static 页补 design-system + site-ux 引用、面包屑、页脚更新行、图片 width/height/loading/fetchpriority），并在 `deploy.yml` 所有生成器之后、响应式图片包裹之前重跑；Hugo 侧改 `head.html` 与 `footer.html`。**三个必须记住的坑**：①相对路径前缀必须从 `static/` 算，不能从仓库根算，否则根级页写成 `../css/` 断链；②`site-ux.css` 用的 `var(--space-*)` 依赖 design-system.css，必须先给所有 static 页补上该样式表；③`app.js` 运行时注入的 `body.has-secnav{padding-bottom:52px}` 与 `body.lx-has-btt` 同特异性且后加载，必须用 `html body.lx-has-btt{...!important}` 才能稳定留出 120px。回归：注入器二次运行 0 改动；本地 390/1440 渲染验证面包屑、搜索入口、标签页 47 标签 13 分组、日历手机默认收起而桌面展开、卡片白底 16px 内边距、见底按钮 opacity=0、焦点 outline 2px 陶土色、全站横向溢出 0；守卫全绿 + audit_regression PASS 24/FAIL 0。 |

| A40 | 🆕 **JSON 展示文案引号残留导致产物审计失败**（2026-12-15 全站优化部署前发现）：`audit_live_artifact.py --root public` 在「正文引号」段报 4 个 JSON 文件 BAD（`static/changelog.json`、`static/data/changelog.json`、`static/data/changelog-feed.json`、`static/data/global.json`），退出码 1——三处是 changelog 文案里的中文弯引号 `“舔屏幕”`，一处是科技动态人名别称 `“Sam”`。根因：CI 的 `unify_quotes.py --ci` 只归一 HTML 可见文本节点，JSON 数据里的展示文案无人管，自动化写稿时偶发带回弯引号即会卡住整站部署。修法：只做字符级归一 `“X”` → `「X」`，共 5 处，不改任何事实、数字、链接或数据源。回归：`hugo --gc --minify` 重建后 `audit_live_artifact.py` 从「有真实缺失 ❌」转「全绿 ✅」；A23/A5/A22 等守卫保持全绿。 |

| A41 | 🆕 **高德地图第三方 logo 缺尺寸导致 CLS 风险**（2026-12-15 线上全站巡检发现）：`ev-charge.html` 巡检报 1 张可见图无 `width/height`，定位为高德地图组件运行时注入的 `webapi.amap.com/theme/v2.0/logo@1x.png`（73×20），不在源码 img 里，静态注入器扫不到。修法：`site-ux.js` 的页面标识补 `ev-charge`，`site-ux.css` 加作用域规则 `body[data-lx-page="ev-charge"] img[src*="webapi.amap.com/theme"]{width:73px;height:20px;object-fit:contain}`，不动全局 img、不动高德脚本。**教训：第三方组件运行时注入的图片，源码级注入器覆盖不到，必须补渲染后巡检 + 作用域 CSS 兜底。** 回归：线上 390/1440 复测该图已有固定比例，页面级横向溢出 0。 |

| A42 | 🆕 **线上截图暴露旧高饱和红 / 金 / 蓝未收敛 + 标签筛选标签换行**（2026-12-15 全站优化线上验收）：`console-switch.html` 的 `.qsv`（1.4亿+/720p/¥299）仍是 `#E60012` 高饱和红，`.year-badge` 是红→粉渐变；`apple.html` 的 `.ahub-card` 用 `#c9a84c` 金 / `#5ac8fa` 蓝作激活与描边，违反「陶土强调、禁高饱和红蓝金」；`tags.html` 手机端「筛选标签」四字被挤成两行。修法：在 `site-ux.css` 增加页面作用域规则（console KPI/徽章改 `var(--color-primary)`；apple 两卡 `--c/--cf` 改陶土、激活态文字改 `--color-on-primary`），`site-ux.js` 页面标识补 `apple`；`.lx-tag-search span` 加 `white-space:nowrap`。不动全局 img/a/p、不动文案数据。**教训：自动化判据（溢出/坏图/遮挡）全绿≠视觉合规，必须再看真实截图逐屏目检旧页残留的品牌色；且原页 `.console-detail-hero .qs .qsv` 特异性 0-3-0 高于初版覆盖选择器 0-2-1，必须写全祖先链才能生效。** 回归：线上截图复核无高饱和色块、标签筛选单行显示。 |

| A43 | 🆕 **新闻「热门」标签高饱和红残留**（2026-12-15 线上配色扫描发现）：marvel / zisha 等板块 `.news-tag.hot` 仍用 `var(--tag-hot)`＝`#F87171` + 红底，违反克制陶土基调。修法：`site-ux.css` 把 `--tag-hot` 重定向到 `var(--color-primary)`，并给 `.news-tag.hot` 加陶土描边/浅底；不改任何标签文案与筛选逻辑。**教训：老页面有大量通过全局变量上色的语义标签，改变量比逐页改选择器更彻底，也更容易一次覆盖全部板块。** |

| A46 | 🆕 **apple 过时文案 + 发售时间轴静态高亮修复**（2026-12-15 用户确认「要补」）：核验发现 apple.html「核心参数」小标题下仍是「表格可左右滑动」，但表格早已转属性行卡片；发售时间轴在 apple-refine.js 里写死 9/18+10/23 加 `is-key`，不随当前日期变。修法：文案改「参数已整理成属性卡片，逐项对照更清楚」；时间轴改为解析节点「X 月 X 日」文本按当前日期判定——已过 `done` 灰显、未到期 `is-key` 陶土高亮，并加跨年兜底（节点晚于今天 >180 天判为去年档期）。**教训：日期型状态标签必须按当前时间计算，禁止写死具体日期；mock Date 到 9/15 实测未到期 3 节点高亮、已过 3 节点灰显，当前 12/15 全灰符合语义。** 回归：node -c 语法通过、守卫/版本/audit_regression PASS 24/FAIL 0，本地+线上无回归。 |

| A48 | 🆕 **车机摄像头能开、模型在跑，但手势栏一直「—」/树不动**（2026-12-22 龙兄特斯拉车机二测）：面板状态在「把手放进来/识别中」间变化=摄像头有帧、模型在跑，但 classify 判不出手势。根因：车机摄像头拍到的手角度偏、关键点没那么标准，原判定要求 4 指全伸直才算 open（张掌），车机很难满足。修法：张掌判定 `ext>=4` 放宽到 `ext>=3`；三项检测置信度 0.5→0.3；版本号 → `20261222c`。**教训：车机/广角摄像头下手部关键点不如手机清晰，手势阈值要留冗余；区分「模块加载失败」(A47) 与「识别不到手势」(本条) 两类症状——前者报错弹窗，后者状态在变但手势栏—。** 改动只在 christmas-tree.js 阈值与判定，守卫 PASS。 |
| A49 | 🆕 **车机点按钮全部无反应（不报错、不弹窗）**（2026-12-22 龙兄三测）：3D 树正常但 6 个按钮点了像没点。根因不是脚本报错，而是按钮依赖车机定制浏览器禁用的原生能力——`window.prompt`(名字)、`navigator.clipboard`(分享)、`requestFullscreen`(全屏)、`<input type=file>`(挂照片)，静默失败且无反馈。修法：全部改为页面内自实现（自定义弹层输入/链接展示+复制/CSS 全屏兜底/选文件失败提示），统一按压反馈与 toast；手势去掉预览小窗改轻提示胶囊，保留离屏 canvas 驱动车机解码。**教训：车机页面禁止依赖 window.prompt/alert/confirm、clipboard、Fullscreen API、file picker 等原生弹窗与系统能力，一律页面内自实现并给可见反馈。** 版本号 → 20261222f，守卫 PASS。 |
| A50 | 🆕 **树色切换点了没变色 / 刷新后两个色卡同时高亮**（2026-12-24 全功能模拟发现）：修 A13 时把 `:root` 变量定义连同 `filter:hue-rotate(var(--xm-hue))` 一起改成了写死 `hue-rotate(0deg) saturate(1)`，JS 写 `--xm-hue/--xm-sat` 后 CSS 根本不引用 → 4 款树色完全失效；另 UI 脚本恢复上次树色时 `btns[idx].click()` 之后又无条件 `btns[0].classList.add('on')` → 两个色卡同时亮。修法：CSS 改 `var(--xm-hue, 0deg)` / `var(--xm-sat, 1)` 带 fallback 引用（不在 `:root` 定义，避开 A13 撞车判定）；恢复逻辑改 `if(idx>0) btns[idx].click(); else btns[0].classList.add('on')`。**教训：修守卫撞车时不能把 CSS 对变量的引用一起删掉；模拟测试必须读 `getComputedStyle` 确认滤镜实际生效，不能只看 JS 变量值。** |
| A51 | 🆕 **挂照片功能被 CSP 挡住**（2026-12-24 全功能模拟发现）：本页 `img-src` 白名单无 `blob:`，而照片逻辑用 `URL.createObjectURL(f)` 生成 blob URL 加载图片，被浏览器安全规则静默拦截，只弹「这张图片读不出来」。修法：本页 CSP `img-src` 补 `blob:`（仅本机内存里用户所选图片，不联网）。**教训：凡用 createObjectURL 生成图片/媒体，CSP 的 img-src/media-src 必须含 blob:；静态图片上传功能要真造一个 File 触发 change 事件模拟验证，不能只检查按钮绑定。** |
| A55 | 🆕 **烟花炸裂不够震撼**（2026-12-24 龙兄反馈）：原 2D 烟花只有 40–120 个小圆点、无闪光/冲击波/拖尾/二次裂变，握拳只放 1 束、松拳 3 束，3D 树炸开扩散仅 5–12 单位。升级：2D 层加爆心径向闪白 + 扩张冲击波双环 + 三层粒子（外圈高速带拖尾光丝并 28% 中途二次裂变 / 内圈亮芯 / 慢落金星余烬）+ 尾段闪烁 + 更慢擦除留光丝；3D 着色器炸开扩散 8–19 单位、点放大 1.55 倍、增亮 1.45 倍；握拳 3 束+3D 星火、松拳 5 束满天礼花、比耶补 2 束兑现文案、点击画布加大；泛光强度 clamp 1.95 防过曝；粒子上限 2800 护车机性能。**验证：桌面 1440×900 与手机 390×844 截图目检，手势稳定化/全按钮/控制台 0 错误回归通过。** 版本 20261224e，审计 PASS 24/FAIL 0、产物全绿。 |
| A53 | 🆕 **手势能识别但「接触不良」式断续**（2026-12-24 龙兄反馈）：`detectHands` 每 38ms 把 `classify` 结果逐帧硬覆盖到 `handState.gesture`，漏检 1 帧即归 `none`、手指在临界角度时帧间在 open/point/fist 间反复横跳 → 树一卡一卡回弹、松拳烟花与比耶音乐反复触发。修法：`classify(lm, prev)` 加滞回（保持旧手势用宽松阈值 0.96/0.44，进入新手势用严格阈值 1.10/0.32）；连续 2 帧确认才提交；漏检 420ms 宽限内保持上一手势与手掌位置；重复视频帧不重复推理（>220ms 兜底）；连续 6 次异常真降级 CPU；松拳/握拳/比耶触发加 1.4–1.8s 冷却；UI 文本去重。**教训：摄像头手势不能逐帧裸用分类结果，必须做「确认 + 滞回 + 漏检宽限 + 触发冷却」四层稳定化；验证要按真实时间逐帧注入 21 关键点并让 rAF 跑起来，同步块内连调看不出 3D 驱动与冷却。** 版本 20261224d，审计 PASS 24/FAIL 0、产物全绿。 |
| A58 | 🆕 **手势识别卡顿、不准确**（2026-12-25 龙兄反馈，三轮确认后改）：根因五处——① 每帧把摄像头画面画到 336×252 离屏 canvas 并带 shadowBlur 发光描边（结果从不显示，纯耗性能）；② 摄像头 640×480 远超 hand landmarker 224×224 输入；③ 21 个关键点零平滑，抖动直接进分类与 palm/pinch；④ 固定 38ms 节流 + 2 帧确认 + 200ms 触发，慢帧下端到端延迟 400ms+；⑤ 分类靠指尖/指根距离比，手掌倾斜透视易误判。修法（版本 20261224h）：删除离屏画布与描边（仅留 2×2 像素 / 220ms 极简保活以维持车机解码）、摄像头降 320×240@24fps、自适应推理间隔（按实测 detectForVideo 耗时 26–90ms 动态调节，慢设备让出主线程给 3D）、21 关键点自适应低通（取全点最大位移调 α：静止强平滑、快移/换手势即时跟手）、判手势改「关节弯曲角为主 + 指尖距离为辅」、按时间确认 40ms + 连续动作用即时识别零等待 + 瞬时动作稳住 100ms。实测握拳端到端延迟 196ms（原 400ms+），真机模型加载 detectCost≈33ms 自动调间隔≈49ms。**教训：实时手势的卡顿常是「看不见的每帧绘制 + 固定节流 + 帧数确认」叠加，准确性要靠关键点平滑与抗透视判据，不能靠一味提高置信度或加长等待；定时生成的板块 JSON 仍会带弯引号挂 CI，push 前必跑产物审计（本次 console-news.json「沙漠」）。** 7 组全场景 + 延迟 + 旧稳定化/全按钮/手机/真模型/审计全过，控制台 0 错误。 |
| A59 | 🆕 **车上多人时手势被副驾/后排抢走**（2026-12-25 龙兄反馈「车上坐了几个人识别就不准了，能不能只识别主驾驶的那只手」，三轮确认后改）：根因 `numHands:1` 只取 `res.landmarks[0]`，模型按检测置信度排序返回最清晰/最近的一只手，谁离镜头近谁就抢控制权；旧 `inZone` 仅排除画面边缘，无主驾概念。修法（版本 20261224i）：`numHands:3` 同时检出多手，新增 `pickOwnerHand` 先等主驾举一次手（连续 3 帧稳定）锁定位置/大小/左右侧，之后只接受与锚点位置（dx≤0.30、dy≤0.45）和大小（0.55–1.75 倍）都匹配的手，锚点慢跟随（0.06）防被别人带跑；只看到别人手时保持主驾最后状态、提示「等主驾出手 · 其他乘客的手不响应」，绝不接管；点手势按钮可重新举一次手换主驾/换侧；`resetOwner` 统一重置。测试钩子 `detect` 支持多人手数组；**踩坑：测试钩子用 `Array.isArray(forcedLm)` 判断多人数组，会把单手 21 个关键点误判成多手列表，必须判断 `Array.isArray(forcedLm[0])`。** 多人抢手/主驾离开/主驾回来/换侧重定/主驾跟手 + 旧 7 组/延迟/按钮/手机/真模型/审计全过，控制台 0 错误。 |
| A60 | 🆕 **手势「一点都不丝滑」（识别阻塞主线程 + 三层低通滞后）**（2026-12-25 龙兄反馈，三轮确认后改）：根因三处——① `detectForVideo` 在主线程 `animate()` 里同步跑，实测 40–50ms/次、每 ~55ms 一次，直接打断 3D 渲染；② 关键点平滑 + `s.x` 二次低通 + `theta` 三次低通串联，手停后树继续滑；③ 死区 0.025、单帧限幅 2.6*dt、距离插值 3.2–5.5 导致起步迟钝。修法（版本 20261224j）：新增 `static/js/christmas-tree-worker.js` 后台线程，MediaPipe 模型与推理全部移入 worker，主线程只每 ~50ms 传一张 320×240 ImageBitmap 并接收 21 点坐标；不支持/超时自动退回主线程。踩坑：MediaPipe `vision_bundle.mjs` 内部调用 `importScripts` 加载 wasm，模块 worker 禁用它，必须用**普通 worker**（`new Worker(url)`，内部仍可 `await import()` 加载 ESM）。识别节奏均衡 15–20 次/秒（按 worker 实测耗时自适应 50–80ms，`busy` 防堆帧）；`smoothLandmarks` 改按时间常数低通（静止 τ≈85ms、快移 τ≈18ms），删掉 `applyHand` 的二次/三次低通、死区降 0.008、限幅升 12*dt、补间 dt*28、缩放跟随 dt*16；测试钩子加 `hands.sim` 隔离后台回包。实测 worker 模式 detectCost≈43ms / 间隔 51ms（≈19.6Hz），主线程帧间隔中位 16.7ms / p95 16.8ms（满 60fps，零阻塞）；旧 7 组/多人主驾/延迟 189ms/按钮/手机/审计全过，控制台 0 错误。**线上补充（版本 20261224k）：首次下载 wasm+模型约 10MB，慢网可能 30–60 秒，initWorker 的 25s 超时会误判「不支持」并退回主线程，已放宽到 120s；上线后必须确认 perf().mode === 'worker'，不能只看页面提示「识别中」。**最终定版（版本 20261224o，commit 3c0aa37cb）：加 worker 启动轨迹 boot/import/wasm/model 定位到卡在 `createFromOptions`；实测线上 CDN 下载速率仅 ~62KB/s，wasm 8.3MB + 模型 7.5MB 首次需 3–4 分钟，25/45/120s 超时全属误判且重试会中断下载。定为 worker 固定 CPU delegate（不抢 3D 显卡，本地 detectCost≈48ms/间隔 54ms≈18.5Hz）、worker URL 带 `?v=` 绕缓存、超时 360s 且只在明确报错时回退主线程。线上终验：mode=worker、workerReady=true、detectCost≈83ms/间隔 80ms、主线程帧间隔中位 16.7ms/p95 16.8ms（满 60fps），多人主驾/7 组手势/按钮/审计全绿、控制台 0 错误。** |
| A57 | 🆕 **手势「不够智能」：绝对映射跳变 + 识别粗糙 + 易误触发**（2026-12-24 龙兄反馈，三轮确认后改）：旧版 `applyHand` 把手掌绝对位置直接映射到 theta/phi、把 pinchNow 直接映射到固定距离，手一进画面树就跳到对应角度/距离，停手还锁死角度；分类只看指尖/指根距离比，半握、侧对、太远都容易误判；瞬时光照帧就放烟花切音乐。修法（版本 20261224g）：① 相对增量控制——起手取锚点，手掌移动多少树转多少、微抖死区 0.025、单帧限幅、停手即停；捏合以起手间距为基线连续收放（收拢推远/张开拉近）；手离开 1.2s 后才恢复自转。② 分类升为「指尖距离比 + 关节伸直度」双判据，捏合优先于握拳、比耶要求两指张开，加手大小/画面有效区/手掌正对度质量评分，边缘或太远的手不驱动并给引导提示。③ 瞬时动作（握拳炸开/松拳礼花/比耶音乐）必须稳住 200ms + 手在有效区 120ms 才触发，松拳礼花只认「稳稳握过拳」后的松手，漏检回弹不算。④ 手势胶囊改显示动作意图（「跟手转动中」「捏合缩放中」等）。**教训：手势操控要用相对增量而非绝对映射，且瞬时动作要「保持确认」；验证需按真实时间逐帧注入 21 关键点并让 rAF 跑起来。** 7 组新场景 + 旧稳定化/全按钮/摄像头模型加载/手机视口/离线审计全过，控制台 0 错误。 |
| A56 | 🆕 **2D 烟花「炸裂太假」，升级为真实 3D 空间烟花**（2026-12-24 龙兄反馈）：原烟花画在贴在屏幕上的 2D 画布（`fx`），转动视角时视差为零、像贴图，且爆心闪光/冲击波都是平面圆环。改为全部迁进 Three.js 场景：`MAX_FW` 3200（手机 1900）动态粒子池 + 球形 3D 爆裂（带轻微不对称、分主爆裂/亮芯/慢落余烬/二次碎星四类）+ 3D 升空弹（从树底沿抛物线飞到目标点再炸）+ 3D 线段拖尾（近长远短、随视角透视变化）+ 程序化爆心光晕 Sprite + 三轴互相垂直的立体冲击波圆环；深度测试开启，树可遮挡后方烟花；隐藏 `#fx` 并保留 `firework()` 兼容包装。**验证：桌面 1440×900 与手机 390×844 截图目检，握拳/松拳/手势稳定化/全按钮/控制台 0 错误回归通过。** 版本 20261224f，审计 PASS 24/FAIL 0、产物全绿。 |
| A54 | 🆕 **今早自动生成的 `static/marvel-news.json` 含中文弯引号导致 CI 产物审计失败**（2026-12-24 发布前产物审计发现）：`news[6].content` 里 `“Dunesday”` 触发 `audit_live_artifact.py` JSON 值禁引号规则（该脚本接入 deploy.yml）。改为 `「Dunesday」`（纯格式，不改事实）。**教训：push 前除了 `audit_regression.sh`，必须跑 `hugo --minify && audit_live_artifact.py --root public`，定时任务当天新写的 JSON 也可能带引号把 CI 弄挂。** |
| A52 | 🆕 **手势识别完全不驱动树（真正根因）**（2026-12-24 龙兄反馈「手势根本没用」）：`detectHands` 只写 `hands.label`，而 `applyHand` 读的是 `handState.gesture`（初值恒为 none，只有调试钩子 `simHand` 会写它）→ 模型正常识别、面板显示「张掌」，但树纹丝不动。伴随问题：握拳时拇指贴食指，原 `pinch<0.42` 优先判定会把握拳误判成捏合；`detectForVideo` 异常被静默吞掉。修法：`detectHands` 识别/无手分支同步写 `handState.gesture`；先判 fist 再判 pinch；手指伸直阈值 1.08→1.04、捏合 0.42→0.36、ext>=2 即算张掌（victory 优先）；转动幅度放大；轻提示区分「没看到手 / 看到手了·张开手掌」。**教训：识别结果到驱动逻辑之间必须做端到端验证（注入真实手部 21 关键点走完整 detectHands→applyHand→state），绝不能只测模块加载或面板文字，更不能靠 simHand 调试钩子代替真实链路。** 版本 20261224c，审计 PASS 24/FAIL 0。 |
| A47 | 🆕 **静态子页 JS 里 vendor 相对路径 → 车机/浏览器动态 import 加载失败**（2026-12-22 龙兄特斯拉车机实测手势圣诞树截图报 `Failed to fetch dynamically imported module: https://longxiong.vip/js/vendor/christmas-tree/mediapipe/vision_bundle.mjs`）：根因——外置 JS 位于 `/js/christmas-tree.js`，其内部写的 `./vendor/...` 被浏览器按「JS 文件所在目录」解析成 `/js/vendor/...`，而依赖实际在站点根 `/vendor/...`（three.min.js 写在 HTML 里用根相对路径故正常，只有 JS 内的动态 import / wasm / model 三处中招）。修法：3 处统一改成**站点绝对路径** `/vendor/christmas-tree/...`，并 bump `?v=20261222b` 强制刷新缓存。**教训：写进外置 JS 的资源路径一律用 `/` 开头的站点绝对路径，别用 `./`——`./` 的基准是 JS 文件目录不是页面目录；本地验证必须在「页面地址」真实点按钮触发加载，不能只 fetch 相对路径（我第一次就是只 fetch 相对路径、当时基准是页面根，误判通过）。** 回归：本地点手势按钮无模块加载错误、mjs/wasm/task 全 200、audit PASS 24/FAIL 0。 |
| A45 | 🆕 **硬编码高饱和色最后一轮收敛**（2026-12-15 线上三视口目检收尾）：首页 `.lx-node.is-soon .cd-num` 倒计时金 `#e8b84b` 因选择器 0-3-0 高于初版 `body[data-lx-page=other] .cd-num`（0-2-1）未被覆盖；console 页内联 `#e60012` 的 `.nav-prev-next a`/`.detail-section h2` 左边框/`ul li::before`/`.game-card .game-year` 仍是高饱和红（涉及 32 个主机页）；marvel `.mv-bo-card` 淡红底 `rgba(226,54,54,.10)`。修法：在 `site-ux.css` 按页面作用域写全选择器链，倒计时三态统一陶土、主机页四类红色元素改陶土、票房卡改陶土浅底+陶土描边。紫砂页 `<strong style="color:var(--gold)">` 用克制暗金语义色（#a68a3c）且为内联样式难安全覆盖，保留。**教训：变量重定向 + 一轮作用域覆盖后，仍必须对内联 `<style>` 硬编码色做第三次渲染后扫描；特异性不足时按真实 DOM 写全祖先链。** 复测：首页/漫威高饱和元素归零，主机页剩 `--color-primary` 深陶土（导航品牌字/邮箱），属可接受色系。 |

| A44 | 🆕 **旧全局变量携带的蓝 / 金 / 红旧配色遗留**（2026-12-15 线上配色扫描）：全站代表页仍出现 `--blue-light:#286AA8` 蓝链接、`--gold-soft:rgba(201,168,76,…)` 金底、console `.game-year` 红、日历节气/节日蓝红标签、漫威星级金、首页 `.cd-num` 金。修法：`site-ux.css` 把 `--blue/--blue-light/--gold-soft/--cinnabar-soft` 全部重定向到陶土令牌，并按页面作用域改上述四类硬编码元素。**不碰 ev-sales 的涨跌红绿语义色**（用户金融习惯约定，且未高饱和刺眼）。教训：变量重定向能一次清掉大量老页面的语义色，但仍要对「硬编码颜色 + 高特异性选择器」做一轮渲染后扫描；作用域规则必须按真实 DOM 路径写全（console 游戏年份在 `.detail-section .game-grid` 内，不在 hero 内），且页面标识要覆盖 marvel/tesla/zisha 才会生效。 |

| A24 | 🆕 **漫威票房「展示字段」回潮**（2026-11-16 全站审计发现）：11-13 刚把 `movie.status` 压成 67 字单行、`boxOffice.china` 删掉内部对账说明，11-15 自动更新又写回 119 字（塞进「索尼冲奥概率 0.46%」「12/4 北美加长重映版」附加从句）、china 重新混入「猫眼实时 14.97 亿为分账口径差异、不采用」——后者是把**内部对数话术显示给访客**，与 11-13 修的 note 同类。根因：自动化提示词的「一行/禁附加从句」规则**文本还在**，但只靠 LLM 自觉遵守、无技术强制，某次执行没遵守即回潮。判据：`status` ≤80 字/无分号或竖线拼接/无附加从句词（冲奥/重映/加长/数字版/实体版/概率/定档…）/句号结尾；`boxOffice` 四字段禁内部对账话术（不采用/分账口径差异/单源快照/本站…）、禁换行。长文流水只许留 `milestones`/`note`/`sources`（页面已隐藏，JSON 留底） | `static/marvel-boxoffice.json` | `guard_marvel_status.py`（CI + `.githooks/pre-commit` + `audit_regression.sh` A24；带 `--selftest` 正反自证） |

| A25 | 🆕 **天气显示不稳 + 主题首次闪变**（2026-11-18 龙兄反馈「各板块天气不能正常显示、白天黑夜切换不正常」）：① 天气 100% 依赖境外 Open-Meteo，实测连续6次加载1次显示 `--°`（约1/6概率超时）→ 新增 `fetch_weather_snapshot.py` 服务端抓快照写 `static/data/weather-snapshot.json`，前端 app.js/site-bundle.js/js-src 改为「快照打底+实时覆盖+失败保留快照」，彻底消除 `--°`；预留高德 AMAP_KEY。② 防闪白内联脚本按「小时」判断、app.js 按「系统偏好」判断，两套打架致首次加载闪变 → `sync_theme_flash.py` 统一 182 个页面为系统优先；CSP 哈希已重算注入。守卫 `guard_weather_theme.py`（CI/pre-commit/A25 三处接入，带自证）。三条二米自动化加「每班刷新天气快照」步骤。 |
| A27 | 🆕 **核验日期/最后更新陈旧**（2026-11-23 龙兄抓图「数据不可能是 9 月的」）：GTA6 详情页「资料说明」写「数据截至 2026-09 核验」，但游戏 11-19 发售、页面刚更新——日期自相矛盾。根因 `build_game_pages.py` 模板原 2026-08 被早年「全站体检」批量改成 09 后再无人维护。修正 GTA6 两页为 2026-11；发现全站另有 162 页「最后更新：2026-10-11」批量戳、10 页 2026-08-06（herbs）——**不一次性改**（多数页面并未真在 11 月更新，强改＝造假日期）。新增 `guard_stale_dates.py`（带 `--selftest`）：严格页 GTA6 两页戳 >45 天阻断，其它页 >90 天只提示；apple 特定数据日期天然不误伤。接入 pre-commit + CI + A27。以后「全站内容定期查最新日期」的底座。 |
| A28 | 🆕 **来源核验日被 CI 回填成装饰性假日期**（2026-11-23 排查 CI 部署失败连带发现）：A27 之后把 72 页改成真实来源日 `2026-08-07`、98 页去掉假戳，但 CI 的 `sync_update_time.py` 按 git 提交日回填——批量提交当天把 72 页全刷成 `2026-11-23`（updates.json 12 板块同样中招），等于推倒「去伪存真」成果、正是龙兄反对的装饰性时间戳。修法：72 页 `update-time` 元素打 `data-source-verified` 标记；`sync_update_time.py` 回填时识别该标记并跳过（静态日期 + 动态 span 兜底两处）；新增 `guard_source_date.py`（复用回填脚本判据、带 `--selftest`）校验标记合法且判据同源。接入 pre-commit + CI（在 sync 步骤**之后**复核）+ A28。另修 `fetch_ev_model_sales.py` 免责声明里的英文直引号——CI 每次重抓都会写回 JSON、触发页面骨架审计拦截，这是本轮部署失败的直接根因。 |
| A29 | 🆕 **彩票开奖数据停更 + 假时间戳**（2026-11-24 龙兄「看看彩票板块的数据更新的对不对？」）：旧源 `api.huiniao.top` 是第三方聚合，11 月中旬停更（双色球卡在 2026130 / 11-12，大乐透 / 福彩3D / 排列3 卡在 11-14）；`lottery-refresh.yml` 每天照跑、把四个 JSON 的 `updated` 无条件写成运行当天，页面显示「最近更新 11-24」而号码是两周前的。修法：① `fetch_lottery_history.py` 改用**官方源**——福彩 `cwl.gov.cn` findDrawNotice（ssq / 3d）、体彩 `webapi.sporttery.cn` getHistoryPageListV1（大乐透 85 / 排列3 35），增量合并本地全量历史、官方为准纠错；福彩3D/排列3 的百十个位保序不排序。② `updated = meta.last = draws[-1].d`（真实开奖日），官方源距今 >7 天拒绝写入；无新增则字节不变、不触发无意义部署。③ 补齐 4+4+9+9 期，最新为双色球 2026134(11-22)、大乐透 26134(11-23)、福彩3D 2026313(11-23)、排列3 26313(11-23)。④ 新增 `guard_lottery_freshness.py`（带 `--selftest`）：三处日期一致、历史升序/期号唯一/号码范围合法、距今 ≤7 天。接入 pre-commit + deploy.yml + lottery-refresh.yml + A29。⑤ **同日二次事故**：官方体彩接口 `webapi.sporttery.cn` 的安全策略拦截 GitHub 海外服务器 IP（本地国内网络正常），11-24 晚定时任务在「拉取最新开奖并打包」失败飘红。修法：体彩数据加**中彩网备用源**（`jc.zhcw.com`，281 大乐透 / 283 排列3，号码与官方逐期交叉核对一致），官方源被拦自动切换；任一源都不可用时**只跳过该彩种、保留原数据、退出码 0**，不写半成品、不阻断其它彩种，是否真过期继续由新鲜度守卫判定。 |

| A4b | 🆕 **CSP 内联脚本被静默拦截**（2026-12-28）：strict CSP 的 `script-src` 靠 `sha256-` 白名单放行内联脚本，站点搜索/灯箱/分享/更新日志四个功能因此**从未加载过** —— 页面不报错、控制台只在 `securitypolicyviolation` 里留痕。根因：`head.html` 里那段延迟加载器内联体含 `{{ .Site.BaseURL }}`，渲染后哈希随域名/协议/端口漂移，永远对不上；另有 `ask.html` 的 CSP 被截断丢了 9 条指令、`checkin/index.html` 与 `global.html` 干脆没有 CSP、`offline.html` 的「重试连接」按钮用了内联 `onclick` 被拦 | `layouts/partials/head.html`、`static/js/deferred-loader.js`、`static/offline.html`、`static/js/offline-retry.js`、208 个静态页 | `guard_csp_hashes.py`（逐页比对可执行内联脚本哈希与本页白名单）+ `verify_csp_headless.cjs`（真实浏览器验证全站零拒绝）+ `repair_csp_meta.py` |
| A4c | 🆕 **`<a>` 套 `<a>`（HTML 规范违规）**（2026-12-28）：console.html 品牌卡的脚注 `<a href="#sources">` 嵌在卡片自身的 `<a>` 里。浏览器执行 adoption agency algorithm，把外层 `<a>` 提前闭合并**复制**一份 → 卡片里的 `.card-desc`/`.card-specs` 被甩到卡片外变成 grid 里的独立格子，**索尼、世嘉两张卡在页面上被撕成三块**。这类畸形 DOM 不报控制台错，只能靠规范检查发现 | `static/console.html` | `guard_nested_anchor.py`（全站文本扫描，带 `--selftest` 正反两向自证；pre-commit + audit A4c）+ `fix_console_card_links.py`（卡片链接化写法参考） |
| A4d | 🆕 **构建期预渲染产物与源不一致**（2026-12-28）：板块页的新闻区块与卡片墙折叠态改成**构建期预渲染进 HTML**（首绘即最终态，消除 JS 接手时的 0.4s `grid-template-rows` 动画位移）后，仓库里的 static 页与 `*-news.json` / 折叠判定之间就有了「谁新谁旧」的关系。JSON 更新了但没重跑预渲染，线上就会拿旧内容 | `static/*.html`（9 个新闻页 + 10 个折叠页） | `prebuild_news.py --check` + `prebuild_collapse.py --check`（audit A4d/A4e）+ `verify_collapse_prebuild.py`（真实浏览器按 JS 规则重算一遍，与预渲染结论逐字段比对） |
| A38 | 🆕 **移动端 CLS/LCP 超标：JS 接手前容器是空的**（2026-12-28）：板块页「每日自动更新」容器内联 `display:none`、内容等 JS fetch 完才注入，展开还带 0.4s 动画 → console.html CLS 0.2509、zisha 0.2809（限值 0.1）。**定位靠消融实验**：拦掉 `auto_news_loader.js` 后 CLS 掉到 0.0089，拦 `auto-collapse.js` / `page-reveal.js` 均无变化 —— 三次差点判错元凶，最后靠「拦掉某个脚本再测一次」定案。修法见 A4d。改后 console CLS 0.0002 / LCP 2.41s / Perf 96，zisha CLS 0.0521 / LCP 2.63s / Perf 95 | `static/js/auto_news_loader.js`、`static/js/auto-collapse.js`、`scripts/prebuild_news.py`、`scripts/render_news_html.cjs`、`scripts/prebuild_collapse.py` | Lighthouse（移动端 4x CPU 节流 + slow 4g + gzip 同源）+ `verify_collapse_prebuild.py`；**预渲染的渲染逻辑必须复用站点自己的 `renderNews`**，另写一套必然与运行时不一致 |
| A61 | 🆕 **移动端 CLS 超标：运行时才填的静态数据区块**（2026-12-28 第二轮）：上一轮靠**逐页手测**找 CLS 问题 —— 手测必然漏页。新写 `audit_cls.py` 把全站 **212 页**一次性真跑浏览器量 CLS/LCP，直接抓出 4 页超 0.1 限值：`apple.html#tab-hist` 0.9466、`global.html` 0.4394、`status-history.html` 0.4066、`ev-charge.html` 0.2663。其中 3 页根因同类：**容器首绘是空的**，内容等 JS 取到数据才注入，注入那一刻从 0 高度长到内容全高，把下方全顶下去。修法沿用第一轮的思路：构建期用**真实浏览器**把容器跑起来取 `innerHTML` 原样写回源 HTML —— **不复刻任何渲染逻辑**，运行时那套 JS 重新渲染出的 HTML 与预埋的逐字节一致，DOM 虽被替换但布局一动不动。改后：global 0.0068 / status-history 0.0002 / apple#tab-hist 0.015 / ev-charge 0.0044。**关键取舍**：global.html 的 feed 有 217 条、渲染成 HTML 要 255KB（gzip 157KB），而 `global.json`（gzip 147KB）运行时本来就要下载 —— 全量预渲染会让传输量**翻倍**，与本轮目标背道而驰，故只预渲染真正撑起首屏的三个小容器 + 一个运行时追加的概览盒，gzip 只多 244 字节；脚本内置 `max_bytes` 体积上限守卫防止将来误预渲染大容器。**时区隐患**：status-history 的时间格式原本跟随访客本地时区，而 CI 跑 UTC、本地跑 +08:00，预渲染与运行时会对不上 → 已统一 `timeZone:'Asia/Shanghai'`，浏览器探针也固定该时区。**红线**：龙兄「所有按照时间节点更新的，千万不能有网站改动，就有出错的可能」→ 所有新守卫都按「**可以响、但不拦上线**」接线：预渲染找不到浏览器则告警返回 0；CLS 审计排在**部署之后**且 step 级 continue-on-error；`guard_prerendered_blocks.py`（源码级、不需浏览器、毫秒级）本地 A36 硬闸 / CI 复查 | `static/global.html`、`static/status-history.html`、`static/apple.html`、`static/ev-charge.html`、`static/weather.html`、`static/herbs.html`、`scripts/prebuild_dynamic.py`、`scripts/audit_cls.py`、`scripts/guard_prerendered_blocks.py`、`scripts/_browser.js`、`.github/workflows/deploy.yml`、`package.json` | `audit_cls.py`（全站实测，CI 跑固定 12 页清单，`--block-external` 让结果可重复）+ `prebuild_dynamic.py --check`（字节一致性/幂等）+ `guard_prerendered_blocks.py`（A36）+ `verify_news_prebuild.py`（真实浏览器核对新闻区块，判据=容器有没有 inline display:grid） |
| A62 | 🆕 **移动端 CLS 超标：运行时才填的内容块，页尾信息块被一次性顶出视口**（2026-12-28 第三轮）：`static/fitness-share.html` 的星期标签条与每日动作卡片，是 `static/js/fitness-share.js`（defer）用 innerHTML 填进空容器的。容器首绘高 0px ⇒ 脚本一跑，标签条 16→163px、计划区 0→3239px，把首屏里的「说明 + 版权 + 完整版入口」（top≈334px）一次性顶到 3800px 外 → CLS **0.1457** 超 0.1 限值；桌面端同样超标（impact 0.14 × distance 1.0 ≈ 0.14）。**为什么不能预渲染**（与 A61 相反的取舍）：该脚本的 `activate()` 按「当天星期几」切换 `.on`，预渲染会把某一天的星期几烤进首屏，第二天打开就高亮了错的那天 —— 内容正确性问题，不能交易。**修法是给容器预留高度**，让页尾信息块从首绘起就落在折线以下（视口之外的元素移动不计入位移）：① `.tabs` 高度可精确算出 —— 行盒高度只由 `font-size × line-height` 决定，与系统字体无关（`.d` 15px、`.s` 11px、line-height 1.6、内边距 12px、边框 1px → 单标签 69.6px；7 列一行 85.6px、4 列两行 163.2px），按上限取整预留 86px / 164px，标签条从首绘起就是最终高度；② `#days` 移动端预留 100vh（当天内容最长 3239px、最短 922px，永远超过视口 → 既不位移也看不到空白），桌面端预留 `calc(100vh - 260px)`（桌面固定头部约 340px 比移动端矮，而周六仅 348px 内容，撑不满一屏 → 减 260px 折中：说明块仍在折线以下，卡片后不留一大片空白；即便日后标题文案变长让头部超过约 340px，说明块最多露出一点，位移 ≤0.05，仍在限值内）。改后 360/412/768/1024/1920 五种视口实测 **CLS 全部 0.0000**。**新守卫**：`guard_layout_reserve.py`（源码级、无浏览器、毫秒级）从 JS 里认出「运行时用 innerHTML 填充的容器」，再要求页面样式给它留了 `min-height` —— 删掉预留不会报错、页面不会变白，只是 CLS 悄悄涨回 0.14，这类静默回退必须有守卫堵 | `static/fitness-share.html`、`static/js/fitness-share.js`、`scripts/guard_layout_reserve.py`、`.github/workflows/deploy.yml` | `guard_layout_reserve.py`（A37 硬闸；反向测试已验：删掉预留即 FAIL）+ `audit_cls.py --pages fitness-share.html --fail-over 0.1`（CI 固定 13 页清单已含本页，排部署之后、step 级 continue-on-error） |

| A63 | 🆕 **移动端 LCP「不达标」是测量失真：本地服务器没开 gzip**（2026-12-28 第三轮）：上一轮记下「apple.html LCP 2.8s，未达成 ≤2.5s」，本轮复测发现是**口径错了** —— 当时量的是 `python3 -m http.server`（不压缩），HTML 205KB + CSS 200KB 原样传输；线上 GitHub Pages 本来就开 gzip/brotli。新写 `scripts/audit_lcp.py`（Slow 4G：150ms RTT / 1.6384Mbps + CPU 4× 降速，**强制走 gzip 通道**）后复测同一页面同一档位：**未压缩 LCP 2832/2868ms ← 上一轮的数字（失真）；开 gzip LCP 1172/1184/1196ms ← 真实用户侧**。16 个代表页实测：LCP 最差 1.80s（zisha）、TBT 最差 56ms、CLS 最差 0.0769，全部在 Web Vitals「良好」线内。**顺带查清「首屏瓶颈是带宽」**：apple.html 首屏路径共 239KB，÷209KB/s ≈ 1.14s ≈ 实测 FCP 1.21s —— 传输量就是天花板。**教训：任何性能数字必须连同「服务器是否开压缩」一起记录，否则测的是虚构站点**；口径已写死进 audit_lcp.py（内联 gzip 服务器），以后不会再测出假数字 | `scripts/audit_lcp.py`、`scripts/serve_gzip.py`、`scripts/_browser.js`、`.github/workflows/deploy.yml`、`scripts/audit_regression.sh` | `audit_lcp.py`（A38 回归项 + CI 部署后非阻断步骤；阈值 LCP≤2.5s / CLS≤0.1 / TBT≤600ms；缺浏览器优雅跳过返回 0，不阻断自动部署） |
| A64 | 🆕 **「transform 位移会计入 CLS」是错的认知，注释与实现对不上**（2026-12-28 第三轮查证）：`static/js/page-reveal.js` 的注释写着「transform 的平移（translateY）同样会改变元素在视口里的位置，Chrome 的 layout-shift 会照单全收计入 CLS …… 现在入场只淡入、不位移」，但 `style.css` 里 `.js .reveal{opacity:0;transform:translateY(24px)}` **从来没删过**（提交 `06138678f` 只改了注释没改代码）。实测（Chrome 159.0.8154.113）结论是**注释错了**：① 合成页最小验证 —— 一个 `translateY(24px)` 的块改成 none 产生 **0 条** layout-shift 记录，同一页把另一个块高度 80→140px（真实布局位移）则正常计入；② 全站 A/B（滚到底再回顶）—— 把 `.js .reveal` 的 transform 换成 none，bracelet.html 的滚动 CLS 0.0470 → **0.0470** 分毫不差，global.html 0.0057 → 0.0104（噪声范围内反而更高）。结论：Chrome 的 layout-shift API **只认布局位置的变化**，不把 transform 造成的位移算作布局不稳定。故**不改 CSS**（全站 194 页视觉保持原样，风险为零），只把注释按实测改回与实现一致；当年那 0.0569 的真实来源是卡片墙自身的布局（图片未预留高度 / 折叠区塌缩），与 transform 无关。**教训：注释里写「已改成 X」不等于代码真的改了 X —— 必须回去核对 CSS 本体；注释与实现不一致时，先用最小合成页验证「哪个说法是对的」，再决定改代码还是改注释（改代码有全站视觉风险，改注释没有）** | `static/js/page-reveal.js`（仅注释）、`static/css/style.css`（核对后未改） | 无需守卫（结论是「不变」）；人工核查方式：合成页 A/B —— 改 transform 前后 layout-shift 记录条数必须都是 0 |
| A65 | 更新后样式重复、预加载与执行地址不一致，清理收藏脚本时误删相邻邮箱脚本或重复拼接正文。按资源路径识别，限制可改标签范围，保留最终样式优先级；手工旅行页不由通用工具重写。 | `site_ux_inject.py`、`apply_pwa.py`、`sync_preload_refs.py` | A39 / A39b：重复运行测试、版本不一致、重复根节点、邮箱及收藏脚本存在性；`bump_v_hash.py` 保持脚本与预加载的 crossorigin、integrity 一致；构建后 `guard_dup_refs.py --root public` 仅告警。 |
| A66 | 北京时间凌晨，UTC 构建机把新闻“昨天”回写成“今天”，导致本地 A4d 失败。只统一静态相对日期的计算时区，不改新闻源和自动任务时间。 | `scripts/prebuild_news.py` | A4d；分别在 `TZ=UTC` 和 `TZ=Asia/Shanghai` 下运行 `prebuild_news.py --check`。 |
| A67 | 旅行页加密外壳在主站检查之后复制，旧外壳遗漏公共主题脚本校验值。仅同步逐字节核实的主题脚本，无须更改密文或放开动态执行。 | `travel-dist/travel.html` | 本地 A4b 加 `--with-travel` 直接扫描公开外壳；在最终公开产物上再检查一次（仅提示），浏览器确认密码页主题和输入框。 |
| A68 | 紫砂首图未到时图框按图注宽度收缩，680px 下方内容下跳 214px。固定图框可用宽度、上限 520px，沿用原图比例。 | `static/zisha.html` | C1/C5：在 390、680、1440px 明暗主题延迟首图，加载前后图框和下一节位置一致，终态与旧版相同。 |
| A69 | 充电页浅色选中筛选项对比度仅 3.86:1，保留背景，仅浅色选中态改白字。 | `static/ev-charge.html` | C2/C7：切换排序、半径、品牌；选中态浅色 4.89:1，深色 7.01:1，非选中样式不变。 |

## 二、按需跑的审计脚本（做完功能/大改后跑一遍）

| # | 覆盖范围 | 命令 |
|---|---|---|
| B1 | 源码级：死链 / 缺图 / 空 alt / 薄弱页 / 断锚点 / 孤儿页 | `python3 scripts/audit_strict.py` |
| B2 | 产物级：结构豁免、H1 唯一、页尾集合 | `python3 scripts/audit_live_artifact.py --root public` |
| B3 | 移动端横向溢出（多宽度） | `python3 scripts/audit_mobile_layout.py` |
| B4 | 源链接可达性 | `python3 scripts/check_source_links.py` |
| B5 | iPhone Duo 折叠屏三视口渲染审计（折叠外屏 466×678 / 展开内屏 626×890 / 展开横屏 890×626 / 外屏横持 678×466 / 参照 390×844、1280×800 × 20 个代表页面，页面级横向滚动零容忍；自带本地 baseURL 独立构建与外链样式表加载自检） | `~/.workbuddy/binaries/python/envs/playwright/bin/python3 scripts/audit_duo_viewports.py` |

## 三、必须人工复核（暂无自动化，最容易被漏——重点！）

> 这几类**没有任何脚本能兜住**，历史上出事最多的就是它们。每次审计都要**逐条过一遍**，
> 且**必须双主题（浅色 + 深色）都看**，不能只看一种。

### C1 双主题渲染复核（每次改样式/新增页面必做）
深色主题正常 ≠ 浅色主题正常（反之亦然）。固定做法：
```bash
cd static && python3 -m http.server 89xx          # static/*.html 是相对路径，可直服
# 浏览器打开 127.0.0.1:89xx/<page>.html?cb=<时间戳>
# 用 agent-browser：eval 设 data-theme=light / dark → 分别 screenshot 看图
```
**要盯的**：所有「深色容器里的文字」——hero 标题、说明、角标、徽章、进度条文字。
凡是背景是**写死深色**的容器，其文字必须是**写死浅色**；凡背景是**跟随主题**的容器，
文字才可以跟随主题。**混搭 = 必然出事**。

### C2 浅色主题下「金 / 浅强调色小字」的对比度
- 症状：浅色主题下金色小字（角标、链接）压在近白底上偏淡、读不清。
- 已修样例：苹果 `.ap-prod-badge`（角标）、`.ap-shot-cap .zoom`（放大链接）→ 浅色下改用
  深金 `#6f5a1e`。（2026-09-19）
- 怎么查：解析浅色主题变量值（全局 `static/css/style.css`，**不是页内联**）→ 算 WCAG
  对比度 → 小字需 ≥ 4.5:1、大字 ≥ 3:1。
- **注意**：不要信页内联 `<style id="critical-css">` 的 `:root/[data-theme]` 变量——它是过期
  副本，会被全局 `css/style.css` 覆盖。**真实调色板以全局为准**。

### C3 「脚本挂掉后内容还在不在」降级复核
所有「默认隐藏 + JS 显示」的机制，JS 一挂必须**内容全平铺、控件不丢**。
- 已确立范式：`.ahub-on`（板块两半切换）、`.tools-js`（工具箱折叠）、`.ap-tabs-on`（苹果标签）。
- 怎么查：判断**可见性**（`getClientRects().length > 0`），**不能数类名**——`querySelectorAll('.x.is-off')`
  恒等于写在 HTML 里的数量，门控生不生效都一样，这种断言永不失败（假通过）。

### C4 运行时注入组件的样式位置
`.secnav-*` / `.reading-progress` 等运行时注入的组件，样式在 `app.js` 注入的
`<style id="secnav-styles">`，**不在 `static/css/style.css`**。改它们别去 style.css 找。

### C5 移动端横向滚动
更新日志的长表格、宽表格在窄屏是否横向溢出（底栏/页尾集合是否被撑破）。

> 2026-10-25 实战补则（本次全站移动端审计结论）：
> - **散文/参数表**（`.m-table`：tesla 参数表、bracelet 速判表、sheyang-guide 交通表等，≤7 列）
>   → 一律走 `@media (max-width:768px)` 的**堆叠卡片**模式（thead 隐藏、tr 变卡片、首列金色标签）。
>   该模式原本只作用于 `.changelog-table .m-table`，2026-10-25 已扩展到全站 `.m-table` 与 `.bl-quick table`。
> - **密集数据表**（如高考一分一段表 `.scoreline-table`，列多行多）→ 保留 `.table-wrapper`
>   横向滚动 + 首列 sticky，这是有意的设计，不算事故；判据是**页面级** `scrollWidth` 是否超viewport。
> - **横向 chip 行 / 轮播**（首页 lx-card、相关阅读 chips、console 筛选 chips、apple 机型图集）
>   → 容器内横向滚动属设计使然，页面级不溢出即放行。
> - 检测方法：CDP 无头 Chrome `Emulation.setDeviceMetricsOverride` 390px 宽，扫
>   `getBoundingClientRect().right > clientWidth` 的元素并看其是否在滚动容器内。
> - **2026-10-26 新增：导航栏 logo「龙兄」在 600–768px 夹缝档被裁**（折叠屏实拍命中）：
>   `@media (max-width:768px){.navbar .logo{min-width:0;overflow:hidden}}` 在 nav-links 已展开为桌面一排的夹缝档，
>   让 logo 既可被压缩又超界即裁，把「兄」字静默裁掉。判据：除页面级横向溢出外，还要测 logo 自身
>   `a.scrollWidth > a.clientWidth` 或 `<span>` 右沿是否超出 `<a>` 右沿（overflow:hidden 裁框）。
>   **今后核导航/logo 必须显式覆盖 600–768px 夹缝档**，不能只测整断点（768/390）。
>   已修：commit 89b2e5b0（.navbar .logo 加 `flex-shrink:0` 全局 + 删移动端 overflow 裁剪规则 + 全站 `?v` bump 到 20261026）。

### C7 触屏「点按被当成悬停」复核（移动端优先，2026-09-20 新增）
触摸屏点按会点亮 `:hover` **并保持**，所以任何「只在鼠标下才合理」的 `:hover` 位移/缩放，
在手机上都会变成「点一下卡在放大/上浮态」。
- 实时条数：`python3 scripts/guard_motion_safety.py`（末项 D3 计数）。**2026-09-20 首次统计为 95 处存量**，
  尚未逐个门控 —— 清单用 `--report` 打印。
- 判据：**这条 `:hover` 是「鼠标加成」还是「点按反馈」**——前者必须包 `@media (hover:hover) and (pointer:fine)`，
  后者应改写成 `:active`。
- 已完成样例：射阳气象磁贴 `.tile:hover{scale(1.02)}` 已门控（触屏点按原本会「放大」而不是「压下去」）。

### C8 更新日志「是不是又变成机器考勤表」（2026-10-01 新增，龙兄点名「更新日志太吵、没营养」）
更新日志的价值是「站点今天动了什么」，不是「机器人今天打卡几次」。
- 判据（打开 `https://longxiong.vip/changelog.html` 用眼看 + feed 数据一起看）：
  ① **当天主线条目 : 运维留痕** 的比值。留痕（🤖 巡检 / 🌀 台风刷新）按天折叠，
  折叠区里若出现「巡检 ×7、台风 ×6」这类**条数远多于主线**，就是又吵回来了；
  ② 任一条留痕**正文 250 字以上** = 自动化把整轮推理倒进来了，必须写成一行短摘要；
  ③ 页面顶部的「共 N 条 / 主线 M / 运维 K」里，运维占比长期 > 60% 说明源头还在灌。
- 看数据：`python3 -c "import json;d=json.load(open('static/data/changelog-feed.json'));[print(x['date'],len(x['items']),{k:v['n'] for k,v in x['ops'].items()}) for x in d['days'][:5]]"`
- **源头已在自动化提示词里锁死**（2026-10-01）：每 3 小时一次的「新闻补漏巡检」**只在真的补进新稿时**
  才写 changelog、且一行 ≤120 字；0 条新稿 → 不写。若哪天又刷屏，先查那个任务的提示词有没有被改回去。
- ⚠️ 未闭环：**「台风实时监测」自动化（ID 1786286346465）读不到原文、改不了提示词**，
  它仍在每 3 小时往 changelog 写一条 `🌀 台风实时监测刷新（时间…）`。台风数据本身在 typhoon 页独立呈现，
  日志里属于重复记录。建议龙兄在 automation 界面手工给它加一条「**不要写 changelog，只更新 typhoon 页**」。

### C9 游戏详情页「优缺点绿／红面板」文字对比度（2026-10-02 新增，模板既有、非新页引入）
2026-10-02 新增《逆转裁判 123》（`static/games/ace-attorney-123.html`）时跑了渲染级对比度体检
（Playwright + 本地 `hugo --gc --minify` 产物，1440 宽，dark/light 双主题），
新页与**对照页（鬼武者 `onimusha-1.html`）报出完全一致的差值项** → 属 `.lx-good/.lx-bad` 游戏详情页
模板的既有配色，不是本次新增，已随新页一并上线。
- 实测（`scripts/audit_visual.py`，alpha 混合按真实叠色算）：
  · **dark 2 项**：状态徽章「✅ 已玩过」绿底白字 3.15、页脚邮箱 4.29；
  · **light 6 项**：标题金色小字 3.68、平台徽章「🎮 Switch」3.23、「✅ 已玩过」3.15、
    评分星图标 1.85（装饰可豁免）、「更新记录」蓝字 4.34、「全站搜索」4.37。
  · 对照页鬼武者跑出**同款同值** → 确认是模板既有，不是新增页引入。
- 截图证据：`/tmp/lx-visual/games_ace-attorney-123 _{dark,light}[_full].png`。
- 结论：**视觉可读**（面板是半透明底，叠色后更深），但徽章白字与浅色主题下的金/蓝小字可再提一档。
  **下一轮统一改 `static/css/style.css` 里这几处颜色，绝不单独改某一页**，否则又会出现「这一页颜色不一样」。
- 顺带确认本页无回归：1440／768／390 三宽**无横向溢出**、图片全部可达
  （窄屏下视口外图 `complete=false` 是 `loading="lazy"` 的正常表现，不是 404）、
  关掉 JS 后 5 个标题全部平铺可读（C3 通过）、`games.html` 卡片与相关阅读各 1 处链接正常。

### C10 配图「图注 ↔ 画面内容」逐张核对（2026-10-03 新增，龙兄一句「审计一下照片，有错误」抓出来的）
任何脚本都查不出「图注说的是不是这张图」。**每次给页面加图 / 换图，必须逐张打开原图看一遍**，
重点抓这三类错（2026-10-03 一张页里就找出 7 处）：
- ① **台词/术语张冠李戴**：把别处的专有名词安到这张图上（实测把「漂亮指纹」写成「海棠指纹」）；
- ② **场景/界面张冠李戴**：把「语音编辑器界面」写成「法庭上」（同一人物在两张图里出现，串了）；
- ③ **画面里没有的数字**：把官网文字里的「116 首曲目」写进音乐播放器截图的图注，而画面只显示 `2/7`。
- 判据：**图注只写「这张图里肉眼看得见的东西」**；看不见/不确定的（人物名、话数归属）宁可删掉。
- 认人只认**画面里的名牌/文字**，不认「形象相似」——2026-10-03 曾把「アカネ」当亚内武文、把「マコ」当真宵，全错。
- 工具：`python3 scripts/guard_images.py --file <页面>` 可先列出该页所有图与 alt 清单，再逐张打开核对。
- 顺手跑渲染级体检 `python3 scripts/audit_visual.py --dir public --url <页面>` 出双主题截图 —— **浅色主题是「透明烤黑底」的唯一暴露环境**，深色下永远看不出来。

### C6 配图红线
- 绝不用 AI 生成图；只用真实图并注明来源版权。
- 清晰度优先于体积：只走 `quality=80` 视觉无损重压，**不缩尺寸**。

### C11 删除/隐藏板块后的「软引用」一致性复核（2026-10-10 新增）
删或隐藏某板块后，**不止导航/首页要清**，以下「软引用」最常被漏，导致访客看到指向不存在内容的文字：
- 其他页的免责声明/引导语仍提及被删板块（实测：about 页「高考查分、志愿填报仅供参考」指向已隐藏的高考查分页）；
- 更新日志（changelog）里该板块的自动化运维留痕继续刷（见 C8 台风留痕）；
- 关于页/站点简介的历史描述。
- 判据：删板块时，全局 `grep` 板块名/关键词（不只 `href`），凡不指向活页的提及都要同步清理或改写。

### C12 板块文案「结论先行 / 取其精华」人工抽查（2026-10-25 新增，龙兄定调「取其精华，让懂的人一看就懂」）
A23 守卫只能抓「重复 / 口水话 / 元叙述 / 超长段」四类**形式**问题，**抓不了「这段话值不值得留」**——那只能人读。2026-10-25 全站精简后固定抽查：
- 每个板块首页**开头一句**是不是结论先行（先给范围/数字/判断），而不是「这是一份…的档案：…」式铺陈；
- 同一页里**同一件事说两遍**（正文说了、免责又说、图注又说）；
- 有没有**只对作者有意义、对读者没用的句子**（如「按截图键发我即可替换」这类写给自己的话）；
- 长段落该拆成**要点/表格**的地方（尤其「功效 / 适宜 / 禁忌」「参数 / 规格 / 来源」这类天然表格化的内容）；
- 删掉某段后**是否丢掉了独有信息**（精简只删重复与空话，**不删事实**：参数、日期、销量、来源链接一律保留）。
- 判据：改动前先确认「这句是否还带新信息」；带 → 留；不带且与别处重复 → 删；不带也不重复但仍是读者需要的限定条件（禁忌、口径、免责）→ 压缩保留。

---

## 四、事故时间线（便于追溯「为什么有这条」）

- 2026-08-20：changelog 条数暴跌事故（435→40）→ A1 闸门
- 2026-08-22：红队加固 → A2/A3/A4/A5
- 2026-09-02：编辑器元数据污染 → A6
- 2026-09-17：旅行页页头与入口层级修复（`tl-topbar z-index:10000`）
- 2026-09-19：**深色 hero 标题在浅色主题下变黑看不见**（apple / chinajoy / marvel / typhoon）
  → 新增 A8 守卫；C1/C2 从此列为每次审计必查项（龙兄点名批评「审计走点心」）
- 2026-09-19：弱 CSP 脚本 `add_security_headers.py` 从仓库删除（曾误注入 8 页）
- 2026-09-20：**全站立体化 / App 感升级**（龙兄反馈「整个网站就像一个平面，不立体」）——
  一轮里连出 4 个问题，全部登记：① 动效变量 `--tx` 撞上「文字色」历史别名（`style.css:62`，17 处消费），
  悬停时卡内文字色被解析成非法值而失效、JS 未介入时 3D 变换整条作废 → 改名 `--tilt-x`/`--tilt-y`；
  ② 桌面「按住」无压感（新加的 `:hover` 优先级压过了 `:active`）→ 补同优先级 `:active`；
  ③ 射阳磁贴 `:hover` 未门控，触屏点按变「放大」→ 收进 `@media (hover:hover) and (pointer:fine)`；
  ④ `main` 跨页淡入一度用 `both` + `from{opacity:.001}`（与 2026-08-19 透明空洞同一类地雷）→ 改 `forwards`。
  → 新增 A13 守卫 `guard_motion_safety.py`、新增 C7 人工项。
- 2026-09-20：`console-3do` / `console-game-gear` / `console-master-system` 三页 `.game-card` 缺卡面
  （圆角 0、透明底、每张卡占满整行；其余 55 个主机详情页正常）—— 属「页内样式块缺段」，已按同款补齐。
- 2026-09-29：**GitHub Pages 部署连续 5 个红叉**（run 1891–1895）。根因＝`unify_quotes.py`
  遇「奇数个转义引号」会整段放弃清洗，残留引号撞上 `audit_live_artifact.py`（step 40）FAIL。
  修复后 CI 全绿；同轮把 `unify_quotes.py` 的放弃场景补在 CI 链最前（step 36 自愈）。
- 2026-09-30 / 10-01：**龙兄反馈「最近感觉网站不得劲」**（四项全做）：① 更新日志太吵没营养；
  ② 板块内容陈旧/重复；③ 打开变慢卡；④ 视觉排版不对劲。本轮处理：
  · **更新日志轻量化**：feed 侧运维样本从「整段几千字」截到 220 字（feed 640K→361K），
    并修掉截断切出落单 `**` 的新坑（A15）；源头把「每 3 小时巡检」的提示词改成
    **无新稿不写 changelog、有稿一行 ≤120 字** → 每天少 6~7 条考勤。
  · **性能**：首页首屏两处 `Date.now()` 唯一缓存戳（击穿缓存、每次请求回源）改成
    10 分钟窗口 `Math.floor(Date.now()/600000)`，重打包 `site-bundle.js`（?v=20261001）。
  · **内容**：特斯拉 FSD 板补 10-01 真稿（Roadster 亮相 + 欧盟 FSD 投票推迟 12 月，三源互证）；
    文玩手串板搜出来全是 SEO 软文 → 按「宁可不写也不编造」保留 09-30 条目。
- 2026-09-29：**农田气象（xintan-weather.html）「天气又刷新不出来」**（龙兄反馈，反复出现）。
  根因＝数据走境外 Open-Meteo API（EU 节点），中国大陆蜂窝/宽带网络偶发连不上；旧逻辑 `.catch` 直接显示
  「天气数据加载失败」且无缓存兜底 → 永久空白。修复：① 把内联天气 IIFE 抽成外部 `static/js/xintan-weather.js`
  （不动内联 CSP 哈希，避免牵动百来页）；② 改成 stale-while-revalidate：先渲染 localStorage 缓存（3h TTL）
  再后台拉取，拉取失败保留缓存并提示「可能过期」，绝不空白；fetch 带 9 秒 AbortController 超时；③ HTML 加
  `<noscript>` 兜底（JS 被禁用/拦截时隐藏转圈、给明确提示）。  能否自动化：根因是网络层，CI 无法复现，只能靠
  SWR 兜底 + 用户侧网络；已归入 C3 降级复核（页面无数据时须有缓存/提示，不能空白）。
- 2026-09-29：**全站视觉复查（C1–C7 人工项补做）**。自动化回归全绿（`audit_regression.sh` 10/0）后补做人工视觉复核。取证链路：本地 `hugo --gc --minify --baseURL http://127.0.0.1:8932/ -d /tmp/lxpreview` → `:8932` + agent-browser 0.27.0（Chromium 154）截【暗色桌面全页 25 张】+【浅色桌面视口 10 张】+【手机 390×844 视口 5 张】，并对 30 个风险页做【程序化横向溢出扫描】（断言 `scrollWidth ≤ innerWidth`）。结论：① **C5 移动端横向溢出——30 页全 PASS**（`scrollWidth 382 ≤ innerWidth 390`，无整页横滑）；ev-sales 标签栏「新能源车型销量 T…」截断实为 `.ev-tabs{flex-wrap:wrap}` 自动换行、表格 `.ev-table-wrap{overflow-x:auto}` 内部可横滑，非整页溢出，无需修；② **A8/C1 深色容器文字**已靠 A8 守卫固化，本轮截图留存待目检；③ **C3 降级 / C4 注入组件样式 / C7 触屏悬停**——未见异常信号。⚠️ **局限如实登记**：当前模型无法查看图片（`Read` 对 PNG 返回内容被过滤），故 **C1 双主题 hero 标题可见性、C6 配图红线只能靠客观扫描（溢出判定／源码变量核对）替代人工目检**，未逐页机械核验；截图存于 `/tmp/shots/`（42 张），建议龙兄本人或换多模态模型过一遍深色／浅色对照。

- 2026-09-30：**GitHub Pages 部署连续失败（run 1891–1895）**，根因＝自动化新闻/更新日志 JSON 混入直引号 `"…"` 与弯引号 `"…"`，触发部署前护栏 `audit_live_artifact.py` 的「数据 JSON 值内引号残留」检查 → 该步骤 FAIL → 后续部署全跳过。自愈脚本 `unify_quotes.py --ci`（step 36，审计之前）本应就地归一，但其 `convert_json` 有「反引号外转义引号个数为奇数就整段放弃」的逻辑，导致奇数个 `"` 的 JSON 没被归一 → 审计必挂（CI 时灵时不灵的根）。修复：`scripts/unify_quotes.py` 去掉该放弃逻辑，奇数个也按序映射成 `「」`（审计只拦直引号/弯引号、不拦 `「`），从此自动化再怎么写坏引号都能自愈、绝不拦部署。已提交 `06555f28` 并通过 run 1897 验证。**教训**：`unify_quotes.py --ci` 在 `--ci` 模式下即便末尾「未闭合」也只是告警、照常写入，不会再阻断构建。

- 2026-10-02：**「玩过的游戏」新增《逆转裁判123：成步堂精选集》（Switch）**（龙兄点名：玩过的游戏里加一个 Switch 版逆转裁判 123）。
  · 新页 `static/games/ace-attorney-123.html`（以 `onimusha-1.html` 为底稿、30 处断言替换后逐条人读校对），
  事实三源互证（萌娘/百度/快懂百科 + 任天堂商店页）：**Switch 版 2019-02-21 与 PS4/Xbox One 同步发售**、
  PC 版 2019-04-10、收录三作共 14 话、简繁中文 2019-08-22 更新追加、8 语言、12+、2.8GB、三平台累计 210 万（截至 2023-03）。
  · 配图**全部取任天堂官方商店素材**（封面 1280×720 + 6 张实机截图 1600×900 webp，来自 Nintendo Cloudinary
  `assets.nintendo.com/image/upload/<变换>/store/software/switch/...`，**变换参数必须写在 store 路径之前、否则 404**），
  零 AI 图，图注标 Capcom 版权（C6 通过）。
  · 卡在「相关阅读为空」→ 根因＝**新页没进 sitemap**：`content-index` 是从 `data/sitemap_extra.json` 反查的，
  新静态页必须先跑 `rebuild_sitemap_extra.py` 才进索引，顺序务必是
  `sitemap_extra → content_index → related → apply_related`。另 `apply_related.py` **只有 `--check` 一个开关**，
  已被注入过的页面要刷新必须**整站 `--refresh`**（本轮 172 页），没有单页过滤。
  · 捞回 2 个漏改：`canonical` 与 `og:url` 还指向 `onimusha-1.html`（底稿残留）。
  · 回归：源码级 **PASS 10 / FAIL 0**、完整链（含 hugo 构建+冒烟+骨架）**PASS 14 / FAIL 0**；
  新增 C9（游戏面板对比度属模板既有、非本轮引入）。
- 2026-10-02：**渲染级体检流程可复用**（本轮起沉淀）：`hugo --gc --minify` → `cd public && python3 -m http.server 8899`
  （**要用后台任务起，普通 Bash 调用结束会把服务带走**）→ miniconda playwright 脚本检查
  【三宽溢出扫描 + 图片 broken + 关 JS 降级 + dark/light 双主题截图 + 对比度矩阵】。
  脚本已长期化：`python3 scripts/audit_visual.py --dir public --url /games/xxx.html --out /tmp/lx-visual`
  （alpha 混合按真实叠色算，比只看 RGB 数值准；窄屏下视口外图片 `complete=false` 是 lazy 正常表现，脚本会先转 eager 再判 broken）。

- 2026-10-03：**配图事实审计（龙兄：「审计一下照片，有错误」）**。逐张打开 25 张图核对后，当场修掉 7 处图注/素材错误：
  · 群像主视觉是**透明 PNG**，被 `convert('RGB')` 转 webp 时透明区烤成纯黑 —— 深色主题看不出，**浅色主题下是一整个黑块**（用户正是从浅色主题下发现的）；顺带发现 width/height 声明还是旧的 1200×615，实际 1043×984。修法：从源 PNG 用 RGBA 重存 + 同步尺寸 + 改左图右注两栏限高 360px。
  · cn-shot-03：图注写「升职考试现场，指纹与**海棠**指纹」→ 画面是调查取指纹特写，台词是「**漂亮**指纹」。
  · cn-shot-09：组头图写「戈德在法庭上端着咖啡」→ 实际是**语音编辑器**界面。
  · cn-shot-07：图注写「116 首曲目」→ 画面只显示 `2/7`，116 是官网文字不是画面内容。
  · cn-shot-04：「委托人的一句」→ 该角色是证人；update 公告图未标语言（已补「日文版」）。
  · 人物速览 11 人中 8 人有图，成步堂/糸锯用官方实机画面，冥恢复立绘（此前误判「造型存疑」已更正）。
  → 新增 **A17 `guard_images.py`**（硬问题阻断 + 软问题提示）与 **人工项 C10（图注↔画面逐张核对）**。
  → 教训：**图片的错，grep 抓不到、源码看不出、只有「打开图 + 看图注」能抓**；透明通道尤其危险，务必 `convert('RGBA')` 后再存 webp。
- 2026-10-03：**《逆转裁判123》板块扩写（龙兄：「我和我儿子都喜欢玩逆转裁判，搞精致点、内容有营养点」）**。
  ① **内容**：新增 14 话案件一览（中文官方译名 + 英文原名 + 无剧透看点）、法庭机制拆解 6 条（调查四指令／心灵枷锁／追及与出示／法官容忍条／序审三天审结／前三代没有「看穿」）、11 位人物速览、2001→2026 系列年表、**父子共玩六条建议**、6 条常见问答（折叠）。
  ② **数据纠错**：原页写「Switch/PS4/PC 累计 210 万份（截至 2023-03）」已过时 → 改为**卡普空 2026-09-20 官方口径「突破 500 万套、系列整体破 1500 万」**，并补 25 周年（2026-10-12）、9 种语言、2019-08-22 中文语音、3DS 版 2014-04-17、移动端与 Game Pass。**销量/年份类事实必须按「最新官方口径」写，并写明截止日期**。
  ③ **顺手修的全站 bug**：20 个游戏详情页的 `@media(max-width:600px)` 里 `screenshot-grid` **漏了前导点** → 移动端截图网格一直不变单列（已全站修）。
  ④ **新守卫 A16**（见第一节）：本轮被「批量替换把 CSS 规则写嵌套 → 块内多一个 `{` → 浏览器静默丢弃后续全部规则」咬了一次，
  表现是年表/FAQ 样式全失效而源码看着完整。**教训：改页内 `<style>` 一定要量 computed style，
  光看源码和 grep 都不算数**（`scripts/audit_visual.py` 就是为此准备的）。
  ⚠️ 另外记一条工具坑：**`cp` 覆盖仓库内已有文件会被文件策略拒绝**（想「造坏块再恢复」这类自证要改用临时副本，别在真身上试）。

- 2026-10-05 15:20：**部署又红了一次（新页面漏 JSON-LD）**。新建 `static/video.html` 时只写了
  `<title>` / `og:title` / `twitter:title`，**漏了 `application/ld+json`**，站内守卫 **A11（标题四字段一致）**
  直接拦下 → GitHub Actions 失败，`build-and-deploy` 与 `notify-search-engines` 双红，
  **线上完全没变化**（失败发生在构建之前，所以访客毫无感知，这也是「我怎么没看到」的原因）。
  - 修法：照任一页面的 JSON-LD 格式补 `WebSite + Article` 两节点，`headline/url/description` 与 title 严格一致。
  - 🔴 **根因是我的流程，不是代码**：提交前只跑了产物级（`smoke_test` + `audit_live_artifact`，都绿），
    **没跑源码级 A11**。`gh` CLI 本机没装，只能靠本地复现，耗了 8 分钟才定位。
  - 🔴 **写死两条规矩**：
    ① **站内任何新页面都必须带 JSON-LD**，写页面时第一件事就写它；
    ② **提交前必须跑 `bash scripts/audit_regression.sh`（源码级，约 3 分钟）**，
       不要只挑产物级检查 —— 源码级才是拦部署的那一批。
    ⚠️ 另外：给守卫脚本乱加参数（如 `-q`）会因 argparse 报错返回退出码 2，**不是守卫失败**，别误判。

- 2026-10-06：**视频板块上线又下线（一轮内完成增删）**，龙兄借机提出
  🔴 **「以后增删板块，手机端优先，别再让我提醒」** —— 已定为站内铁律，见下方 D 节（增删板块作业清单）。

### D、增删板块的作业清单（2026-10-06 龙兄定，手机端优先）

站内结构有个大坑：**桌面与手机是两份独立 HTML**，只看一份必然漏。

| # | 动作 | 桌面 | 手机 |
|---|---|---|---|
| 1 | 导航入口 | `<div class="nav-more-dropdown>` + 分组标签 `<span class="nav-more-hd">` | `<div class="mobile-nav" id="mobileNav">` + `<span class="nav-hd">` |
| 2 | 相对路径前缀 | 按页面目录深度算 `../` | 同左 |
| 3 | 首页 | `layouts/partials/navbar.html`（**首页没有 static/index.html**） | 同左 |
| 4 | 站点地图 | `python3 scripts/rebuild_sitemap_extra.py` | 同左 |
| 5 | 搜索索引 | `python3 scripts/build_content_index.py` | 同左 |
| 6 | 清理旧产物 | `public/` 里 Hugo **不会自动删**过期文件，要手动删 | 同左 |

**验收方式（不能只 grep 源码）**：
```bash
# 必须用真实浏览器跑两档宽度，看元素是否真的可见/可点
python3 scripts/audit_visual.py --dir public --url <页面>   # 它会同时跑 1440/768/390 三档
```
- 本次教训：加完桌面入口后我 `curl | grep video.html` 查到「有」就收工，
  结果**手机端整组没做**，龙兄在手机上完全找不到 —— 源码里有 ≠ 手机上看得见。
- 删板块时同理：桌面下拉删了、手机菜单忘删（或反过来），用户只会看到「点了没反应」。

---

- 2026-10-10：**全站审计（龙兄：「发现很多问题」，要求一次性解决）**。先跑 `audit_regression.sh`（自动项 **PASS 12 / FAIL 0**），逐项过人工项。客观硬伤结论：① `public` 全量死链/缺图扫描 **0**；② 渲染级（agent-browser 真实渲染）抽查首页 + zisha/console/tesla/bracelet/games/categories 共 7 页，**隐藏板块入口残留 0、占位/空区块 0**；③ 全部静态守卫（A2/A3/A4/A5/A8/A13/A14/A16/A17/A11 等）CI 级复跑全绿。本轮修：`static/about.html` 删除指向已隐藏高考查分页的免责行（→ 新增 **C11** 隐藏板块后软引用一致性项）。⚠️ **未闭环**：**C8 台风自动化留痕仍在 changelog 刷屏**——台风页已隐藏，但自动化（ID 1786286346465）仍每 3 小时写「🌀 台风实时监测刷新」，需龙兄在 automation 界面给该任务加「不要写 changelog，只更新 typhoon 页」或停用。⚠️ **模型限制**：当前对话模型无法看图，**C1 双主题 hero 可见性、C6/C10 配图事实/图注**这类「看图」项我无法亲自目检，需龙兄本人或多模态模型过一遍浅色/深色对照。

- 2026-10-24~25：**台风板块移动端"文字山" + 板块更新日期造假，两连击**（龙兄截图反馈「台风监测板块有很大的显示排版问题，内容太多」；随后定铁律「网站的每一个板块，更新日期和记录一定要真实」）。
  · **台风文字山（→ A19）**： hourly 自动刷新任务把整段监测续报**追加**进 `typhoon.json` 的 `name`/`nameEn`/`riskLabel`（name 一天 1265→4106 字）并把 `current` 覆盖成字符串，hero 卡把长文当台风名渲染，移动端横向溢出 476px > 390px。修：数据修复（严格按 10/24 18时公报事实）+ loader 兜底（`tfShortName` 提取短名、current 非对象回退轨迹最新点）+ `guard_typhoon_fields.py`（pre-commit + A19）+ 自动化提示词加字段铁律。**教训：短字段契约必须有守卫，不能只靠 loader 兜底**。
  · **日期造假（→ A20）**： 某次自动更新把 `bracelet-news.json` 的 `updated` 从 10-21 改成 10-24 却零新增内容（git 实证：commit `199b9f0b`「12板增量(4新增/8 bump)」bracelet 是那 8 个纯 bump 之一），页面显示「最后更新：今天」。全站扫描确认仅此一例，已改回 10-21。难点：「updated 晚于最新内容日期」有两种情况——造假 bump（拦）与真实刷新（`global.json` 10-24 当天录入 5 条 10-16~10-21 真实海外动态，页面「更新至 10-24」属实，放行）——静态特征相同，**只有 git 能区分**。`guard_date_honesty.py` 判据：本次提交 `updated` 变了但内容零变化 → FAIL。**已核实为真实刷新的稳态文件（global.json）只提示不拦**。
  · 同轮顺带：新滩→新坍全站改正、隐藏板块入口补全（194 页烘焙导航 + home-feed 渲染黑名单，此前 runbook 误报「已移除」实为仍在）、全站移动端表格堆叠化（`.m-table`/`.bl-quick table` 扩展到全部板块页，C5 更新）。
  · ⚠️ **工具坑复犯**：bash `grep` 在 `陈金龙` 中文路径下**静默返回空**（不报错），导致「黑名单已清」的误判——全站扫描一律用 Python/ripgrep，别用 bash grep。

- 2026-10-25 02:00：**「更新时刻」文案误导修正**（龙兄截图：ev-sales 页「最后更新：2026-10-19」与「本站更新于 6 分钟前」并排，自相矛盾观感）。
  根因不是日期造假——那行由 site-live.js 渲染，数据源是 home-feed.json 的 generated_at＝**全站每次 CI 构建的发布时刻**（01:44 确有一次发布，由台风自动任务 01:27 推送 d5e248b 触发；我 01:12 推送的 49bd4724 在 GitHub 排队时被自动取消，由后续推送捎带部署成功），
  而「最后更新」是**本页内容/数据日期**，两者作用域不同但旧文案「本站更新于」没写明，读者必误读成「这页刚更新过」。
  修复：文案改「全站最近发布：X」+ 悬停提示注明「本页内容更新日期见上方最后更新」，首页刊头同步；guard_date_honesty.py 增补文案回归检查（改回模糊措辞即 FAIL，注释引述旧文案不拦）；SITE_LIVE_VER 20260925→20261025 并重刷 195 页引用。
  **同轮全站核对**：178 个写死「最后更新」的页面逐页比对 git 历史——今日（10-25）触动的 167 页 diff 全部是导航「本地生活」入口的机械添加、内容零改动，声称日期全部真实；ev-sales 声称 10-19 与实际一致。**教训：「git 最后提交日 ≠ 内容更新日」**（机械改动会碰每个文件），核日期要读 diff 内容，不能只看提交记录。
  另清理 public/ 孤儿产物 join.html（无任何源文件、git 不跟踪 public/，CI 全新构建不会带上；它烙着旧内容哈希导致 bump_v_hash 自校验 FAIL——本地 public/ 有陈旧孤儿时，先删孤儿再跑哈希守卫）。

- 2026-10-27：**更新日志页分类事故——58 条站点真改动被埋进运维折叠区**（龙兄截图反馈「更新日志板块有很多错误」）。
  · **症状**：`static/changelog.html` 的主线区看不到「天气页拆分」「恢复 8 个板块」「修复折叠卡片 iOS 点击」等真改动，摘要声称「383 条主线」，静态回退「共 N 条」停在过期硬编码 652（实际 1365+）。
  · **根因**：`scripts/build_changelog_feed.py` 的 `classify()` 旧规则 `台风: r"^🌀|台风"` 对首 80 字做**裸子串匹配**——任何正文里顺带提到「台风」的主线条目都被归运维；同时旧巡检规则漏收「早班/午班/晚班/二米/新闻补漏接力」等自动化抬头（21 条留痕被误当主线）。
  · **修法**：新增 `MAIN_LEAD`（主线条目开头动词 修复/新增/上线/恢复/【全站…）**先判**，命中即主线；台风收紧为 `^🌀|高频刷新|高频复检|高频监测|高频轮`；巡检组补齐自动化抬头；新闻补漏接力归新闻接力组、不再用裸「补漏」（避免误伤手动补漏条目）。
  · **查法（改分类规则必做）**：写临时脚本对**全量条目**跑新旧 `classify()` diff，逐条核对三类变动（运维→主线 / 主线→运维 / 组间挪动），确认无误伤再落地；本次 58/21/137 全部人工过目。
  · **教训**：**分类规则里不许出现裸名词匹配**（「台风」「巡检」这种词正文随时会提），要么锚定行首 emoji/固定抬头，要么先过「开头动词 = 主线」这道闸；摘要数字属运行时 JS 渲染（源码 grep 不到），排查时直接看 `static/data/changelog-feed.json` 的 stats。

- 2026-11-22：**科技动态页升级「英文原话 + 中文翻译」+ 排版治"铺满屏"**（龙兄：「两个人的说话我想看他们的原话」「排版铺满屏幕看了难受」；三轮确认后执行）。
  · **需求边界**：科技页（global.html）跟踪马斯克/黄仁勋两人，原 105 条全是中文摘要、零原话字段。确认口径＝**能查到的才加、查不到如实保留中文摘要、绝不编造**；声明从"不全文引用"改"短句引用并注明出处"。
  · **落地**：逐条联网核对，5 条经英文权威媒体（CNBC/ABC/CBS/IBTimes 等）一致引用的当事人原话入库——FSD V15（"It will be something special."）、Neuralink Blindsight、DealBook 乔丹比喻（"kick Michael Jordan off your team"）、黄仁勋回归声明（"would be honored to return"）、"I will be in China, so it will be digital me"。`scripts/add_global_quotes.py` 按 日期+人物+标题片段 精确定位、幂等、同步改 note 文案。
  · **事实核查穿插**：核对时发现 11/8–11/10 权威报道是"黄仁勋继续履职、启动调查"，11/12 才辞任、11/18 DealBook 辩护——时间线是真实演进、非虚构，才敢加原话；官方账号发言（如 Cybercab "Howdy Dallas"）不算当事人本人原话，不加。
  · **排版**：条目间距 20→30px（手机 16→22px）、长摘要 `-webkit-line-clamp:3`（有原话的 2 行）、新增 `.gl-quote` 引用块（英文斜体/中文译/出处三段）。两端实测：390/1280 视口 docW=vw 无横向溢出、5 个引用块全渲染、摘要压缩生效。
  · **守卫（→ A26）**：`guard_global_quotes.py`（带 `--selftest`）验证 quote 字段结构完整、英文原句无中文字符、渲染器标记与"短句引用"口径在；接入 pre-commit + CI + A26。回归 18→19 项全 PASS。
  · **CSP 坑（复犯预演）**：改内联渲染脚本 → 哈希从 com4RrS... 变 gcRLU...，不重算会导致浏览器拦截脚本、整页内容加载失败。修法：`hugo --gc` → `compute_csp_hashes.py --inject`（重写 head.html + 202 页 CSP meta）→ 重新 build → `bump_v_hash.py public`。**教训：凡改 static/*.html 的内联 <script>，必须走 CSP 哈希重算链**。
  · **本地验证坑**：playwright 默认内核缺失（用系统 Chrome `executablePath`）；后台 http.server 用 `(cmd &)` 会随 shell 退出被杀（用 run_in_background）；本地 `hugo --minify` 审计构建无 pagefind 索引，`/pagefind/pagefind.js` 404 属测试环境局限、线上正式构建有，不算回归。

- 2026-11-23：**CI 部署失败（缓存版本号并发撞击 → guard_v_param 拦截）**。
  · **症状**：龙兄截图 GitHub Actions「Run failed: Deploy Hugo Site to GitHub Pages」，`build-and-deploy` 的 step 26 `Guard ?v cache-bust consistency` failure（commit `c0dfb91` 台风刷新任务）。
  · **根因**：早班自动更新批量 bump `?v=YYYYMMDD`（style.css→20261122、app.js→20261118）只改了一部分页面，台风刷新任务基于旧状态提交，同一资源在全站出现两个版本号（style.css 同时 20261026/20261122）。隔离检出 `git worktree add --detach /tmp/ci-repro c0dfb91` 复现得到确切报错，排除是内容/数据错误。诱因：11-22 改科技页 CSS 时没同步 bump 源码 ?v。
  · **自愈**：紧随的 `303487ea0`（销量榜刷新）用 `sync_v_param.py --write` 统一了版本，其 CI success，线上未受影响（科技页引用块、CSS 均正常）。
  · **加固（本次）**：① pre-commit 新增 `guard_v_param.py` 检查（此前只有 CI 有，本地改 css/js 忘 bump 拦不住）；② CI 在 `Guard ?v` 前加 `Auto-sync ?v cache-bust versions`（`sync_v_param.py --write`，幂等，正常态 0 改动，撞击时自愈）；③ 验证：隔离检出坏状态跑 sync 后 guard 由 FAIL→PASS。
  · **残留风险**：多自动任务并发 push 的根本协调问题未变（sync 在 CI 改检出副本不回写仓库）；若频繁复发，需让各 automation 的 push 前统一调用 sync_v_param.py 或改为串行队列。
  · **诊断坑**：无 `gh` CLI；`actions/jobs/<id>/logs` 需管理员权限（403），改用 `actions/runs/<id>/jobs` 拿失败 step 名 + `commits/<sha>/check-runs` 拿结论，足以定位。

- 2026-12-05：**世界时钟扩全球 489 时区时修掉两个生成/展示坑**（三轮确认后扩全量，非事故，登记防复发）。
  · **跨洲误合并**：第一版按「全年偏移签名」全局合并，北京和珀斯（同为 UTC+8 无夏令时）、伦敦和雷克雅未克（冬时同为 UTC+0）被挤进同一张卡，亚洲组里冒出澳洲城市。修法：`scripts/gen_world_timezones.py` 改为**先按每个 IANA 时区自身的洲归类、洲内再按签名合并**，跨洲同时间分开列；合并签名用**每 7 天采样全年偏移**（月采样会漏掉月中周日凌晨的夏令时切换）。
  · **地名截断吞掉「等 N 地」**：卡片城市名原 `white-space:nowrap; text-overflow:ellipsis` 一行截断，20+ 地名的组看不到组数标记。修法：改 `-webkit-line-clamp:2` 两行显示 + `word-break:break-word`，中文地名在生成时排前、`title` 保留全名列表供悬停。
  · **教训**：数据驱动的聚合卡片，「按什么维度分组」要按每条记录的固有属性（洲），不能按聚合后的代表项；长列表卡必须给行数上限且把计数标记放在可视行数内。

- 2026-12-05：**世界时钟搜索搜不到国家/地区名**（龙兄反馈「搜不到地区」）。
  · **症状**：城市名（北京/东京）搜得到，但中国、美国、日本、上海、Kolkata、亚洲全落空。
  · **根因**：`filterWorld` 只匹配卡片显示名 `a`/`n` + 代表时区名 `t`；生成数据时每卡只存了显示名和一个代表时区，国家层、同组别名层、洲名层都没进搜索字段。`Asia/Shanghai` 的中文显示被映射成「北京」，导致「上海」二字根本不在数据里。
  · **修法**：① `zone.tab`（418 条 tz→国家码）+ 固化的 247 国码中英文对照（`scripts/world_country_names.json`，Node Intl.DisplayNames 一次性生成）给每卡加搜索专用字段 `q`（国名中英文+ISO码+同组全部 IANA 名/城市别名+洲名中英文）；② 城市段中文别名补齐（`CITY_CN` 兜底，上海可搜）；③ 前端读 `q`、搜到的折叠组自动展开；④ 短纯英文查询（US/CN）用词边界匹配，`Russia` 里的 `us` 不再误命中（US 36→8 组）。卡片外观零变化。
  · **教训**：聚合类搜索不要只索引「显示用」字段；用户心智里的搜索词（国家、地区、别名）往往比卡片上显示的更宽。短国家码必须词边界匹配，否则子串误伤成灾。

- 2026-12-05：**世界时钟搜索显示合并卡而非单城市**（龙兄「搜哪个城市就应该显示哪个城市」）。
  · **症状**：搜东京出「东京·帝力·平壤·赤塔 等8地」一整张合并卡，因为同时间城市被合并、搜索只在合并组层面过滤。
  · **修法**：三轮确认后改双模式——无搜索显示 7 组 95 张合并卡（原样），有搜索切「城市卡模式」，每城一张显示「城市 · 国家」+时间/日期/北京时差/昼夜。生成脚本新增 `cities`（213 中文城市，含国别中英文/时区/洲；15 个 IANA 别名城市用 `ALIAS_CC` 补国别码）；前端加 `worldResults` 容器 + `buildCityCard`/`matchQuery`/`filterWorld` 双分支，`renderWorld` 同时刷城市卡。搜国家/洲列出该范围全部城市卡，清空恢复合并卡。
  · **教训**：「合并展示」和「精确搜索」是两种用户需求，不要试图用一套聚合数据同时满足——搜索要给单实体明细，展示才用聚合。

## 五、给审计者的开工顺序（照做即可，别跳步）

1. `bash scripts/audit_regression.sh` —— 自动项一把梭（A + B 全跑）。
2. 打开本表 **第三节 C1–C9**（C1 双主题 / C2 浅色小字对比度 / C3 脚本降级 / C4 注入样式位置 /
   C5 横向滚动 / C7 触屏悬停 / C8 更新日志是不是考勤表 / C9 游戏面板对比度 / C6 配图红线），逐条人工过；
   **双主题截图**是硬要求。
3. 只改了某板块？仍要做 C1 全站双主题扫（同类 bug 常不止一处，2026-09-19 就是这样从 1 页查出 4 页）。
4. 本轮新发现/新修的问题 → **补进本表**（含日期/症状/文件/查法）。
5. 汇报时**明确写出**：自动项跑了哪些、人工项过了哪些、有没有新登记条目。
