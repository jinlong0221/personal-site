/* ==========================================================================
   apple-refine.js — 苹果页面视觉优化的交互增强（外部同源，绕开 CSP）
   不改原页面脚本逻辑与任何文字数据；表格/时间轴转换在原节点旁生成新结构，
   原结构仅用 ui-hidden 隐藏（脚本不执行则原样显示，天然兜底）。
   回滚：删 apple.html 的引入即可。
   ========================================================================== */
(function () {
  'use strict';

  /* ===== 一、概览条 + 产品卡挂载组件类 ===== */
  var stats = document.querySelector('.ap-stats');
  if (stats) stats.classList.add('is-overview');
  [].slice.call(document.querySelectorAll('.ap-prod')).forEach(function (p) {
    p.classList.add('ui-card');
  });

  /* ===== 二、表格 → 属性行卡片 ===== */
  function textOf(cell) {
    return (cell.textContent || '').trim();
  }
  function convertTable(table) {
    if (!table || table.dataset.converted === '1') return;
    var thead = table.querySelector('thead tr');
    if (!thead) return;
    var heads = [].slice.call(thead.querySelectorAll('th')).map(textOf); // [项目, 值1名, ...]
    var tbody = table.querySelector('tbody');
    if (!tbody) return;

    var list = document.createElement('div');
    list.className = 'ap-attr-list';

    [].slice.call(tbody.querySelectorAll('tr')).forEach(function (tr) {
      var tds = [].slice.call(tr.querySelectorAll('td'));
      if (!tds.length) return;
      var label = textOf(tds[0]);
      var row = document.createElement('div');
      row.className = 'ap-attr-row ui-card';
      var lab = document.createElement('span');
      lab.className = 'ap-attr-label';
      lab.textContent = label;
      row.appendChild(lab);

      var vals = document.createElement('div');
      vals.className = 'ap-attr-vals';
      // 按 colspan 展开：合并单元格的值同时属于它横跨的每一个产品列，
      // 避免「解锁」这类 colspan 行把后续产品值错位到相邻型号。
      var col = 1; // 第 0 列是属性名
      tds.slice(1).forEach(function (td) {
        var spanSpan = parseInt(td.getAttribute('colspan'), 10) || 1;
        var txt = textOf(td);
        for (var k = 0; k < spanSpan; k++) {
          var name = heads[col] || '';
          col++;
          var span = document.createElement('span');
          span.className = 'ap-attr-val';
          if (name) {
            var b = document.createElement('b');
            b.textContent = name;
            span.appendChild(b);
          }
          if (td.classList.contains('ap-from')) {
            span.classList.add('is-from');
            span.appendChild(document.createTextNode(txt + ' 元（起售）'));
          } else {
            span.appendChild(document.createTextNode(txt || '—'));
          }
          vals.appendChild(span);
        }
      });
      row.appendChild(vals);
      list.appendChild(row);
    });

    var wrap = document.createElement('div');
    wrap.appendChild(list);
    table.parentNode.insertBefore(wrap, table);
    table.classList.add('ui-hidden');
    table.dataset.converted = '1';
  }
  [].slice.call(document.querySelectorAll('.ap-spec-tb, .ap-price-tb')).forEach(convertTable);

  /* ===== 三、发售时间轴：按当前日期动态标记「已过 / 未到期」 ===== */
  // 节点日期文本形如「9 月 18 日」「9 月 10 日 01:00（已举行）」，
  // 本身不带年份；按当前年份构造，若节点比今天晚半年以上则判为上一年的秋季档期。
  function parseTlDate(txt) {
    var m = txt.match(/(\d{1,2})\s*月\s*(\d{1,2})\s*日/);
    if (!m) return null;
    var now = new Date();
    var y = now.getFullYear();
    var d = new Date(y, parseInt(m[1], 10) - 1, parseInt(m[2], 10));
    if (d.getTime() - now.getTime() > 180 * 86400000) d.setFullYear(y - 1);
    d.setHours(0, 0, 0, 0);
    return d;
  }
  var tlToday = new Date();
  tlToday.setHours(0, 0, 0, 0);
  [].slice.call(document.querySelectorAll('.ap-tl-item')).forEach(function (item) {
    var date = item.querySelector('.ap-tl-date');
    if (!date) return;
    // 清掉原页面写死的 done，状态完全交给当前日期计算
    item.classList.remove('done', 'is-key');
    var d = parseTlDate(textOf(date));
    if (!d) return;
    if (d.getTime() < tlToday.getTime()) {
      item.classList.add('done');       // 已过：灰显
    } else {
      item.classList.add('is-key');     // 未到期：陶土高亮
    }
  });

  /* ===== 四、产品发展史：按年份折叠时间轴（复用 .ui-accordion） ===== */
  function gistOf(ev) {
    var t = ev.querySelector('.ah-ev-t');
    if (!t) return '';
    var clone = t.cloneNode(true);
    [].slice.call(clone.querySelectorAll('.ah-tag')).forEach(function (x) { x.remove(); });
    return textOf(clone);
  }
  function yearOf(ev) {
    var d = ev.querySelector('.ah-ev-d');
    if (!d) return '';
    var m = textOf(d).match(/(\d{4})/);
    return m ? m[1] : '';
  }

  [].slice.call(document.querySelectorAll('.ah-panel')).forEach(function (panel) {
    var events = [].slice.call(panel.querySelectorAll('.ah-ev'));
    if (!events.length || panel.dataset.yearBuilt === '1') return;
    panel.dataset.yearBuilt = '1';

    // 按年份分组，保留原顺序
    var groups = [];
    var index = {};
    events.forEach(function (ev) {
      var y = yearOf(ev);
      if (!y) return;
      if (!index[y]) { index[y] = { year: y, items: [] }; groups.push(index[y]); }
      index[y].items.push(ev);
    });

    var timeline = document.createElement('div');
    timeline.className = 'ap-year-timeline';
    groups.forEach(function (g) {
      var details = document.createElement('details');
      details.className = 'ui-accordion ap-year-item';

      var summary = document.createElement('summary');
      var head = document.createElement('span');
      head.className = 'ap-year-head';
      var num = document.createElement('span');
      num.className = 'ap-year-num';
      num.textContent = g.year;
      var gist = document.createElement('span');
      gist.className = 'ap-year-gist';
      gist.textContent = gistOf(g.items[0]);
      var count = document.createElement('span');
      count.className = 'ap-year-count';
      count.textContent = g.items.length + ' 条';
      head.appendChild(num);
      head.appendChild(gist);
      head.appendChild(count);
      summary.appendChild(head);
      details.appendChild(summary);

      var body = document.createElement('div');
      body.className = 'ap-year-panel';
      g.items.forEach(function (ev) { body.appendChild(ev.cloneNode(true)); });
      details.appendChild(body);
      timeline.appendChild(details);
    });

    // 插在产品线标题之后；原时期折叠隐藏兜底
    var firstAnchor = panel.querySelector('.ah-panel-fig') || panel.querySelector('.ah-lt-span') || panel.firstChild;
    panel.insertBefore(timeline, firstAnchor.nextSibling);
    [].slice.call(panel.querySelectorAll('.ah-group')).forEach(function (g) { g.classList.add('ui-hidden'); });
    // 原 era/gallery 图集保留不动，仅隐藏时期折叠正文
  });
})();
