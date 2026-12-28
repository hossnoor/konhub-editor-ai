#!/usr/bin/env node
// Pass 2 of facecammaxxing: bundle the comp once with the job folder as its public dir, then render
// check stills or the final MP4.
//
//   node render.mjs --job <job-dir> --plan <plan.json> --still 1.2,3.4 [--out-dir <dir>]
//   node render.mjs --job <job-dir> --plan <plan.json> --out <out.mp4> [--range 0.5-3.5] [--scale 0.5] [--concurrency 4] [--crf 16]
//   [--intro]  open with the ChatRender intro (or put "intro": {"command", "description"} in the plan). With an intro,
//              --range picks the part of the clip that follows it, and --still takes i0.8 for 0.8 s into the intro.
//   A plan with "outro": {segments, labels, keyword} renders the Outro (the comment-keyword ending) instead.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';
import { bundle } from '@remotion/bundler';
import { renderMedia, renderStill, selectComposition } from '@remotion/renderer';

const here = path.dirname(fileURLToPath(import.meta.url));
const args = Object.fromEntries(process.argv.slice(2).reduce((acc, a, i, all) => {
  if (a.startsWith('--')) acc.push([a.slice(2), all[i + 1] && !all[i + 1].startsWith('--') ? all[i + 1] : 'true']);
  return acc;
}, []));
const die = (m) => { console.error(m); process.exit(1); };
if (!args.job || !args.plan) die('usage: render.mjs --job <dir> --plan <plan.json> (--still 1.2,3.4 | --out out.mp4)');

const job = path.resolve(args.job);
const track = JSON.parse(fs.readFileSync(path.join(job, 'track.json'), 'utf8'));
const IMG = /\.(jpe?g|png|webp)$/i;
const cards = fs.existsSync(path.join(job, 'thumbs')) ? fs.readdirSync(path.join(job, 'thumbs')).filter((n) => IMG.test(n)).sort().map((n) => `thumbs/${n}`) : [];
// several plans (comma-separated) share one bundle: handy for checking many effects at once
const plans = String(args.plan).split(',').map((pp, k) => {
  const raw = JSON.parse(fs.readFileSync(path.resolve(pp), 'utf8'));
  const effects = (Array.isArray(raw) ? raw : raw.effects ?? []).map((e) => ({ ...e, start: Number(e.start ?? 0), end: Math.min(Number(e.end ?? 1e9), track.duration) }));
    // image folders (images: reel cards, logos: tier-list tiles) are copied into the job, so the page can load them as static files
  effects.forEach((e, i) => ['images', 'logos'].forEach((key) => {
    if (!e[key] || typeof e[key] !== 'string' || e[key].includes('|')) return;
    const dir = path.resolve(path.dirname(path.resolve(pp)), e[key].replace(/^~(?=\/)/, os.homedir()));
    if (!fs.existsSync(dir) || !fs.statSync(dir).isDirectory()) die(`${key} folder not found: ${dir}`);
    const dst = path.join(job, key, `${k}_${i}`); fs.rmSync(dst, { recursive: true, force: true }); fs.mkdirSync(dst, { recursive: true });
    const names = fs.readdirSync(dir).filter((n) => IMG.test(n) || /\.svg$/i.test(n)).sort();
    if (!names.length) die(`no images in ${dir}`);
    names.forEach((n) => fs.copyFileSync(path.join(dir, n), path.join(dst, n)));
    e[key] = names.map((n) => `${key}/${k}_${i}/${n}`).join('|');
  }));
  // single files: a 3D model (prop-3d) and a screen image are copied in the same way; a bare model name is a GLB in the
  // job's models/ (from `fcm blender`), or one of the skill's built-in props
  effects.forEach((e, i) => ['model', 'image'].forEach((key) => {
    if (!e[key] || typeof e[key] !== 'string') return;
    if (key === 'model' && !/[./]/.test(e[key])) {
      const own = path.join(job, 'models', `${e[key]}.glb`), shipped = path.join(here, '..', 'props', `${e[key]}.glb`);
      if (fs.existsSync(own)) return;
      if (!fs.existsSync(shipped)) die(`model "${e[key]}" not found: make it with  fcm.py blender ${job} ${e[key]}  (or give a .glb path)`);
      fs.mkdirSync(path.dirname(own), { recursive: true }); fs.copyFileSync(shipped, own); return;
    }
    const src = path.resolve(path.dirname(path.resolve(pp)), e[key].replace(/^~(?=\/)/, os.homedir()));
    if (!fs.existsSync(src) || !fs.statSync(src).isFile()) die(`${key} file not found: ${src}`);
    const name = `${key}s/${k}_${i}_${path.basename(src)}`;
    fs.mkdirSync(path.join(job, `${key}s`), { recursive: true }); fs.copyFileSync(src, path.join(job, name));
    e[key] = name;
  }));
  // the ending: its segment videos (and the comment box's avatar) are copied into the job
  if (raw.outro) {
    const o = { ...raw.outro };
    fs.mkdirSync(path.join(job, 'outro'), { recursive: true });
    o.segments = o.segments.map((src, i) => {
      const abs = path.resolve(path.dirname(path.resolve(pp)), src.replace(/^~(?=\/)/, os.homedir()));
      if (!fs.existsSync(abs)) die(`outro segment not found: ${abs}`);
      const name = `outro/${i}_${path.basename(abs)}`; fs.copyFileSync(abs, path.join(job, name)); return name;
    });
    // each segment's length, so its tile can loop inside it
    o.frames = o.segments.map((name) => Number(spawnSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-count_packets',
      '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', path.join(job, name)], { encoding: 'utf8' }).stdout.trim()) || 150);
    if (!o.avatar && cards.length) o.avatar = cards[0];
    return { name: path.basename(pp).replace(/\.json$/, ''), id: 'Outro', inputProps: { track, outro: o } };
  }
  // the ChatRender intro: from the plan, or --intro (command and description then come from the first effect)
  const intro = raw.intro ? (raw.intro === true ? {} : raw.intro) : args.intro ? {} : null;
  const clip = intro && args.range ? (([a, b]) => ({ from: a, to: b }))(String(args.range).split('-').map(Number)) : null;
  return { name: path.basename(pp).replace(/\.json$/, ''), id: 'Facecam', inputProps: { track, effects, cards, hasRoom: fs.existsSync(path.join(job, 'room.mp4')), intro, clip, hdrGfx: Array.isArray(raw) ? null : (raw.hdrGfx ?? null), noPerson: Array.isArray(raw) ? false : !!raw.noPerson } };
});

