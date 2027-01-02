/* ==========================================================================
   screensaver-refine.js — 车机待机屏交互增强（2026-12-13）
   --------------------------------------------------------------------------
   设计约束：
   - 本页 CSP 禁止新增内联脚本，故全部逻辑放本外部同源文件；
   - 不改 screensaver.js 的既有逻辑，只在其之上挂载增强；
   - 视频封面用站内 Pexels 真实照片（同源），无 AI 生成图、无外部接口；
   - 陶土强调色只用于极小状态灯（CSS 里 var(--color-primary)）。
   回滚：删除 screensaver.html 对本文件的一行 <script> 即可。
   ========================================================================== */
(function () {
  'use strict';
  function $(id) { return document.getElementById(id); }

  /* ===== 一、实拍视频：静态高清封面 + 失败优雅降级 ===== */
  var VIDEO_POSTER = {
    grassland: 'photo/grass-1.webp',
    'green-valley': 'photo/grass-3.webp',
    'ocean-waves': 'photo/wave-1.webp',
    'sea-foam': 'photo/wave-4.webp',
    'snow-peaks': 'photo/snow-1.webp',
    'snow-field': 'photo/snow-3.webp',
    'city-night': 'photo/star-1.webp',
    'city-lights': 'photo/star-4.webp',
    'starry-night': 'photo/star-2.webp',
    'milky-way': 'photo/star-3.webp',
    'night-clouds': 'photo/aurora-1.webp',
    'star-trails': 'photo/aurora-3.webp',
    'cat-lick': 'photo/grass-4.webp',
    'dog-tongue': 'photo/grass-2.webp',
    'dog-pomeranian': 'photo/grass-4.webp'
  };
  var DEFAULT_POSTER = 'photo/grass-1.webp';
  var video = $('svVideo');
  var videoBox = video ? video.parentNode : null;

  if (video && videoBox) {
    // 注入静态封面层（真实照片，位于视频下层）
    var poster = document.createElement('img');
    poster.className = 'sv-video-poster';
    poster.alt = '';
    poster.setAttribute('aria-hidden', 'true');
    videoBox.insertBefore(poster, video);

    // 注入极淡的播放/暂停提示（浮动按钮，静置淡出）
    var hint = document.createElement('button');
    hint.type = 'button';
    hint.className = 'sv-video-hint';
    hint.textContent = '点画面暂停 / 播放';
    hint.setAttribute('aria-label', '暂停或播放画面');
    videoBox.appendChild(hint);

    function currentKey() {
      var src = video.getAttribute('src') || '';
      var m = src.match(/\/([^/]+)\.mp4/);
      return m ? m[1] : 'grassland';
    }
    function syncPoster() {
      var key = currentKey();
      var file = VIDEO_POSTER[key] || DEFAULT_POSTER;
      if (poster.getAttribute('src') !== file) poster.setAttribute('src', file);
      // 原生 poster 作为第二重保险（自动播放被拦截时浏览器直接显示）
      if (video.getAttribute('poster') !== file) video.setAttribute('poster', file);
    }
    function degrade() {
      videoBox.classList.add('is-degraded');
    }
    function recover() {
      videoBox.classList.remove('is-degraded');
    }

    syncPoster();
    // 视频源切换后同步封面（screensaver.js 会改 video.src）
    if (window.MutationObserver) {
      new MutationObserver(syncPoster).observe(video, { attributes: true, attributeFilter: ['src'] });
    } else {
      video.addEventListener('loadedmetadata', syncPoster);
    }
    video.addEventListener('error', degrade);
    video.addEventListener('playing', recover);
    video.addEventListener('loadeddata', recover);
    // 提示按钮点击 = 切换播放（video 的 click 监听只在自身，按钮是兄弟节点需单独绑）
    hint.addEventListener('click', function (e) {
      e.stopPropagation();
      if (video.paused) { var p = video.play(); if (p && p.catch) p.catch(function () {}); }
      else { try { video.pause(); } catch (err) {} }
      peekHint();
    });

    // 提示跟随指针/触摸显现，静置 4 秒淡出（与退出按钮节奏一致）
    var hintTimer = null;
    function peekHint() {
      if (!document.body.classList.contains('sv-standby')) return;
      hint.classList.add('is-visible');
      clearTimeout(hintTimer);
      hintTimer = setTimeout(function () { hint.classList.remove('is-visible'); }, 4000);
    }
    document.addEventListener('mousemove', peekHint);
    document.addEventListener('touchstart', peekHint);
    // 暂停状态常驻提示，避免用户忘记如何恢复
    video.addEventListener('pause', function () { videoBox.classList.add('is-paused'); });
    video.addEventListener('play', function () { videoBox.classList.remove('is-paused'); });
  }

  /* ===== 一(续)、照片轮播：同样的极淡提示（点击冒泡到 photoBox 由其脚本处理暂停） ===== */
  var photoBox = $('photoBox');
  if (photoBox) {
    var pHint = document.createElement('button');
    pHint.type = 'button';
    pHint.className = 'sv-video-hint';
    pHint.textContent = '点画面暂停 / 播放';
    pHint.setAttribute('aria-label', '暂停或播放照片轮播');
    photoBox.appendChild(pHint);
    var pHintTimer = null;
    function peekPhotoHint() {
      if (!document.body.classList.contains('sv-standby')) return;
      pHint.classList.add('is-visible');
      clearTimeout(pHintTimer);
      pHintTimer = setTimeout(function () { pHint.classList.remove('is-visible'); }, 4000);
    }
    document.addEventListener('mousemove', peekPhotoHint);
    document.addEventListener('touchstart', peekPhotoHint);
  }

  /* ===== 二、角落浮动控件：全屏 / 菜单（自动隐藏） ===== */
  var fsFab = document.createElement('button');
  fsFab.type = 'button';
  fsFab.className = 'sv-fab sv-fab--fullscreen';
  fsFab.setAttribute('aria-label', '进入或退出全屏待机');
  fsFab.title = '全屏待机';
  fsFab.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 3H3v5M16 3h5v5M8 21H3v-5M16 21h5v-5"/></svg>';

  var menuFab = document.createElement('button');
  menuFab.type = 'button';
  menuFab.className = 'sv-fab sv-fab--menu';
  menuFab.setAttribute('aria-label', '待机菜单');
  menuFab.setAttribute('aria-expanded', 'false');
  menuFab.title = '模式与设置';
  menuFab.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="5" r="1.6"/><circle cx="12" cy="12" r="1.6"/><circle cx="12" cy="19" r="1.6"/></svg>';

  var menu = document.createElement('div');
  menu.className = 'ui-card sv-float-menu';
  menu.setAttribute('role', 'menu');
  menu.setAttribute('aria-label', '待机模式与设置');
  menu.innerHTML =
    '<p class="sv-menu-title">切换画面</p>' +
    '<div class="sv-menu-grid" id="svMenuModes"></div>' +
    '<p class="sv-menu-title sv-menu-title--gap">时钟样式</p>' +
    '<div class="sv-menu-grid" id="svMenuClocks"></div>' +
    '<div class="sv-menu-actions">' +
      '<button type="button" data-act="fullscreen">全屏</button>' +
      '<button type="button" data-act="exit">退出待机</button>' +
    '</div>';

  document.body.appendChild(fsFab);
  document.body.appendChild(menuFab);
  document.body.appendChild(menu);

  var MODES = [
    ['saver', '动态屏保'], ['video', '实拍视频'], ['weather', '天气钟'],
    ['minimal', '极简钟'], ['countdown', '节日倒计时'], ['photo', '照片轮播'], ['world', '世界时钟']
  ];
  var CLOCKS = [['serif', '衬线'], ['mini', '细体'], ['outline', '描边'], ['gold', '金框']];

  function fillMenu(hostId, items, attr) {
    var host = $(hostId);
    if (!host) return;
    items.forEach(function (it) {
      var b = document.createElement('button');
      b.type = 'button';
      b.setAttribute(attr, it[0]);
      b.textContent = it[1];
      b.setAttribute('role', 'menuitem');
      host.appendChild(b);
    });
  }
  fillMenu('svMenuModes', MODES, 'data-goto');
  fillMenu('svMenuClocks', CLOCKS, 'data-clock-style');

  function closeMenu() {
    menu.classList.remove('is-open');
    menuFab.setAttribute('aria-expanded', 'false');
  }
  function refreshMenuState() {
    var curTab = document.querySelector('.sv-tab.active');
    var curClock = document.querySelector('.clock-style.active');
    menu.querySelectorAll('[data-goto]').forEach(function (b) {
      b.classList.toggle('is-active', !!curTab && b.getAttribute('data-goto') === curTab.dataset.tab);
    });
    menu.querySelectorAll('[data-clock-style]').forEach(function (b) {
      b.classList.toggle('is-active', !!curClock && b.getAttribute('data-clock-style') === curClock.dataset.clock);
    });
  }
  menu.addEventListener('click', function (e) {
    var t = e.target.closest('button');
    if (!t) return;
    var goto = t.getAttribute('data-goto');
    var clockStyle = t.getAttribute('data-clock-style');
    var act = t.getAttribute('data-act');
    if (goto) {
      var tab = document.querySelector('.sv-tab[data-tab="' + goto + '"]');
      if (tab) tab.click();
      refreshMenuState();
      closeMenu();
    } else if (clockStyle) {
      var cb = document.querySelector('.clock-style[data-clock="' + clockStyle + '"]');
      if (cb) cb.click();
      refreshMenuState();
    } else if (act === 'fullscreen') {
      var fsBtn = $('fsBtn');
      if (fsBtn) fsBtn.click();
      closeMenu();
    } else if (act === 'exit') {
      var exitBtn = $('standbyExit');
      if (exitBtn) exitBtn.click();
      closeMenu();
    }
  });

  fsFab.addEventListener('click', function () {
    var fsBtn = $('fsBtn');
    if (fsBtn) fsBtn.click();
  });
  menuFab.addEventListener('click', function (e) {
    e.stopPropagation();
    var open = menu.classList.toggle('is-open');
    menuFab.setAttribute('aria-expanded', open ? 'true' : 'false');
    if (open) {
      refreshMenuState();
      fsFab.classList.add('is-visible');
      menuFab.classList.add('is-visible');
    }
  });
  document.addEventListener('click', function (e) {
    if (!menu.contains(e.target) && e.target !== menuFab) closeMenu();
  });

  // 浮动控件随指针/触摸显现，静置 4 秒淡出
  var fabTimer = null;
  function peekFabs() {
    if (!document.body.classList.contains('sv-standby')) return;
    fsFab.classList.add('is-visible');
    menuFab.classList.add('is-visible');
    clearTimeout(fabTimer);
    fabTimer = setTimeout(function () {
      if (!menu.classList.contains('is-open')) {
        fsFab.classList.remove('is-visible');
        menuFab.classList.remove('is-visible');
      }
    }, 4000);
  }
  document.addEventListener('mousemove', peekFabs);
  document.addEventListener('touchstart', peekFabs);

  // 菜单打开期间保持可见；关闭时重新计隐藏
  var observer = window.MutationObserver ? new MutationObserver(function () {
    if (menu.classList.contains('is-open')) {
      clearTimeout(fabTimer);
      fsFab.classList.add('is-visible');
      menuFab.classList.add('is-visible');
    }
  }) : null;
  if (observer) observer.observe(menu, { attributes: true, attributeFilter: ['class'] });

  /* ===== 三、Esc 键退出待机 ===== */
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape' && e.key !== 'Esc') return;
    if (menu.classList.contains('is-open')) { closeMenu(); return; }
    // 真全屏由浏览器原生退出；网址直达的伪待机需显式退出
    if (!document.fullscreenElement && !document.webkitFullscreenElement &&
        document.body.classList.contains('sv-standby')) {
      var exitBtn = $('standbyExit');
      if (exitBtn) exitBtn.click();
    }
  });

  /* ===== 四、各画面激活状态灯（极小陶土点） ===== */
  var statusMap = [
    ['.saver-box', '动态屏保'], ['.video-box', '实拍视频'], ['.photo-box', '照片轮播']
  ];
  statusMap.forEach(function (pair) {
    var box = document.querySelector(pair[0]);
    if (!box || box.querySelector('.sv-mode-status')) return;
    var s = document.createElement('div');
    s.className = 'sv-mode-status';
    s.innerHTML = '<i class="sv-status-dot" aria-hidden="true"></i><span>' + pair[1] + '</span>';
    box.appendChild(s);
  });

  /* ===== 五、天气线条图标：按描述切换纯线条 SVG（非生成图片） ===== */
  var wxIcon = $('wxIcon');
  var wxDesc = $('wxDesc');
  var ICONS = {
    rain: '<path d="M6 14a4 4 0 0 1 .9-7.9A5 5 0 0 1 17 7a3.5 3.5 0 0 1-.5 7H7"/><path d="M8 18l-1 2M12 18l-1 2M16 18l-1 2"/>',
    snow: '<path d="M6 14a4 4 0 0 1 .9-7.9A5 5 0 0 1 17 7a3.5 3.5 0 0 1-.5 7H7"/><path d="M8 18h.01M12 19h.01M16 18h.01"/>',
    cloud: '<path d="M6 15a4 4 0 0 1 .9-7.9A5 5 0 0 1 17 8a3.5 3.5 0 0 1-.5 7H7"/>',
    sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>'
  };
  function pickIcon(desc) {
    desc = desc || '';
    if (/雨|rain|drizzle|shower/i.test(desc)) return ICONS.rain;
    if (/雪|snow|冰雹|hail/i.test(desc)) return ICONS.snow;
    if (/云|阴|多云|cloud|overcast|雾|fog|霾/i.test(desc)) return ICONS.cloud;
    return ICONS.sun;
  }
  function refreshWxIcon() {
    if (!wxIcon || !wxDesc) return;
    var d = wxDesc.textContent || '';
    if (wxIcon.getAttribute('data-desc') === d) return;
    wxIcon.setAttribute('data-desc', d);
    wxIcon.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true">' + pickIcon(d) + '</svg>';
  }
  if (wxIcon && wxDesc) {
    refreshWxIcon();
    setInterval(refreshWxIcon, 3000);
  }

  /* ===== 六、世界时钟：基准时间常显，列表收进次级面板 ===== */
  var worldHeroTime = $('worldBaseTime');
  var worldHeroDate = $('worldBaseDate');
  var WEEK = ['日', '一', '二', '三', '四', '五', '六'];
  function pad(n) { return n < 10 ? '0' + n : '' + n; }
  function fmtTZ(tz, opts) {
    try { return new Intl.DateTimeFormat('zh-CN', Object.assign({ timeZone: tz }, opts)).format(new Date()); }
    catch (e) { return '—'; }
  }
  function refreshWorldBase() {
    if (!worldHeroTime) return;
    worldHeroTime.textContent = fmtTZ('Asia/Shanghai', {
      hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false
    });
    if (worldHeroDate) {
      var parts = fmtTZ('Asia/Shanghai', { year: 'numeric', month: 'long', day: 'numeric', weekday: 'long' });
      worldHeroDate.textContent = '北京时间 · ' + parts;
    }
  }
  if (worldHeroTime) {
    refreshWorldBase();
    setInterval(refreshWorldBase, 1000);
  }
  var worldDetails = document.querySelector('.sv-world-details');
  if (worldDetails) {
    worldDetails.addEventListener('toggle', function () {
      if (worldDetails.open) {
        var grid = $('worldGrid');
        if (grid && !grid.children.length) {
          // 触发一次渲染以确保展开后有内容（screensaver.js 已 build，仅兜底）
          var wt = document.querySelector('.sv-tab[data-tab="world"]');
          if (wt) wt.click();
        }
      }
    });
  }
})();
