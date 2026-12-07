import React from 'react';
import { clamp, e, FxCtx, FxDef, lerp, list, opt, str } from '../lib/core';
import { FONT } from '../lib/fonts';
import { K, a as ka, mix } from '../lib/look';

// Studio glass: the data itself is glass and light — glowing strokes, thin glass slabs, light labels — no boxes.
// It lives around the head (beside it and behind it), so the speaker's head and body occlude parts of it (real depth).
// Every piece is drawn on with its spoken word (`at` = seconds from the effect start, one per piece).

const sx = (c: FxCtx, v: number) => (v * c.W) / 1080;
const sy = (c: FxCtx, v: number) => (v * c.H) / 1920;
const glowCol = (c: FxCtx) => str(c, 'color', K.acc);
const light = (c: FxCtx) => mix('#ffffff', glowCol(c), 0.18);
// a soft dark contact shadow first (reads on light shirts and bright walls), then the warm light
const glowFilter = (col: string, k = 1) =>
  `drop-shadow(0 ${2 * k}px ${5 * k}px rgba(0,0,0,0.45)) drop-shadow(0 0 ${4 * k}px ${ka(col, 1)}) drop-shadow(0 0 ${14 * k}px ${ka(col, 0.7)}) drop-shadow(0 0 ${36 * k}px ${ka(col, 0.38)})`;
const ats = (c: FxCtx, d: number[]) => list(c, 'at', d.map(String)).map(Number);
/** 0→1 over `dur` from `t0`, smooth. */
const k01 = (c: FxCtx, t0: number, dur = 0.45, ease = 'expo.out') => e(ease, c.t, t0, dur);
/** Whole-effect exit: fade + soft blur over the last 0.35 s. */
const outK = (c: FxCtx) => 1 - e('power2.in', c.t, c.d - 0.35, 0.35);

const Label: React.FC<{ c: FxCtx; x: number; y: number; k: number; text: string; align?: 'left' | 'right'; size?: number }> = ({ c, x, y, k, text, align = 'right', size = 34 }) => (
  <div style={{
    position: 'absolute', top: y, [align === 'right' ? 'right' : 'left']: align === 'right' ? c.W - x : x, direction: 'rtl',
    fontFamily: FONT.ui, fontWeight: 700, fontSize: sx(c, size), color: '#fff', whiteSpace: 'nowrap',
    opacity: clamp(k * 1.4), filter: `blur(${(1 - k) * 8}px) ${glowFilter(glowCol(c), 0.55)}`,
    transform: `translateY(${(1 - k) * sy(c, 14)}px)`, textShadow: `0 0 1px ${ka('#000', 0.35)}`,
  }}>{text}</div>
);

