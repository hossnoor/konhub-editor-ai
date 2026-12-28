import React from 'react';
import { clamp, e, FxCtx, FxDef, lerp, opt, str } from '../lib/core';
import { FONT } from '../lib/fonts';
import { K, a as ka, mix } from '../lib/look';

// Studio Light — glass that *is* the data, lit from inside. No containers: the steps, the tube, the words are the glass.
// Language: thin luminous edges, translucent frosted bodies, one warm accent light (K.acc, picked from the room), soft bloom,
// motion that builds on the spoken word (marks = effect-local seconds of the words), exits that dim like a light switching off.
// Zones for close framing: around/behind the head (Behind layer — the head covers it), beside the head, and the chest (Front).

const marks = (c: FxCtx, d: number[]) => {
  const v = c.o.marks;
  if (Array.isArray(v)) return v.map(Number);
  if (typeof v === 'string' && v) return v.split('|').map(Number);
  return d;
};
const outK = (c: FxCtx, dur = 0.45) => 1 - e('power2.inOut', c.t, c.d - dur, dur);
const warm = () => K.acc;
const SAFE = { top: 305, bottom: 1474, side: 62, sideLow: 205 };   // 9:16 platform-safe (px at 1080×1920)

/** frosted glass body with a luminous top edge — the base material */
const glassBody = (lit: number, r = 18): React.CSSProperties => ({
  borderRadius: r,
  background: `linear-gradient(180deg, ${ka(mix('#ffffff', warm(), 0.25), 0.34 + 0.26 * lit)} 0%, rgba(255,255,255,${0.1 + 0.06 * lit}) 46%, ${ka(warm(), 0.1 + 0.22 * lit)} 100%)`,
  backdropFilter: 'blur(22px) saturate(180%) brightness(1.15)', WebkitBackdropFilter: 'blur(22px) saturate(180%) brightness(1.15)',
  border: '1.5px solid rgba(255,255,255,0.42)',
  borderTop: `3px solid ${mix('#ffffff', warm(), 0.3 * lit)}`,
  boxShadow: `0 0 ${24 + 50 * lit}px ${ka(warm(), 0.25 + 0.45 * lit)}, inset 0 2px 0 rgba(255,255,255,0.7), inset 0 -12px 24px ${ka(warm(), 0.25 * lit)}, 0 20px 44px rgba(0,0,0,0.35)`,
});

// ───────────────── halo-pulse: one light ring behind the head per spoken word (rising brightness) ─────────────────
const HaloPulse: React.FC<{ c: FxCtx }> = ({ c }) => {
  const m = marks(c, [0, 0.4, 1.0]);
  const { face } = c; const out = outK(c, 0.3);
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: out }}>
      {m.map((t0, i) => {
        const k = clamp((c.t - t0) / 1.25); if (c.t < t0) return null;
        const r = face.w * lerp(0.5, 0.78 + 0.07 * i, e('expo.out', k, 0, 1));
        const al = (0.65 + 0.2 * i) * (1 - e('power2.in', k, 0.3, 0.7));
        return <div key={i} style={{
          position: 'absolute', left: face.x - r, top: face.y - r * 1.06, width: r * 2, height: r * 2.12, borderRadius: '50%',
          border: `${3 + i * 1.2}px solid ${ka(mix('#ffffff', warm(), 0.45), al)}`,
          boxShadow: `0 0 ${24 + 14 * i}px ${ka(warm(), 0.5 * al)}, inset 0 0 ${22 + 10 * i}px ${ka(warm(), 0.3 * al)}`,
        }} />;
      })}
      {/* steady soft glow that grows with each word */}
      <div style={{ position: 'absolute', left: face.x - face.w * 1.3, top: face.y - face.w * 1.45, width: face.w * 2.6, height: face.w * 2.6, borderRadius: '50%',
        background: `radial-gradient(closest-side, ${ka(warm(), 0.16 * m.filter((t0) => c.t >= t0).length / m.length)}, transparent)` }} />
    </div>
  );
};

