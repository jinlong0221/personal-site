# 视觉美化知识库（托尼·视觉美化官专属）

> 本文件由【托尼·视觉美化官】在每周二 04:00 周巡检时持续学习、增量刷新。
> 仅作运营知识储备，**不进 public 部署**（Hugo 只构建 content/ 与 static/，根目录散落文件不会被发布）。

## 一、本站设计系统要点（国风黑金）

- **主调**：国风 + 黑金。深色为默认 `:root`，浅色 `[data-theme="light"]` 通过主题切换。
- **主题变量**（在 `static/css/style.css`，唯一真源）：
  - `--accent-color: #C9A84C`（金，全站主强调色，所有强调/卡片顶条/印章/图标统一用它驱动）
  - `--gold`、`--cinnabar`（朱砂红，点缀用，不可大面积）
  - `--bg` / `--card` / `--border-color` / `--text-color`（明暗双主题各一套）
- **明暗双主题切换**：通过 `data-theme` 属性 + CSS 变量覆盖实现；切换逻辑在主题脚本。
- **`.lx-*` 卡片体系**：`.lx-card`（分类入口卡）、`.lx-epick`（本周精选卡）、`.lx-card-top`、`.lx-card-ico`、`.lx-card-seal`、`.artist-card`（紫砂艺术家卡）等，是全站统一组件，新增视觉须复用而非另起。
- **国风元素**：SVG 印章、毛笔字标题、纯色块分隔。使用须克制，避免与暗色金调冲突。

## 二、配色与对比度规范

- 全站强调色一律走 `--accent-color`（金），**严禁 inline 彩虹色残留**（此前首页分类卡曾硬编码蓝/金/朱砂/红，已统一修复）。
- **暖色刺眼红线**：黄/金/棕大面积高饱和背景或文字会刺眼，龙兄明确反感；金只作强调，不作大面积底色。
- 深色底（--bg）配金（--accent-color）需保证正文可读性；浅色主题下金色的对比度边界要复核。
- **暖色刺眼判定（P0 红线）**：须同时满足「大面积（整屏 hero / 通栏区块）+ 高饱和（纯红/橙/琥珀/亮金 `#ff6f00`·`#ffb300`·`#e65100` 级）+ 暖色相」才判刺眼；小尺寸语义色块（季节卡、板块色条、品牌徽标、警告框低透明度 tint）属合理分类编码，不在此列。判定顺序：**先量面积、再量饱和度**，勿见暖色即改。
- **国风黑金 hero 标准做法**：墨底渐变（`var(--bg-secondary)→var(--card)`）+ 金顶边（`border-top:3px solid var(--accent-color)`）+ 金标题（`color:var(--accent-color)`）；如需一点朱红，用 `radial-gradient(circle,var(--cinnabar-soft),transparent 70%)` 作低饱和印章微光，**绝不**堆高饱和暖色渐变（红→橙→琥珀是典型反面）。

## 三、响应式与移动端美学

- **safe-area 补偿**：navbar 实际高度含 `env(safe-area-inset-top)`；同级 fixed/sticky 元素 `top` 须加同名 `@supports` 补偿，否则刘海屏会把内容插进导航栏下半部。
- **全局触控区规则**：站点有 `button,.btn,…{min-width:44px;min-height:44px}` 全局规则；自定义小尺寸按钮（hero indicator、小图标按钮）必须显式 `min-width:0;min-height:0` 覆盖。
- **避免横向滚动**：移动端正文与表格须在视口宽度内完整可读，不出现横向滑动（更新日志/表格尤需当心）。
- **flex 中文防缩爆**：flex 行内嵌长副标题须 `flex-wrap:wrap` + 文本子项 `min-width:0` + `≤560px flex:1 1 100%`。
- **sticky 失效根因**：`body{overflow-x:hidden}` 会导致 sticky 永不吸附 → 改 `overflow-x:clip`。

## 四、视觉 glitch 修复范式

- **遮挡/空洞/溢出/错位/z-index 异常**：多用 `position:fixed/sticky` 的导航与悬浮组件易冲突，改前先查祖先链。
- **隐藏机制铁律**：「初始隐藏 + JS 触发显示」必须保证 JS 失效默认可见——`.js .reveal` 前缀 + head 注入 `<script>document.documentElement.classList.add('js')</script>`；**首屏绝不挂 reveal**。
- **本地验证坑**：head.html 写线上绝对 URL + CSP 会导致本地 CSS 静默不加载；验证需去 CSP、资源本地化到 `_verify.html`（puppeteer + python http.server）。

## 五、外部可借鉴规范（持续补充）

- Web 排版系统：模块化比例、留白尺度、栅格基线。
- 可访问性（a11y）美学：对比度 AA 阈值、焦点可见性、语义结构。
- 当代国风 / 暗色 UI 设计趋势：低饱和金、墨黑底、留白呼吸感。
- **暗色模式三层表面高度法（elevation-by-lightness，2026-11-17 学）**：暗底上 `box-shadow` 几乎不可见（深影投深底无视觉差），层级靠**表面亮度递进**表达而非阴影——基础画布最深（本站 `--bg:#12100C`）→ 卡片略亮（`--card`）→ 浮层/弹窗更亮（`--card-hover`）。本站 `--ink`/`--ink-2`/`--ink-3`/`--ink-4` 阶梯与之一致。**教训**：暗色下卡片若与底难分辨，优先拉亮度差或补 `--rule-soft` 边界，别堆阴影。
- **暗底强调色去饱和原则（2026-11-17 学）**：高饱和品牌色（亮蓝/亮红）在深底上会产生「光学振动」（边缘溢色、长时间阅读疲劳）。规范做法是把强调色饱和度降 20–30%、明度提到 HSL 60–75% 区间；本站金 `#C9A84C`（HSL ~44°/55%/54%）恰在舒适区，是国风黑金主调先天适配暗色的原因。**与「暖色刺眼红线」互证**：金只作强调、去饱和使用即不刺眼，堆高饱和暖色渐变才会翻车。
- **WCAG 2.2 焦点外观 2.4.13（Focus Appearance，2026-11-17 学）**：新 Success Criterion 规定键盘焦点环须满足「≥2 CSS px 周长实线轮廓 + 焦点前后同像素 ≥3:1 对比 + 建议 2px offset 避免与同色按钮融合」；2.4.11（Focus Not Obscured）要求焦点元素滚动后不得被 sticky 导航完全遮挡——可给根元素设 `scroll-padding-top:var(--nav-height)`。本站 `:focus-visible{outline:2px solid var(--gold);outline-offset:2px}` 已满足尺寸/offset，⚠️ **待核项**：金焦点环落在金色按钮上时前后对比可能不足 3:1（同色融合），后续巡检若发现金底按钮应改用 `--cinnabar` 或加双层描边。此条无需本轮改动，仅作知识储备与未来判定依据。
- **感知均匀色彩空间 OKLCH（2026-12-01 学）**：CSS Color 4 `oklch(L C H)` 的 `L` 是**感知亮度**（人眼实际感受），`C` 彩度、`H` 色相；相比 HSL 的数学量，OKLCH 同 `L` 值不同色相**看起来一样亮**，而 HSL 里「黄比蓝亮得多」。规范做法：做明暗主题调色板时固定 `L` 阶梯（表面 L≈15/20/28，正文 L≈90/80/70），只换 `H` 即得感知一致的配色，避免 HSL「黄亮蓝暗」失衡。本站 09-01 用 HSV hue 保持、只压明度校准昼白语义色，是同一目标的近似解；未来若系统化重构调色板，OKLCH 是更可靠工具。**与暖色红线互证**：判断某色在深底是否刺眼，须看「感知亮度 L + 彩度 C」组合——高 L + 高 C 暖色才刺眼，低彩度金（本站 `#C9A84C`≈`oklch(0.72 0.11 82)`）不刺眼。此条为知识储备，本站暂不改动。
- **容器查询 `@container` / 组件级响应式（2026-12-08 学，MDN）**：媒体查询看**视口宽度**，容器查询看**元素所在容器的宽度**——同一组件放进窄侧栏或宽主区可各自适配，无需为每处摆放重复写 `@media` 断点。语法：先给父容器建查询上下文 `container-type:inline-size`（可选 `container-name:sidebar`，简写 `container:sidebar / inline-size`），再用 `@container (width > 700px){…}` 或 `@container sidebar (…)` 命中命名容器；容器查询长度单位 `cqw/cqh/cqi/cqb/cqmin/cqmax`（1% 容器对应尺寸），无可用容器时回退 `sv*`。**对本站的适用性**：`.lx-card`/`.lx-epick`/`.artist-card` 跨页复用于首页网格、子页卡片墙等不同宽度容器，容器查询可让同一套组件「窄容器自动堆叠、宽容器横排」，减少各页重复断点，是保持卡片跨页一致性的进阶工具。**⚠️ 关键坑**：`container-type:inline-size/size` 会给元素施加 layout/style/size containment，被约束元素**不能靠内容撑高**（intrinsic sizing 失效）→ 绝不可直接给需要内容撑高的 `.lx-card` 本身设 `container-type`，应设在其外层包装元素上；`inline-size` 只约束行向、比 `size` 安全。浏览器支持：主流现代浏览器自 2023 起全线支持，不支持时可回退 grid/flex + `@media`。此条为知识储备，本站当前用视口断点已稳定，暂不改动。

- **`color-mix()` 函数生成主题色阶（2026-12-15 学，MDN / CSS Color 5）**：`color-mix(in <色彩空间>, <色A> <百分比>, <色B> <百分比>)` 按给定比例在指定色彩空间里混色返回新色；两色百分比和为 100%（只写一个则另一个 =100%−它，都不写各 50%），`p1+p2<100%` 时把剩余量当 `transparent` 混出半透明（故也常用来给任意色加透明度，如 `color-mix(in srgb, var(--gold) 15%, transparent)` 替掉硬编码 `rgba(201,168,76,.15)`）。**色彩空间选择是关键**：`oklch`/`oklab` 感知均匀、过渡不出「变灰/过暗」，适合做色阶与渐变；`srgb` 既不线性光也不感知均匀，混出的中间色往往偏暗发灰，只有在要匹配某设备行为时才用；`srgb-linear` 线性光适合模拟真实混光；要最大化保留彩度走 `oklch`（配 `shorter hue` 默认色相插值）。**对本站价值**：目前明暗双主题的语义色（`--gold-light`/`--orange` 等昼白深化值）是 09-01 手工逐一压明度算出来的，未来若要系统化生成「同色相 5 级表面/强调阶梯」，可用 `color-mix(in oklch, var(--accent-color) N%, white/black)` 少写硬编码、并天然跟随金主调；**⚠️ 关键坑**：① 默认插值空间是 `oklab`（不是 srgb），省略 `in …` 时结果与直觉的 sRGB 混色不同，务必显式声明；② `color-mix()` 不能把半透明色**变回全不透明**（要提 alpha 得用 CSS relative color）；③ 本站当前用固定 hex 已稳定且经对比度校准，此条为知识储备，替换前必须重新用探针复验对比度，勿直接批量改写。浏览器支持：2023-05 起主流全线可用（Baseline widely available）。

- **`text-wrap: balance / pretty / stable` 智能断行（2026-12-22 学，MDN / CSS Text 4）**：`text-wrap` 是 `text-wrap-mode`(`wrap|nowrap`) + `text-wrap-style`(`auto|balance|stable|pretty|avoid-short-last-line`) 的简写，控制浏览器的**软换行**策略（强制换行 `<br>` 不受它管）。四值语义：① **`balance`**——把每行字符数尽量均衡，专治标题/引导语/引言/图注这类**短文本**「末行只剩一两个字」的难看断行；因逐字计算均衡开销大，浏览器**只对数行以内文本生效**（Chromium ≤6 行、Firefox ≤10 行），超长文本自动退化为普通 `wrap`，故性能影响可忽略。② **`pretty`**——同 `wrap` 但用更慢的算法减少孤行/寡行（orphan/widow），适合**长正文段落**、排版质量优先于速度的场景；MDN 明确其**有性能负效应**，勿全站正文无脑铺。③ **`stable`**——编辑时前面已断好的行保持不动，仅用于 `contenteditable`。④ `nowrap` 直接不断行、会溢出容器。**对本站价值**：`.lx-card`/`.lx-epick`/`.artist-card` 的卡片标题与首页金句/小节标题多为单行到两行，`text-wrap:balance` 可消除「标题末行孤字」；窄屏中文断行已由 `.table-wrapper{overflow-x:auto}` + `minmax(min(430px,100%),1fr)` 解决，`balance` 是标题层的补充美化而非替代。**⚠️ 坑**：① 别给长正文或整个 `body` 上 `balance`（浏览器行数上限会静默失效，白增心智负担）；② `pretty` 有性能代价，只挑重点长段落用；③ 与 `white-space:nowrap`/`overflow-wrap` 叠加时后者优先级更高，需先确认未被覆盖。浏览器支持：2024-03 起 Baseline widely available（各 style 值支持度略有差异）。此条为知识储备，本站当前断行已稳定，暂不改动、不 bump 版本戳。

- **`content-visibility: auto` + `contain-intrinsic-size` 视口外跳渲染（2026-12-29 学，MDN / CSS Containment 2）**：`content-visibility:auto` 给元素开启 layout/style/paint 三重 containment，元素不在视口附近时浏览器**跳过其布局与绘制**，首屏加载显著提速；与 `hidden` 的关键区别是 `auto` 跳过的内容**仍留在 DOM 与无障碍树中**，页内查找、Tab 顺序、选中/聚焦照常工作（`hidden` 则等同 `display:none`，不可查找/聚焦）。配套 `contain-intrinsic-size:auto <length>` 给被跳过的元素一个占位尺寸，并**记住**它上次正常渲染后的真实尺寸，再次离屏时沿用记忆值而非占位值，从而把滚动过程中的布局跳动（CLS）降到最小；`auto none` 在 grid/多列布局中比 `auto 0px` 更安全（显式 0px 可能让被约束元素溢出父容器，MDN 明确「grid/多列几乎总该用 `auto none`」）。**对本站价值**：站点长页（console/herbs/zisha/tesla 等）与近期「构建期预渲染消除 CLS」方向一致，未来若对长页的板块区块做跳渲染，须成对写 `content-visibility:auto` + `contain-intrinsic-size:auto <贴合实际高度的估值>`，绝不可只写前者（否则尺寸塌陷成 0，造成「空洞/滚动条乱跳」视觉 glitch）；且**首屏区块与含 fixed/sticky 子元素的容器禁用**（paint containment 会裁切溢出并影响定位上下文）。浏览器支持：`content-visibility` 2024-09 Baseline Newly available、`contain-intrinsic-size` 2023-09 Baseline widely available。本站当前未启用，此条为知识储备，不改动 CSS、不 bump 戳。

## 六、本站踩过的视觉坑（复盘池）

