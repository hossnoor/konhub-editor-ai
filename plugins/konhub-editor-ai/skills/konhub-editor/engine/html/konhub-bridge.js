/* ═══ konhub-bridge.js — Konhub Look for any HTML piece (HyperFrames blocks/components, user scenes) ═══
   Injected before the page loads (evaluateOnNewDocument) with window.KONHUB = {
     palette: {bg, surface, ink, mut, acc, acc2, onAcc},   // design/konhub-look.json
     dict: {"English text": "النص العربي"},                 // engine/html/registry/konhub-ar.json (+ piece overrides)
     recolor: true, translate: true, font: 'Cairo' }
   Renderers call window.__konhub.apply() after every seek (cheap: colours are cached).
   What it does:
   1. Colours — every computed colour (text, backgrounds, borders, SVG fill/stroke, gradients) and every canvas colour is mapped by role:
      the piece's dominant accent hue → acc, other accents → acc2 (keeping their light/dark variation), neutrals → bg · surface · ink.
      A light piece on a dark palette (or the reverse) has its neutrals flipped, so cards become surface and text becomes ink.
   2. Text — text nodes and composition-variable defaults found in the dictionary become Arabic (direction follows).
   3. Font — Cairo everywhere except code. */
(function () {
  const K = window.KONHUB || {}; if (K.off) return;
  const PAL = Object.assign({ bg: '#0C0E14', surface: '#161A24', ink: '#F4F2EE', mut: '#8C90A2', acc: '#8B6CFF', acc2: '#2DD4BF', onAcc: '#FFFFFF' }, K.palette || {});
  const DICT = K.dict || {};
  /* ---------- colour maths ---------- */
  const scratch = document.createElement('canvas').getContext('2d');
  const desc = Object.getOwnPropertyDescriptor(CanvasRenderingContext2D.prototype, 'fillStyle');
  const norm = (v) => { try { desc.set.call(scratch, '#000'); desc.set.call(scratch, v); return desc.get.call(scratch); } catch (e) { return null; } };
  const parse = (s) => { if (!s) return null; s = String(s).trim();
    let m = s.match(/^#([0-9a-f]{6})$/i); if (m) { const n = parseInt(m[1], 16); return [n >> 16 & 255, n >> 8 & 255, n & 255, 1]; }
    m = s.match(/^rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)(?:\s*[,/]\s*([\d.]+%?))?\s*\)$/i);
    if (m) { let a = m[4] == null ? 1 : (m[4].endsWith('%') ? parseFloat(m[4]) / 100 : +m[4]); return [+m[1], +m[2], +m[3], a]; }
    const n2 = norm(s); return n2 && n2 !== s ? parse(n2) : null; };
  const hex = (c) => '#' + c.map(x => Math.round(Math.max(0, Math.min(255, x))).toString(16).padStart(2, '0')).join('');
  const out = (c, a) => { const r = c.map(x => Math.round(Math.max(0, Math.min(255, x)))); return a >= 0.999 ? `rgb(${r.join(', ')})` : `rgba(${r.join(', ')}, ${+a.toFixed(3)})`; };   // same notation as getComputedStyle → never mapped twice
  const toHsl = ([r, g, b]) => { r /= 255; g /= 255; b /= 255; const mx = Math.max(r, g, b), mn = Math.min(r, g, b), l = (mx + mn) / 2; let h = 0, s = 0;
    if (mx !== mn) { const d = mx - mn; s = l > 0.5 ? d / (2 - mx - mn) : d / (mx + mn); h = mx === r ? (g - b) / d + (g < b ? 6 : 0) : mx === g ? (b - r) / d + 2 : (r - g) / d + 4; h *= 60; } return [h, s, l]; };
  const fromHsl = (h, s, l) => { h /= 360; const f = (p, q, t) => { t = (t + 1) % 1; return t < 1 / 6 ? p + (q - p) * 6 * t : t < 1 / 2 ? q : t < 2 / 3 ? p + (q - p) * (2 / 3 - t) * 6 : p; };
    if (!s) return [l * 255, l * 255, l * 255]; const q = l < 0.5 ? l * (1 + s) : l + s - l * s, p = 2 * l - q; return [f(p, q, h + 1 / 3) * 255, f(p, q, h) * 255, f(p, q, h - 1 / 3) * 255]; };
  const lumOf = ([r, g, b]) => (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255;
  const mix = (a, b, k) => a.map((x, i) => x + (b[i] - x) * k);
  const P = {}; for (const k in PAL) P[k] = parse(PAL[k]) || [128, 128, 128, 1];
  const darkPal = lumOf(P.bg) < 0.45;
  const accH = toHsl(P.acc), acc2H = toHsl(P.acc2);
  let flip = null;                 // decided on first apply from the page's own backdrop
  const hueBins = new Map();       // original accent hue bin → 'acc' | 'acc2'
  const cache = new Map();
  const isChromatic = ([h, s, l], c) => s > 0.25 && l > 0.1 && l < 0.93 && c && (Math.max(c[0], c[1], c[2]) - Math.min(c[0], c[1], c[2])) / 255 > 0.18;
  const neutral = (c) => { let L = lumOf(c); if (flip) L = 1 - L;
    const stops = [[0, P.bg], [0.16, P.surface], [0.55, P.mut], [1, P.ink]];
    for (let i = 1; i < stops.length; i++) if (L <= stops[i][0]) { const [a0, c0] = stops[i - 1], [a1, c1] = stops[i]; return mix(c0.slice(0, 3), c1.slice(0, 3), (L - a0) / (a1 - a0)); }
    return P.ink.slice(0, 3); };
  const accent = (c, hsl) => { const bin = Math.round(hsl[0] / 30) % 12; let role = hueBins.get(bin);
    if (!role) { role = hueBins.size === 0 ? 'acc' : 'acc2'; hueBins.set(bin, role); }
    const T = role === 'acc' ? accH : acc2H; const dl = hsl[2] - 0.55;     // keep the piece's light/dark variants around the target
    return fromHsl(T[0], Math.min(1, T[1] * (0.85 + 0.3 * hsl[1])), Math.max(0.06, Math.min(0.94, T[2] + dl * 0.8))); };
  const mapColor = (v) => { if (v == null || v === 'transparent' || v === 'none' || v === 'currentcolor' || v === 'inherit') return v;
    const key = String(v); if (cache.has(key)) return cache.get(key);
    const c = parse(key); if (!c) { cache.set(key, v); return v; } if (c[3] === 0) { cache.set(key, v); return v; }
    const hsl = toHsl(c); const rgb = isChromatic(hsl, c) ? accent(c, hsl) : neutral(c);
    const r = out(rgb, c[3]); cache.set(key, r); mapped.add(r); return r; };
  const mapped = new Set();
  const mapString = (s) => String(s).replace(/#[0-9a-f]{6}\b|#[0-9a-f]{3}\b|rgba?\([^)]*\)/gi, (m) => mapColor(m));
  window.__konhubColor = mapColor;
  /* ---------- canvas: map colours as they are set ---------- */
  if (K.recolor !== false) {
    for (const prop of ['fillStyle', 'strokeStyle', 'shadowColor']) {
      const d = Object.getOwnPropertyDescriptor(CanvasRenderingContext2D.prototype, prop);
      Object.defineProperty(CanvasRenderingContext2D.prototype, prop, { configurable: true, get() { return d.get.call(this); },
        set(v) { d.set.call(this, typeof v === 'string' ? mapColor(v) : v); } });
    }
    const add = CanvasGradient.prototype.addColorStop;
    CanvasGradient.prototype.addColorStop = function (o, c) { return add.call(this, o, typeof c === 'string' ? mapColor(c) : c); };
  }
  /* ---------- DOM pass ---------- */
  const PROPS = ['color', 'background-color', 'border-top-color', 'border-right-color', 'border-bottom-color', 'border-left-color', 'outline-color', 'fill', 'stroke', 'stop-color', 'text-decoration-color', 'caret-color'];
  const bgOf = (cs) => { const c = parse(cs.backgroundColor); if (c && c[3] >= 0.6) return c;
    const bi = cs.backgroundImage; if (bi && /gradient/.test(bi)) { const m = bi.match(/rgba?\([^)]*\)|#[0-9a-f]{3,6}/gi); if (m) { const cs2 = m.map(parse).filter(x => x && x[3] > 0.5); if (cs2.length) return cs2.reduce((a, b) => a.map((v, i) => v + b[i] / cs2.length), [0, 0, 0, 0]); } } return null; };
  const decideFlip = () => { if (flip !== null) return;
    let best = null, area = 0; const els = [document.body, ...document.querySelectorAll('body *')];   // html carries the injected stage, so it never counts
    for (const el of els.slice(0, 400)) { const cs = getComputedStyle(el); const c = bgOf(cs); if (!c) continue;
      const r = el.getBoundingClientRect(), a = r.width * r.height; if (a > area) { area = a; best = c; } }
    const pageDark = best ? lumOf(best) < 0.5 : true;                   // transparent pieces were made to sit on video → treat as dark
    flip = pageDark !== darkPal;
    const vw = innerWidth * innerHeight; K.coverage = area / vw; };
  const AR = /[؀-ۿ]/;
  const translateNode = (n) => { const t = n.nodeValue; if (!t || !/[A-Za-z]/.test(t)) return;
    const k = t.trim(); const ar = DICT[k]; if (!ar) return;
    n.nodeValue = t.replace(k, ar); const p = n.parentElement; if (p && !p.closest('code,pre')) { p.setAttribute('dir', 'rtl');
      for (let e = p.parentElement, i = 0; e && i < 3 && e !== document.body; e = e.parentElement, i++) { const tc = e.textContent; if (AR.test(tc) && !/[A-Za-z]{2,}/.test(tc)) e.setAttribute('dir', 'rtl'); else break; } } };
  const translateVars = () => { const de = document.documentElement, raw = de.getAttribute('data-composition-variables'); if (!raw) return;
    try { const vs = JSON.parse(raw); let ch = false; vs.forEach(v => { if (typeof v.default === 'string' && DICT[v.default.trim()]) { v.default = DICT[v.default.trim()]; ch = true; } });
      if (ch) de.setAttribute('data-composition-variables', JSON.stringify(vs)); } catch (e) { } };
  /* role-based neutrals for DOM (canvas keeps the flip mapping above):
     page backdrop → bg · any other opaque neutral box → surface · strong-contrast text/marks → ink (or bg on light boxes)
     · medium contrast → mut · faint lines → a hairline between box and text. Accents → acc/acc2 as above, text on them → onAcc. */
  const TEXTP = ['color', 'fill', 'stroke', 'stop-color', 'text-decoration-color', 'caret-color', 'border-top-color', 'border-right-color', 'border-bottom-color', 'border-left-color', 'outline-color'];
  let pageEl = null, pageOrig = null;
  const findPage = () => { if (pageEl !== null) return; let area = 0; pageEl = false;
    for (const el of [document.body, ...document.querySelectorAll('body *')].slice(0, 500)) { const c = bgOf(getComputedStyle(el)); if (!c) continue;
      const r = el.getBoundingClientRect(), ar = r.width * r.height; if (ar > area) { area = ar; pageEl = el; pageOrig = c; } }
    if (area < innerWidth * innerHeight * 0.5) { pageEl = false; pageOrig = null; }
    K.mono = ![...document.querySelectorAll('body *')].slice(0, 800).some(el => { const cs = getComputedStyle(el); return [cs.color, cs.backgroundColor, cs.fill, cs.stroke].some(v => { const c = parse(v); return c && c[3] > 0.2 && isChromatic(toHsl(c), c); }); }); };
  const boxOf = (el) => { for (let e = el.parentElement; e; e = e.parentElement) if (e.__khBox) return e.__khBox;
    return { orig: pageOrig || (darkPal ? [12, 14, 20, 1] : [244, 238, 228, 1]), now: P.bg, acc: false }; };
  const roleBg = (el, c) => { const hsl = toHsl(c);
    if (isChromatic(hsl, c)) { const m = accent(c, hsl); el.__khBox = { orig: c, now: m, acc: true }; return out(m, c[3]); }
    const par = boxOf(el); let now;
    const r = el.getBoundingClientRect(), small = r.width * r.height < innerWidth * innerHeight * 0.2, kp = Math.abs(lumOf(c) - lumOf(par.orig));
    const ownText = [...el.childNodes].some(n => n.nodeType === 3 && n.nodeValue.trim());
    if (el === pageEl || kp < 0.035) now = par.now;                                                // same as what is behind it
    else if (small && kp > 0.3 && !el.querySelector('*:not(br)') ) now = K.mono ? P.acc.slice(0, 3) : mix(P.surface.slice(0, 3), P.ink.slice(0, 3), Math.min(0.75, 0.25 + 0.5 * kp));   // monochrome piece: its marks take the accent   // a shape (bar, dot, chip): visible mark
    else { void ownText; const d = Math.abs(lumOf(c) - lumOf(pageOrig || par.orig)); now = d > 0.5 ? P.surface.slice(0, 3) : mix(par.now.slice(0, 3), P.surface.slice(0, 3), Math.min(1, 0.4 + d * 1.5)); }
    if (c[3] >= 0.6) el.__khBox = { orig: c, now, acc: false }; return out(now, c[3]); };
  const roleInk = (el, c) => { const hsl = toHsl(c); if (isChromatic(hsl, c)) return out(accent(c, hsl), c[3]);
    const box = el.__khBox || boxOf(el); const k = Math.abs(lumOf(c) - lumOf(box.orig));
    const bgDark = lumOf(box.now) < 0.5, strong = box.acc ? P.onAcc : (bgDark ? (darkPal ? P.ink : P.bg) : (darkPal ? P.bg : P.ink));
    const rgb = k > 0.42 ? strong.slice(0, 3) : k > 0.16 ? mix(box.now.slice(0, 3), strong.slice(0, 3), 0.55) : mix(box.now.slice(0, 3), strong.slice(0, 3), 0.16);
    return out(rgb, c[3]); };
  const apply = () => {
    if (K.recolor !== false) { decideFlip(); findPage();
      for (const el of document.querySelectorAll('body, body *')) { if (el.closest('[data-konhub-keep]')) continue;
        const tag = el.tagName; if (tag === 'IMG' || tag === 'VIDEO' || tag === 'CANVAS' || tag === 'SCRIPT' || tag === 'STYLE') continue;
        const cs = getComputedStyle(el); const memo = el.__kh || (el.__kh = {});
        const bgv = cs.backgroundColor; if (bgv && bgv !== memo.bg && !mapped.has(bgv)) { const c = parse(bgv);
          if (c && c[3] > 0) { const m = roleBg(el, c); el.style.setProperty('background-color', m, 'important'); mapped.add(m); memo.bg = getComputedStyle(el).backgroundColor; mapped.add(memo.bg); } }
        for (const p of TEXTP) { const v = cs.getPropertyValue(p); if (!v || v === memo[p] || mapped.has(v) || v === 'none') continue;
          const c = parse(v); if (!c || c[3] === 0) continue; const m = roleInk(el, c); el.style.setProperty(p, m, 'important'); mapped.add(m); memo[p] = cs.getPropertyValue(p); mapped.add(memo[p]); }
        const bi = cs.backgroundImage; if (bi && bi !== 'none' && /gradient/.test(bi) && bi !== memo.bi) { const m = mapString(bi); el.style.setProperty('background-image', m, 'important'); memo.bi = getComputedStyle(el).backgroundImage; }
      }
    }
    if (K.translate !== false && Object.keys(DICT).length) { const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n; while ((n = w.nextNode())) translateNode(n); }
  };
  window.__konhub = { apply, mapColor, palette: PAL, get flip() { return flip; } };
  if (K.translate !== false) document.addEventListener('readystatechange', () => { if (document.readyState === 'interactive') translateVars(); });
  const font = K.font || 'Cairo';
  document.addEventListener('DOMContentLoaded', () => { translateVars();
    if (K.fontOff) return; const st = document.createElement('style');
    st.textContent = (K.fontFaces || '') + `body,body :not(code):not(pre):not(kbd):not(samp):not(.material-icons):not([class*="icon"]){font-family:'${font}',sans-serif!important;letter-spacing:0!important}`;
    document.head.appendChild(st); });
})();