// ---------- step-climb: a glowing glass staircase, one step per word; the lower steps come in front of you, the top ones pass behind you ----------
// Geometry in 1080×1920 units (absolute, so close framing with no headroom still works): first tread at (x0, y0), each next one tw right and rise up.
const stairs = (c: FxCtx) => {
  const T = ats(c, [0.1, 0.7, 1.3, 1.9]);
  return { T, n: T.length, x0: sx(c, opt(c, 'x0', 210)), y0: sy(c, opt(c, 'y0', 1420)), tw: sx(c, opt(c, 'tw', 170)), rise: sy(c, opt(c, 'rise', 155)),
    front: opt(c, 'front', 4), slabH: sy(c, 44) };
};
const climbPos = (c: FxCtx) => {
  const { T, x0, y0, tw, rise } = stairs(c); let ox = x0 + tw * 0.5, oy = y0, idx = 0;
  T.forEach((t, i) => { if (c.t >= t) { const k = k01(c, t + 0.1, 0.45, 'power3.inOut'); ox = lerp(ox, x0 + tw * (i + 0.5), k); oy = lerp(oy, y0 - rise * i, k); idx = i; } });
  return { ox, oy, idx };
};
const Steps: React.FC<{ c: FxCtx; layer: 'front' | 'behind' }> = ({ c, layer }) => {
  const { T, n, x0, y0, tw, rise, front, slabH } = stairs(c); const col = glowCol(c); const o = outK(c);
  const fly = opt(c, 'fly', -1); const done = T.filter((tt) => c.t >= tt).length;
  const { ox, oy, idx } = climbPos(c); const dotHere = (idx < front) === (layer === 'front');
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, filter: `blur(${(1 - o) * 10}px)` }}>
      {T.map((t, i) => {
        if ((i < front) !== (layer === 'front')) return null;
        const k = k01(c, t, 0.55); if (k <= 0) return null;
        const x = x0 + tw * i, top = y0 - rise * i, newest = i === done - 1;
        return (
          <React.Fragment key={i}>
            <div style={{
              position: 'absolute', left: x, top, width: tw * k, height: slabH, borderRadius: sx(c, 10),
              background: `linear-gradient(180deg, ${ka('#ffffff', 0.55)}, ${ka(col, 0.22)} 75%)`,
              backdropFilter: 'blur(16px) saturate(170%)', WebkitBackdropFilter: 'blur(16px) saturate(170%)',
              border: `1.5px solid ${ka('#ffffff', 0.8)}`, boxShadow: `0 ${sx(c, 6)}px ${sx(c, 18)}px rgba(0,0,0,0.28), 0 0 ${sx(c, newest ? 46 : 22)}px ${ka(col, newest ? 0.75 : 0.4)}, inset 0 1px 0 ${ka('#ffffff', 0.9)}`,
            }} />
            <svg style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible', filter: glowFilter(col, newest ? 1.2 : 0.7) }} width={c.W} height={c.H}>
              <path d={`M${x},${top + rise} L${x},${top} L${x + tw},${top}`} fill="none" stroke={light(c)} strokeWidth={sx(c, 6.5)}
                strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - k} />
            </svg>
          </React.Fragment>
        );
      })}
      {dotHere && c.t >= T[0] && (
        <div style={{ position: 'absolute', left: ox - sx(c, 14), top: oy - sx(c, 34), width: sx(c, 28), height: sx(c, 28), borderRadius: '50%',
          background: '#fff', boxShadow: `0 0 ${sx(c, 22)}px ${sx(c, 8)}px ${ka(col, 0.85)}, 0 0 ${sx(c, 80)}px ${sx(c, 20)}px ${ka(col, 0.35)}`,
          opacity: k01(c, T[0], 0.3) }} />
      )}
      {layer === 'behind' && fly >= 0 && c.t >= fly && (() => {
        const k = k01(c, fly, 0.6, 'power2.out'), f = 1 - e('power2.in', c.t, fly + 0.45, 0.6);
        const fx = x0 + tw * (n - 0.5), fy = y0 - rise * (n - 1) - sx(c, 20);
        return (
          <svg style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible', opacity: f, filter: glowFilter('#ffffff', 0.6) }} width={c.W} height={c.H}>
            <path d={`M${fx},${fy} C${fx + sx(c, 40)},${fy - sy(c, 200)} ${sx(c, 1000)},${sy(c, 520)} ${sx(c, 1010)},${sy(c, 300)}`} fill="none"
              stroke={ka('#ffffff', 0.85)} strokeWidth={sx(c, 3)} strokeDasharray={`${sx(c, 12)} ${sx(c, 16)}`} strokeLinecap="round"
              pathLength={1000} style={{ strokeDashoffset: (1 - k) * 1000 }} />
          </svg>
        );
      })()}
    </div>
  );
};
export const STEP_CLIMB: FxDef = {
  desc: 'A glowing glass staircase drawn one step per word with a light that climbs it; the lower steps in front of you, the top ones behind you; optional dashed «fly» shortcut that fades',
  options: 'at (seconds per step, |-separated), fly (second), front (steps in front, 4), x0 (210), y0 (1420), tw (170), rise (155), color, push (1.05)',
  camera: (c) => {
    const k = e('sine.inOut', c.t, 0, c.d) * (1 - e('power2.inOut', c.t, c.d - 0.45, 0.45)), z = 1 + (opt(c, 'push', 1.05) - 1) * k;
    return { zoom: z, cx: c.W / 2, cy: c.H / 2 - sy(c, 60) * k, parallax: 0.3 * k };
  },
  Behind: ({ c }) => <Steps c={c} layer="behind" />,
  Front: ({ c }) => <Steps c={c} layer="front" />,
};

// ---------- glow-chevrons: one glowing chevron per word, stacking upward beside the head ----------
const Chevrons: React.FC<{ c: FxCtx }> = ({ c }) => {
  const T = ats(c, [0.05, 0.4, 1.0]); const col = glowCol(c); const o = outK(c);
  const side = str(c, 'side', 'right'); const cxv = sx(c, opt(c, 'x', side === 'right' ? 925 : 155));
  const base = sy(c, opt(c, 'y', 880)), gap = sy(c, 92), w = sx(c, 124), h = sy(c, 58);
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, filter: `blur(${(1 - o) * 10}px)` }}>
      {T.map((t, i) => {
        const k = k01(c, t, 0.45); if (k <= 0) return null;
        const y = base - gap * i - (1 - k) * sy(c, 30), last = i === T.filter((tt) => c.t >= tt).length - 1;
        return (
          <svg key={i} style={{ position: 'absolute', left: cxv - w / 2, top: y - h / 2, overflow: 'visible', opacity: clamp(k * 1.5) * (last ? 1 : 0.55),
            filter: `${glowFilter(col, last ? 1 : 0.5)} blur(${(1 - k) * 6}px)` }} width={w} height={h}>
            <path d={`M0,${h} L${w / 2},0 L${w},${h}`} fill="none" stroke={light(c)} strokeWidth={sx(c, 8)} strokeLinecap="round" strokeLinejoin="round"
              pathLength={1} strokeDasharray={1} strokeDashoffset={1 - k} />
          </svg>
        );
      })}
    </div>
  );
};
export const GLOW_CHEVRONS: FxDef = {
  desc: 'Glowing chevrons stack upward beside your head, one per repeated word',
  options: 'at (seconds, |-separated), side (right | left), x, y (1080×1920 units), color',
  Behind: Chevrons,
};

