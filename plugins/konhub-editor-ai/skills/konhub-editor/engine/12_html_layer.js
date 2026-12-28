/* ═══ 12_html_layer.js — يرسم مشاهد HTML + GSAP (أو بلوكات HyperFrames) كصور شفافة فريم فريم (V3) ═══
   node 12_html_layer.js <work>                 ← كل المشاهد (يتخطّى الجاهز لو ما تغيّر الملف)
   node 12_html_layer.js <work> --force         ← من الصفر
   node 12_html_layer.js <work> --at 4.6 12.3   ← بس الفريمات اللي تحتاجها المعاينة
   node 12_html_layer.js <work> --only saving   ← مشهد واحد
   العقد مع المشهد (نفس عقد HyperFrames): كل timeline من GSAP مسجّل بـ window.__timelines[id] (أو window.TL) ويكون paused —
   نحن نقدّمه للزمن بأنفسنا: t المشهد = الزمن بالفيديو − s. ويدعم: أنيميشن CSS (Web Animations) · window.seek(t) · لوتي (HL.lottie).
   ما يحتاج نت: روابط GSAP وlottie من CDN تنخدم من ~/.konhub-editor-ai/node_modules، وخطوط قوقل تنقفل (الخط محقون). */
const path = require('path'), fs = require('fs'), CDN_LOCAL = require('./html/cdn-local.js'), crypto = require('crypto');
const W = path.resolve(process.argv[2]) + path.sep;
const args = process.argv.slice(3), FORCE = args.includes('--force');
const AT = args.includes('--at') ? args.slice(args.indexOf('--at') + 1).filter(a => !a.startsWith('--')).map(Number) : null;
const ONLY = args.includes('--only') ? args[args.indexOf('--only') + 1] : null;
const FPS = 30, PANEL = { x: 130, y: 265, w: 820, h: 355 };
const J = (f, d) => { try { return JSON.parse(fs.readFileSync(W + f, 'utf8')); } catch (e) { return d; } };
const REEL = J('reel.json', {}), THEME = J('theme.json', {}), CAPS = J('caps.json', { cards: [] });
/* ⚡ V1.10: البصمة صارت تشمل الثيم والكلمات والمحرّك، فالمشهد اللي ما تغيّر ما ينعاد رسمه */
const ENGINE_FP = [__filename, ...['konhub-runtime.js', 'konhub-bridge.js', 'registry/konhub-ar.json'].map(f => path.join(__dirname, 'html', f)), path.join(__dirname, '..', 'design', 'konhub-look.json')]
  .map(f => { try { return crypto.createHash('sha1').update(fs.readFileSync(f)).digest('hex'); } catch (e) { return ''; } }).join('')
  + (function walk(d) { let o = ''; try { for (const e of fs.readdirSync(d, { withFileTypes: true }).sort((a, b) => a.name < b.name ? -1 : 1)) { const f = path.join(d, e.name);
      if (e.isDirectory()) o += walk(f); else if (!/\.html$/.test(e.name)) { const s = fs.statSync(f); o += e.name + s.size + s.mtimeMs; } } } catch (e) { } return o; })(W + 'html');   // صور وملفات المشاهد
const LIST = (REEL.html || []).map(h => Object.assign({ box: 'panel' }, h)).filter(h => !ONLY || h.id === ONLY);
if (!LIST.length) { console.log('ما فيه مشاهد HTML (reel.json ← html)'); process.exit(0); }
const mb = REEL.motionBlur === false ? null : Object.assign({ samples: 4, shutter: 180 }, (REEL.motionBlur && typeof REEL.motionBlur === 'object') ? REEL.motionBlur : {});
const K = mb ? Math.max(1, Math.min(16, mb.samples | 0)) : 1, span = mb ? mb.shutter / 360 / FPS : 0;
const subT = (i, k) => i / FPS + (K > 1 ? ((k + 0.5) / K - 0.5) * span : 0);

