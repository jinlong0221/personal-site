/*!
 * 龙兄知识库 · 3D 手势圣诞树 · 界面增强层
 * 职责：树色切换、页面内弹层（替代车机不支持的原生弹窗）、全屏兜底、
 *       按钮即时反馈、手势状态轻提示（不显示摄像头小窗）。
 * 本文件只操作展示层，不触碰 3D 渲染与手势识别核心逻辑。
 */
(function () {
  'use strict';

  var root = document.documentElement, body = document.body;

  /* ---------- 1. 树色切换：仅调整舞台滤镜 ---------- */
  var skins = [
    { id: 'gold', name: '经典金', hue: 0,   sat: 1,    dot: 'linear-gradient(135deg,#ffe9c9,#f0a860)' },
    { id: 'ice',  name: '冰蓝',   hue: 175, sat: 1.15, dot: 'linear-gradient(135deg,#bfefff,#4aa8e0)' },
    { id: 'rose', name: '绯红',   hue: 330, sat: 1.10, dot: 'linear-gradient(135deg,#ffd0dd,#e05a7a)' },
    { id: 'mint', name: '翡翠',   hue: 100, sat: 1.12, dot: 'linear-gradient(135deg,#d6ffd0,#4fc06a)' }
  ];
  var box = document.createElement('div');
  box.className = 'skin';
  var label = document.createElement('div');
  label.className = 'skin-label';
  label.textContent = '树色';
  box.appendChild(label);
  var btns = [];
  skins.forEach(function (s) {
    var b = document.createElement('button');
    b.type = 'button';
    b.title = s.name;
    b.setAttribute('aria-label', '切换为' + s.name);
    var d = document.createElement('span');
    d.className = 'dot';
    d.style.background = s.dot;
    b.appendChild(d);
    b.addEventListener('click', function () {
      root.style.setProperty('--xm-hue', s.hue + 'deg');
      root.style.setProperty('--xm-sat', s.sat);
      btns.forEach(function (x) { x.classList.remove('on'); });
      b.classList.add('on');
      try { localStorage.setItem('lx_xmas_skin', s.id); } catch (e) {}
      xmToast('已切换 · ' + s.name);
    });
    box.appendChild(b);
    btns.push(b);
  });
  body.appendChild(box);
  try {
    var last = localStorage.getItem('lx_xmas_skin'), idx = skins.findIndex(function (s) { return s.id === last; });
    if (idx > 0) btns[idx].click();
    else btns[0].classList.add('on');
  } catch (e) {
    btns[0].classList.add('on');
  }

  /* ---------- 2. 轻提示 ---------- */
  var toastEl = document.getElementById('toast');
  var toastTimer = null;
  function xmToast(text, ms) {
    if (!toastEl) return;
    toastEl.innerHTML = text;
    toastEl.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toastEl.classList.remove('show'); }, ms || 2600);
  }

  /* ---------- 3. 页面内弹层（替代 prompt / alert，车机可用） ---------- */
  var modal = document.createElement('div');
  modal.className = 'xm-modal';
  modal.id = 'xmModal';
  modal.innerHTML =
    '<div class="xm-modal-card" role="dialog" aria-modal="true">' +
      '<div class="xm-modal-eyebrow">LONGXIONG.VIP · CHRISTMAS</div>' +
      '<h2 class="xm-modal-title" id="xmModalTitle"></h2>' +
      '<p class="xm-modal-desc" id="xmModalDesc"></p>' +
      '<div class="xm-modal-body" id="xmModalBody"></div>' +
      '<div class="xm-modal-actions" id="xmModalActions"></div>' +
    '</div>';
  body.appendChild(modal);

  function closeModal() {
    modal.classList.remove('show');
    modal.setAttribute('aria-hidden', 'true');
  }
  modal.addEventListener('click', function (e) { if (e.target === modal) closeModal(); });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') {
      if (modal.classList.contains('show')) closeModal();
      else if (root.classList.contains('xm-fs')) toggleCssFullscreen();
    }
  });

  function openModal(opts) {
    document.getElementById('xmModalTitle').textContent = opts.title || '';
    document.getElementById('xmModalDesc').textContent = opts.desc || '';
    var bodyEl = document.getElementById('xmModalBody');
    var actions = document.getElementById('xmModalActions');
    bodyEl.innerHTML = '';
    actions.innerHTML = '';
    (opts.body || []).forEach(function (el) { bodyEl.appendChild(el); });
    (opts.actions || []).forEach(function (a) {
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'xm-modal-btn' + (a.primary ? ' primary' : '');
      b.textContent = a.text;
      b.addEventListener('click', function () {
        var keep = a.onClick && a.onClick();
        if (!keep) closeModal();
      });
      actions.appendChild(b);
    });
    modal.classList.add('show');
    modal.setAttribute('aria-hidden', 'false');
    if (opts.focus) setTimeout(function () { try { opts.focus.focus(); } catch (e) {} }, 80);
  }

  /* 名字输入 */
  function promptName(current, onDone) {
    var input = document.createElement('input');
    input.type = 'text';
    input.className = 'xm-input';
    input.maxLength = 20;
    input.placeholder = '输入 TA 的名字（最多 20 字）';
    input.value = current || '';
    openModal({
      title: '写一句专属祝福',
      desc: '名字会显示在圣诞树上方，可用链接把这份心意发给 TA。',
      body: [input],
      actions: [
        { text: '取消' },
        { text: '写上去', primary: true, onClick: function () { onDone(input.value.trim().slice(0, 20)); } }
      ],
      focus: input
    });
    input.addEventListener('keydown', function (e) {
      if (e.key === 'Enter') { onDone(input.value.trim().slice(0, 20)); closeModal(); }
    });
  }

  /* 复制链接 */
  function copyText(text, okMsg) {
    function fallback() {
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.style.cssText = 'position:fixed;left:-9999px;top:0;opacity:0';
      document.body.appendChild(ta);
      ta.focus(); ta.select();
      var ok = false;
      try { ok = document.execCommand('copy'); } catch (e) {}
      document.body.removeChild(ta);
      xmToast(ok ? (okMsg || '链接已复制') : '请长按下方链接手动复制', 3200);
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () { xmToast(okMsg || '链接已复制'); }, fallback);
    } else fallback();
  }

  function showShare(url) {
    var field = document.createElement('div');
    field.className = 'xm-link-box';
    var span = document.createElement('span');
    span.textContent = url;
    field.appendChild(span);
    openModal({
      title: '把这棵树送给 TA',
      desc: '复制下面的网址，发到微信或车机里打开即可。',
      body: [field],
      actions: [
        { text: '关闭' },
        { text: '复制链接', primary: true, onClick: function () { copyText(url, '链接已复制，发给 TA 吧'); return true; } }
      ]
    });
  }

  /* ---------- 4. 全屏兜底（车机浏览器不一定支持全屏 API） ---------- */
  function toggleCssFullscreen() {
    root.classList.toggle('xm-fs');
    var on = root.classList.contains('xm-fs');
    var btn = document.getElementById('btnFull');
    if (btn) {
      btn.classList.toggle('on', on);
      var lbl = btn.querySelector('.lbl');
      if (lbl) lbl.textContent = on ? '退出全屏' : '全屏';
    }
    xmToast(on ? '已全屏 · 按 Esc 或再点一次退出' : '已退出全屏');
  }

  function requestFullscreen() {
    toggleCssFullscreen();
  }

  document.addEventListener('fullscreenchange', function () {
    if (!document.fullscreenElement) {
      var btn = document.getElementById('btnFull');
      if (btn) { btn.classList.remove('on'); var l = btn.querySelector('.lbl'); if (l) l.textContent = '全屏'; }
    }
  });

  /* ---------- 5. 手势状态轻提示：不显示摄像头小窗 ---------- */
  var gPill = document.createElement('div');
  gPill.className = 'xm-gesture-pill';
  gPill.innerHTML = '<span class="xm-g-dot"></span><span class="xm-g-text">手势已开启</span>';
  body.appendChild(gPill);

  var GESTURE_LABEL = {
    open: '张掌 · 左右移动转树',
    pinch: '捏合 · 缩放',
    fist: '握拳 · 星云炸开',
    victory: '比 ✌ · 放烟花',
    point: '伸食指 · 轻转',
    none: '看到手了 · 张开手掌',
    'no-hand': '没看到手 · 把手举到摄像头前'
  };

  /* ---------- 6. 按钮点击即时反馈 ---------- */
  document.addEventListener('pointerdown', function (e) {
    var b = e.target.closest && e.target.closest('.btn, .skin button');
    if (!b) return;
    b.classList.remove('tap');
    void b.offsetWidth;
    b.classList.add('tap');
    setTimeout(function () { b.classList.remove('tap'); }, 320);
  }, true);

  /* ---------- 7. 顶部导航自动隐藏 ---------- */
  var t;
  function wake() {
    body.classList.remove('xmas-idle');
    clearTimeout(t);
    t = setTimeout(function () { body.classList.add('xmas-idle'); }, 2600);
  }
  document.addEventListener('mousemove', function (e) { if (e.clientY < 80) wake(); });
  document.addEventListener('keydown', wake);
  wake();

  /* ---------- 8. 微信环境提示 ---------- */
  if (/MicroMessenger/i.test(navigator.userAgent)) {
    window.addEventListener('DOMContentLoaded', function () {
      var el = document.getElementById('hint');
      if (el) el.textContent = '微信内可能无法开摄像头 · 点右上角「…」用浏览器打开体验手势';
    });
  }

  /* 对外接口：供主脚本调用，全部为页面内实现，不依赖车机原生弹窗 */
  window.__xmasUI = {
    toast: xmToast,
    promptName: promptName,
    showShare: showShare,
    copyText: copyText,
    requestFullscreen: requestFullscreen,
    toggleCssFullscreen: toggleCssFullscreen,
    setGesture: function (name, active, customText) {
      gPill.classList.toggle('show', !!active);
      var txt = gPill.querySelector('.xm-g-text');
      if (txt) txt.textContent = customText || GESTURE_LABEL[name] || '正在启动手势…';
      gPill.classList.toggle('active', !!name && name !== 'none' && name !== 'no-hand');
    }
  };
})();
