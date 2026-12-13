/* global-overview.js — 科技动态页顶部数据概览（2026-12-13）
   仅读取已有的 data/global.json 做统计展示，不改动任何文本数据 / 出处链接 / DOM 数据。
   独立于页面 inline script（受 CSP hash 保护，不可改），本文件为同源外链，script-src 'self' 放行。
   读取失败时静默不插入，不影响页面。 */
(function () {
  'use strict';

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  }

  function insert(d) {
    var hdr = document.querySelector('.page-header');
    if (!hdr || document.querySelector('.gl-overview')) return;
    var items = d.items || [];
    var people = d.people || [];
    if (!items.length || !people.length) return;

    var parts = people.map(function (p) {
      var n = items.filter(function (i) { return i.who === p.id; }).length;
      return '<b>' + esc(p.name) + '</b> ' + n + ' 条';
    });
    parts.push('<b>共</b> ' + items.length + ' 条');

    var box = document.createElement('div');
    box.className = 'gl-overview';
    box.setAttribute('aria-label', '数据概览');
    box.innerHTML = parts.join('<span class="gl-ov-sep">·</span>');
    hdr.appendChild(box);
  }

  function boot() {
    fetch('data/global.json?t=' + Math.floor(Date.now() / 600000))
      .then(function (r) { return r.ok ? r.json() : Promise.reject(0); })
      .then(insert)
      .catch(function () { /* 静默失败：概览为渐进增强，不影响正文 */ });
  }

  /* 给动态渲染的卡片/标签挂载全局组件基类（不碰页面受 CSP 保护的 inline script） */
  function mountUIClasses() {
    document.querySelectorAll('#glFeed .gl-body').forEach(function (el) {
      el.classList.add('ui-card');
    });
    document.querySelectorAll('#glFeed .gl-who').forEach(function (el) {
      el.classList.add('ui-tag');
    });
  }

  function watchFeed() {
    var feed = document.getElementById('glFeed');
    if (!feed || !window.MutationObserver) return;
    var mo = new MutationObserver(mountUIClasses);
    mo.observe(feed, { childList: true, subtree: true });
    mountUIClasses();
  }

  function init() { boot(); watchFeed(); }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
