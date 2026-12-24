/*!
 * 龙兄知识库 · 3D 手势圣诞树
 * 核心渲染与手势逻辑基于 jirui5825-pixel/christmas-tree (MIT License, Copyright 2026 jirui5825-pixel)
 * 详见 static/vendor/christmas-tree/ 下的 MIT 授权文件。本站改造：视觉增强、路径适配、品牌署名。
 * 依赖 three.js (MIT) 与 MediaPipe Tasks Vision (Apache-2.0)，均已本地化，不联网、不上传。
 */
(function () {
  'use strict';

  var $ = function (id) { return document.getElementById(id); };
  var TAU = Math.PI * 2;
  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var isMobile = /Android|iPhone|iPad|iPod|Mobile/i.test(navigator.userAgent) ||
                 (navigator.maxTouchPoints > 1 && window.innerWidth < 820);

  function fail(msg) { $('fatalMsg').innerHTML = msg; $('fatal').classList.add('show'); }
  if (typeof THREE === 'undefined') {
    fail('没有找到 <code>vendor/christmas-tree/three.min.js</code>。<br>请把整个文件夹一起上传，不要只传 index.html。');
    return;
  }

  var toastTimer = null;
  function toast(text, ms) {
    var el = $('toast');
    el.innerHTML = text;
    el.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { el.classList.remove('show'); }, ms || 2400);
  }

  /* =====================================================================
     参数
     ===================================================================== */
  var H = 15, R = 6.2, TURNS = 9;
  var TARGET_Y = H * 0.57;
  var fit = { fov: 45, dist: 39, ty: H * 0.48 };

  var N_SHELL   = isMobile ? 10000 : 20000;
  var N_GARLAND = isMobile ? 2600  : 5200;
  var N_ORN     = isMobile ? 200   : 360;
  var N_FLOOR   = isMobile ? 800   : 1500;
  var N_SNOW    = isMobile ? 900   : 1800;

  function coneRadius(y) {
    var t = Math.min(Math.max(y / H, 0), 1);
    return R * Math.pow(1 - t, 0.86);
  }
  function rand(a, b) { return a + Math.random() * (b - a); }

  /* =====================================================================
     渲染器 / 场景 / 后期
     ===================================================================== */
  var stage = $('stage');
  var renderer;
  try {
    renderer = new THREE.WebGLRenderer({ antialias: false, alpha: true, powerPreference: 'high-performance' });
  } catch (e) {
    fail('这个浏览器没能创建 WebGL 上下文。<br>请用较新的 Chrome / Edge / Safari 打开。');
    return;
  }
  var DPR = Math.min(window.devicePixelRatio || 1, 2);
  renderer.setPixelRatio(DPR);
  renderer.setSize(window.innerWidth, window.innerHeight);
  if ('outputEncoding' in renderer) renderer.outputEncoding = THREE.sRGBEncoding;
  renderer.setClearColor(0x000000, 0);
  stage.appendChild(renderer.domElement);

  var scene = new THREE.Scene();
  var camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 400);

  // ---- 全屏四边形（后期用）----
  var fsCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  var fsScene = new THREE.Scene();
  var fsQuad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), null);
  fsQuad.frustumCulled = false;
  fsScene.add(fsQuad);

  var rtOpts = { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, format: THREE.RGBAFormat };
  var rtScene = new THREE.WebGLRenderTarget(2, 2, rtOpts);
  rtScene.texture.encoding = THREE.sRGBEncoding;
  var rtBright = new THREE.WebGLRenderTarget(2, 2, rtOpts);
  var rtBlurA = new THREE.WebGLRenderTarget(2, 2, rtOpts);
  var rtBlurB = new THREE.WebGLRenderTarget(2, 2, rtOpts);

  var VS_QUAD = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }';

  var matBright = new THREE.ShaderMaterial({
    uniforms: { tDiffuse: { value: null }, uThreshold: { value: 0.56 }, uKnee: { value: 0.28 } },
    vertexShader: VS_QUAD,
    fragmentShader: [
      'uniform sampler2D tDiffuse; uniform float uThreshold; uniform float uKnee;',
      'varying vec2 vUv;',
      'void main(){',
      '  vec3 c = texture2D(tDiffuse, vUv).rgb;',
      '  float l = dot(c, vec3(0.2126, 0.7152, 0.0722));',
      '  float w = smoothstep(uThreshold, uThreshold + uKnee, l);',
      '  gl_FragColor = vec4(c * w, 1.0);',
      '}'
    ].join('\n'),
    depthTest: false, depthWrite: false
  });

  var matBlur = new THREE.ShaderMaterial({
    uniforms: { tDiffuse: { value: null }, uDir: { value: new THREE.Vector2(1, 0) } },
    vertexShader: VS_QUAD,
    fragmentShader: [
      'uniform sampler2D tDiffuse; uniform vec2 uDir;',
      'varying vec2 vUv;',
      'void main(){',
      '  vec3 s = texture2D(tDiffuse, vUv).rgb * 0.227027;',
      '  s += (texture2D(tDiffuse, vUv + uDir * 1.3846).rgb + texture2D(tDiffuse, vUv - uDir * 1.3846).rgb) * 0.316216;',
      '  s += (texture2D(tDiffuse, vUv + uDir * 3.2308).rgb + texture2D(tDiffuse, vUv - uDir * 3.2308).rgb) * 0.070270;',
      '  gl_FragColor = vec4(s, 1.0);',
      '}'
    ].join('\n'),
    depthTest: false, depthWrite: false
  });

  var matComp = new THREE.ShaderMaterial({
    uniforms: {
      tScene: { value: null }, tBloom: { value: null },
      uStrength: { value: 0.62 }, uVignette: { value: 0.30 }
    },
    vertexShader: VS_QUAD,
    fragmentShader: [
      'uniform sampler2D tScene; uniform sampler2D tBloom;',
      'uniform float uStrength; uniform float uVignette;',
      'varying vec2 vUv;',
      'void main(){',
      '  vec3 base = texture2D(tScene, vUv).rgb;',
      '  vec3 bloom = texture2D(tBloom, vUv).rgb;',
      '  vec3 col = base + bloom * uStrength;',
      '  float l = dot(col, vec3(0.299, 0.587, 0.114));',
      '  col = mix(vec3(l), col, 1.16);',
      '  col = pow(max(col, 0.0), vec3(0.96));',
      '  float d = distance(vUv, vec2(0.5));',
      '  col *= 1.0 - smoothstep(0.42, 0.98, d) * uVignette * 0.35;',
      '  gl_FragColor = vec4(col, 1.0);',
      '}'
    ].join('\n'),
    depthTest: false, depthWrite: false
  });

  var BLOOM_SCALE = 0.5;
  function resizeTargets(w, h) {
    rtScene.setSize(w, h);
    var bw = Math.max(2, Math.floor(w * BLOOM_SCALE)), bh = Math.max(2, Math.floor(h * BLOOM_SCALE));
    rtBright.setSize(bw, bh); rtBlurA.setSize(bw, bh); rtBlurB.setSize(bw, bh);
    matBlur.uniforms.uDir.value.set(1 / bw, 0);
  }

  /* =====================================================================
     点材质
     ===================================================================== */
  var POINT_VERT = [
    'uniform float uTime; uniform float uPR; uniform float uScale; uniform float uSway;',
    'uniform float uTwinkle; uniform float uAlpha; uniform float uExplode;',
    'attribute float aSize; attribute float aPhase; attribute float aAlpha;',
    'attribute vec3 aColor; attribute vec3 aDir;',
    'varying vec3 vColor; varying float vA;',
    'void main() {',
    '  vec3 p = position;',
    '  float h = max(p.y, 0.0) / ' + H.toFixed(1) + ';',
    '  float s = sin(uTime * 0.75 + h * 3.0 + aPhase * 6.2831);',
    '  p.x += s * uSway * (0.25 + h * 1.1);',
    '  p.z += cos(uTime * 0.62 + h * 2.4 + aPhase * 6.2831) * uSway * (0.25 + h * 1.1);',
    '  // 握拳炸开：沿随机方向推出去、上浮并增亮，炸成整片星云',
    '  float ex = uExplode * uExplode;',
    '  p += aDir * (ex * (8.0 + 11.0 * aPhase));',
    '  p.y += ex * (aPhase - 0.35) * 5.0;',
    '  vec4 mv = modelViewMatrix * vec4(p, 1.0);',
    '  gl_Position = projectionMatrix * mv;',
    '  float tw = mix(1.0, 0.5 + 0.5 * sin(uTime * 2.6 + aPhase * 21.0), uTwinkle);',
    '  float ps = aSize * uScale * uPR * (66.0 / max(-mv.z, 0.001)) * (0.8 + 0.4 * tw) * (1.0 + ex * 0.55);',
    '  gl_PointSize = clamp(ps, 1.0, 32.0);',
    '  vColor = aColor * (1.0 + ex * 0.45);',
    '  vA = uAlpha * (0.40 + 0.32 * tw) * aAlpha * (1.0 - ex * 0.12);',
    '}'
  ].join('\n');

  var POINT_FRAG = [
    'varying vec3 vColor; varying float vA; uniform float uSoft;',
    'void main() {',
    '  vec2 uv = gl_PointCoord - 0.5;',
    '  float d = length(uv) * 2.0;',
    '  if (d > 1.0) discard;',
    '  float a = smoothstep(1.0, 0.0, d);',
    '  a = pow(a, uSoft);',
    '  gl_FragColor = vec4(vColor * (0.55 + 0.75 * a), a * vA);',
    '}'
  ].join('\n');

  function makeMaterial(opts) {
    return new THREE.ShaderMaterial({
      uniforms: {
        uTime:    { value: 0 },
        uPR:      { value: DPR },
        uScale:   { value: opts.scale || 1 },
        uSway:    { value: opts.sway || 0 },
        uTwinkle: { value: opts.twinkle != null ? opts.twinkle : 0.6 },
        uAlpha:   { value: opts.alpha != null ? opts.alpha : 1 },
        uSoft:    { value: opts.soft != null ? opts.soft : 2.2 },
        uExplode: { value: 0 }
      },
      vertexShader: POINT_VERT,
      fragmentShader: POINT_FRAG,
      transparent: true, depthWrite: false, depthTest: true,
      blending: THREE.AdditiveBlending
    });
  }

  var explodeMats = [];
  function buildPoints(count, fill, material) {
    var pos = new Float32Array(count * 3);
    var col = new Float32Array(count * 3);
    var dir = new Float32Array(count * 3);
    var size = new Float32Array(count);
    var phase = new Float32Array(count);
    var alpha = new Float32Array(count);
    var c = new THREE.Color();
    for (var i = 0; i < count; i++) {
      var o = i * 3;
      fill(i, pos, o, c, size, i, phase, alpha);
      col[o] = c.r; col[o + 1] = c.g; col[o + 2] = c.b;
      // 炸开方向：以原点为心的球面 + 一点随机
      var dx = pos[o], dy = pos[o + 1] - H * 0.35, dz = pos[o + 2];
      var len = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1;
      dir[o]     = dx / len + rand(-0.25, 0.25);
      dir[o + 1] = dy / len * 0.7 + rand(-0.2, 0.35);
      dir[o + 2] = dz / len + rand(-0.25, 0.25);
    }
    var g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.setAttribute('aColor', new THREE.BufferAttribute(col, 3));
    g.setAttribute('aDir', new THREE.BufferAttribute(dir, 3));
    g.setAttribute('aSize', new THREE.BufferAttribute(size, 1));
    g.setAttribute('aPhase', new THREE.BufferAttribute(phase, 1));
    g.setAttribute('aAlpha', new THREE.BufferAttribute(alpha, 1));
    var p = new THREE.Points(g, material);
    p.frustumCulled = false;
    return p;
  }

  /* =====================================================================
     树 / 雪 / 地面
     ===================================================================== */
  var matTree = makeMaterial({ scale: 1.0, sway: 0.22, twinkle: 0.55, soft: 2.0, alpha: 0.95 });
  var matGarland = makeMaterial({ scale: 1.25, sway: 0.26, twinkle: 0.8, soft: 1.7, alpha: 1.0 });
  var matOrn = makeMaterial({ scale: 0.95, sway: 0.2, twinkle: 0.35, soft: 1.5, alpha: 1.0 });
  explodeMats.push(matTree, matGarland, matOrn);

  var treeGroup = new THREE.Group();
  scene.add(treeGroup);

  treeGroup.add(buildPoints(N_SHELL, function (i, pos, o, c, size, idx, phase, alpha) {
    var y = H * Math.pow(Math.random(), 1.16);
    var r = coneRadius(y) * rand(0.80, 1.0);
    var a = Math.random() * TAU;
    pos[o] = Math.cos(a) * r; pos[o + 1] = y + rand(-0.12, 0.12); pos[o + 2] = Math.sin(a) * r;
    var t = y / H;
    c.setHSL(rand(0.30, 0.38) - t * 0.05, rand(0.55, 0.95), rand(0.12, 0.30) + t * 0.13);
    size[idx] = rand(0.7, 1.7); phase[idx] = Math.random(); alpha[idx] = 1;
  }, matTree));

  (function garland() {
    var strands = 6, per = Math.floor(N_GARLAND / strands);
    treeGroup.add(buildPoints(per * strands, function (i, pos, o, c, size, k, phase, alpha) {
      var s = Math.floor(i / per), t = (i % per) / per;
      var y = t * H * 0.985;
      var a = (t * TURNS + s / strands) * TAU;
      var r = coneRadius(y) * 1.015;
      pos[o] = Math.cos(a) * r; pos[o + 1] = y; pos[o + 2] = Math.sin(a) * r;
      var warm = Math.pow(t, 3);
      c.setHSL(0.12 - warm * 0.01, 0.92, 0.50 + warm * 0.16);
      size[k] = rand(1.3, 2.5); phase[k] = Math.random(); alpha[k] = 1;
    }, matGarland));
  })();

  treeGroup.add(buildPoints(N_ORN, function (i, pos, o, c, size, k, phase, alpha) {
    var y = rand(0.2, H * 0.96);
    var a = Math.random() * TAU;
    var r = coneRadius(y) * 1.035;
    pos[o] = Math.cos(a) * r; pos[o + 1] = y; pos[o + 2] = Math.sin(a) * r;
    var pick = Math.random();
    if (pick < 0.5)       c.setHSL(0.105, 0.92, 0.62);
    else if (pick < 0.78) c.setHSL(0.995, 0.88, 0.55);
    else                  c.setHSL(0.55, 0.42, 0.86);
    size[k] = rand(2.2, 4.0); phase[k] = Math.random(); alpha[k] = 1;
  }, matOrn));

  var matFloor = makeMaterial({ scale: 0.8, sway: 0, twinkle: 0.9, soft: 2.4, alpha: 0.9 });
  scene.add(buildPoints(N_FLOOR, function (i, pos, o, c, size, k, phase, alpha) {
    var a = Math.random() * TAU;
    var r = rand(2.0, 12.5);
    pos[o] = Math.cos(a) * r; pos[o + 1] = -0.15 + rand(-0.05, 0.05); pos[o + 2] = Math.sin(a) * r;
    var fade = 1 - Math.min(r / 12.5, 1);
    c.setHSL(rand(0.07, 0.14), 0.8, 0.20 + fade * 0.18);
    size[k] = rand(0.4, 1.2) * (0.35 + fade * 0.9);
    phase[k] = Math.random();
    alpha[k] = rand(0.15, 0.55) * fade;
  }, matFloor));

  /* ---------------- 贴图 ---------------- */
  function radialTexture(stops, size) {
    size = size || 256;
    var cv = document.createElement('canvas');
    cv.width = cv.height = size;
    var ctx = cv.getContext('2d');
    var g = ctx.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
    stops.forEach(function (s) { g.addColorStop(s[0], s[1]); });
    ctx.fillStyle = g; ctx.fillRect(0, 0, size, size);
    var tex = new THREE.CanvasTexture(cv);
    if ('encoding' in tex) tex.encoding = THREE.sRGBEncoding;
    return tex;
  }
  var glowTex = radialTexture([
    [0, 'rgba(255,214,160,0.85)'],
    [0.35, 'rgba(255,168,90,0.30)'],
    [1, 'rgba(255,140,60,0)']
  ]);

  var pool = new THREE.Mesh(
    new THREE.PlaneGeometry(40, 40),
    new THREE.MeshBasicMaterial({ map: glowTex, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.28 })
  );
  pool.rotation.x = -Math.PI / 2;
  pool.position.y = -0.2;
  scene.add(pool);

  function starTexture() {
    var s = 512, cv = document.createElement('canvas');
    cv.width = cv.height = s;
    var ctx = cv.getContext('2d'), cx = s / 2;
    var g = ctx.createRadialGradient(cx, cx, 0, cx, cx, s * 0.5);
    g.addColorStop(0, 'rgba(255,255,255,1)');
    g.addColorStop(0.12, 'rgba(255,244,214,0.95)');
    g.addColorStop(0.3, 'rgba(255,206,130,0.35)');
    g.addColorStop(1, 'rgba(255,180,90,0)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, s, s);
    ctx.globalCompositeOperation = 'lighter';
    ctx.translate(cx, cx);
    for (var k = 0; k < 4; k++) {
      ctx.rotate(Math.PI / 2);
      var lg = ctx.createLinearGradient(0, 0, 0, -s * 0.48);
      lg.addColorStop(0, 'rgba(255,250,235,0.9)');
      lg.addColorStop(1, 'rgba(255,220,160,0)');
      ctx.fillStyle = lg;
      ctx.beginPath();
      ctx.moveTo(-s * 0.012, 0); ctx.lineTo(0, -s * 0.48); ctx.lineTo(s * 0.012, 0);
      ctx.closePath(); ctx.fill();
    }
    var tex = new THREE.CanvasTexture(cv);
    if ('encoding' in tex) tex.encoding = THREE.sRGBEncoding;
    return tex;
  }

  var star = new THREE.Sprite(new THREE.SpriteMaterial({
    map: starTexture(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.95
  }));
  star.scale.set(2.6, 2.6, 1);
  star.position.set(0, H + 0.55, 0);
  scene.add(star);

  var starHalo = new THREE.Sprite(new THREE.SpriteMaterial({
    map: glowTex, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.20
  }));
  starHalo.scale.set(8.5, 8.5, 1);
  starHalo.position.copy(star.position);
  scene.add(starHalo);

  /* ---------------- 雪 ---------------- */
  var snowData = [];
  var matSnow = makeMaterial({ scale: 1.0, sway: 0, twinkle: 0.5, soft: 2.4, alpha: 0.95 });
  var snow = buildPoints(N_SNOW, function (i, pos, o, c, size, k, phase, alpha) {
    var x = rand(-26, 26), y = rand(0, 32), z = rand(-26, 26);
    pos[o] = x; pos[o + 1] = y; pos[o + 2] = z;
    c.setHSL(0.56, rand(0.05, 0.3), rand(0.72, 0.96));
    size[k] = rand(0.5, 1.35); phase[k] = Math.random(); alpha[k] = rand(0.30, 0.85);
    snowData.push({ vy: rand(0.35, 1.15), drift: rand(0.25, 0.9), ph: Math.random() * TAU });
  }, matSnow);
  scene.add(snow);
  var snowPos = snow.geometry.attributes.position;

  /* ---------------- 星火（3D 点击迸发）---------------- */
  var MAX_SPARK = 420;
  var sparkGeo = new THREE.BufferGeometry();
  var sparkPos = new Float32Array(MAX_SPARK * 3);
  var sparkCol = new Float32Array(MAX_SPARK * 3);
  var sparkDir = new Float32Array(MAX_SPARK * 3);
  var sparkSize = new Float32Array(MAX_SPARK);
  var sparkPhase = new Float32Array(MAX_SPARK);
  var sparkAlpha = new Float32Array(MAX_SPARK);
  var sparkVel = new Float32Array(MAX_SPARK * 3);
  var sparkLife = new Float32Array(MAX_SPARK);
  sparkGeo.setAttribute('position', new THREE.BufferAttribute(sparkPos, 3));
  sparkGeo.setAttribute('aColor', new THREE.BufferAttribute(sparkCol, 3));
  sparkGeo.setAttribute('aDir', new THREE.BufferAttribute(sparkDir, 3));
  sparkGeo.setAttribute('aSize', new THREE.BufferAttribute(sparkSize, 1));
  sparkGeo.setAttribute('aPhase', new THREE.BufferAttribute(sparkPhase, 1));
  sparkGeo.setAttribute('aAlpha', new THREE.BufferAttribute(sparkAlpha, 1));
  var matSpark = makeMaterial({ scale: 1.0, sway: 0, twinkle: 0.75, soft: 2.0 });
  var sparks = new THREE.Points(sparkGeo, matSpark);
  sparks.frustumCulled = false;
  scene.add(sparks);
  var sparkCursor = 0, tmpColor = new THREE.Color();

  function burst(x, y, z, n, hue) {
    for (var i = 0; i < n; i++) {
      var k = sparkCursor % MAX_SPARK; sparkCursor++;
      var o = k * 3;
      sparkPos[o] = x; sparkPos[o + 1] = y; sparkPos[o + 2] = z;
      var th = Math.random() * TAU, ph = Math.acos(rand(-1, 1)), sp = rand(1.2, 6.2);
      sparkVel[o] = Math.sin(ph) * Math.cos(th) * sp;
      sparkVel[o + 1] = Math.cos(ph) * sp * 0.85 + 1.1;
      sparkVel[o + 2] = Math.sin(ph) * Math.sin(th) * sp;
      tmpColor.setHSL(hue + rand(-0.05, 0.05), rand(0.5, 0.95), rand(0.6, 0.85));
      sparkCol[o] = tmpColor.r; sparkCol[o + 1] = tmpColor.g; sparkCol[o + 2] = tmpColor.b;
      sparkDir[o] = 0; sparkDir[o + 1] = 0; sparkDir[o + 2] = 0;
      sparkSize[k] = rand(1.0, 2.6); sparkPhase[k] = Math.random(); sparkAlpha[k] = 1;
      sparkLife[k] = rand(0.9, 1.9);
    }
    sparkGeo.attributes.position.needsUpdate = true;
    sparkGeo.attributes.aColor.needsUpdate = true;
    sparkGeo.attributes.aSize.needsUpdate = true;
    sparkGeo.attributes.aAlpha.needsUpdate = true;
    sparkGeo.attributes.aPhase.needsUpdate = true;
  }

  function updateSparks(dt) {
    var any = false;
    for (var k = 0; k < MAX_SPARK; k++) {
      if (sparkLife[k] <= 0) continue;
      any = true;
      var o = k * 3;
      sparkLife[k] -= dt;
      sparkVel[o + 1] -= 4.2 * dt;
      sparkVel[o] *= (1 - 0.9 * dt); sparkVel[o + 2] *= (1 - 0.9 * dt);
      sparkPos[o] += sparkVel[o] * dt;
      sparkPos[o + 1] += sparkVel[o + 1] * dt;
      sparkPos[o + 2] += sparkVel[o + 2] * dt;
      if (sparkPos[o + 1] < -0.1) { sparkPos[o + 1] = -0.1; sparkVel[o + 1] *= -0.25; }
      var l = Math.max(sparkLife[k], 0);
      sparkAlpha[k] = sparkLife[k] <= 0 ? 0 : Math.min(1, l * 1.4);
    }
    if (any) {
      sparkGeo.attributes.position.needsUpdate = true;
      sparkGeo.attributes.aAlpha.needsUpdate = true;
    }
  }

  /* =====================================================================
     2D 烟花层
     ===================================================================== */
  var fx = $('fx');
  var fxCtx = fx.getContext('2d');
  var fxParts = [];
  var fxW = 0, fxH = 0;

  function resizeFx() {
    fxW = fx.width = Math.floor(window.innerWidth * Math.min(window.devicePixelRatio || 1, 2));
    fxH = fx.height = Math.floor(window.innerHeight * Math.min(window.devicePixelRatio || 1, 2));
    fx.style.width = window.innerWidth + 'px';
    fx.style.height = window.innerHeight + 'px';
  }

  var fxRings = [];
  var fxFlashes = [];

  function firework(nx, ny, count, hue) {
    var x = nx * fxW, y = ny * fxH;
    var s = Math.max(0.55, Math.min(fxW, fxH) / 900);
    // 爆心闪光 + 扩张冲击波，先给一记"炸开"的冲击感
    fxFlashes.push({ x: x, y: y, life: 1, hue: hue, r: (110 + Math.random() * 45) * s });
    fxRings.push({ x: x, y: y, r: 6 * s, maxR: (150 + Math.random() * 70) * s, life: 1, hue: hue });
    var n = Math.max(count, isMobile ? 110 : 160);
    for (var i = 0; i < n; i++) {
      var a = Math.random() * TAU;
      var tier = Math.random();
      var speed, decay, size, trail, split;
      if (tier < 0.70) {
        speed = (5.0 + Math.random() * 9.5) * s;
        decay = 0.008 + Math.random() * 0.009;
        size = (0.9 + Math.random() * 1.4) * s;
        trail = true;
        split = Math.random() < 0.28;
      } else if (tier < 0.88) {
        speed = (1.8 + Math.random() * 4.0) * s;
        decay = 0.013 + Math.random() * 0.010;
        size = (1.1 + Math.random() * 1.5) * s;
        trail = true;
        split = false;
      } else {
        speed = (1.0 + Math.random() * 3.0) * s;
        decay = 0.004 + Math.random() * 0.004;
        size = (0.7 + Math.random() * 0.9) * s;
        trail = false;
        split = false;
      }
      fxParts.push({
        x: x, y: y, px: x, py: y,
        vx: Math.cos(a) * speed,
        vy: Math.sin(a) * speed - (tier > 0.88 ? 2.0 : 0.6) * s,
        life: 1, decay: decay,
        hue: hue + rand(-18, 18),
        size: size, trail: trail, split: split,
        tw: Math.random() * TAU,
        g: tier > 0.88 ? 2.2 : 3.6
      });
    }
    if (fxParts.length > 2800) fxParts.splice(0, fxParts.length - 2800);
  }

  function updateFx(dt) {
    // 慢一点的擦除，留下明显的拖尾光丝
    fxCtx.globalCompositeOperation = 'destination-out';
    fxCtx.fillStyle = 'rgba(0,0,0,' + Math.min(0.34, dt * 3.4) + ')';
    fxCtx.fillRect(0, 0, fxW, fxH);
    fxCtx.globalCompositeOperation = 'lighter';
    var s = Math.max(0.55, Math.min(fxW, fxH) / 900);
    var gy = dt * (fxH / 900);

    // 爆心闪白
    for (var f = fxFlashes.length - 1; f >= 0; f--) {
      var fl = fxFlashes[f];
      fl.life -= dt * 4.2;
      if (fl.life <= 0) { fxFlashes.splice(f, 1); continue; }
      var fa = Math.max(fl.life, 0);
      var rad = fl.r * (1.25 - fa * 0.35);
      var gr = fxCtx.createRadialGradient(fl.x, fl.y, 0, fl.x, fl.y, rad);
      gr.addColorStop(0, 'hsla(' + fl.hue + ',100%,94%,' + (fa * 0.95) + ')');
      gr.addColorStop(0.28, 'hsla(' + fl.hue + ',100%,72%,' + (fa * 0.55) + ')');
      gr.addColorStop(1, 'hsla(' + fl.hue + ',100%,60%,0)');
      fxCtx.fillStyle = gr;
      fxCtx.beginPath();
      fxCtx.arc(fl.x, fl.y, rad, 0, TAU);
      fxCtx.fill();
    }

    // 冲击波光环
    for (var r = fxRings.length - 1; r >= 0; r--) {
      var rg = fxRings[r];
      rg.life -= dt * 3.0;
      if (rg.life <= 0) { fxRings.splice(r, 1); continue; }
      var ra = Math.max(rg.life, 0);
      rg.r += (rg.maxR - rg.r) * Math.min(1, dt * 9);
      fxCtx.strokeStyle = 'hsla(' + rg.hue + ',100%,78%,' + (ra * 0.65) + ')';
      fxCtx.lineWidth = (1.2 + 3.2 * ra) * s;
      fxCtx.beginPath();
      fxCtx.arc(rg.x, rg.y, rg.r, 0, TAU);
      fxCtx.stroke();
      fxCtx.strokeStyle = 'rgba(255,250,235,' + (ra * 0.45) + ')';
      fxCtx.lineWidth = Math.max(0.8, 1.1 * s);
      fxCtx.beginPath();
      fxCtx.arc(rg.x, rg.y, rg.r * 0.92, 0, TAU);
      fxCtx.stroke();
    }

    for (var i = fxParts.length - 1; i >= 0; i--) {
      var p = fxParts[i];
      p.life -= p.decay;
      if (p.life <= 0) { fxParts.splice(i, 1); continue; }
      p.px = p.x; p.py = p.y;
      p.vy += p.g * gy;
      p.vx *= (1 - 0.55 * dt);
      p.vy *= (1 - 0.35 * dt);
      p.x += p.vx * dt * 60;
      p.y += p.vy * dt * 60;
      var a = Math.max(p.life, 0);
      // 尾段高频闪烁，像慢慢熄灭的火星
      if (a < 0.38 && Math.sin(tAcc * 38 + p.tw) < -0.15) a *= 0.35;
      var light = 60 + a * 30;
      if (p.trail) {
        fxCtx.strokeStyle = 'hsla(' + p.hue + ',100%,' + light + '%,' + (a * 0.6) + ')';
        fxCtx.lineWidth = Math.max(0.8, p.size * (0.4 + a) * 0.9);
        fxCtx.beginPath();
        fxCtx.moveTo(p.px, p.py);
        fxCtx.lineTo(p.x, p.y);
        fxCtx.stroke();
      }
      fxCtx.fillStyle = 'hsla(' + p.hue + ',100%,' + light + '%,' + (a * 0.95) + ')';
      fxCtx.beginPath();
      fxCtx.arc(p.x, p.y, Math.max(0.8, p.size * (0.35 + a)), 0, TAU);
      fxCtx.fill();
      // 二次裂变：主爆裂粒子中途炸出细碎星点
      if (p.split && p.life < 0.46) {
        p.split = false;
        for (var c = 0; c < 4 && fxParts.length < 2800; c++) {
          var ca = Math.random() * TAU, cs = (0.8 + Math.random() * 2.4) * s;
          fxParts.push({
            x: p.x, y: p.y, px: p.x, py: p.y,
            vx: p.vx * 0.35 + Math.cos(ca) * cs,
            vy: p.vy * 0.35 + Math.sin(ca) * cs,
            life: 0.65, decay: 0.022 + Math.random() * 0.018,
            hue: p.hue + rand(-12, 12),
            size: Math.max(0.55, p.size * 0.55),
            trail: false, split: false, tw: Math.random() * TAU, g: 3.2
          });
        }
      }
    }
  }

  /* =====================================================================
     相机 / 交互
     ===================================================================== */
  var theta = 0.35, phi = 0.13, dist = 39, targetDist = 39;
  var dTheta = 0, dPhi = 0;
  var dragging = false, lastX = 0, lastY = 0, idleAt = 0, pinchStart = 0, pinchDist = 0;
  var userZoomed = false;
  var el = renderer.domElement;

  function onDown(e) {
    dragging = true; lastX = e.clientX; lastY = e.clientY; dTheta = dPhi = 0;
    el.style.cursor = 'grabbing';
    idleAt = performance.now() + 2600;
  }
  function onMove(e) {
    if (!dragging) return;
    var dx = e.clientX - lastX, dy = e.clientY - lastY;
    lastX = e.clientX; lastY = e.clientY;
    dTheta = -dx * 0.0055; dPhi = -dy * 0.0035;
    theta += dTheta;
    phi = Math.min(Math.max(phi + dPhi, -0.22), 0.78);
    idleAt = performance.now() + 2600;
  }
  function onUp() { dragging = false; el.style.cursor = 'grab'; idleAt = performance.now() + 1600; }

  el.style.cursor = 'grab';
  el.addEventListener('pointerdown', onDown);
  window.addEventListener('pointermove', onMove, { passive: true });
  window.addEventListener('pointerup', onUp);
  window.addEventListener('pointercancel', onUp);

  el.addEventListener('wheel', function (e) {
    e.preventDefault();
    userZoomed = true;
    targetDist = Math.min(Math.max(targetDist + e.deltaY * 0.022, 16), 62);
    idleAt = performance.now() + 2400;
  }, { passive: false });

  el.addEventListener('touchstart', function (e) {
    if (e.touches.length === 2) {
      pinchStart = Math.hypot(e.touches[0].clientX - e.touches[1].clientX, e.touches[0].clientY - e.touches[1].clientY);
      pinchDist = targetDist;
    }
  }, { passive: true });
  el.addEventListener('touchmove', function (e) {
    if (e.touches.length === 2 && pinchStart > 0) {
      var d = Math.hypot(e.touches[0].clientX - e.touches[1].clientX, e.touches[0].clientY - e.touches[1].clientY);
      userZoomed = true;
      targetDist = Math.min(Math.max(pinchDist * (pinchStart / Math.max(d, 1)), 16), 62);
      e.preventDefault();
    }
  }, { passive: false });

  var raycaster = new THREE.Raycaster();
  var pointerNDC = new THREE.Vector2();
  el.addEventListener('click', function (e) {
    pointerNDC.x = (e.clientX / window.innerWidth) * 2 - 1;
    pointerNDC.y = -(e.clientY / window.innerHeight) * 2 + 1;
    raycaster.setFromCamera(pointerNDC, camera);
    var p = new THREE.Vector3();
    raycaster.ray.at(raycaster.ray.direction.y > 0.15 ? 26 : 30, p);
    p.y = Math.min(Math.max(p.y, 0.5), H + 2);
    p.x = Math.min(Math.max(p.x, -9), 9);
    p.z = Math.min(Math.max(p.z, -9), 9);
    burst(p.x, p.y, p.z, isMobile ? 90 : 150, rand(0.06, 0.16));
    firework(e.clientX / window.innerWidth, e.clientY / window.innerHeight, 90, rand(30, 55));
    bloomPulse = 1.3;
  });

  function computeFit() {
    var a = window.innerWidth / window.innerHeight;
    if (a < 0.62) return { fov: 52, dist: 41, ty: H * 0.62 };
    if (a < 0.85) return { fov: 52, dist: 38, ty: H * 0.58 };
    if (a < 1.30) return { fov: 48, dist: 38, ty: H * 0.52 };
    return { fov: 45, dist: 39, ty: H * 0.48 };
  }

  /* =====================================================================
     手势
     ===================================================================== */
  var hands = {
    on: false, ready: false, loading: false,
    landmarker: null, opts: null, video: $('cam'), stream: null,
    last: 0, gestures: [],
    state: 'idle',
    label: '—',
    palm: { x: 0.5, y: 0.5 },
    smooth: { x: 0.5, y: 0.5, pinch: 0, fist: 0 },
    lastT: 0,
    /* 稳定性状态机：连续帧确认 + 滞回 + 漏检宽限，消除"接触不良"式抖动 */
    stable: 'none', pending: 'none', pendingN: 0,
    lastSeen: 0, lastFrame: -1,
    uiName: '', uiActive: null
  };
  var GESTURE_CONFIRM = 2;   // 新手势需连续 2 帧确认（约 80ms）
  var GESTURE_HOLD_MS = 420; // 短暂漏检时保持上一手势与手掌位置
  var handCanvas = $('handCanvas');
  var handCtx = handCanvas.getContext('2d');

  var HAND_BONES = [
    [0, 1], [1, 2], [2, 3], [3, 4],
    [0, 5], [5, 6], [6, 7], [7, 8],
    [5, 9], [9, 10], [10, 11], [11, 12],
    [9, 13], [13, 14], [14, 15], [15, 16],
    [13, 17], [17, 18], [18, 19], [19, 20], [0, 17]
  ];

  function dist3(a, b) {
    var dx = a.x - b.x, dy = a.y - b.y, dz = (a.z || 0) - (b.z || 0);
    return Math.sqrt(dx * dx + dy * dy + dz * dz);
  }

  // 根据 21 个关键点判断手势；prev 用于滞回，避免临界角度帧间反复横跳
  function classify(lm, prev) {
    var wrist = lm[0], midMcp = lm[9];
    var size = Math.max(dist3(wrist, midMcp), 1e-4);
    var tips = [8, 12, 16, 20], pips = [6, 10, 14, 18];
    function extent(ratio) {
      var n = 0;
      for (var i = 0; i < 4; i++) {
        if (dist3(lm[tips[i]], wrist) > dist3(lm[pips[i]], wrist) * ratio) n++;
      }
      return n;
    }
    function nameOf(ext, pinchLimit) {
      // 先判握拳：握拳时拇指贴着食指，若先判捏合会误判
      if (ext === 0) return 'fist';
      if (dist3(lm[4], lm[8]) / size < pinchLimit) return 'pinch';
      if (ext === 2 && dist3(lm[8], wrist) > dist3(lm[12], wrist) * 0.92) return 'victory';
      if (ext >= 2) return 'open';
      if (ext === 1) return 'point';
      return 'none';
    }
    var pinch = dist3(lm[4], lm[8]) / size;
    var thumbOut = dist3(lm[4], lm[17]) > dist3(lm[3], lm[17]) * 1.05;
    // 保持旧手势用宽松阈值，进入新手势用严格阈值（滞回区间）
    var loose = nameOf(extent(0.96), 0.44);
    var name = (prev && prev !== 'none' && loose === prev)
      ? prev
      : nameOf(extent(1.10), 0.32);

    var palm = {
      x: 1 - (lm[9].x * 0.5 + lm[0].x * 0.5),
      y: lm[9].y * 0.6 + lm[0].y * 0.4
    };
    return { name: name, pinch: pinch, palm: palm, thumbOut: thumbOut };
  }

  function drawHand(lm) {
    var w = handCanvas.width, h = handCanvas.height;
    handCtx.save();
    handCtx.clearRect(0, 0, w, h);
    handCtx.translate(w, 0);
    handCtx.scale(-1, 1);
    handCtx.drawImage(hands.video, 0, 0, w, h);
    handCtx.restore();

    if (lm) {
      handCtx.save();
      handCtx.strokeStyle = 'rgba(255,214,150,.95)';
      handCtx.lineWidth = 3;
      handCtx.shadowColor = 'rgba(255,190,110,.9)';
      handCtx.shadowBlur = 8;
      handCtx.beginPath();
      for (var b = 0; b < HAND_BONES.length; b++) {
        var a = lm[HAND_BONES[b][0]], c = lm[HAND_BONES[b][1]];
        handCtx.moveTo((1 - a.x) * w, a.y * h);
        handCtx.lineTo((1 - c.x) * w, c.y * h);
      }
      handCtx.stroke();
      handCtx.restore();
    }
  }

  async function enableHands() {
    if (hands.loading || hands.ready) return;
    var btn = $('btnHand');
    if (location.protocol === 'file:') {
      toast('本地双击打开时浏览器禁止加载手势模型，<br>用部署后的网址（https）打开就能用手了。', 4200);
      return;
    }
    hands.loading = true;
    btn.disabled = true;
    btn.classList.add('on');
    if (window.__xmasUI) window.__xmasUI.setGesture(null, true);
    $('handState').textContent = '正在打开摄像头…';
    $('handDot').classList.remove('wait');

    try {
      hands.stream = await navigator.mediaDevices.getUserMedia({
        video: { width: { ideal: 640 }, height: { ideal: 480 }, facingMode: 'user' },
        audio: false
      });
      hands.video.srcObject = hands.stream;
      await hands.video.play();
      $('handState').textContent = '正在加载手势模型…';
      $('handDot').classList.add('wait');

      var mod = await import('/vendor/christmas-tree/mediapipe/vision_bundle.mjs');
      var vision = await mod.FilesetResolver.forVisionTasks('/vendor/christmas-tree/mediapipe/wasm');
      var opts = {
        baseOptions: { modelAssetPath: '/vendor/christmas-tree/mediapipe/models/hand_landmarker.task', delegate: 'GPU' },
        runningMode: 'VIDEO',
        numHands: 1,
        minHandDetectionConfidence: 0.3,
        minHandPresenceConfidence: 0.3,
        minTrackingConfidence: 0.3
      };
      try {
        hands.landmarker = await mod.HandLandmarker.createFromOptions(vision, opts);
      } catch (e) {
        opts.baseOptions.delegate = 'CPU';
        hands.landmarker = await mod.HandLandmarker.createFromOptions(vision, opts);
      }
      hands.opts = opts;
      hands.vision = vision;
      hands.HandLandmarker = mod.HandLandmarker;

      hands.stable = 'none'; hands.pending = 'none'; hands.pendingN = 0;
      hands.lastSeen = 0; hands.lastFrame = -1; hands.uiName = ''; hands.uiActive = null;
      hands.ready = true;
      hands.on = true;
      btn.classList.remove('on');
      btn.classList.add('on');
      $('handDot').classList.remove('wait');
      $('handState').textContent = '识别中';
      if (window.__xmasUI) window.__xmasUI.setGesture('none', true);
      $('hint').textContent = '挥手转树 · 捏合缩放 · 握拳炸开 · 比 ✌ 放烟花';
      toast('张开手掌转动这棵树 · 捏合缩放 · 握拳炸开', 3600);
    } catch (err) {
      console.warn('[hand]', err);
      if (window.__xmasUI) window.__xmasUI.setGesture(null, false);
      btn.disabled = false;
      btn.classList.remove('on');
      toast('手势没启动成功：' + (err && err.message ? err.message : '未知错误') + '<br>鼠标 / 触摸照常可用', 4200);
    } finally {
      hands.loading = false;
      btn.disabled = false;
    }
  }

  var detectErrs = 0;
  var GESTURE_NAMES = { open: '张掌', pinch: '捏合', fist: '握拳', victory: '✌', point: '指', none: '—' };

  function setGestureUI(name, active) {
    if (hands.uiName === name && hands.uiActive === active) return;
    hands.uiName = name; hands.uiActive = active;
    $('handGesture').textContent = GESTURE_NAMES[name] || '—';
    $('handState').textContent = name === 'no-hand' ? '把手放进来' : '识别中';
    if (window.__xmasUI) window.__xmasUI.setGesture(name, !!active);
  }

  async function fallbackCPU() {
    if (!hands.opts || hands.opts.baseOptions.delegate === 'CPU' || hands.degraded) return;
    hands.degraded = true;
    try {
      hands.opts.baseOptions.delegate = 'CPU';
      hands.landmarker = await hands.HandLandmarker.createFromOptions(hands.vision, hands.opts);
      toast('已切换稳定识别模式', 2600);
    } catch (e) {
      console.warn('[hand cpu]', e);
    }
  }

  function detectHands(now, forcedLm) {
    if (!hands.ready) return;
    var forced = arguments.length > 1;
    if (!forced && hands.video.readyState < 2) return;
    if (!forced && now - hands.last < 38) return;
    // 车机摄像头偶发重复喂同一帧，不重复推理；超过 220ms 则强制尝试，防画面停更卡死
    if (!forced && hands.lastFrame >= 0 && hands.video.currentTime === hands.lastFrame && now - hands.last < 220) return;
    hands.last = now;
    if (!forced) hands.lastFrame = hands.video.currentTime;
    var res;
    if (!forced) {
      try {
        res = hands.landmarker.detectForVideo(hands.video, now);
        detectErrs = 0;
      } catch (e) {
        detectErrs++;
        if (detectErrs === 6) { toast('手势识别连续出错，正在切换到稳定模式', 3200); fallbackCPU(); }
        return;
      }
    }

    var lm = forced ? forcedLm : (res && res.landmarks && res.landmarks[0]);
    if (!forced) drawHand(lm || null); // 离屏绘制，驱动车机浏览器解码摄像头画面（不显示）
    if (lm) {
      hands.lastSeen = now;
      var info = classify(lm, hands.stable);
      hands.palm.x = info.palm.x;
      hands.palm.y = info.palm.y;
      hands.pinchNow = info.pinch;
      hands.hasHand = true;
      // 连续帧确认：单次误判不立刻改变树的状态
      if (info.name === hands.pending) hands.pendingN++;
      else { hands.pending = info.name; hands.pendingN = 1; }
      if (hands.pendingN >= GESTURE_CONFIRM && hands.stable !== hands.pending) {
        hands.stable = hands.pending;
      }
      hands.label = hands.stable;
      handState.gesture = hands.stable;
      setGestureUI(hands.stable, true);
    } else {
      // 短暂漏检：保持上一个稳定手势与手掌位置，不让树一卡一卡地回弹/炸开
      if (hands.hasHand && now - hands.lastSeen < GESTURE_HOLD_MS) {
        hands.pending = 'none'; hands.pendingN = 0;
        setGestureUI(hands.stable, true);
        return;
      }
      hands.hasHand = false;
      hands.stable = 'none'; hands.pending = 'none'; hands.pendingN = 0;
      hands.label = 'none';
      handState.gesture = 'none';
      setGestureUI('no-hand', true);
    }
  }

  /* =====================================================================
     照片
     ===================================================================== */
  var photos = [];
  var filePicker = $('filePicker');

  function polaroid(img) {
    var W = 420, Hc = 500;
    var cv = document.createElement('canvas');
    cv.width = W; cv.height = Hc;
    var ctx = cv.getContext('2d');
    ctx.fillStyle = '#fbf8f3';
    ctx.beginPath();
    var r = 14;
    ctx.moveTo(r, 0); ctx.arcTo(W, 0, W, Hc, r); ctx.arcTo(W, Hc, 0, Hc, r);
    ctx.arcTo(0, Hc, 0, 0, r); ctx.arcTo(0, 0, W, 0, r); ctx.closePath();
    ctx.fill();
    var pad = 22, top = 22, bottom = 78;
    var iw = W - pad * 2, ih = Hc - top - bottom;
    var s = Math.max(iw / img.width, ih / img.height);
    var dw = img.width * s, dh = img.height * s;
    ctx.save();
    ctx.beginPath(); ctx.rect(pad, top, iw, ih); ctx.clip();
    ctx.drawImage(img, pad + (iw - dw) / 2, top + (ih - dh) / 2, dw, dh);
    ctx.restore();
    ctx.fillStyle = 'rgba(60,70,86,.55)';
    ctx.font = '300 22px system-ui,sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('Merry Christmas', W / 2, Hc - 32);
    var tex = new THREE.CanvasTexture(cv);
    if ('encoding' in tex) tex.encoding = THREE.sRGBEncoding;
    tex.anisotropy = 4;
    return tex;
  }

  function addPhoto(img) {
    var tex = polaroid(img);
    var mat = new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false, opacity: 0 });
    var sp = new THREE.Sprite(mat);
    var y = rand(1.6, H * 0.9);
    var a = rand(0, TAU);
    var rr = coneRadius(y) * 1.06 + 0.55;
    sp.position.set(Math.cos(a) * rr, y, Math.sin(a) * rr);
    var sc = 1.5 + (y / H) * 0.5;
    sp.scale.set(sc, sc * (500 / 420), 1);
    sp.material.rotation = rand(-0.14, 0.14);
    treeGroup.add(sp);
    photos.push(sp);
  }

  filePicker.addEventListener('change', function () {
    var files = Array.prototype.slice.call(filePicker.files || []);
    if (!files.length) return;
    files = files.slice(0, Math.max(14 - photos.length, 0));
    if (!files.length) { toast('树上最多挂 14 张，先刷新再来'); return; }
    var done = 0;
    files.forEach(function (f) {
      var url = URL.createObjectURL(f);
      var img = new Image();
      img.onload = function () {
        addPhoto(img);
        URL.revokeObjectURL(url);
        if (++done === files.length) toast('挂上去了 · 转一圈看看');
      };
      img.onerror = function () { URL.revokeObjectURL(url); toast('这张图片读不出来'); };
      img.src = url;
    });
    filePicker.value = '';
  });

  $('btnPhotos').addEventListener('click', function () {
    var blurred = false;
    function onBlur() { blurred = true; }
    window.addEventListener('blur', onBlur, { once: true });
    filePicker.click();
    setTimeout(function () {
      window.removeEventListener('blur', onBlur);
      if (!blurred && !(filePicker.files && filePicker.files.length)) {
        toast('车机浏览器一般选不了照片 · 用手机或电脑打开可把照片挂到树上', 3600);
      }
    }, 900);
  });

  /* =====================================================================
     音乐
     ===================================================================== */
  var actx = null, master = null, musicOn = false, musicTimer = null, nextLoopAt = 0;
  var BEAT = 0.34;
  var E4 = 329.63, F4 = 349.23, G4 = 392.00, C4 = 261.63, D4 = 293.66;
  var MELODY = [
    [E4, 1], [E4, 1], [E4, 2], [E4, 1], [E4, 1], [E4, 2],
    [E4, 1], [G4, 1], [C4, 1.5], [D4, 0.5], [E4, 4],
    [F4, 1], [F4, 1], [F4, 1.5], [F4, 0.5],
    [F4, 1], [E4, 1], [E4, 1], [E4, 0.5], [E4, 0.5],
    [E4, 1], [D4, 1], [D4, 1], [E4, 1], [D4, 2], [G4, 2],
    [E4, 1], [E4, 1], [E4, 2], [E4, 1], [E4, 1], [E4, 2],
    [E4, 1], [G4, 1], [C4, 1.5], [D4, 0.5], [E4, 4],
    [F4, 1], [F4, 1], [F4, 1.5], [F4, 0.5],
    [F4, 1], [E4, 1], [E4, 1], [E4, 0.5], [E4, 0.5],
    [G4, 1], [G4, 1], [F4, 1], [D4, 1], [C4, 4]
  ];

  function ensureAudio() {
    if (actx) return actx;
    var AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return null;
    actx = new AC();
    master = actx.createGain();
    master.gain.value = 0;
    var delay = actx.createDelay();
    delay.delayTime.value = 0.19;
    var fb = actx.createGain(); fb.gain.value = 0.26;
    var wet = actx.createGain(); wet.gain.value = 0.3;
    master.connect(actx.destination);
    master.connect(delay);
    delay.connect(fb); fb.connect(delay);
    delay.connect(wet); wet.connect(actx.destination);
    return actx;
  }

  function bell(t, freq, dur) {
    var g = actx.createGain();
    g.connect(master);
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(0.20, t + 0.012);
    g.gain.exponentialRampToValueAtTime(0.0001, t + Math.max(dur, 0.32) * 1.5);
    [[1, 1], [2.01, 0.34], [3.02, 0.12], [4.98, 0.05]].forEach(function (p) {
      var o = actx.createOscillator(), og = actx.createGain();
      o.type = 'sine'; o.frequency.value = freq * p[0]; og.gain.value = p[1];
      o.connect(og); og.connect(g);
      o.start(t); o.stop(t + Math.max(dur, 0.32) * 1.6 + 0.05);
    });
  }

  function scheduleLoop(startAt) {
    var t = startAt;
    for (var i = 0; i < MELODY.length; i++) { bell(t, MELODY[i][0], MELODY[i][1] * BEAT * 0.9); t += MELODY[i][1] * BEAT; }
    return t + 0.6;
  }
  function pump() {
    if (!musicOn) return;
    var now = actx.currentTime;
    while (nextLoopAt < now + 1.2) nextLoopAt = scheduleLoop(nextLoopAt);
    musicTimer = setTimeout(pump, 400);
  }
  function musicToggle() {
    var btn = $('btnMusic');
    if (!ensureAudio()) { toast('这个浏览器不支持 Web Audio'); return; }
    if (actx.state === 'suspended') actx.resume();
    musicOn = !musicOn;
    if (musicOn) {
      nextLoopAt = actx.currentTime + 0.15;
      master.gain.cancelScheduledValues(actx.currentTime);
      master.gain.setTargetAtTime(0.55, actx.currentTime, 0.4);
      pump();
      btn.classList.add('on');
      btn.querySelector('.lbl').textContent = '静音';
    } else {
      master.gain.setTargetAtTime(0, actx.currentTime, 0.25);
      clearTimeout(musicTimer);
      btn.classList.remove('on');
      btn.querySelector('.lbl').textContent = '音乐';
    }
  }
  $('btnMusic').addEventListener('click', function () {
    musicToggle();
    if (window.__xmasUI) window.__xmasUI.toast(musicOn ? '♪ 铃儿响叮当 · 再点一次静音' : '已静音');
  });

  /* =====================================================================
     文案 / 名字 / 分享
     ===================================================================== */
  var qs = new URLSearchParams(location.search);
  var name = (qs.get('to') || qs.get('name') || '').trim().slice(0, 20);

  function renderName() {
    if (name) {
      $('sub').textContent = '亲爱的 ' + name + '，愿这棵树替我陪你过冬';
      document.title = name + ' · 3D 手势圣诞树｜龙兄知识库';
    } else {
      $('sub').textContent = '愿这棵树替我陪你过冬';
      document.title = '3D 手势圣诞树｜龙兄知识库 · 车机大屏可玩';
    }
  }
  renderName();

  $('btnName').addEventListener('click', function () {
    if (window.__xmasUI && window.__xmasUI.promptName) {
      window.__xmasUI.promptName(name, function (v) {
        name = v;
        renderName();
        toast(name ? '写给 ' + name + ' 的树' : '已清空名字');
      });
      return;
    }
    toast('界面还在加载，稍等一下再点');
  });

  $('btnShare').addEventListener('click', function () {
    var url = location.origin + location.pathname + (name ? '?to=' + encodeURIComponent(name) : '');
    if (location.protocol === 'file:') { toast('本地文件模式：先部署到网上才有链接'); return; }
    if (window.__xmasUI && window.__xmasUI.showShare) window.__xmasUI.showShare(url);
    else toast('链接：' + url, 5000);
  });

  $('btnFull').addEventListener('click', function () {
    if (window.__xmasUI && window.__xmasUI.toggleCssFullscreen) window.__xmasUI.toggleCssFullscreen();
    else if (document.documentElement.requestFullscreen) document.documentElement.requestFullscreen();
  });

  $('btnHand').addEventListener('click', enableHands);

  /* =====================================================================
     手势 → 场景
     ===================================================================== */
  var handState = { gesture: 'none', active: false, holdT: 0, lastGesture: 'none' };
  var explode = 0, explodeTarget = 0;
  var bloomPulse = 0;
  var gestureRot = 0;
  var lastFxAt = { fist: 0, victory: 0, open: 0 };

  function applyHand(dt) {
    var g = handState.gesture;
    var s = hands.smooth;

    // 平滑手掌位置
    s.x += (hands.palm.x - s.x) * Math.min(1, dt * 8);
    s.y += (hands.palm.y - s.y) * Math.min(1, dt * 8);

    var active = hands.ready && hands.hasHand && g !== 'none';

    if (active && (g === 'open' || g === 'point' || g === 'victory')) {
      // 手掌左右 → 树转动；上下 → 抬降机位
      theta += ((s.x - 0.5) * 3.4 - theta + gestureRot) * Math.min(1, dt * 4);
      phi += (0.13 + (0.5 - s.y) * 0.7 - phi) * Math.min(1, dt * 4);
      guestureActive = true;
    }

    if (active && g === 'pinch') {
      // 捏合程度 → 远近
      var k = Math.min(1, Math.max(0, (hands.pinchNow - 0.15) / 0.9));
      targetDist += ((16 + k * 34) - targetDist) * Math.min(1, dt * 4);
      userZoomed = true;
    }

    // 握拳 → 炸开
    explodeTarget = (active && g === 'fist') ? 1 : 0;
    explode += (explodeTarget - explode) * Math.min(1, dt * 3.4);

    // 手势切换钩子（带冷却，避免手势抖动时反复放烟花 / 反复切音乐）
    if (g !== handState.lastGesture) {
      var now = performance.now();
      if (handState.lastGesture === 'fist' && g !== 'fist' && now - lastFxAt.open > 1400) {
        lastFxAt.open = now;
        // 松拳 → 满天礼花
        var openPts = [[0.18, 0.26], [0.5, 0.17], [0.82, 0.27], [0.33, 0.42], [0.69, 0.40]];
        for (var i = 0; i < openPts.length; i++) {
          firework(openPts[i][0] + rand(-0.04, 0.04), openPts[i][1] + rand(-0.03, 0.03),
                   isMobile ? 85 : 130, rand(28, 56));
        }
        burst(0, H * 0.66, 0, isMobile ? 60 : 100, rand(0.08, 0.16));
        bloomPulse = 1.8;
      }
      if (g === 'victory' && handState.lastGesture !== 'victory' && now - lastFxAt.victory > 1800) {
        lastFxAt.victory = now;
        musicToggle();
        firework(rand(0.25, 0.42), rand(0.22, 0.38), isMobile ? 90 : 140, rand(18, 38));
        firework(rand(0.58, 0.78), rand(0.22, 0.38), isMobile ? 90 : 140, rand(130, 155));
        bloomPulse = 1.4;
      }
      if (g === 'fist' && now - lastFxAt.fist > 1400) {
        lastFxAt.fist = now;
        firework(rand(0.35, 0.65), rand(0.22, 0.40), isMobile ? 100 : 150, rand(36, 52));
        firework(rand(0.18, 0.34), rand(0.30, 0.48), isMobile ? 75 : 110, rand(20, 40));
        firework(rand(0.66, 0.82), rand(0.30, 0.48), isMobile ? 75 : 110, rand(130, 155));
        burst(rand(-2, 2), H * 0.62, 0, isMobile ? 60 : 100, rand(0.06, 0.16));
        bloomPulse = 1.6;
      }
      handState.lastGesture = g;
    }
    handState.gesture = g;
  }
  var guestureActive = false;

  /* =====================================================================
     主循环
     ===================================================================== */
  function onResize() {
    var w = window.innerWidth, h = window.innerHeight;
    camera.aspect = w / h;
    fit = computeFit();
    TARGET_Y = fit.ty;
    camera.fov = fit.fov;
    if (!userZoomed) { dist = targetDist = fit.dist; }
    camera.updateProjectionMatrix();
    renderer.setSize(w, h);
    DPR = Math.min(window.devicePixelRatio || 1, 2);
    renderer.setPixelRatio(DPR);
    resizeTargets(Math.floor(w * DPR), Math.floor(h * DPR));
    resizeFx();
    [matTree, matGarland, matOrn, matFloor, matSnow, matSpark].forEach(function (m) {
      m.uniforms.uPR.value = DPR;
    });
  }
  window.addEventListener('resize', onResize);
  onResize();

  var clock = new THREE.Clock();
  var tAcc = 0, running = true;

  document.addEventListener('visibilitychange', function () {
    running = !document.hidden;
    if (running) clock.getDelta();
  });

  function frameCamera(dt) {
    var now = performance.now();
    var handDriving = hands.ready && hands.hasHand && ['open', 'point', 'victory'].indexOf(hands.label) >= 0;
    if (!handDriving) {
      if (!dragging && now > idleAt && !reduceMotion) theta += dt * 0.055;
    }
    dist += (targetDist - dist) * Math.min(1, dt * 3.2);
    var cy = Math.sin(phi) * dist;
    var cr = Math.cos(phi) * dist;
    camera.position.set(Math.sin(theta) * cr, TARGET_Y + cy, Math.cos(theta) * cr);
    camera.lookAt(0, TARGET_Y, 0);
  }

  function animate() {
    requestAnimationFrame(animate);
    if (!running) return;
    var dt = Math.min(clock.getDelta(), 0.05);
    tAcc += dt;

    if (hands.ready) detectHands(performance.now());
    applyHand(dt);

    [matTree, matGarland, matOrn, matFloor, matSnow, matSpark].forEach(function (m) {
      m.uniforms.uTime.value = tAcc;
      m.uniforms.uExplode.value = explode;
    });
    // 树本身受握拳影响最明显
    matTree.uniforms.uExplode.value = explode;
    matGarland.uniforms.uExplode.value = explode;
    matOrn.uniforms.uExplode.value = explode;

    for (var i = 0; i < N_SNOW; i++) {
      var o = i * 3, d = snowData[i];
      var y = snowPos.array[o + 1] - d.vy * dt;
      if (y < -0.5) { y = 32; snowPos.array[o] = rand(-26, 26); snowPos.array[o + 2] = rand(-26, 26); }
      snowPos.array[o + 1] = y;
      snowPos.array[o] += Math.sin(tAcc * d.drift + d.ph) * dt * 0.35;
    }
    snowPos.needsUpdate = true;

    var pulse = 1 + Math.sin(tAcc * 1.7) * 0.06;
    star.scale.set(2.6 * pulse, 2.6 * pulse, 1);
    starHalo.scale.set(8.5 * pulse, 8.5 * pulse, 1);
    starHalo.material.opacity = 0.26 + Math.sin(tAcc * 1.7) * 0.06;
    star.material.opacity = 0.95 - explode * 0.5;
    starHalo.material.opacity *= (1 - explode * 0.6);
    treeGroup.rotation.y = Math.sin(tAcc * 0.12) * 0.04;

    updateSparks(dt);
    updateFx(dt);
    frameCamera(dt);

    for (var j = 0; j < photos.length; j++) {
      var m = photos[j].material;
      if (m.opacity < 1) m.opacity = Math.min(1, m.opacity + dt * 1.6);
    }

    // ---- 渲染：场景 → 泛光 → 合成 ----
    bloomPulse = Math.max(0, bloomPulse - dt * 1.8);

    renderer.setRenderTarget(rtScene);
    renderer.clear();
    renderer.render(scene, camera);

    fsQuad.material = matBright;
    matBright.uniforms.tDiffuse.value = rtScene.texture;
    renderer.setRenderTarget(rtBright);
    renderer.render(fsScene, fsCam);

    fsQuad.material = matBlur;
    matBlur.uniforms.tDiffuse.value = rtBright.texture;
    matBlur.uniforms.uDir.value.set(1 / rtBlurA.width, 0);
    renderer.setRenderTarget(rtBlurA);
    renderer.render(fsScene, fsCam);

    matBlur.uniforms.tDiffuse.value = rtBlurA.texture;
    matBlur.uniforms.uDir.value.set(0, 1 / rtBlurA.height);
    renderer.setRenderTarget(rtBlurB);
    renderer.render(fsScene, fsCam);

    matBlur.uniforms.tDiffuse.value = rtBlurB.texture;
    matBlur.uniforms.uDir.value.set(1.6 / rtBlurA.width, 0);
    renderer.setRenderTarget(rtBlurA);
    renderer.render(fsScene, fsCam);

    matBlur.uniforms.tDiffuse.value = rtBlurA.texture;
    matBlur.uniforms.uDir.value.set(0, 1.6 / rtBlurA.height);
    renderer.setRenderTarget(rtBlurB);
    renderer.render(fsScene, fsCam);

    fsQuad.material = matComp;
    matComp.uniforms.tScene.value = rtScene.texture;
    matComp.uniforms.tBloom.value = rtBlurB.texture;
    matComp.uniforms.uStrength.value = Math.min(1.95, 0.62 + bloomPulse * 0.75 + explode * 0.30);
    renderer.setRenderTarget(null);
    renderer.render(fsScene, fsCam);
  }

  try {
    renderer.render(scene, camera);
    document.body.classList.add('ready');
  } catch (e) {
    fail('渲染失败：' + (e && e.message ? e.message : e));
    return;
  }
  animate();

  setTimeout(function () {
    burst(0, H * 0.62, 0, isMobile ? 40 : 70, 0.12);
  }, 900);

  /* ---------------- 调试钩子（自动化测试用）---------------- */
  window.__tree = {
    simHand: function (gesture, x, y) {
      hands.ready = true;
      hands.hasHand = gesture !== 'none';
      hands.label = gesture;
      handState.gesture = gesture;
      hands.palm.x = x == null ? 0.5 : x;
      hands.palm.y = y == null ? 0.5 : y;
      hands.pinchNow = gesture === 'pinch' ? 0.2 : 1;
      handState.lastGesture = gesture;
      return gesture;
    },
    explode: function (v) { explode = v; explodeTarget = v; },
    fx: function (x, y, n, hue) { firework(x, y, n || 120, hue == null ? 42 : hue); bloomPulse = 1; },
    detect: function (lm, now) {
      detectHands(now || performance.now(), lm);
      return { gesture: hands.stable, ui: hands.uiName, hasHand: hands.hasHand, pendingN: hands.pendingN };
    },
    state: function () { return { explode: explode, gesture: handState.gesture, theta: theta, dist: dist }; },
    fxState: function () { return { parts: fxParts.length, rings: fxRings.length, flashes: fxFlashes.length }; }
  };
})();
