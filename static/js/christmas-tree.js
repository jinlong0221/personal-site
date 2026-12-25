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
     3D 烟花层：真实空间里的升空弹、球形爆裂、透视拖尾、爆心光晕
     （粒子与拖尾都在 3D 场景内，随相机转动产生视差，树可遮挡后方烟花）
     ===================================================================== */
  var fx = $('fx');
  if (fx) fx.style.display = 'none';
  var MAX_FW  = isMobile ? 1900 : 3200;
  var fwPos   = new Float32Array(MAX_FW * 3);
  var fwCol   = new Float32Array(MAX_FW * 3);
  var fwSize  = new Float32Array(MAX_FW);
  var fwAlpha = new Float32Array(MAX_FW);
  var fwVel   = new Float32Array(MAX_FW * 3);
  var fwLife  = new Float32Array(MAX_FW);
  var fwMax   = new Float32Array(MAX_FW);
  var fwKind  = new Uint8Array(MAX_FW);  // 1=升空弹 2=主爆裂 3=余烬 4=二次碎星
  var fwHue   = new Float32Array(MAX_FW);
  var fwDrag  = new Float32Array(MAX_FW);
  var fwSplit = new Uint8Array(MAX_FW);
  var fwTw    = new Float32Array(MAX_FW);
  var fwTy    = new Float32Array(MAX_FW);
  var fwCursor = 0;

  function dynAttr(arr, item) {
    var a = new THREE.BufferAttribute(arr, item);
    if (a.setUsage) a.setUsage(THREE.DynamicDrawUsage);
    return a;
  }

  var fwGeo = new THREE.BufferGeometry();
  fwGeo.setAttribute('position', dynAttr(fwPos, 3));
  fwGeo.setAttribute('aColor', dynAttr(fwCol, 3));
  fwGeo.setAttribute('aSize', dynAttr(fwSize, 1));
  fwGeo.setAttribute('aAlpha', dynAttr(fwAlpha, 1));
  var matFw = new THREE.ShaderMaterial({
    uniforms: { uPR: { value: DPR } },
    vertexShader: [
      'uniform float uPR;',
      'attribute float aSize; attribute float aAlpha; attribute vec3 aColor;',
      'varying vec3 vColor; varying float vA;',
      'void main(){',
      '  vec4 mv = modelViewMatrix * vec4(position, 1.0);',
      '  gl_Position = projectionMatrix * mv;',
      '  float ps = aSize * uPR * (340.0 / max(-mv.z, 0.001));',
      '  gl_PointSize = clamp(ps, 1.0, 48.0);',
      '  vColor = aColor; vA = aAlpha;',
      '}'
    ].join('\n'),
    fragmentShader: [
      'varying vec3 vColor; varying float vA;',
      'void main(){',
      '  vec2 uv = gl_PointCoord - 0.5;',
      '  float d = length(uv) * 2.0;',
      '  if (d > 1.0) discard;',
      '  float core = smoothstep(0.36, 0.0, d);',
      '  float halo = pow(smoothstep(1.0, 0.0, d), 2.2);',
      '  float a = (halo * 0.62 + core * 0.88) * vA;',
      '  gl_FragColor = vec4(vColor * (1.0 + core * 1.4), a);',
      '}'
    ].join('\n'),
    transparent: true, depthWrite: false, depthTest: true,
    blending: THREE.AdditiveBlending
  });
  var fwPoints = new THREE.Points(fwGeo, matFw);
  fwPoints.frustumCulled = false;
  scene.add(fwPoints);

  // 3D 拖尾光丝：近长远短，随视角变化
  var trailPos = new Float32Array(MAX_FW * 6);
  var trailCol = new Float32Array(MAX_FW * 6);
  var trailGeo = new THREE.BufferGeometry();
  trailGeo.setAttribute('position', dynAttr(trailPos, 3));
  trailGeo.setAttribute('color', dynAttr(trailCol, 3));
  var fwTrails = new THREE.LineSegments(trailGeo, new THREE.LineBasicMaterial({
    vertexColors: true, transparent: true, opacity: 0.9,
    blending: THREE.AdditiveBlending, depthWrite: false, depthTest: true
  }));
  fwTrails.frustumCulled = false;
  scene.add(fwTrails);

  // 爆心光晕（程序绘制的径向渐变，非图片素材）
  var glowCv = document.createElement('canvas');
  glowCv.width = glowCv.height = 64;
  var glowCtx = glowCv.getContext('2d');
  var glowGr = glowCtx.createRadialGradient(32, 32, 0, 32, 32, 32);
  glowGr.addColorStop(0, 'rgba(255,255,255,1)');
  glowGr.addColorStop(0.25, 'rgba(255,250,235,0.65)');
  glowGr.addColorStop(0.6, 'rgba(255,220,160,0.18)');
  glowGr.addColorStop(1, 'rgba(255,200,120,0)');
  glowCtx.fillStyle = glowGr;
  glowCtx.fillRect(0, 0, 64, 64);
  var glowTex = new THREE.CanvasTexture(glowCv);
  var FW_GLOW = 8, fwGlows = [];
  for (var gi = 0; gi < FW_GLOW; gi++) {
    var sp = new THREE.Sprite(new THREE.SpriteMaterial({
      map: glowTex, transparent: true, opacity: 0,
      blending: THREE.AdditiveBlending, depthWrite: false, depthTest: true
    }));
    sp.visible = false;
    scene.add(sp);
    fwGlows.push({ sprite: sp, life: 0, max: 1 });
  }
  var glowCursor = 0;

  // 立体冲击波：三个互相垂直的圆环在空间中扩张，不是贴在屏幕上的平面图
  var FW_RING = 8, fwRings = [];
  var ringPts = [];
  for (var rp = 0; rp < 48; rp++) {
    var ra0 = rp / 48 * TAU;
    ringPts.push(new THREE.Vector3(Math.cos(ra0), Math.sin(ra0), 0));
  }
  var ringGeo = new THREE.BufferGeometry().setFromPoints(ringPts);
  for (var ri = 0; ri < FW_RING; ri++) {
    var rm = new THREE.LineBasicMaterial({
      color: 0xffd9a0, transparent: true, opacity: 0,
      blending: THREE.AdditiveBlending, depthWrite: false, depthTest: true
    });
    var grp = new THREE.Group();
    var ringA = new THREE.LineLoop(ringGeo, rm);
    var ringB = new THREE.LineLoop(ringGeo, rm);
    var ringC = new THREE.LineLoop(ringGeo, rm);
    ringB.rotation.y = Math.PI / 2;
    ringC.rotation.x = Math.PI / 2;
    grp.add(ringA, ringB, ringC);
    grp.visible = false;
    scene.add(grp);
    fwRings.push({ group: grp, mat: rm, life: 0, max: 1 });
  }
  var ringCursor = 0;

  function resizeFx() {
    matFw.uniforms.uPR.value = DPR;
  }

  function fwAlloc() {
    var k = fwCursor % MAX_FW; fwCursor++;
    var o = k * 3;
    fwLife[k] = 0; fwAlpha[k] = 0; fwSplit[k] = 0;
    return { k: k, o: o };
  }

  function fwSet(k, o, x, y, z, vx, vy, vz, hue, size, life, kind, drag, split) {
    fwPos[o] = x; fwPos[o + 1] = y; fwPos[o + 2] = z;
    fwVel[o] = vx; fwVel[o + 1] = vy; fwVel[o + 2] = vz;
    fwHue[k] = hue; fwSize[k] = size; fwLife[k] = life; fwMax[k] = life;
    fwKind[k] = kind; fwDrag[k] = drag; fwSplit[k] = split ? 1 : 0;
    fwTw[k] = Math.random() * TAU;
    tmpColor.setHSL(((((hue % 360) + 360) % 360) / 360), 0.95, 0.68);
    fwCol[o] = tmpColor.r; fwCol[o + 1] = tmpColor.g; fwCol[o + 2] = tmpColor.b;
  }

  function fwClearTrail(t6) {
    for (var q = 0; q < 6; q++) trailCol[t6 + q] = 0;
  }

  // 在 3D 空间 (x,y,z) 炸开一朵球形礼花
  function explode3D(x, y, z, hue, power) {
    power = power || 1;
    var h = ((hue % 360) + 360) % 360;
    var g = fwGlows[glowCursor % FW_GLOW]; glowCursor++;
    g.sprite.position.set(x, y, z); g.sprite.visible = true; g.life = 1;
    g.max = (10.0 + Math.random() * 3.0) * power;
    g.sprite.material.color.setHSL(h / 360, 0.82, 0.72);
    var rg = fwRings[ringCursor % FW_RING]; ringCursor++;
    rg.group.position.set(x, y, z);
    rg.group.rotation.set(rand(0, 3), rand(0, 3), rand(0, 3));
    rg.group.visible = true; rg.life = 1; rg.max = (9.5 + Math.random() * 3.0) * power;
    rg.mat.color.setHSL(h / 360, 0.85, 0.72);

    var n = Math.round((isMobile ? 110 : 175) * power);
    for (var i = 0; i < n; i++) {
      var a = fwAlloc(), k = a.k, o = a.o;
      var th = Math.random() * TAU, zz = rand(-1, 1), rr = Math.sqrt(Math.max(0, 1 - zz * zz));
      var dx = rr * Math.cos(th), dy = rr * Math.sin(th), dz = zz;
      var tier = Math.random(), sp, life, size, drag, kind = 2, split = 0;
      if (tier < 0.68) {
        sp = (4.5 + Math.random() * 6.0) * power;
        life = rand(1.3, 2.1); size = rand(0.55, 1.15) * power;
        drag = rand(0.75, 1.05); split = Math.random() < 0.24;
      } else if (tier < 0.87) {
        sp = (1.5 + Math.random() * 3.5) * power;
        life = rand(1.0, 1.6); size = rand(0.8, 1.5) * power;
        drag = 1.2;
      } else {
        sp = (1.0 + Math.random() * 2.5) * power;
        life = rand(1.9, 2.9); size = rand(0.45, 0.95) * power;
        drag = 1.9; kind = 3;
      }
      var j = rand(0.82, 1.18); // 轻微不对称，避免完美球壳的塑料感
      fwSet(k, o, x + dx * 0.2, y + dy * 0.2, z + dz * 0.2,
        dx * sp * j, dy * sp * j + (kind === 3 ? 1.2 : 0.4), dz * sp * j,
        hue + rand(-20, 20), size, life, kind, drag, split);
    }
    bloomPulse = Math.max(bloomPulse, 1.25 * power);
  }

  // 升空弹：从地面附近沿 3D 轨迹飞到目标点再炸开
  function launchRocket(x, y, z, hue, power) {
    power = power || 1;
    var a = fwAlloc(), k = a.k, o = a.o;
    var x0 = x * 0.72 + rand(-1.5, 1.5), z0 = z * 0.72 + rand(-1.5, 1.5), y0 = 0.4;
    var T = rand(0.38, 0.56), g = 9.5;
    fwSet(k, o, x0, y0, z0,
      (x - x0) / T, (y - y0) / T + 0.5 * g * T, (z - z0) / T,
      hue, 1.15 * power, T, 1, 0.05, false);
    fwTy[k] = y;
  }

  function screenTo3D(nx, ny, depth) {
    var v = new THREE.Vector3(nx * 2 - 1, -(ny * 2 - 1), 0.5);
    v.unproject(camera);
    v.sub(camera.position).normalize();
    return camera.position.clone().add(v.multiplyScalar(depth));
  }

  // 兼容旧调用（点击画布 / 调试钩子）：屏幕比例 → 树周围的 3D 位置
  function firework(nx, ny, count, hue) {
    var p = screenTo3D(nx, ny, Math.max(18, dist + rand(-6, 6)));
    explode3D(p.x, p.y, p.z, hue, Math.min(1.25, Math.max(0.75, (count || 120) / 130)));
  }

  function updateFx(dt) {
    var any = false;
    for (var k = 0; k < MAX_FW; k++) {
      var o = k * 3, t6 = k * 6;
      if (fwLife[k] <= 0) { fwClearTrail(t6); continue; }
      any = true;
      var kind = fwKind[k];
      fwLife[k] -= dt;
      if (fwLife[k] <= 0) {
        if (kind === 1) explode3D(fwPos[o], fwPos[o + 1], fwPos[o + 2], fwHue[k], 1.05);
        fwAlpha[k] = 0; fwClearTrail(t6);
        continue;
      }
      if (kind === 1 && fwPos[o + 1] >= fwTy[k]) {
        explode3D(fwPos[o], fwPos[o + 1], fwPos[o + 2], fwHue[k], 1.05);
        fwLife[k] = 0; fwAlpha[k] = 0; fwClearTrail(t6);
        continue;
      }
      var g = kind === 1 ? 9.5 : 7.8;
      var d = Math.max(0, 1 - fwDrag[k] * dt);
      fwVel[o] *= d;
      fwVel[o + 2] *= d;
      fwVel[o + 1] = fwVel[o + 1] * (1 - fwDrag[k] * 0.55 * dt) - g * dt;
      fwPos[o] += fwVel[o] * dt;
      fwPos[o + 1] += fwVel[o + 1] * dt;
      fwPos[o + 2] += fwVel[o + 2] * dt;

      var a = Math.max(fwLife[k], 0) / fwMax[k];
      // 二次裂变：主爆裂粒子中途炸出细碎星点
      if (fwSplit[k] && a < 0.5) {
        fwSplit[k] = 0;
        for (var c = 0; c < 3; c++) {
          var b = fwAlloc();
          if (b.k === k) continue;
          var bo = b.o, th = Math.random() * TAU, zz = rand(-1, 1), rr = Math.sqrt(Math.max(0, 1 - zz * zz));
          var cs = rand(2.0, 4.5);
          fwSet(b.k, bo, fwPos[o], fwPos[o + 1], fwPos[o + 2],
            fwVel[o] * 0.3 + rr * Math.cos(th) * cs,
            fwVel[o + 1] * 0.3 + rr * Math.sin(th) * cs,
            fwVel[o + 2] * 0.3 + zz * cs,
            fwHue[k] + rand(-15, 15), fwSize[k] * 0.55, rand(0.45, 0.85), 4, 1.4, false);
        }
      }
      var tw = (a < 0.42 && Math.sin(tAcc * 34 + fwTw[k]) < -0.1) ? 0.38 : 1;
      tmpColor.setHSL(((((fwHue[k] - (1 - a) * 18) % 360) + 360) % 360) / 360, 0.92, 0.52 + a * 0.40);
      fwCol[o] = tmpColor.r; fwCol[o + 1] = tmpColor.g; fwCol[o + 2] = tmpColor.b;
      fwAlpha[k] = (kind === 1 ? 1 : Math.min(1, a * 1.5)) * tw;

      var tailScale = kind === 1 ? 0.11 : 0.065;
      trailPos[t6]     = fwPos[o]     - fwVel[o]     * tailScale;
      trailPos[t6 + 1] = fwPos[o + 1] - fwVel[o + 1] * tailScale;
      trailPos[t6 + 2] = fwPos[o + 2] - fwVel[o + 2] * tailScale;
      trailPos[t6 + 3] = fwPos[o];
      trailPos[t6 + 4] = fwPos[o + 1];
      trailPos[t6 + 5] = fwPos[o + 2];
      var hb = fwAlpha[k] * 1.5, ht = fwAlpha[k] * 0.06;
      trailCol[t6]     = fwCol[o] * ht;
      trailCol[t6 + 1] = fwCol[o + 1] * ht;
      trailCol[t6 + 2] = fwCol[o + 2] * ht;
      trailCol[t6 + 3] = fwCol[o] * hb;
      trailCol[t6 + 4] = fwCol[o + 1] * hb;
      trailCol[t6 + 5] = fwCol[o + 2] * hb;
    }
    if (any) {
      fwGeo.attributes.position.needsUpdate = true;
      fwGeo.attributes.aSize.needsUpdate = true;
      trailGeo.attributes.position.needsUpdate = true;
    }
    fwGeo.attributes.aColor.needsUpdate = true;
    fwGeo.attributes.aAlpha.needsUpdate = true;
    trailGeo.attributes.color.needsUpdate = true;

    for (var g2 = 0; g2 < FW_GLOW; g2++) {
      var gl = fwGlows[g2];
      if (gl.life <= 0) continue;
      gl.life -= dt * 3.6;
      if (gl.life <= 0) { gl.sprite.visible = false; gl.life = 0; continue; }
      var ga = gl.life, sc = gl.max * (1.45 - ga * 0.55);
      gl.sprite.scale.set(sc, sc, 1);
      gl.sprite.material.opacity = ga * 0.95;
    }
    for (var r2 = 0; r2 < FW_RING; r2++) {
      var rg2 = fwRings[r2];
      if (rg2.life <= 0) continue;
      rg2.life -= dt * 2.4;
      if (rg2.life <= 0) { rg2.group.visible = false; rg2.life = 0; continue; }
      var rlife = rg2.life;
      rg2.group.scale.setScalar(rg2.max * (1.25 - rlife * 0.95));
      rg2.group.rotation.y += dt * 0.7;
      rg2.mat.opacity = rlife * 0.55;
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
    explode3D(p.x, p.y, p.z, rand(30, 55), 0.85);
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
    stable: 'none', pending: 'none', pendingSince: 0,
    lastSeen: 0, lastFrame: -1, lastDetectAt: 0,
    stableSince: 0, validSince: 0, quality: 0, inZone: false,
    /* 主驾锁定：起手举一次手记住位置与大小，之后只认这只手，其他人伸手不接管 */
    owner: { locked: false, lockFrames: 0, side: '', anchorX: 0.5, anchorY: 0.5,
             anchorSize: 0.28, seenOther: false },
    /* 后台线程识别：mode = 'worker'（默认优先）或 'main'（不支持时自动退回） */
    mode: 'main', worker: null, busy: false, workerReady: false, sim: false,
    uiName: '', uiActive: null, uiHint: ''
  };
  var GESTURE_CONFIRM_MS = 40;    // 按时间确认，不靠帧数（慢帧不拖成半秒）
  var GESTURE_TRIGGER_HOLD = 100; // 炸开/音乐等瞬时动作需稳住 100ms 才算数
  var GESTURE_HOLD_MS = 360;      // 短暂漏检时保持上一手势与手掌位置
  /* 相对增量控制：以手势开始时的手位置/捏合度为锚点，手移动多少就转多少、停手就停 */
  var ctrl = { rotActive: false, rotAnchorX: 0, rotAnchorY: 0, rotBaseTheta: 0, rotBasePhi: 0,
               zoomActive: false, zoomAnchor: 0, zoomBaseDist: 0 };
  var firedGesture = '';       // 已触发过瞬时动作的手势，防止保持期间反复触发
  var fistWasHeld = false;     // 握拳已稳住触发过，等松拳稳住后放礼花
  var handIdleAt = 0;          // 手离开后延迟恢复自动旋转
  // 320×240 抓帧画布：后台识别时每 ~55ms 抓一帧传给 worker，顺带驱动车机持续解码；不画骨骼、不发光
  var keepCv = document.createElement('canvas');
  keepCv.width = 320; keepCv.height = 240;
  var keepCtx = keepCv.getContext('2d', { willReadFrequently: false });
  var lastKeep = 0;
  function keepVideoAlive(now) {
    if (now - lastKeep < 220) return;
    lastKeep = now;
    try { keepCtx.drawImage(hands.video, 0, 0, 320, 240); } catch (e) {}
  }

  // 21 个关键点按时间常数低通：静止消抖、快移几乎零滞后，且不受识别帧率影响
  var lmSmooth = null, lmPrev = null;
  function smoothLandmarks(lm, dtMs) {
    if (!lm) { lmSmooth = null; lmPrev = null; return null; }
    if (!lmSmooth || lmSmooth.length !== lm.length) {
      lmSmooth = lm.map(function (p) { return { x: p.x, y: p.y, z: p.z || 0 }; });
      lmPrev = lmSmooth.map(function (p) { return { x: p.x, y: p.y, z: p.z || 0 }; });
      return lmSmooth;
    }
    var move = 0;
    for (var j = 0; j < lm.length; j++) {
      var d = Math.abs(lm[j].x - lmPrev[j].x) + Math.abs(lm[j].y - lmPrev[j].y);
      if (d > move) move = d;
    }
    var speed = move / Math.max(dtMs, 16) * 1000;
    var tau = Math.max(18, 85 - speed * 70); // 静止 ≈85ms，快移 ≈18ms
    var alpha = 1 - Math.exp(-Math.max(dtMs, 16) / tau);
    for (var i = 0; i < lm.length; i++) {
      var s = lmSmooth[i], p = lm[i];
      s.x += (p.x - s.x) * alpha;
      s.y += (p.y - s.y) * alpha;
      s.z += ((p.z || 0) - s.z) * alpha;
    }
    lmPrev = lm.map(function (p) { return { x: p.x, y: p.y, z: p.z || 0 }; });
    return lmSmooth;
  }

  function dist3(a, b) {
    var dx = a.x - b.x, dy = a.y - b.y, dz = (a.z || 0) - (b.z || 0);
    return Math.sqrt(dx * dx + dy * dy + dz * dz);
  }

  // 关节伸直度：mcp→pip 与 pip→tip 同向为 +1（伸直），回勾为负（弯曲）
  function straightCos(a, b, c) {
    var ux = b.x - a.x, uy = b.y - a.y, uz = (b.z || 0) - (a.z || 0);
    var vx = c.x - b.x, vy = c.y - b.y, vz = (c.z || 0) - (b.z || 0);
    var d = Math.sqrt(ux * ux + uy * uy + uz * uz) * Math.sqrt(vx * vx + vy * vy + vz * vz);
    return d > 1e-8 ? (ux * vx + uy * vy + uz * vz) / d : 1;
  }

  // 根据 21 个关键点判断手势；prev 用于滞回，避免临界角度帧间反复横跳
  function classify(lm, prev) {
    var wrist = lm[0], midMcp = lm[9];
    var size = Math.max(dist3(wrist, midMcp), 1e-4);
    var tips = [8, 12, 16, 20], pips = [6, 10, 14, 18], mcps = [5, 9, 13, 17];
    function extent(cosMin, ratio) {
      var n = 0;
      for (var i = 0; i < 4; i++) {
        // 关节弯曲角为主判据（对倾斜/透视不敏感），指尖距离只做轻微辅助
        if (straightCos(lm[mcps[i]], lm[pips[i]], lm[tips[i]]) > cosMin &&
            dist3(lm[tips[i]], wrist) > dist3(lm[pips[i]], wrist) * ratio) n++;
      }
      return n;
    }
    function nameOf(ext, pinchLimit) {
      var pinchD = dist3(lm[4], lm[8]) / size;
      // 捏合优先于握拳：只要食指还伸着且拇指贴住食指尖，就是捏合而不是拳
      if (pinchD < pinchLimit && (ext >= 1 || straightCos(lm[5], lm[6], lm[8]) > 0.2)) return 'pinch';
      if (ext === 0) return 'fist';
      // 比耶额外要求食指与中指确实张开，避免并指双伸被误判
      if (ext === 2 && dist3(lm[8], wrist) > dist3(lm[12], wrist) * 0.92 &&
          dist3(lm[8], lm[12]) > size * 0.28) return 'victory';
      if (ext >= 2) return 'open';
      if (ext === 1) return 'point';
      return 'none';
    }
    var pinch = dist3(lm[4], lm[8]) / size;
    var thumbOut = dist3(lm[4], lm[17]) > dist3(lm[3], lm[17]) * 1.05;
    // 保持旧手势用宽松阈值，进入新手势用严格阈值（滞回区间）
    var loose = nameOf(extent(-0.05, 0.90), 0.44);
    var name = (prev && prev !== 'none' && loose === prev)
      ? prev
      : nameOf(extent(0.30, 0.98), 0.32);

    var palm = {
      x: 1 - (lm[9].x * 0.5 + lm[0].x * 0.5),
      y: lm[9].y * 0.6 + lm[0].y * 0.4
    };
    // 手掌正对程度（侧对时掌宽/掌长比明显变小）+ 距离与位置有效性
    var facing = Math.min(1, dist3(lm[5], lm[17]) / Math.max(size * 1.35, 1e-4));
    var inZone = palm.x > 0.06 && palm.x < 0.94 && palm.y > 0.06 && palm.y < 0.94;
    var sizeOk = size >= 0.055;
    var quality = Math.min(1, Math.max(0, (size - 0.03) / 0.08)) * (0.55 + 0.45 * facing);
    return { name: name, pinch: pinch, palm: palm, thumbOut: thumbOut,
             facing: facing, inZone: inZone, sizeOk: sizeOk, quality: quality };
  }

  // 从画面里同时检出的多只手中挑出主驾那只；未锁定时等主驾举一次手定位置
  function pickOwnerHand(list, now) {
    if (!list || !list.length) { hands.owner.seenOther = false; return null; }
    var o = hands.owner;
    var cands = [];
    for (var i = 0; i < list.length; i++) {
      var lm = list[i];
      if (!lm || lm.length < 21) continue;
      var info = classify(lm, null);
      cands.push({
        lm: lm, info: info, size: dist3(lm[0], lm[9]),
        usable: info.inZone && info.sizeOk && info.quality > 0.35
      });
    }
    if (!cands.length) { hands.owner.seenOther = false; return null; }

    if (!o.locked) {
      // 起手定主驾：取最清晰、最靠中间的手，连续 3 帧稳定才锁定，避免误锁到乘客
      cands.sort(function (a, b) {
        return (b.info.quality - Math.abs(b.info.palm.x - 0.5) * 0.25) -
               (a.info.quality - Math.abs(a.info.palm.x - 0.5) * 0.25);
      });
      var best = cands[0];
      if (!best.usable) { o.lockFrames = 0; o.seenOther = true; return null; }
      o.lockFrames++;
      if (o.lockFrames >= 3) {
        o.locked = true;
        o.side = best.info.palm.x < 0.5 ? 'left' : 'right';
        o.anchorX = best.info.palm.x;
        o.anchorY = best.info.palm.y;
        o.anchorSize = best.size;
        o.lockFrames = 0;
        o.seenOther = false;
        lmSmooth = null; lmPrev = null;
        toast('主驾已锁定 · 其他乘客的手不会响应', 2400);
      }
      return o.locked ? best.lm : null;
    }

    // 已锁定：只认位置与大小都贴近主驾的手，别人手靠得更近/更清楚也一律忽略
    var match = null, bestScore = -1;
    for (var j = 0; j < cands.length; j++) {
      var c = cands[j];
      if (!c.usable) continue;
      var ratio = c.size / Math.max(o.anchorSize, 1e-4);
      if (ratio < 0.55 || ratio > 1.75) continue;
      var dx = Math.abs(c.info.palm.x - o.anchorX);
      var dy = Math.abs(c.info.palm.y - o.anchorY);
      if (dx > 0.30 || dy > 0.45) continue;
      var sameSide = (c.info.palm.x < 0.5 ? 'left' : 'right') === o.side ? 0.25 : 0;
      var score = c.info.quality + sameSide - dx * 1.6 - Math.abs(Math.log(ratio)) * 0.5;
      if (score > bestScore) { bestScore = score; match = c; }
    }
    o.seenOther = !match;
    if (!match) return null;
    // 锚点缓慢跟随主驾手，允许自然挪动，但不会被别人手一点点带跑
    o.anchorX += (match.info.palm.x - o.anchorX) * 0.06;
    o.anchorY += (match.info.palm.y - o.anchorY) * 0.06;
    o.anchorSize += (match.size - o.anchorSize) * 0.06;
    return match.lm;
  }

  function resetOwner() {
    var o = hands.owner;
    o.locked = false; o.lockFrames = 0; o.side = '';
    o.anchorX = 0.5; o.anchorY = 0.5; o.anchorSize = 0.28; o.seenOther = false;
    hands.stable = 'none'; hands.pending = 'none'; hands.pendingSince = 0;
    hands.stableSince = 0; hands.validSince = 0; hands.quality = 0; hands.inZone = false;
    hands.hasHand = false; hands.lastSeen = 0;
    handState.gesture = 'none'; handState.lastGesture = 'none';
    lmSmooth = null; lmPrev = null;
    ctrl.rotActive = false; ctrl.zoomActive = false; firedGesture = ''; fistWasHeld = false;
  }

  function initWorker(timeoutMs) {
    return new Promise(function (resolve, reject) {
      var w, done = false, timer;
      // 必须用普通后台线程：MediaPipe 内部要用 importScripts 加载 wasm，模块线程禁用它
      function start(attempt) {
        try { w = new Worker('/js/christmas-tree-worker.js?v=20261224n'); }
        catch (e) { reject(e); return; }
        timer = setTimeout(function () {
          try { w.terminate(); } catch (e) {}
          if (attempt < 2) {
            console.warn('[hand worker] 启动超时，自动重试');
            start(attempt + 1);
          } else {
            done = true;
            reject(new Error('worker timeout'));
          }
        }, timeoutMs);
        function fail(err) {
          if (done) return;
          done = true; clearTimeout(timer);
          try { w.terminate(); } catch (e) {}
          reject(err instanceof Error ? err : new Error(String(err)));
        }
        w.onmessage = function (e) {
          var d = e.data || {};
          if (d.type === 'boot' || d.type === 'progress') {
            (window.__workerTrace = window.__workerTrace || []).push(d.step || d.type);
            return;
          }
          if (d.type === 'ready') {
            if (done) return;
            done = true; clearTimeout(timer);
            hands.worker = w; hands.mode = 'worker'; hands.workerReady = true;
            w.onmessage = onWorkerMessage;
            w.onerror = onWorkerError;
            resolve(true);
          } else if (d.type === 'error') {
            fail(new Error(d.message || 'worker init failed'));
          }
        };
        w.onerror = function (ev) {
          fail(new Error((ev && ev.message) || 'worker error'));
        };
        try { w.postMessage({ type: 'init' }); } catch (e) { fail(e); }
      }
      start(1);
    });
  }

  function onWorkerMessage(e) {
    var d = e.data || {};
    if (d.type === 'result') {
      hands.busy = false;
      if (hands.sim) return;
      var cost = d.cost || 0;
      detectCost = detectCost ? detectCost * 0.7 + cost * 0.3 : cost;
      // 均衡顺滑：目标约 15–20 次/秒，不堆帧、不让车机发热
      detectInterval = Math.max(50, Math.min(80, Math.round(Math.max(50, detectCost * 0.8 + 16))));
      processResult(d.t, d.landmarks, false);
    } else if (d.type === 'detect-error') {
      hands.busy = false;
      detectErrs++;
      if (detectErrs === 6) { toast('手势识别连续出错，正在切换到稳定模式', 3200); fallbackCPU(); }
    } else if (d.type === 'cpu-ready') {
      hands.degraded = true;
      toast('已切换稳定识别模式', 2600);
    }
  }

  function onWorkerError(ev) {
    console.warn('[hand worker]', ev && ev.message);
    hands.busy = false;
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
        video: { width: { ideal: 320 }, height: { ideal: 240 }, frameRate: { ideal: 24, max: 30 }, facingMode: 'user' },
        audio: false
      });
      hands.video.srcObject = hands.stream;
      await hands.video.play();
      $('handState').textContent = '正在加载手势模型…';
      $('handDot').classList.add('wait');

      // 优先在后台线程加载模型，识别不占主线程；不支持/超时则自动退回主线程
      try {
        // 首次加载 wasm+模型约 10MB，慢网可能 30–60 秒；单次卡住会自动重建一次
        await initWorker(45000);
      } catch (we) {
        console.warn('[hand worker fallback]', we && we.message ? we.message : we);
        hands.mode = 'main';
        var mod = await import('/vendor/christmas-tree/mediapipe/vision_bundle.mjs');
        var vision = await mod.FilesetResolver.forVisionTasks('/vendor/christmas-tree/mediapipe/wasm');
        var opts = {
          baseOptions: { modelAssetPath: '/vendor/christmas-tree/mediapipe/models/hand_landmarker.task', delegate: 'GPU' },
          runningMode: 'VIDEO',
          numHands: 3,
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
      }

      hands.stable = 'none'; hands.pending = 'none'; hands.pendingSince = 0;
      hands.lastSeen = 0; hands.lastFrame = -1; hands.lastDetectAt = 0;
      hands.uiName = ''; hands.uiActive = null; hands.uiHint = '';
      hands.sim = false;
      resetOwner();
      lmSmooth = null; lmPrev = null; detectCost = 0; detectInterval = 50;
      hands.ready = true;
      hands.on = true;
      btn.classList.remove('on');
      btn.classList.add('on');
      $('handDot').classList.remove('wait');
      $('handState').textContent = '主驾举手';
      if (window.__xmasUI) window.__xmasUI.setGesture('none', true, 'lock-owner');
      $('hint').textContent = '跟手转树 · 捏合收放缩放 · 握拳炸开 · 比 ✌ 放烟花';
      toast('请主驾举一次手，锁定后其他乘客的手不会响应', 4000);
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
  var GESTURE_HINTS = {
    open: '跟手转动中 · 左右移转树、上下抬降',
    pinch: '捏合缩放中 · 收拢推远、张开拉近',
    fist: '握拳 · 稳住一下就炸开',
    victory: '✌ 稳住一下 · 放烟花切音乐',
    point: '伸食指 · 跟手轻转',
    none: '看到手了 · 张开手掌',
    'no-hand': '没看到手 · 把手举到摄像头前',
    out: '手太远或太靠边 · 移到画面中间',
    low: '手掌正对屏幕 · 再靠近一点',
    confirm: '稳住手势 · 正在识别',
    'lock-owner': '主驾举一次手 · 锁定后只认你的手',
    'wait-owner': '等主驾出手 · 其他乘客的手不响应'
  };

  function setGestureUI(name, active, hintKey) {
    var key = hintKey || name;
    if (hands.uiName === name && hands.uiActive === active && hands.uiHint === key) return;
    hands.uiName = name; hands.uiActive = active; hands.uiHint = key;
    $('handGesture').textContent = GESTURE_NAMES[name] || '—';
    $('handState').textContent = key === 'no-hand' ? '把手放进来'
      : (key === 'lock-owner' ? '主驾举手' : (key === 'wait-owner' ? '等主驾' : '识别中'));
    if (window.__xmasUI) window.__xmasUI.setGesture(name, !!active, GESTURE_HINTS[key] || GESTURE_HINTS[name]);
  }

  async function fallbackCPU() {
    if (hands.degraded) return;
    hands.degraded = true;
    if (hands.mode === 'worker' && hands.worker) {
      try { hands.worker.postMessage({ type: 'cpu' }); } catch (e) { console.warn('[hand cpu]', e); }
      return;
    }
    if (!hands.opts || hands.opts.baseOptions.delegate === 'CPU') return;
    try {
      hands.opts.baseOptions.delegate = 'CPU';
      hands.landmarker = await hands.HandLandmarker.createFromOptions(hands.vision, hands.opts);
      toast('已切换稳定识别模式', 2600);
    } catch (e) {
      console.warn('[hand cpu]', e);
    }
  }

  var detectCost = 0, detectInterval = 50; // 后台推理耗时与节奏（均衡 15–20 次/秒）

  // 每帧只做轻量调度：后台线程跑推理，主线程不等待；不支持时退回主线程
  function scheduleDetect(now) {
    if (hands.sim || !hands.ready || hands.video.readyState < 2) return;
    if (now - hands.last < detectInterval) return;
    // 车机摄像头偶发重复喂同一帧，不重复推理；超过 260ms 则强制尝试，防画面停更卡死
    if (hands.lastFrame >= 0 && hands.video.currentTime === hands.lastFrame && now - hands.last < 260) return;
    hands.last = now;
    hands.lastFrame = hands.video.currentTime;
    keepVideoAlive(now);

    if (hands.mode === 'worker' && hands.workerReady) {
      if (hands.busy) return;
      hands.busy = true;
      createImageBitmap(keepCv).then(function (bmp) {
        if (!hands.workerReady) { bmp.close(); hands.busy = false; return; }
        hands.worker.postMessage({ type: 'detect', bitmap: bmp, t: performance.now() }, [bmp]);
      }).catch(function (e) {
        hands.busy = false;
        console.warn('[hand frame]', e && e.message);
      });
      return;
    }

    // 主线程兜底路径
    var t0 = performance.now();
    try {
      var res = hands.landmarker.detectForVideo(hands.video, now);
      detectErrs = 0;
      var cost = performance.now() - t0;
      detectCost = detectCost ? detectCost * 0.7 + cost * 0.3 : cost;
      detectInterval = Math.max(50, Math.min(80, Math.round(Math.max(50, detectCost * 0.8 + 16))));
      processResult(now, res && res.landmarks ? res.landmarks : [], false);
    } catch (e) {
      detectErrs++;
      if (detectErrs === 6) { toast('手势识别连续出错，正在切换到稳定模式', 3200); fallbackCPU(); }
    }
  }

  // 处理结果：单手注入（测试钩子）直接给；真实摄像头与多人注入走主驾挑选
  function processResult(now, landmarks, forced) {
    var isMulti = forced && Array.isArray(landmarks) && landmarks.length > 0 && Array.isArray(landmarks[0]);
    var raw = forced
      ? (isMulti ? pickOwnerHand(landmarks, now) : landmarks)
      : pickOwnerHand(landmarks, now);
    var dtMs = now - hands.lastDetectAt;
    hands.lastDetectAt = now;
    var lm = smoothLandmarks(raw, dtMs);
    if (lm) {
      hands.lastSeen = now;
      var info = classify(lm, hands.stable);
      hands.palm.x = info.palm.x;
      hands.palm.y = info.palm.y;
      hands.pinchNow = info.pinch;
      hands.quality = info.quality;
      hands.inZone = info.inZone && info.sizeOk;
      hands.hasHand = true;
      if (hands.inZone && info.quality > 0.35) {
        if (!hands.validSince) hands.validSince = now;
      } else {
        hands.validSince = 0;
      }
      // 按时间确认：快帧需约 2 帧防抖，慢帧一帧即认，不再被帧率拖慢
      if (info.name === hands.pending) {
        if (!hands.pendingSince) hands.pendingSince = now;
      } else {
        hands.pending = info.name; hands.pendingSince = now;
      }
      if (now - hands.pendingSince >= GESTURE_CONFIRM_MS && hands.stable !== hands.pending) {
        hands.stable = hands.pending;
        hands.stableSince = now;
      }
      hands.label = hands.stable;
      var usable = hands.inZone && info.quality > 0.35;
      handState.gesture = usable ? hands.stable : 'none';
      var hintKey = !hands.inZone ? 'out'
        : (info.quality <= 0.35 ? 'low'
        : (hands.pending !== hands.stable ? 'confirm' : hands.stable));
      setGestureUI(hands.stable, true, hintKey);
    } else {
      // 短暂漏检：保持上一个稳定手势与手掌位置，不让树一卡一卡地回弹/炸开
      if (hands.hasHand && now - hands.lastSeen < GESTURE_HOLD_MS) {
        hands.pending = 'none'; hands.pendingSince = 0;
        setGestureUI(hands.stable, true);
        return;
      }
      hands.hasHand = false;
      hands.stable = 'none'; hands.pending = 'none'; hands.pendingSince = 0;
      hands.stableSince = 0; hands.validSince = 0; hands.quality = 0; hands.inZone = false;
      hands.label = 'none';
      handState.gesture = 'none';
      // 主驾未定区时提示举手；已锁定但只看见别人手时提示等主驾，绝不让别人接管
      var waitKey = !hands.owner.locked ? 'lock-owner'
        : (hands.owner.seenOther ? 'wait-owner' : 'no-hand');
      setGestureUI('none', true, waitKey);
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

  $('btnHand').addEventListener('click', function () {
    if (hands.ready && hands.owner.locked) {
      resetOwner();
      $('handState').textContent = '主驾举手';
      if (window.__xmasUI) window.__xmasUI.setGesture('none', true, 'lock-owner');
      toast('请主驾再举一次手 · 重新锁定', 2600);
    } else enableHands();
  });

  /* =====================================================================
     手势 → 场景
     ===================================================================== */
  var handState = { gesture: 'none', active: false, holdT: 0, lastGesture: 'none' };
  var explode = 0, explodeTarget = 0;
  var bloomPulse = 0;
  var gestureRot = 0;
  var lastFxAt = { fist: 0, victory: 0, open: 0 };

  // 瞬时动作：必须稳住 200ms + 手在有效区才触发，晃一下/刚举手/靠边都不算
  function fireGesture(g, now) {
    if (g === 'fist-release' && now - lastFxAt.open > 1400) {
      lastFxAt.open = now;
      // 松拳 → 树周围不同深度炸开满天礼花，并有两发升空弹
      var openPts = [
        [-16, H * 1.14, -7], [0, H * 1.48, 3], [16, H * 1.10, -6],
        [-9, H * 0.92, 8], [9, H * 0.95, 8]
      ];
      for (var i = 0; i < openPts.length; i++) {
        var pt = openPts[i], hu = rand(28, 56);
        if (i === 1 || i === 4) launchRocket(pt[0], pt[1], pt[2], hu, 1.0);
        else explode3D(pt[0] + rand(-1, 1), pt[1] + rand(-1, 1), pt[2] + rand(-1, 1),
                       hu, isMobile ? 0.85 : 1.05);
      }
      burst(0, H * 0.66, 0, isMobile ? 60 : 100, rand(0.08, 0.16));
      bloomPulse = 1.8;
    }
    if (g === 'victory' && firedGesture !== 'victory' && now - lastFxAt.victory > 1800) {
      firedGesture = 'victory';
      lastFxAt.victory = now;
      musicToggle();
      explode3D(-11, H * 1.12, 4, rand(18, 38), isMobile ? 0.85 : 1.05);
      explode3D(11, H * 1.16, -4, rand(130, 155), isMobile ? 0.85 : 1.05);
      bloomPulse = 1.4;
    }
    if (g === 'fist' && firedGesture !== 'fist' && now - lastFxAt.fist > 1400) {
      firedGesture = 'fist';
      lastFxAt.fist = now;
      explode3D(rand(-2, 2), H * 1.28, rand(-2, 3), rand(36, 52), isMobile ? 0.9 : 1.15);
      explode3D(-14, H * 1.02, -6, rand(20, 40), isMobile ? 0.75 : 0.95);
      explode3D(14, H * 1.04, 5, rand(130, 155), isMobile ? 0.75 : 0.95);
      launchRocket(rand(-5, 5), H * 1.40, rand(-6, 2), rand(40, 55), 1.0);
      burst(rand(-2, 2), H * 0.62, 0, isMobile ? 60 : 100, rand(0.06, 0.16));
      bloomPulse = 1.6;
    }
  }

  function applyHand(dt) {
    var g = handState.gesture;
    // 连续动作（转树/缩放）用即时识别结果，零等待跟手；瞬时动作（炸开/音乐）仍用稳定结果
    var gLive = hands.pending || 'none';
    var s = hands.smooth;
    var now = performance.now();
    var valid = hands.ready && hands.hasHand && hands.inZone && hands.quality > 0.35;
    var rotGesture = valid && (gLive === 'open' || gLive === 'point' || gLive === 'victory');
    var zoomGesture = valid && gLive === 'pinch';

    if (rotGesture) {
      // 起手对齐当前位置作为锚点：手不动树就不动，手移多少树转多少（只保留一层关键点平滑）
      s.x = hands.palm.x; s.y = hands.palm.y;
      if (!ctrl.rotActive) {
        ctrl.rotActive = true;
        ctrl.rotAnchorX = s.x; ctrl.rotAnchorY = s.y;
        ctrl.rotBaseTheta = theta; ctrl.rotBasePhi = phi;
      }
      var dx = s.x - ctrl.rotAnchorX, dy = s.y - ctrl.rotAnchorY;
      var dz = Math.abs(dx) < 0.008 ? 0 : dx - (dx > 0 ? 0.008 : -0.008); // 极小死区，消抖交给关键点平滑
      var wantTheta = ctrl.rotBaseTheta + dz * 5.2;
      var wantPhi = Math.max(-0.22, Math.min(0.52, ctrl.rotBasePhi - dy * 0.85));
      var maxStep = 12 * dt; // 只挡极端瞬移，不拖慢正常手势
      var stepT = Math.max(-maxStep, Math.min(maxStep, (wantTheta - theta) * Math.min(1, dt * 28)));
      theta += stepT;
      phi += (wantPhi - phi) * Math.min(1, dt * 20);
      handIdleAt = now;
      guestureActive = true;
    } else {
      ctrl.rotActive = false;
      s.x = hands.palm.x; s.y = hands.palm.y;
    }

    if (zoomGesture) {
      // 以起手时的两指间距为基线，收拢→推远、张开→拉近，连续跟手
      if (!ctrl.zoomActive) {
        ctrl.zoomActive = true;
        ctrl.zoomAnchor = hands.pinchNow;
        ctrl.zoomBaseDist = targetDist;
      }
      var delta = hands.pinchNow - ctrl.zoomAnchor;
      targetDist = Math.max(16, Math.min(58, ctrl.zoomBaseDist - delta * 65));
      handIdleAt = now;
      userZoomed = true;
    } else {
      ctrl.zoomActive = false;
    }

    // 握拳 → 炸开
    explodeTarget = (valid && g === 'fist') ? 1 : 0;
    explode += (explodeTarget - explode) * Math.min(1, dt * 3.4);

    // 瞬时动作需要稳住 100ms + 手在有效区至少 50ms
    var held = valid && hands.stableSince > 0 && now - hands.stableSince >= GESTURE_TRIGGER_HOLD &&
               hands.validSince > 0 && now - hands.validSince >= 50;
    if (!hands.hasHand) { fistWasHeld = false; firedGesture = ''; }
    if (held) {
      if (g !== handState.lastGesture) {
        // 只有"稳稳握过拳"再稳稳换成新手势，才算松拳礼花（漏检回弹不算）
        if (fistWasHeld && g !== 'fist' && g !== 'none' && now - lastFxAt.fist < 2200) {
          fireGesture('fist-release', now);
          fistWasHeld = false;
        }
        if (g !== 'fist' && g !== 'victory') firedGesture = '';
        fireGesture(g, now);
        if (g === 'fist' && firedGesture === 'fist') fistWasHeld = true;
        handState.lastGesture = g;
      } else if (g === 'fist' && firedGesture !== 'fist') {
        // 起手时手势已经是 fist，保持够久后补触发
        fireGesture(g, now);
        fistWasHeld = true;
      } else if (g === 'victory' && firedGesture !== 'victory') {
        fireGesture(g, now);
      }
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
    var handDriving = (hands.ready && hands.hasHand && hands.inZone &&
        ['open', 'point', 'victory'].indexOf(hands.stable) >= 0) || now - handIdleAt < 1200;
    if (!handDriving) {
      if (!dragging && now > idleAt && !reduceMotion) theta += dt * 0.055;
    }
    dist += (targetDist - dist) * Math.min(1, dt * (ctrl.zoomActive ? 16 : 5));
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

    if (hands.ready) scheduleDetect(performance.now());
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
      hands.sim = true;
      var px = x == null ? 0.5 : x;
      hands.owner.locked = gesture !== 'none';
      hands.owner.side = px < 0.5 ? 'left' : 'right';
      hands.owner.anchorX = px; hands.owner.anchorY = 0.5; hands.owner.anchorSize = 0.28;
      hands.owner.seenOther = false;
      hands.ready = true;
      hands.hasHand = gesture !== 'none';
      hands.inZone = gesture !== 'none';
      hands.quality = gesture !== 'none' ? 0.9 : 0;
      hands.label = gesture;
      hands.stable = gesture;
      hands.pending = gesture; hands.pendingSince = performance.now() - 500;
      handState.gesture = gesture;
      lmSmooth = null; lmPrev = null; hands.lastDetectAt = 0;
      hands.palm.x = x == null ? 0.5 : x;
      hands.palm.y = y == null ? 0.5 : y;
      hands.pinchNow = gesture === 'pinch' ? 0.2 : 1;
      hands.validSince = performance.now() - 500;
      hands.stableSince = performance.now() - 500;
      if (gesture === 'none') {
        firedGesture = ''; fistWasHeld = false;
        ctrl.rotActive = false; ctrl.zoomActive = false;
      }
      handState.lastGesture = gesture;
      return gesture;
    },
    explode: function (v) { explode = v; explodeTarget = v; },
    fx: function (x, y, n, hue) { firework(x, y, n || 120, hue == null ? 42 : hue); bloomPulse = 1; },
    detect: function (lm, now) {
      hands.sim = true;
      processResult(now || performance.now(), lm, true);
      return { gesture: hands.stable, pending: hands.pending, ui: hands.uiName, hasHand: hands.hasHand,
               quality: hands.quality, inZone: hands.inZone,
               validSince: hands.validSince, stableSince: hands.stableSince,
               owner: { locked: hands.owner.locked, seenOther: hands.owner.seenOther,
                        anchorX: hands.owner.anchorX, side: hands.owner.side },
               palm: { x: hands.palm.x, y: hands.palm.y },
               rot: { active: ctrl.rotActive, anchorX: ctrl.rotAnchorX, baseTheta: ctrl.rotBaseTheta },
               detectInterval: detectInterval, detectCost: detectCost };
    },
    resetOwner: resetOwner,
    perf: function () {
      return new Promise(function (resolve) {
        var gaps = [], last = 0;
        function tick(t) {
          if (last) gaps.push(t - last);
          last = t;
          if (gaps.length < 30) requestAnimationFrame(tick);
          else {
            gaps.sort(function (a, b) { return a - b; });
            resolve({
              mode: hands.mode, workerReady: hands.workerReady, busy: hands.busy,
              detectCost: Math.round(detectCost), detectInterval: detectInterval,
              medianFrameMs: +gaps[Math.floor(gaps.length / 2)].toFixed(1),
              p95FrameMs: +gaps[Math.floor(gaps.length * 0.95)].toFixed(1)
            });
          }
        }
        requestAnimationFrame(tick);
      });
    },
    state: function () { return { explode: explode, gesture: handState.gesture, theta: theta, dist: dist,
                                  lastFx: { fist: lastFxAt.fist, open: lastFxAt.open, victory: lastFxAt.victory } }; },
    fxState: function () {
      var live = 0, glow = 0, ring = 0;
      for (var k = 0; k < MAX_FW; k++) if (fwLife[k] > 0) live++;
      for (var g = 0; g < FW_GLOW; g++) if (fwGlows[g].life > 0) glow++;
      for (var r = 0; r < FW_RING; r++) if (fwRings[r].life > 0) ring++;
      return { parts: live, glows: glow, rings: ring };
    },
    explode3D: function (x, y, z, hue, power) { explode3D(x, y, z, hue == null ? 42 : hue, power || 1); }
  };
})();