// ───────────────── light-steps: a glass staircase that builds one step per word (RTL: climbs right → left) ─────────────────
const LightSteps: React.FC<{ c: FxCtx }> = ({ c }) => {
  const m = marks(c, [0, 0.6, 1.2, 1.8]); const n = m.length;
  const { t, face } = c; const out = outK(c);
  const side = str(c, 'side', 'left');
  const tread = opt(c, 'tread', 62), riser = opt(c, 'riser', 110);
  const W_ = n * tread + 14, H_ = n * riser;
  const bottom = Math.min(836, face.y + face.w * 0.48);
  const x0 = side === 'left' ? clamp(face.x - face.w * 0.72 - W_, SAFE.side + 4, 1020 - W_) : clamp(face.x + face.w * 0.72, SAFE.side, 1020 - W_);
  const y0 = Math.max(SAFE.top + 20, bottom - H_);
  // profile in local coords: climbs toward the outer edge (left side → climbs left, RTL)
  const dir = side === 'left' ? -1 : 1;
  const px = (i: number) => (side === 'left' ? W_ - i * tread : i * tread);
  const pts: [number, number][] = [[px(0) - dir * 14, H_]];
  for (let i = 0; i < n; i++) { pts.push([px(i), H_ - i * riser]); pts.push([px(i), H_ - (i + 1) * riser]); pts.push([px(i + 1), H_ - (i + 1) * riser]); }
  // how much of the light line is drawn: each word draws one more step
  const prog = m.reduce((acc, t0, i) => acc + e('power3.out', t, t0, 0.42) * (i < n ? 1 : 0), 0);
  const upto = Math.min(pts.length - 1, Math.floor(prog) * 3 + (prog % 1) * 3);
  const shown: [number, number][] = [];
  for (let j = 0; j <= Math.floor(upto); j++) shown.push(pts[j]);
  if (upto % 1 > 0 && Math.ceil(upto) < pts.length) {
    const a = pts[Math.floor(upto)], b = pts[Math.ceil(upto)], f = upto % 1; shown.push([lerp(a[0], b[0], f), lerp(a[1], b[1], f)]);
  }
  const d = shown.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(' ');
  const cur = m.filter((t0) => t >= t0).length - 1;
  const orb = cur < 0 ? null : (() => {
    const k = clamp((t - m[cur]) / 0.38), kk = e('power2.out', k, 0, 1);
    const from = cur > 0 ? [ (px(cur - 1) + px(cur)) / 2, H_ - cur * riser ] : [px(0) - dir * 30, H_];
    const to = [(px(cur) + px(cur + 1)) / 2, H_ - (cur + 1) * riser];
    return { x: lerp(from[0], to[0], kk), y: lerp(from[1], to[1], kk) - 20 - Math.sin(Math.PI * k) * 40 };
  })();
  const glow = mix('#ffffff', warm(), 0.42);
  return (
    <div style={{ position: 'absolute', left: x0, top: y0, width: W_, height: H_, opacity: out, overflow: 'visible' }}>
      <div style={{ position: 'absolute', inset: -70, borderRadius: '45%', background: `radial-gradient(closest-side, ${ka(warm(), 0.22 * (cur + 1) / n)}, transparent)` }} />
      {Array.from({ length: n }, (_, i) => {
        const k = e('expo.out', t, m[i], 0.5); if (t < m[i] - 0.02) return null;
        const lit = i === cur ? 1 : 0.5, x = Math.min(px(i), px(i + 1)), y = H_ - (i + 1) * riser;
        return <div key={i} style={{ position: 'absolute', left: x - 6, top: y + 2 + (1 - k) * 20, width: tread + 12, height: 22, opacity: k, ...glassBody(lit, 8),
          borderTop: 'none' }} />;
      })}
      <svg width={W_} height={H_} style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible' }}>
        <path d={d} fill="none" stroke={ka(warm(), 0.55)} strokeWidth={16} strokeLinejoin="round" strokeLinecap="round" style={{ filter: 'blur(9px)' }} />
        <path d={d} fill="none" stroke={glow} strokeWidth={4.5} strokeLinejoin="round" strokeLinecap="round" />
        <path d={d} fill="none" stroke="#ffffff" strokeWidth={1.6} strokeLinejoin="round" strokeLinecap="round" />
      </svg>
      {orb && <div style={{ position: 'absolute', left: orb.x - 19, top: orb.y - 19, width: 38, height: 38, borderRadius: '50%',
        background: `radial-gradient(circle, #fff 0%, ${glow} 42%, ${ka(warm(), 0)} 72%)`, boxShadow: `0 0 48px 16px ${ka(warm(), 0.62)}` }} />}
    </div>
  );
};

