/* ==========================================================================
   chinajoy-refine.js — ChinaJoy 视觉优化的交互增强（外部同源，绕开 CSP）
   不改原页面脚本逻辑，只在加载后挂载：阶段激活态、看点/标签折叠、
   柱状图重绘、里程碑线条图标。回滚：删 chinajoy.html 的引入即可。
   ========================================================================== */
(function () {
  'use strict';

  /* ===== 一、五阶段激活态：与胶囊筛选同步 ===== */
  var eraCards = [].slice.call(document.querySelectorAll('.cj-era-card'));
  var chips = [].slice.call(document.querySelectorAll('.cj-chip'));

  function syncEraActive() {
    var activeEra = (document.querySelector('.cj-chip.active') || {}).dataset;
    var era = activeEra ? activeEra.era : 'all';
    eraCards.forEach(function (card) {
      card.classList.toggle('is-active', card.getAttribute('data-jump') === era);
    });
  }
  chips.forEach(function (chip) {
    chip.addEventListener('click', function () {
      // 原脚本在同一事件里切换 active；下一帧读取，确保状态已更新
      requestAnimationFrame(syncEraActive);
    });
  });
  eraCards.forEach(function (card) {
    card.addEventListener('click', function () { requestAnimationFrame(syncEraActive); });
  });

  /* ===== 二、档案卡片复用 .ui-card ===== */
  var cards = [].slice.call(document.querySelectorAll('.cj-card'));
  cards.forEach(function (card) { card.classList.add('ui-card'); });

  /* ===== 三、本届看点：默认前 3 条，点击展开全部 ===== */
  cards.forEach(function (card) {
    var pts = card.querySelector('.cj-points');
    if (!pts) return;
    var items = [].slice.call(pts.querySelectorAll('li'));
    if (items.length <= 3) return;
    items.slice(3).forEach(function (li) { li.classList.add('cj-point-extra'); });
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'cj-fold-btn';
    btn.textContent = '展开全部 ' + items.length + ' 条看点';
    btn.addEventListener('click', function () {
      var open = card.classList.toggle('cj-points-open');
      btn.textContent = open ? '收起看点' : '展开全部 ' + items.length + ' 条看点';
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    btn.setAttribute('aria-expanded', 'false');
    pts.parentNode.insertBefore(btn, pts.nextSibling);
  });

  /* ===== 四、参展游戏/品牌：数据多（>8）收进折叠面板 ===== */
  cards.forEach(function (card) {
    [].slice.call(card.querySelectorAll('.cj-block')).forEach(function (block) {
      var tags = block.querySelector('.cj-tags');
      if (!tags) return;
      var n = tags.querySelectorAll('.cj-tag').length;
      if (n <= 8) return;
      var label = block.querySelector('.cj-block-label');
      var name = label ? label.textContent.trim() : '名单';
      var d = document.createElement('details');
      d.className = 'ui-accordion cj-tag-acc';
      var summary = document.createElement('summary');
      summary.textContent = '展开全部 ' + n + ' 个' + name;
      d.appendChild(summary);
      d.appendChild(tags);
      block.appendChild(d);
    });
  });

  /* ===== 五、观众规模：极简纵向柱状图（陶土色，2022 留空） ===== */
  var chart = document.querySelector('.cj-chart');
  if (chart) {
    chart.classList.add('ui-card');
    var rows = [].slice.call(chart.querySelectorAll('.cj-bar-row'));
    var bars = [];
    rows.forEach(function (row) {
      var fill = row.querySelector('.cj-bar-fill');
      var yearEl = row.querySelector('.cj-bar-year');
      var valEl = row.querySelector('.cj-bar-val');
      var tipEl = row.querySelector('.cj-bar-tip');
      if (!fill || !yearEl || !valEl) return;
      var m = (fill.getAttribute('style') || '').match(/width:\s*([\d.]+)%/);
      var pct = m ? parseFloat(m[1]) : 10;
      if (isNaN(pct)) pct = 10;
      bars.push({
        year: yearEl.textContent.trim(),
        val: valEl.textContent.trim(),
        tip: tipEl ? tipEl.textContent.trim() : '',
        h: pct
      });
    });
    if (bars.length) {
      var vc = document.createElement('div');
      vc.className = 'cj-vchart';
      bars.forEach(function (b, idx) {
        vc.appendChild(buildBar(b));
        // 2019 之后、2023 之前插入 2022 停办空位
        if (b.year === '2019') {
          vc.appendChild(buildBar({ year: '2022', val: '停办', tip: '', h: 0, gap: true }));
        }
      });
      chart.insertBefore(vc, chart.firstChild);
      rows.forEach(function (r) { r.classList.add('ui-hidden'); });
    }
  }

  function buildBar(b) {
    var wrap = document.createElement('div');
    wrap.className = 'cj-vbar' + (b.gap ? ' cj-vbar-gap' : '');
    var val = document.createElement('span');
    val.className = 'cj-vbar-val';
    val.textContent = b.val;
    var col = document.createElement('span');
    col.className = 'cj-vbar-col';
    col.style.setProperty('--bar-h', Math.max(b.h, 2) + '%');
    var year = document.createElement('span');
    year.className = 'cj-vbar-year';
    year.textContent = b.year;
    wrap.appendChild(val);
    wrap.appendChild(col);
    wrap.appendChild(year);
    if (b.tip) {
      var tip = document.createElement('span');
      tip.className = 'cj-vtip';
      tip.textContent = b.tip;
      wrap.appendChild(tip);
    }
    return wrap;
  }

  /* ===== 六、里程碑：每个节点配简洁线条图标（纯 SVG 线条，非生成图） ===== */
  var icons = [
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="8"/><path d="M12 8v8M8 12h8"/></svg>',
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M6 3v18"/><path d="M6 4h12l-3 4 3 4H6"/></svg>',
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21s7-6.3 7-11a7 7 0 1 0-14 0c0 4.7 7 11 7 11z"/><circle cx="12" cy="10" r="2.5"/></svg>',
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 7h7v10H4zM13 7h7v10h-7z"/><path d="M8 7V4M16 20v3"/></svg>',
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l2.2 5.4L20 9l-4.5 4 1.3 5.6L12 15.8 7.2 18.6 8.5 13 4 9l5.8-.6z"/></svg>',
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M12 2v4M12 18v4M2 12h4M18 12h4M4.9 4.9l2.8 2.8M16.3 16.3l2.8 2.8M19.1 4.9l-2.8 2.8M7.7 16.3l-2.8 2.8"/></svg>',
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 8l8-4 8 4v8l-8 4-8-4z"/><path d="M4 8l8 4 8-4M12 12v8"/></svg>',
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2v6M12 16v6M2 12h6M16 12h6M5 5l4 4M15 15l4 4M19 5l-4 4M9 15l-4 4"/></svg>',
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12h16M14 6l6 6-6 6"/></svg>'
  ];
  [].slice.call(document.querySelectorAll('.cj-mile')).forEach(function (mile, i) {
    if (mile.querySelector('.cj-mile-ico')) return;
    var body = mile.querySelector('.cj-mile-body');
    if (!body) return;
    var span = document.createElement('span');
    span.className = 'cj-mile-ico';
    span.setAttribute('aria-hidden', 'true');
    span.innerHTML = icons[i % icons.length];
    body.insertBefore(span, body.firstChild);
  });

  syncEraActive();
})();