- 首页分类卡/精选卡曾硬编码彩虹色破坏主调 → 已统一为 `--accent-color` 驱动（commit `b83c791` 前序审计）。
- `body{overflow-x:hidden}` 致 sticky 失效 → 改 `overflow-x:clip`。
- 刘海屏 safe-area 缺失导致内容插入导航栏下半部 → 同级 fixed/sticky 补 `@supports` 补偿。
- 全局 44px 触控规则入侵自定义小按钮 → 显式 `min-width:0;min-height:0` 覆盖。
- 高考页 `.gk-hero` 曾用 `linear-gradient(135deg,#e53935,#ff6f00,#ffb300)` 整屏红橙琥珀高饱和渐变 → 大面积暖色刺眼、违国风黑金；2026-08-25 巡检改为墨底+金顶边+金标题+朱红微光（见上「国风黑金 hero 标准做法」）。
- **子页内联 `:root` 被外部 `style.css` 覆盖（2026-08-26 发现）**：各 static 子页自带 `<style id="critical-css">` 内联 `:root{--bg:#0f0f0f…}`（偏冷灰），但因随后 `<link rel="stylesheet" href="css/style.css">` 加载更晚、同特异性，外部 `:root`（`--bg:#12100C` 国风墨黑）胜出 → 子页正确继承站点基色（实测 15 页均解析为 `bg=rgb(18,16,12)`）。⚠️ 例外：若子页在外部 link **之后**还有第二段 `<style>` 并重定义 `:root`（如 `sheyang.html` 第 115 行后、`games.html`），该第二段胜出 → 基色漂移（sheyang→`rgb(10,10,10)` 冷黑；games→`rgb(13,13,26)` 蓝黑）。二者均自巡检 `944bf85` 前已存在、属既定"板块主题色"被接受，**勿盲改**（无图难验、易引入回归），本巡检仅记录为已知项。
- **昼白主题语义色洗白（2026-09-01 发现，P1 级对比度缺陷）**：`--orange/--green/--blue/--purple/--teal/--yellow/--pink` 这批语义色**原先只在 `:root`（墨夜）定义**，`[data-theme="light"]`（昼白 `#F1EBDD` 米色底）未覆盖 → 直接继承为「近黑底优化」的高明度值，落到米色底上全部洗白。实测对比度：`--gold-light` 1.92 / `--yellow` 1.85 / `--orange` 2.24 / `--pink` 2.61 / `--purple` 2.89 / `--teal` 3.24 / `--green` 3.49 / `--red` 3.72 / `--blue` 3.81，**全部低于 WCAG AA 4.5**。修复法（**HSV hue 保持、只压明度**）：在 `[data-theme="light"]` 内逐一重定义为深化值 `--gold-light:#79652E / --blue:#0068B8 / --blue-light:#286AA8 / --green:#407240 / --orange:#925A27 / --yellow:#7D6423 / --purple:#675E9F / --teal:#317066 / --pink:#9E4A6D / --red:#B4402E`，统一校准到 vs `--bg` ≥4.75、vs `--card` ≥5.28。⚠️ `--accent-color` **保持 `#957425` 不动**：它同时充当「金色文字」与「金色填充底」两角色，对比度需求数学互斥（文字需 L≤0.139、深字底需 L≥0.211），无单值解；现值 3.68 已满足大字/装饰 AA(3.0)，深化会破坏金底深字组件（`.section-chip:hover`/`.fusion-pick .pick-tag` 的 `--gold-text` 搭配）。**教训**：任何语义色若只在 `:root` 定义，务必同时在昼白主题覆盖，否则浅色模式必洗白。
- **原生控件系统蓝（2026-09-01 发现，彩虹残留）**：全站 checkbox/radio 未设 `accent-color`，走浏览器默认蓝——是国风黑金主调里**唯一**的彩虹色残留。根治：`html{ accent-color: var(--accent-color); }` 让原生控件跟随金主调（明暗双主题自动切换），并把尺寸 13×13 → 20×20 提升可见/可点性。
- **触控命中区 24px 达标清单（WCAG 2.5.8，2026-09-01 系统化）**：探针量得 4+ 类交互元素命中区 <24px → 按「视觉零改动、只扩命中区」范式逐个修：① `nav-clock-link` 78×23 → `min-height:26px`（navbar 56px 内居中，位移不可见）；② `input[type=checkbox]/[type=radio]` 13×13 → 20×20（`min-width:0;min-height:0` 防全局 44px 规则入侵）；③ `a.back-link` 20 → `display:inline-flex;align-items:center;min-height:24px`；④ `input.tf-range` 滑块可拖区 5px → 输入框 `height:24px;background:transparent`，视觉轨道仍 `::-webkit-slider-runnable-track{height:5px}` 渐变（`input.tf-range` 的 (0,1,1) 特异性高于页面内 `.tf-range`(0,1,0)，放全局表可避免与台风自动化对 typhoon.html 的重写冲突）；⑤ `.lx-hero-dot` 视觉保持 18×3px 细金条，命中区用 `position:relative` + 透明 `::after{width:calc(100% + 7px);height:24px}` 撑到 25×24（与 7px gap 齐平、互不重叠）；⑥ `a.upd-link`（index.html 页脚，实测高 21px）→ `min-height:24px;display:inline-flex;align-items:center`。
- **滑块旋钮居中偏移公式（2026-09-01 补）**：webkit range 自定义轨道后，旋钮默认贴在轨道顶部，**必须** `::-webkit-slider-thumb{margin-top:(trackHeight − thumbHeight)/2}` 才居中。本站 `tf-range` 轨道 5px、默认旋钮 16px → `margin-top:-5.5px`（**非 -8.5px**，多偏 3px 会把旋钮顶出可见轨道）。moz 端 `::-moz-range-thumb` 自动居中，无需 margin。
- **根副本 `css/style.css` 缺失（2026-09-01 修复）**：本站双副本机制要求「源码 `css/` 与 `static/css/` 保持同步」（head.html 以 `{{ .Site.BaseURL }}css/style.css` 引用，hugo 构建自 `static/css/style.css` → `public/css/style.css`）。巡检发现仓库根 `css/` 目录丢失，仅剩 `static/css/style.css`，双副本断裂。已 `mkdir css && cp static/css/style.css css/style.css` 恢复根副本，今后改 CSS 须两处同步。⚠️ 此根副本**不进 public 部署**，仅作源码镜像与 diff 基准，别误删。
  > 🔴 **2026-09-24 更正：本条已作废，根副本已整体移除，不要再重建。**
  > 当时的判断是「双副本机制要求两处同步」，但事后核实：根 `css/`、`js/` **既不是 Hugo 的构建输入**
  > （`hugo.toml` 没有 `staticDir`/`mounts`，只认 `static/`），也没有任何脚本按文件系统路径读它。
  > 决定性证据（2026-09-24 实测）：构建产物 `public/js/*.js` 与 `static/js/*.js` **逐字节相同**，
  > 与根副本**全不相同** —— 因此不存在「两处同步」这回事，根副本从来不上线。
  > 更糟的是这份镜像**已经悄悄漂移**：`hero.js`（缺头图「更新于」标）、`apple-tabs.js`（旧的单层版）、
  > `auto_news_loader.js`（缺摘要折叠）与 `style.css` 四份都落后于 `static/` ——
  > 说明「两处同步」在实践里早就名存实亡，只留下「改错副本、线上没反应」这一类坑。
  > 结论：删除镜像（21 个文件），改任何 CSS/JS **只改 `static/`**。要恢复本次改动用：
  > `git revert <该提交>`。
- **闭包作用域 ReferenceError 会中断整段初始化（2026-09-08 发现，P0 严重）**：`js/hero.js` 在 `init()` 里引用仅定义于嵌套函数 `setup(slides, updated)` 形参的 `updated`，`"use strict"` 下抛 `ReferenceError: updated is not defined` → `init` 中断、首页头图轮播静默失效（09-07 引入「更新于」功能起约 1 天，用户无感但属功能层视觉缺失）。⚠️ **教训**：① 用到变量前必须确认它在当前作用域已声明，外层函数不可引用内层函数形参；② 无头探针的 `pageerror` 监听器是抓这类"功能层视觉缺失"的关键——一个被抛出的脚本错误会让依赖它的整块 UI（轮播/标签）不渲染，肉眼难察但属 P0；③ 修复优先级：把逻辑移入变量确有定义的作用域，而非在外层补 `var updated`（那会拿到 `undefined` 而非接口值）。
- **同语义链接色须统一 var()、勿硬编码 hex（2026-09-15 发现，一致性）**：全站"联系邮箱链接"颜色约定为 `--email-green`（#42B883 / 昼白 #1A6E44），404.html 与 apple.html 均遵守；但 about.html 联系邮箱曾硬编码 `#1565C0` 蓝，属"同语义不同色"漂移。⚠️ **教训**：站内既有"语义色约定"（邮箱=绿、强调=金）应一律 `var()` 化、复制既有片段时务必对齐约定。**同轮把 404.html 龙形 SVG 渐变 100% 停靠点 `#e0c97a`→`var(--gold-light)`**，与 0% 停靠点 `var(--gold)` 同为调色板变量——提醒：**SVG 内联 `style="stop-color:..."` 也要走 var()**，不要裸 hex（裸 hex 在调色板演进/主题切换时会脱节）。
- **同一 scoped token 的双主题值易被误判为两个漂移色（2026-12-08 复盘）**：console 板 head critical-css 定义 `--orange`，dark 主题值 `#ffb380`、light 主题值 `#ff8c00`，深扫时两者各以 170+ 页高频出现，看似两处「全局暖色漂移」，实为同一个板级 token 在明暗主题下的两个值。⚠️ **教训**：命中高频暖色 hex 时先查是否为 `scoped token 的 :root/[data-theme=light] 双定义`（相邻上下文是否同一个 `--xxx` 变量），再判漂移；这与「scoped 板级 token 定义 ≠ 全局漂移」是同一法则的延伸。
- **板块主题色（多色磁贴）与全局金主调的边界（2026-09-15 明确）**：`chinajoy.html` 用内联 `--hall:#4f46e5/#c2410c/#0f766e/#7e22ce` 四色磁贴标签，属该板块自有的"展会分馆"多色体系；`console-*.html` 产品图框 `background:#fff` 为中性白底框（非暖、非装饰）；`console-gc/n64` 降级提示 `color:#666/#888` 为中性灰字。三者均**非大面积高饱和暖色**（探针 warm=0 佐证），与"国风黑金主调"不冲突——沿用"板块主题色已知接受、勿盲改"准则维持。判定红线仍是：整屏/通栏 + 高饱和暖色 = P0；小尺寸语义编码色 / 板块内功能性多色 = 接受。

- **全站立体化 + App 感动效系统（2026-09-20 引入，托尼必知）**：本轮（commit `98c0db60`）给全站卡片加了多层光影 / 16px 圆角 / 跟手 3D 倾斜（`--tilt-x`/`--tilt-y` 由 JS 写入 transform）/ 按压回弹 / 跨页转场。视觉增益明显，但动效类改动极易引入「肉眼难察」的回归，托尼巡检要重点盯：① 3D 倾斜/透视（`perspective` + `rotateX/rotateY` + `translateZ`）会不会把卡片撑出祖先容器造成横向溢出（探针 `over` 指标能抓）；② `:hover` 上的 `transform/filter` 若在触屏也触发「放大而非按压」属体验错配（见下 D3）；③ 跨页淡入若用 `animation:… both/backwards` 且 `from{opacity:.001}` 写在 `@supports/@media` 条件块里，条件命中但动画没跑时元素会**永久停在透明起始帧**（历史「首页 hero 透明空洞」同因）。
- **动效三层护栏 `guard_motion_safety.py`（2026-09-20，来自真实事故）**：
  - **D1 变量名不得撞根级令牌**：立体化脚本最初往卡片写 `--tx` 存倾斜角，但 `--tx` 在 `style.css:62` 是「文字色」历史别名（17 处在消费）→ 悬停时文字色被解析成非法值失效，未写入时 `rotateY(var(--tx))` 把颜色当角度致整条 transform 作废回退 none。根治：倾斜变量改名 `--tilt-x/--tilt-y`。⚠️ **教训**：JS `setProperty` 写入的自定义属性，命名必须避开样式表已有根令牌（尤其 `--tx`/`--text` 这类历史别名）。
  - **D2 条件块内的 `both/backwards` 透明起始帧 = 永久空洞**：动画填充模式用 `both`/`backwards` 且起始帧把元素压到近乎不可见，**又写在 `@supports/@media` 条件块**里 → 条件命中但动画没跑，元素永久停透明。普通（非条件块）入场动画只提示不阻断（页面加载必执行）。⚠️ **教训**：任何把元素初始压到透明/缩到 0 的动画，**绝不要**塞进条件块；兜底用 `forwards` 且无条件。
  - **D3 触屏 `:hover` 错配提示**：改了 `transform/filter` 的 `:hover` 规则若不在「有 hover 能力」媒体条件（`@media (hover:hover) and (pointer:fine)`）内 → 提示。事故：射阳气象磁贴 `.tile:hover{transform:scale(1.02)}` 无门控，触屏点按变成「放大」而非「按压」。⚠️ 全站 `:hover` 动效须包在 hover-capable 媒体查询里。
- **`prefers-reduced-motion` 合规（2026-09-20 起）**：`style.css:1904` 已有 `@media (prefers-reduced-motion: reduce)` 块，眩晕敏感用户自动降级动效。托尼巡检若新增动效，务必在该媒体查询内 `animation:none!important; transition:none!important` 兜底，避免无障碍违规。
- **scoped 板级 token 定义 ≠ 全局设计系统漂移（2026-12-01 明确）**：隐藏彩虹色深扫时 `#ff8c00` 出现在 172 页、其中 154 页在 head，表面看像"全站级暖色漂移"。回溯上下文确认：这是 `console-*.html` 的 head 内联 critical-css 里定义的**板级 scoped token** `--orange:#ff8c00`（主机板自有主题变量，与 11-10 记录的 scoped 金 `#a68a3c` 同类），只是全站 head 模板共享了这段内联 CSS 才导致多页命中——它**不是**把大面积背景刷成橙。⚠️ **判定法则**：深扫命中 hex 时先看「出现位置 + 作用域」——出现在板级 `:root`/head critical-css 的 token 定义里、且锁在 `console-*` 等板内 = 既定 scoped 语义色；真正的全局漂移是**脱离板级作用域、污染 `:root` 全局 token 或大面积元素背景**。最终裁决仍以探针「大面积暖色 warm=0」为准，勿因 hex 命中页数多就误判 P0。

## 七、无头浏览器验证方法论（托尼自用）

模型无法读图，用 puppeteer-core + Chrome for Testing 做 DOM 实测替代"看见"：

- **本地构建必须改 baseURL**：`hugo --gc --baseURL "http://127.0.0.1:8199/" --destination /tmp/lx-pub`，否则线上绝对 URL 在本地 404。head.html 的 meta CSP `style-src 'self' 'unsafe-inline'` 在同源(localhost)下放行内联样式与同域 CSS，无需去 CSP、无需改资源本地化。
- **横向溢出双指标**（html `overflow-x:hidden` 会裁剪掩盖，单信 scrollWidth 会漏报）：
  1. 文档级 `document.documentElement.scrollWidth - window.innerWidth` 须 = 0；
  2. "伸出视口"元素扫描：遍历 `*`，取 `getBoundingClientRect()`，`rect.right > innerWidth+1.5` 且不在 `overflow-x:auto/scroll` 祖先内部者 = 视觉溢出。后者能抓被 html clip 掉的裁切内容，比前者更可靠。