const HOME = path.join(require('os').homedir(), '.konhub-editor-ai', 'node_modules');
const mod = (name, file) => { for (const b of [HOME, path.join(process.cwd(), 'node_modules'), path.join(__dirname, 'node_modules')]) { const p = path.join(b, name, file); if (fs.existsSync(p)) return p; } return null; };
function resolvePuppeteer() { for (const p of [process.env.PUPPETEER_PATH, 'puppeteer-core', 'puppeteer', path.join(HOME, 'puppeteer-core')]) { if (!p) continue; try { return require(p); } catch (e) { } } throw new Error('ما لقيت puppeteer-core — شغّل setup.sh'); }
function findChrome() { if (process.env.CHROME_PATH) return process.env.CHROME_PATH;
  for (const c of ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser',
    (process.env.ProgramFiles || 'C:/Program Files') + '/Google/Chrome/Application/chrome.exe', (process.env.LOCALAPPDATA || '') + '/Google/Chrome/Application/chrome.exe'])
    if (c && fs.existsSync(c)) return c; throw new Error('ما لقيت كروم — حدّد CHROME_PATH'); }

/* توقيت الكلمات: W(جملة, كلمة) بنفس ترقيم W_ بالمحرّك (من صفر، مثل caps.json) — بالثواني من بداية المشهد */
const WORDS = (CAPS.cards || []).map(c => (c.w || []).map(x => ({ t: x.t, s: x.s, e: x.e })));
const fileURL = p => require('url').pathToFileURL(p).href;
const FONTS = ['300', '400', '500', '700', '900'].map(w => `@font-face{font-family:'Cairo';font-weight:${w};src:url(${fileURL(W + 'fonts/cairo-' + w + '.ttf')})}`).join('')
  + `@font-face{font-family:'Cairo';font-weight:600;src:url(${fileURL(W + 'fonts/cairo-500.ttf')})}@font-face{font-family:'Cairo';font-weight:800;src:url(${fileURL(W + 'fonts/cairo-700.ttf')})}`;

