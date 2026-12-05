/* ═══ mblur.js — موشن بلور حقيقي (V2.5) ═══
   الفكرة مأخوذة من motion-broll (Barty-Bart/motion-graphics · MIT): بدل فريم واحد عند t، نرسم عدة لقطات فرعية
   موزّعة على «غالق» 180° (نص زمن الفريم) ونأخذ متوسطها. الشي اللي يتحرك بسرعة ينسحب على مساره، والثابت يبقى حاد.
   يشتغل بس وقت نوافذ الموشن وانتقالاتها (الكلام العادي ما ينلمس ولا يبطّأ الرسم).
   الإعداد من reel.json ← motionBlur:
     (بدون)/true          ← 4 لقطات، غالق 180، بنوافذ الموشن فقط
     false                ← مقفّل
     {samples:6, shutter:270, where:'all', extra:[[s,e],...]}   ← أقوى · كل الفيديو · نوافذ إضافية (مثلاً زوم سريع)
   المحرّك (04_render_frames.js) يشغّله بالرسم والمعاينة فقط (window.MBLUR=true) — فحص المساحات الآمنة يبقى على فريم واحد حاد. */
(function () {
  const R = window.REEL || {};
  if (R.motionBlur === false) return;
  const cfg = Object.assign({ samples: 4, shutter: 180, where: 'motion', extra: [] },
    (R.motionBlur && typeof R.motionBlur === 'object') ? R.motionBlur : {});
  const N = Math.max(1, Math.min(16, cfg.samples | 0));
  if (N < 2) return;
  const FPS = 30, span = cfg.shutter / 360 / FPS;
  const cv = document.getElementById('cv'), X2 = cv.getContext('2d');
  const base = window.draw;
  let acc = null;
  const near = (t, w) => t >= w[0] - 0.05 && t <= w[1] + 0.55;          // + نص ثانية: انتقال الكرت بعد النافذة
  const active = t => cfg.where === 'all' || (window.MOT || []).some(w => near(t, w)) || (cfg.extra || []).some(w => near(t, w)) || (R.html || []).some(h => near(t, [h.s, h.e]));
  window.draw = function (t) {
    if (!window.MBLUR || !active(t)) return base(t);
    const w = cv.width, h = cv.height, n = w * h * 4;
    if (!acc || acc.length !== n) acc = new Uint16Array(n); else acc.fill(0);
    window.MB_T = t;      // V4: زمن نص الفريم — الأرقام اللي تعدّ تنقرا منه فتبقى حادة (بدون أرقام مزدوجة)
    for (let k = 0; k < N; k++) {
      const ts = Math.max(0, t + ((k + 0.5) / N - 0.5) * span);      // لقطات متمركزة حول t
      base(ts);
      const d = X2.getImageData(0, 0, w, h).data;
      for (let i = 0; i < n; i++) acc[i] += d[i];
    }
    const img = X2.createImageData(w, h), o = img.data;
    for (let i = 0; i < n; i++) o[i] = acc[i] / N;            // Uint8Clamped يقرّب لحاله
    X2.putImageData(img, 0, 0); window.MB_T = null;
  };
  window.MBLUR_CFG = { samples: N, shutter: cfg.shutter, where: cfg.where };
})();
