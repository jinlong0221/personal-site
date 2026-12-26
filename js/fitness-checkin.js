/* fitness.html 本地打卡：数据只存浏览器 localStorage，不上传、不联网。
   功能：今日打卡 / 连续天数 / 本月天数 / 累计天数 / 月度日历回顾 / 导出 CSV / 清空。
   降级保护：脚本不执行时页面提示"打卡不可用"，下方运动计划不受影响。 */
(function () {
  'use strict';
  var KEY = 'lx_fitness_checkin_v1';
  var box = document.getElementById('ciBox');
  if (!box) return;

  var elStreak = document.getElementById('ciStreak');
  var elMonth = document.getElementById('ciMonth');
  var elAll = document.getElementById('ciAll');
  var elToday = document.getElementById('ciToday');
  var elExport = document.getElementById('ciExport');
  var elClear = document.getElementById('ciClear');
  var elMsg = document.getElementById('ciMsg');
  var elPrev = document.getElementById('ciPrev');
  var elNext = document.getElementById('ciNext');
  var elTitle = document.getElementById('ciCalTitle');
  var elGrid = document.getElementById('ciGrid');
  var elToggle = document.getElementById('ciToggle');
  var elCal = document.getElementById('ciCal');

  function pad(n) { return ('0' + n).slice(-2); }
  function keyOf(d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); }

  function load() {
    try {
      var raw = localStorage.getItem(KEY);
      if (!raw) return {};
      var o = JSON.parse(raw);
      return (o && typeof o === 'object' && !Array.isArray(o)) ? o : {};
    } catch (e) { return {}; }
  }
  function save(data) {
    try { localStorage.setItem(KEY, JSON.stringify(data)); return true; }
    catch (e) { msg('保存失败：浏览器禁用了本地存储'); return false; }
  }
  function msg(t) { if (elMsg) elMsg.textContent = t; }

  var data = load();
  var view = new Date();
  view.setDate(1);

  // 连续天数：从今天往前数；今天未打卡则从昨天起算（不因当天还没练就断签）
  function calcStreak() {
    var d = new Date();
    if (!data[keyOf(d)]) d.setDate(d.getDate() - 1);
    var n = 0;
    while (data[keyOf(d)]) { n++; d.setDate(d.getDate() - 1); }
    return n;
  }
  function monthCount(y, m) {
    var prefix = y + '-' + pad(m + 1) + '-';
    var n = 0;
    for (var k in data) if (Object.prototype.hasOwnProperty.call(data, k) && k.indexOf(prefix) === 0 && data[k]) n++;
    return n;
  }

  function renderStats() {
    var all = 0;
    for (var k in data) if (Object.prototype.hasOwnProperty.call(data, k) && data[k]) all++;
    if (elAll) elAll.textContent = all;
    if (elStreak) elStreak.textContent = calcStreak();
    if (elMonth) elMonth.textContent = monthCount(view.getFullYear(), view.getMonth());
  }

  function renderToday() {
    if (!elToday) return;
    var done = !!data[keyOf(new Date())];
    elToday.textContent = done ? '✓ 今天已打卡（点击撤销）' : '今天练完了 · 打卡';
    elToday.classList.toggle('done', done);
    elToday.setAttribute('aria-pressed', done ? 'true' : 'false');
  }

  function renderCal() {
    if (!elGrid || !elTitle) return;
    var y = view.getFullYear(), m = view.getMonth();
    elTitle.textContent = y + ' 年 ' + (m + 1) + ' 月';
    var first = new Date(y, m, 1).getDay(); // 0=周日
    var lead = (first + 6) % 7;            // 周一为第一列
    var days = new Date(y, m + 1, 0).getDate();
    var html = '';
    var wd = ['一', '二', '三', '四', '五', '六', '日'];
    for (var i = 0; i < 7; i++) html += '<span class="ci-wd">' + wd[i] + '</span>';
    for (var b = 0; b < lead; b++) html += '<span class="ci-cell blank"></span>';
    var todayKey = keyOf(new Date());
    for (var d = 1; d <= days; d++) {
      var k = y + '-' + pad(m + 1) + '-' + pad(d);
      var cls = 'ci-cell' + (data[k] ? ' on' : '') + (k === todayKey ? ' today' : '');
      html += '<span class="' + cls + '" title="' + k + (data[k] ? ' 已打卡' : '') + '">' + d + '</span>';
    }
    elGrid.innerHTML = html;
  }

  function renderAll() { renderStats(); renderToday(); renderCal(); }

  if (elToday) elToday.addEventListener('click', function () {
    var k = keyOf(new Date());
    if (data[k]) { delete data[k]; msg('已撤销今天的打卡'); }
    else { data[k] = true; msg('打卡成功，继续坚持'); }
    if (save(data)) renderAll();
  });
  if (elToggle && elCal) elToggle.addEventListener('click', function () {
    var open = elCal.hasAttribute('hidden');
    if (open) { elCal.removeAttribute('hidden'); elToggle.setAttribute('aria-expanded', 'true'); elToggle.textContent = '月度回顾 ‹'; }
    else { elCal.setAttribute('hidden', ''); elToggle.setAttribute('aria-expanded', 'false'); elToggle.textContent = '月度回顾 ›'; }
    if (open) renderCal();
  });
  if (elPrev) elPrev.addEventListener('click', function () {
    view.setMonth(view.getMonth() - 1); renderAll();
  });
  if (elNext) elNext.addEventListener('click', function () {
    view.setMonth(view.getMonth() + 1); renderAll();
  });
  if (elClear) elClear.addEventListener('click', function () {
    if (!window.confirm('确定清空本机全部打卡记录？此操作不可撤销。')) return;
    data = {}; save(data); renderAll(); msg('已清空本机打卡记录');
  });
  if (elExport) elExport.addEventListener('click', function () {
    var keys = Object.keys(data).filter(function (k) { return data[k]; }).sort();
    if (!keys.length) { msg('还没有打卡记录可导出'); return; }
    var csv = '\ufeff日期,是否完成\n' + keys.map(function (k) { return k + ',是'; }).join('\n') + '\n';
    try {
      var blob = new Blob([csv], { type: 'text/csv;charset=utf-8' });
      var a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = '运动打卡记录_' + keyOf(new Date()) + '.csv';
      document.body.appendChild(a); a.click(); document.body.removeChild(a);
      setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
      msg('已导出 ' + keys.length + ' 天记录');
    } catch (e) { msg('导出失败：浏览器不支持'); }
  });

  msg('记录仅存本机浏览器，清除浏览器数据会一并丢失，建议定期导出。');
  renderAll();
})();
