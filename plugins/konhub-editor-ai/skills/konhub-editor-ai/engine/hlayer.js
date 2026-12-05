/* ═══ hlayer.js — طبقة الموشن HTML + GSAP داخل محرّك المستخدم (V3) ═══
   مشهد HTML (من كتابتنا أو بلوك من مكتبة HyperFrames) يترسم فريم فريم كصور شفافة (12_html_layer.js ← <work>/hl/<id>/)
   وهني ننزّلها مكانها بالفريم: داخل لوحة الموشن (panel — نفس إحداثيات مشاهد الكانفس ونفس دخولها وخروجها)، أو الشاشة كاملة، أو صندوق.
   reel.json ← html: [{ id, s, e, box:'panel'|'full'|[x,y,w,h] }]   (الملف: <work>/html/<id>.html)
   الموشن بلور: الرسّام يطلّع لكل فريم نفس عدد اللقطات الفرعية حق mblur.js، وهني نختار اللقطة الأقرب لكل زمن فرعي. */
(function () {
  const R = window.REEL || {}, L = (R.html || []).map(h => Object.assign({ box: 'panel' }, h));
  window.HL_LIST = L;
  if (!L.length) return;
  const FPS = 30, PANEL = { x: 130, y: 265, w: 820, h: 355 };
  const mb = R.motionBlur === false ? null : Object.assign({ samples: 4, shutter: 180 }, (R.motionBlur && typeof R.motionBlur === 'object') ? R.motionBlur : {});
  const K = mb ? Math.max(1, Math.min(16, mb.samples | 0)) : 1, span = mb ? mb.shutter / 360 / FPS : 0;
  const subT = (i, k) => i / FPS + (K > 1 ? ((k + 0.5) / K - 0.5) * span : 0);
  const cache = {};                                   // id → {i, imgs:[]}
  const act = (h, t) => t >= h.s - 0.05 && t <= h.e + 0.05;
  const load = src => new Promise(r => { const im = new Image(); im.onload = () => r(im); im.onerror = () => r(null); im.src = src; });
  const pad = n => String(n).padStart(5, '0');
  /* يحمّل لقطات الفريم الأقرب لـt لكل مشهد شغّال — المحرّك يناديها قبل draw (04 · 08) */
  window.HL_preload = async function (t) {
    for (const h of L) {
      if (!act(h, t)) { delete cache[h.id]; continue; }
      const i = Math.round(t * FPS); if (cache[h.id] && cache[h.id].i === i) continue;
      const imgs = [];
      for (let k = 0; k < K; k++) imgs.push(await load('hl/' + h.id + '/' + pad(i) + '_' + k + '.webp'));
      if (imgs.every(x => !x)) { const c = await load('hl/' + h.id + '/' + pad(i) + '_c.webp'); if (c) imgs[0] = c; }
      cache[h.id] = { i, imgs };
      if (imgs.every(x => !x) && !window._HL_WARN) { window._HL_WARN = 1; console.error('⚠️ طبقة HTML «' + h.id + '» ما لها فريمات عند ' + t.toFixed(2) + ' — شغّل 12_html_layer.js'); }
    }
  };
  function pick(h, t) { const c = cache[h.id]; if (!c) return null; let best = null, bd = 1e9;
    c.imgs.forEach((im, k) => { if (!im) return; const d = Math.abs(subT(c.i, k) - t); if (d < bd) { bd = d; best = im; } }); return best; }
  function htmlLayer(t) {
    for (const h of L) {
      if (!act(h, t)) continue; const im = pick(h, t); if (!im) continue;
      if (h.box === 'panel') { if (typeof panelIn === 'function') panelIn(t, h.s, h.e, () => X.drawImage(im, PANEL.x, PANEL.y, PANEL.w, PANEL.h)); continue; }
      let b = h.box === 'full' ? [0, 0, 1080, 1920] : h.box;
      if (h.box === 'area') { const a = window.AREA_ ? window.AREA_(h.s + 0.1) : null; if (!a) continue;
        if (window.LAYOUT_ && window.LAYOUT_(h.s + 0.1) === 'card') { if (typeof panelIn === 'function') panelIn(t, h.s, h.e, () => X.drawImage(im, PANEL.x, PANEL.y, PANEL.w, PANEL.h)); continue; }
        b = [a.x, a.y, a.w, a.h]; }
      const a = h.fade === false ? 1 : Math.min(1, (t - h.s) / 0.12, (h.e - t) / 0.12);
      if (a <= 0) continue; X.save(); X.globalAlpha *= a; X.drawImage(im, b[0], b[1], b[2], b[3]); X.restore();
    }
  }
  if (typeof SCENE_LIST !== 'undefined') SCENE_LIST.push(['htmlLayer', htmlLayer]);
  window.HL_PANEL = PANEL;
})();
