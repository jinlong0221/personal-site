/* 圣诞树手势识别后台线程：把 MediaPipe 推理从主线程挪走，3D 画面不再被打断。
   仅接收 ImageBitmap 帧，回传 21 点坐标；不联网、不保存画面。 */
let landmarker = null, vision = null, HandLandmarker = null, opts = null;
self.postMessage({ type: 'boot' });

async function create(delegate) {
  const o = {
    baseOptions: {
      modelAssetPath: '/vendor/christmas-tree/mediapipe/models/hand_landmarker.task',
      delegate: delegate
    },
    runningMode: 'VIDEO',
    numHands: 3,
    minHandDetectionConfidence: 0.3,
    minHandPresenceConfidence: 0.3,
    minTrackingConfidence: 0.3
  };
  try {
    return { lm: await HandLandmarker.createFromOptions(vision, o), delegate: delegate };
  } catch (e) {
    if (delegate === 'GPU') {
      o.baseOptions.delegate = 'CPU';
      return { lm: await HandLandmarker.createFromOptions(vision, o), delegate: 'CPU' };
    }
    throw e;
  }
}

self.onmessage = async function (e) {
  const d = e.data || {};
  try {
    if (d.type === 'init') {
      self.postMessage({ type: 'progress', step: 'import' });
      const mod = await import('/vendor/christmas-tree/mediapipe/vision_bundle.mjs');
      self.postMessage({ type: 'progress', step: 'wasm' });
      vision = await mod.FilesetResolver.forVisionTasks('/vendor/christmas-tree/mediapipe/wasm');
      HandLandmarker = mod.HandLandmarker;
      self.postMessage({ type: 'progress', step: 'model' });
      // 后台线程固定用 CPU：避免与主线程 3D 的 WebGL 抢 GPU，车机/浏览器更稳；
      // 推理放后台，主线程始终满帧，识别频率由补间兜住
      const r = await create('CPU');
      landmarker = r.lm; opts = r.delegate;
      self.postMessage({ type: 'ready', delegate: r.delegate });
    } else if (d.type === 'detect') {
      if (!landmarker) {
        if (d.bitmap && d.bitmap.close) d.bitmap.close();
        return;
      }
      const t0 = performance.now();
      let res;
      try {
        res = landmarker.detectForVideo(d.bitmap, d.t);
      } finally {
        if (d.bitmap && d.bitmap.close) d.bitmap.close();
      }
      self.postMessage({
        type: 'result', t: d.t, cost: performance.now() - t0,
        landmarks: res && res.landmarks ? res.landmarks : []
      });
    } else if (d.type === 'cpu') {
      const r = await create('CPU');
      landmarker = r.lm;
      self.postMessage({ type: 'cpu-ready' });
    }
  } catch (err) {
    self.postMessage({
      type: d.type === 'detect' ? 'detect-error' : 'error',
      t: d.t, message: err && err.message ? err.message : String(err)
    });
  }
};