// ───────────────── light-tube: a vertical glass tube beside the head, filled with light from "now" to "in a year" ─────────────────
const LightTube: React.FC<{ c: FxCtx }> = ({ c }) => {
  const [mA, mB] = marks(c, [0.4, 1.6]); const { t, face } = c; const out = outK(c);
  const side = str(c, 'side', 'right');
  const tw = 88, top = Math.max(SAFE.top + 20, face.top - 10), bot = Math.min(840 - 20, face.y + face.w * 0.75);
  const x = side === 'right' ? Math.min(1020 - tw - 8, face.x + face.w * 0.95) : Math.max(SAFE.side + 8, face.x - face.w * 0.95 - tw);
  const appear = e('expo.out', t, 0, 0.5);
  const lowF = 0.22, highF = 0.9;
  const f = t < mA ? 0 : t < mB ? lowF * e('power3.out', t, mA, 0.6) : lerp(lowF, highF, e('power3.inOut', t, mB, 1.0));
  const H = bot - top, fy = bot - H * f;
  const label = (txt: string, y: number, al: number, big = false) => (
    <div style={{ position: 'absolute', top: y - (big ? 26 : 20), ...(side === 'right' ? { right: 1080 - (x - 16) } : { left: x + tw + 16 }),
      direction: 'rtl', whiteSpace: 'nowrap', fontSize: big ? 46 : 34, fontWeight: big ? 700 : 500, color: '#fff', opacity: al,
      textShadow: `0 0 18px ${ka(warm(), 0.8 * al)}, 0 2px 10px rgba(0,0,0,0.5)`,
      } as React.CSSProperties}>{txt}</div>
  );
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: out * appear, fontFamily: FONT.ui }}>
      <div style={{ position: 'absolute', left: x, top, width: tw, height: H, ...glassBody(0.3, tw / 2), borderTop: '1.2px solid rgba(255,255,255,0.4)' }} />
      {/* the light inside */}
      <div style={{ position: 'absolute', left: x + 9, width: tw - 18, top: fy, height: Math.max(0, bot - fy - 9), borderRadius: (tw - 18) / 2,
        background: `linear-gradient(0deg, ${ka(warm(), 0.55)}, ${mix('#ffffff', warm(), 0.35)})`, boxShadow: `0 0 34px ${ka(warm(), 0.75)}` }} />
      {f > 0 && <div style={{ position: 'absolute', left: x + tw / 2 - 11, top: fy - 11, width: 22, height: 22, borderRadius: '50%', background: '#fff', boxShadow: `0 0 26px 6px ${ka(warm(), 0.8)}` }} />}
      {label(str(c, 'low', 'اليوم'), bot - H * lowF, t >= mA ? e('power2.out', t, mA, 0.4) * (t >= mB ? 0.55 : 1) : 0)}
      {label(str(c, 'high', 'بعد سنة'), bot - H * highF, t >= mB ? e('power2.out', t, mB + 0.6, 0.5) : 0, true)}
    </div>
  );
};

// ───────────────── light-words: glass words in an arc around the head; each one switches off on its word ─────────────────
const LightWords: React.FC<{ c: FxCtx }> = ({ c }) => {
  const words = String(c.o.words ?? 'التغيير|الابتكار|التحسين').split('|');
  const off = marks(c, [0.3, 1.3, 2.2]); const { t, face } = c; const out = outK(c, 0.4);
  const fs = opt(c, 'size', 58); const side = str(c, 'side', 'right');
  const right = side === 'right' ? 1080 - 1016 : null; const left = side === 'left' ? SAFE.side + 4 : null;
  const y0 = Math.max(SAFE.top + 30, face.top + 10), gapY = fs * 1.75;
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: out, fontFamily: FONT.ui }}>
      {words.slice(0, 3).map((w, i) => {
        const inK = e('expo.out', t, 0.1 * i, 0.55);
        const offK = e('power2.inOut', t, off[i] ?? 99, 0.4);
        const flick = offK > 0 && offK < 0.7 ? 0.6 + 0.4 * Math.abs(Math.sin(t * 70)) : 1;   // a short flicker as it dies
        const lit = (1 - offK) * flick;
        return <div key={i} style={{ position: 'absolute', ...(right !== null ? { right } : { left: left! }), top: y0 + i * gapY,
          transform: `translateX(${(1 - inK) * (side === 'right' ? 40 : -40)}px)`, direction: 'rtl', whiteSpace: 'nowrap', fontSize: fs, fontWeight: 700,
          opacity: inK * (0.3 + 0.7 * lit), color: lit > 0.05 ? '#ffffff' : 'rgba(255,255,255,0.75)',
          textShadow: `0 0 ${16 * lit}px ${ka(warm(), 0.9 * lit)}, 0 0 ${44 * lit}px ${ka(warm(), 0.5 * lit)}, 0 2px 10px rgba(0,0,0,0.45)`,
          filter: `saturate(${0.3 + 0.7 * lit})` }}>
          {w}
          {/* glass underline that dies with the word */}
          <div style={{ height: 3, marginTop: 4, borderRadius: 2, background: `linear-gradient(270deg, ${mix('#ffffff', warm(), 0.4)}, transparent)`, opacity: 0.25 + 0.75 * lit,
            boxShadow: `0 0 14px ${ka(warm(), 0.8 * lit)}`, width: `${100 * (1 - 0.6 * offK)}%`, marginRight: 0, marginLeft: 'auto' }} />
        </div>;
      })}
    </div>
  );
};