const t0 = Date.now();
const secs = () => `${((Date.now() - t0) / 1000).toFixed(0)}s`;
process.stdout.write('Bundling... ');
// Hoss: خط Cairo داخل مجلد الشغل (publicDir)
fs.mkdirSync(path.join(job, 'fonts'), { recursive: true });
for (const f of fs.readdirSync(path.join(here, '..', 'fonts'))) fs.copyFileSync(path.join(here, '..', 'fonts', f), path.join(job, 'fonts', f));

// خطوط المستخدم الخاصة: ~/.konhub-editor-ai/fonts أو مجلدات خطوط الجهاز (أي ملف اسمه فيه اسم الخط)
function userFontFiles(fam) {
  const key = String(fam).toLowerCase().replace(/[\s_-]/g, ''); const out = []; const home = os.homedir();
  const walk = (d, depth = 0) => { let es = []; try { es = fs.readdirSync(d, { withFileTypes: true }); } catch (e) { return; }
    for (const e of es) { const p = path.join(d, e.name); if (e.isDirectory() && depth < 3) walk(p, depth + 1);
      else if (/\.(otf|ttf)$/i.test(e.name) && e.name.toLowerCase().replace(/[\s_-]/g, '').includes(key)) out.push(p); } };
  for (const d of [path.join(home, '.konhub-editor-ai', 'fonts'), path.join(home, 'Library', 'Fonts'), '/Library/Fonts', path.join(home, '.local', 'share', 'fonts'), path.join(home, '.fonts')]) walk(d);
  return out;
}
const fontWeightOf = (n) => /wght/.test(n) ? '100 900' : ([['Black', '900'], ['Heavy', '900'], ['ExtraBold', '800'], ['SemiBold', '600'], ['Bold', '700'], ['Medium', '500'], ['Light', '300']].find(([k]) => n.includes(k)) || [0, '400'])[1];
// خط من المكتبة (أول خطة فيها "font")
{ let fam = null; try { fam = JSON.parse(fs.readFileSync(path.resolve(String(args.plan).split(',')[0]), 'utf8')).font; } catch (e) {}
  let choice = { family: '', files: [] };
  if (fam && fam !== 'Cairo') {
    const libRoot = path.join(here, '..', '..', '..', 'fonts'); let lib = [];
    try { lib = JSON.parse(fs.readFileSync(path.join(libRoot, 'fonts.json'), 'utf8')); } catch (e) {}
    const f = lib.find((x) => x.family.toLowerCase() === String(fam).toLowerCase());
    if (f) {
      const rx = new RegExp('^' + f.files.replace(/[.+^${}()|[\]\\]/g, '\\$&').replace(/\*/g, '.*') + '$');
      const files = fs.readdirSync(path.join(libRoot, 'arabic')).filter((n) => rx.test(n));
      choice = { family: f.family, files: files.map((n) => {
        const safe = n.replace(/[\[\],]/g, '_'); fs.copyFileSync(path.join(libRoot, 'arabic', n), path.join(job, 'fonts', safe));
        const wt = /wght/.test(n) ? '100 900' : ([['Black', '900'], ['ExtraBold', '800'], ['SemiBold', '600'], ['Bold', '700'], ['Medium', '500'], ['Light', '300']].find(([k]) => n.includes(k)) || [0, '400'])[1];
        return { file: safe, weight: wt }; }) };
    } else {
      const uf = userFontFiles(fam);
      if (uf.length) choice = { family: fam, files: uf.map((fp) => { const n = path.basename(fp); const safe = n.replace(/[\[\],\s]/g, '_'); fs.copyFileSync(fp, path.join(job, 'fonts', safe)); return { file: safe, weight: fontWeightOf(n) }; }) };
      else console.log('font not found: ' + fam + ' (put its files in ~/.konhub-editor-ai/fonts/)');
    }
  }
  fs.writeFileSync(path.join(here, 'src', 'lib', 'fontchoice.generated.ts'), 'export const CHOICE: { family: string; files: { file: string; weight: string }[] } = ' + JSON.stringify(choice) + ';\nexport const ORIGINAL = ' + (process.env.HOSS_LATIN_FONTS === 'original' || (() => { try { return JSON.parse(fs.readFileSync(path.resolve(String(args.plan).split(',')[0]), 'utf8')).latinFonts === 'original'; } catch (e) { return false; } })()) + ';\n');
}
// 🎨 Konhub Look: الخطة "look" = اسم لوحة (night · dune · lime · ocean · blush) أو ألوان {acc, acc2, bg…} — الافتراضي ليل
{ let lk = null; try { lk = JSON.parse(fs.readFileSync(path.resolve(String(args.plan).split(',')[0]), 'utf8')).look; } catch (e) {}
  lk = lk || process.env.KONHUB_LOOK || 'night';
  let L = {}; try { L = JSON.parse(fs.readFileSync(path.join(here, '..', '..', '..', 'skills', 'konhub-editor', 'design', 'konhub-look.json'), 'utf8')); } catch (e) {}
  const P = L.palettes || {}; const base = Object.assign({}, P.night || { bg: '#0C0E14', surface: '#161A24', ink: '#F4F2EE', mut: '#8C90A2', acc: '#8B6CFF', acc2: '#2DD4BF', onAcc: '#FFFFFF', glow: '#8B6CFF' });
  const pal = Object.assign(base, typeof lk === 'string' ? (P[lk] || {}) : lk); delete pal.label;
  fs.writeFileSync(path.join(here, 'src', 'lib', 'look.generated.ts'), 'export const LOOK = ' + JSON.stringify(pal) + ';\n');
}
const serveUrl = await bundle({ entryPoint: path.join(here, 'src/index.ts'), publicDir: job, onProgress: () => {} });
console.log(secs());
const chromiumOptions = { gl: process.env.FCM_GL || (process.platform === 'linux' ? 'swangle' : 'angle') };   // Hoss: لينكس بلا GPU ← swangle (angle يفقد سياق WebGL)
// a Chrome of your own (offline, or a locked-down network): --browser <path> or FCM_BROWSER
const browserExecutable = args.browser ?? process.env.FCM_BROWSER ?? null;
const scale = Number(args.scale ?? 1);

