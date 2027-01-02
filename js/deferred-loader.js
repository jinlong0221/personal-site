/**
 * deferred-loader.js — 非关键交互脚本的空闲加载器（外部文件版）
 *
 * 背景（2026-12-28 修复）：
 *   本加载器原先是 head.html 里的内联脚本，内联体中含 "{{ .Site.BaseURL }}"，
 *   渲染后哈希随部署域名而变（http/https、域名、端口都不同），
 *   与 CSP script-src 的 sha256 白名单永远对不上 → 被 strict CSP 静默拦截，
 *   后果：站内搜索、灯箱、分享、更新日志这 4 个脚本在所有 Hugo 模板页上从未加载。
 *
 *   改为同源外部文件后走 CSP 的 'self'，无需任何哈希白名单，也不再随域名漂移。
 *   这与站内既有的 ext-link.js / reading-progress.js / site-ux.js 做法一致。
 *
 * 行为保持不变：优先用 requestIdleCallback，空闲超时上限 2.5s；无该 API 时退化为 load 事件。
 */
(function () {
  'use strict';

  // 以自身 src 所在目录为基准解析待加载脚本，
  // 这样 /、/apple/、/games/silksong/ 等任意深度的页面都能正确取到 /js/ 下的文件。
  var base = (function () {
    try {
      var s = document.currentScript && document.currentScript.src;
      if (!s) {
        var tag = document.querySelector('script[src*="deferred-loader"]');
        s = tag && tag.src;
      }
      if (s) return new URL('.', s).href;
    } catch (e) { /* 忽略，走下面的兜底 */ }
    return 'js/';
  })();

  var DEFERRED = ['lightbox.js', 'search.js', 'share.js', 'changelog.js'];

  function loadDeferred() {
    DEFERRED.forEach(function (name) {
      var e = document.createElement('script');
      try {
        e.src = new URL(name, base).href;
      } catch (err) {
        e.src = base + name;
      }
      e.defer = true;
      document.head.appendChild(e);
    });
  }

  if ('requestIdleCallback' in window) {
    requestIdleCallback(loadDeferred, { timeout: 2500 });
  } else {
    window.addEventListener('load', loadDeferred);
  }
})();