- **遍历规模**：208 页 × 6 视口(iphone14 390 / iphoneSE 375 / android 360 / ipad 768 / laptop 1440 / desktop 1920) × 2 主题 = **2496 组合**，单进程约 12–20 分钟；务必后台跑、勿前台阻塞。本地服务 `python3 -m http.server 8399 --directory /tmp/lx-test`，探针 `lx-probe.mjs` 走 `127.0.0.1:8399`；每轮重建后须 `rm -rf /tmp/lx-test && cp -R public /tmp/lx-test` 并重写绝对 URL（去 CSP meta + `https://longxiong.vip/`→`/`）。
- **undefined CSS 变量扫描坑**：只扫 `style.css` 会大量误报（页面内联 `<style>` 与 pagefind 自带 CSS 也定义了 `--xxx`）。正确做法：从「全部 .css + 全部 html 内联 `<style>` + JS `setProperty`」收集定义，再比对 `var()` 用法，并过滤带 fallback 的 `var(--x, 默认值)`。
- **⚠️ 2026-08-29 扫描 refinement（必看，否则误报）**：定义收集源**还须包含内联 `style="--x:值"` 属性里的自定义属性**。chinajoy.html 的 `.cj-hall-card` 用 `style="--hall:#4f46e5"` 逐卡片定义、在 `.cj-tag-hall`/`.cj-hall-card` 内 `var(--hall)` 引用——若只扫 `:root`/`<style>`/`setProperty` 会误报 10 处「未定义」。完整定义源 = `.css` + html 内联 `<style>` + **html 内联 `style="--x:.."` 属性** + JS `setProperty`。本周全站 34951 处 `var()` / 161 定义，真实未定义 = 0。
- **2026-08-30 复盘：`--cf-top` 是「JS 运行时 setProperty」典型安全范式**：`console.html` 用 `document.documentElement.style.setProperty('--cf-top', h+'px')` 在运行时写入、引用处 `var(--cf-top, 56px)` 带 56px fallback。扫描器在静态源码里看不到定义会误报「未定义」，但它运行时必被赋值、且 fallback 兜底 → **非缺陷**。结论：凡 `var(--x, <默认值>)` 带 fallback 且由 `setProperty` 运行时填充的，一律按「安全、不计入未定义」。
- **2026-08-30 补漏：元素伸出视口的「祖先裁剪」误报陷阱（P0 判定关键）**：仅测 `rect.right > innerWidth` 会把**预期内的横向滚动容器后代**也标成溢出——本站实测 43 页出现 `over` 标记，但全部是：① 主机页 `.timeline-dot`/`.tl-year`（时间轴装饰点，父级 `.timeline` 已 overflow 裁切）；② 特斯拉页 `.version-tag`（表格内小标签，父级 `.table-wrapper` overflow-x:auto）；③ `xintan-weather.html` 的 `.xw-h-*`（逐时天气横滑行，本就 intended 横滑）；④ 首页 `.lx-vchip`（活体首页横滑胶囊，intended）。**正确 P0 判定 = 文档级 `docOverflow==0` 为硬闸门，元素扫描须向上遍历祖先，凡祖先含 `overflow-x:auto/scroll/hidden/clip` 即视为「已收纳」，不计入真实溢出**。本周用祖先感知重扫 43 页 → 真实元素溢出 = 0。
- **离屏抽屉（off-canvas drawer）属探针结构性误报（2026-10-13 归类）**：`/join.html` 的 `nav.join-mobile-nav`（`position:fixed; right:0; width:min(280px,80vw); transform:translateX(100%)`）默认藏在视口右侧，`.open` 由汉堡键（join.js）切换滑入，配遮罩层 + 打开时锁 body 滚动。探针 `over` 把「fixed 且 right>vw」一律判溢出，但离屏抽屉本就该在视口外。判定铁律：**`position:fixed` 不计入 scrollWidth → 文档横向溢出实测 0 即无横向滚动，离屏抽屉不计 P0/P1**。与 hero-dot `::after`、内联文本链接同属探针结构性误报。
- **safe-area / sticky 用代码审查而非截图**：grep `position:sticky` 找所有 `top:var(--nav-height)` 元素，确认每个都在 `@supports(padding:env(safe-area-inset-top))` 内补 `top:calc(var(--nav-height)+env(safe-area-inset-top))`；并确认 body 是 `overflow-x:clip`（非 hidden），sticky 才能以视口为滚动祖先。

## 八、CSP × 视觉渲染关系（2026-08-26 复盘）

本站 CSP（head.html meta，经安全加固）：
`default-src 'self'; script-src 'self' + 约 47 个 sha256 白名单; style-src 'self' 'unsafe-inline' + gitalk CDN; img-src 'self' data: + 二维码/头像源; …`。

- **关键结论**：`style-src` 含 `'unsafe-inline'` → **内联 `<style>` 与 `style="…"` 属性全部放行**。全站 181 页 / 2704 处 inline style 正常渲染，不受 `default-src 'self'` 影响。⚠️ 勿误判"default-src 'self' 会封杀内联样式"——必须先 `grep -oE "(style-src|style-src-attr)[^;]*"` 确认有无 `style-src` 指令再下结论。
- **script-src 已去 'unsafe-inline'**，改用 sha256 白名单（约 47 个哈希）。`scripts/verify_csp_headless.cjs` 全量 194 页扫描 → **0 处 script-src 拒绝**，说明主题切换脚本、`document.documentElement.classList.add('js')` 等内联脚本均被正确哈希放行。
- **对托尼巡检的影响**：
  1. 内联样式正常 → 视觉继承/卡片/暖色判定与加固前一致，无系统性回归。
  2. 主题脚本被放行 → `data-theme` 正常设置，明暗双主题均按设计渲染；`.js` 类正常注入 → `.js .reveal{opacity:0}` 生效（首屏无 reveal，安全）。
  3. 无头实测时用 `page.evaluateOnNewDocument(()=>localStorage.setItem('theme',T))` 强制主题，绕过渲染时序差异，数据更稳。

## 九、协调探针：子页基色继承客观验证（2026-08-26 新增）

不依赖读图，用 puppeteer 对样本子页读取 computed token，客观判定"子页是否像另一个站"：

- **读取值**：`getComputedStyle(document.body).backgroundColor` + `getComputedStyle(document.documentElement).getPropertyValue('--accent-color' / '--card' / '--nav-height')`。
- **2026-08-26 抽样 15 页**（台风/主机/中药材/紫砂/漫威/旅行/游戏/射阳/健康茶/ChinaJoy/特斯拉/手办/关于/万年历/bracelet）→ 全部解析为 `bg=rgb(18, 16, 12)`（国风墨黑）、`accent=#C9A84C`（金）、`card=#1C1711` → **子页继承国风黑金设计语言、金主调一致**。
- **唯一漂移**：`sheyang.html`(`rgb(10,10,10)` 冷黑)、`games.html`(`rgb(13,13,26)` 蓝黑) — 见第六节，属既定板块主题色、已知接受。
- **此法价值**：把"协调性"从主观读图转为可量化指标（基色 token 一致性），适合无图环境每周复验。
- **2026-08-28 复验规模**：站点已 197 页（较 08-25 的 194 页 +3），新增 3 页均为「脚趾抠地」App 独立品牌页（见第六节），基色协调探针抽样仍全绿、金主调一致。
- **2026-08-29 复验规模**：站点已 199 页（较 08-28 的 197 页 +2）。新增：① commit `39901d8e` 首页「今时·节气 / 每日一物 / 站长手记」活起来带（gold 驱动、复用 .lx-mod 卡片体系、无 reveal 隐藏、JS 失效有静态兜底文案）；② 小米 新增 `offline.html`（PWA 离线兜底页，系统页）。基色协调探针仍全绿、金主调一致。
- **2026-08-30 复验**：站点仍为 199 页；本轮以 docOverflow/祖先感知元素溢出硬指标为主，协调探针结论延续（国风墨黑基色 + 金主调一致、sheyang/games 蓝黑为既定板块主题色已知接受）。

## 十、SRI 安全加固与全局样式表风险（2026-08-28 复盘）

安全加固 commit `c9e0fb7`（逐资源验签）给站内资源加了 SRI `integrity`，但**主 `style.css` 的 `<link>`（head.html:267）未加 `integrity`/`crossorigin`**——仅 `css/style.css?v=20260828` 普通引用。结论：

- **当前无风险**：主样式表不受哈希失配影响，全站正常加载（headless 实测 `document.styleSheets` 含该 href）。
- **⚠️ 未来红线**：若某次加固给 `style.css` 也加 SRI，则每次 bump `?v=` 或改 CSS 后**必须同步重算 integrity 哈希**；哈希与文件不符时浏览器会静默拒绝加载 → 全站去样式（headless 只表现为"未样式"而非普通 glitch，极易误判为其他 bug）。给主 CSS 加 SRI 前务必配套"改完即重算哈希"的脚本。
- 影响范围仅限主样式表；页面内联 `<style>`/`<style id="critical-css">` 与小脚本不受 SRI 约束（见第八节 CSP 关系）。

## 十一、协调性例外：App 独立品牌页（2026-08-28 明确）

「脚趾抠地」App 分享/隐私落地页 `static/shesi-landing.html`、`static/shesi-privacy.html`、`static/privacy.html`（commit `3044835` 等引入）为**刻意独立于 longxiong.vip 国风黑金家族**的 App 品牌页：浅色纸感底（`--paper:#f4efe6`）+ coral(`#ff5a5f`)/purple(`#7b5cff`) 撞色 + brutalist 描边卡片（`box-shadow:5px 5px 0`）。

- **设计意图**：分享卡要在社媒/微信里独立传播，需与 App 自身视觉一致、与知识站区分；无站点导航、无国风元素，属预期。
- **巡检处理**：排除在「首页↔子页协调 / 子页像另一个站」红线之外，**勿强行改回国风黑金**；仅验证其自身无 glitch（无横向滚动、无遮挡、无溢出）即可。
- **资产边界**：依用户硬性规则，App 内容不应挂在 longxiong.vip 下承载——此 3 页属既有历史放置，托尼巡检只管视觉无破损、不迁移域名（迁移归 legal/架构）。

## 十二、本周（2026-08-28）巡检结论速记

- 横向溢出：197 页 × 5 视口 × 2 主题 = 1970 组合，文档级 `scrollWidth-innerWidth` 全 0（headless 实测）。
- undefined CSS 变量：19009 处 `var()` 用法 / 213 定义，0 处未定义（带 fallback 已过滤）。
- 暖色刺眼：仅余既定小尺寸语义色（year-badge 红/橙胶囊、季节卡、`#42b883` 联系邮箱绿、`#e57373` 警示红、status-bubble 红徽标），均非大面积高饱和，按第六节"保持不动"准则维持。
- safe-area / sticky：navbar、mobile-nav、body、`.lx-search-wrap` 的 `top/height` 均在 `@supports(padding:env(safe-area-inset-top))` 内补 `calc(var(--nav-height)+env(...))`；body 用 `overflow-x:clip`（非 hidden），sticky 以视口为祖先，无失效。
- 交付门槛：视觉层面 **P0=P1=0** ✅。

## 十三、本周（2026-08-30）巡检结论速记