(async () => {
  const puppeteer = resolvePuppeteer();
  const b = await puppeteer.launch({ executablePath: findChrome(), headless: 'new',
    args: ['--no-sandbox', '--allow-file-access-from-files', '--font-render-hinting=none', '--force-color-profile=srgb', '--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--enable-unsafe-webgpu', '--enable-features=Vulkan,WebGPU'] /* بلوكات الشيدرز (WebGPU) تشتغل على الماك؛ بالسحابة ما فيه WebGPU غالباً */ });
  const manifest = J('hl.json', {}); let total = 0;
  for (const h of LIST) {
    const src = W + (h.file || ('html/' + h.id + '.html'));
    if (!fs.existsSync(src)) { console.log('❌ ما لقيت ' + src); process.exitCode = 1; continue; }
    /* 🍎 بلوكات الشيدرز (WebGPU) — بس على ماك المستخدم. على أي جهاز ثاني (السحابة/لينكس/ويندوز) ترفض بدل ما تطلع فاضية أو مكسورة */
    { const tx = fs.readFileSync(src, 'utf8'); if ((/shaders\.iife\.js|navigator\.gpu/.test(tx)) && process.platform !== 'darwin') {
        console.log('❌ ' + h.id + ': بلوك شيدرز (WebGPU) — يشتغل على جهاز ماك بس، وهالشغل مو على ماك. بدّله ببلوك ثاني أو مشهد Canvas.'); process.exitCode = 1; continue; } }
    /* V4: box "area" = مساحة الرسم الحرة لتخطيط النافذة اللي فيها المشهد (نفس جدول AREA بـhoss.js) */
    const AREA = { card: null, headout: [105, 300, 870, 330], cutout: [60, 300, 960, 560], full: [60, 300, 960, 1180], lower: [60, 300, 960, 740] };
    let bx = h.box;
    if (bx === 'area') { const m = (REEL.motion || []).map(m => Array.isArray(m) ? { s: +m[0], e: +m[1], lay: m[2] || 'card' } : { s: +m.s, e: +m.e, lay: m.layout || 'card' }).find(m => h.s + 0.1 >= m.s - 0.05 && h.s + 0.1 <= m.e + 0.05);
      if (!m || m.lay === 'behind') { console.log('❌ ' + h.id + ': box "area" بدون نافذة موشن تغطيه'); process.exitCode = 1; continue; }
      bx = m.lay === 'card' ? 'panel' : AREA[m.lay]; }
    const box = bx === 'panel' ? PANEL : bx === 'full' ? { x: 0, y: 0, w: 1080, h: 1920 } : { x: bx[0], y: bx[1], w: bx[2], h: bx[3] };
    const dpr = h.dpr || (box.w * box.h < 600000 ? 2 : 1);           // لوحة صغيرة = دقة مضاعفة (أحد بعد تكبير 1.06)
    const hash = crypto.createHash('sha1').update(fs.readFileSync(src)).update(JSON.stringify([h, K, span, dpr, THEME, WORDS])).update(ENGINE_FP).digest('hex');
    const dir = W + 'hl/' + h.id + '/'; fs.mkdirSync(dir, { recursive: true });
    if (FORCE || manifest[h.id] !== hash) { for (const f of fs.readdirSync(dir)) fs.unlinkSync(dir + f); }
    const p = await b.newPage();
    const errs = new Set(); p.on('pageerror', e => errs.add(e.message)); p.on('console', m => { if (m.type() === 'error') errs.add(m.text()); });
    await p.setViewport({ width: box.w, height: box.h, deviceScaleFactor: dpr });
    await p.setRequestInterception(true);
    p.on('request', r => { const u = r.url(); { const loc2 = CDN_LOCAL(u) || CDN_LOCAL.page(u); if (loc2) return r.respond(loc2); }
      const g = u.match(/gsap(?:@[\d.]+)?\/dist\/([\w.-]+\.js)/), lo = u.match(/lottie-web(?:@[\d.]+)?\/build\/player\/([\w.-]+\.js)/) || u.match(/\/(lottie(?:_light)?(?:\.min)?\.js)$/);
      const loc = g ? mod('gsap', 'dist/' + g[1]) : lo ? mod('lottie-web', 'build/player/' + lo[1]) : null;
      if (loc) return r.respond({ status: 200, contentType: 'application/javascript', body: fs.readFileSync(loc) });
      if (/fonts\.(googleapis|gstatic)\.com/.test(u)) return r.respond({ status: 200, contentType: 'text/css', body: '' });
      /* مكتبة الشيدرز المشتركة لبلوكات HyperFrames (نسخة وحدة بالبلاقن بدل 30 نسخة) */
      if (u.startsWith('file:') && /shaders\.iife\.js$/.test(u)) { const fp = decodeURIComponent(new URL(u).pathname); if (!fs.existsSync(fp)) { const sh = path.join(__dirname, 'html', 'registry', '_shared', 'shaders.iife.js'); if (fs.existsSync(sh)) return r.respond({ status: 200, contentType: 'application/javascript', body: fs.readFileSync(sh) }); } }
      r.continue(); });
    const tok = { keepFont: !!h.keepFont, rtl: h.rtl, acc: THEME.acc || '#4D8BFF', acc2: THEME.acc2 || null, bg: THEME.bg || '#0B0B0C', ink: '#FFFFFF', cap: THEME.cap || null, font: THEME.font || 'Cairo', w: box.w, h: box.h };
    const words = WORDS.map(c => c.map(x => ({ t: x.t, s: +(x.s - h.s).toFixed(3), e: +(x.e - h.s).toFixed(3) })));
    await p.evaluateOnNewDocument((tok, words, FONTS, vars) => {
      window.HOSS = tok; window.WORDS = words;
      if (vars) { window.__hfVariables = vars; window.__hyperframes = Object.assign(window.__hyperframes || {}, { getVariables: () => vars }); }   // V5.4: متغيرات البلوكات (نصوص عربية…)
      window.W = (i, j) => { const c = words[i]; if (!c) throw new Error('W(' + i + ',' + j + '): ما فيه جملة ' + i); const x = c[j]; if (!x) throw new Error('W(' + i + ',' + j + '): ما فيه كلمة ' + j); return x.s; };   // نفس W_ بالكانفس: الجملة والكلمة من صفر
      window.HL = { lottie: [], add(anim) { this.lottie.push(anim); return anim; } };
      /* عدّاد حاد تحت البلور: countAt(بداية, مدة, من, إلى) يرجع القيمة عند نص الفريم — استخدمه داخل window.onFrame(t) لتحديث النص */
      window.countAt = (s, d, a, b) => { const k = Math.min(1, Math.max(0, ((window.FRAME_T || 0) - s) / d)); return a + (b - a) * (1 - Math.pow(1 - k, 3)); };
      document.addEventListener('DOMContentLoaded', () => { const st = document.createElement('style');
        st.textContent = FONTS + `:root{--h-acc:${tok.acc};--h-acc2:${tok.acc2 || tok.acc};--h-bg:${tok.bg};--h-ink:${tok.ink};--h-font:'${tok.font}',sans-serif;--mk-font:'${tok.font}',sans-serif;--mk-accent:${tok.acc};--mk-accent-dark:${tok.acc};--mk-ink-dark:#fff}html,body{background:transparent!important}[data-composition-id]{--mk-font:'${tok.font}',sans-serif!important;--mk-accent:${tok.acc}!important;--mk-accent-dark:${tok.acc}!important;--accent:${tok.acc}!important;--brand:${tok.acc}!important;--violet:${tok.acc}!important;--fg:#fff!important;--font:'${tok.font}',sans-serif!important;font-family:'${tok.font}',sans-serif}${tok.keepFont?'':`[data-composition-id] :not(code):not(pre):not(kbd):not(samp){font-family:'${tok.font}',sans-serif!important}`}${tok.rtl===false?'':'body [data-composition-id]{direction:rtl}'}`;
        document.head.prepend(st); });
    }, tok, words, FONTS, h.vars || null);
    /* Konhub Look (html/konhub-bridge.js): ألوان الثيم بالأدوار + Cairo + النص العربي من konhub-ar.json — h.konhub:false يطفيه للقطعة */
    if (h.konhub !== false) {
      const look = (() => { try { return JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'design', 'konhub-look.json'), 'utf8')); } catch (e) { return { palettes: {} }; } })();
      const base = Object.assign({}, look.palettes[THEME.look || 'night'] || {}); delete base.label;
      const pal = Object.assign(base, { acc: THEME.acc || base.acc, acc2: THEME.acc2 || THEME.acc || base.acc2, bg: THEME.bg || base.bg }, THEME.surface ? { surface: THEME.surface } : {}, THEME.ink ? { ink: THEME.ink } : {});
      const dict = (() => { try { return JSON.parse(fs.readFileSync(path.join(__dirname, 'html', 'registry', 'konhub-ar.json'), 'utf8')); } catch (e) { return {}; } })();
      await p.evaluateOnNewDocument((cfg, code) => { window.KONHUB = cfg; (0, eval)(code); }, { palette: pal, dict: Object.assign(dict, h.dict || {}), fontOff: true, recolor: h.recolor !== false, translate: h.translate !== false },
        fs.readFileSync(path.join(__dirname, 'html', 'konhub-runtime.js'), 'utf8') + '\n' + fs.readFileSync(path.join(__dirname, 'html', 'konhub-bridge.js'), 'utf8'));
    } else await p.evaluateOnNewDocument((code) => { window.KONHUB = { off: true }; (0, eval)(code); }, fs.readFileSync(path.join(__dirname, 'html', 'konhub-runtime.js'), 'utf8'));
    await p.goto(fileURL(src), { waitUntil: 'networkidle0', timeout: 60000 });
    /* مكوّن HyperFrames (components/*): القالب داخل <template> ومتغيراته بـdata-composition-variables — نركّبه بأنفسنا
       ونعطيه متغيراته (الافتراضي + h.vars) عبر window.__hyperframes.getVariables() مثل مشغّلهم */
    await p.evaluate(async (vars) => {
      const tpl = document.querySelector('body > template'); if (!tpl) return;
      let defs = {}; try { JSON.parse(document.documentElement.getAttribute('data-composition-variables') || '[]').forEach(v => { defs[v.id] = v.default; }); } catch (e) { }
      const all = Object.assign(defs, vars || {}); window.__hyperframes = Object.assign(window.__hyperframes || {}, { getVariables: () => all });
      const frag = document.importNode(tpl.content, true), scripts = [...frag.querySelectorAll('script')];
      const holders = scripts.map(o => { const c = document.createComment('s'); o.replaceWith(c); return [c, o]; });
      document.body.appendChild(frag);
      for (const [c, o] of holders) { const n = document.createElement('script'); for (const a of o.attributes) n.setAttribute(a.name, a.value);
        if (o.src) await new Promise(r => { n.onload = n.onerror = r; c.replaceWith(n); }); else { n.textContent = o.textContent; c.replaceWith(n); } }
      const root = document.querySelector('body [data-composition-id]'); if (root) Object.assign(root.style, { position: 'absolute', inset: '0' });
    }, h.vars || null);
    await p.evaluate(async () => { if (window.__khMount) await window.__khMount(); });
    await p.evaluate(async (fit) => {
      await document.fonts.ready; await Promise.all(['400', '500', '700', '900'].map(w => document.fonts.load(w + ' 60px Cairo', 'عربي 123')));
      await Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; })));
      /* بلوك HyperFrames بمقاس ثاني (1920×1080 مثلاً) ← يتصغّر/يتوسّط داخل الصندوق */
      const root = document.querySelector('body [data-composition-id][data-width]');
      if (root && fit !== false) { const rw = +root.dataset.width || root.offsetWidth, rh = +root.dataset.height || root.offsetHeight;
        if (rw && rh && (Math.abs(rw - innerWidth) > 2 || Math.abs(rh - innerHeight) > 2)) { const s = Math.min(innerWidth / rw, innerHeight / rh);
          Object.assign(root.style, { position: 'absolute', left: ((innerWidth - rw * s) / 2) + 'px', top: ((innerHeight - rh * s) / 2) + 'px', transformOrigin: '0 0', transform: 'scale(' + s + ')' }); } }
      const T = window.__timelines || {}; for (const k in T) try { T[k].pause(); } catch (e) { }
      if (window.TL) try { window.TL.pause(); } catch (e) { }
    }, h.fit);
    let frames = [];
    const i0 = Math.max(0, Math.floor((h.s - 0.05) * FPS)), i1 = Math.ceil((h.e + 0.05) * FPS);
    if (AT) frames = [...new Set(AT.filter(t => t >= h.s - 0.05 && t <= h.e + 0.05).map(t => Math.round(t * FPS)))];
    else for (let i = i0; i <= i1; i++) frames.push(i);
    let n = 0;
    for (const i of frames) for (let k = 0; k < K; k++) {
      const f = dir + String(i).padStart(5, '0') + '_' + k + '.webp'; if (fs.existsSync(f)) continue;
      const tt = Math.max(0, subT(i, k) - h.s + (h.t0 || 0));
      const tc = Math.max(0, i / FPS - h.s + (h.t0 || 0));
      await p.evaluate((tt, tc) => { window.FRAME_T = tc;   // V4: زمن نص الفريم للأرقام اللي تعدّ (countAt) — تبقى حادة تحت البلور
        const T = window.__timelines || {}; for (const k in T) try { T[k].seek(tt, false); } catch (e) { }
        if (window.TL) try { window.TL.seek(tt, false); } catch (e) { }
        if (typeof window.seek === 'function') window.seek(tt);
        for (const a of document.getAnimations()) try { a.pause(); a.currentTime = tt * 1000; } catch (e) { }
        for (const a of (window.HL.lottie || [])) try { a.goToAndStop(tt * 1000, false); } catch (e) { }
        if (typeof window.onFrame === 'function') window.onFrame(tc);
        if (window.__khSeek) window.__khSeek(tt);
        if (window.__konhub) window.__konhub.apply();
      }, tt, tc);
      const d = await p.screenshot({ type: 'webp', quality: 92, omitBackground: true, clip: { x: 0, y: 0, width: box.w, height: box.h } });
      fs.writeFileSync(f, d); n++;
    }
    if (errs.size) console.log('⚠️ ' + h.id + ': ' + [...errs].slice(0, 3).join(' | '));
    manifest[h.id] = hash; total += n; await p.close();
    console.log('🎬 ' + h.id + ' (' + h.s + '–' + h.e + 'ث · ' + (h.box === 'panel' ? 'لوحة الموشن' : h.box === 'full' ? 'الشاشة كاملة' : 'صندوق') + ') ← ' + n + ' صورة' + (K > 1 ? ' (' + K + ' لقطات/فريم للبلور)' : ''));
  }
  fs.writeFileSync(W + 'hl.json', JSON.stringify(manifest));
  await b.close(); setTimeout(() => process.exit(process.exitCode || 0), 200);
})();
