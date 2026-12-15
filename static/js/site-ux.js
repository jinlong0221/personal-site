/**
 * site-ux.js — 全站体验统一层（2026-12-15）
 * 同源外部脚本，绕开 strict CSP 的内联脚本限制；删除页面里本文件的一行 <script> 即可回滚。
 *
 * 只做「结构与体验」：面包屑兜底、回到顶部见底避让、日历移动降级、横滑提示、
 * 页脚更新日志兜底、正文标签可点击、图片加载优先级兜底。不改任何核心文案 / 数据 / 链接。
 */
(function () {
  'use strict';

  var INDEX = '/data/content-index.json';
  var SKIP_PATH = /(^|\/)(screensaver|clock|offline|404)\.html$/;

  function ready(fn) {
    if (document.readyState !== 'loading') fn();
    else document.addEventListener('DOMContentLoaded', fn);
  }

  function pad(n) { return n < 10 ? '0' + n : String(n); }

  function pageKey() {
    var p = location.pathname.toLowerCase();
    if (/(^|\/)console-[^/]+\.html$/.test(p) || /(^|\/)console\.html$/.test(p)) return 'console';
    if (/(^|\/)games\/[^/]+\.html$/.test(p) || /(^|\/)games\.html$/.test(p)) return 'game';
    if (/(^|\/)bracelet\/xingyue\.html$/.test(p) || /(^|\/)bracelet\.html$/.test(p)) return 'xingyue';
    if (/(^|\/)apple\.html$/.test(p)) return 'apple';
    if (/(^|\/)marvel\.html$/.test(p)) return 'marvel';
    if (/(^|\/)tesla\.html$/.test(p) || /\/tesla\//.test(p)) return 'tesla';
    if (/(^|\/)zisha\.html$/.test(p) || /\/pages\/zisha\//.test(p)) return 'zisha';
    if (/(^|\/)calendar\.html$/.test(p)) return 'calendar';
    if (/(^|\/)ev-charge\.html$/.test(p)) return 'ev-charge';
    if (/(^|\/)tags?\.html$/.test(p)) return 'tag';
    return 'other';
  }

  /* ---------- 面包屑兜底：仅给真正有正文、但缺面包屑的页面 ---------- */
  function initBreadcrumb() {
    if (location.pathname === '/' || /(^|\/)index\.html$/.test(location.pathname)) return;
    if (document.querySelector('.breadcrumb')) return;
    var main = document.querySelector('main');
    var h1 = main && main.querySelector('h1');
    if (!h1) return;
    var text = (h1.textContent || '').trim();
    if (/已合并|暂时下线|下线/.test(text)) return;
    var name = text.split(/[｜|]/)[0].slice(0, 24);
    var wrap = document.createElement('div');
    wrap.className = 'container';
    var bc = document.createElement('div');
    bc.className = 'breadcrumb';
    bc.setAttribute('role', 'navigation');
    bc.setAttribute('aria-label', '面包屑导航');
    var home = document.createElement('a');
    home.href = '/';
    home.textContent = '首页';
    var sep = document.createElement('span');
    sep.className = 'sep';
    sep.textContent = '›';
    var cur = document.createElement('span');
    cur.className = 'current';
    cur.textContent = name;
    bc.appendChild(home);
    bc.appendChild(sep);
    bc.appendChild(cur);
    wrap.appendChild(bc);
    main.insertBefore(wrap, main.firstChild);
  }

  /* ---------- 回到顶部：底部留白 + 滚到见底自动隐藏 ---------- */
  function initBackToTop() {
    var btn = document.querySelector('.back-to-top');
    if (!btn || SKIP_PATH.test(location.pathname)) return;
    document.body.classList.add('lx-has-btt');
    function check() {
      var doc = document.documentElement;
      var near = (window.innerHeight + (window.scrollY || 0) + 8) >= doc.scrollHeight;
      document.body.classList.toggle('lx-btt-near-bottom', near);
    }
    window.addEventListener('scroll', check, { passive: true });
    window.addEventListener('resize', check);
    check();
  }

  /* ---------- 页脚更新日志入口兜底（服务端已注入则跳过） ---------- */
  function initFooterDate() {
    var footer = document.querySelector('footer');
    if (!footer || footer.querySelector('.footer-updated')) return;
    var iso = '';
    if (document.lastModified) {
      var dt = new Date(document.lastModified);
      if (!isNaN(dt.getTime())) iso = dt.getFullYear() + '-' + pad(dt.getMonth() + 1) + '-' + pad(dt.getDate());
    }
    if (!iso) iso = new Date().toISOString().slice(0, 10);
    var div = document.createElement('div');
    div.className = 'footer-updated';
    div.appendChild(document.createTextNode('最后更新：' + iso + ' · '));
    var a = document.createElement('a');
    a.href = '/changelog.html';
    a.textContent = '查看更新日志';
    div.appendChild(a);
    footer.appendChild(div);
  }

  /* ---------- 万年历：整年视图包成折叠面板，手机端默认收起 ---------- */
  function initCalendarYear() {
    var y = document.querySelector('.cal-yearview');
    if (!y || y.dataset.lxWrapped) return;
    y.dataset.lxWrapped = '1';
    y.classList.add('lx-ac-skip');
    var details = document.createElement('details');
    details.className = 'ui-accordion lx-cal-year';
    var summary = document.createElement('summary');
    summary.textContent = '查看整年视图';
    var panel = document.createElement('div');
    panel.className = 'lx-cal-year-panel';
    y.parentNode.insertBefore(details, y);
    panel.appendChild(y);
    details.appendChild(summary);
    details.appendChild(panel);
    details.open = window.innerWidth > 768;
  }

  /* ---------- 横滑提示：识别真实可横滑容器，滑到尽头取消渐隐 ---------- */
  function initScrollHints() {
    var sel = '.table-wrapper,.ev-table-wrap,.ap-shot-strip,.lx-vital,.mb-chips,' +
      '.cj-era-track,[class*="scroll"],[class*="strip"],[class*="track"],[class*="table-wrap"]';
    var nodes = document.querySelectorAll(sel);
    for (var i = 0; i < nodes.length; i++) {
      (function (el) {
        if (el.dataset.lxScroll === '1' || el.scrollWidth <= el.clientWidth + 8) return;
        el.dataset.lxScroll = '1';
        el.classList.add('lx-scrollable');
        el.addEventListener('scroll', function () {
          var end = el.scrollLeft + el.clientWidth >= el.scrollWidth - 8;
          el.classList.toggle('lx-scroll-end', end);
        }, { passive: true });
      })(nodes[i]);
    }
  }

  /* ---------- 图片兜底：缺属性的远程图补 lazy / decoding / 首屏优先级 ---------- */
  function initImages() {
    var imgs = document.querySelectorAll('main img, .container img');
    var hero = null;
    var alreadyHigh = false;
    for (var k = 0; k < imgs.length; k++) {
      if (imgs[k].getAttribute('fetchpriority') === 'high') { alreadyHigh = true; break; }
    }
    if (!alreadyHigh) {
      for (var i = 0; i < imgs.length; i++) {
        var img = imgs[i];
        var rect = img.getBoundingClientRect();
        if (!hero && rect.width * rect.height > 40000 && rect.top < window.innerHeight * 1.2) hero = img;
      }
    }
    for (var j = 0; j < imgs.length; j++) {
      var m = imgs[j];
      if (!m.hasAttribute('decoding')) m.setAttribute('decoding', 'async');
      if (m === hero) {
        m.setAttribute('loading', 'eager');
        m.setAttribute('fetchpriority', 'high');
      } else if (!m.hasAttribute('loading')) {
        m.setAttribute('loading', 'lazy');
      }
    }
  }

  /* ---------- 正文标签可点击：只对确实存在于全站索引里的标签加链接 ---------- */
  function initTagLinks() {
    var targets = document.querySelectorAll('main .tag,main .meta-tag,main .game-tag,main .ah-tag,main .pitfall-tag,main .fs-tag');
    if (!targets.length) return;
    fetch(INDEX).then(function (r) { return r.ok ? r.json() : []; }).then(function (data) {
      var set = Object.create(null);
      (data || []).forEach(function (x) {
        (x.tags || []).forEach(function (t) { set[t] = 1; });
      });
      for (var i = 0; i < targets.length; i++) {
        var el = targets[i];
        if (el.closest('a') || el.dataset.lxTagWrapped === '1') continue;
        var name = (el.textContent || '').trim();
        if (!name || name.length > 16 || !set[name]) continue;
        var a = document.createElement('a');
        a.className = 'lx-tag-link';
        a.href = '/tag.html?tag=' + encodeURIComponent(name);
        a.setAttribute('aria-label', '查看标签：' + name);
        el.parentNode.insertBefore(a, el);
        a.appendChild(el);
        el.dataset.lxTagWrapped = '1';
      }
    }).catch(function () { /* 索引不可达时保持原样，不破坏页面 */ });
  }

  ready(function () {
    document.body.dataset.lxPage = pageKey();
    initBreadcrumb();
    initFooterDate();
    initCalendarYear();
    initScrollHints();
    initImages();
    initTagLinks();
    initBackToTop();
    window.addEventListener('resize', initScrollHints);
  });
})();
