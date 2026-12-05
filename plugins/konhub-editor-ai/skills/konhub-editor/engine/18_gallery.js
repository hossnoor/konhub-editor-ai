/* ═══ 18_gallery.js — معرض مكتبة HyperFrames بالصور (Hoss V5.2) ═══
   ليش: ما تقدر تختار قطعة ما شفتها. هذا يرسم كل بلوك/مكوّن/مثال بثلاث لحظات (25٪ · 55٪ · 85٪) ← catalog/gallery/<type>/<name>.jpg
   node 18_gallery.js [--only name] [--type blocks|components|examples] [--force]
   بعدها: python3 catalog/gallery.py ← صفحات تجميعية حسب الفئة (catalog/gallery/sheets/*.jpg) */
const path = require('path'), fs = require('fs'), CDN_LOCAL = require('./html/cdn-local.js');
const REG = path.join(__dirname, 'html', 'registry'); let OUT = path.join(__dirname, '..', 'catalog', 'gallery');
const args = process.argv.slice(2), FORCE = args.includes('--force');
const ONLY = args.includes('--only') ? args[args.indexOf('--only') + 1] : null;
const TYPE = args.includes('--type') ? args[args.indexOf('--type') + 1] : null;
/* Konhub Look: كل قطعة تنرسم بألوان الثيم والخط Cairo والنص العربي (html/konhub-bridge.js) — --raw للشكل الأصلي */
if (args.includes('--out')) OUT = path.resolve(args[args.indexOf('--out') + 1]);
const RAW = args.includes('--raw'), PALK = args.includes('--palette') ? args[args.indexOf('--palette') + 1] : 'night';
const LOOK = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'design', 'konhub-look.json'), 'utf8'));
const PAL = Object.assign({}, LOOK.palettes[PALK]); delete PAL.label;
const DICT = (() => { try { return JSON.parse(fs.readFileSync(path.join(__dirname, 'html', 'registry', 'konhub-ar.json'), 'utf8')); } catch (e) { return {}; } })();
const OVR = (() => { try { return JSON.parse(fs.readFileSync(path.join(__dirname, 'html', 'registry', 'konhub-overrides.json'), 'utf8')); } catch (e) { return {}; } })();
const BRIDGE = fs.readFileSync(path.join(__dirname, 'html', 'konhub-bridge.js'), 'utf8'), RUNTIME = fs.readFileSync(path.join(__dirname, 'html', 'konhub-runtime.js'), 'utf8');
const FONTFACES = ['300', '400', '500', '700', '900'].map(w => `@font-face{font-family:'Cairo';font-weight:${w};src:url(file://${path.join(__dirname, 'fonts', 'cairo-' + w + '.ttf')})}`).join('');
const STAGE = `html{background:radial-gradient(900px 900px at 85% 12%,${PAL.glow}44,transparent 70%),radial-gradient(800px 800px at 10% 90%,${PAL.acc2}2a,transparent 70%),${PAL.bg}!important;min-height:100%}`;
const HOME = path.join(require('os').homedir(), '.konhub-editor-ai', 'node_modules');
const mod = (name, file) => { for (const b of [HOME, path.join(__dirname, 'node_modules')]) { const p = path.join(b, name, file); if (fs.existsSync(p)) return p; } return null; };
const pup = (() => { for (const p of [process.env.PUPPETEER_PATH, 'puppeteer-core', path.join(HOME, 'puppeteer-core')]) { if (!p) continue; try { return require(p); } catch (e) { } } throw new Error('puppeteer-core'); })();
const chrome = process.env.CHROME_PATH || ['/usr/bin/google-chrome', '/usr/bin/chromium', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'].find(c => fs.existsSync(c));
const items = [];
for (const t of ['blocks', 'examples', 'components']) {
  if (TYPE && TYPE !== t) continue;
  for (const n of fs.readdirSync(path.join(REG, t))) {
    const d = path.join(REG, t, n); if (!fs.statSync(d).isDirectory()) continue;
    if (ONLY && n !== ONLY) continue;
    let meta = {}; try { meta = JSON.parse(fs.readFileSync(path.join(d, 'registry-item.json'), 'utf8')); } catch (e) { }
    const html = t === 'components' ? path.join(d, 'demo.html') : (fs.readdirSync(d).find(f => f.endsWith('.html') && f !== 'demo.html') ? path.join(d, fs.readdirSync(d).find(f => f.endsWith('.html') && f !== 'demo.html')) : null);
    if (!html || !fs.existsSync(html)) continue;
    items.push({ t, n, html, meta });
  }
}
(async () => {
  const b = await pup.launch({ executablePath: chrome, headless: 'new', args: ['--no-sandbox', '--allow-file-access-from-files', '--use-gl=swiftshader', '--enable-unsafe-swiftshader'] });
  let done = 0, skip = 0, fail = [];
  for (const it of items) {
    const dir = path.join(OUT, it.t); fs.mkdirSync(dir, { recursive: true });
    const out = path.join(dir, it.n + '.jpg');
    if (!FORCE && fs.existsSync(out)) { skip++; continue; }
    const tx = fs.readFileSync(it.html, 'utf8');
    if (/shaders\.iife\.js|navigator\.gpu/.test(tx)) { fail.push(it.n + ' (WebGPU — ماك بس)'); continue; }
    const wv = (it.meta.dimensions && it.meta.dimensions.width) || 1920, hv = (it.meta.dimensions && it.meta.dimensions.height) || 1080;
    const dur = +(it.meta.duration || (tx.match(/data-duration="([\d.]+)"/) || [])[1] || 6);
    const p = await b.newPage();
    try {
      const sc = 480 / Math.max(wv, hv);
      await p.setViewport({ width: wv, height: hv, deviceScaleFactor: sc });
      await p.evaluateOnNewDocument((cfg, code) => { window.KONHUB = cfg; (0, eval)(code); }, RAW ? { off: true, palette: PAL } : Object.assign({ palette: PAL, dict: DICT, fontFaces: FONTFACES + STAGE }, OVR[it.n] || {}), RUNTIME + '\n' + BRIDGE);
      await p.setRequestInterception(true);
      p.on('request', r => { const u = r.url(); { const loc2 = CDN_LOCAL(u) || CDN_LOCAL.page(u); if (loc2) return r.respond(loc2); }
        const g = u.match(/gsap(?:@[\d.]+)?\/dist\/([\w.-]+\.js)/), lo = u.match(/lottie-web(?:@[\d.]+)?\/build\/player\/([\w.-]+\.js)/);
        const loc = g ? mod('gsap', 'dist/' + g[1]) : lo ? mod('lottie-web', 'build/player/' + lo[1]) : null;
        if (loc) return r.respond({ status: 200, contentType: 'application/javascript', body: fs.readFileSync(loc) });
        if (/^https?:/.test(u)) return r.respond(CDN_LOCAL.blocked);   // بلا نت
        r.continue(); });
      await p.goto('file://' + it.html, { waitUntil: 'load', timeout: 20000 });
      await p.evaluate(async () => {
        const tpl = document.querySelector('body > template');
        if (tpl) { const frag = document.importNode(tpl.content, true); const ss = [...frag.querySelectorAll('script')]; const hs = ss.map(o => { const c = document.createComment('s'); o.replaceWith(c); return [c, o]; });
          document.body.appendChild(frag); for (const [c, o] of hs) { const n = document.createElement('script'); for (const a of o.attributes) n.setAttribute(a.name, a.value); if (o.src) await new Promise(r => { n.onload = n.onerror = r; c.replaceWith(n); }); else { n.textContent = o.textContent; c.replaceWith(n); } } }
        if (window.__khMount) await window.__khMount(); await document.fonts.ready; await new Promise(r => setTimeout(r, 250)); const T = window.__timelines || {}; for (const k in T) try { T[k].pause(); } catch (e) { }
      });
      const shots = [];
      for (const f of [0.25, 0.55, 0.85]) {
        const tt = dur * f;
        await p.evaluate(tt => { const T = window.__timelines || {}; for (const k in T) try { T[k].seek(tt, false); } catch (e) { }
          if (typeof window.seek === 'function') window.seek(tt); for (const a of document.getAnimations()) try { a.pause(); a.currentTime = tt * 1000; } catch (e) { }
          if (window.__khSeek) window.__khSeek(tt); if (window.__konhub) window.__konhub.apply(); }, tt);
        await new Promise(r => setTimeout(r, 60));
        shots.push(await p.screenshot({ type: 'jpeg', quality: 72 }));
      }
      // ثلاث لقطات جنب بعض — نخليها لملف واحد عبر صفحة صغيرة
      const strip = await b.newPage(); const W1 = Math.round(wv * 480 / Math.max(wv, hv)), H1 = Math.round(hv * 480 / Math.max(wv, hv));
      await strip.setViewport({ width: W1 * 3 + 8, height: H1 });
      await strip.setContent(`<body style="margin:0;background:#111;display:flex;gap:4px">${shots.map(s => `<img src="data:image/jpeg;base64,${s.toString('base64')}" style="width:${W1}px;height:${H1}px">`).join('')}</body>`);
      await strip.screenshot({ path: out, type: 'jpeg', quality: 75 }); await strip.close();
      done++;
      if (done % 10 === 0) console.log('… ' + done + ' / ' + items.length);
    } catch (e) { fail.push(it.n + ' (' + String(e.message).slice(0, 60) + ')'); }
    await p.close();
  }
  console.log(`✅ معرض: ${done} جديد · ${skip} موجود · ${fail.length} ما انرسم`);
  if (fail.length) console.log('   ' + fail.slice(0, 40).join(' · '));
  await b.close(); setTimeout(() => process.exit(0), 200);
})();