if (args.still) {
  const outDir = path.resolve(args['out-dir'] ?? path.join(job, 'check'));
  fs.mkdirSync(outDir, { recursive: true });
  for (const { name, id, inputProps } of plans) {
    const composition = await selectComposition({ serveUrl, id, inputProps, chromiumOptions, browserExecutable });
    // the clip starts inside the intro's tile at RESOLVE / REF (48 / 72) of the intro
    const N = inputProps.intro ? Math.round((Math.round((inputProps.intro.seconds ?? 2.4) * composition.fps) * 48) / 72) : 0;
    const from = inputProps.clip?.from ?? 0;
    for (const tok of String(args.still).split(',')) {
      // i0.8 = 0.8 s into the intro; a plain number is clip seconds, after the intro
      const inIntro = tok.startsWith('i'), s = Number(inIntro ? tok.slice(1) : tok);
      const at = inIntro ? Math.round(s * composition.fps) : N + Math.round((s - from) * composition.fps);
      const frame = Math.min(composition.durationInFrames - 1, Math.max(0, at));
      const output = path.join(outDir, `${plans.length > 1 ? name + '_' : ''}${inIntro ? 'intro_' : ''}${s.toFixed(2)}.png`);
      await renderStill({ composition, serveUrl, output, frame, inputProps, chromiumOptions, browserExecutable, scale, imageFormat: 'png' });
      console.log('saved', output, secs());
    }
  }
} else {
  const { id, inputProps } = plans[0];
  const composition = await selectComposition({ serveUrl, id, inputProps, chromiumOptions, browserExecutable });
  // one MP4; frames = [first, last] or undefined for the whole clip. Each call opens its own browser (a long WebGL run on a CPU loses its context).
  const renderOne = (out, frames) => { let last = -1; return renderMedia({
    composition, serveUrl, codec: 'h264', outputLocation: out, inputProps, chromiumOptions, browserExecutable, scale,
    frameRange: frames,
    crf: Number(args.crf ?? 16), pixelFormat: 'yuv420p', colorSpace: 'bt709', imageFormat: 'png',   // V1.3.1: ألوان المقطع = ألوان باقي الفيديو
    concurrency: Number(args.concurrency ?? Math.max(1, Math.min(8, Math.floor(os.cpus().length / 2)))),
    muted: !track.audio || id === 'Outro',
    onProgress: ({ progress }) => { const p = Math.floor(progress * 10); if (p !== last) { last = p; console.log(`  ${p * 10}% ${secs()}`); } },
  }); };
  if (args.chunks) {
    // ⚡ --chunks <frames> --out-dir <dir>: out_0000.mp4, out_0060.mp4 … from one bundle; chunks already there are skipped, so a crash resumes
    const size = Number(args.chunks), total = composition.durationInFrames, dir = path.resolve(args['out-dir'] ?? job);
    // --parallel N: N chunks at a time, each with its own browser (one chunk alone leaves most of the CPU idle)
    const queue = []; for (let c = 0; c < total; c += size) queue.push(c);
    const lane = async () => { for (let c; (c = queue.shift()) !== undefined;) {
      const f = path.join(dir, `out_${String(c).padStart(4, '0')}.mp4`); if (fs.existsSync(f)) continue;
      const tmp = f.replace(/out_(\d+)\.mp4$/, 'part_$1.mp4'); await renderOne(tmp, [c, Math.min(total, c + size) - 1]); fs.renameSync(tmp, f); console.log('chunk', c, secs());
    } };
    await Promise.all(Array.from({ length: Math.max(1, Number(args.parallel ?? 1)) }, lane));
    process.exit(0);
  }
  const out = path.resolve(args.out ?? path.join(job, 'out.mp4'));
  await renderOne(out, args.range && !inputProps.clip ? String(args.range).split('-').map((v, i) => Math.min(composition.durationInFrames - 1, Math.max(0, Math.round(Number(v) * composition.fps) - i))) : undefined);
  console.log('Done:', out, secs());
}
