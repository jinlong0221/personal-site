/**
 * offline-retry.js — 离线页「重试连接」按钮
 *
 * 背景（2026-12-28 修复）：
 *   原按钮写成 <span onclick="location.reload()">，属于内联事件处理器，
 *   在本站 strict CSP（script-src 不含 'unsafe-inline'）下会被浏览器直接拦截 ——
 *   也就是说「离线页最该能点的那个按钮」其实是死的。
 *   改为 data 属性 + 事件委托，脚本走同源外部文件（CSP 的 'self'），不放开任何安全策略。
 *
 * 顺带补上键盘可达性：span 加 role="button" + tabindex="0" 后，
 * Enter / Space 也应能触发（原生 button 才有的行为，这里手动补齐）。
 */
(function () {
  'use strict';

  function retry(e) {
    if (e) e.preventDefault();
    window.location.reload();
  }

  function findTrigger(target) {
    if (!target || !target.closest) return null;
    return target.closest('[data-retry]');
  }

  document.addEventListener('click', function (e) {
    if (findTrigger(e.target)) retry(e);
  });

  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Enter' && e.key !== ' ' && e.key !== 'Spacebar') return;
    if (findTrigger(e.target)) retry(e);
  });
})();
