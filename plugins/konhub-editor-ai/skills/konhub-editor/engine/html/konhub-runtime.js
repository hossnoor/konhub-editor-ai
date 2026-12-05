/* ═══ konhub-runtime.js — the bits of the HyperFrames player our renderers need ═══
   window.__khMount()      mounts every [data-composition-src] (sub-compositions), passing its data-variable-values
                           (merged over the sub-file's defaults, strings translated by window.KONHUB.dict) through
                           window.__hyperframes.getVariables(), runs its scripts in order, and remembers its data-start.
   window.__khSeek(t)      re-seeks sub-composition timelines at (t − their start) and shows each .clip only inside
                           [data-start, data-start + data-duration).
   Missing pictures (removed sample assets) become stand-in cards in the theme colours (window.KONHUB.palette),
   so previews never show empty frames. Real renders pass their own images, which load normally. */
(function () {
  const K = window.KONHUB || {}, PAL = K.palette || { bg: '#0C0E14', surface: '#161A24', acc: '#8B6CFF', acc2: '#2DD4BF', ink: '#F4F2EE' };
  const offsets = window.__khOffsets = window.__khOffsets || {};
  const get = (url) => { try { const x = new XMLHttpRequest(); x.open('GET', url, false); x.send(); return x.status === 0 || x.status === 200 ? x.responseText : null; } catch (e) { return null; } };
  const tr = (v) => (K.translate !== false && typeof v === 'string' && K.dict && K.dict[v.trim()] != null ? K.dict[v.trim()] : v);
  const runScripts = async (holders) => { for (const [c, o] of holders) { const n = document.createElement('script'); for (const a of o.attributes) n.setAttribute(a.name, a.value);
    if (o.src) await new Promise(r => { n.onload = n.onerror = r; c.replaceWith(n); }); else { n.textContent = o.textContent; c.replaceWith(n); } } };
  const mountOne = async (el) => {
    const src = el.getAttribute('data-composition-src'); el.removeAttribute('data-composition-src');
    const url = new URL(src, el.baseURI || location.href).href, html = get(url); if (!html) return;
    const doc = new DOMParser().parseFromString(html, 'text/html'); const de = doc.documentElement;
    let vars = {}; try { JSON.parse(de.getAttribute('data-composition-variables') || '[]').forEach(v => { vars[v.id] = tr(v.default); }); } catch (e) { }
    try { const own = JSON.parse(el.getAttribute('data-variable-values') || '{}'); for (const k in own) vars[k] = tr(own[k]); } catch (e) { }
    const tpl = doc.querySelector('template'); const frag = tpl ? document.importNode(tpl.content, true) : document.importNode(doc.body, true);
    for (const st of doc.head ? doc.head.querySelectorAll('style') : []) document.head.appendChild(document.importNode(st, true));
    const base = url.replace(/[^/]*$/, ''); frag.querySelectorAll('[src]').forEach(n => { const s = n.getAttribute('src'); if (s && !/^(https?:|data:|blob:|file:|\/)/.test(s)) n.setAttribute('src', base + s); });
    const scripts = [...frag.querySelectorAll('script')]; const holders = scripts.map(o => { const c = document.createComment('s'); o.replaceWith(c); return [c, o]; });
    const id = el.getAttribute('data-composition-id'); const before = new Set(Object.keys(window.__timelines || {}));
    el.appendChild(frag);
    const prev = window.__hyperframes; window.__hyperframes = Object.assign({}, prev || {}, { getVariables: () => vars });
    await runScripts(holders);
    window.__hyperframes = prev || window.__hyperframes;
    const start = +(el.getAttribute('data-start') || 0);
    for (const k of Object.keys(window.__timelines || {})) if (!before.has(k) || k === id) { offsets[k] = start; try { window.__timelines[k].pause(); } catch (e) { } }
  };
  window.__khMount = async () => { for (let pass = 0; pass < 4; pass++) { const els = [...document.querySelectorAll('[data-composition-src]')]; if (!els.length) break; for (const el of els) await mountOne(el); }
    fixImages(); };
  window.__khSeek = (t) => {
    const T = window.__timelines || {}; for (const k in offsets) if (T[k]) try { T[k].seek(Math.max(0, t - offsets[k]), false); } catch (e) { }
    for (const c of document.querySelectorAll('.clip[data-start]')) { const s = +c.dataset.start, d = c.dataset.duration != null ? +c.dataset.duration : 1e9; c.style.visibility = t >= s && t < s + d ? 'visible' : 'hidden'; }
  };
  /* stand-in pictures for missing sample assets */
  let n = 0; const stand = (w, h) => { const cv = document.createElement('canvas'); cv.width = Math.max(64, Math.min(1200, w || 600)); cv.height = Math.max(64, Math.min(1200, h || 600)); const X = cv.getContext('2d');
    const cols = [[PAL.acc, PAL.acc2], [PAL.acc2, PAL.surface], [PAL.surface, PAL.acc], [PAL.acc, PAL.bg]][n++ % 4];
    const g = X.createLinearGradient(0, 0, cv.width, cv.height); g.addColorStop(0, cols[0]); g.addColorStop(1, cols[1]); X.fillStyle = g; X.fillRect(0, 0, cv.width, cv.height);
    X.globalAlpha = 0.18; X.fillStyle = '#fff'; X.beginPath(); X.arc(cv.width * 0.72, cv.height * 0.3, Math.min(cv.width, cv.height) * 0.22, 0, 6.283); X.fill();
    X.beginPath(); X.moveTo(0, cv.height); X.lineTo(cv.width * 0.38, cv.height * 0.55); X.lineTo(cv.width * 0.62, cv.height * 0.78); X.lineTo(cv.width * 0.8, cv.height * 0.6); X.lineTo(cv.width, cv.height); X.fill();
    return cv.toDataURL('image/jpeg', 0.85); };
  const fixImages = () => { for (const im of document.querySelectorAll('img')) { const bad = () => { if (im.__kh) return; im.__kh = 1; im.src = stand(im.width || im.naturalWidth, im.height || im.naturalHeight); };
    if (!im.getAttribute('src')) bad(); else if (im.complete && !im.naturalWidth) bad(); else im.addEventListener('error', bad, { once: true }); } };
  window.__khFixImages = fixImages;
  document.addEventListener('DOMContentLoaded', () => setTimeout(fixImages, 0));
})();
