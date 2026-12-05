// 🎼 bed.mjs — موسيقى خلفية أصلية لريل كلام (V3 · محرّك الصوت من Mort1d/motion-graphics-skills · MIT)
// ⛔ بس لما المستخدم يطلب موسيقى خلفية بوضوح بهالمونتاج ومعندوش ملف (ولازم reel.json ← "music": true وإلا الريندر يتجاهلها). تطلع <work>/bg-audio.wav والريندر يخفّضها تلقائياً تحت الكلام (sidechain).
//   node bed.mjs <work> [--mood calm|warm|tech] [--bpm 92] [--key D] [--hits]
//   --hits: ضربة ناعمة + ووش على دخول كل نافذة موشن (reel.json ← motion / html)
// القاعدة: الموسيقى تحت الكلام دايماً — بلا لحن بارز، بلا كيك قوي، مستوى منخفض. كل فيديو مود/مقام/سرعة مختلفة.
import * as A from './synth/index.mjs';
import fs from 'node:fs'; import path from 'node:path';
const w = path.resolve(process.argv[2] || '.');
const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i > 0 ? process.argv[i + 1] : d; };
const caps = JSON.parse(fs.readFileSync(path.join(w, 'caps.json'), 'utf8'));
let reel = {}; try { reel = JSON.parse(fs.readFileSync(path.join(w, 'reel.json'), 'utf8')); } catch (e) { }
const mood = arg('mood', 'warm'), BPM = +arg('bpm', mood === 'tech' ? 104 : mood === 'calm' ? 84 : 92), KEY = arg('key', mood === 'tech' ? 'A' : mood === 'calm' ? 'Eb' : 'D');
const DUR = caps.total + 1.2, beat = 60 / BPM, bar = 4 * beat;
A.init({ duration: DUR, bpm: BPM, seed: (KEY.charCodeAt(0) * 7 + BPM) | 0 });
A.bus('music', { gain: -8, duck: 0.35, verb: 0.25 });
A.bus('bass', { gain: -12, duck: 0.4 });
A.bus('drums', { gain: -14 });
A.bus('fx', { gain: -10, verb: 0.2 });
const prog = { calm: ['maj7', 'm7', 'maj7', 'sus2'], warm: ['m9', 'maj7', 'm7', 'sus2'], tech: ['m7', 'm7', 'maj7', 'sus4'] }[mood];
const deg = { calm: [0, 9, 5, 7], warm: [0, 8, 3, 10], tech: [0, 5, 8, 10] }[mood];
const NOTES = ['C', 'Db', 'D', 'Eb', 'E', 'F', 'Gb', 'G', 'Ab', 'A', 'Bb', 'B'];
const root = NOTES.indexOf(KEY) < 0 ? 2 : NOTES.indexOf(KEY);
const table = []; for (let b0 = 0, i = 0; b0 * beat < DUR; b0 += 8, i++) table.push([b0, NOTES[(root + deg[i % 4]) % 12] + prog[i % 4]]);
const H = A.harmony(table, { oct: 4 });
A.automate('music', 'lp', [[0, 700], [Math.min(6, DUR), 2400]]);
for (const [b0] of table) { const t0 = b0 * beat; if (t0 >= DUR) break; A.pad(t0, Math.min(8 * beat, DUR - t0) + 0.4, A.voiceLead([H.at(b0)])[0], { type: mood === 'tech' ? 'air' : 'warm', attack: 1.0, release: 1.2, vel: 0.55 }); }
if (mood !== 'calm') {   // نبض خفيف جداً — بلا كيك
  for (const h of A.steps('..x...x...x...x.', { from: 2 * bar, to: DUR - bar })) A.hat(h.t, { decay: 0.05, vel: 0.12, pan: 0.15 });
  for (const h of A.steps('x.......x.......', { from: 2 * bar, to: DUR - bar })) A.houseBass(h.t, beat * 1.5, H.at(h.t / beat).root - 12, { vel: 0.45, bright: 0.3 });
}
if (process.argv.includes('--hits')) for (const [s] of [...(reel.motion || []), ...(reel.html || []).map(h => [h.s])]) {
  A.whoosh(s - 0.3, 0.32, { shape: 'in', f0: 300, f1: 3000, vel: 0.18 }); A.impact(s, { vel: 0.22, sub: KEY + '1', air: 0.3 }); }
A.render(path.join(w, 'bg-audio.wav'), { lufs: -14, reverb: 'room' });   // نفس مستوى أي ملف موسيقى — الريندر يخفّضه ×0.28 ويضغطه تحت الكلام
console.log(`🎼 bg-audio.wav · ${mood} · ${BPM} BPM · ${KEY} · ${DUR.toFixed(1)}ث — الريندر يخفّضها تحت الكلام تلقائياً`);
