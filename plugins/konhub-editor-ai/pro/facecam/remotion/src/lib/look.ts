/* Konhub Look for the face engine — one palette for every effect (skills/konhub-editor/design/konhub-look.json).
   render.mjs writes look.generated.ts from the plan ("look": palette name or {bg, surface, ink, mut, acc, acc2, onAcc, glow}). */
import { LOOK } from './look.generated';
export type Look = { bg: string; surface: string; ink: string; mut: string; acc: string; acc2: string; onAcc: string; glow: string };
export const K: Look = LOOK;
const hx = (h: string) => { const c = h.replace('#', ''); const f = c.length === 3 ? c.split('').map((x) => x + x).join('') : c.slice(0, 6); return [0, 2, 4].map((i) => parseInt(f.slice(i, i + 2), 16)); };
/** colour with alpha: a(K.acc, 0.4) → rgba(…) */
export const a = (h: string, al: number) => { const [r, g, b] = hx(h); return `rgba(${r},${g},${b},${al})`; };
/** mix two colours (0 → x, 1 → y) */
export const mix = (x: string, y: string, k: number) => { const A = hx(x), B = hx(y); return '#' + A.map((v, i) => Math.round(v + (B[i] - v) * k).toString(16).padStart(2, '0')).join(''); };
/** n steps from acc to acc2 (tiers, series) */
export const ramp = (n: number) => Array.from({ length: n }, (_, i) => mix(K.acc, K.acc2, n > 1 ? i / (n - 1) : 0));
export const dark = () => { const [r, g, b] = hx(K.bg); return 0.3 * r + 0.59 * g + 0.11 * b < 140; };
