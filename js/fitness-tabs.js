/* fitness.html 星期标签切换：点标签只显示当天；默认按当前星期自动选中。
   降级保护：脚本未执行时全部区块保持显示，内容不丢失。 */
(function () {
  'use strict';
  var tabs = document.querySelectorAll('.fit-tabs .fit-tab');
  var sections = document.querySelectorAll('.fit-wrap .day');
  if (!tabs.length || !sections.length || tabs.length !== sections.length) return;

  function activate(idx) {
    for (var i = 0; i < tabs.length; i++) {
      var on = i === idx;
      tabs[i].classList.toggle('on', on);
      tabs[i].setAttribute('aria-selected', on ? 'true' : 'false');
      sections[i].style.display = on ? '' : 'none';
    }
  }

  for (var i = 0; i < tabs.length; i++) {
    (function (idx) {
      tabs[idx].addEventListener('click', function () { activate(idx); });
    })(i);
  }

  // getDay: 0=周日,1=周一,...,6=周六 → 映射到 周一=0,...,周日=6
  var d = new Date().getDay();
  activate(d === 0 ? 6 : d - 1);
})();