// ───────────────── light-title: a large glass word at the chest, revealed right→left, a light sweep runs across it ─────────────────
const LightTitle: React.FC<{ c: FxCtx }> = ({ c }) => {
  const { t, W } = c; const txt = str(c, 'text', 'التحسين'); const fs = opt(c, 'size', 150); const out = outK(c, 0.5);
  const y = Math.min(SAFE.bottom - fs * 0.85, opt(c, 'y', 1180));
  const rev = e('power3.out', t, 0, 0.9);
  const sweep = clamp((t - opt(c, 'sweep', 0.9)) / 1.1);
  const sx = lerp(130, -30, e('sine.inOut', sweep, 0, 1));
  return (
    <div style={{ position: 'absolute', left: 0, width: W, top: y, textAlign: 'center', opacity: out, fontFamily: FONT.bold }}>
      <div style={{ display: 'inline-block', direction: 'rtl', fontSize: fs, fontWeight: 900, lineHeight: 1.15, whiteSpace: 'nowrap',
        clipPath: `inset(-20% 0 -20% ${(1 - rev) * 100}%)`, filter: `blur(${(1 - rev) * 10}px) drop-shadow(0 4px 14px rgba(0,0,0,0.45)) drop-shadow(0 0 26px ${ka(warm(), 0.7)})`,
        color: 'transparent', WebkitTextStroke: '1.6px rgba(255,255,255,0.9)',
        backgroundImage: `linear-gradient(100deg, rgba(255,255,255,0) 0%, rgba(255,255,255,0) ${sx - 10}%, rgba(255,255,255,1) ${sx}%, rgba(255,255,255,0) ${sx + 10}%, rgba(255,255,255,0) 100%), linear-gradient(180deg, #ffffff 0%, ${mix('#ffffff', warm(), 0.3)} 70%, ${mix('#ffffff', warm(), 0.55)} 100%)`,
        WebkitBackgroundClip: 'text', backgroundClip: 'text' }}>{txt}</div>
    </div>
  );
};

const slowPush = (c: FxCtx) => {
  const z = opt(c, 'push', 0); if (!z) return null;
  const k = e('sine.inOut', c.t, 0, c.d) * (1 - e('power2.inOut', c.t, c.d - 0.5, 0.5));
  const zoom = 1 + z * k;
  return { zoom, cx: c.face.x, cy: c.face.y + (c.H / zoom) * (0.5 - 0.36) * k + (c.H / 2 - c.face.y) * (1 - k) };
};

export const STUDIO_LIGHT: Record<string, FxDef> = {
  'halo-pulse': { desc: 'Studio Light: a soft light ring behind the head for each spoken word, brighter each time (marks = word seconds)', options: 'marks', Behind: HaloPulse, depth: 'screen' },
  'light-steps': { desc: 'Studio Light: a glass staircase beside the head that builds one step per word, climbing up; a light orb hops step to step', options: 'marks, side (left | right), push', Behind: LightSteps, depth: 'screen', camera: slowPush },
  'light-tube': { desc: 'Studio Light: a vertical glass tube beside the head that fills with light from "now" to "later"', options: 'marks (now|later), low, high, side (right | left)', Behind: LightTube, depth: 'screen' },
  'light-words': { desc: 'Studio Light: three glowing words stacked beside the head; each switches off (flicker, dims) on its word', options: 'words (a|b|c), marks, size, side (right | left)', Behind: LightWords, depth: 'screen' },
  'light-title': { desc: 'Studio Light: a large glass word at the chest, revealed right→left with a light sweep', options: 'text, size, y, sweep', Front: LightTitle, frontDepth: 'screen' },
};
