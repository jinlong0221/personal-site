/**
 * 自动新闻加载器
 * 根据当前页面自动加载对应的 *-news.json 文件并显示
 * 
 * 使用方式：
 *   1. 在页面中添加一个容器：<div id="autoNewsBody"></div>
 */

(function () {
  // 全局 API：折叠/展开 .home-collapsible 卡片
  // 委托入口在 app.js：点击 [data-act="toggleHomeSection"] 触发本函数
  // 复用 CSS 已就绪的 .open class 控制展开（grid-template-rows: 1fr），
  // 箭头由 CSS .home-collapsible.open .hc-arrow { transform: rotate(180deg) } 自动翻转
  window.toggleHomeSection = function (el) {
    var wrap = el && el.closest ? el.closest('.home-collapsible') : null;
    if (!wrap) return;
    var willOpen = !wrap.classList.contains('open');
    wrap.classList.toggle('open');
    // aria-expanded 同步（读屏/键盘用户的状态播报）；header 的 role/tabindex
    // 由 app.js 的 syncCollapsibleA11y 在页面初始化时补齐。
    var hdr = wrap.querySelector('.home-collapsible-header');
    if (hdr) hdr.setAttribute('aria-expanded', willOpen ? 'true' : 'false');
  };

  // 全局 API：新闻条目「展开详情 / 收起详情」
  // 委托入口同样在 app.js：点击 [data-act="toggleNewsDetail"] 触发本函数（收按钮元素本身）。
  //
  // 🔴 显隐走 [hidden] **属性**，不走 class —— [hidden] 是 HTML 原生语义，
  //    屏幕阅读器靠它判断内容在不在，`aria-expanded` 也跟它对齐。
  //    代价是：style.css 里**不能**给 .news-detail 写 display（写了就把 [hidden] 顶掉、
  //    详情永远展着），必须写成 .news-detail[hidden]{display:none}。改样式时别踩。
  window.toggleNewsDetail = function (el) {
    if (!el || !el.closest) return;
    var box = el.closest('.news-content');
    var det = box ? box.querySelector('.news-detail') : null;
    if (!det) return;
    var willOpen = det.hasAttribute('hidden');        // 当前收着的 → 这一下要展开
    if (willOpen) { det.removeAttribute('hidden'); } else { det.setAttribute('hidden', ''); }
    el.setAttribute('aria-expanded', willOpen ? 'true' : 'false');
    el.classList.toggle('is-open', willOpen);
    var txt = el.querySelector('.news-more-txt');
    if (txt) txt.textContent = willOpen ? '收起详情' : '展开详情';
  };

  // 页面 → JSON 文件映射
  const PAGE_MAP = {
    'bracelet':  'bracelet-news.json',
    'zisha':     'zisha-news.json',
    'console':   'console-news.json',
    'chinajoy':  'chinajoy-news.json',
    'tesla':     'tesla-news.json',
    'fsd':       'fsd-news.json',
    'health-tea': 'health-tea-news.json',
    'sheyang':   'sheyang-news.json',
    'marvel':   'marvel-news.json',
    'apple':    'apple-news.json',
    // 2026-12-28 补上：养生板块页一直有「每日自动更新」容器，
    // 但这里少了对应条目 → fetch 直接 return，容器永远空着。
    'herbs':    'herbs-news.json',
  };

  // 获取当前页面对应的 JSON 文件
  function getJsonFile() {
    const path = window.location.pathname;
    const page = path.split('/').pop().replace('.html', '');
    return PAGE_MAP[page] || null;
  }

  // 安全转义：防止仓库/自动化被篡改时的存储型 XSS
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  // 行内 Markdown：先转义再替换，不引入 XSS 面（与 changelog.js 的 md() 同一套约定）。
  // 自动化写稿惯用 **加粗** 标关键词，旧版只转义不解析 → 页面上原样显示成刺眼的星号
  // （2026-09-22 修：全站 11 个 news JSON 共 900+ 处）。
  function md(s) {
    return esc(s)
      .replace(/`([^`]+)`/g, '<code>$1</code>')
      .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
  }
  // 仅允许 http/https/mailto，阻断 javascript:/data: 等危险协议
  function safeUrl(u) {
    if (typeof u !== 'string') return '';
    return /^(https?:|mailto:)/i.test(u.trim()) ? u.trim() : '';
  }

  // 渲染新闻列表
  //
  // 2026-09-24 改版：条目从「一段长正文」变成「摘要常显 + 正文折叠」。
  //   起因：全站 11 个板块 88 条，正文平均 612 字、最长 2358 字，而自动化提示词
  //   要求的是「content(50-100字摘要)」，实测超了 6–23 倍 —— 读者点进板块页看到的是
  //   一篇篇改写过的新闻稿，而不是「今天发生了什么」。摘要 = 摆在明面的那段。
  //   兼容：老数据没有 summary 时整段 content 照旧当摘要显示、按钮不出现，
  //   所以存量新闻不用等全部补写完就能上线（补写见 scripts/guard_news_length.py）。
  function renderNews(container, news) {
    let html = '';
    news.forEach(function (item, idx) {
      let tagHtml = '';
      (item.tags || []).forEach(function (t) {
        tagHtml += '<span class="news-tag ' + esc(t.class || 'default') + '">' + esc(t.text) + '</span>';
      });
      let link = safeUrl(item.url)
        ? '<a href="' + esc(item.url) + '" target="_blank" rel="noopener" class="news-orig">🔗原文</a>'
        : '';

      // 摘要压成单行：摘要的定位是「一眼看完」，带换行会把它变成小正文
      var sum  = String(item.summary == null ? '' : item.summary).replace(/\s+/g, ' ').trim();
      var body = String(item.content == null ? '' : item.content).trim();
      // 正文比摘要长出 30 字以上才值得折 —— 不然点开只多一两行，白给一个按钮
      var hasDetail = !!(sum && body && body.length > sum.length + 30);
      var detailId = 'nd-' + idx;

      html += '<div class="news-item">' +
                '<div class="news-date">' + esc(item.date) + '</div>' +
                '<div class="news-content">' + tagHtml +
                  '<p class="news-sum">' + md(sum || body) + link + '</p>' +
                  (hasDetail
                    ? '<button class="news-more" type="button" aria-expanded="false" aria-controls="' + detailId +
                        '" data-act="toggleNewsDetail"><span class="news-more-txt">展开详情</span>' +
                        '<span class="news-more-arrow" aria-hidden="true"></span></button>' +
                      '<div class="news-detail" id="' + detailId + '" hidden>' + detailHtml(body) + '</div>'
                    : '') +
                '</div>' +
              '</div>';
    });
    container.innerHTML = html;
  }

  // 详情正文：按行拆段。自动化写稿里 6/88 条带换行（漫威那条是 `\n\n· **档期大盘**：…`
  // 的准列表写法），塞进单个 <p> 会被 HTML 折成一大坨 —— 折叠区本来就长，
  // 再不给分段等于把「点开看详情」做成「点开看墙」。单行的 82 条拆分后仍是一段，无变化。
  function detailHtml(s) {
    return String(s == null ? '' : s)
      .split(/\n+/)
      .map(function (line) { return line.trim(); })
      .filter(function (line) { return line; })
      .map(function (line) { return '<p>' + md(line) + '</p>'; })
      .join('');
  }

  // 「2026-09-23」→「今天 / 昨天 / 3 天前」。
  // 数据只有日期精度，相对天数就是它能给的唯一诚实表达；精确日期放 title 不丢信息。
  // 好处是跨天会自己变，用户开着页面过夜再切回来也是对的。
  function relDay(v) {
    var m = /^(\d{4})-(\d{2})-(\d{2})/.exec(String(v == null ? '' : v));
    if (!m) return String(v == null ? '' : v);
    var t = new Date(+m[1], +m[2] - 1, +m[3]);
    if (isNaN(t.getTime())) return String(v);
    var n = new Date();
    var days = Math.round((new Date(n.getFullYear(), n.getMonth(), n.getDate()) - t) / 86400000);
    if (days <= 0) return '今天';
    if (days === 1) return '昨天';
    if (days < 30) return days + ' 天前';
    return m[2] + '-' + m[3];   // 太久远就退回日期，不硬凑「N 个月前」
  }

  // 主函数
  // 把一份新闻数据渲染进页面并展开折叠区
  // 抽成函数：预埋数据（同步）与后台取回的数据（异步）共用同一套渲染逻辑，
  // 保证两条路径产出的 DOM 完全一致，替换时不会出现结构跳变。
  function applyNews(data) {
    if (!data || !data.news || data.news.length === 0) return false;

    // 同步"最后更新时间"为新闻实际更新日期，避免与「实时」徽标矛盾。
    // 显示成相对天数（今天/昨天/N 天前）而不是死日期——死日期看着像静态快照，
    // 相对天数会自己跨天变化，且精确日期仍挂在 title 上。
    var updEl = document.getElementById('lastNewsUpdate');
    if (updEl && data.updated) {
      var paintUpd = function () {
        updEl.textContent = relDay(data.updated);
        updEl.title = '板块资讯更新日：' + data.updated;
      };
      paintUpd();
      // 页面开着过夜再切回来时要重算，否则会一直停在「今天」
      document.addEventListener('visibilitychange', function () {
        if (!document.hidden) paintUpd();
      });
    }
    // FSD 页「中国落地现状」状态卡日期也跟随 JSON 的 updated，避免正文写死冻结。
    // 只对带 cnStatusDate 的页面生效（目前仅 FSD 页有），其余板块不受影响。
    var cnStatusEl = document.getElementById('cnStatusDate');
    if (cnStatusEl && data.updated) {
      cnStatusEl.textContent = '状态更新：' + data.updated;
    }

    var container = document.getElementById('autoNewsBody');
    var countEl  = document.getElementById('autoNewsCount');
    if (!container) return false;
    if (countEl) countEl.textContent = data.news.length + '条';
    renderNews(container, data.news);
    // 显示整个折叠区域（保留 grid 折叠动画：display:grid + 添加 open 类）
    var wrapper = document.getElementById('hc-auto-news');
    if (wrapper) {
      wrapper.style.display = 'grid';
      wrapper.classList.add('open');
      var hdr = wrapper.querySelector('.home-collapsible-header');
      if (hdr) hdr.setAttribute('aria-expanded', 'true');
    }
    return true;
  }

  function loadAutoNews() {
    const container = document.getElementById('autoNewsBody');
    if (!container) return;  // 页面没有容器

    // ① 预埋内容（构建期 scripts/prebuild_news.py 渲染进页面的 HTML）：
    //    容器上带 data-updated，记录预埋时那批数据的日期。
    //
    //    这里**刻意不再渲染一遍**。早前版本是把一份 JSON 预埋进来、
    //    运行时再同步渲染，但「数据什么时候到」和「DOM 什么时候变」是两件事：
    //    预埋只解决了前者，容器仍要等 JS 接手才展开，那 0.4 秒的
    //    grid-template-rows 动画把下方内容顶得上下抖 —— console.html 单这一项
    //    就贡献 0.242 CLS（消融实验：拦掉本脚本后 0.2509 → 0.0089）。
    //
    //    现在预埋的**就是渲染好的最终 HTML**，容器初始即展开，
    //    首绘 = 最终态，JS 一个字节都不动 → 位移归零。
    const wrapper = document.getElementById('hc-auto-news');
    const inlineUpdated = wrapper ? wrapper.getAttribute('data-updated') : null;

    const jsonFile = getJsonFile();
    if (!jsonFile) return;  // 当前页面不需要自动新闻

    fetch(jsonFile + '?t=' + Math.floor(Date.now() / 600000)) // 10 分钟窗口戳：同窗口内浏览器/CDN 直接命中缓存，不再每次击穿
      .then(function (r) {
        if (!r.ok) throw new Error('Not found');
        return r.json();
      })
      .then(function (data) {
        // 与预埋版本一致（同一批数据）就不动 DOM —— 免得白渲染一遍造成二次位移。
        // 数据确实更新了（updated 变了）才替换，此时高度变化是真实的内容更新。
        if (inlineUpdated && data.updated && data.updated === inlineUpdated) return;
        applyNews(data);
      })
      .catch(function (e) {
        console.log('[auto_news] 加载失败:', jsonFile, e);
      });
  }

  // ── Node 构建期复用（2026-12-28）────────────────────────────────────
  // 板块页的新闻区块改成**构建期预渲染**：容器初始就展开、内容已经渲染好，
  // 首次绘制即最终状态 —— 消掉了「display:none → grid + .open」那 0.4 秒
  // grid-template-rows 动画造成的整段位移（实测 console.html 单这一项就
  // 贡献 0.242 CLS，整页 0.2509 → 0.0089）。
  //
  // 预渲染必须与运行时渲染**逐字节一致**，否则 JS 一渲染就把高度改了，
  // 位移照旧。所以这里把渲染函数原样导出给 scripts/render_news_html.cjs，
  // 由它用**同一份源码**渲染 —— 不在 Python 里另写一套 Markdown 规则。
  // 浏览器里 module 未定义，这段整体跳过，行为不变。
  if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
      renderNews: renderNews,
      detailHtml: detailHtml,
      md: md,
      esc: esc,
      safeUrl: safeUrl
    };
    return;   // Node 环境到此为止，不碰 document
  }

  // DOM 就绪后执行
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', loadAutoNews);
  } else {
    loadAutoNews();
  }
})();