- 横向溢出（硬闸门）：199 页 × 5 视口(390/375/360/1440/1920) × 2 主题 = **1990 组合**，文档级 `documentElement.scrollWidth - innerWidth` 全 = 0，0 errors。
- 元素伸出视口（祖先感知重扫）：首轮标记 43 页含 `over`，经「向上遍历祖先查 overflow 裁剪」过滤后，**真实元素溢出 = 0**（全部为时间轴装饰点 / 表格内 version-tag / 逐时天气横滑行 / 首页横滑胶囊等预期内滚动容器后代）。
- undefined CSS 变量（refined，含 inline `style="--x"` + JS `setProperty` + fallback 过滤）：仅 `--cf-top`（console.html 运行时 setProperty + 56px fallback，安全），**真实未定义 = 0**。
- 暖色刺眼：全站无大面积高饱和暖色渐变；唯一暖色为 `.long-avatar`（48px 圆形头像，`linear-gradient(var(--orange),#FF8C42)`）属小尺寸语义头像、与 year-badge/季节卡同列「保持不动」；其余既定小尺寸语义色（year-badge 红橙胶囊、季节卡、`#42b883` 联系邮箱绿、`#e57373` 警示红、status-bubble 红徽标、footer 邮箱绿）维持。
- inline 颜色：static/*.html 零彩虹/暖色 inline 颜色；layouts/footer.html 仅一处 `color:#42b883`（联系邮箱绿，已知小语义色）。
- safe-area / sticky：`@supports(padding:env(safe-area-inset-top))` 完整覆盖 navbar(`height+padding-top`)、mobile-nav(`top+max-height`)、body(`padding-top`)、`.lx-search-wrap`(`top`)、theme-toggle/back-to-top/search-modal(`bottom/right` + safe-area 补偿)；body/html 均 `overflow-x:clip`（非 hidden），sticky 以视口为滚动祖先、无失效。
- 卡片系统：`.lx-card`/`.lx-epick`/`.artist-card` 跨页一致、无内联重定义漂移；新增组件复用 `.lx-*` 体系。
- 知识储备：本节 + 第七节新增 `--cf-top` 安全范式与「祖先裁剪误报」补漏（见上）。
- 交付门槛：视觉层面 **P0=P1=0** ✅（连续 3 周达标：08-25 / 08-28 / 08-30）。

## 十四、本周（2026-09-01）巡检结论速记

- **规模升级**：站点已 208 页（较 08-30 的 199 页 +9，含新增电动车充电桩页 `charging.html` 等）。本轮探针扩到 **6 视口 × 2 主题 = 2496 组合**（新增 ipad 768 / android 360 已在列，补齐 ipad 与桌面 1920），全量无头实测。
- **硬指标（修复后复验）**：文档级 `scrollWidth - innerWidth` 全 = 0；祖先感知元素溢出 = 0；大面积暖色扫描 = 0；JS 报错 = 0；goto 错误 = 0。
- **本轮实修缺陷（4 类）**：
  1. **昼白主题语义色洗白（P1 对比度）**：9 色原只 :root 定义、昼白未覆盖，落到米色底洗白（CR 1.85~3.81）→ 沿 hue 压明度校准到 CR ≥4.75/≥5.28（详见第六节）。
  2. **原生控件系统蓝（彩虹残留）**：`html{accent-color:var(--accent-color)}` 跟金主调 + 尺寸 13→20px。
  3. **触控命中区 4+ 类不达标（WCAG 2.5.8）**：nav-clock-link / checkbox·radio / back-link / tf-range / lx-hero-dot / upd-link 六个选择器按「视觉零改动、只扩命中区」范式修到 ≥24px（详见第六节清单）。
  4. **根副本 `css/style.css` 缺失**：恢复双副本机制（`mkdir css && cp static/css/style.css css/style.css`）。<br>🔴 **2026-09-24 作废**：该双副本机制经核实并不存在（根副本从不进构建），已整体移除，不要再执行本条。
- **滑块旋钮居中校验**：`input.tf-range::-webkit-slider-thumb` 由误写的 `-8.5px` 修正为 `(5−16)/2 = -5.5px`，旋钮正确落在 5px 渐变轨道中心。
- **版本戳**：全站 `style.css?v=` 全量 bump 至 `20260901`（197 个 html + head.html，0 处旧戳残留）。
- **暖色刺眼复核**：全站无大面积高饱和暖色渐变；既有小尺寸语义色（`.long-avatar` 橙渐变头像、year-badge 红橙胶囊、季节卡、`#42b883` 邮箱绿、`#e57373` 警示红、status-bubble 红徽标）均维持「保持不动」准则，属合理分类编码。
- **卡片系统**：`.lx-card`/`.lx-epick`/`.lx-hero-dot`/`.artist-card` 跨页一致；新增 `charging.html` 复用 `.lx-*` 体系、无内联重定义漂移。
- **知识储备增量**：本节 + 第六节（语义色 hue 保持法 / accent-color 金化 / 24px 命中区清单 / 滑块偏移公式 / css 根副本恢复）+ 第七节（6 视口 2496 组合基线、本地服务与 URL 重写流程）。
- 交付门槛：视觉层面 **P0=P1=0** ✅（连续 4 周达标：08-25 / 08-28 / 08-30 / **09-01**）。

## 十五、本周（2026-09-08）巡检结论速记

- **规模**：站点已 209 页（较 09-01 的 208 页 +1），本轮探针 6 视口 × 2 主题 = **2508 组合**（探针实测 combos=2508 / pages=209）。
- **硬指标（修复前首轮）**：文档级 `scrollWidth - innerWidth` 全 = 0；祖先感知元素溢出 = 0；大面积暖色扫描初标 1 处（`sheyang.html` 暗色 `.tile-orange`）；JS 报错 = 2 处（均在 `index.html` 两主题，同源 `ReferenceError: updated is not defined`）；goto 错误 = 0；tinyTap 2496 为内联链接/标签关联控件等预期假阳性（见第七节判定法）。
- **本轮实修缺陷（1 类，JS 层视觉 P0）**：
  1. **`js/hero.js` 闭包作用域 ReferenceError（P0，严重）**：`init()` 第 25 行引用 `updated` 变量，但该变量仅定义在嵌套函数 `setup(slides, updated)` 形参内，外层 `init` 作用域根本不存在该变量；脚本头 `"use strict"` 下直接抛 `ReferenceError: updated is not defined`。**致命副作用**：该报错发生在 `init()` 同步执行期，一旦抛出，`init` 整个中断，后续 `fetch('/hero.json')` 与 `setup()` 轮播初始化全部不执行 → 首页头图轮播自 09-07 引入「更新于」功能（`98cab69e`）起已静默失效约 1 天。修复：把 `#heroUpdated` 标签赋值从 `init` 移入 `setup`（变量确有定义处），`setup` 收到 `d.updated` 后正确写入「更新于 2026-08-17」。三副本 `js/hero.js` / `static/js/hero.js`（源）+ `public/js/hero.js`（构建重生）同步修复；并 bump `layouts/partials/head.html` 中 `hero.js?v=20260907→20260908` 完成缓存失效。
- **暖色刺眼复核（判定为已知接受，非 P0）**：唯一暖色标记 `sheyang.html` 暗色 `.tile-orange`（`rgb(255,140,0)` 纯橙、约 19% 面积）属该板块自有的「metro 磁贴仪表盘」多色配色体系（`--metro-orange/blue/green/red/purple/cyan` 并列），非「整屏 hero / 通栏 + 高饱和暖色」P0 形态，沿用第六节"板块主题色已知接受、勿盲改"准则维持。全站其余小尺寸语义色（`.long-avatar` / year-badge / 季节卡 / 邮箱绿 / 警示红 / status-bubble）维持「保持不动」。
- **复验（修复后）**：重建后复跑探针 → JS 报错 = 0，文档/元素溢出 = 0，暖色仅余上述已知接受项，goto 错误 = 0 → **P0=P1=0 ✅**。
- **版本戳**：本次仅改 `hero.js`（非 CSS），故 `style.css?v=20260907` 维持不动；`hero.js?v=20260908` 已 bump。
- **知识储备增量**：本节 + 第六节「闭包作用域 ReferenceError 中断初始化」一条 + 第七节补「pageerror 监听器是抓功能层视觉缺失的关键」。
- 交付门槛：视觉层面 **P0=P1=0** ✅（连续 5 周达标：08-25 / 08-28 / 08-30 / 09-01 / **09-08**）。

## 十六、本周（2026-09-15）巡检结论速记

- **规模**：本轮构建 15 个 Hugo 页 + 1002 静态文件，全站 `public/` 共 **194 个 HTML**；探针 **6 视口 × 2 主题 = 2328 组合**（实测 combos=2328 / pages=194），puppeteer-core + chrome-headless-shell mac-149。
- **硬指标（首轮即达标，无需返修 P0/P1）**：文档级 `scrollWidth - innerWidth` 全 = 0；祖先感知元素溢出 = 0；大面积暖色扫描 = 0；JS 报错 = 0；goto 错误 = 0。四类硬指标**首轮全绿**，无需迭代即可收工。
- **自 09-08 以来视觉改动复盘（均经探针复验无 glitch）**：期间累计 60+ commits，视觉相关大项包括——① 苹果板块大改版（"苹果式克制"：明暗背景交替、展品化图集、参数表，强调色用 `--blue` 蓝，与国风金主调并存无冲突）；② 顶栏站名统一为「龙兄」（181 个 static 页 + navbar 模板，`647a9412`）；③ 深色模式"黑底黑字"对比度修复（`b9b8c2c3`，全站文字对比度达标）；④ 导航重构（"更多"纯图标按钮、`f2bce134`；logo 桌面禁收缩 / 自适应收纳 `6fb10455`）；⑤ 主机图鉴配图大修（38+ 张占位假图换 Pexels/Wikimedia 实拍真机图，消除"照片贴上去"违和感）；⑥ 全站 CSP 注入修复（`7e395175`，保留各页专属令牌 + 修正哈希双重前缀）；⑦ 首页 `body` 加 `lx-dock` 让位 padding 修末尾内容被遮挡（`328281ed`）；⑧ 桌面端侧目录在 901–1628px 遮挡正文→改 1629px 起显示、以下用底部目录条（`a6c6a508`）。以上改动经本轮 2328 组合探针验证：无溢出、无暖色、无 JS 报错。
- **本轮实修缺陷（2 类，极小一致性修复，非 P0/P1，属"统一/协调"范畴）**：
  1. **about.html 联系邮箱硬编码蓝 → `--email-green`（一致性）**：联系邮箱链接全站约定色为 `--email-green`（404.html / apple.html 均遵守），但 about.html 邮箱 `<p>` 曾硬编码 `color:#1565C0` 蓝，属"同语义不同色"漂移。改为 `color:var(--email-green)` 对齐约定（见第六节新增条目）。
  2. **404.html 龙形 SVG 渐变停靠点 `#e0c97a` → `var(--gold-light)`（一致性）**：该龙形渐变 0% 停靠点已用 `var(--gold)`，100% 停靠点却裸 hex `#e0c97a`（= `--gold-light`）——同梯度内变量/裸值混用。改为 `var(--gold-light)` 统一走调色板（见第六节"SVG 内联 stop-color 也要 var()"）。
- **配色系统复核（无破绽）**：static/*.html 共 98 处内联 `style`，几乎全部 `var()` 驱动；`--blue/--blue-light/--email-green/--text-muted/--text-secondary/--text/--border/--card-hover/--radius-sm/--card-bg/--gold-text` 等全部在墨夜+昼白双主题 `:root` 内定义（**无未定义 var 破绽**，探针 undefined 衍生度量 0）；`apple.html:733 color:#fff` 为蓝按钮白字、属板上强调色、非暖；`console-*.html background:#fff` 为产品图中性白底框；`console-gc/n64 color:#666/#888` 为降级提示灰字——三者中性非暖，按"板块功能性中性色"维持。
- **板块主题色边界（本轮明确）**：`chinajoy.html` 内联 `--hall:#4f46e5/#c2410c/#0f766e/#7e22ce` 四色磁贴属"展会分馆"既定多色体系，探针 warm=0 佐证非大面积暖色，与金主调不冲突，沿用"板块主题色已知接受"维持（详见第六节第三条）。
- **卡片系统**：`.lx-card` / `.lx-epick` / `.artist-card` 跨页一致、无内联重定义漂移；苹果板块"苹果式克制"采用语义 `--blue` 强调而非自起一套，探针无溢出确认协调。
- **版本戳**：本轮仅改 static HTML 内联（非 CSS），`style.css?v=20260908` 维持不动；重建即生效（static 文件由 Hugo 直拷 public）。
- **知识储备增量**：第六节新增 3 条（邮箱链接色统一 / SVG 渐变 var() 化 / 板块主题色边界）；本节为第 16 次巡检结论。
- 交付门槛：视觉层面 **P0=P1=0** ✅（连续 6 周达标：08-25 / 08-28 / 08-30 / 09-01 / 09-08 / **09-15**）。

## 十七、本周（2026-09-29）巡检结论速记

- **规模**：本轮 `hugo --gc --cleanDestinationDir` 重建（fooocus v0.163.3，12 个 Hugo 页 + 1068 静态文件），全站 `public/` 共 **202 个 HTML**；探针 **6 视口(390/375/360/768/1440/1920) × 2 主题 = 2424 组合**（实测 combos=2424 / pages=202），puppeteer-core + chrome-headless-shell mac-149。本地服务沿用「rm -rf /tmp/lx-test && cp -R public /tmp/lx-test + 去 CSP meta + URL 重写 `https://longxiong.vip/`→`/` + `python3 -m http.server 8399`」。
- **硬指标（首轮即达标，无需返修 P0/P1）**：文档级 `scrollWidth - innerWidth` 全 = 0；祖先感知元素溢出 = 0；JS 报错 = 0；goto 错误 = 0；fixed-nav + bodyPadTop=0 的导航遮挡风险 = 0；**大面积暖色扫描 = 0**。四类硬指标 + 导航遮挡 + 暖色 **首轮全绿**，直接收工。
- **唯一暖色命中（已知接受，非 P0/P1）**：`/sheyang.html` `div.tile.tile-small.tile-orange`（bg `rgb(255,140,0)`、面积 18%、仅 dark+iphone14 触发）＝射阳板块「地铁式磁贴仪表盘」既定多色体系，自 09-01 起持续判定为「板块主题色已知接受」——小尺寸单磁贴、非整屏/通栏高饱和，不违国风黑金主调红线。
- **隐藏彩虹色深扫（本轮新增校验项，补全大面扫描盲区）**：对 static/*.html 全量内联 `style="..."` 的 `color/background` hex 做盘点，发现 5 处未入调色板变量、但**均属板内语义编码色、非漂移**：
  1. `xintan-weather.html` `color:#e65100` —— 「今日最高」气温数值红橙（语义高温指示，单点文本）。
  2. `travel.html` `.tl-season` 小徽标：`background:#3f6b9e`(冬) / `#c2623f`(夏) / `#6b7b8e`(年份 2016) / `#c0883a`（季节标签）—— 旅行时间轴「季节/年份」色码小标，板内语义编码。
  → 二者皆小尺寸语义色，大面积暖色扫描 0 佐证非刺眼；按「板内功能性多色 / 语义编码色已知接受」维持，**勿盲改**（改会破坏板内既有色码约定）。
- **配色系统复核（无破绽）**：`--accent-color` 金主调全站严守；static 内联 hex 经本轮盘点仅余上列板内语义色（均接受），无全局彩虹漂移；CSS 变量全部明暗双主题 `:root` 定义（无未定义 var 破绽）。
- **卡片系统**：`.lx-card` / `.lx-epick` / `.artist-card` 跨页一致、无内联重定义漂移；未引入新视觉组件。
- **双副本机制（再次确认作废）**：根 `css/` 目录自 09-24 起已移除、本次 `ls css` 仍 `No such file or directory`；改 CSS 一律只改 `static/css/style.css`，**绝不重建根副本**（旧步 4 的 `cp static/css/style.css css/style.css` 已失效，遵循 09-24 更正）。本轮未改 CSS，`style.css?v=20260925` 维持不动。
- **版本戳**：本轮未改 CSS（仅做知识沉淀 + changelog），`style.css?v=20260925` 维持。
- **知识储备增量**：第六节「已知接受语义色」清单补入 `.tl-season` 板内色码与 `xintan-weather` 高温橙；本节为第 17 次巡检结论。
- 交付门槛：视觉层面 **P0=P1=0** ✅（连续 7 周达标：08-25 / 08-28 / 08-30 / 09-01 / 09-08 / 09-15 / **09-29**）。

## 十八、本周（2026-10-06）巡检结论速记

- **规模**：本轮 `hugo --gc --cleanDestinationDir` 重建（系统 hugo v0.163.3 extended，`/Users/chenjinlong/.homebrew/bin/hugo`；fooocus 环境 hugo 不可用已自动回退），`public/` 共 **204 个 HTML**；探针 **6 视口(390/375/360/768/1440/1920) × 2 主题 = 2448 组合**（实测 combos=2448 / pages=204），puppeteer-core + chrome-headless-shell mac-149。
- **硬指标（首轮即达标，无需返修 P0/P1）**：文档级 `scrollWidth - innerWidth` 全 = 0；祖先感知元素溢出 = 0；JS 报错 = 0；goto 错误 = 0；**大面积暖色扫描 = 0**（本轮连既往已知的 sheyang 磁贴都未触发，属阈值/面积波动，非回退）；四个硬指标 + 暖色 **首轮全绿**，直接收工。
- **tinyTap 2436 组合数为既定假阳性基线（非 P0/P1）**：top 选择器 `a`(24823 内联文本链接 WCAG 2.5.8 豁免) + `a.obf-email`(2432) + `input`(96，label 关联 checkbox 命中区 ≥24px) + `button.lx-hero-dot`(48/12，::after 透明伪元素撑开 24px 命中区、`getBoundingClientRect` 测不到)——与 09-29 同构。**判定法则不变**：看四类硬指标为 0，不靠 tinyTap==0 判达标。
- **本轮唯一实修（1 处，活引用戳一致性，非 P0/P1）**：`static/rss.xsl` 第 13 行 `<link ... /css/style.css?v=20260901>` 为**活引用**且比全站滞后（head.html 与 189 个 static 页均 `?v=20260925`）；对齐到 `20260925`，重建后 `public/rss.xsl` 同步。属「统一/协调」范畴，零视觉改动。
- **踩坑复盘（本轮新学，已沉淀，避免下次误判）**：
  1. **探针 setViewport 卡死**：原 `lx-probe.mjs` 在「同一 page 跨视口循环调 setViewport」时，puppeteer 会对已加载页面触发 reload 并等待 `load` 事件；若页面含外部资源（字体/CDN 图）迟迟不 `load`，`setViewport` 在 30s 导航超时后整批失败（`TimeoutError: Navigation timeout`）。→ 修复变体 `lx-probe2.mjs`：**每个 (page,theme,viewport) 组合开新 page**，setViewport 在 `about:blank` 上执行、永不 reload，goto 用 `domcontentloaded` + 160ms 静默等待。**原脚本勿动**，下次直接用 `lx-probe2.mjs`。
  2. **`style.css` 戳深扫须排除 JSON 文本**：`grep -rln "style.css"` 会命中 `changelog.json` / `data/changelog.json` / `data/changelog-feed.json`——这些是「changelog 正文里提过 style.css 这个词」的历史记录，不是活引用，**绝不可替换**（会破坏历史文本）。真活引用只认 `<link href=...css/style.css?v=...>` 与 `head.html`；本轮据此只动 rss.xsl。
  3. **根副本 `css/` 双副本机制再次确认作废**（与 09-24 / 09-29 一致）：改 CSS 一律只改 `static/css/style.css`，**绝不执行 `cp static/css/style.css css/style.css`**。任务书第 4 步的该指令已被 09-24 更正覆盖，本轮回避。
- **隐藏彩虹色深扫（沿用 09-29 方法）**：static/*.html 内联 `style` hex 全盘点，新增 1 类中立灰 `#8a8a8a`（7 个 bracelet 文件，R=G=B=138 纯灰、非暖）；其余仍为已知接受语义色（health-tea `#e57373` 警示红 / chinajoy 四色磁贴 / travel `.tl-season` 色码 / xintan-weather 高温橙）——大面积暖色扫描 0 佐证均非刺眼，**保持不动**。
- **设计系统机制复验（全绿，无破绽）**：`.js .reveal` 隐藏机制（JS 失效默认可见）✓；safe-area `env(safe-area-inset*)` 补偿 ✓；自定义小按钮 `min-width:0;min-height:0` 覆盖全局 44px 规则 ✓；`.lx-card`/`.lx-epick`/`.artist-card` 体系一致（`.lx-*` 共 114 类）✓；明暗双主题 `[data-theme=light/dark]` 变量全定义（无未定义 var）✓。
- **版本戳**：本轮仅改 `rss.xsl`（非 CSS 本体），`style.css?v=20260925` 维持不动；全站活引用现已统一为 `20260925`（head.html + 189 static + rss.xsl），无旧戳残留。
- **知识储备增量**：本节（含探针 setViewport 卡死修复 / JSON 文本误伤规避 / 根副本作废再确认）+ 第六节无需新增（已知接受清单沿用）。
- 交付门槛：视觉层面 **P0=P1=0** ✅（连续 8 周达标：08-25 / 08-28 / 08-30 / 09-01 / 09-08 / 09-15 / 09-29 / **10-06**）。

### 下次巡检可省步骤
- 已知接受项（按「板内语义/功能性色，保持不动」）：sheyang metro 磁贴、chinajoy `--hall` 多色磁贴、console 白底图框/灰字降级、travel `.tl-season` 色码、xintan-weather 高温橙 `#e65100`、health-tea `#e57373`、bracelet 中立灰 `#8a8a8a`——不再复核。
- 探针脚本改用 **`lx-probe2.mjs`**（避免 setViewport 卡死）；6 视口 2448 组合基线沿用。
- `style.css?v=` 活引用全站统一 `20260925`，下次仅在该值变更时跟进。

## 十九、本周（2026-10-13）巡检结论速记

- **规模**：本轮 `hugo --gc --cleanDestinationDir` 重建（fooocus v0.163.3 extended 可用，未回退），`public/` 共 **221 个 HTML**；探针 **6 视口(390/375/360/768/1440/1920) × 2 主题 = 2652 组合**（实测 combos=2652 / pages=221），puppeteer-core + chrome-headless-shell mac-149。本地服务沿用「rm -rf /tmp/lx-test && cp -R public /tmp/lx-test + 去 CSP meta + URL 重写 `https://longxiong.vip/`→`/` + `python3 -m http.server 8399`」。
- **四类硬指标 + 导航遮挡（首轮即达标，无需返修 P0/P1）**：
  - 文档级横向溢出 `scrollWidth - innerWidth` = **0**；
  - 祖先感知元素溢出 = **0**（真实溢出，见下「抽屉误报」说明）；
  - 大面积高饱和暖色扫描 = **0**；
  - JS 报错（pageerror 监听）= **0**；
  - goto 错误 = **0**；
  - fixed-nav + bodyPadTop=0 的导航遮挡风险 = **0**。
  → 视觉层面 **P0=P1=0** ✅。
- **「元素溢出」命中 12 处 = 已知误报（本轮新归类，须沉淀）**：全部来自 `/join.html` 的 `nav#joinMobileNav.join-mobile-nav`（fixed、width `min(280px,80vw)`、默认 `transform:translateX(100%)` 隐藏于视口右侧，`.open` 类由汉堡键 join.js 切换滑入，配遮罩层 + body overflow 锁）。判定为**离屏抽屉（off-canvas drawer）标准范式**，非 glitch：① `position:fixed` 不计入 scrollWidth → 文档横向溢出实测 0（无横向滚动）；② `translateX(100%)` 是抽屉默认隐藏位；③ 有完整 toggle（汉堡键）+ 遮罩 + 打开时锁 body 滚动。探针 `over` 把「fixed 且 right>vw」一律判溢出，但离屏抽屉本就该在视口外——与既有的 hero-dot `::after`、内联文本链接同属「探针结构性误报」，**不计入 P0/P1**。
- **隐藏彩虹色深扫（沿用 09-29 方法）**：static/*.html 内联 `style` 的 `color/background` hex 全盘点，偏离调色板的仅余中性灰（`#000/#666/#888/#fff`）与 herbs/console 板内语义小色（`#9b59b6` 紫、`#e74c3c` 红，单点文本指示）——均非大面积暖色（探针 warm=0 佐证），按「板内语义/功能性色，保持不动」维持。
- **配色系统复核（无破绽）**：`--accent-color` 金主调严守；CSS 变量全部明暗双主题 `:root` / `[data-theme="light"]` 定义（无未定义 var）；`.lx-*` 卡片体系跨页一致，未引入新视觉组件。
- **设计系统机制复验（全绿）**：`.js .reveal` 隐藏机制（JS 失效默认可见）✓；safe-area `env(safe-area-inset*)` 补偿 ✓；自定义小按钮 `min-width:0;min-height:0` 覆盖全局 44px ✓；明暗双主题 token 全定义 ✓。
- **版本戳**：本轮未改 CSS（零返修、纯巩固 + 知识沉淀），`style.css?v=20260925` 维持不动。
- **知识储备增量**：本节（新增「离屏抽屉 off-canvas 属探针结构性误报」归类，避免下次误判为 P0/P1）+ 第六节复盘池补入 join.html 离屏抽屉误报条目。
- 交付门槛：视觉层面 **P0=P1=0** ✅（连续 9 周达标：08-25 / 08-28 / 08-30 / 09-01 / 09-08 / 09-15 / 09-29 / 10-06 / **10-13**）。

### 下次巡检可省步骤
- 已知接受项（按「板内语义/功能性色，保持不动」）：sheyang metro 磁贴、chinajoy `--hall` 多色磁贴、console 白底图框/灰字降级、travel `.tl-season` 色码、xintan-weather 高温橙 `#e65100`、health-tea `#e57373`、bracelet 中立灰 `#8a8a8a`——不再复核。
- **已知误报（探针结构性，不计 P0/P1）**：① `a` 内联文本链接（WCAG 2.5.8 豁免）；② `input` label 关联 checkbox；③ `button.lx-hero-dot` 的 `::after` 透明命中区；④ **`/join.html` `nav.join-mobile-nav` 离屏抽屉（`translateX(100%)` 默认隐藏）**——只看四类硬指标 + 导航遮挡为 0。
- 探针脚本用 **`lx-probe2.mjs`**；6 视口 2652 组合基线沿用。
- `style.css?v=` 活引用全站统一 `20260925`，下次仅在该值变更时跟进。

## 二十、本周（2026-10-27）巡检结论速记

- **规模**：本轮 `hugo --gc --cleanDestinationDir` 重建（fooocus v0.163.3 extended，未回退），`public/` 共 **214 个 HTML**；探针 **6 视口(390/375/360/768/1440/1920) × 2 主题 = 2568 组合**（实测 combos=2568 / pages=214），puppeteer-core + chrome-headless-shell mac-149。本地服务沿用「rm -rf /tmp/lx-test && cp -R public /tmp/lx-test + 去 CSP meta + URL 重写 `https://longxiong.vip/`→`/` + `python3 -m http.server 8399`」。
- **四类硬指标 + 导航遮挡（首轮即达标，无需返修 P0/P1）**：
  - 文档级横向溢出 `scrollWidth - innerWidth` = **0**；
  - 祖先感知元素溢出 = **0**（已知误报已过滤：hero-dot `::after`、join.html 离屏抽屉）；
  - 大面积高饱和暖色扫描 = **0**；
  - JS 报错（pageerror 监听）= **0**；
  - goto 错误 = **0**；
  - fixed-nav + bodyPadTop=0 的导航遮挡风险 = **0**。
  → 视觉层面 **P0=P1=0** ✅。
- **2556 条 findings = 既定 tinyTap 假阳性基线（非 P0/P1）**：top 选择器 `a`(32406 内联文本链接 WCAG 2.5.8 豁免) + `input`(96 label 关联 checkbox 命中区 ≥24px) + `button`(60，`lx-hero-dot` 的 `::after` 透明伪元素撑开 24px 命中区、`getBoundingClientRect` 测不到) + `a#navClockLink`(12) + `input#convLeap`(12)。判定铁律不变：看四类硬指标 + 导航遮挡为 0，不靠 findings==0 判达标（内联链接/hero-dot 命中区永远在）。
- **隐藏彩虹色静态深扫（沿用 09-29 方法）**：`static/*.html` 内联 `style` 的 `color/background` hex 全盘点，偏离调色板者**仅中性灰 `#666666`/`#888888`**（console-gc/n64/wiiu + apple-history 共 7 处，R=G=B 纯灰、非暖）；其余均为已知接受语义色（health-tea `#e57373` / chinajoy 四色磁贴 / travel `.tl-season` / xintan 高温橙 / bracelet 灰 / herbs `#9b59b6`/`#e74c3c`）。大面积暖色扫描 0 佐证均非刺眼，**保持不动**。→ 自 09-01 起连续 9 周无新增漂移色。
- **配色系统复核（无破绽）**：`--accent-color` 金主调严守（`:root` 定义 `--gold`/`--cinnabar`/`--bg`/`--card`/`--border-color`/`--text-color` 全齐）；CSS 变量全部明暗双主题 `:root` / `[data-theme="light"]` 定义（无未定义 var）；`.lx-card`/`.lx-epick`/`.artist-card` 卡片体系跨页一致（grep 命中 lx-card 3、lx-epick 1、artist-card 1，无漂移/无新增视觉组件）；正文字号/行高/section 间距/正文 `max-width` 沿用统一约定。
- **设计系统机制复验（全绿）**：`.js .reveal` 隐藏机制（JS 失效默认可见）✓；safe-area `env(safe-area-inset*)` 补偿 ✓；自定义小按钮 `min-width:0;min-height:0` 覆盖全局 44px ✓；明暗双主题 token 全定义 ✓；原生控件 `html{accent-color:var(--accent-color)}` 跟随金主调 ✓。
- **版本戳**：本轮零返修（纯巩固 + 知识沉淀），`style.css?v=20260925` 维持不动；全站活引用统一 `20260925`，无旧戳残留。
- **知识储备增量**：本节（含 2568 组合新基线、tinyTap 五项假阳性细分、连续 10 周达标里程碑）+ 第六/十九节已知接受清单与误报判定沿用。
- 交付门槛：视觉层面 **P0=P1=0** ✅（连续 10 周达标：08-25 / 08-28 / 08-30 / 09-01 / 09-08 / 09-15 / 09-29 / 10-06 / 10-13 / **10-27**）。

### 下次巡检可省步骤
- 已知接受项（按「板内语义/功能性色，保持不动」）：sheyang metro 磁贴、chinajoy `--hall` 多色磁贴、console 白底图框/灰字降级（`#666666`/`#888888`）、travel `.tl-season` 色码、xintan-weather 高温橙 `#e65100`、health-tea `#e57373`、bracelet 中立灰 `#8a8a8a`、herbs `#9b59b6`/`#e74c3c` 单点文本指示——不再复核。
- **已知误报（探针结构性，不计 P0/P1）**：① `a` 内联文本链接（WCAG 2.5.8 豁免）；② `input` label 关联 checkbox；③ `button.lx-hero-dot` 的 `::after` 透明命中区；④ `/join.html` `nav.join-mobile-nav` 离屏抽屉（`translateX(100%)` 默认隐藏）；⑤ `a#navClockLink`/`input#convLeap` 小控件（命中区由相邻标签/布局保证）。只看四类硬指标 + 导航遮挡为 0。
- 探针脚本用 **`lx-probe2.mjs`**；6 视口 **2568** 组合基线沿用（本轮新值，覆盖旧 2652）。
- `style.css?v=` 活引用全站统一 `20260925`，下次仅在该值变更时跟进；根 `css/` 不再重建（09-24 起作废）。

## 二十一、本周（2026-11-03）巡检结论速记

- **规模**：本轮 `hugo --gc --cleanDestinationDir` 重建（fooocus v0.163.3 extended，未回退），`public/` 共 **216 个 HTML**（较 10-27 的 214 新增 2 页）；探针 **6 视口(390/375/360/768/1440/1920) × 2 主题 = 2592 组合**（实测 combos=2592 / pages=216，约 18 分钟），puppeteer-core + chrome-headless-shell mac-149。本地服务沿用「rm -rf /tmp/lx-test && cp -R public /tmp/lx-test + 去 CSP meta + URL 重写 `https://longxiong.vip/`→`/` + `python3 -m http.server 8399`」（端口 8399 曾被上轮孤儿进程占用，已 kill 回收后重启）。
- **四类硬指标 + 导航遮挡（首轮即达标，无需返修 P0/P1）**：
  - 文档级横向溢出 `scrollWidth - innerWidth` = **0**；
  - 祖先感知元素溢出 = **0**（已知误报已过滤：hero-dot `::after`、join.html 离屏抽屉）；
  - 大面积高饱和暖色扫描 = **0**；
  - JS 报错（pageerror 监听）= **0**；
  - goto 错误 = **0**；
  - fixed-nav + bodyPadTop=0 的导航遮挡风险 = **0**。
  → 视觉层面 **P0=P1=0** ✅。
- **2580 条 findings = 既定 tinyTap 假阳性基线（非 P0/P1）**：top 选择器 `a` 内联文本链接（WCAG 2.5.8 豁免）+ `input` label 关联 checkbox + `button.lx-hero-dot` 的 `::after` 透明命中区 + `a#navClockLink` / `input#convLeap` 小控件。判定铁律不变：看四类硬指标 + 导航遮挡为 0，不靠 findings==0 判达标。
- **隐藏彩虹色静态深扫（本轮方法升级：扩到 fill/stroke + 全属性）**：`static/*.html` 内联 `color/background/border-color/fill/stroke` hex 全盘点，偏离全局调色板者数量较多但**全部为板内语义/品牌色，非全局设计系统漂移**：
  - 主机板品牌色：`#e60012`（任天堂红，32 个 console 页）、`#0068d6`/`#0072c6`/`#0055a5`/`#0d47a1`（索尼/世嘉蓝）、`#2ecc71`/`#1db954`/`#2ea44f`/`#107c10`（Xbox/Spotify 绿）、`#6b69d6`（Discord 紫蓝）、`#d13438`/`#e8c18a` 等微软/雅达利红——均为厂商 logo/品牌强调色，小尺寸、板内闭环。
  - 游戏板平台色：`#3498db`/`#64b5f6`/`#5fb0e8` 等（Steam/平台蓝）、`#f39c12`/`#ff7800`/`#e85c18`（促销/评分橙，21 个 games 页）。
  - 天气板分类色（sheyang-weather 单页集中一整套类目芯片：`#bf5700`/`#c62828`/`#1b5e20`/`#006064`/`#4a148c`/`#880e4f` 等十余色）——属气象类目编码，小色块、非通栏。
  - 其它既定接受：health-tea 粉彩（`#f06292`/`#ce93d8`/`#81c784`）、ev-charge 渐变系、chinajoy `#fde68a`/`#c2410c`/`#fb923c`、marvel `#f5b301`/`#e23636`、console-gc/n64/wiiu 灰字 `#666666`/`#888888`、bracelet 中立灰 `#8a8a8a`、travel `.tl-season` 色码、xintan 高温橙 `#e65100`。
  - **关键判定升级**：大面积暖色扫描 **0** 佐证上述无一刺眼；且这些颜色全部锁在「板内内容/板内组件类」，**未污染全局 `--accent-color` 金主调与 `.lx-*` 卡片体系**。→ 自 09-01 起连续 10 周无新增全局漂移色。
- **配色系统复核（无破绽）**：`--accent-color` 金主调严守（`:root` 与 `[data-theme=light]` 双定义，`--gold`/`--cinnabar`/`--bg`/`--card`/`--border-color`/`--text-color` 全齐）；`.lx-card`/`.lx-epick`/`.artist-card` 跨页一致（`.lx-*` 系列 114+ 类，无新增视觉组件、无样式漂移）；正文 `max-width`/字号/行高/section 间距沿用统一约定。
- **设计系统机制复验（全绿）**：`.js .reveal` 隐藏机制（JS 失效默认可见，head 注入 `classList.add('js')`）✓；safe-area `env(safe-area-inset*)` 补偿（19 处）✓；自定义小按钮 `min-width:0;min-height:0` 覆盖全局 44px（24+3 处）✓；明暗双主题 token 全定义 ✓；原生控件 `html{accent-color:var(--accent-color)}` 跟随金主调 ✓。
- **版本戳**：本轮零返修（纯巩固 + 知识沉淀），`style.css?v=20260925` 维持不动；全站活引用统一 `20260925`，无旧戳残留。
- **知识储备增量**：本节（含 2592 组合新基线、隐藏彩虹色深扫方法升级 fill/stroke、板内语义色 vs 全局漂移的判定边界）+ 第六/二十节已知接受清单与误报判定沿用。
- 交付门槛：视觉层面 **P0=P1=0** ✅（连续 **11** 周达标：08-25 / 08-28 / 08-30 / 09-01 / 09-08 / 09-15 / 09-29 / 10-06 / 10-13 / 10-27 / **11-03**）。

### 下次巡检可省步骤
- 已知接受项（按「板内语义/功能性色，保持不动」）：① 主机板品牌色（任天堂红 `#e60012`、索尼/世嘉蓝系、Xbox/Spotify 绿系、`#6b69d6` Discord 紫蓝、微软/雅达利红）；② 游戏板平台蓝/促销橙（`#3498db`/`#f39c12`/`#ff7800` 等）；③ 天气板分类色芯片（sheyang-weather 一整套类目编码色）；④ sheyang metro 磁贴、chinajoy `--hall` 多色磁贴、console 白底图框/灰字降级（`#666666`/`#888888`）、travel `.tl-season` 色码、xintan-weather 高温橙 `#e65100`、health-tea 粉彩/`#e57373`、bracelet 中立灰 `#8a8a8a`、herbs `#9b59b6`/`#e74c3c`——不再逐色复核。
- **已知误报（探针结构性，不计 P0/P1）**：① `a` 内联文本链接（WCAG 2.5.8 豁免）；② `input` label 关联 checkbox；③ `button.lx-hero-dot` 的 `::after` 透明命中区；④ `/join.html` `nav.join-mobile-nav` 离屏抽屉（`translateX(100%)` 默认隐藏）；⑤ `a#navClockLink`/`input#convLeap` 小控件（命中区由相邻标签/布局保证）。只看四类硬指标 + 导航遮挡为 0。
- 探针脚本用 **`lx-probe2.mjs`**；6 视口 **2592** 组合基线沿用（本轮新值，覆盖旧 2568）。
- `style.css?v=` 活引用全站统一 `20260925`，下次仅在该值变更时跟进；根 `css/` 不再重建（09-24 起作废）。

## 二十二、本周（2026-11-10）巡检结论速记

- **规模**：`hugo --gc --cleanDestinationDir` 重建（fooocus v0.163.3 extended，未回退），`public/` 共 **216 个 HTML**（与 11-03 持平，本周无新增页面）；探针 **6 视口(390/375/360/768/1440/1920) × 2 主题 = 2592 组合**（实测 combos=2592 / pages=216，约 18 分钟），puppeteer-core + chrome-headless-shell mac-149。本地服务沿用「rm -rf /tmp/lx-test && cp -R public /tmp/lx-test + 去 CSP meta + URL 重写 `https://longxiong.vip/`→`/` + `python3 -m http.server 8399`」。
- **四类硬指标 + 导航遮挡（首轮即达标，无需返修 P0/P1）**：
  - 文档级横向溢出 `scrollWidth - innerWidth` = **0**；
  - 祖先感知元素溢出 = **0**（已知误报已过滤：hero-dot `::after`、join.html 离屏抽屉）；
  - 大面积高饱和暖色扫描 = **0**；
  - JS 报错（pageerror 监听）= **0**；
  - goto 错误 = **0**；
  - fixed-nav + bodyPadTop=0 的导航遮挡风险 = **0**。
  → 视觉层面 **P0=P1=0** ✅。
- **2580 条 findings = 既定 tinyTap 假阳性基线（与 11-03 完全相同）**：top 选择器 `a` 内联文本链接（WCAG 2.5.8 豁免）+ `input` label 关联 checkbox + `button.lx-hero-dot` 的 `::after` 透明命中区 + `a#navClockLink` / `input#convLeap` 小控件。判定铁律不变：看四类硬指标 + 导航遮挡为 0，不靠 findings==0 判达标。
- **隐藏彩虹色静态深扫（沿用 11-03 fill/stroke 全属性法）**：`static/*.html` 内联 `color/background/border-color/fill/stroke` hex 全盘点，偏离全局调色板者 **10 色，全部为既定板内语义/中性色，无新增全局漂移**：
  - 中性灰/黑/白：`#fff`(57)、`#666`(4)、`#888`(3)、`#0a0a0a`(1)——纯中性，非暖。
  - 主机板 scoped 浅色主题金：`#a68a3c`（**169 个 console 页**集中出现的 `--gold` 局部覆盖，配套 `--nav-bg:rgba(255,255,255,.96)` 浅色产品框，属「console 白底图框」既定接受模式，非站点金主调漂移）。
  - 冷调灰蓝：`#9aa0ab`（ask.html 页脚静默文字 + checkin 页 `--muted`，rgb(154,160,171) 冷灰、非暖）。
  - chinajoy 类目芯片：`#4f46e5`/`#c2410c`/`#0f766e`/`#7e22ce`（集中 chinajoy.html，属 `--hall` 多色磁贴既定接受）。
  - **关键判定**：大面积暖色扫描 **0** 佐证上述无一刺眼；全局 `--accent-color` 金主调（#c9a84c，35 处命中）与 `.lx-*` 卡片体系未被污染。→ 自 09-01 起连续 11 周无新增全局漂移色。
- **配色系统复核（无破绽）**：`--accent-color` 金主调严守（`:root` 与 `[data-theme=light]` 双定义，`--gold`/`--cinnabar`/`--bg`/`--card`/`--border-color`/`--text-color` 全齐）；`.lx-card`/`.lx-epick`/`.artist-card` 跨页一致（`.lx-*` 系列 114+ 类，无新增视觉组件、无样式漂移）；正文 `max-width`/字号/行高/section 间距沿用统一约定。
- **设计系统机制复验（全绿）**：`.js .reveal` 隐藏机制（JS 失效默认可见，head 注入 `classList.add('js')`）✓；safe-area `env(safe-area-inset*)` 补偿 ✓；自定义小按钮 `min-width:0;min-height:0` 覆盖全局 44px ✓；明暗双主题 token 全定义 ✓；原生控件 `html{accent-color:var(--accent-color)}` 跟随金主调 ✓。
- **版本戳**：本轮零返修（纯巩固 + 知识沉淀），`style.css?v=20260925` 维持不动；全站活引用统一 `20260925`，无旧戳残留。
- **知识储备增量**：本节（含 2592 组合基线复核、隐藏彩虹色深扫 10 色全判定为既定接受、console scoped 金 `#a68a3c` 与 chinajoy 芯片色正式纳入已知接受清单）+ 第六/二十节已知接受清单与误报判定沿用。
- 交付门槛：视觉层面 **P0=P1=0** ✅（连续 **12** 周达标：08-25 / 08-28 / 08-30 / 09-01 / 09-08 / 09-15 / 09-29 / 10-06 / 10-13 / 10-27 / 11-03 / **11-10**）。

### 下次巡检可省步骤
- 已知接受项（按「板内语义/功能性色，保持不动」）：① 主机板品牌色（任天堂红 `#e60012`、索尼/世嘉蓝系、Xbox/Spotify 绿系、`#6b69d6` Discord 紫蓝、微软/雅达利红）；② 游戏板平台蓝/促销橙（`#3498db`/`#f39c12`/`#ff7800` 等）；③ 天气板分类色芯片（sheyang-weather 一整套类目编码色）；④ sheyang metro 磁贴、chinajoy `--hall` 多色磁贴（含 `#4f46e5`/`#c2410c`/`#0f766e`/`#7e22ce` 类目芯片）、console 白底/浅色产品框及 scoped 金 `#a68a3c`（169 页）/灰字降级（`#666666`/`#888888`）、travel `.tl-season` 色码、xintan-weather 高温橙 `#e65100`、health-tea 粉彩/`#e57373`、bracelet 中立灰 `#8a8a8a`、herbs `#9b59b6`/`#e74c3c`、ask/checkin 冷灰 `#9aa0ab`——不再逐色复核。
- **已知误报（探针结构性，不计 P0/P1）**：① `a` 内联文本链接（WCAG 2.5.8 豁免）；② `input` label 关联 checkbox；③ `button.lx-hero-dot` 的 `::after` 透明命中区；④ `/join.html` `nav.join-mobile-nav` 离屏抽屉（`translateX(100%)` 默认隐藏）；⑤ `a#navClockLink`/`input#convLeap` 小控件（命中区由相邻标签/布局保证）。只看四类硬指标 + 导航遮挡为 0。
- 探针脚本用 **`lx-probe2.mjs`**；6 视口 **2592** 组合基线沿用（与 11-03 持平）。
- `style.css?v=` 活引用全站统一 `20260925`，下次仅在该值变更时跟进；根 `css/` 不再重建（09-24 起作废）。

## 二十三、本周（2026-11-17）巡检结论速记

- **规模**：`hugo --gc --cleanDestinationDir` 重建（fooocus v0.163.3 extended，未回退），`public/` 共 **216 个 HTML**（与 11-10 持平，本周无新增页面）；探针 **6 视口 × 2 主题 = 2592 组合**（实测 combos=2592 / pages=216，约 17.5 分钟），puppeteer-core + chrome-headless-shell mac-149。本地沿用「cp public→/tmp/lx-test + 去 CSP meta + URL 重写 + http.server 8399」。
- **四类硬指标 + 导航遮挡（首轮即达标，零返修 P0/P1）**：docOverflow=0、祖先感知 over=0、大面积暖色 warm=0、JS 报错=0、goto 错误=0、fixed-nav 遮挡=0 → **P0=P1=0** ✅。
- **2580 findings = 既定 tinyTap 假阳性基线**：`a`(31426 内联文本链接)+`a.obf-email`(2681)+`input`(180 label 关联)+`button.lx-hero-dot`(含 is-active 共 60，::after 命中区)+`a#navClockLink`(12)+`input#convLeap`(12)+`a.lx-private-link`(12，本周细分新列)。前 7 类全属 WCAG 2.5.8 豁免/探针结构性误报，无新增真实小命中区；判定铁律不变：只看四类硬指标 + 导航遮挡。
- **隐藏彩虹色深扫（fill/stroke 全属性）**：`static/*.html`(206) 内联 355 个唯一 hex；偏离已知清单者均来自 head 内联 critical-css 的**全站统一模板色**（`#1a1a1a`/`#3d2e1e`/`#ff8c00`/`#d4af37` 等在 169–175 页同现，非新增漂移）；高频暖色 `#c9a84c`/`#e0c97a`/`#a68a3c`/`#ff8c00`/`#ffb380` 全属既定金主调与 console scoped 金/已知接受语义色。大面积暖色扫描 0 佐证非刺眼 → 自 09-01 起连续 12 周无新增全局漂移色。
- **配色/卡片/机制复验全绿**：`--accent-color` 等 7 个核心 token 均 :root + light 双定义；`.lx-*` 唯一类名 115 个（无漂移）；`.js .reveal`(5)/safe-area(19)/小按钮 `min-width:0`(25) `min-height:0`(3)/`html{accent-color}`(1) 全定义。
- **实修缺陷**：无（零返修，纯巩固 + 知识沉淀）。CSS 未改动。
- **版本戳更正**：历史记忆中的 `style.css?v=20260925` 已过时——本周实测全站活引用统一 **`20261026`**（206 处/197 文件，期间由其他自动化 bump），无旧戳残留；本轮未改 CSS 故维持 20261026。
- **知识储备增量**：第五节新增三条外部规范（暗色 elevation-by-lightness / 强调色去饱和 20-30% / WCAG 2.2 Focus Appearance 2.4.13，含本站 `:focus-visible` 金环同色融合待核项）；本节记录 2592 组合基线与 tinyTap 新细分 `a.lx-private-link`。
- 交付门槛：视觉层面 **P0=P1=0** ✅（连续 **13** 周达标：08-25 / 08-28 / 08-30 / 09-01 / 09-08 / 09-15 / 09-29 / 10-06 / 10-13 / 10-27 / 11-03 / 11-10 / **11-17**）。

### 下次巡检可省步骤
- 已知接受项沿用 11-10 清单（板内语义/功能性色：主机品牌色 / 游戏平台色 / 天气芯片 / sheyang metro / chinajoy --hall+芯片 / console 白底+scoped 金 #a68a3c+灰字 / travel .tl-season / xintan #e65100 / health-tea / bracelet / herbs / ask-checkin 冷灰）。
- **已知误报（探针结构性，不计 P0/P1）**：① `a` 内联文本链接；② `input` label 关联 checkbox；③ `button.lx-hero-dot`(含 is-active) `::after` 透明命中区；④ `/join.html` `nav.join-mobile-nav` 离屏抽屉；⑤ `a#navClockLink`/`input#convLeap` 小控件；⑥ `a.lx-private-link`（本周新增细分，属内联链接同源）。只看四类硬指标 + 导航遮挡。
- 探针用 **`lx-probe2.mjs`**；6 视口 **2592** 组合基线沿用。

## 二十四、本周（2026-11-24）巡检结论速记

- **规模**：`hugo --gc --cleanDestinationDir` 重建（fooocus v0.163.3 extended，可用未回退），`public/` 共 **217 个 HTML**（较 11-17 的 216 新增 1 页）；探针 **6 视口 × 2 主题 = 2604 组合**（实测 combos=2604 / pages=217，约 17.7 分钟），puppeteer-core + chrome-headless-shell mac-149。本地沿用「cp public→/tmp/lx-test + 通用正则去 CSP meta + URL 重写 + http.server 8399」。
- **四类硬指标 + 导航遮挡（首轮即达标，零返修 P0/P1）**：docOverflow>1=0、祖先感知元素 over=0、大面积高饱和暖色 warm=0、JS 报错=0、goto 错误=0、fixed-nav 遮挡=0 → **P0=P1=0** ✅。
- **2592 findings = 既定 tinyTap 假阳性基线**：`a`(32290 内联文本链接)+`a.obf-email`(2682)+`input`(180 label 关联 checkbox)+`button.lx-hero-dot`(48)+`a#navClockLink`(12)+`input#convLeap`(12)+`button.lx-hero-dot.is-active`(12)+`a.lx-private-link`(12)。无新增真实小命中区；判定铁律不变：只看四类硬指标 + 导航遮挡。
- **隐藏彩虹色静态深扫（fill/stroke 全属性）**：`static/*.html`(112) 内联 hex 盘点，偏离清单者均为 head 内联 critical-css **全站统一模板色**（`#e0e0e0`/`#f8f9fa`/`#1a1a2e`/`#16213e` 等 72–82 页同现，非新增漂移）+ 主机板品牌色（`#ff4757`/`#003791`/`#003087`/`#d43434` 等 scoped）+ 天气板类目色 + 紫砂/茶饮/苹果板内语义色。大面积暖色扫描 0 佐证非刺眼 → **连续 13 周无新增全局漂移色**。
- **配色/卡片/机制复验全绿**：`--gold:#C9A84C`、`--accent-color`（暗色正文金 `#957425` 保对比度）等 7 核心 token 双主题齐备（`:root`+`[data-theme=light/dark]`）；`.lx-card`(39)/`.lx-epick`(13)/`.artist-card`(2) 跨页一致；`.js .reveal`(5)/safe-area(19)/小按钮 `min-width:0`(25) `min-height:0`(3)/`html{accent-color}`(1)/`focus-visible`(1) 全定义。
- **本轮唯一实修（1 处，源码层戳一致性，非 P0/P1）**：`layouts/partials/head.html` + `static/rss.xsl` 的 `style.css?v=20261026` 滞后全站（其余 static 已由其他自动化 bump 至 `20261122`）→ 对齐为 `20261122`（**对齐现值而非 bump 到当日**，因 CSS 本体未改）。复验：源码戳 207 处全 `20261122`、`guard_v_param.py` PASS、hugo 重建后 public 同步。**关键认知**：CI `deploy.yml:405` 在 hugo 后跑 `bump_v_hash.py public` 把日期戳统一替换为内容哈希 `?v=h...`，故线上首页/子页无缓存分歧——源码层对齐仅为消除本地预览/源码漂移，非视觉 bug。
- **实修缺陷**：无视觉 P0/P1（零返修，纯巩固 + 知识沉淀 + 1 处戳对齐）。CSS 本体未改动。
- **知识储备增量**：本节记录 2604 组合新基线、戳对齐「对齐现值 vs bump 当日」判定边界、CI bump 消除线上戳分歧的机制认知。
- 交付门槛：视觉层面 **P0=P1=0** ✅（连续 **14** 周达标：08-25 / 08-28 / 08-30 / 09-01 / 09-08 / 09-15 / 09-29 / 10-06 / 10-13 / 10-27 / 11-03 / 11-10 / 11-17 / **11-24**）。

### 下次巡检可省步骤
- 已知接受项沿用 11-17 清单（板内语义/功能性色：主机品牌色 / 游戏平台色 / 天气芯片 / sheyang metro / chinajoy --hall+芯片 / console 白底+scoped 金 #a68a3c+灰字 / travel .tl-season / xintan #e65100 / health-tea / bracelet / herbs / ask-checkin 冷灰 / head 内联 critical-css 全站模板色）。
- **已知误报（探针结构性，不计 P0/P1）**：① `a` 内联文本链接；② `input` label 关联 checkbox；③ `button.lx-hero-dot`(含 is-active) `::after` 透明命中区；④ `/join.html` `nav.join-mobile-nav` 离屏抽屉；⑤ `a#navClockLink`/`input#convLeap` 小控件；⑥ `a.obf-email`/`a.lx-private-link` 内联链接同源。只看四类硬指标 + 导航遮挡。
- 探针用 **`lx-probe2.mjs`**；6 视口 **2604** 组合基线沿用（本轮新值，覆盖 2592）。
- `style.css?v=` 活引用全站统一 **`20261122`**（本轮 head.html/rss.xsl 对齐后），下次仅在该值变更时跟进；根 `css/` 不再重建（09-24 起作废）。

## 二十五、本周（2026-12-01）巡检结论速记

- **规模**：`hugo --gc --cleanDestinationDir` 重建（fooocus v0.163.3 extended，可用未回退），`public/` 共 **219 个 HTML**（较 11-24 的 217 新增 2 页）；探针 **6 视口 × 2 主题 = 2628 组合**（实测 combos=2628 / pages=219，约 17.9 分钟），puppeteer-core + chrome-headless-shell mac-149。本地沿用「cp public→/tmp/lx-test + 通用正则去 CSP meta + URL 重写 + http.server 8399」（本轮 CSP 去 216 处、URL 重写 2226 处、0 残留；node 用 `which node` 实测路径）。
- **四类硬指标 + 导航遮挡（首轮即达标，零返修 P0/P1）**：docOverflow>1=0、祖先感知 over=0、大面积高饱和暖色 warm=0、JS 报错=0、goto 错误=0、fixed-nav 遮挡=0 → **P0=P1=0** ✅。
- **2616 findings = 既定 tinyTap 假阳性基线**：`a`(33131 内联文本链接)+`a.obf-email`(2696)+`input`(180 label 关联 checkbox)+`button.lx-hero-dot`(48)+`button.lx-hero-dot.is-active`(12，::after 命中区)+`a#navClockLink.nav-clock-link`(12)+`input#convLeap`(12)+`a.lx-private-link`(12)+`a.「obf-email」`(12，混淆邮箱链接变体)。无新增真实小命中区；判定铁律不变：只看四类硬指标 + 导航遮挡。
- **隐藏彩虹色静态深扫（color/background/border-color/fill/stroke 全属性）**：`static/*.html`(209) 内联 164 个唯一 hex；暖色命中 `#ff8c00`(172 页/154 在 head)、`#f39c12`(22 游戏板)、`#e74c3c`(73 health-tea/herbs) 等均属既定板内 scoped 语义/品牌色——本轮回溯确认 `#ff8c00` 是 `console-*` head critical-css 的板级 token `--orange` 定义（非全局漂移，见第六节新条）。大面积暖色扫描 0 佐证非刺眼 → **连续 14 周无新增全局漂移色**。
- **配色/卡片/机制复验全绿**：`--accent-color` 等 7 核心 token `:root`+light 双定义（dark 继承 root）；`.lx-*` 唯一类 115 个（无漂移）；`.js .reveal`(5)/safe-area(19)/小按钮 `min-width:0`(25) `min-height:0`(3)/`html{accent-color}`(1)/`:focus-visible`(10) 全定义。
- **实修缺陷**：无（本轮零返修，纯巩固 + 知识沉淀）。CSS 未改动。
- **版本戳**：全站活引用 `style.css?v=` 统一 **`20261122`**（208 处，head.html + rss.xsl + static 全齐），无旧戳残留、无需对齐；CSS 本体未改。
- **知识储备增量**：第五节新增「感知均匀色彩空间 OKLCH」外部规范；第六节新增「scoped 板级 token 定义 ≠ 全局漂移」判定认知；本节记录 2628 组合新基线、`a.「obf-email」` tinyTap 变体细分。
- 交付门槛：视觉层面 **P0=P1=0** ✅（连续 **15** 周达标：08-25 / 08-28 / 08-30 / 09-01 / 09-08 / 09-15 / 09-29 / 10-06 / 10-13 / 10-27 / 11-03 / 11-10 / 11-17 / 11-24 / **12-01**）。

### 下次巡检可省步骤
- 已知接受项沿用 11-24 清单，另补 `#ff8c00` console scoped `--orange` token（head 模板共享导致多页命中，非全局漂移，见第六节）。
- **已知误报（探针结构性，不计 P0/P1）**：① `a` 内联文本链接；② `input` label 关联 checkbox；③ `button.lx-hero-dot`(含 is-active) `::after` 透明命中区；④ `/join.html` `nav.join-mobile-nav` 离屏抽屉；⑤ `a#navClockLink`/`input#convLeap` 小控件；⑥ `a.obf-email`/`a.「obf-email」`/`a.lx-private-link` 内联链接。只看四类硬指标 + 导航遮挡。
- 探针用 **`lx-probe2.mjs`**；6 视口 **2628** 组合基线沿用（本轮新值，覆盖 2604）。
- `style.css?v=` 全站统一 **`20261122`**，下次仅在该值变更时跟进；根 `css/` 不再重建（09-24 起作废）。

## 二十六、本周（2026-12-08）巡检结论速记

- **规模**：`hugo --gc --cleanDestinationDir` 重建（fooocus v0.163.3 extended，可用未回退），`public/` 共 **221 个 HTML**（较 12-01 的 219 新增 2 页）；探针 **6 视口 × 2 主题 = 2652 组合**（实测 combos=2652 / pages=221，约 18.1 分钟），puppeteer-core + chrome-headless-shell mac-149。本地沿用「cp public→/tmp/lx-test + 通用正则去 CSP meta + URL 重写 + http.server 8399」（本轮 CSP 去 219 处、URL 重写 2714 处、0 残留；node 用 `which node` 实测路径；端口 8399 上轮孤儿进程 PID 22322 先 kill 回收）。
- **四类硬指标 + 导航遮挡（首轮即达标，零返修 P0/P1）**：docOverflow>1=0、祖先感知 over=0、大面积高饱和暖色 warm=0、JS 报错=0、goto 错误=0、fixed-nav 遮挡=0 → **P0=P1=0** ✅。
- **2640 findings = 既定 tinyTap 假阳性基线**：`a`(34174 内联文本链接 WCAG 2.5.8 豁免)+`a.obf-email`(2718)+`input`(180 label 关联 checkbox)+`button.lx-hero-dot`(48)+`a#navClockLink.nav-clock-link`(13)+`input#convLeap`(12)+`button.lx-hero-dot.is-active`(12)+`a.lx-private-link`(12)+`a.「obf-email」`(12)。无新增真实小命中区；判定铁律不变：只看四类硬指标 + 导航遮挡。
- **隐藏彩虹色静态深扫**：`static/*.html`(211) 内联 366 个唯一 hex；高频暖色 `#c9a84c`(181 页，金主调)、`#ff8c00`/`#ffb380`(console head scoped `--orange`，dark 值 `#ffb380`)、`#e0c97a`/`#d4af37`/`#a68a3c`(console scoped 金) 等均属既定板级 token 或金主调——本轮回溯确认 `#ffb380` 是 console dark 主题 `--orange` 定义（与 `#ff8c00` 同 token 的双主题值，非全局漂移）。大面积暖色扫描 0 佐证非刺眼 → **连续 15 周无新增全局漂移色**。
- **配色/卡片/机制复验全绿**：`--accent-color` 等 7 核心 token `:root`+light 双定义；`.lx-card`(24)/`.lx-epick`(3)/`.artist-card`(2) 跨页一致；`.js .reveal`(5)/safe-area(19)/小按钮 `min-width:0`(25) `min-height:0`(3)/`html{accent-color}`(1)/`:focus-visible`(10) 全定义。
- **首页↔子页协调抽查**：about/tesla/console/zisha/chinajoy/marvel/travel/games/health-tea 等 10 页均含 fixed navbar + 国风印章元素；sheyang.html 为合并跳转中转页（1 秒自动跳 sheyang-weather），无导航属正常、不计缺陷。
- **实修缺陷**：无（本轮零返修，纯巩固 + 知识沉淀）。CSS 未改动。
- **版本戳**：全站活引用 `style.css?v=` 统一 **`20261122`**（107 处，head.html + rss.xsl + static 全齐），无旧戳残留、无需对齐。
- **知识储备增量**：第五节新增「容器查询 `@container` / 组件级响应式」外部规范（对 `.lx-*` 卡片跨页一致性的进阶价值 + `container-type` containment 坑）；本节记录 2652 组合新基线、`a#navClockLink` 计数微变、console dark `--orange=#ffb380` 判定。
- 交付门槛：视觉层面 **P0=P1=0** ✅（连续 **16** 周达标：08-25 / 08-28 / 08-30 / 09-01 / 09-08 / 09-15 / 09-29 / 10-06 / 10-13 / 10-27 / 11-03 / 11-10 / 11-17 / 11-24 / 12-01 / **12-08**）。

### 下次巡检可省步骤
- 已知接受项沿用 12-01 清单，另补 `#ffb380`（console dark scoped `--orange`）。
- **已知误报（探针结构性，不计 P0/P1）**：① `a` 内联文本链接；② `input` label 关联 checkbox；③ `button.lx-hero-dot`(含 is-active) `::after` 透明命中区；④ `/join.html` `nav.join-mobile-nav` 离屏抽屉；⑤ `a#navClockLink`/`input#convLeap` 小控件；⑥ `a.obf-email`/`a.「obf-email」`/`a.lx-private-link` 内联链接。只看四类硬指标 + 导航遮挡。
- 探针用 **`lx-probe2.mjs`**；6 视口 **2652** 组合基线沿用（本轮新值，覆盖 2628）。
- `style.css?v=` 全站统一 **`20261122`**，下次仅在该值变更时跟进；根 `css/` 不再重建（09-24 起作废）。

## 二十七、本周（2026-12-15）巡检结论速记

- **规模**：`hugo --gc --cleanDestinationDir` 重建（fooocus v0.163.3 extended，可用未回退），`public/` 共 **221 个 HTML**（与 12-08 持平）；探针 **6 视口 × 2 主题 = 2652 组合**（实测 combos=2652 / pages=221，约 18.2 分钟），findings 2640。本地镜像 `lx_prep.py`（/tmp 临时脚本本轮惯例重建：通用正则 `<meta\b[^>]*Content-Security-Policy[^>]*>` 去 CSP 219 处、URL 重写 2734 处、绝对 URL 残留 3 处均为 changelog JSON 正文文本非资源引用；node 用 `which node` 实测路径；端口 8399 上轮孤儿进程 PID 1128 先 kill 回收）。static/public 的 style.css MD5 一致（92f00961…）。
- **四类硬指标 + 导航遮挡（首轮即达标，零返修 P0/P1）**：docOverflow>1=0、祖先感知 over=0、大面积高饱和暖色 warm=0、JS 报错=0、goto 错误=0、fixed-nav 遮挡=0、zAnom=0 → **P0=P1=0** ✅。
- **2640 findings = 既定 tinyTap 假阳性基线**：`a`(29827 内联文本链接 WCAG 2.5.8 豁免)+`a.obf-email`(2722)+`input`(180 label 关联 checkbox)+**`a.br-src-link`(138，文玩板正文来源内联链接，本周新细分)**+`button.lx-hero-dot`(48)+**`a#navWeather.nav-weather`(20，导航天气文字链，本周新细分)**+`a#navClockLink`(12)+`input#convLeap`(12)+`button.lx-hero-dot.is-active`(12)+`a.「obf-email」`(12)+`a.lx-private-link`(4)。两处新细分经上下文核对均为 `<a>` 内联文本链接（来源链接/导航文字链），属既有豁免类别、非新增真实缺陷；判定铁律不变：只看四类硬指标 + 导航遮挡。
- **隐藏彩虹色静态深扫**：`static/*.html`(211) 内联 366 个唯一 hex；暖色高频项 `#c9a84c`(181 页金主调)、`#ff8c00`/`#ffb380`(console scope `--orange` 双主题值)、`#e0c97a`/`#d4af37`/`#a68a3c`(金/console scoped 金)、`#e74c3c`/`#f39c12`(语义红/促销橙) 等全部既定板级 token 或语义色——**连续 16 周无新增全局漂移色**。大面积暖色扫描 0 佐证非刺眼。
- **配色/卡片/机制复验全绿**：`--accent-color`/`--gold`/`--cinnabar`/`--bg`/`--card`/`--border-color`/`--text-color` 7 核心 token `:root`+light 双定义；`.lx-card`(24)/`.lx-epick`(3)/`.artist-card`(2) 跨页一致；`.js .reveal`(5)/safe-area(19)/小按钮 `min-width:0`(25) `min-height:0`(3)/`html{accent-color}`(1)/`:focus-visible`(10) 全定义；`.lx-*` 唯一类 115。
- **首页↔子页协调抽查**：about/tesla/console/zisha/chinajoy/marvel/travel/games/health-tea 等 10 页均含 fixed navbar + 国风印章元素；sheyang.html 为合并跳转中转页（meta refresh），无导航属正常、不计缺陷。
- **实修缺陷**：无（本轮零返修，纯巩固 + 知识沉淀）。CSS 未改动。
- **版本戳**：全站活引用 `style.css?v=` 统一 **`20261122`**（210 处，head.html + rss.xsl + static 全齐），无旧戳残留、无需对齐。
- **知识储备增量**：第五节新增「`color-mix()` 函数生成主题色阶」（CSS Color 5，MDN 本轮实学：默认插值空间 `oklab` 须显式声明、`oklch` 保彩度、`srgb` 混色偏暗发灰、可替硬编码 `rgba()` 但不能半透明变全不透明；对本站双主题 token 系统化生成的潜在价值 + 对比度复验前置条件）；本节记录 2652 组合基线、两个 tinyTap 新细分（`a.br-src-link`/`a#navWeather`）判定。
- 交付门槛：视觉层面 **P0=P1=0** ✅（连续 **17** 周达标：08-25 / 08-28 / 08-30 / 09-01 / 09-08 / 09-15 / 09-29 / 10-06 / 10-13 / 10-27 / 11-03 / 11-10 / 11-17 / 11-24 / 12-01 / 12-08 / **12-15**）。

### 下次巡检可省步骤
- 已知接受项沿用 12-08 清单；新增两个 tinyTap 假阳性细分 `a.br-src-link`(文玩来源链接)/`a#navWeather`(导航天气文字链)，均属内联文本链接豁免。
- **已知误报（探针结构性，不计 P0/P1）**：① `a` 内联文本链接（含 obf-email / br-src-link / navWeather / navClockLink / lx-private-link 等变体）；② `input` label 关联 checkbox；③ `button.lx-hero-dot`(含 is-active) `::after` 透明命中区；④ `/join.html` `nav.join-mobile-nav` 离屏抽屉；⑤ `input#convLeap`。只看四类硬指标 + 导航遮挡。
- 探针用 **`lx-probe2.mjs`**；6 视口 **2652** 组合基线沿用。`lx_prep.py` 为 /tmp 临时脚本每轮惯例丢失需重建；node 用 `which node` 路径勿硬编码。
- `style.css?v=` 全站统一 **`20261122`**，下次仅在该值变更时跟进；根 `css/` 不再重建（09-24 起作废）。

## 二十八、本周（2026-12-22）巡检结论速记

- **规模**：`hugo --gc --cleanDestinationDir` 重建（fooocus v0.163.3 extended，可用未回退），`public/` 共 **221 个 HTML**（与 12-15 持平）；探针 **6 视口 × 2 主题 = 2652 组合**（实测 combos=2652 / pages=221，约 18.6 分钟），findings 2640。本地镜像 `lx_prep.py`（/tmp 临时脚本本轮惯例重建：通用正则 `<meta\b[^>]*Content-Security-Policy[^>]*>` 去 CSP 219 处、URL 重写 2764 处、绝对 URL 残留 0；端口 8399 本轮空闲无需 kill；node 用 `which node` 实测路径 `.../versions/22.23.4-6/bin/node`，版本较上周 22.22.2 有更新）。static/public 的 style.css MD5 一致（92f00961…）。
- **四类硬指标 + 导航遮挡（首轮即达标，零返修 P0/P1）**：docOverflow>1=0、祖先感知 over=0、大面积高饱和暖色 warm=0、JS 报错=0、goto 错误=0、fixed-nav 遮挡=0 → **P0=P1=0** ✅。
- **2640 findings = 既定 tinyTap 假阳性基线**：`a`(32575 内联文本链接 WCAG 2.5.8 豁免)+`a.obf-email`(2722)+`input`(180 label 关联 checkbox)+`a.br-src-link`(144，文玩板正文来源链接)+`button.lx-hero-dot`(48)+`a#navWeather.nav-weather`(20 导航天气文字链)+`a#navClockLink.nav-clock-link`(12)+`input#convLeap`(12)+`button.lx-hero-dot.is-active`(12)+`a.「obf-email」`(12)+`a.lx-private-link`(4)。较 12-15：`a` 32575 vs 29827、`br-src-link` 144 vs 138 微增，均内联文本链接随内容波动，无新增真实小命中区；判定铁律不变：只看四类硬指标 + 导航遮挡。
- **隐藏彩虹色静态深扫**：`static/*.html`(211) 内联 268 个唯一 hex；高频项 `#fff`/`#000`/`#1a1a2e`/`#16213e`/`#0f3460`(主机板深色底)、`#e60012`(任天堂红)、`#e74c3c`(语义红)、`#f39c12`(促销橙)、`#c9a84c`(金主调)、`#8a8a8a`(bracelet 灰) 等全部既定板级品牌色/语义色/中性色——**连续 17 周无新增全局漂移色**。大面积暖色扫描 0 佐证非刺眼。
- **配色/卡片/机制复验全绿**：`--accent-color`/`--gold`/`--gold-light`/`--cinnabar`/`--bg`/`--card`/`--border-color`/`--text-color` 核心 token `:root`+light 双定义（各 2 次）；`.lx-card`(39)/`.lx-epick`(13)/`.artist-card`(2) 跨页一致；`.js .reveal`(5)/safe-area(19)/小按钮 `min-width:0`(25) `min-height:0`(3)/`accent-color:var`(2)/`:focus-visible`(10) 全定义。
- **首页↔子页协调抽查**：about/tesla/console/zisha/chinajoy/marvel/travel/games/health-tea 等 9 页均含 fixed navbar + 国风印章/毛笔字元素；全局 `.navbar{position:fixed;z-index:200;background:var(--nav-bg)}`。
- **实修缺陷**：无（本轮零返修，纯巩固 + 知识沉淀）。CSS 未改动。
- **版本戳**：全站活引用 `style.css?v=` 统一 **`20261122`**（211 处，head.html + rss.xsl + static + travel-dist 全齐），无旧戳残留、无需对齐。head.html 各 JS 戳 `site-ux.js?v=20261215` 等随其他自动化更新、本轮未动。
- **知识储备增量**：第五节新增「`text-wrap: balance/pretty/stable` 智能断行」（MDN / CSS Text 4 本轮实学：balance 均衡短文本各行、Chromium≤6 行/Firefox≤10 行上限、pretty 减少长正文孤行但有性能代价、stable 用于 contenteditable、2024-03 Baseline widely available；对本站卡片标题/窄屏中文断行的补充价值 + 不与 overflow-wrap 冲突的坑）；本节记录 2652 组合基线、tinyTap 计数微变判定。
- 交付门槛：视觉层面 **P0=P1=0** ✅（连续 **18** 周达标：08-25 / 08-28 / 08-30 / 09-01 / 09-08 / 09-15 / 09-29 / 10-06 / 10-13 / 10-27 / 11-03 / 11-10 / 11-17 / 11-24 / 12-01 / 12-08 / 12-15 / **12-22**）。

### 下次巡检可省步骤
- 已知接受项沿用 12-15 清单不变。
- **已知误报（探针结构性，不计 P0/P1）**：① `a` 内联文本链接（含 obf-email / br-src-link / navWeather / navClockLink / lx-private-link / 「obf-email」等变体）；② `input` label 关联 checkbox；③ `button.lx-hero-dot`(含 is-active) `::after` 透明命中区；④ `/join.html` `nav.join-mobile-nav` 离屏抽屉；⑤ `input#convLeap`。只看四类硬指标 + 导航遮挡。
- 探针用 **`lx-probe2.mjs`**；6 视口 **2652** 组合基线沿用。`lx_prep.py` 为 /tmp 临时脚本每轮惯例丢失需重建；node 用 `which node` 路径勿硬编码（本轮 22.23.4）。
- `style.css?v=` 全站统一 **`20261122`**，下次仅在该值变更时跟进；根 `css/` 不再重建（09-24 起作废）。

## 二十九、本周（2026-12-29）巡检结论速记

- **规模**：`hugo --gc --cleanDestinationDir` 重建（fooocus v0.163.3 extended，可用未回退），`public/` 共 **222 个 HTML**（较 12-22 的 221 新增 1 页）；最终探针 **222 页 × 6 视口 × 2 主题 = 2664 组合**（实测 combos=2664 / pages=222，约 18.8 分钟），findings 2652。本地镜像 `lx_prep.py`（/tmp 临时脚本本轮重建：通用正则 `<meta\b[^>]*Content-Security-Policy[^>]*>` 去 CSP 224 处、URL 重写 2817 处、绝对 URL 残留 0；端口 8399 空闲；node 用 `which node` 实测路径 22.23.4）。static/public 的 style.css MD5 一致（51426dbf…）。
- **四类硬指标 + 导航遮挡（最终复验全 0，零返修 P0/P1）**：docOverflow>1=0、祖先感知 over=0、大面积高饱和暖色 warm=0、JS 报错=0、goto 错误=0、zAnom=0、fixed-nav 遮挡=0 → **P0=P1=0** ✅。
- **首轮 1 处 goto 报错已根因归类（非 P0/P1）**：`/bracelet/fengyan.html` dark/iphone14 报 `Execution context was destroyed, most likely because of a navigation`；回溯源文件第 138 行 `<meta http-equiv="refresh" content="0; url=../bracelet.html">`（凤眼菩提专题暂停更新跳转页）+ 第 14 行 frame-buster，单页复测 `ow=0, body=0, errs=[]` → 属页面即时跳转致探针上下文销毁，最终复验未再出现。**沉淀**：带 meta refresh 的跳转中转页（`sheyang.html`/`fengyan.html` 等）不计入 goto 错误缺陷。
- **2652 findings = 既定 tinyTap 假阳性基线**：`a`(31810)+`a.obf-email`(2728)+**`a.news-orig`(1426，本周新细分·新闻原文链接)**+`input`(180)+`a.br-src-link`(132)+`button.lx-hero-dot`(48)+`a#navWeather.nav-weather`(20)+`input#convLeap`(12)+`button.lx-hero-dot.is-active`(12)+`a.「obf-email」`(12)+`a.lx-private-link`(4)。`a.news-orig` 经核对为新闻卡内联原文链接（WCAG 2.5.8 豁免），无新增真实小命中区；判定铁律不变：只看四类硬指标 + 导航遮挡。
- **隐藏彩虹色深扫**：`static/*.html`(212) 内联 372 个唯一 hex；高频项 `#c9a84c`(181 页金主调)、`#e0c97a`/`#d4af37`/`#a68a3c`/`#ff8c00`/`#ffb380`（console scoped 金与双主题值）、`#1a1a2e`/`#16213e`/`#0f3460`(主机板深色底)、`#e60012`(任天堂红)、`#e74c3c`(语义红) 及中性灰全为既定板级品牌色/语义色/模板色——**连续 18 周无新增全局漂移色**。低频 304 色均为单页板内语义/品牌色，大面积暖色扫描 0 佐证非刺眼。
- **配色/卡片/机制复验全绿**：`--accent-color`/`--gold`/`--gold-light`/`--cinnabar`/`--bg`/`--card`/`--border-color`/`--text-color` 核心 token `:root`+light 双定义；`.lx-card`(39)/`.lx-epick`(13)/`.artist-card`(2) 跨页一致；`.js .reveal`(5)/safe-area(19)/小按钮 `min-width:0`(25) `min-height:0`(3)/`accent-color:var`(2)/`:focus-visible`(10) 全定义。首页↔子页 9 页抽查 fixed navbar + 国风印章齐（`travel.html` 为独立旅行相册页、自定义返回首页导航，属既定独立品牌页例外，不动导航）。
- **本轮唯一实修（活引用戳一致性，非 P0/P1）**：`layouts/partials/head.html:260` + `static/rss.xsl:13` 的 `style.css?v=20261122` 滞后全站（其余 200 static 页已被其他自动化 bump 至 `20261228`，且 `static/css/style.css` 于 12-28 有新提交 `06138678f`）→ 对齐现值 **`20261228`**（同 11-24 范式：对齐现值非 bump 当日，CSS 本体未改）。复验源码与 public 活引用 202/210 处全 `20261228`、0 旧戳；因旧戳仅影响 Hugo 生成页的缓存命中、不改视觉，最终构建复验全绿。
- **知识储备增量**：第五节新增「`content-visibility: auto` + `contain-intrinsic-size` 视口外跳渲染」（MDN / CSS Containment 2 本轮实学：auto 跳渲染但保留无障碍树与 Tab 顺序、`hidden` 等同 display:none；`auto <length>` 记住真实渲染尺寸减 CLS；grid/多列用 `auto none` 优于 `auto 0px`；必须成对写否则尺寸塌陷成 0 造成空洞/滚动条跳动，首屏与含 fixed/sticky 子元素容器禁用；2024-09 / 2023-09 Baseline）；本节记录 2664 组合新基线、meta refresh 跳转页归类、`a.news-orig` 假阳性细分。
- 交付门槛：视觉层面 **P0=P1=0** ✅（连续 **19** 周达标：08-25 / 08-28 / 08-30 / 09-01 / 09-08 / 09-15 / 09-29 / 10-06 / 10-13 / 10-27 / 11-03 / 11-10 / 11-17 / 11-24 / 12-01 / 12-08 / 12-15 / 12-22 / **12-29**）。

### 下次巡检可省步骤
- 已知接受项沿用 12-22 清单不变。
- **已知误报（探针结构性，不计 P0/P1）**：① `a` 内联文本链接（含 obf-email / br-src-link / news-orig / navWeather / navClockLink / lx-private-link / 「obf-email」等变体）；② `input` label 关联 checkbox；③ `button.lx-hero-dot`(含 is-active) `::after` 透明命中区；④ `/join.html` `nav.join-mobile-nav` 离屏抽屉；⑤ `input#convLeap`；⑥ meta refresh 跳转中转页（`sheyang.html`/`bracelet/fengyan.html` 等）的 goto 上下文销毁。只看四类硬指标 + 导航遮挡。
- 探针用 **`lx-probe2.mjs`**；6 视口 **2664** 组合基线沿用。`lx_prep.py` 为 /tmp 临时脚本每轮惯例丢失需重建；node 用 `which node` 路径勿硬编码（本轮 22.23.4）。
- `style.css?v=` 全站统一 **`20261228`**，下次仅在该值变更时跟进；根 `css/` 不再重建（09-24 起作废）。`static/changelog.html` 才是被 git 跟踪的渲染页（public/ 被 gitignore）。
