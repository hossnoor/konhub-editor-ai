/* ═══ motion-kit.js — حزمة موشن قرافيكس بمستوى الشوريلز (v3.6 · 27 سبتمبر 2026) ═══
   طلب المستخدم بعد مشهد الإثبات: «نبي الحركة الديناميكية هذي… لما أتكلم بنص الشاشة، أو كرت صغير تحت، أو لما أختفي».
   كل مكوّن = دالة بالزمن MK.xxx(t, o) ترسم على X (كانفس المحرّك) داخل صندوق o.box={x,y,w,h} — فيركب على أي وضع:
     R_DOWN  → داخل panelIn (صندوق 130..950 × 278..458، يتكبّر 1.2 وحده)
     R_LOWER → صندوق كبير فوق الكرت الصغير: {x:60,y:170,w:960,h:1150}
     R_OFF   → الشاشة كلها: {x:60,y:170,w:960,h:1400}
   الوقت: o.s = بداية الدخول (ثبّتها على توقيت الكلمة: wordsOf(i)[j].s)، o.e = نهاية (اختياري — يطلع بتلاشي).
   التحميل بـcompose.html تحت سكربت المحرّك:  <script src="motion-kit.js"></script>
   الدليل الكامل والوصفات: references/motion-kit.md */
(function () {
  const G = typeof window !== 'undefined' ? window : globalThis;
  // أدوات المحرّك لو موجودة، وإلا بدائل (عشان الحزمة تشتغل بصفحة تجربة لحالها)
  const cl = (typeof window !== 'undefined' && typeof globalThis.cl === 'function') ? globalThis.cl : ((v, a, b) => Math.max(a, Math.min(b, v)));
  const lerp = G.lerp || ((a, b, k) => a + (b - a) * k);
  const pr = G.pr || ((t, a, b) => cl((t - a) / (b - a), 0, 1));
  const eo = k => 1 - Math.pow(1 - k, 3);
  const eExpo = k => k >= 1 ? 1 : 1 - Math.pow(2, -10 * k);
  const eBack = k => { const s = 1.7; k = k - 1; return k * k * ((s + 1) * k + s) + 1; };
  const spring = k => k >= 1 ? 1 : 1 - Math.exp(-6 * k) * Math.cos(12 * k);
  /* ⚠️ V2.5 إصلاح: المحرّك يعرّف X والألوان والخط بـconst/let (مو على window) — فكانت G.X فاضية وكل مشاهد MK.* تتخطّى بصمت
     («مشهد متخطّى … reading 'save'») والألوان ترجع لألوان افتراضية مو ألوان الفيديو. الحين نقرأها بالاسم وقت الرسم. */
  const C = () => (typeof X !== 'undefined' ? X : G.X);                    // كانفس المحرّك
  const col = n => ({ BG: () => typeof BG !== 'undefined' ? BG : (G.BG || '#0B0B0C'), INK: () => typeof INK !== 'undefined' ? INK : (G.INK || '#FFFFFF'),
    ACC: () => typeof ACC !== 'undefined' ? ACC : (G.ACC || '#D97757'), CLAY: () => typeof CLAY !== 'undefined' ? CLAY : (G.CLAY || '#BD5D3A'),
    MUT: () => typeof MUT !== 'undefined' ? MUT : (G.MUT || '#8A847A') })[n]();
  const font = (w, s) => w + ' ' + s + 'px ' + (typeof FONT !== 'undefined' ? FONT : (G.FONT || 'KonhubBase'));
  const rrp = (x, y, w, h, r) => { const X = C(); X.beginPath(); X.roundRect(x, y, w, h, Math.min(r, w / 2, h / 2)); };
  const fmt = n => Math.round(n).toLocaleString('en-US');
  const kfmt = v => v >= 1e6 ? (v / 1e6).toFixed(1) + 'M' : v >= 1000 ? (v / 1000).toFixed(1) + 'K' : String(Math.round(v));
  const out = (t, o) => o.e ? 1 - pr(t, o.e - 0.25, o.e) : 1;          // تلاشي الخروج
  const live = (t, o) => t >= o.s - 0.01 && (!o.e || t <= o.e);
  const shadow = (b, y, a) => { const X = C(); X.shadowColor = 'rgba(0,0,0,' + a + ')'; X.shadowBlur = b; X.shadowOffsetY = y; };
  const noShadow = () => { const X = C(); X.shadowColor = 'transparent'; X.shadowBlur = 0; X.shadowOffsetY = 0; };

  const MK = {};
  /* V4: الأرقام اللي تعدّ تاخذ قيمتها من زمن نص الفريم (MB_T من mblur.js) — الحركة حولها تتبلّر والرقم يبقى حاد */
  const tq = t => (G.MB_T != null ? G.MB_T : t); MK.tq = tq;
  MK.ease = { eo, eExpo, eBack, spring };

  /* 🔢 عدّاد بعجلات — كل خانة بعرض ثابت وتدوّر؛ يخبط بآخره (تكبير + ارتداد). o: {s, dur, val, cx, cy, size, color, prefix, suffix, slam} */
  MK.odometer = function (t, o) {
    if (!live(t, o)) return; const X = C(), dur = o.dur || 1.9, size = o.size || 160;
    const k = pr(tq(t), o.s, o.s + dur), v = (o.val || 0) * eExpo(k), speed = k > 0 && k < 1 ? 1 - k : 0;
    const sl = o.slam === false ? 0 : pr(t, o.s + dur, o.s + dur + 0.35), sc = sl > 0 && sl < 1 ? 1 + 0.12 * Math.sin(sl * Math.PI) * (1 - sl) : 1;
    X.save(); X.globalAlpha *= out(t, o); X.translate(o.cx, o.cy); X.scale(sc, sc);
    X.font = font(900, size); X.textBaseline = 'alphabetic'; X.direction = 'ltr'; X.textAlign = 'center';
    const dw = Math.max(...'0123456789'.split('').map(d => X.measureText(d).width)), cw = X.measureText(',').width * 0.9;
    const s = (o.prefix || '') + fmt(v) + (o.suffix || ''), chars = s.split('');
    let tw = 0; chars.forEach(ch => tw += /\d/.test(ch) ? dw : X.measureText(ch).width * (ch === ',' ? 0.9 : 1));
    let px = -tw / 2; const digits = fmt(v).replace(/,/g, '').length; let di = 0;
    X.fillStyle = o.color || col('INK');
    for (const ch of chars) {
      if (!/\d/.test(ch)) { const w = X.measureText(ch).width * (ch === ',' ? 0.9 : 1); X.fillText(ch, px + w / 2, 0); px += w; continue; }
      const place = digits - 1 - di; di++;
      const frac = (v / Math.pow(10, place)) % 1, d = parseInt(ch), roll = speed > 0.02 && place < 4 ? eo(frac) : 0;
      X.save(); X.beginPath(); X.rect(px, -size * 0.95, dw, size * 1.15); X.clip();
      const off = roll * size * 0.9; X.globalAlpha *= 1 - roll * 0.6; X.fillText(String(d), px + dw / 2, -off);
      if (roll > 0.01) { X.globalAlpha = roll; X.fillText(String((d + 1) % 10), px + dw / 2, size * 0.9 - off); }
      X.restore(); px += dw;
    }
    X.restore();
    if (o.slam !== false && o.burst !== false) MK.burst(t, { s: o.s + dur, cx: o.cx, cy: o.cy - size * 0.35, spread: size * 1.4 });
  };
  /* الرجّة لحظة الخبطة — استخدمها بطبقة: const [dx,dy]=MK.shake(t, sTime); X.translate(dx,dy) */
  MK.shake = function (t, s, amp) { const k = pr(t, s, s + 0.3); if (k <= 0 || k >= 1) return [0, 0]; const a = (amp || 12) * (1 - k); return [Math.sin(t * 90) * a, Math.cos(t * 77) * a]; };

  /* 💥 انفجار نقاط من نقطة — o: {s, cx, cy, spread, n, colors} */
  MK.burst = function (t, o) {
    const k = pr(t, o.s, o.s + 0.8); if (k <= 0 || k >= 1) return; const X = C(), n = o.n || 24, sp = o.spread || 220;
    X.save(); for (let q = 0; q < n; q++) { const an = q * 2.399, d = eo(k) * (sp * 0.6 + (q * 37) % (sp * 0.7));
      X.globalAlpha = 1 - k; X.fillStyle = (o.colors || [col('ACC'), col('ACC'), col('INK')])[q % 3];
      X.beginPath(); X.arc(o.cx + Math.cos(an) * d * 1.5, o.cy + Math.sin(an) * d * 0.8, 7 * (1 - k) + 2, 0, 7); X.fill(); }
    X.restore();
  };

  /* 🃏 بطاقة رقم تنبثق بزنبرك وتعدّ — o: {s, box, bg, ink, label, val, format:'k'|'comma', prefix, viz:'ring'|'bars'|'avatars'|'bubbles'|'spark'|null, vizVal, bubbles:[], i (ترتيب للدوران)} */
  MK.statCard = function (t, o) {
    if (!live(t, o)) return; const X = C(), b = o.box, k = pr(t, o.s, o.s + 0.7); if (k <= 0) return;
    const s = lerp(0.55, 1, spring(k)), rot = (1 - eo(k)) * ((o.i || 0) % 2 ? 4 : -4);
    const bg = o.bg || '#FFFFFF', ink = o.ink || col('INK'), acc = o.acc || col('ACC');
    X.save(); X.globalAlpha *= cl(k * 3, 0, 1) * out(t, o);
    X.translate(b.x + b.w / 2, b.y + b.h / 2); X.rotate(rot * Math.PI / 180); X.scale(s, s); X.translate(-b.w / 2, -b.h / 2);
    shadow(40, 14, 0.12); X.fillStyle = bg; rrp(0, 0, b.w, b.h, Math.min(34, b.h * 0.12)); X.fill(); noShadow();
    const kc = pr(tq(t), o.s + 0.25, o.s + 1.6), v = (o.val || 0) * eExpo(kc);
    const pad = Math.max(24, b.w * 0.08), lf = Math.max(22, b.h * 0.095), nf = Math.max(40, Math.min(b.h * 0.3, b.w * 0.2));
    X.direction = 'rtl'; X.textAlign = 'right'; X.textBaseline = 'alphabetic';
    X.fillStyle = o.labelColor || (bg === '#FFFFFF' ? col('MUT') : ink); X.globalAlpha *= 0.85; X.font = font(800, lf); X.fillText(o.label || '', b.w - pad, pad + lf);
    X.globalAlpha /= 0.85; X.direction = 'ltr'; X.font = font(900, nf); X.fillStyle = ink;
    X.fillText((o.prefix || '') + (o.format === 'comma' ? fmt(v) : kfmt(v)) + (o.suffix || ''), b.w - pad, pad + lf + nf * 1.05);
    const vz = pr(t, o.s + 0.3, o.s + 1.8), vy = pad + lf + nf * 1.3, vh = b.h - vy - pad * 0.7;
    if (o.viz === 'ring') { const r = Math.min(vh, b.w * 0.3) * 0.42, cx = pad + r + 10, cy = b.h - pad - r;
      X.lineWidth = r * 0.33; X.strokeStyle = 'rgba(127,127,127,.18)'; X.beginPath(); X.arc(cx, cy, r, 0, 7); X.stroke();
      X.strokeStyle = acc; X.lineCap = 'round'; X.beginPath(); X.arc(cx, cy, r, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * (o.vizVal || 0.9) * eo(vz)); X.stroke(); }
    else if (o.viz === 'bars') { const hs = o.bars || [.35, .55, .42, .75, .6, .9, 1], bw = Math.min(26, (b.w * 0.5) / hs.length - 10);
      hs.forEach((q, j) => { const kb = eBack(pr(vz, j * 0.06, j * 0.06 + 0.5)), bh = Math.max(0, vh * 0.9 * q * cl(kb, 0, 1.2));
        X.fillStyle = j === hs.length - 1 ? acc : ink; rrp(pad + j * (bw + 10), b.h - pad * 0.7 - bh, bw, bh, 6); X.fill(); }); }
    else if (o.viz === 'avatars') { const r = Math.min(30, vh * 0.35);
      for (let a = 0; a < 5; a++) { const ka = eBack(pr(vz, a * 0.1, a * 0.1 + 0.35)); if (ka <= 0) continue; const cx = pad + r + a * r * 1.5, cy = b.h - pad - r * 0.6;
        X.save(); X.globalAlpha *= cl(ka, 0, 1); X.fillStyle = '#fff'; X.beginPath(); X.arc(cx, cy, r * ka, 0, 7); X.fill(); X.strokeStyle = bg; X.lineWidth = 5; X.stroke();
        X.fillStyle = acc; X.beginPath(); X.arc(cx, cy - r * 0.25, r * 0.34 * ka, 0, 7); X.fill(); X.beginPath(); X.arc(cx, cy + r * 0.62, r * 0.55 * ka, Math.PI, 0); X.fill(); X.restore(); } }
    else if (o.viz === 'bubbles') { let bx = pad; X.font = font(800, Math.max(20, lf * 0.9));
      (o.bubbles || ['شلون؟']).forEach((sTxt, j) => { const kb = eBack(pr(vz, 0.1 + j * 0.18, 0.45 + j * 0.18)), tw = X.measureText(sTxt).width, bw = tw + 34, bh = lf * 1.7;
        if (kb > 0) { X.save(); X.globalAlpha *= cl(kb, 0, 1); X.translate(bx + bw / 2, b.h - pad - bh / 2); X.scale(cl(kb, 0, 1.1), cl(kb, 0, 1.1));
          X.fillStyle = j === 0 ? acc : 'rgba(127,127,127,.14)'; rrp(-bw / 2, -bh / 2, bw, bh, bh / 2); X.fill();
          X.fillStyle = j === 0 ? '#fff' : ink; X.direction = 'rtl'; X.textAlign = 'center'; X.textBaseline = 'middle'; X.fillText(sTxt, 0, 2); X.restore(); }
        bx += bw + 12; }); }
    else if (o.viz === 'spark') MK.lineChart(t, { s: o.s + 0.3, dur: 1.2, box: { x: pad, y: vy, w: b.w - pad * 2, h: vh }, color: acc, grid: false, fill: true, width: 5 });
    X.restore();
  };

  /* 📈 منحنى يرتسم (+ تعبئة متدرجة + نقطة تنبض) — o: {s, dur, box, points:[0..1]|'hockey'|'steady', color, max:'1M', grid, fill, width} */
  MK.lineChart = function (t, o) {
    if (!live(t, o)) return; const X = C(), b = o.box, k = eo(pr(t, o.s, o.s + (o.dur || 1.2))); if (k <= 0) return;
    let pts = o.points; if (!Array.isArray(pts)) { pts = []; for (let i = 0; i <= 50; i++) { const q = i / 50; pts.push(pts.length && o.points === 'steady' ? 0.2 + q * 0.6 + 0.05 * Math.sin(q * 11) : Math.pow(q, 3.2) * 0.96 + 0.03 * Math.sin(q * 9) * (1 - q)); } }
    const P = pts.map((v, i) => [b.x + b.w * i / (pts.length - 1), b.y + b.h - b.h * cl(v, 0, 1)]);
    const c = o.color || col('ACC'); X.save(); X.globalAlpha *= out(t, o);
    if (o.grid !== false) { X.strokeStyle = 'rgba(127,127,127,.18)'; X.lineWidth = 2; X.setLineDash([6, 10]);
      [0, 0.5, 1].forEach(q => { const y = b.y + b.h * q; X.beginPath(); X.moveTo(b.x, y); X.lineTo(b.x + b.w, y); X.stroke(); }); X.setLineDash([]);
      if (o.max) { X.fillStyle = col('MUT'); X.font = '600 22px Menlo'; X.direction = 'ltr'; X.textAlign = 'left'; X.fillText(o.max, b.x, b.y - 10); } }
    const n = Math.max(2, Math.floor(P.length * k));
    if (o.fill !== false) { const g = X.createLinearGradient(0, b.y, 0, b.y + b.h); g.addColorStop(0, c + '47'); g.addColorStop(1, c + '00');
      X.beginPath(); X.moveTo(P[0][0], b.y + b.h); for (let i = 0; i < n; i++) X.lineTo(P[i][0], P[i][1]); X.lineTo(P[n - 1][0], b.y + b.h); X.closePath(); X.fillStyle = g; X.fill(); }
    X.beginPath(); P.slice(0, n).forEach((p, i) => i ? X.lineTo(p[0], p[1]) : X.moveTo(p[0], p[1]));
    X.strokeStyle = c; X.lineWidth = o.width || 7; X.lineJoin = 'round'; X.lineCap = 'round'; X.stroke();
    const [ex, ey] = P[n - 1]; X.fillStyle = c; X.beginPath(); X.arc(ex, ey, (o.width || 7) * 1.7, 0, 7); X.fill();
    const pu = (t * 1.4) % 1; X.strokeStyle = c; X.globalAlpha *= 1 - pu; X.lineWidth = 4; X.beginPath(); X.arc(ex, ey, 12 + pu * 40, 0, 7); X.stroke();
    X.restore();
  };

  /* 📊 مقارنة أعمدة: الطويل ينهار للقصير أو يسبق — o: {s, box, items:[{l:'قبل',v:48,u:'ساعة'},{l:'بعد',v:1,u:'ساعة',hot:true}], unit} */
  MK.compareBars = function (t, o) {
    if (!live(t, o)) return; const X = C(), b = o.box, items = o.items || [], mx = Math.max(...items.map(i => i.v)), n = items.length;
    const gw = b.w / n, bw = Math.min(170, gw * 0.55); X.save(); X.globalAlpha *= out(t, o);
    items.forEach((it, j) => { const k = eBack(pr(t, o.s + j * 0.35, o.s + j * 0.35 + 0.8)); if (k <= 0) return;
      const h = Math.max(14, (b.h - 150) * (it.v / mx)) * cl(k, 0, 1.08),   // الصغير جداً يبان (1 من 48 كان يختفي)
       x = b.x + gw * (n - 1 - j) + (gw - bw) / 2, y = b.y + b.h - 70 - h;   // من اليمين
      shadow(30, 10, 0.12); X.fillStyle = it.hot ? col('ACC') : col('INK'); rrp(x, y, bw, h, 22); X.fill(); noShadow();
      const vk = pr(tq(t), o.s + j * 0.35 + 0.2, o.s + j * 0.35 + 1.2);
      X.direction = 'ltr'; X.textAlign = 'center'; X.textBaseline = 'alphabetic'; X.fillStyle = it.hot ? col('ACC') : col('INK'); X.font = font(900, 64);
      X.fillText(fmt(it.v * eExpo(vk)), x + bw / 2, y - 48);
      X.font = font(700, 30); X.direction = 'rtl'; X.fillStyle = col('MUT'); if (it.u) X.fillText(it.u, x + bw / 2, y - 12);
      X.font = font(800, 38); X.fillStyle = col('INK'); X.fillText(it.l, x + bw / 2, b.y + b.h - 18); });
    X.restore();
  };

  /* ✍️ كاينتك تايبو عربي — الكلمات تطلع من تحت قناع وحدة ورا وحدة، والمظلّلة بلون العلامة؛ mode:'rise'|'slam'
     o: {s, box, words:['ريل','واحد.'], hot:[1], size, mode, times:[ثواني دخول كل كلمة — من wordsOf] , underline} */
  MK.kinetic = function (t, o) {
    if (!live(t, o)) return; const X = C(), b = o.box, size = o.size || 110, ws = o.words || [];
    X.save(); X.globalAlpha *= out(t, o); X.font = font(900, size); X.direction = 'rtl'; X.textBaseline = 'alphabetic';
    const sp = X.measureText(' ').width, widths = ws.map(w => X.measureText(w).width), tot = widths.reduce((a, w) => a + w, 0) + sp * (ws.length - 1);
    let px = b.x + b.w / 2 + tot / 2; const cy = b.y + b.h / 2 + size * 0.35;
    ws.forEach((w, j) => { const st = o.times ? o.times[j] : o.s + j * 0.14, k = pr(t, st, st + 0.42); if (k > 0) {
        X.save(); X.beginPath(); X.rect(px - widths[j] - 10, cy - size * 1.15, widths[j] + 20, size * 1.5); X.clip();
        const off = o.mode === 'slam' ? 0 : (1 - eBack(k)) * size * 1.2, sc = o.mode === 'slam' ? lerp(1.8, 1, eBack(k)) : 1;
        X.translate(px - widths[j] / 2, cy + off); X.scale(sc, sc); X.globalAlpha *= o.mode === 'slam' ? cl(k * 2, 0, 1) : 1;
        X.fillStyle = (o.hot || []).includes(j) ? col('ACC') : (o.color || col('INK')); X.textAlign = 'center'; X.fillText(w, 0, 0); X.restore(); }
      px -= widths[j] + sp; });
    if (o.underline) { const last = o.times ? o.times[ws.length - 1] : o.s + (ws.length - 1) * 0.14, u = eo(pr(t, last + 0.25, last + 0.7));
      X.fillStyle = col('ACC'); rrp(b.x + b.w / 2 - tot / 2 * u, cy + size * 0.3, tot * u, Math.max(8, size * 0.09), 5); X.fill(); }
    X.restore();
  };

  /* 🎛️ إطار تقني للشاشة الكاملة (R_OFF): زوايا · تايم كود · عنوان · مسطرة — o: {s, title, sub, tc0} */
  MK.techFrame = function (t, o) {
    if (!live(t, o)) return; const X = C(), k = eo(pr(t, o.s, o.s + 0.55)), W = 1080, H = 1920;
    X.save(); X.globalAlpha *= out(t, o); X.strokeStyle = col('INK'); X.globalAlpha *= 0.55; X.lineWidth = 2.5; const L = 44 * k;
    [[40, 160, 1, 1], [W - 40, 160, -1, 1], [40, 1600, 1, -1], [W - 40, 1600, -1, -1]].forEach(([a, c2, sx, sy]) => { X.beginPath(); X.moveTo(a, c2 + sy * L); X.lineTo(a, c2); X.lineTo(a + sx * L, c2); X.stroke(); });
    X.globalAlpha /= 0.55; X.globalAlpha *= 0.65 * k; X.fillStyle = col('INK');
    X.font = font(700, 26); X.direction = 'rtl'; X.textAlign = 'right'; X.textBaseline = 'alphabetic'; X.fillText(o.title || '', W - 100, 208);
    const tt = t - o.s + (o.tc0 || 0), fr = Math.floor(tt * 30); X.direction = 'ltr'; X.textAlign = 'left'; X.font = '600 24px Menlo';
    X.fillText('TC 00:00:' + String(Math.floor(tt)).padStart(2, '0') + ':' + String(fr % 30).padStart(2, '0'), 100, 206);
    X.lineWidth = 2; X.strokeStyle = col('INK'); X.beginPath(); X.moveTo(100, 1560); X.lineTo(100 + (W - 200) * k, 1560); X.stroke();
    for (let i = 0; i <= 40; i++) { const px = 100 + (W - 200) * i / 40; if (px > 100 + (W - 200) * k) break; X.beginPath(); X.moveTo(px, 1560); X.lineTo(px, 1560 - (i % 5 ? 10 : 22)); X.stroke(); }
    if (o.sub) { X.font = font(700, 24); X.direction = 'rtl'; X.textAlign = 'right'; X.fillText(o.sub, W - 100, 1590); }
    X.restore();
  };

  /* 🎬 تايملاين مونتاج: مسارات + ماسات كيفريم + رأس تشغيل يمشي + زر «رندر» ينضغط — o: {s, box, steps:['صوّرت','عطيته المقطع','طلع جاهز'], clickAt} */
  MK.timeline = function (t, o) {
    if (!live(t, o)) return; const X = C(), b = o.box, k = eo(pr(t, o.s, o.s + 0.5)); if (k <= 0) return;
    const steps = o.steps || [], rows = 3, rh = Math.min(70, (b.h - 140) / rows);
    X.save(); X.globalAlpha *= k * out(t, o); shadow(40, 14, 0.12); X.fillStyle = '#6D5DF6'; rrp(b.x, b.y, b.w, b.h, 34); X.fill(); noShadow();
    X.fillStyle = 'rgba(255,255,255,.85)'; X.font = font(800, 30); X.direction = 'rtl'; X.textAlign = 'right'; X.textBaseline = 'alphabetic';
    X.fillText(o.title || 'المونتاج', b.x + b.w - 40, b.y + 58);
    const tx0 = b.x + 150, tx1 = b.x + b.w - 40;
    ['موضع', 'حجم', 'دوران'].forEach((lab, r) => { const y = b.y + 100 + r * rh + rh / 2;
      X.fillStyle = 'rgba(255,255,255,.5)'; X.font = font(700, 22); X.textAlign = 'right'; X.fillText(lab, b.x + 120, y + 8);
      X.strokeStyle = 'rgba(255,255,255,.18)'; X.lineWidth = 2; X.beginPath(); X.moveTo(tx0, y); X.lineTo(tx1, y); X.stroke();
      for (let d = 0; d < 6; d++) { const kd = eBack(pr(t, o.s + 0.3 + r * 0.12 + d * 0.07, o.s + 0.6 + r * 0.12 + d * 0.07)); if (kd <= 0) continue;
        const px = lerp(tx0, tx1, ((d * 0.17 + r * 0.09) % 1)), s2 = 12 * cl(kd, 0, 1.2);
        X.save(); X.translate(px, y); X.rotate(Math.PI / 4); X.fillStyle = '#E4FF6A'; X.fillRect(-s2 / 2, -s2 / 2, s2, s2); X.restore(); } });
    const ph = lerp(tx0, tx1, eo(pr(t, o.s + 0.6, o.s + (o.dur || 2.6))));      // رأس التشغيل
    X.strokeStyle = '#FF5A4E'; X.lineWidth = 3; X.beginPath(); X.moveTo(ph, b.y + 88); X.lineTo(ph, b.y + 100 + rows * rh); X.stroke();
    X.fillStyle = '#FF5A4E'; X.beginPath(); X.moveTo(ph - 9, b.y + 80); X.lineTo(ph + 9, b.y + 80); X.lineTo(ph, b.y + 94); X.fill();
    steps.forEach((sTxt, j) => { const kj = pr(t, o.s + 0.6 + j * 0.6, o.s + 0.9 + j * 0.6); if (kj <= 0) return;
      const sw = (b.w - 80) / steps.length, x = b.x + b.w - 40 - (j + 1) * sw + 8, y = b.y + b.h - 92;
      X.globalAlpha *= 1; X.fillStyle = 'rgba(255,255,255,' + (0.16 + 0.14 * kj) + ')'; rrp(x, y, sw - 16, 56, 16); X.fill();
      X.fillStyle = '#fff'; X.font = font(800, 26); X.textAlign = 'center'; X.fillText(sTxt, x + (sw - 16) / 2, y + 37); });
    const ca = o.clickAt || o.s + 2.4, press = pr(t, ca, ca + 0.18), rel = pr(t, ca + 0.18, ca + 0.4), sc = 1 - 0.12 * press + 0.12 * rel;
    X.save(); X.translate(b.x + 110, b.y + 48); X.scale(sc, sc); X.fillStyle = t >= ca ? '#E4FF6A' : '#fff'; rrp(-70, -24, 140, 48, 24); X.fill();
    X.fillStyle = '#1F1F1D'; X.font = font(900, 24); X.textAlign = 'center'; X.fillText('رندر', 0, 9); X.restore();
    X.restore();
  };

  /* 💬 خانة تعليق تنكتب بنفسها + زر إرسال ينبض — o: {s, box, text:'موشن', cps} */
  MK.commentBox = function (t, o) {
    if (!live(t, o)) return; const X = C(), b = o.box, k = eBack(pr(t, o.s, o.s + 0.5)); if (k <= 0) return;
    const h = Math.min(130, b.h), y = b.y + (b.h - h) / 2, txt = o.text || 'موشن', n = Math.floor(cl((t - o.s - 0.4) * (o.cps || 6), 0, txt.length));
    X.save(); X.globalAlpha *= cl(k, 0, 1) * out(t, o); X.translate(b.x + b.w / 2, y + h / 2); X.scale(lerp(0.8, 1, cl(k, 0, 1.1)), lerp(0.8, 1, cl(k, 0, 1.1))); X.translate(-b.w / 2, -h / 2);
    shadow(40, 14, 0.14); X.fillStyle = '#fff'; rrp(0, 0, b.w, h, h / 2); X.fill(); noShadow();
    X.fillStyle = col('INK'); X.font = font(800, h * 0.4); X.direction = 'rtl'; X.textAlign = 'right'; X.textBaseline = 'middle'; X.fillText(txt.slice(0, n), b.w - h * 0.5, h / 2 + 3);
    if (n < txt.length || Math.floor(t * 3) % 2) { const tw = X.measureText(txt.slice(0, n)).width; X.fillStyle = col('ACC'); X.fillRect(b.w - h * 0.5 - tw - 8, h * 0.28, 5, h * 0.44); }
    const done = n >= txt.length, pul = done ? 1 + 0.08 * Math.sin((t - o.s) * 10) : 1;
    X.translate(h * 0.55, h / 2); X.scale(pul, pul); X.fillStyle = done ? col('ACC') : 'rgba(127,127,127,.3)'; X.beginPath(); X.arc(0, 0, h * 0.36, 0, 7); X.fill();
    X.strokeStyle = '#fff'; X.lineWidth = h * 0.07; X.lineCap = 'round'; X.lineJoin = 'round'; X.beginPath(); X.moveTo(0, h * 0.16); X.lineTo(0, -h * 0.16); X.moveTo(-h * 0.13, -h * 0.03); X.lineTo(0, -h * 0.16); X.lineTo(h * 0.13, -h * 0.03); X.stroke();
    X.restore();
  };

  /* 🔖 ختم ينطبع (يدخل كبير ويخبط مايل) — o: {s, cx, cy, text, sub, color, rot} */
  MK.stamp = function (t, o) {
    if (!live(t, o)) return; const X = C(), k = pr(t, o.s, o.s + 0.3); if (k <= 0) return;
    const sc = lerp(1.9, 1, eBack(k)), c = o.color || col('ACC');
    X.save(); X.globalAlpha *= cl(k * 2, 0, 1) * out(t, o); X.translate(o.cx, o.cy); X.rotate((o.rot == null ? -8 : o.rot) * Math.PI / 180); X.scale(sc, sc);
    X.font = font(900, o.size || 70); X.direction = 'rtl'; const tw = X.measureText(o.text || '').width, w = tw + 90, h = (o.size || 70) * 1.7;
    X.strokeStyle = c; X.lineWidth = 8; rrp(-w / 2, -h / 2, w, h, 22); X.stroke(); X.lineWidth = 3; rrp(-w / 2 + 12, -h / 2 + 12, w - 24, h - 24, 14); X.stroke();
    X.fillStyle = c; X.textAlign = 'center'; X.textBaseline = 'middle'; X.fillText(o.text || '', 0, 4); X.restore();
    const rk = pr(t, o.s + 0.28, o.s + 1.1); if (rk > 0 && rk < 1) { X.save(); X.globalAlpha = (1 - rk) * 0.45; X.strokeStyle = c; X.lineWidth = 6; X.beginPath(); X.arc(o.cx, o.cy, 60 + rk * 320, 0, 7); X.stroke(); X.restore(); }
  };

  /* 🧩 شبكة بطاقات جاهزة: 1 كبيرة + حتى 4 صغار، تنبثق بتتابع — o: {s, box, hero:{...statCard أو null}, cards:[...]} */
  MK.statGrid = function (t, o) {
    const b = o.box, gap = 28, cols = 2, cs = o.cards || [], rowsN = Math.ceil(cs.length / cols);
    const heroH = o.hero ? (b.h - gap) * 0.42 : 0, ch = (b.h - heroH - (o.hero ? gap : 0) - gap * (rowsN - 1)) / Math.max(1, rowsN), cw = (b.w - gap) / cols;
    if (o.hero) MK.statCard(t, Object.assign({ s: o.s, e: o.e, box: { x: b.x, y: b.y, w: b.w, h: heroH } }, o.hero));
    cs.forEach((c2, j) => { const r = Math.floor(j / cols), cI = j % cols;
      MK.statCard(t, Object.assign({ s: o.s + 0.35 + j * 0.13, e: o.e, i: j, box: { x: b.x + b.w - (cI + 1) * cw - cI * gap, y: b.y + heroH + (o.hero ? gap : 0) + r * (ch + gap), w: cw, h: ch } }, c2)); });
  };

  /* 👥 شبكة أيقونات بشر (إنفوقرافيك «X من كل N») — تتعبّى وحدة وحدة، والمظلّلين يتلوّنون ويكبرون بآخرها
     o: {s, box, total:100, hot:4, cols:10, fill:1.4 (مدة التعبئة), hotAt (لحظة تلوين المظلّلين — اربطها بكلمة الرقم), color, hotColor, pick:'random'|'first'} */
  MK.iconArray = function (t, o) {
    if (!live(t, o)) return; const X = C(), b = o.box, N = o.total || 100, cols = o.cols || 10, rows = Math.ceil(N / cols);
    const cw = b.w / cols, ch = b.h / rows, r = Math.min(cw, ch) * 0.36, fill = o.fill || 1.4, hotAt = o.hotAt || o.s + fill + 0.2;
    const hotSet = new Set(); const hN = o.hot || 0;
    if (o.pick === 'first') for (let i = 0; i < hN; i++) hotSet.add(i); else { let seed = 7; while (hotSet.size < hN) { seed = (seed * 9301 + 49297) % 233280; hotSet.add(Math.floor(seed / 233280 * N)); } }
    X.save(); X.globalAlpha *= out(t, o);
    for (let i = 0; i < N; i++) { const rI = Math.floor(i / cols), cI = cols - 1 - (i % cols);            // يتعبّى من اليمين
      const k = eBack(pr(t, o.s + (i / N) * fill, o.s + (i / N) * fill + 0.3)); if (k <= 0) continue;
      const isHot = hotSet.has(i), hk = isHot ? eBack(pr(t, hotAt + [...hotSet].indexOf(i) * 0.12, hotAt + [...hotSet].indexOf(i) * 0.12 + 0.35)) : 0;
      const cx = b.x + cI * cw + cw / 2, cy = b.y + rI * ch + ch / 2, sc = cl(k, 0, 1.1) * (1 + 0.35 * hk);
      X.save(); X.translate(cx, cy); X.scale(sc, sc);
      X.globalAlpha *= isHot && hk > 0 ? 1 : (t > hotAt && hN ? 0.35 : 1);
      X.fillStyle = hk > 0 ? (o.hotColor || '#E5484D') : (o.color || col('INK'));
      X.beginPath(); X.arc(0, -r * 0.55, r * 0.42, 0, 7); X.fill();                      // راس
      X.beginPath(); X.roundRect(-r * 0.62, -r * 0.05, r * 1.24, r * 1.05, [r * 0.62, r * 0.62, r * 0.18, r * 0.18]); X.fill();   // جسم
      X.restore();
      if (hk > 0 && hk < 1) { X.save(); X.globalAlpha = (1 - hk) * 0.6; X.strokeStyle = o.hotColor || '#E5484D'; X.lineWidth = 4; X.beginPath(); X.arc(cx, cy, r * (1 + hk * 1.6), 0, 7); X.stroke(); X.restore(); }
    }
    X.restore();
  };


  /* ═══════════════ V2.5 — طبقة «برو» ═══════════════
     مصادرها (كلها مفتوحة المصدر، مكتوبة من جديد للكانفس وهوية المستخدم):
       • النوابض المغلقة + track + المؤشر + تبديل المحتوى بالبلور ← motion-broll (Barty-Bart/motion-graphics · MIT)
       • مداخل العناوين (بلور لكل كلمة · رمادي ← حبر · ماكينة سلوت) والانتقالات بسبب ← HyperFrames motion.md (HeyGen · Apache-2.0)
       • الهوك الحركي المكدّس + «رقم الإثبات» ← Mort1d/motion-graphics-skills (MIT)
     كل دالة نقية بالزمن (نفس t = نفس الصورة) — شرط أساسي للموشن بلور (mblur.js). */

  // نابض مغلق الصيغة 0→1 (سرعة بداية صفر). w=التردد · z=نسبة التخميد: 1 ما يرتد · 0.84 (MORPH) يستقر بنعومة فخمة
  // ⛔ هوية المستخدم: ممنوع الارتداد — لا تنزل تحت z=0.8 (اللعوب 0.4–0.6 مرفوض إلا لو طلبه بنفسه). الشفافية واللون ما يرتدون أبداً.
  const S = (tau, w, z) => {
    if (tau <= 0) return 0; if (!isFinite(w)) return 1;
    if (z < 1) { const wd = w * Math.sqrt(1 - z * z); return 1 - Math.exp(-z * w * tau) * (Math.cos(wd * tau) + z * w / wd * Math.sin(wd * tau)); }
    if (z > 1 + 1e-6) { const q = w * Math.sqrt(z * z - 1), r1 = -z * w + q, r2 = -z * w - q; return 1 - (r2 * Math.exp(r1 * tau) - r1 * Math.exp(r2 * tau)) / (r2 - r1); }
    return 1 - Math.exp(-w * tau) * (1 + w * tau);
  };
  MK.S = S;
  MK.SP = { MORPH: [15, 0.84], FAST: [27, 0.86], SLOW: [12.5, 0.9], SOFT: [10, 0.95], CAM: [7.5, 1] , INSTANT: [Infinity, 1] };
  MK.spr = (t, s, sp) => S(t - s, (sp || MK.SP.MORPH)[0], (sp || MK.SP.MORPH)[1]);
  /* قيمة تتغيّر هدفها عدة مرات = مجموع نابض لكل تغيير (تتراكب بنعومة لو جت قبل ما يهدى اللي قبله)
     MK.track(v0, [[t, هدف, نابض؟], ...]) ← دالة f(t) */
  MK.track = (v0, keys, def) => { let prev = v0; const ks = [];
    for (const k of keys) { const d = k[1] - prev; prev = k[1]; const sp = k[2] || def || MK.SP.MORPH; if (d) ks.push([k[0], d, sp[0], sp[1]]); }
    return t => { let v = v0; for (const k of ks) v += k[1] * S(t - k[0], k[2], k[3]); return v; }; };
  const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
  /* لون يتنقل (بدون ارتداد — اللون والشفافية ما يرتدون أبداً) */
  MK.ctrack = (h0, keys) => { const c0 = hex(h0), tr = [0, 1, 2].map(i => MK.track(c0[i], keys.map(k => [k[0], hex(k[1])[i], [20, 1]])));
    return t => 'rgb(' + tr.map(f => Math.round(cl(f(t), 0, 255))).join(',') + ')'; };
  /* تبديل محتوى على نفس المسرح: الخارج يتبلّر ويختفي بسرعة، الداخل ينتظر ثم يتوضح — بدون تداخل */
  MK.vis = (t, tin, tout, o) => { o = o || {}; const din = o.din ?? 0.07, lin = o.lin ?? 0.26, lout = o.lout ?? 0.12, bl = o.blur ?? 12;
    const a = tin == null ? 1 : eo(cl((t - tin - din) / lin, 0, 1)), b = tout == null ? 0 : eo(cl((t - tout) / lout, 0, 1));
    return { o: a * (1 - b), blur: (1 - a) * bl + b * bl * 0.8, s: (0.94 + 0.06 * a) * (1 - 0.03 * b) }; };
  /* طبّق vis على رسمة: MK.withVis(t, tin, tout, cx, cy, fn) */
  MK.withVis = (t, tin, tout, cx, cy, fn, o) => { const v = MK.vis(t, tin, tout, o); if (v.o < 0.003) return; const X = C();
    X.save(); X.globalAlpha *= v.o; if (v.blur > 0.1) X.filter = 'blur(' + v.blur.toFixed(2) + 'px)';
    X.translate(cx, cy); X.scale(v.s, v.s); X.translate(-cx, -cy); fn(); X.restore(); };

  /* 🎥 كاميرا بنابض — keys: [[t, زوم, fx, fy]] (fx,fy = النقطة اللي تبي تركّز عليها) · ترسم fn داخلها
     MK.camera(t, {cx, cy, keys}, () => {...الرسم...}) */
  MK.camera = function (t, o, fn) { const X = C(), k0 = o.keys[0], sp = o.spring || MK.SP.CAM;
    if (!o._z) { o._z = MK.track(k0[1], o.keys.slice(1).map(k => [k[0], k[1], sp])); o._x = MK.track(k0[2], o.keys.slice(1).map(k => [k[0], k[2], sp])); o._y = MK.track(k0[3], o.keys.slice(1).map(k => [k[0], k[3], sp])); }
    const z = o._z(t); X.save(); X.translate(o.cx, o.cy); X.scale(z, z); X.translate(-o._x(t), -o._y(t)); fn(z); X.restore(); };

  /* 🫧 شكل واحد ما ينقطع (Morph): بطاقة تتحوّل من حالة لحالة (حجم · زوايا · لون) والمحتوى يتبدّل بالبلور
     o: {cx, cy, states:[{t, w, h, r, bg, draw:(t,g)=>{} }], press:[ثواني ضغط]} — g = {x,y,w,h} حدود البطاقة الحالية */
  MK.morph = function (t, o) { const X = C(), st = o.states, s0 = st[0];
    if (t < s0.t - 0.01) return; if (o.e && t > o.e) return;
    if (!o._w) { const ks = k => st.slice(1).map(q => [q.t, q[k]]); o._w = MK.track(s0.w, ks('w')); o._h = MK.track(s0.h, ks('h')); o._r = MK.track(s0.r ?? 40, ks('r'));
      o._bg = MK.ctrack(s0.bg || '#ffffff', st.slice(1).map(q => [q.t, q.bg || s0.bg || '#ffffff']));
      o._p = MK.track(0, (o.press || []).flatMap(c => [[c - 0.07, 1, [45, 1]], [c + 0.035, 0, [22, 0.72]]])); }
    const intro = S(t - s0.t, 13, 0.78), w = o._w(t), h = o._h(t), r = Math.min(o._r(t), w / 2, h / 2), sc = (0.55 + 0.45 * intro) * (1 - 0.035 * o._p(t));
    X.save(); X.globalAlpha *= cl((t - s0.t) / 0.12, 0, 1) * out(t, o); X.translate(o.cx, o.cy); X.scale(sc, sc);
    shadow(50, 18, 0.35); X.fillStyle = o._bg(t); rrp(-w / 2, -h / 2, w, h, r); X.fill(); noShadow();
    X.save(); rrp(-w / 2, -h / 2, w, h, r); X.clip();
    st.forEach((q, i) => { if (!q.draw) return; const tout = st[i + 1] ? st[i + 1].t - 0.02 : null;
      MK.withVis(t, q.t, tout, 0, 0, () => q.draw(t, { x: -w / 2, y: -h / 2, w, h })); });
    X.restore(); X.restore(); };

  /* 🖱️ مؤشر بمسار فيه قوس بشري + ضغطة — o: {keys:[[t,x,y]], clicks:[t], size, color} */
  MK.cursor = function (t, o) { const X = C(), K = o.keys; if (t < K[0][0] - 0.2) return; if (o.e && t > o.e) return;
    let x = K[0][1], y = K[0][2];
    if (t >= K[K.length - 1][0]) { x = K[K.length - 1][1]; y = K[K.length - 1][2]; }
    else if (t > K[0][0]) { let i = 0; while (t >= K[i + 1][0]) i++; const [t0, x0, y0] = K[i], [t1, x1, y1] = K[i + 1];
      const u = G.eio ? G.eio(pr(t, t0, t1)) : (k => k * k * (3 - 2 * k))(pr(t, t0, t1)), dx = x1 - x0, dy = y1 - y0, arc = Math.sin(Math.PI * u) * 0.06;
      x = x0 + dx * u - dy * arc; y = y0 + dy * u + dx * arc; }
    if (!o._p) o._p = MK.track(0, (o.clicks || []).flatMap(c => [[c - 0.07, 1, [45, 1]], [c + 0.035, 0, [22, 0.72]]]));
    const z = (o.size || 54) / 24 * (1 - 0.13 * o._p(t));
    X.save(); X.globalAlpha *= cl((t - K[0][0] + 0.2) / 0.2, 0, 1) * out(t, o); X.translate(x, y); X.scale(z, z);
    shadow(8, 3, 0.4); X.fillStyle = o.color || '#fff'; X.strokeStyle = '#000'; X.lineWidth = 1.6; X.lineJoin = 'round';
    const p = new Path2D('M2 1 L2 19 L7 14.5 L10.5 22 L13.5 20.6 L10 13.3 L17 13.3 Z'); X.fill(p); noShadow(); X.stroke(p); X.restore(); };

  /* ✨ عنوان يدخل بأسلوب «فيلم» — mode:
       'blur'  كل كلمة: بلور 6→0 + ظهور بـ0.13ث، بين الكلمات 0.067ث (بدون حركة مكان)
       'ink'   كل كلمة تتحوّل من رمادي لأبيض/حبر وحدة ورا وحدة
       'line'  السطر كامل يتوضّح من بلور 8
     o: {s, cx, cy, words:[...], times?:[توقيت كل كلمة من الكلام], hot:[فهارس الكلمات المظلّلة], size, weight, color, maxW} */
  MK.title = function (t, o) { if (o.s == null && o.times) o.s = o.times[0]; if (!live(t, o)) return; const X = C(), ws = o.words || [], size = o.size || 96, mode = o.mode || 'blur';
    X.save(); X.globalAlpha *= out(t, o); X.font = font(o.weight || 900, size); X.direction = 'rtl'; X.textBaseline = 'alphabetic'; X.textAlign = 'center';
    const sp = X.measureText(' ').width, wd = ws.map(w => X.measureText(w).width), tot = wd.reduce((a, b) => a + b, 0) + sp * (ws.length - 1);
    const fit = o.maxW && tot > o.maxW ? o.maxW / tot : 1; X.translate(o.cx, o.cy); X.scale(fit, fit);
    let px = tot / 2;
    ws.forEach((w, j) => { const st = o.times ? o.times[j] : o.s + j * (mode === 'ink' ? 0.085 : 0.067), cx = px - wd[j] / 2; px -= wd[j] + sp;
      const hot = (o.hot || []).includes(j), ink = hot ? col('ACC') : (o.color || '#fff');
      if (mode === 'ink') { const k = eo(pr(t, st, st + 0.2)); X.save(); X.globalAlpha *= 0.3 + 0.7 * k; X.fillStyle = k >= 0.5 ? ink : 'rgb(150,150,150)'; X.fillText(w, cx, 0); X.restore(); return; }
      const k = mode === 'line' ? eo(pr(t, o.s, o.s + 0.2)) : eo(pr(t, st, st + 0.13)); if (k <= 0) return;
      X.save(); X.globalAlpha *= k; const bl = (1 - k) * (mode === 'line' ? 8 : 6); if (bl > 0.1) X.filter = 'blur(' + bl.toFixed(2) + 'px)';
      X.fillStyle = ink; X.fillText(w, cx, 0); X.restore(); });
    X.restore(); };

  /* 🎰 كلمة وحدة تتدحرج بين خيارات (ماكينة سلوت) وتوقف على الأخيرة — o: {s, cx, cy, options:['أسبوع','يوم','ساعة'], roll:0.1, size, color} */
  MK.slot = function (t, o) { if (!live(t, o)) return; const X = C(), op = o.options || [], size = o.size || 110, roll = o.roll || 0.1;
    const f = cl((t - o.s) / roll, 0, op.length - 1), i = Math.floor(f), u = f - i, k = i >= op.length - 1 ? 0 : eo(u);
    X.save(); X.globalAlpha *= out(t, o); X.font = font(900, size); X.direction = 'rtl'; X.textAlign = 'center'; X.textBaseline = 'middle';
    const wmax = Math.max(...op.map(w => X.measureText(w).width)); X.beginPath(); X.rect(o.cx - wmax / 2 - 20, o.cy - size * 0.62, wmax + 40, size * 1.24); X.clip();
    X.fillStyle = o.color || col('ACC'); const last = i >= op.length - 1;
    if (!last && k > 0.05) X.filter = 'blur(' + (3 * Math.sin(k * Math.PI)).toFixed(2) + 'px)';
    X.fillText(op[i], o.cx, o.cy - k * size * 1.2); if (!last) X.fillText(op[i + 1], o.cx, o.cy + (1 - k) * size * 1.2);
    X.restore(); };

  /* 🧱 هوك مكدّس: كل عبارة تخبط مع كلمتها، واللي قبلها تصغر وتطلع فوق (كاينتك هوك) — o: {s, cx, cy, lines:['اكتبها.','صوّرها.','انشرها.'], times, hot:[2], size} */
  MK.stack = function (t, o) { if (o.s == null && o.times) o.s = o.times[0]; if (!live(t, o)) return; const X = C(), L = o.lines || [], size = o.size || 120, step = size * (o.lead || 1.08);
    const tm = o.times || L.map((_, j) => o.s + j * 0.8);
    let n = 0; tm.forEach(q => { if (t >= q) n++; }); if (!n) return [0, 0];
    const sp = tm.map(q => MK.spr(t, q - 0.14, MK.SP.FAST));          // نابض لكل سطر جديد: يدف اللي فوقه قبل ما يخبط (ما يتراكبون)
    let lift = 0; for (let q = 1; q < n; q++) lift += sp[q] * step / 2;   // الكومة كلها تبقى بالنص
    X.save(); X.globalAlpha *= out(t, o); X.direction = 'rtl'; X.textAlign = 'center'; X.textBaseline = 'alphabetic';
    for (let j = 0; j < n; j++) { let up = 0, shrink = 0; for (let q = j + 1; q < n; q++) { up += sp[q] * step; shrink += sp[q] * 0.12; }
      const k = pr(t, tm[j], tm[j] + 0.24), slam = lerp(1.35, 1, eExpo(k)), hot = (o.hot || []).includes(j), sc = Math.max(0.62, 1 - shrink) * slam;
      X.save(); X.translate(o.cx, o.cy + lift - up); X.scale(sc, sc); X.globalAlpha *= cl(k * 3, 0, 1) * (1 - Math.min(0.45, shrink * 1.6));
      X.font = font(900, size); X.fillStyle = hot ? col('ACC') : (o.color || '#fff'); X.fillText(L[j], 0, size * 0.35); X.restore(); }
    X.restore(); return MK.shake(t, tm[n - 1], 6); };

  /* 🍩 دائرة نسبة (من دليل الهوية): تلف بنابض وتعدّ بالنص — o: {s, cx, cy, r, val(0..100), label, color, track} */
  MK.donut = function (t, o) { if (!live(t, o)) return; const X = C(), r = o.r || 170, val = +o.val || 0, v = val / 100, c = o.color || col('ACC');
    const k = cl(MK.spr(t, o.s + 0.15, MK.SP.SLOW), 0, 1.04), pop = S(t - o.s, 13, 0.78);
    X.save(); X.globalAlpha *= cl((t - o.s) / 0.15, 0, 1) * out(t, o); X.translate(o.cx, o.cy); X.scale(0.6 + 0.4 * pop, 0.6 + 0.4 * pop);
    X.lineWidth = r * 0.24; X.lineCap = 'round'; X.strokeStyle = o.track || 'rgba(255,255,255,.14)'; X.beginPath(); X.arc(0, 0, r, 0, 7); X.stroke();
    X.strokeStyle = c; X.beginPath(); X.arc(0, 0, r, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * v * k); X.stroke();
    X.fillStyle = o.ink || '#fff'; X.font = font(900, r * 0.62); X.direction = 'ltr'; X.textAlign = 'center'; X.textBaseline = 'middle';
    X.fillText(Math.round(val * cl(MK.spr(tq(t), o.s + 0.15, MK.SP.SLOW), 0, 1)) + '%', 0, 4);
    if (o.label) { X.font = font(500, o.labelSize || Math.max(34, r * 0.2)); X.direction = 'rtl'; X.globalAlpha *= 0.85 * cl((t - o.s - 0.4) / 0.25, 0, 1); X.fillText(o.label, 0, r * 1.42); }
    X.restore(); };

  /* 🧾 رقم الإثبات: رقم كبير، والبنود تنزل وحدة وحدة وكل بند يغيّر الرقم بقيمته بالضبط، وآخرها النتيجة تخبط
     o: {s, box, start, rows:[{t, l:'شحن', v:-50}], unit:'ريال', result:'وفّرت', fmt:'comma'} — الحسبة لازم تكون من أرقام الكلام */
  MK.proof = function (t, o) { if (!live(t, o)) return; const X = C(), b = o.box, rows = o.rows || [];
    let v = o.start || 0; rows.forEach(r => { v += r.v * cl(MK.spr(tq(t), r.t + 0.15, MK.SP.FAST), 0, 1); });
    const lastT = rows.length ? rows[rows.length - 1].t + 0.5 : o.s, done = rows.length && t >= lastT, hk = done ? pr(t, lastT, lastT + 0.35) : 0;
    const side = b.w / b.h > 1.6;                         // صندوق عريض قصير (داخل panelIn) ← الرقم يسار والبنود يمين
    const nb = side ? { x: b.x, y: b.y, w: b.w * 0.42, h: b.h } : { x: b.x, y: b.y, w: b.w, h: b.h * 0.42 };
    const rb = side ? { x: b.x + b.w * 0.48, y: b.y, w: b.w * 0.52, h: b.h } : { x: b.x, y: b.y + b.h * 0.46, w: b.w, h: b.h * 0.54 };
    const nsz = Math.min(nb.w * 0.36, nb.h * 0.55, 160);
    X.save(); X.globalAlpha *= cl((t - o.s) / 0.2, 0, 1) * out(t, o); X.textBaseline = 'alphabetic';
    const sc = 1 + 0.08 * Math.sin(hk * Math.PI);
    X.save(); X.translate(nb.x + nb.w / 2, nb.y + nb.h / 2 + nsz * 0.22); X.scale(sc, sc);
    X.font = font(900, nsz); X.direction = 'ltr'; X.textAlign = 'center'; X.fillStyle = done ? col('ACC') : '#fff'; X.fillText(fmt(v), 0, 0);
    const lab = done && o.result ? o.result : o.unit; if (lab) { X.font = font(500, Math.max(26, nsz * 0.27)); X.direction = 'rtl'; X.globalAlpha *= 0.8; X.fillText(lab, 0, nsz * 0.42); }
    X.restore();
    const rh = Math.min(118, rb.h / Math.max(1, rows.length)), fs = Math.max(26, rh * 0.46);
    rows.forEach((r, j) => { const k = MK.spr(t, r.t, MK.SP.FAST); if (k <= 0.001) return; const y = rb.y + (rb.h - rh * rows.length) / 2 + j * rh;
      X.save(); X.globalAlpha *= cl(k, 0, 1); X.translate((1 - cl(k, 0, 1)) * 60, 0);
      X.strokeStyle = 'rgba(255,255,255,.14)'; X.lineWidth = 2; X.beginPath(); X.moveTo(rb.x, y + rh - 4); X.lineTo(rb.x + rb.w, y + rh - 4); X.stroke();
      X.font = font(500, fs); X.direction = 'rtl'; X.textAlign = 'right'; X.fillStyle = '#fff'; X.fillText(r.l, rb.x + rb.w, y + rh * 0.62);
      X.direction = 'ltr'; X.textAlign = 'left'; X.fillStyle = r.v < 0 ? col('ACC') : '#fff'; X.font = font(700, fs);
      X.fillText((r.v > 0 ? '+' : '−') + fmt(Math.abs(r.v)), rb.x, y + rh * 0.62); X.restore(); });
    X.restore(); };

  /* 🔦 انتقالات لها سبب (من HyperFrames) — ارسم المشهد الجديد داخل fn:
     MK.iris(t, {s, cx, cy, dur}, fn)   دائرة تفتح من نقطة الضغطة على العالم الجديد (0.15–0.3ث)
     MK.flood(t, {s, color, cx, cy})    الأرضية كلها تتلوّن من نقطة (~0.4ث) والبطل يبقى فوقها
     MK.whip(t, {s, dir}, fn)           دخول سريع مسحوب بالبلور (0.13–0.3ث) ويتوضح */
  MK.iris = function (t, o, fn) { const X = C(), k = pr(t, o.s, o.s + (o.dur || 0.25)); if (k <= 0) return; const R0 = Math.hypot(1080, 1920);
    X.save(); X.beginPath(); X.arc(o.cx ?? 540, o.cy ?? 960, R0 * (G.eio ? G.eio(k) : eo(k)), 0, 7); X.clip(); fn(); X.restore(); };
  MK.flood = function (t, o) { const X = C(), k = pr(t, o.s, o.s + (o.dur || 0.4)); if (k <= 0) return; const R0 = Math.hypot(1080, 1920), e = k * k * (3 - 2 * k);
    X.save(); X.fillStyle = o.color || col('ACC'); X.beginPath(); X.arc(o.cx ?? 540, o.cy ?? 960, R0 * e, 0, 7); X.fill(); X.restore(); };
  MK.whip = function (t, o, fn) { const X = C(), d = o.dur || 0.22, k = pr(t, o.s, o.s + d); if (k <= 0) return;
    const e = eExpo(k), off = (1 - e) * (o.dist || 420), dir = o.dir || 'left', dx = dir === 'left' ? -off : dir === 'right' ? off : 0, dy = dir === 'up' ? -off : dir === 'down' ? off : 0;
    X.save(); X.translate(dx, dy); const bl = (1 - e) * 18; if (bl > 0.2) X.filter = 'blur(' + bl.toFixed(1) + 'px)'; X.globalAlpha *= cl(k * 4, 0, 1); fn(); X.restore(); };

  /* 🖍️ تظليل كلمة بقلم (يرسم من اليمين لليسار تحت/خلف الكلمة) — o: {s, x, y, w, h, color, dur} — ارسمه قبل النص */
  MK.marker = function (t, o) { const X = C(), k = eo(pr(t, o.s, o.s + (o.dur || 0.35))); if (k <= 0) return;
    X.save(); X.globalAlpha *= 0.9 * out(t, o); X.fillStyle = o.color || col('ACC'); const w = o.w * k;
    X.beginPath(); X.roundRect(o.x + o.w - w, o.y, w, o.h, o.h * 0.18); X.fill(); X.restore(); };

  /* 🔣 أيقونات خطية (Lucide · ISC) بخط موحّد — MK.icon(name, cx, cy, size, color, sw) */
  MK.IC = { arrow: ['M19 12H5', 'm12 19-7-7 7-7'], check: ['M20 6 9 17l-5-5'], x: ['M18 6 6 18', 'M6 6l12 12'], plus: ['M5 12h14', 'M12 5v14'],
    clock: ['M12 22a10 10 0 1 0 0-20 10 10 0 0 0 0 20Z', 'M12 6v6l4 2'], coin: ['M12 22a10 10 0 1 0 0-20 10 10 0 0 0 0 20Z', 'M16 8h-6a2 2 0 1 0 0 4h4a2 2 0 1 1 0 4H8', 'M12 18V6'],
    search: ['M11 19a8 8 0 1 0 0-16 8 8 0 0 0 0 16Z', 'm21 21-4.3-4.3'], file: ['M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z', 'M14 2v4a2 2 0 0 0 2 2h4', 'M8 13h8', 'M8 17h5'],
    sparkle: ['M9.94 15.5A2 2 0 0 0 8.5 14.06l-6.14-1.58a.5.5 0 0 1 0-.96L8.5 9.94A2 2 0 0 0 9.94 8.5l1.58-6.14a.5.5 0 0 1 .96 0L14.06 8.5A2 2 0 0 0 15.5 9.94l6.14 1.58a.5.5 0 0 1 0 .96L15.5 14.06a2 2 0 0 0-1.44 1.44l-1.58 6.14a.5.5 0 0 1-.96 0z'],
    terminal: ['m4 17 6-6-6-6', 'M12 19h8'], pencil: ['M21.17 6.81a1 1 0 0 0-3.99-3.99L3.84 16.17a2 2 0 0 0-.5.83l-1.32 4.35a.5.5 0 0 0 .62.62l4.35-1.32a2 2 0 0 0 .83-.5z', 'm15 5 4 4'] };
  MK.icon = function (name, cx, cy, size, color, sw) { const X = C(), ps = MK.IC[name]; if (!ps) return; const z = size / 24;
    X.save(); X.translate(cx - size / 2, cy - size / 2); X.scale(z, z); X.strokeStyle = color || '#fff'; X.lineWidth = (sw || 3.2) / z; X.lineCap = 'round'; X.lineJoin = 'round';
    ps.forEach(d => X.stroke(new Path2D(d))); X.restore(); };

  /* ═══════════════ V4 — مؤثرات تتبع الوجه (فكرتها من facecammaxxing لـaaksa · MIT) ═══════════════
     تحتاج FACE_(t) من hoss.js (يعبّيه 13_matte.py بكل فريم). كلها تتحرك مع الوجه وتبقى داخل المساحة الآمنة. */
  const face = t => (G.FACE_ ? G.FACE_(t) : null);
  /* 🎯 إطار يقفل على الوجه: زوايا تنغلق عليه + شارة صغيرة — للحظة «انتبه لهالكلام» · o: {s, e, label, color} */
  MK.lockOn = function (t, o) { if (!live(t, o)) return; const f = face(t); if (!f) return; const X = C();
    const k = S(t - o.s, 16, 0.86), pad = lerp(f.w * 0.9, f.w * 0.18, cl(k, 0, 1)), x0 = f.x - pad, y0 = f.y - pad * 1.1, x1 = f.x + f.w + pad, y1 = f.y + f.h + pad * 0.9;
    const L = Math.min(70, f.w * 0.28), c = o.color || '#fff';
    X.save(); X.globalAlpha *= cl((t - o.s) / 0.12, 0, 1) * out(t, o); X.strokeStyle = c; X.lineWidth = 6; X.lineCap = 'round';
    [[x0, y0, 1, 1], [x1, y0, -1, 1], [x0, y1, 1, -1], [x1, y1, -1, -1]].forEach(([x, y, sx, sy]) => { X.beginPath(); X.moveTo(x, y + sy * L); X.lineTo(x, y); X.lineTo(x + sx * L, y); X.stroke(); });
    if (o.label) { const ka = cl((t - o.s - 0.25) / 0.2, 0, 1); X.globalAlpha *= ka; X.font = font(700, 30); X.direction = 'rtl';
      const tw = X.measureText(o.label).width + 36, ly = Math.min(1440, y1 + 22); X.fillStyle = col('ACC'); rrp((x0 + x1) / 2 - tw / 2, ly, tw, 50, 12); X.fill();
      X.fillStyle = '#fff'; X.textAlign = 'center'; X.textBaseline = 'middle'; X.fillText(o.label, (x0 + x1) / 2, ly + 27); }
    X.restore(); };
  /* 🏷️ بطاقة اسم بجنب الصدر (تتبع الوجه أفقياً) · o: {s, e, name, role} — تطلع بالأقنعة، بلا كرت ثقيل */
  MK.nameTag = function (t, o) { if (!live(t, o)) return; const f = face(t) || { x: 440, y: 600, w: 200, h: 240 }; const X = C();
    const y = cl(f.y + f.h * 2.0, 900, 1380), right = f.x + f.w / 2 < 540, x = right ? cl(f.x + f.w * 1.4, 220, 640) : cl(f.x - f.w * 0.4, 440, 860);
    const k1 = eo(pr(t, o.s, o.s + 0.45)), k2 = eo(pr(t, o.s + 0.15, o.s + 0.6));
    X.save(); X.globalAlpha *= out(t, o); X.direction = 'rtl'; X.textAlign = right ? 'left' : 'right'; X.textBaseline = 'alphabetic';
    X.font = font(900, 54); const nw = X.measureText(o.name || '').width; X.beginPath(); X.rect(right ? x - 10 : x - nw - 10, y - 60, nw + 20, 76); X.clip();
    X.fillStyle = '#fff'; X.fillText(o.name || '', x, y + (1 - k1) * 70); X.restore();
    X.save(); X.globalAlpha *= out(t, o) * k2; X.fillStyle = col('ACC'); X.fillRect(right ? x : x - nw * k2, y + 18, nw * k2, 5);
    X.font = font(500, 32); X.direction = 'rtl'; X.textAlign = right ? 'left' : 'right'; X.fillStyle = 'rgba(255,255,255,.85)'; X.fillText(o.role || '', x, y + 64); X.restore(); };
  /* 🌘 تغميق ناعم أسفل الكادر عشان الكابشن/الرسم يبان على خلفية مزحومة · o: {s, e, from:1100, a:0.55} */
  MK.bottomFade = function (t, o) { if (!live(t, o)) return; const X = C(), y0 = o.from || 1100, k = eo(pr(t, o.s, o.s + 0.4)) * out(t, o);
    const g = X.createLinearGradient(0, y0, 0, 1920); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,' + ((o.a || 0.55) * k) + ')');
    X.save(); X.fillStyle = g; X.fillRect(0, y0, 1080, 1920 - y0); X.restore(); };
  /* 📍 نقطة جنب الوجه لأي عنصر (يمين/يسار حسب المساحة الفاضية) — MK.besideFace(t) ← {x, y, side} */
  MK.besideFace = function (t) { const f = face(t); if (!f) return { x: 540, y: 520, side: 'top' };
    const cx = f.x + f.w / 2, side = cx < 540 ? 'right' : 'left'; return { x: side === 'right' ? Math.min(880, f.x + f.w * 1.25) : Math.max(200, f.x - f.w * 0.25), y: f.y + f.h * 0.5, side }; };

  G.MK = MK;
})();