// ---------- level-lines: «here» → «here»: a level in front at hand height, then a higher one behind the head ----------
const levelGeo = (c: FxCtx) => ({ low: sy(c, opt(c, 'low', 1270)), high: sy(c, opt(c, 'high', 590)), xr: sx(c, 960) });
const LevelLine: React.FC<{ c: FxCtx; y: number; k: number; dim: number }> = ({ c, y, k, dim }) => {
  const col = glowCol(c); const L = sx(c, 70), R = sx(c, 1010);
  return (
    <svg style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible', opacity: lerp(1, 0.35, dim), filter: glowFilter(col, lerp(1, 0.4, dim)) }} width={c.W} height={c.H}>
      <defs><linearGradient id={`lv${Math.round(y)}`} gradientUnits="userSpaceOnUse" x1={R} y1={y} x2={L} y2={y}><stop offset="0" stopColor={light(c)} /><stop offset="1" stopColor={light(c)} stopOpacity="0.15" /></linearGradient></defs>
      <path d={`M${R},${y} L${L},${y}`} stroke={`url(#lv${Math.round(y)})`} strokeWidth={sx(c, 6.5)} strokeLinecap="round" fill="none"
        pathLength={1} strokeDasharray={1} strokeDashoffset={1 - k} />
      <circle cx={R} cy={y} r={sx(c, 11) * k} fill="#fff" />
    </svg>
  );
};
const LevelsBehind: React.FC<{ c: FxCtx }> = ({ c }) => {
  const [, t2] = ats(c, [0.05, 1.1]); const g = levelGeo(c); const k = k01(c, t2, 0.6); const o = outK(c);
  if (k <= 0) return null;
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o }}>
      <LevelLine c={c} y={g.high} k={k} dim={0} />
    </div>
  );
};
const LevelsFront: React.FC<{ c: FxCtx }> = ({ c }) => {
  const [t1, t2] = ats(c, [0.05, 1.1]); const g = levelGeo(c); const col = glowCol(c); const o = outK(c);
  const k1 = k01(c, t1, 0.55), k2 = k01(c, t2, 0.6, 'power3.inOut');
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, filter: `blur(${(1 - o) * 8}px)` }}>
      {k1 > 0 && <LevelLine c={c} y={g.low} k={k1} dim={k2 * 0.8} />}
      {k1 > 0 && <Label c={c} x={g.xr - sx(c, 6)} y={g.low - sy(c, 66)} k={k01(c, t1 + 0.15, 0.5) * lerp(1, 0.55, k2)} text={str(c, 'lowLabel', 'اليوم')} size={40} />}
      {k2 > 0 && <Label c={c} x={g.xr - sx(c, 24)} y={g.high - sy(c, 74)} k={k01(c, t2 + 0.2, 0.5)} text={str(c, 'highLabel', 'بعد سنة')} size={44} />}
      {/* the rise: a glowing arrow up the right edge, from today to a year later */}
      {k2 > 0 && (
        <svg style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible', filter: glowFilter(col, 1) }} width={c.W} height={c.H}>
          <path d={`M${g.xr},${g.low - sy(c, 14)} L${g.xr},${g.high + sy(c, 16)}`} stroke={light(c)} strokeWidth={sx(c, 6.5)} strokeLinecap="round" fill="none"
            pathLength={1} strokeDasharray={1} strokeDashoffset={1 - k2} />
          <path d={`M${g.xr - sx(c, 16)},${g.high + sy(c, 34)} L${g.xr},${g.high + sy(c, 14)} L${g.xr + sx(c, 16)},${g.high + sy(c, 34)}`}
            stroke={light(c)} strokeWidth={sx(c, 3.4)} strokeLinecap="round" strokeLinejoin="round" fill="none" opacity={clamp((k2 - 0.8) * 5)} />
        </svg>
      )}
    </div>
  );
};
export const LEVEL_LINES: FxDef = {
  desc: '«Here → here»: a glowing level at hand height in front of you, then a higher level behind your head with a rising arrow',
  options: 'at (two seconds: low | high), low (y, 1270), high (y, 590) — 1080×1920 units, lowLabel, highLabel, color',
  Behind: LevelsBehind,
  Front: LevelsFront,
};
