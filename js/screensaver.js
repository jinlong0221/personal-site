/* =============================================================
 * 车机待机屏：动态屏保 / 实拍视频 / 天气钟 / 极简钟 / 节日倒计时 / 照片轮播
 * - 实拍视频为 Pexels 免费授权素材，压缩后本地存 static/video/（同源，无外部接口）。
 * - 照片轮播为 24 张 Pexels 免费授权风景照片，存 static/photo/（同源，无外部接口），
 *   CSS Ken Burns 缓推 + 双层 img 淡入淡出，5 秒一张循环。
 * - 动态屏保画面全部由 Canvas 绘制，无外部图片、无外部接口。
 * - 天气读 data/weather-snapshot.json（站内静态快照，非实时）。
 * - 节日读 data/festivals.json（gen_festivals.py 同步生成的滚动清单）。
 * - 脚本由 CSP 哈希白名单之外的外链加载，禁止改回内联脚本 / inline onclick。
 * ============================================================= */
(function () {
  'use strict';

  var WEEK = ['星期日', '星期一', '星期二', '星期三', '星期四', '星期五', '星期六'];
  var TAB_KEY = 'lx_saver_tab';
  var SCENE_KEY = 'lx_saver_scene';
  var VIDEO_KEY = 'lx_saver_video_v2';
  var CLOCK_KEY = 'lx_saver_clock';
  var CLOCKS = ['serif', 'mini', 'outline', 'gold']; // 壁纸顶部时钟四种风格
  var TABS = ['saver', 'video', 'weather', 'minimal', 'countdown', 'photo', 'world'];
  // 世界时钟：489 个 IANA 时区按「全年时间完全相同」合并为 95 组，按洲折叠。
  // 数据由 scripts/gen_world_timezones.py 生成，外链 js/world-tz-data.js 提供，
  // 浏览器内置时区库解析（含夏令时），纯本地计算不联网。
  var WORLD_DATA = window.LX_WORLD_TZ || { groups: [], totalZones: 0, totalGroups: 0 };
  // 24 张 Pexels 免费授权风景照片（1920x1080，同源），Ken Burns 轮播
  var PHOTOS = [
    'photo/aurora-1.webp','photo/aurora-2.webp','photo/aurora-3.webp','photo/aurora-4.webp',
    'photo/aurora-5.webp','photo/aurora-6.webp','photo/aurora-7.webp',
    'photo/grass-1.webp','photo/grass-2.webp','photo/grass-3.webp','photo/grass-4.webp',
    'photo/snow-1.webp','photo/snow-3.webp',
    'photo/star-1.webp','photo/star-2.webp','photo/star-3.webp','photo/star-4.webp',
    'photo/wave-1.webp','photo/wave-2.webp','photo/wave-3.webp','photo/wave-4.webp',
    'photo/wave-5.webp','photo/wave-6.webp','photo/wave-7.webp'
  ];
  var PHOTO_MS = 5000; // 每张停留 5 秒
  var SCENES = ['star', 'aurora', 'ink', 'particle'];
  var VIDEOS = {
    'grassland': 'video/grassland.mp4',
    'green-valley': 'video/green-valley.mp4',
    'ocean-waves': 'video/ocean-waves.mp4',
    'sea-foam': 'video/sea-foam.mp4',
    'snow-peaks': 'video/snow-peaks.mp4',
    'snow-field': 'video/snow-field.mp4',
    'city-night': 'video/city-night.mp4',
    'city-lights': 'video/city-lights.mp4',
    'starry-night': 'video/starry-night.mp4',
    'milky-way': 'video/milky-way.mp4',
    'night-clouds': 'video/night-clouds.mp4',
    'star-trails': 'video/star-trails.mp4',
    'cat-lick': 'video/cat-lick.mp4',
    'dog-tongue': 'video/dog-tongue.mp4',
    'dog-pomeranian': 'video/dog-pomeranian.mp4'
  };

  function $(id) { return document.getElementById(id); }
  function setText(id, text) { var el = $(id); if (el) el.textContent = text; }
  function pad(n) { return n < 10 ? '0' + n : '' + n; }

  // ===== 标签切换 =====
  var activeTab = 'saver';
  var tabs = document.querySelectorAll('.sv-tab');
  var panels = document.querySelectorAll('.sv-panel');

  function applyTab(tab, skipPersist) {
    if (TABS.indexOf(tab) < 0) tab = 'saver';
    activeTab = tab;
    panels.forEach(function (p) { p.hidden = p.dataset.panel !== tab; });
    tabs.forEach(function (t) {
      var on = t.dataset.tab === tab;
      t.classList.toggle('active', on);
      t.setAttribute('aria-selected', on ? 'true' : 'false');
    });
    if (!skipPersist) { try { localStorage.setItem(TAB_KEY, tab); } catch (e) {} }
    if (tab === 'saver') { pauseVideo(); pausePhotos(); resizeCanvas(); startLoop(); }
    else {
      stopLoop();
      if (tab === 'video') { pausePhotos(); playVideo(); }
      else if (tab === 'photo') { pauseVideo(); startPhotos(); }
      else { pauseVideo(); pausePhotos(); }
      if (tab === 'world') renderWorld();
    }
  }
  tabs.forEach(function (t) {
    t.addEventListener('click', function () { applyTab(t.dataset.tab); });
  });

  // ===== 全屏待机（与 clock.html 同一套交互） =====
  var fsBtn = $('fsBtn');
  var standbyExit = $('standbyExit');
  var exitHideTimer = null;
  var urlStandby = false; // 网址 ?standby=1 直达的伪待机（手机浏览器不给自动真全屏，用铺满黑底代替）
  function isFull() { return !!(document.fullscreenElement || document.webkitFullscreenElement); }
  function isStandby() { return urlStandby || isFull(); }
  // 进入网址直达待机：不申请系统全屏，直接套用待机样式；视频沿用上次记忆，标签不落盘以免污染日常选择
  function enterUrlStandby() {
    urlStandby = true;
    document.body.classList.add('sv-standby');
    applyTab('video', true);
    peekExit();
  }
  // 退出网址直达待机：移除待机样式，回到用户日常标签记忆
  function exitUrlStandby() {
    urlStandby = false;
    document.body.classList.remove('sv-standby');
    hideExit();
    var backTab = null;
    try { backTab = localStorage.getItem(TAB_KEY); } catch (e) {}
    applyTab(backTab);
  }
  function doExitFull() {
    if (document.exitFullscreen) document.exitFullscreen();
    else if (document.webkitExitFullscreen) document.webkitExitFullscreen();
  }
  function peekExit() {
    if (!isStandby() || !standbyExit) return;
    standbyExit.classList.add('show');
    clearTimeout(exitHideTimer);
    exitHideTimer = setTimeout(function () { standbyExit.classList.remove('show'); }, 5000);
  }
  function hideExit() {
    clearTimeout(exitHideTimer);
    if (standbyExit) standbyExit.classList.remove('show');
  }
  function updateFsUI() {
    var full = isFull();
    var on = urlStandby || full;
    document.body.classList.toggle('sv-standby', on);
    if (fsBtn) fsBtn.textContent = full ? '退出待机 (Esc)' : '全屏待机';
    if (on) peekExit(); else hideExit();
    if (on && activeTab === 'saver') resizeCanvas();
  }
  if (fsBtn) {
    fsBtn.addEventListener('click', function () {
      if (isFull()) { doExitFull(); return; }
      var el = document.documentElement;
      if (el.requestFullscreen) el.requestFullscreen();
      else if (el.webkitRequestFullscreen) el.webkitRequestFullscreen();
    });
  }
  if (standbyExit) standbyExit.addEventListener('click', function () {
    if (urlStandby) { exitUrlStandby(); return; }
    doExitFull();
  });
  document.addEventListener('mousemove', peekExit);
  document.addEventListener('touchstart', peekExit);
  document.addEventListener('fullscreenchange', updateFsUI);
  document.addEventListener('webkitfullscreenchange', updateFsUI);

  // ===== 实拍视频（Pexels 免费授权素材，本地同源） =====
  var video = $('svVideo');
  var currentVideo = 'grassland';
  function playVideo() {
    if (!video) return;
    var p = video.play();
    if (p && typeof p.catch === 'function') p.catch(function () {}); // 自动播放被拦截时静默，用户点画面可恢复
  }
  function pauseVideo() {
    if (!video) return;
    try { video.pause(); } catch (e) {}
  }
  function applyVideoSource(next) {
    if (!VIDEOS[next]) next = 'grassland';
    currentVideo = next;
    var btns = document.querySelectorAll('.video-scene');
    btns.forEach(function (b) {
      var on = b.dataset.video === next;
      b.classList.toggle('active', on);
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
    try { localStorage.setItem(VIDEO_KEY, next); } catch (e) {}
    if (!video) return;
    var wasFull = isFull();
    video.src = VIDEOS[next];
    video.load();
    if (activeTab === 'video' || wasFull) playVideo();
  }
  var videoBtns = document.querySelectorAll('.video-scene');
  videoBtns.forEach(function (b) {
    b.addEventListener('click', function () { applyVideoSource(b.dataset.video); });
  });
  if (video) {
    // 点画面暂停/播放（无障碍：video 元素本身不可聚焦，用标题提示）
    video.addEventListener('click', function () {
      if (video.paused) playVideo(); else pauseVideo();
    });
    video.addEventListener('error', function () {
      var src = $('videoSrcNote');
      if (src) src.textContent = '视频加载失败，可能文件未部署，请切回「动态屏保」使用。';
    });
  }

  // ===== 照片轮播（Pexels 免费授权风景照片，Ken Burns 缓推 + 淡入淡出） =====
  var photoBox = $('photoBox');
  var slideA = $('photoSlideA');
  var slideB = $('photoSlideB');
  var photoIdx = 0;        // 当前显示的是 PHOTOS 中第几张
  var topIsA = true;       // 当前顶层是 A 还是 B
  var photoTimer = null;
  var photoPaused = false;
  var photoResumeAt = 0;   // 暂停时剩余毫秒
  var photoStartedAt = 0;  // 本轮开始时刻，用于算剩余时间

  function setPhotoImg(el, src, alt) {
    if (!el) return;
    el.classList.remove('kb-in', 'fade-in', 'fade-out');
    el.src = src;
    if (alt !== undefined) el.alt = alt;
  }
  function showNextPhoto() {
    if (PHOTOS.length < 2) return;
    var nextIdx = (photoIdx + 1) % PHOTOS.length;
    var incoming = topIsA ? slideB : slideA;
    var outgoing = topIsA ? slideA : slideB;
    if (!incoming || !outgoing) return;
    setPhotoImg(incoming, PHOTOS[nextIdx], '风景照片 ' + (nextIdx + 1));
    // incoming 必须先成为当前层（opacity:1），再跑推近+淡入动画
    incoming.classList.add('is-current');
    // 强制重排，保证动画类重新触发
    void incoming.offsetWidth;
    incoming.classList.add('kb-in', 'fade-in');
    outgoing.classList.remove('is-current', 'kb-in', 'fade-in');
    outgoing.classList.add('fade-out');
    // 淡出动画结束后清掉 fade-out 类，避免下次复用时残留
    setTimeout(function () { outgoing.classList.remove('fade-out'); }, 1300);
    photoIdx = nextIdx;
    topIsA = !topIsA;
  }
  function schedulePhoto(ms) {
    clearTimeout(photoTimer);
    if (photoPaused) return;
    photoStartedAt = Date.now();
    photoTimer = setTimeout(function () {
      if (activeTab !== 'photo' || photoPaused) return;
      showNextPhoto();
      schedulePhoto(PHOTO_MS);
    }, ms);
  }
  function startPhotos() {
    if (!photoBox || !slideA || !slideB) return;
    if (!slideA.src || slideA.getAttribute('src') === '') setPhotoImg(slideA, PHOTOS[0], '风景照片 1');
    if (photoPaused) { // 从暂停恢复：按剩余时间继续
      photoPaused = false;
      photoBox.classList.remove('is-paused');
      schedulePhoto(photoResumeAt || PHOTO_MS);
      return;
    }
    if (photoTimer) return; // 已在跑
    slideA.classList.add('kb-in');
    schedulePhoto(PHOTO_MS);
  }
  function pausePhotos() {
    if (photoTimer) {
      photoResumeAt = Math.max(200, PHOTO_MS - (Date.now() - photoStartedAt));
      clearTimeout(photoTimer);
      photoTimer = null;
      if (activeTab === 'photo') {
        photoPaused = true;
        if (photoBox) photoBox.classList.add('is-paused');
      }
    }
  }
  if (photoBox) {
    photoBox.addEventListener('click', function () {
      if (photoPaused) startPhotos();
      else pausePhotos();
    });
    photoBox.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); photoBox.click(); }
    });
  }

  // ===== 世界时钟（489 时区 / 95 组，浏览器内置时区，本地计算不联网）=====
  var worldGrid = $('worldGrid');
  var worldResults = $('worldResults');
  var worldSearch = $('worldSearch');
  var worldStat = $('worldStat');
  var worldEls = []; // 合并卡 DOM 引用
  var cityEls = []; // 搜索命中的城市卡 DOM 引用
  var worldCollapsed = {}; // 按洲折叠状态
  var formatterCache = {};
  function getFmt(tz, kind) {
    var key = tz + '|' + kind;
    if (formatterCache[key]) return formatterCache[key];
    var opts;
    if (kind === 'time') opts = { timeZone: tz, hour: '2-digit', minute: '2-digit', second: '2-digit', hourCycle: 'h23' };
    else if (kind === 'date') opts = { timeZone: tz, month: 'long', day: 'numeric', weekday: 'short' };
    else if (kind === 'hour') opts = { timeZone: tz, hour: '2-digit', hourCycle: 'h23' };
    else opts = { timeZone: tz, timeZoneName: 'longOffset' };
    try { formatterCache[key] = new Intl.DateTimeFormat(kind === 'offset' ? 'en-US' : 'zh-CN', opts); }
    catch (e) { formatterCache[key] = null; }
    return formatterCache[key];
  }
  function tzOffsetMinutes(tz, date) {
    // 用 longOffset（如 GMT+08:00）解析该时区此刻相对 UTC 的偏移分钟
    try {
      var f = getFmt(tz, 'offset');
      if (!f) return 0;
      var parts = f.formatToParts(date);
      var name = '';
      for (var i = 0; i < parts.length; i++) { if (parts[i].type === 'timeZoneName') { name = parts[i].value; break; } }
      var m = /GMT([+-])(\d{1,2})(?::(\d{2}))?/.exec(name);
      if (!m) return 0;
      return (m[1] === '-' ? -1 : 1) * (parseInt(m[2], 10) * 60 + parseInt(m[3] || '0', 10));
    } catch (e) { return 0; }
  }
  function fmtDiff(min) {
    if (Math.abs(min) < 1) return '±0';
    var sign = min > 0 ? '+' : '−';
    var h = Math.floor(Math.abs(min) / 60);
    var m = Math.abs(min) % 60;
    return sign + h + (m ? ':' + pad(m) : '');
  }
  function buildWorldCards() {
    if (!worldGrid || worldEls.length) return;
    worldGrid.innerHTML = '';
    (WORLD_DATA.groups || []).forEach(function (g, gi) {
      var sec = document.createElement('section');
      sec.className = 'world-group';
      var head = document.createElement('button');
      head.type = 'button';
      head.className = 'world-group-head';
      head.setAttribute('aria-expanded', 'true');
      var arrow = document.createElement('span'); arrow.className = 'world-group-arrow'; arrow.textContent = '▾';
      var label = document.createElement('span'); label.className = 'world-group-label';
      label.textContent = g.name + '（' + g.items.length + '）';
      head.appendChild(arrow); head.appendChild(label);
      var grid = document.createElement('div'); grid.className = 'world-grid';
      head.addEventListener('click', function () {
        var c = !worldCollapsed[g.id];
        worldCollapsed[g.id] = c;
        grid.hidden = c;
        head.setAttribute('aria-expanded', c ? 'false' : 'true');
        sec.classList.toggle('is-collapsed', c);
      });
      g.items.forEach(function (c) {
        var card = document.createElement('div');
        card.className = 'world-card' + (c.b ? ' is-base' : '');
        var city = document.createElement('div'); city.className = 'world-city';
        city.textContent = c.n + (c.c > 4 ? ' 等' + c.c + '地' : '');
        city.title = c.a + '（' + c.t + '）';
        var time = document.createElement('div'); time.className = 'world-time'; time.textContent = '--:--:--';
        var date = document.createElement('div'); date.className = 'world-date'; date.textContent = '—';
        var meta = document.createElement('div'); meta.className = 'world-meta';
        var diff = document.createElement('span'); diff.className = 'world-diff'; diff.textContent = '—';
        var day = document.createElement('span'); day.className = 'world-day'; day.textContent = '—';
        meta.appendChild(diff); meta.appendChild(day);
        card.appendChild(city); card.appendChild(time); card.appendChild(date); card.appendChild(meta);
        grid.appendChild(card);
        worldEls.push({ c: c, group: g.id, card: card, time: time, date: date, diff: diff, day: day });
      });
      sec.appendChild(head); sec.appendChild(grid); worldGrid.appendChild(sec);
    });
    if (worldStat) worldStat.textContent = WORLD_DATA.totalZones + ' 时区 · ' + WORLD_DATA.totalGroups + ' 组';
    if (worldSearch) worldSearch.addEventListener('input', filterWorld);
  }
  // 短纯英文查询（US/CN）用词边界匹配，避免 Russia 里的 us 误命中；中文地名与长词用子串
  function matchQuery(q, hay) {
    hay = (hay || '').toLowerCase();
    if (/^[a-z0-9]{1,2}$/.test(q)) {
      try { return new RegExp('(^|[^a-z0-9])' + q + '([^a-z0-9]|$)').test(hay); }
      catch (e) { return hay.indexOf(q) >= 0; }
    }
    return hay.indexOf(q) >= 0;
  }
  function buildCityCard(city) {
    var card = document.createElement('div');
    card.className = 'world-card';
    var place = document.createElement('div'); place.className = 'world-city';
    place.textContent = city.n + (city.co ? ' · ' + city.co : '');
    place.title = city.n + (city.ce ? ' · ' + city.ce : '') + '（' + city.t + '）';
    var time = document.createElement('div'); time.className = 'world-time'; time.textContent = '--:--:--';
    var date = document.createElement('div'); date.className = 'world-date'; date.textContent = '—';
    var meta = document.createElement('div'); meta.className = 'world-meta';
    var diff = document.createElement('span'); diff.className = 'world-diff'; diff.textContent = '—';
    var day = document.createElement('span'); day.className = 'world-day'; day.textContent = '—';
    meta.appendChild(diff); meta.appendChild(day);
    card.appendChild(place); card.appendChild(time); card.appendChild(date); card.appendChild(meta);
    return { c: city, card: card, time: time, date: date, diff: diff, day: day };
  }
  function filterWorld() {
    var q = (worldSearch.value || '').trim().toLowerCase();
    if (!q) {
      // 无搜索：显示合并卡，隐藏城市结果
      if (worldGrid) worldGrid.hidden = false;
      if (worldResults) { worldResults.hidden = true; worldResults.innerHTML = ''; }
      cityEls = [];
      if (worldEls.length && !worldEls[0].card.hidden) renderWorld();
      if (worldStat) worldStat.textContent = WORLD_DATA.totalZones + ' 时区 · ' + WORLD_DATA.totalGroups + ' 组';
      return;
    }
    // 有搜索：显示匹配城市的单卡，彻底隐藏合并卡
    if (worldGrid) worldGrid.hidden = true;
    if (!worldResults) return;
    worldResults.innerHTML = '';
    cityEls = [];
    var hits = (WORLD_DATA.cities || []).filter(function (c) { return matchQuery(q, c.q); });
    hits.forEach(function (c) {
      var e = buildCityCard(c);
      worldResults.appendChild(e.card);
      cityEls.push(e);
    });
    worldResults.hidden = false;
    if (worldStat) worldStat.textContent = '找到 ' + hits.length + ' 个城市';
    renderWorld();
  }
  function renderWorld() {
    var now = new Date();
    var baseOff = tzOffsetMinutes('Asia/Shanghai', now);
    // 搜索命中的城市卡：搜谁只显示谁
    cityEls.forEach(function (e) {
      var c = e.c;
      var tf = getFmt(c.t, 'time'), df = getFmt(c.t, 'date'), hf = getFmt(c.t, 'hour');
      var timeStr = '—', dateStr = '—', hour = 0;
      try {
        if (tf) timeStr = tf.format(now);
        if (df) dateStr = df.format(now);
        if (hf) {
          var hParts = hf.formatToParts(now);
          for (var i = 0; i < hParts.length; i++) { if (hParts[i].type === 'hour') { hour = parseInt(hParts[i].value, 10); break; } }
        }
      } catch (err) { timeStr = '—'; dateStr = '—'; }
      e.time.textContent = timeStr;
      e.date.textContent = dateStr;
      e.diff.textContent = fmtDiff(tzOffsetMinutes(c.t, now) - baseOff);
      var isDay = hour >= 6 && hour < 18;
      e.day.textContent = isDay ? '白天' : '夜间';
      e.card.classList.toggle('world-night', !isDay);
    });
    // 无搜索时的合并卡
    worldEls.forEach(function (e) {
      if (e.card.hidden) return; // 搜索过滤掉的卡片不计算，降低开销
      var c = e.c;
      var tf = getFmt(c.t, 'time'), df = getFmt(c.t, 'date'), hf = getFmt(c.t, 'hour');
      var timeStr = '—', dateStr = '—', hour = 0;
      try {
        if (tf) timeStr = tf.format(now);
        if (df) dateStr = df.format(now);
        if (hf) {
          var hParts = hf.formatToParts(now);
          for (var i = 0; i < hParts.length; i++) { if (hParts[i].type === 'hour') { hour = parseInt(hParts[i].value, 10); break; } }
        }
      } catch (err) { timeStr = '—'; dateStr = '—'; }
      e.time.textContent = timeStr;
      e.date.textContent = dateStr;
      var off = tzOffsetMinutes(c.t, now);
      e.diff.textContent = c.b ? '基准' : fmtDiff(off - baseOff);
      var isDay = hour >= 6 && hour < 18;
      e.day.textContent = isDay ? '白天' : '夜间';
      e.card.classList.toggle('world-night', !isDay);
    });
  }
  buildWorldCards();

  // ===== 时间（各画面共用） =====
  function tick() {
    var now = new Date();
    var hh = pad(now.getHours()), mm = pad(now.getMinutes()), ss = pad(now.getSeconds());
    var ymd = now.getFullYear() + '年' + (now.getMonth() + 1) + '月' + now.getDate() + '日';
    setText('svTime', hh + ':' + mm + ':' + ss);
    setText('svDate', ymd + '　' + WEEK[now.getDay()]);
    setText('wxTime', hh + ':' + mm + ':' + ss);
    setText('wxDate', ymd + '　' + WEEK[now.getDay()]);
    setText('mTime', hh + ':' + mm + ':' + ss);
    setText('mDate', ymd + '　' + WEEK[now.getDay()]);
    setText('vtTime', hh + ':' + mm + ':' + ss);
    setText('vtDate', ymd + '　' + WEEK[now.getDay()]);
    setText('ptTime', hh + ':' + mm + ':' + ss);
    setText('ptDate', ymd + '　' + WEEK[now.getDay()]);
    if (activeTab === 'world') renderWorld();
    if (festivals) renderCountdown();
  }

  // ===== 天气快照 =====
  function clockOf(iso) {
    var d = new Date(iso);
    if (isNaN(d.getTime())) return '—';
    return pad(d.getHours()) + ':' + pad(d.getMinutes());
  }
  function loadWeather() {
    fetch('data/weather-snapshot.json', { cache: 'no-store' })
      .then(function (r) { if (!r.ok) throw new Error('bad status'); return r.json(); })
      .then(function (d) {
        setText('wxTemp', (d.temp === undefined || d.temp === null) ? '--°' : d.temp + '°');
        setText('wxDesc', d.desc || '—');
        setText('wxCity', d.city || '—');
        setText('wxUpdated', '站内快照 · ' + clockOf(d.updated) + ' 更新（非实时）');
      })
      .catch(function () { setText('wxUpdated', '天气快照暂不可用'); });
  }

  // ===== 节日倒计时 =====
  var festivals = null;
  function dayDiff(iso) {
    var p = String(iso).split('-');
    if (p.length !== 3) return -1;
    var target = Date.UTC(parseInt(p[0], 10), parseInt(p[1], 10) - 1, parseInt(p[2], 10));
    var n = new Date();
    var today = Date.UTC(n.getFullYear(), n.getMonth(), n.getDate());
    return Math.round((target - today) / 86400000);
  }
  function renderCountdown() {
    if (!festivals || !festivals.length) return;
    var items = festivals.map(function (f) {
      return { label: f.label, date: f.date, days: dayDiff(f.date) };
    }).filter(function (x) { return x.days >= 0; })
      .sort(function (a, b) { return a.days - b.days; });
    var hero = items[0];
    if (!hero) {
      setText('cdLabel', '近期暂无节点');
      setText('cdDate', '');
      setText('cdDays', '—');
      var list = $('cdList'); if (list) list.textContent = '';
      return;
    }
    setText('cdLabel', hero.label);
    setText('cdDate', String(hero.date).slice(5).replace('-', ' / '));
    setText('cdDays', hero.days === 0 ? '今天' : String(hero.days));
    var box = $('cdList');
    if (!box) return;
    box.textContent = '';
    items.slice(1, 7).forEach(function (x) {
      var row = document.createElement('div');
      row.className = 'cd-item';
      var name = document.createElement('span');
      name.className = 'cd-item-name';
      name.textContent = x.label + ' · ' + String(x.date).slice(5).replace('-', '/');
      var days = document.createElement('span');
      days.className = 'cd-item-days';
      days.textContent = x.days === 0 ? '今天' : x.days + ' 天';
      row.appendChild(name);
      row.appendChild(days);
      box.appendChild(row);
    });
  }
  function loadFestivals() {
    fetch('data/festivals.json', { cache: 'no-store' })
      .then(function (r) { if (!r.ok) throw new Error('bad status'); return r.json(); })
      .then(function (list) {
        festivals = Array.isArray(list) ? list : [];
        renderCountdown();
      })
      .catch(function () {
        festivals = null;
        setText('cdLabel', '节日数据暂不可用');
        setText('cdDate', '');
        setText('cdDays', '—');
      });
  }

  // ===== 动态屏保（Canvas 纯代码绘制） =====
  var canvas = $('saverCanvas');
  var ctx = canvas ? canvas.getContext('2d') : null;
  var W = 0, H = 0, raf = null, lastTs = 0;
  var scene = 'star';
  var stars = [], particles = [];
  var reduced = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);

  function initScene() {
    var i;
    stars = [];
    for (i = 0; i < 150; i++) {
      stars.push({
        x: Math.random() * W, y: Math.random() * H,
        r: Math.random() * 1.3 + 0.35,
        p: Math.random() * 6.283, s: Math.random() * 1.5 + 0.35
      });
    }
    particles = [];
    for (i = 0; i < 64; i++) {
      particles.push({
        x: Math.random() * W, y: Math.random() * H,
        vx: (Math.random() - 0.5) * 30, vy: (Math.random() - 0.5) * 30,
        r: Math.random() * 1.6 + 0.8
      });
    }
  }

  function resizeCanvas() {
    if (!canvas || !ctx) return;
    var box = canvas.getBoundingClientRect();
    if (!box.width || !box.height) return;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    W = Math.max(1, Math.round(box.width));
    H = Math.max(1, Math.round(box.height));
    canvas.width = Math.round(W * dpr);
    canvas.height = Math.round(H * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    initScene();
    drawScene(0, 0);
  }

  function drawStar(t) {
    var g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, '#03040d');
    g.addColorStop(0.55, '#0a1025');
    g.addColorStop(1, '#150e22');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, W, H);
    ctx.fillStyle = '#ffffff';
    stars.forEach(function (s) {
      ctx.globalAlpha = 0.28 + 0.68 * Math.abs(Math.sin(t * s.s + s.p));
      ctx.beginPath();
      ctx.arc(s.x, s.y, s.r, 0, 6.283);
      ctx.fill();
    });
    ctx.globalAlpha = 1;
    var cyc = t % 9;
    if (cyc < 1.15) {
      var k = cyc / 1.15;
      var x = W * (0.12 + 0.62 * k);
      var y = H * (0.1 + 0.36 * k);
      var len = Math.min(W, H) * 0.16;
      var lg = ctx.createLinearGradient(x - len, y - len * 0.55, x, y);
      lg.addColorStop(0, 'rgba(255,255,255,0)');
      lg.addColorStop(1, 'rgba(255,255,255,' + (0.75 * (1 - k)).toFixed(3) + ')');
      ctx.strokeStyle = lg;
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(x - len, y - len * 0.55);
      ctx.lineTo(x, y);
      ctx.stroke();
    }
  }

  function drawAurora(t) {
    ctx.fillStyle = '#03060f';
    ctx.fillRect(0, 0, W, H);
    ctx.fillStyle = 'rgba(255,255,255,0.55)';
    stars.slice(0, 70).forEach(function (s) {
      ctx.globalAlpha = 0.25 + 0.5 * Math.abs(Math.sin(t * 0.5 + s.p));
      ctx.fillRect(s.x, s.y, 1.2, 1.2);
    });
    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = 'screen';
    var palette = [
      ['rgba(40,255,180,0)', 'rgba(40,255,180,0.20)', 'rgba(40,255,180,0)'],
      ['rgba(90,190,255,0)', 'rgba(90,190,255,0.18)', 'rgba(90,190,255,0)'],
      ['rgba(180,120,255,0)', 'rgba(180,120,255,0.16)', 'rgba(180,120,255,0)'],
      ['rgba(120,255,220,0)', 'rgba(120,255,220,0.14)', 'rgba(120,255,220,0)']
    ];
    for (var b = 0; b < 4; b++) {
      var base = H * (0.16 + b * 0.13);
      var grad = ctx.createLinearGradient(0, base - 50, 0, base + 180);
      grad.addColorStop(0, palette[b][0]);
      grad.addColorStop(0.45, palette[b][1]);
      grad.addColorStop(1, palette[b][2]);
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.moveTo(0, base + 180);
      for (var x = 0; x <= W; x += 16) {
        var y = base + Math.sin(x / 140 + t * 0.32 + b) * 32
              + Math.sin(x / 57 - t * 0.18 + b * 2) * 11;
        ctx.lineTo(x, y);
      }
      ctx.lineTo(W, base + 180);
      ctx.closePath();
      ctx.fill();
    }
    ctx.globalCompositeOperation = 'source-over';
  }

  function drawInk(t) {
    ctx.fillStyle = '#efece3';
    ctx.fillRect(0, 0, W, H);
    ctx.fillStyle = 'rgba(178,58,46,0.16)';
    ctx.beginPath();
    ctx.arc(W * 0.76, H * 0.24, Math.min(W, H) * 0.1, 0, 6.283);
    ctx.fill();
    for (var i = 0; i < 3; i++) {
      var off = Math.sin(t * 0.08 + i) * 12;
      ctx.fillStyle = 'rgba(24,28,32,' + (0.09 + i * 0.07).toFixed(3) + ')';
      ctx.beginPath();
      ctx.moveTo(-20, H + 20);
      for (var x = -20; x <= W + 20; x += 22) {
        var y = H * (0.5 + i * 0.13)
              + Math.sin(x / 150 + i * 1.7) * 40
              + Math.sin(x / 63 - i * 0.8 + t * 0.08) * 12 + off;
        ctx.lineTo(x, y);
      }
      ctx.lineTo(W + 20, H + 20);
      ctx.closePath();
      ctx.fill();
    }
    for (var j = 0; j < 5; j++) {
      var px = (W * (j + 0.5) / 5 + Math.sin(t * 0.05 + j) * 40 + W) % W;
      var py = H * 0.3 + Math.cos(t * 0.04 + j * 2) * 46;
      var r = Math.min(W, H) * (0.08 + j * 0.018);
      var g = ctx.createRadialGradient(px, py, 0, px, py, r);
      g.addColorStop(0, 'rgba(30,35,40,0.13)');
      g.addColorStop(1, 'rgba(30,35,40,0)');
      ctx.fillStyle = g;
      ctx.fillRect(px - r, py - r, r * 2, r * 2);
    }
  }

  function drawParticle(t, dt) {
    ctx.fillStyle = '#05070f';
    ctx.fillRect(0, 0, W, H);
    var i, j, p, q;
    for (i = 0; i < particles.length; i++) {
      p = particles[i];
      p.x += p.vx * dt;
      p.y += p.vy * dt;
      if (p.x < 0 || p.x > W) p.vx *= -1;
      if (p.y < 0 || p.y > H) p.vy *= -1;
      p.x = Math.max(0, Math.min(W, p.x));
      p.y = Math.max(0, Math.min(H, p.y));
    }
    ctx.lineWidth = 1;
    for (i = 0; i < particles.length; i++) {
      p = particles[i];
      for (j = i + 1; j < particles.length; j++) {
        q = particles[j];
        var dx = p.x - q.x, dy = p.y - q.y;
        var d2 = dx * dx + dy * dy;
        if (d2 < 14000) {
          ctx.strokeStyle = 'rgba(120,190,255,' + (0.22 * (1 - d2 / 14000)).toFixed(3) + ')';
          ctx.beginPath();
          ctx.moveTo(p.x, p.y);
          ctx.lineTo(q.x, q.y);
          ctx.stroke();
        }
      }
    }
    ctx.fillStyle = '#9fd8ff';
    particles.forEach(function (v) {
      ctx.beginPath();
      ctx.arc(v.x, v.y, v.r, 0, 6.283);
      ctx.fill();
    });
  }

  function drawScene(t, dt) {
    if (!ctx || !W || !H) return;
    if (scene === 'aurora') drawAurora(t);
    else if (scene === 'ink') drawInk(t);
    else if (scene === 'particle') drawParticle(t, dt);
    else drawStar(t);
  }
  function loop(ts) {
    if (!raf) return;
    var t = ts / 1000;
    var dt = lastTs ? Math.min(0.05, t - lastTs) : 0;
    lastTs = t;
    drawScene(t, dt);
    raf = requestAnimationFrame(loop);
  }
  function startLoop() {
    if (raf || reduced || document.hidden) return;
    lastTs = 0;
    raf = requestAnimationFrame(loop);
  }
  function stopLoop() {
    if (raf) { cancelAnimationFrame(raf); raf = null; }
  }
  document.addEventListener('visibilitychange', function () {
    if (document.hidden) stopLoop();
    else if (activeTab === 'saver') startLoop();
  });
  var sceneBtns = document.querySelectorAll('.saver-scene');
  function applyScene(next) {
    if (SCENES.indexOf(next) < 0) next = 'star';
    scene = next;
    sceneBtns.forEach(function (b) {
      var on = b.dataset.scene === next;
      b.classList.toggle('active', on);
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
    try { localStorage.setItem(SCENE_KEY, next); } catch (e) {}
    if (ctx && W && H) { initScene(); drawScene(0, 0); }
  }
  sceneBtns.forEach(function (b) {
    b.addEventListener('click', function () { applyScene(b.dataset.scene); });
  });

  // ===== 壁纸时钟风格（仅作用三个壁纸标签共用的顶部时钟）=====
  var clockBtns = document.querySelectorAll('.clock-style');
  function applyClockStyle(next, skipPersist) {
    if (CLOCKS.indexOf(next) < 0) next = 'serif';
    CLOCKS.forEach(function (c) {
      document.body.classList.remove('clock-' + c);
    });
    document.body.classList.add('clock-' + next);
    clockBtns.forEach(function (b) {
      var on = b.dataset.clock === next;
      b.classList.toggle('active', on);
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
    if (!skipPersist) { try { localStorage.setItem(CLOCK_KEY, next); } catch (e) {} }
  }
  clockBtns.forEach(function (b) {
    b.addEventListener('click', function () { applyClockStyle(b.dataset.clock); });
  });

  if (window.addEventListener) window.addEventListener('resize', resizeCanvas);

  // ===== 启动 =====
  var savedTab = null, savedScene = null, savedVideo = null, savedClock = null;
  try {
    savedTab = localStorage.getItem(TAB_KEY);
    savedScene = localStorage.getItem(SCENE_KEY);
    savedVideo = localStorage.getItem(VIDEO_KEY);
    savedClock = localStorage.getItem(CLOCK_KEY);
  } catch (e) {}
  applyScene(savedScene);
  applyVideoSource(savedVideo);
  applyClockStyle(savedClock);
  resizeCanvas();
  applyTab(savedTab);
  // 网址直达待机：screensaver.html?standby=1 打开即进实拍视频待机画面
  if (/[?&]standby=1(?:&|$)/.test(window.location.search)) enterUrlStandby();
  loadWeather();
  loadFestivals();
  tick();
  setInterval(tick, 1000);
  setInterval(function () { loadWeather(); loadFestivals(); }, 10 * 60 * 1000);
})();
