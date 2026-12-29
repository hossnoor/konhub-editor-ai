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
// V1.8 calm studio: the glow is a soft halo, not a neon sign (حسام: «مشع بدرجة بسيطة»)
const glowFilter = (col: string, k = 1) =>
  `drop-shadow(0 ${2 * k}px ${5 * k}px rgba(0,0,0,0.4)) drop-shadow(0 0 ${3 * k}px ${ka(col, 0.75)}) drop-shadow(0 0 ${12 * k}px ${ka(col, 0.32)})`;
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

// ---------- shared: a glass chip (translucent, white hairline, warm glow) ----------
const Chip: React.FC<{ c: FxCtx; x: number; y: number; k: number; text: string; size?: number; col?: string }> = ({ c, x, y, k, text, size = 40, col }) => {
  const g = col || glowCol(c);
  return (
    <div style={{ position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) translateY(${(1 - k) * sy(c, 22)}px) scale(${0.86 + 0.14 * k})`,
      opacity: clamp(k * 1.4), filter: `blur(${(1 - k) * 8}px)`, direction: 'rtl', whiteSpace: 'nowrap',
      padding: `${sy(c, 12)}px ${sx(c, 30)}px`, borderRadius: sx(c, 999),
      background: `linear-gradient(160deg, ${ka('#ffffff', 0.30)}, ${ka('#ffffff', 0.08)} 60%, ${ka(g, 0.16)})`,
      backdropFilter: 'blur(16px) saturate(150%)', WebkitBackdropFilter: 'blur(16px) saturate(150%)',
      border: `1.5px solid ${ka('#ffffff', 0.7)}`,
      boxShadow: `0 0 ${sx(c, 26)}px ${ka(g, 0.55)}, inset 0 1px 0 ${ka('#ffffff', 0.6)}, 0 ${sy(c, 6)}px ${sy(c, 18)}px rgba(0,0,0,0.28)`,
      fontFamily: FONT.ui, fontWeight: 700, fontSize: sx(c, size), color: '#fff', textShadow: `0 0 ${sx(c, 10)}px ${ka(g, 0.9)}` }}>{text}</div>
  );
};

// ---------- glass-loop: a glowing ring circles behind your head (the routine that repeats); chips name each cycle on your chest; optional AI hand-off ----------
// the ring follows your face (it circles your head), and never rises above the top safe line (y 300)
const loopGeo = (c: FxCtx) => {
  const cx = opt(c, 'x', -1) >= 0 ? sx(c, opt(c, 'x', 540)) : clamp(c.face.x, sx(c, 420), sx(c, 660));
  const cy = opt(c, 'y', -1) >= 0 ? sy(c, opt(c, 'y', 700)) : c.face.y - sy(c, 50);
  const R = Math.min(sx(c, opt(c, 'r', 380)), cy - sy(c, 310), cx - sx(c, 70), c.W - sx(c, 70) - cx);
  return { cx, cy, R, ai: opt(c, 'ai', -1) };
};
const aiK = (c: FxCtx) => { const ai = opt(c, 'ai', -1); return ai >= 0 ? k01(c, ai - 0.05, 0.35, 'power2.out') : 0; };
const LoopBehind: React.FC<{ c: FxCtx }> = ({ c }) => {
  const { cx, cy, R } = loopGeo(c); const T = ats(c, [0.1]); const o = outK(c); const kai = aiK(c);
  const col = kai > 0 ? mix(glowCol(c), str(c, 'aiColor', '#7fc4ff'), kai) : glowCol(c);
  const kin = k01(c, Math.max(0, T[0] - 0.15), 0.7);
  // one lap per spoken cycle: the light runs faster each time, and much faster once AI takes over
  const ang = -90 + 360 * (c.t * (0.55 + 1.6 * kai)) ;
  const arcLen = 0.78 * kin;
  const pt = (a: number, r = R) => [cx + r * Math.cos((a * Math.PI) / 180), cy + r * Math.sin((a * Math.PI) / 180)];
  const [hx, hy] = pt(ang);
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, filter: `blur(${(1 - o) * 10}px)` }}>
      <svg style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible' }} width={c.W} height={c.H}>
        <circle cx={cx} cy={cy} r={R} fill="none" stroke={ka('#ffffff', 0.22 * kin)} strokeWidth={sx(c, 2)} />
        <circle cx={cx} cy={cy} r={R + sx(c, 26)} fill="none" stroke={ka('#ffffff', 0.10 * kin)} strokeWidth={sx(c, 1.5)} strokeDasharray={`${sx(c, 4)} ${sx(c, 14)}`} />
        <g style={{ filter: glowFilter(col, 1.1) }} transform={`rotate(${ang - 360 * arcLen} ${cx} ${cy})`}>
          <circle cx={cx} cy={cy} r={R} fill="none" stroke={mix('#ffffff', col, 0.2)} strokeWidth={sx(c, 7)} strokeLinecap="round"
            pathLength={1} strokeDasharray={`${arcLen} 1`} transform={`rotate(0 ${cx} ${cy})`} />
        </g>
        {kin > 0.2 && <circle cx={hx} cy={hy} r={sx(c, 11)} fill="#fff" style={{ filter: glowFilter(col, 1.4) }} opacity={clamp((kin - 0.2) * 2)} />}
      </svg>
    </div>
  );
};
const LoopFront: React.FC<{ c: FxCtx }> = ({ c }) => {
  const labels = list(c, 'labels', []); const T = ats(c, [0.1]); const o = outK(c); const kai = aiK(c);
  const y = sy(c, opt(c, 'labelY', 1230)); const n = labels.length; const gap = sx(c, opt(c, 'gap', 290));
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, filter: `blur(${(1 - o) * 10}px)` }}>
      {labels.map((tx, i) => { const k = k01(c, T[i] ?? T[T.length - 1], 0.5) * (1 - kai);
        // RTL reading: first chip on the right
        const x = sx(c, 540) + ((n - 1) / 2 - i) * gap; return k > 0 ? <Chip key={i} c={c} x={x} y={y} k={k} text={tx} size={opt(c, 'labelSize', 50)} /> : null; })}
      {kai > 0 && (() => { const s = sx(c, 64) * (0.5 + 0.5 * kai), x = sx(c, 540), yy = y - sy(c, 10); const ac = str(c, 'aiColor', '#7fc4ff');
        const P = `M${s},0 C${s * 1.1},${s * 0.9} ${s * 1.1},${s * 0.9} ${s * 2},${s} C${s * 1.1},${s * 1.1} ${s * 1.1},${s * 1.1} ${s},${s * 2} C${s * 0.9},${s * 1.1} ${s * 0.9},${s * 1.1} 0,${s} C${s * 0.9},${s * 0.9} ${s * 0.9},${s * 0.9} ${s},0 Z`;
        const lab = str(c, 'aiLabel', ''); const kl = k01(c, opt(c, 'ai', 0) + 0.1, 0.35);
        return (<>
          <svg style={{ position: 'absolute', left: x - s - (lab ? sx(c, 70) : 0), top: yy - s, overflow: 'visible', opacity: clamp(kai * 1.3), filter: glowFilter(ac, 1.3), transform: `rotate(${(1 - kai) * -60}deg)` }} width={s * 2} height={s * 2}>
            <path d={P} fill={ka('#ffffff', 0.95)} />
            <path d={P} transform={`translate(${s * 1.55},${-s * 0.25}) scale(0.32)`} fill={ka('#ffffff', 0.9)} />
          </svg>
          {lab && <div style={{ position: 'absolute', left: x + sx(c, 20), top: yy - sx(c, 40), fontFamily: FONT.ui, fontWeight: 800, fontSize: sx(c, 70), color: '#fff',
            opacity: clamp(kl * 1.4), filter: `${glowFilter(ac, 1)} blur(${(1 - kl) * 8}px)`, lineHeight: 1 }}>{lab}</div>}
        </>); })()}
    </div>
  );
};
export const GLASS_LOOP: FxDef = {
  desc: 'The routine that repeats: a glowing ring circles behind your head with a light running laps; glass chips name each cycle on your chest (كل يوم · كل أسبوع · كل شهر); optional AI hand-off — the loop turns blue, speeds up, and an AI sparkle takes over',
  options: 'at (seconds per chip, |), labels (|), x, y, r (ring, 1080×1920 units), labelY, gap, ai (second), aiLabel, aiColor, color',
  Behind: LoopBehind,
  Front: LoopFront,
};

// ---------- glass-equation: an equation in glowing glass type on your chest, one token per spoken word ----------
const EquationFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const toks = list(c, 'tokens', ['1', '+', '1', '=', '2']); const T = ats(c, toks.map((_, i) => 0.1 + i * 0.4)); const col = glowCol(c); const o = outK(c);
  const fs = sx(c, opt(c, 'size', 165)), gap = fs * 0.66, x0 = sx(c, opt(c, 'x', 540)), y = sy(c, opt(c, 'y', 1190));
  const last = toks.length - 1;
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, filter: `blur(${(1 - o) * 10}px)`, direction: 'ltr' }}>
      {toks.map((tk, i) => {
        const k = k01(c, T[i] ?? T[T.length - 1], 0.5); if (k <= 0) return null; const hero = i === last; const x = x0 + (i - last / 2) * gap;
        return (
          <div key={i} style={{ position: 'absolute', left: x - fs, top: y - fs * 0.55 + (1 - k) * sy(c, 26), width: fs * 2, textAlign: 'center',
            fontFamily: FONT.ui, fontWeight: 800, fontSize: hero ? fs * 1.2 : fs, lineHeight: 1.1, opacity: clamp(k * 1.5),
            color: hero ? '#fff' : ka('#ffffff', 0.16), WebkitTextStroke: hero ? undefined : `${sx(c, 2.6)}px ${ka('#ffffff', 0.95)}`,
            filter: `${glowFilter(col, hero ? 1.4 : 0.8)} blur(${(1 - k) * 8}px)`, transform: `scale(${0.85 + 0.15 * k})` }}>{tk}</div>
        );
      })}
    </div>
  );
};
export const GLASS_EQUATION: FxDef = {
  desc: 'An equation written in glowing glass type on your chest, one token per spoken word (e.g. 1 + 1 = 2); the result lands solid and bright',
  options: 'tokens (|-separated), at (seconds per token, |), x, y, size (1080×1920 units), color',
  Front: EquationFx,
};

// ---------- glass-network: you are the hub — glowing lines run out from behind your head to glass team nodes beside you ----------
const NetworkFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const T = ats(c, [0.1, 0.5, 0.9, 1.3]); const col = glowCol(c); const o = outK(c);
  const cx = opt(c, 'x', -1) >= 0 ? sx(c, opt(c, 'x', 540)) : c.face.x, cy = opt(c, 'y', -1) >= 0 ? sy(c, opt(c, 'y', 620)) : c.face.y - sy(c, 120);
  const P = (list(c, 'nodes', ['905,470', '175,470', '935,770', '145,770']) as string[]).map((s) => s.split(',').map(Number)).map(([x, y]) => [sx(c, x), sy(c, y)]);
  const glow = opt(c, 'glow', -1); const kg = glow >= 0 ? k01(c, glow, 0.5) : 0;
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, filter: `blur(${(1 - o) * 10}px)` }}>
      <svg style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible', filter: glowFilter(col, 0.9 + 0.5 * kg) }} width={c.W} height={c.H}>
        {P.map(([x, y], i) => { const k = k01(c, T[i] ?? T[T.length - 1], 0.55);
          return <path key={i} d={`M${cx},${cy} Q${(cx + x) / 2},${Math.min(cy, y) - sy(c, 60)} ${x},${y}`} fill="none" stroke={light(c)} strokeWidth={sx(c, 5 + 2 * kg)} strokeLinecap="round"
            pathLength={1} strokeDasharray={1} strokeDashoffset={1 - k} />; })}
      </svg>
      {P.map(([x, y], i) => { const k = k01(c, (T[i] ?? T[T.length - 1]) + 0.35, 0.45); if (k <= 0) return null; const r = sx(c, opt(c, 'node', 60));
        return (
          <div key={i} style={{ position: 'absolute', left: x - r, top: y - r, width: r * 2, height: r * 2, borderRadius: '50%', opacity: clamp(k * 1.5), transform: `scale(${0.5 + 0.5 * k + 0.08 * kg})`,
            background: `radial-gradient(circle at 35% 30%, ${ka('#ffffff', 0.42)}, ${ka(col, 0.16 + 0.2 * kg)} 78%)`, backdropFilter: 'blur(12px)', WebkitBackdropFilter: 'blur(12px)',
            border: `1.5px solid ${ka('#ffffff', 0.8)}`, boxShadow: `0 0 ${sx(c, 24 + 20 * kg)}px ${ka(col, 0.6)}, 0 ${sx(c, 4)}px ${sx(c, 12)}px rgba(0,0,0,0.3)` }}>
            <svg width={r * 2} height={r * 2} style={{ position: 'absolute', left: 0, top: 0, filter: glowFilter(col, 0.5) }}>
              <circle cx={r} cy={r * 0.78} r={r * 0.24} fill="#fff" />
              <path d={`M${r * 0.48},${r * 1.5} Q${r},${r * 0.9} ${r * 1.52},${r * 1.5}`} fill="none" stroke="#fff" strokeWidth={r * 0.17} strokeLinecap="round" />
            </svg>
          </div>
        ); })}
    </div>
  );
};
export const GLASS_NETWORK: FxDef = {
  desc: 'You are the hub: glowing lines run out from behind your head to glass team nodes (person icons) in the background beside you — delegation, building a team',
  options: 'at (seconds per node, |), nodes (x,y|x,y… 1080×1920 units), x, y (hub, hidden behind the head), glow (second: the whole team lights up), color',
  Behind: NetworkFx,
};

// ---------- glass-chart: a glowing growth line climbs behind you — starts low on one side, passes behind your head, comes out high on the other ----------
const CHART_PTS = [[0, 0.04], [0.12, 0.16], [0.21, 0.1], [0.33, 0.3], [0.44, 0.24], [0.56, 0.47], [0.67, 0.41], [0.79, 0.68], [0.9, 0.63], [1, 1]];
const ChartFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const T = ats(c, [0.1, 2.6]); const o = outK(c); const col = opt(c, 'fall', 0) > 0 ? str(c, 'fallColor', '#ff5a6e') : glowCol(c);
  const x0 = sx(c, opt(c, 'x0', 80)), x1 = sx(c, opt(c, 'x1', 1000)), y0 = sy(c, opt(c, 'y0', 950)), y1 = sy(c, opt(c, 'y1', 330));
  const rtl = opt(c, 'rtl', 0) > 0;   // rtl:1 → climbs from right to left
  // V1.6: fall:1 → the line drops (a failed season), wave:1 → ups and downs (طلوع ونزول)
  const fall = opt(c, 'fall', 0) > 0, wave = opt(c, 'wave', 0) > 0;
  const PTS = wave ? Array.from({ length: 13 }, (_, i) => [i / 12, 0.5 + 0.38 * Math.sin(i * 1.15) * (i % 2 ? 0.8 : 1)]) : fall ? CHART_PTS.map(([u, v]) => [u, 1 - v]) : CHART_PTS;
  const P = PTS.map(([u, v]) => [rtl ? x1 - u * (x1 - x0) : x0 + u * (x1 - x0), y0 - v * (y0 - y1)]);
  const F0 = opt(c, 'fastAt', -1) >= 0 ? opt(c, 'fastAt', 0) : T[0];   // slow:1 → the bright (fast) line can start later, on its own word
  const k = k01(c, F0, Math.max(0.3, T[1] - F0), opt(c, 'fastAt', -1) >= 0 ? 'power3.in' : 'power2.inOut'); const kg = k01(c, T[0] - 0.3, 0.5);
  const d = P.map(([x, y], i) => `${i ? 'L' : 'M'}${x},${y}`).join(' ');
  // where the bright head of the line is now
  const seg = (P.length - 1) * k, i0 = Math.min(P.length - 2, Math.floor(seg)), f = seg - i0;
  const hx = P[i0][0] + (P[i0 + 1][0] - P[i0][0]) * f, hy = P[i0][1] + (P[i0 + 1][1] - P[i0][1]) * f;
  const kPeak = k01(c, T[1], 0.4);
  const gid = `cg${Math.round(x0)}`;
  // V1.5: slow:1 → a second, flat and dim line (the slow ones) under the fast one; labels: 'slow|fast' at the line ends
  const slow = opt(c, 'slow', 0) > 0, labs = list(c, 'labels', []);
  const PS = CHART_PTS.map(([u, v]) => [rtl ? x1 - u * (x1 - x0) : x0 + u * (x1 - x0), y0 - (0.06 + 0.22 * u + 0.03 * Math.sin(u * 9)) * (y0 - y1)]);
  const ds = PS.map(([x, y], i) => `${i ? 'L' : 'M'}${x},${y}`).join(' ');
  const kSlow = k01(c, T[0], Math.max(0.3, (opt(c, 'slowEnd', T[1]) - T[0])), 'none');
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, filter: `blur(${(1 - o) * 10}px)` }}>
      <svg style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible' }} width={c.W} height={c.H}>
        <defs>
          <linearGradient id={gid} gradientUnits="userSpaceOnUse" x1={0} y1={y1} x2={0} y2={y0}>
            <stop offset="0" stopColor={col} stopOpacity={0.32} /><stop offset="1" stopColor={col} stopOpacity={0} />
          </linearGradient>
          <clipPath id={gid + 'c'}><rect x={Math.min(x0, x1) - 20} y={0} width={rtl ? x1 - hx + 20 : hx - x0 + 20} height={c.H} transform={rtl ? `translate(${hx - x0},0)` : undefined} /></clipPath>
        </defs>
        {[0.25, 0.5, 0.75, 1].map((v) => (
          <line key={v} x1={x0} x2={x1} y1={y0 - v * (y0 - y1)} y2={y0 - v * (y0 - y1)} stroke={ka('#ffffff', 0.13 * kg)} strokeWidth={sx(c, 1.5)} strokeDasharray={`${sx(c, 3)} ${sx(c, 12)}`} />
        ))}
        <path d={`${d} L${P[P.length - 1][0]},${y0} L${P[0][0]},${y0} Z`} fill={`url(#${gid})`} clipPath={`url(#${gid}c)`} />
        <path d={d} fill="none" stroke={light(c)} strokeWidth={sx(c, 7)} strokeLinejoin="round" strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - k}
          style={{ filter: glowFilter(col, 1.2) }} />
        {slow && <path d={ds} fill="none" stroke={ka('#ffffff', 0.55)} strokeWidth={sx(c, 4)} strokeLinejoin="round" strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - kSlow} />}
        {k > 0.02 && <circle cx={hx} cy={hy} r={sx(c, 12 + 8 * kPeak)} fill="#fff" style={{ filter: glowFilter(col, 1.6) }} />}
        {kPeak > 0 && (() => { const [px, py] = P[P.length - 1], a = sx(c, 34);
          if (wave) return null; const dn = fall ? -1 : 1;
          return <path d={`M${px - a * 0.8},${py - dn * a * 0.2} L${px},${py - dn * a * 1.1} L${px + a * 0.8},${py - dn * a * 0.2}`} transform={`translate(0,${(1 - kPeak) * sy(c, 20) * dn})`}
            fill="none" stroke="#fff" strokeWidth={sx(c, 6)} strokeLinecap="round" strokeLinejoin="round" opacity={kPeak} style={{ filter: glowFilter(col, 1.3) }} />; })()}
      </svg>
      {labs[1] && <Label c={c} x={P[P.length - 1][0] + sx(c, 10)} y={P[P.length - 1][1] + sy(c, 40)} k={kPeak} text={labs[1]} size={34} />}
      {slow && labs[0] && <Label c={c} x={PS[PS.length - 1][0] + sx(c, 10)} y={PS[PS.length - 1][1] + sy(c, 16)} k={k01(c, opt(c, 'slowEnd', T[1]) - 0.2, 0.4)} text={labs[0]} size={30} />}
    </div>
  );
};
export const GLASS_CHART: FxDef = {
  desc: 'Growth: a glowing line chart climbs behind you — starts low on one side, passes behind your head and comes out high on the other, with a glowing tip and an arrow at the peak',
  options: 'at (start | peak, seconds), x0, x1, y0, y1 (1080×1920 units), rtl (1 = climbs right→left), fall (1 = the line drops, red), wave (1 = ups and downs), slow (1 = a second flat dim line: slow vs fast), slowEnd (when the slow line finishes), fastAt (when the bright line starts — it then shoots up), labels (slow|fast — shown at the line ends), color',
  Behind: ChartFx,
};

// ---------- glass-workflow: an automation flow (n8n-style) arcs around your head — a task runs node to node, each node lights up and ticks ----------
const WF_ICONS: Record<string, (s: number) => React.ReactNode> = {
  bolt: (s) => <path d={`M${s * 0.56},${s * 0.12} L${s * 0.28},${s * 0.56} L${s * 0.48},${s * 0.56} L${s * 0.42},${s * 0.88} L${s * 0.72},${s * 0.42} L${s * 0.52},${s * 0.42} Z`} fill="#fff" />,
  mail: (s) => <g fill="none" stroke="#fff" strokeWidth={s * 0.07} strokeLinejoin="round"><rect x={s * 0.2} y={s * 0.3} width={s * 0.6} height={s * 0.42} rx={s * 0.06} /><path d={`M${s * 0.2},${s * 0.33} L${s * 0.5},${s * 0.55} L${s * 0.8},${s * 0.33}`} /></g>,
  gear: (s) => <g fill="none" stroke="#fff" strokeWidth={s * 0.07}><circle cx={s / 2} cy={s / 2} r={s * 0.13} />{Array.from({ length: 8 }, (_, i) => { const a = (i * Math.PI) / 4; return <line key={i} x1={s / 2 + Math.cos(a) * s * 0.2} y1={s / 2 + Math.sin(a) * s * 0.2} x2={s / 2 + Math.cos(a) * s * 0.3} y2={s / 2 + Math.sin(a) * s * 0.3} strokeLinecap="round" />; })}</g>,
  ai: (s) => <path d={`M${s * 0.5},${s * 0.18} C${s * 0.54},${s * 0.46} ${s * 0.54},${s * 0.46} ${s * 0.82},${s * 0.5} C${s * 0.54},${s * 0.54} ${s * 0.54},${s * 0.54} ${s * 0.5},${s * 0.82} C${s * 0.46},${s * 0.54} ${s * 0.46},${s * 0.54} ${s * 0.18},${s * 0.5} C${s * 0.46},${s * 0.46} ${s * 0.46},${s * 0.46} ${s * 0.5},${s * 0.18} Z`} fill="#fff" />,
  check: (s) => <path d={`M${s * 0.27},${s * 0.52} L${s * 0.44},${s * 0.68} L${s * 0.74},${s * 0.34}`} fill="none" stroke="#fff" strokeWidth={s * 0.09} strokeLinecap="round" strokeLinejoin="round" />,
  doc: (s) => <g fill="none" stroke="#fff" strokeWidth={s * 0.07} strokeLinejoin="round"><path d={`M${s * 0.3},${s * 0.18} L${s * 0.58},${s * 0.18} L${s * 0.72},${s * 0.32} L${s * 0.72},${s * 0.82} L${s * 0.3},${s * 0.82} Z`} /><line x1={s * 0.38} x2={s * 0.64} y1={s * 0.5} y2={s * 0.5} /><line x1={s * 0.38} x2={s * 0.6} y1={s * 0.64} y2={s * 0.64} /></g>,
};
const WorkflowFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const T = ats(c, [0.1, 0.5]); const col = glowCol(c); const o = outK(c); const ok = str(c, 'okColor', '#5fe3a1');
  const icons = list(c, 'icons', ['bolt', 'mail', 'gear', 'ai', 'check']); const n = icons.length;
  const cx = clamp(c.face.x, sx(c, 440), sx(c, 640)), cy = c.face.y - sy(c, 20);
  const R = Math.min(sx(c, opt(c, 'r', 430)), cy - sy(c, 345));
  const A = n === 1 ? [270] : icons.map((_, i) => 200 + (140 * i) / (n - 1));
  const N = A.map((a) => [cx + R * Math.cos((a * Math.PI) / 180) * 1.02, cy + R * Math.sin((a * Math.PI) / 180)]);
  const t0 = T[0], step = Math.max(0.12, T[1] - T[0]);   // node i lights at t0 + i·step
  const kin = k01(c, t0 - 0.25, 0.4);
  const runK = clamp((c.t - t0) / (step * (n - 1)));       // 0→1 the task travels the whole flow
  const s = sx(c, opt(c, 'node', 84));
  const link = (i: number) => { const [ax, ay] = N[i], [bx, by] = N[i + 1]; const mx = (ax + bx) / 2, my = (ay + by) / 2 - sy(c, 30); return { d: `M${ax},${ay} Q${mx},${my} ${bx},${by}`, ax, ay, bx, by, mx, my }; };
  const seg = runK * (n - 1), si = Math.min(n - 2, Math.floor(seg)), sf = seg - si;
  const L = n > 1 ? link(si) : null;
  const tok = L ? [(1 - sf) ** 2 * L.ax + 2 * (1 - sf) * sf * L.mx + sf ** 2 * L.bx, (1 - sf) ** 2 * L.ay + 2 * (1 - sf) * sf * L.my + sf ** 2 * L.by] : N[0];
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o * clamp(kin * 1.3), filter: `blur(${(1 - Math.min(o, kin)) * 10}px)` }}>
      <svg style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible' }} width={c.W} height={c.H}>
        {N.slice(0, -1).map((_, i) => { const l = link(i); const lit = clamp((c.t - (t0 + i * step)) / step);
          return (<g key={i}>
            <path d={l.d} fill="none" stroke={ka('#ffffff', 0.35)} strokeWidth={sx(c, 3)} strokeDasharray={`${sx(c, 6)} ${sx(c, 8)}`} />
            <path d={l.d} fill="none" stroke={light(c)} strokeWidth={sx(c, 5)} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - lit} style={{ filter: glowFilter(col, 1) }} />
          </g>); })}
        {runK > 0 && runK < 1 && <circle cx={tok[0]} cy={tok[1]} r={sx(c, 13)} fill="#fff" style={{ filter: glowFilter(col, 1.7) }} />}
      </svg>
      {N.map(([x, y], i) => { const lit = k01(c, t0 + i * step, 0.2); const ic = WF_ICONS[icons[i]] || WF_ICONS.gear;
        return (
          <div key={i} style={{ position: 'absolute', left: x - s / 2, top: y - s / 2, width: s, height: s, borderRadius: s * 0.26,
            transform: `scale(${0.9 + 0.1 * kin + 0.1 * Math.sin(Math.PI * clamp((c.t - t0 - i * step) / 0.3))})`,
            background: `linear-gradient(155deg, ${ka('#ffffff', 0.34)}, ${ka('#ffffff', 0.08)} 60%, ${ka(lit > 0 ? ok : col, 0.12 + 0.18 * lit)})`,
            backdropFilter: 'blur(14px) saturate(150%)', WebkitBackdropFilter: 'blur(14px) saturate(150%)',
            border: `1.5px solid ${ka(lit > 0.5 ? mix('#ffffff', ok, 0.4) : '#ffffff', 0.75)}`,
            boxShadow: `0 0 ${sx(c, 14 + 26 * lit)}px ${ka(lit > 0 ? ok : col, 0.35 + 0.35 * lit)}, inset 0 1px 0 ${ka('#ffffff', 0.6)}, 0 ${sy(c, 5)}px ${sy(c, 16)}px rgba(0,0,0,0.3)` }}>
            <svg width={s} height={s} style={{ position: 'absolute', left: 0, top: 0, filter: glowFilter(col, 0.4) }}>{ic(s)}</svg>
            {lit > 0 && (
              <div style={{ position: 'absolute', right: -s * 0.16, top: -s * 0.16, width: s * 0.36, height: s * 0.36, borderRadius: '50%', background: ok, opacity: lit,
                transform: `scale(${0.5 + 0.5 * lit})`, boxShadow: `0 0 ${sx(c, 12)}px ${ka(ok, 0.9)}` }}>
                <svg width={s * 0.36} height={s * 0.36}>{WF_ICONS.check(s * 0.36)}</svg>
              </div>)}
          </div>
        ); })}
    </div>
  );
};
export const GLASS_WORKFLOW: FxDef = {
  desc: 'Automation (n8n-style): a flow of glass nodes arcs around your head, a glowing task runs node to node and each node lights up with a green tick — fast and short',
  options: 'at (first node | second node — the step), icons (bolt|mail|gear|ai|check|doc), r, node (1080×1920 units), okColor, color',
  Behind: WorkflowFx,
};

// ---------- glass-lock: a glowing glass padlock on your chest — its shackle springs open on the word (secrets, unlock, reveal) ----------
const LockFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const T = ats(c, [0.1, 0.8]); const col = glowCol(c); const o = outK(c);
  const x = sx(c, opt(c, 'x', 540)), y = sy(c, opt(c, 'y', 1170)), s = sx(c, opt(c, 'size', 150));
  const kin = k01(c, T[0], 0.45), kop = k01(c, T[1], 0.35, 'back.out(2.2)'), flash = k01(c, T[1], 0.5);
  const lift = s * 0.32 * kop, rot = -28 * kop;
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o * clamp(kin * 1.4), filter: `blur(${(1 - Math.min(o, kin)) * 10}px)` }}>
      <svg style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible' }} width={c.W} height={c.H}>
        <g transform={`translate(${x},${y + (1 - kin) * sy(c, 30)}) scale(${0.85 + 0.15 * kin})`}>
          <g transform={`translate(${s * 0.28},${-s * 0.1 - lift}) rotate(${rot}) translate(${-s * 0.28},0)`} style={{ filter: glowFilter(col, 1) }}>
            <path d={`M${-s * 0.28},${-s * 0.1} L${-s * 0.28},${-s * 0.42} A${s * 0.28},${s * 0.28} 0 0 1 ${s * 0.28},${-s * 0.42} L${s * 0.28},${-s * 0.1}`} fill="none" stroke="#fff" strokeWidth={s * 0.09} strokeLinecap="round" />
          </g>
          <rect x={-s * 0.45} y={-s * 0.12} width={s * 0.9} height={s * 0.72} rx={s * 0.14} fill={ka('#141218', 0.62)} stroke={ka('#ffffff', 0.85)} strokeWidth={2}
            style={{ filter: `drop-shadow(0 0 ${sx(c, 18 + 30 * flash * (1 - flash) * 4)}px ${ka(col, 0.7)})` }} />
          <rect x={-s * 0.45} y={-s * 0.12} width={s * 0.9} height={s * 0.3} rx={s * 0.14} fill={ka('#ffffff', 0.14)} />
          <circle cx={0} cy={s * 0.2} r={s * 0.08} fill={kop > 0.5 ? col : '#fff'} />
          <rect x={-s * 0.025} y={s * 0.22} width={s * 0.05} height={s * 0.16} rx={s * 0.02} fill={kop > 0.5 ? col : '#fff'} />
        </g>
        {flash > 0 && flash < 1 && Array.from({ length: 10 }, (_, i) => { const a = (i / 10) * Math.PI * 2, d = s * (0.5 + 0.6 * flash);
          return <circle key={i} cx={x + Math.cos(a) * d} cy={y + s * 0.1 + Math.sin(a) * d} r={sx(c, 6) * (1 - flash)} fill={i % 2 ? col : '#fff'} opacity={1 - flash} />; })}
      </svg>
      {str(c, 'label', '') && <div style={{ position: 'absolute', left: 0, width: c.W, top: y + s * 0.72, textAlign: 'center', direction: 'rtl', fontFamily: FONT.ui, fontWeight: 800,
        fontSize: sx(c, 44), color: '#fff', opacity: clamp(kin * 1.4), filter: glowFilter(col, 0.7) }}>{str(c, 'label', '')}</div>}
    </div>
  );
};
export const GLASS_LOCK: FxDef = {
  desc: 'Secrets: a glowing glass padlock on your chest; its shackle springs open on the word (unlock, reveal, «تفك الأسرار») with a burst',
  options: 'at (appear | open), x, y, size (1080×1920 units), label, color',
  Front: LockFx,
};

// ---------- glass-years: a glass year counter on your chest — rolls from one year to another, then flips to the next ----------
const YearsFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const T = ats(c, [0.1, 0.8, 1.8]); const col = glowCol(c); const o = outK(c);
  const a = opt(c, 'from', 2019), b = opt(c, 'to', 2026), b2 = opt(c, 'to2', 0);
  const x = sx(c, opt(c, 'x', 540)), y = sy(c, opt(c, 'y', 1150)), fs = sx(c, opt(c, 'size', 170));
  const kin = k01(c, T[0], 0.45), kr = k01(c, T[1], Math.max(0.3, (T[2] ?? T[1] + 1) - T[1] - 0.15), 'power2.inOut'), kf = b2 ? k01(c, T[2] ?? 9, 0.4, 'back.out(2)') : 0;
  const v = kf > 0.5 ? b2 : Math.round(a + (b - a) * kr); const hot = kf > 0.5 || kr >= 1;
  const lab = list(c, 'labels', []); const li = kf > 0.5 ? 2 : kr > 0.02 ? 1 : 0;
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o * clamp(kin * 1.4), filter: `blur(${(1 - Math.min(o, kin)) * 10}px)` }}>
      <div style={{ position: 'absolute', left: x - fs * 1.6, top: y - fs * 0.62 + (1 - kin) * sy(c, 24), width: fs * 3.2, height: fs * 1.24, borderRadius: fs * 0.3,
        background: `linear-gradient(160deg, ${ka('#ffffff', 0.18)}, ${ka('#141218', 0.55)})`, backdropFilter: 'blur(16px)', WebkitBackdropFilter: 'blur(16px)',
        border: `1.5px solid ${ka('#ffffff', 0.6)}`, boxShadow: `0 0 ${sx(c, hot ? 40 : 16)}px ${ka(col, hot ? 0.65 : 0.3)}, 0 ${sy(c, 8)}px ${sy(c, 22)}px rgba(0,0,0,0.35)` }} />
      <div style={{ position: 'absolute', left: x - fs * 1.6, width: fs * 3.2, top: y - fs * 0.55, textAlign: 'center', fontFamily: FONT.ui, fontWeight: 800, fontSize: fs, lineHeight: 1.1,
        color: hot ? '#fff' : ka('#ffffff', 0.85), direction: 'ltr', fontVariantNumeric: 'tabular-nums', filter: glowFilter(col, hot ? 1.2 : 0.5),
        transform: `scale(${1 + 0.12 * Math.sin(Math.PI * kf)}) rotateX(${(kf > 0 && kf < 1 ? (1 - kf) * 70 : 0)}deg)` }}>{v}</div>
      {lab[li] && <div style={{ position: 'absolute', left: 0, width: c.W, top: y + fs * 0.7, textAlign: 'center', direction: 'rtl', fontFamily: FONT.ui, fontWeight: 700, fontSize: sx(c, 38), color: '#fff', filter: glowFilter(col, 0.5) }}>{lab[li]}</div>}
    </div>
  );
};
export const GLASS_YEARS: FxDef = {
  desc: 'Time: a glass year counter on your chest — appears on one year, rolls to another, then flips to the next with a glow (2019 → 2026 → 2027)',
  options: 'at (appear | roll | flip), from, to, to2, labels (one per stage, |), x, y, size, color',
  Front: YearsFx,
};

// ---------- glass-checklist: chips name each step as it is spoken; on the word they are struck through and dim (the old way) ----------
const ChecklistFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const items = list(c, 'items', []); const T = ats(c, items.map((_, i) => 0.1 + i * 0.5)); const col = glowCol(c); const o = outK(c);
  const strike = opt(c, 'strike', -1); const ks = strike >= 0 ? k01(c, strike, 0.5) : 0; const per = Math.max(1, opt(c, 'cols', 3));
  const y0 = sy(c, opt(c, 'y', 1060)), rowH = sy(c, 92), gx = sx(c, 232);
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o }}>
      {items.map((tx, i) => { const k = k01(c, T[i] ?? T[T.length - 1], 0.4); if (k <= 0) return null;
        const r = Math.floor(i / per), n = Math.min(per, items.length - r * per), ci = i % per; const sides = str(c, 'layout', '') === 'sides';
        // layout 'sides': chips alternate right / left beside the head, top to bottom (keeps the chest — and the caption — clear)
        const x = sides ? sx(c, i % 2 ? opt(c, 'xl', 165) : opt(c, 'xr', 915)) : sx(c, 540) + ((n - 1) / 2 - ci) * gx;
        const y = sides ? sy(c, opt(c, 'top', 420)) + Math.floor(i / 2) * sy(c, opt(c, 'gap', 135)) : y0 + r * rowH; const kk = clamp(ks * 1.6 - (sides ? Math.floor(i / 2) * 0.12 : (i % per) * 0.15));
        return (
          <div key={i} style={{ position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) translateY(${(1 - k) * sy(c, 20)}px) scale(${0.86 + 0.14 * k})`,
            opacity: clamp(k * 1.4) * (1 - 0.55 * kk), filter: `blur(${(1 - k) * 8}px) grayscale(${kk})`, whiteSpace: 'nowrap', direction: 'rtl',
            padding: `${sy(c, 10)}px ${sx(c, 24)}px`, borderRadius: sx(c, 999), background: `linear-gradient(160deg, ${ka('#ffffff', 0.2)}, ${ka('#141218', 0.55)})`,
            backdropFilter: 'blur(14px)', WebkitBackdropFilter: 'blur(14px)', border: `1.5px solid ${ka('#ffffff', 0.65)}`, boxShadow: `0 0 ${sx(c, 18)}px ${ka(col, 0.45)}`,
            fontFamily: FONT.ui, fontWeight: 700, fontSize: sx(c, 36), color: '#fff' }}>
            {tx}
            {kk > 0 && <div style={{ position: 'absolute', right: sx(c, 14), top: '52%', height: sy(c, 4), width: `calc((100% - ${sx(c, 28)}px) * ${kk})`, background: '#ff5a6e', borderRadius: 4, boxShadow: '0 0 10px #ff5a6e' }} />}
          </div>
        ); })}
    </div>
  );
};
export const GLASS_CHECKLIST: FxDef = {
  desc: 'A list as it is spoken: glass chips name each step on your chest (wrapping in rows); on a word they are struck through in red and dim — "the old way"',
  options: 'items (|), at (per item, |), strike (second), cols, y, layout (sides = alternate right/left beside the head), xr, xl, top, gap, color',
  Front: ChecklistFx,
};

// ---------- glass-flip: a glass card names one thing, then flips over to its new meaning (luxury → basics, before → after) ----------
const FlipFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const T = ats(c, [0.1, 1.2]); const col = glowCol(c); const o = outK(c); const L = list(c, 'labels', ['', '']);
  const x = sx(c, opt(c, 'x', 540)), y = sy(c, opt(c, 'y', 1170)), w = sx(c, opt(c, 'w', 520)), h = sy(c, 140);
  const kin = k01(c, T[0], 0.45), kf = k01(c, T[1], 0.5, 'power2.inOut'); const back = kf > 0.5; const ang = kf * 180;
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o * clamp(kin * 1.4), perspective: sx(c, 1400) }}>
      <div style={{ position: 'absolute', left: x - w / 2, top: y - h / 2 + (1 - kin) * sy(c, 26), width: w, height: h, borderRadius: sx(c, 36),
        transform: `rotateX(${back ? ang - 180 : ang}deg) scale(${0.88 + 0.12 * kin})`, display: 'flex', alignItems: 'center', justifyContent: 'center',
        background: back ? `linear-gradient(160deg, ${ka(col, 0.55)}, ${ka('#141218', 0.55)})` : `linear-gradient(160deg, ${ka('#ffffff', 0.16)}, ${ka('#141218', 0.6)})`,
        backdropFilter: 'blur(16px)', WebkitBackdropFilter: 'blur(16px)', border: `1.5px solid ${ka('#ffffff', back ? 0.9 : 0.55)}`,
        boxShadow: `0 0 ${sx(c, back ? 46 : 14)}px ${ka(col, back ? 0.7 : 0.3)}, 0 ${sy(c, 8)}px ${sy(c, 22)}px rgba(0,0,0,0.35)`,
        fontFamily: FONT.ui, fontWeight: 800, fontSize: sx(c, 64), color: back ? '#fff' : ka('#ffffff', 0.7), direction: 'rtl',
        textDecoration: !back && kf > 0 ? 'line-through' : 'none' }}>{back ? L[1] : L[0]}</div>
    </div>
  );
};
export const GLASS_FLIP: FxDef = {
  desc: 'A glass card names one thing, then flips over (rotateX) to its new meaning glowing in the accent colour — «كماليات → أساسيات», before → after',
  options: 'labels (front|back), at (appear | flip), x, y, w, color',
  Front: FlipFx,
};

// ---------- glass-gauge: a glowing glass performance dial on your chest; the needle swings to each value on its word ----------
const GaugeFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const vals = list(c, 'values', ['0.8', '0.3']).map(Number); const T = ats(c, vals.map((_, i) => 0.3 + i * 0.8)); const labs = list(c, 'labels', []);
  const o = outK(c); const x = sx(c, opt(c, 'x', 540)), y = sy(c, opt(c, 'y', 1330)), R = sx(c, opt(c, 'r', 150));
  const kin = k01(c, Math.max(0, T[0] - 0.3), 0.45);
  let v = 0.1, li = -1;
  vals.forEach((val, i) => { const k = k01(c, T[i], 0.5, 'back.out(1.6)'); if (k > 0) { v = v + (val - v) * k; li = i; } });
  const wob = li >= 0 && vals[li] < 0.45 ? Math.sin(c.t * 18) * 0.04 * k01(c, T[li], 0.3) : 0;   // a shaky needle when performance is low
  const ang = Math.PI * (1 + clamp(v + wob)); const nx = x + Math.cos(ang) * R * 0.86, ny = y + Math.sin(ang) * R * 0.86;
  const good = v >= 0.5; const ncol = good ? '#5fe3a1' : '#ff8a5a';
  const arc = (a0: number, a1: number, r: number) => `M${x + Math.cos(Math.PI * (1 + a0)) * r},${y + Math.sin(Math.PI * (1 + a0)) * r} A${r},${r} 0 0 1 ${x + Math.cos(Math.PI * (1 + a1)) * r},${y + Math.sin(Math.PI * (1 + a1)) * r}`;
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o * clamp(kin * 1.4), filter: `blur(${(1 - Math.min(o, kin)) * 10}px)` }}>
      <div style={{ position: 'absolute', left: x - R * 1.22, top: y - R * 1.18, width: R * 2.44, height: R * 1.5, borderRadius: R * 0.3,
        background: `linear-gradient(160deg, ${ka('#ffffff', 0.18)}, ${ka('#141218', 0.6)})`, backdropFilter: 'blur(16px)', WebkitBackdropFilter: 'blur(16px)',
        border: `1.5px solid ${ka('#ffffff', 0.6)}`, boxShadow: `0 0 ${sx(c, 24)}px ${ka(ncol, 0.45)}, 0 ${sy(c, 8)}px ${sy(c, 22)}px rgba(0,0,0,0.35)` }} />
      <svg style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible' }} width={c.W} height={c.H}>
        <path d={arc(0, 0.33, R)} stroke="#ff5a6e" strokeWidth={sx(c, 12)} fill="none" strokeLinecap="round" opacity={0.8} />
        <path d={arc(0.35, 0.65, R)} stroke="#ffc35a" strokeWidth={sx(c, 12)} fill="none" opacity={0.8} />
        <path d={arc(0.67, 1, R)} stroke="#5fe3a1" strokeWidth={sx(c, 12)} fill="none" strokeLinecap="round" opacity={0.8} />
        <line x1={x} y1={y} x2={nx} y2={ny} stroke="#fff" strokeWidth={sx(c, 7)} strokeLinecap="round" style={{ filter: glowFilter(ncol, 1.2) }} />
        <circle cx={x} cy={y} r={sx(c, 14)} fill="#fff" style={{ filter: glowFilter(ncol, 1) }} />
      </svg>
      {li >= 0 && labs[li] && <div style={{ position: 'absolute', left: 0, width: c.W, top: y + R * 0.4, textAlign: 'center', direction: 'rtl', fontFamily: FONT.ui, fontWeight: 800, fontSize: sx(c, 40), color: '#fff', filter: glowFilter(ncol, 0.7) }}>{labs[li]}</div>}
    </div>
  );
};
export const GLASS_GAUGE: FxDef = {
  desc: 'Performance: a glass dial (red → amber → green) on your chest; the needle swings to each value on its word and shakes when it is low («الأداء كويس… مترنح»)',
  options: 'values (0..1, |), at (per value, |), labels (per value, |), x, y, r, color',
  Front: GaugeFx,
};

// ---------- glass-calendar: a glass calendar page — its month pages flip from the first month to the last (a long period) ----------
const CalendarFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const M = list(c, 'months', ['سبتمبر', 'أكتوبر', 'نوفمبر']); const T = ats(c, [0.2, 1.6]); const col = glowCol(c); const o = outK(c);
  const x = sx(c, opt(c, 'x', 540)), y = sy(c, opt(c, 'y', 1320)), w = sx(c, opt(c, 'w', 300)), h = sy(c, 230);
  const kin = k01(c, Math.max(0, T[0] - 0.25), 0.45); const kr = k01(c, T[0], Math.max(0.3, T[1] - T[0]), 'none');
  const pos = kr * (M.length - 1), i = Math.min(M.length - 1, Math.floor(pos)), f = pos - i; const flip = i < M.length - 1 ? clamp(f * 1.4) : 0;
  const page = (txt: string, rot: number, z: number) => (
    <div style={{ position: 'absolute', left: x - w / 2, top: y - h / 2 + sy(c, 26), width: w, height: h - sy(c, 26), borderRadius: sx(c, 24), transformOrigin: 'top center',
      transform: `rotateX(${rot}deg)`, backfaceVisibility: 'hidden', zIndex: z, display: 'flex', alignItems: 'center', justifyContent: 'center',
      background: `linear-gradient(160deg, ${ka('#ffffff', 0.22)}, ${ka('#141218', 0.62)})`, backdropFilter: 'blur(14px)', WebkitBackdropFilter: 'blur(14px)',
      border: `1.5px solid ${ka('#ffffff', 0.65)}`, fontFamily: FONT.ui, fontWeight: 800, fontSize: sx(c, 56), color: '#fff', direction: 'rtl' }}>{txt}</div>
  );
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o * clamp(kin * 1.4), perspective: sx(c, 1200) }}>
      <div style={{ position: 'absolute', left: x - w / 2, top: y - h / 2, width: w, height: sy(c, 40), borderRadius: `${sx(c, 24)}px ${sx(c, 24)}px 0 0`, background: col, boxShadow: `0 0 ${sx(c, 30)}px ${ka(col, 0.7)}`, zIndex: 3 }} />
      {page(M[Math.min(M.length - 1, i + (flip > 0 ? 1 : 0))], 0, 1)}
      {flip > 0 && flip < 1 && page(M[i], -flip * 180, 2)}
      {str(c, 'label', '') && <div style={{ position: 'absolute', left: 0, width: c.W, top: y + h / 2 + sy(c, 12), textAlign: 'center', direction: 'rtl', fontFamily: FONT.ui, fontWeight: 700, fontSize: sx(c, 36), color: '#fff', opacity: k01(c, T[1], 0.4), filter: glowFilter(col, 0.6) }}>{str(c, 'label', '')}</div>}
    </div>
  );
};
export const GLASS_CALENDAR: FxDef = {
  desc: 'A long period: a glass calendar on your chest flips its month pages from the first month to the last («من أول سبتمبر… لين الجمعة البيضاء»)',
  options: 'months (|), at (start | end), label (shown at the end), x, y, w, color',
  Front: CalendarFx,
};

// ======================= V1.7 — depth set: big things BEHIND the head (for wider framing) =======================

// ---------- glass-bigword: a huge glowing glass word rises behind your head (the head hides its middle); it can fall (red, letters drop) or dim ----------
const BigWordFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const words = list(c, 'text', ['']); const T = ats(c, words.map((_, i) => 0.1 + i * 0.6)); const o = outK(c);
  const mode = str(c, 'mode', 'glow'); const tEff = opt(c, 'effect', -1); const ke = tEff >= 0 ? k01(c, tEff, 0.7, 'power2.in') : 0;
  const pair = words.length > 1; const fs = sx(c, opt(c, 'size', pair ? 120 : 170));
  const y = sy(c, opt(c, 'y', 0)) || c.face.top + sy(c, 120);
  const col = mode === 'fall' ? mix(glowCol(c), '#ff4d63', ke) : glowCol(c);
  const cols = list(c, 'colors', []); const x1 = opt(c, 'x', 0); const tS = opt(c, 'strike', -1);
  // Arabic must stay joined: never split a word into letters — fall/tilt whole words
  const glyph = (w: string, cc: string, d: number, j: number) => (
    <span key={j} style={{ display: 'inline-block', margin: `0 ${fs * 0.12}px`, color: ka('#ffffff', 0.18), WebkitTextStroke: `${sx(c, 2.6)}px ${ka(mix('#ffffff', cc, 0.25 + 0.6 * d), 0.95)}`,
      filter: glowFilter(cc, 1.1), transform: `translateY(${d * d * sy(c, 110)}px) rotate(${(j % 2 ? 1 : -1) * d * 12}deg)`, opacity: 1 - 0.6 * d }}>{w}</span>);
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o }}>
      {words.map((w, i) => {
        const k = k01(c, T[i] ?? T[0], 0.7, 'power3.out'); if (k <= 0) return null;
        const x = pair ? (i === 0 ? sx(c, opt(c, 'xr', 860)) : sx(c, opt(c, 'xl', 220))) : x1 ? sx(c, x1) : c.W / 2;
        const cc = cols[i] || col; const dim = mode === 'dim' ? ke : (tS >= 0 ? 0.45 * k01(c, tS + 0.2, 0.6) : 0);
        const parts = w.split(' ');
        return (
          <div key={i} style={{ position: 'absolute', left: x - c.W, width: c.W * 2, top: y - fs * 0.62 + (1 - k) * sy(c, 80), textAlign: 'center', direction: 'rtl', whiteSpace: 'nowrap',
            fontFamily: FONT.ui, fontWeight: 900, fontSize: fs, lineHeight: 1.1, opacity: clamp(k * 1.3) * (1 - 0.6 * dim), filter: `blur(${(1 - k) * 12}px) grayscale(${dim})` }}>
            {parts.map((p, j) => glyph(p, cc, mode === 'fall' ? clamp((ke - j * 0.15) * 1.3) : 0, j))}
            {tS >= 0 && (() => { const ks = k01(c, tS + i * 0.12, 0.45, 'power2.out'); return ks > 0 ? (
              <div style={{ position: 'absolute', left: '50%', top: '52%', width: `${fs * 0.55 * Array.from(w).length * ks}px`, transform: `translate(-50%, -50%) rotate(-4deg)`,
                height: sy(c, 5), borderRadius: sy(c, 4), background: '#ff5a6a', boxShadow: `0 0 ${sx(c, 10)}px ${ka('#ff5a6a', 0.7)}` }} />) : null; })()}
          </div>
        );
      })}
    </div>
  );
};
export const GLASS_BIGWORD: FxDef = {
  desc: 'A huge glowing glass word rises BEHIND your head (your head hides its middle — depth). mode fall: on `effect` it turns red and its letters drop; dim: it fades to grey. Two words (text: a|b) sit on the right and left of your head, each on its word',
  options: 'text (one word, or right|left), at (per word), mode (glow|fall|dim), effect (second), strike (second: a thin red glass line crosses each word and it dims), size, y, x (single word beside the head instead of centred — use it when the head would hide a short word), xr, xl, colors (|), color',
  Behind: BigWordFx,
};

// ---------- glass-halo-gauge: a performance arc wraps around your head (red → green); a glowing marker swings to each value on its word ----------
const HaloGaugeFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const vals = list(c, 'values', ['0.85', '0.3']).map(Number); const T = ats(c, vals.map((_, i) => 0.4 + i)); const labs = list(c, 'labels', []); const o = outK(c);
  const cx = c.face.x, cy = c.face.y + sy(c, 40), R = Math.min(sx(c, opt(c, 'r', 400)), cy - sy(c, 330));
  const kin = k01(c, Math.max(0, T[0] - 0.45), 0.6, 'power2.out');
  let v = 0.5, li = -1; vals.forEach((val, i) => { const k = k01(c, T[i], 0.55, 'back.out(1.5)'); if (k > 0) { v = v + (val - v) * k; li = i; } });
  const low = li >= 0 && vals[li] < 0.45; const wob = low ? Math.sin(c.t * 22) * 0.035 * k01(c, T[li], 0.3) : 0;
  const A0 = 200, A1 = 340; const ang = (A0 + (A1 - A0) * clamp(v + wob)) * Math.PI / 180;     // left (red) → over the head → right (green)
  const P = (a: number, r = R) => [cx + Math.cos(a * Math.PI / 180) * r, cy + Math.sin(a * Math.PI / 180) * r];
  const arc = (a0: number, a1: number) => { const [x0, y0] = P(a0), [x1, y1] = P(a1); return `M${x0},${y0} A${R},${R} 0 0 1 ${x1},${y1}`; };
  const span = (A1 - A0) * kin; const mcol = v >= 0.5 ? '#5fe3a1' : '#ff6b5a';
  const [mx, my] = [cx + Math.cos(ang) * R, cy + Math.sin(ang) * R];
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o }}>
      <svg style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible' }} width={c.W} height={c.H}>
        <defs><linearGradient id="hg" gradientUnits="userSpaceOnUse" x1={P(A0)[0]} y1={0} x2={P(A1)[0]} y2={0}>
          <stop offset="0" stopColor="#ff4d63" /><stop offset="0.5" stopColor="#ffc35a" /><stop offset="1" stopColor="#5fe3a1" /></linearGradient></defs>
        <path d={arc(A0, A0 + span)} stroke="url(#hg)" strokeWidth={sx(c, opt(c, 'stroke', 8))} fill="none" strokeLinecap="round" opacity={0.8} style={{ filter: 'drop-shadow(0 0 12px rgba(255,255,255,0.35))' }} />
        <path d={arc(A0, A0 + span)} stroke="#fff" strokeWidth={sx(c, 2)} fill="none" opacity={0.6} transform={`translate(0,${-sx(c, 14)})`} />
        {li >= 0 && <circle cx={mx} cy={my} r={sx(c, 15)} fill="#fff" stroke={mcol} strokeWidth={sx(c, 5)} style={{ filter: glowFilter(mcol, 1.6) }} />}
      </svg>
      {li >= 0 && labs[li] && (() => { const k = k01(c, T[li], 0.4); const rgt = v >= 0.5; return (
        <div style={{ position: 'absolute', left: rgt ? mx - sx(c, 40) : mx - sx(c, 260), width: sx(c, 300), top: my + sy(c, 40), textAlign: rgt ? 'left' : 'right', direction: 'rtl',
          fontFamily: FONT.ui, fontWeight: 700, fontSize: sx(c, opt(c, 'labelSize', 36)), color: '#fff', opacity: k, filter: glowFilter(mcol, 0.6) }}>{labs[li]}</div>); })()}
    </div>
  );
};
export const GLASS_HALO_GAUGE: FxDef = {
  desc: 'Performance as a halo: a red→amber→green arc wraps over your head (behind it); a glowing marker swings to each value on its word, shakes when low, and its word appears beside it',
  options: 'values (0..1, |), at (|), labels (|), r, color',
  Behind: HaloGaugeFx,
};

// ---------- glass-library: glass ad tiles (like phone screens) stack behind your head on both sides; on `fade` they lose colour and droop (fatigue) ----------
const LibraryFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const items = list(c, 'items', []); const T = ats(c, items.map((_, i) => 0.2 + i * 0.5)); const o = outK(c); const col = glowCol(c);
  const fade = opt(c, 'fade', -1); const kf = fade >= 0 ? k01(c, fade, 0.9) : 0; const tint = list(c, 'colors', ['#ff8a3d', '#4fc38a', '#e0b84a', '#6a8cff', '#c46aff', '#ff6b8a']);
  const w = sx(c, opt(c, 'w', 210)), h = w * 1.3; const top = sy(c, opt(c, 'top', 420));
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, perspective: sx(c, 1500) }}>
      {items.map((lb, i) => {
        const k = k01(c, T[i] ?? T[0], 0.6, 'back.out(1.4)'); if (k <= 0) return null;
        const right = i % 2 === 0; const row = Math.floor(i / 2);
        const x = right ? c.face.x + sx(c, 210) + row * sx(c, 40) : c.face.x - sx(c, 210) - w - row * sx(c, 40);
        const y = top + row * (h * 1.0) + kf * kf * sy(c, 30) * (1 + i * 0.2);
        const t = tint[i % tint.length];
        return (
          <div key={i} style={{ position: 'absolute', left: x, top: y + (1 - k) * sy(c, 60), width: w, height: h, borderRadius: w * 0.14, opacity: clamp(k * 1.4) * (1 - 0.45 * kf),
            transform: `rotateY(${right ? -22 : 22}deg) rotateZ(${(right ? 1 : -1) * (4 + kf * 10)}deg) scale(${0.85 + 0.15 * k})`, filter: `grayscale(${kf}) brightness(${1 - 0.35 * kf})`,
            background: `linear-gradient(165deg, ${ka(t, 0.75)}, ${ka('#141218', 0.75)} 70%)`, border: `1.5px solid ${ka('#ffffff', 0.7)}`,
            boxShadow: `0 0 ${sx(c, 26)}px ${ka(t, 0.55 * (1 - kf))}, 0 ${sy(c, 10)}px ${sy(c, 26)}px rgba(0,0,0,0.45)` }}>
            <svg width={w} height={h} style={{ position: 'absolute', left: 0, top: 0 }}>
              <circle cx={w / 2} cy={h * 0.4} r={w * 0.16} fill={ka('#ffffff', 0.25)} stroke="#fff" strokeWidth={2} />
              <path d={`M${w / 2 - w * 0.05},${h * 0.4 - w * 0.08} L${w / 2 + w * 0.08},${h * 0.4} L${w / 2 - w * 0.05},${h * 0.4 + w * 0.08} Z`} fill="#fff" />
              <rect x={w * 0.14} y={h * 0.62} width={w * 0.72} height={h * 0.04} rx={4} fill={ka('#ffffff', 0.35)} />
            </svg>
            <div style={{ position: 'absolute', left: 0, right: 0, bottom: h * 0.08, textAlign: 'center', direction: 'rtl', fontFamily: FONT.ui, fontWeight: 800, fontSize: w * 0.15, color: '#fff' }}>{lb}</div>
          </div>
        );
      })}
      {kf > 0 && str(c, 'fadeLabel', '') && <div style={{ position: 'absolute', left: 0, width: c.W, textAlign: 'center', fontFamily: FONT.ui, fontWeight: 800, fontSize: sx(c, opt(c, 'fadeSize', 110)), direction: 'ltr',
        color: ka('#ffffff', 0.14), WebkitTextStroke: `${sx(c, 2)}px ${ka('#ffffff', 0.85 * kf)}`, filter: glowFilter(col, 0.7 * kf), opacity: kf, top: c.face.top - sy(c, opt(c, 'fadeY', 10)) }}>{str(c, 'fadeLabel', '')}</div>}
    </div>
  );
};
export const GLASS_LIBRARY: FxDef = {
  desc: 'A content library: glass ad tiles (phone-screen cards with a play button and a label) appear behind your head, alternating right/left, each on its word; on `fade` they turn grey and droop (audience fatigue), with an optional big word behind the head',
  options: 'items (|), at (|), fade (second), fadeLabel, colors (|), w, top, color',
  Behind: LibraryFx,
};

// ---------- glass-stamp: the same glass tag is stamped again and again around your head, one per word (reusing the same thing) ----------
const StampFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const T = ats(c, [0.2, 0.8, 1.4, 2.0]); const o = outK(c); const col = glowCol(c); const lab = str(c, 'label', '');
  const POS = [[-1.0, -0.55], [1.0, -0.6], [-1.05, 0.15], [1.05, 0.1], [-0.6, -1.0], [0.6, -1.0]];
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o }}>
      {T.map((t, i) => { const k = k01(c, t, 0.35, 'back.out(2.4)'); if (k <= 0) return null; const [px, py] = POS[i % POS.length];
        const x = c.face.x + px * sx(c, 330), y = c.face.y + py * sy(c, 300); const fresh = i === T.filter((tt) => c.t >= tt).length - 1;
        return (
          <div key={i} style={{ position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) rotate(${(i % 2 ? 1 : -1) * 8}deg) scale(${1.6 - 0.6 * k})`, opacity: clamp(k * 1.5) * (fresh ? 1 : 0.7),
            padding: `${sy(c, 14)}px ${sx(c, 30)}px`, borderRadius: sx(c, 22), whiteSpace: 'nowrap', direction: 'rtl',
            background: `linear-gradient(160deg, ${ka(col, 0.6)}, ${ka('#141218', 0.6)})`, border: `2px solid ${ka('#ffffff', 0.85)}`,
            boxShadow: `0 0 ${sx(c, fresh ? 22 : 8)}px ${ka(col, 0.5)}, 0 ${sy(c, 8)}px ${sy(c, 20)}px rgba(0,0,0,0.4)`,
            fontFamily: FONT.ui, fontWeight: 800, fontSize: sx(c, opt(c, 'size', 34)), color: '#fff' }}>{lab}</div>
        ); })}
    </div>
  );
};
export const GLASS_STAMP: FxDef = {
  desc: 'Repetition: the same glass tag (e.g. «عرض فائز») is stamped again and again around your head, one stamp per word — the last one glows',
  options: 'label, at (per stamp, |), color',
  Behind: StampFx,
};

// ---------- glass-stretch: a glass timeline bar behind your head — appears short on one month, then stretches across the frame (a long period), then dulls ----------
const StretchFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const T = ats(c, [0.2, 2.0, 4.0]); const o = outK(c); const col = glowCol(c); const L = list(c, 'labels', ['سبتمبر', 'نوفمبر']);
  const y = sy(c, opt(c, 'y', 0)) || c.face.top + sy(c, 60); const xr = sx(c, 1000), xl = sx(c, 80);
  const kin = k01(c, T[0], 0.5); const ks = k01(c, T[1], 1.2, 'power2.inOut'); const kd = T[2] !== undefined ? k01(c, T[2], 0.8) : 0;
  const x0 = xr, x1 = lerp(xr - sx(c, 180), xl, ks); const h = sy(c, opt(c, 'h', 14));
  const ticks = Array.from({ length: 9 }, (_, i) => i / 8);
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o * clamp(kin * 1.4), filter: `grayscale(${kd * 0.8})` }}>
      <div style={{ position: 'absolute', left: x1, top: y - h / 2, width: x0 - x1, height: h, borderRadius: h,
        background: `linear-gradient(270deg, ${col}, ${ka(col, 0.25 + 0.5 * (1 - kd))})`, boxShadow: `0 0 ${sx(c, 14 * (1 - kd) + 4)}px ${ka(col, 0.55)}`, border: `1.5px solid ${ka('#ffffff', 0.8)}` }} />
      {ticks.map((u, i) => { const x = x0 - u * (x0 - x1); return <div key={i} style={{ position: 'absolute', left: x - 2, top: y + h, width: 4, height: sy(c, 18), background: ka('#ffffff', 0.6 * ks) }} />; })}
      <div style={{ position: 'absolute', left: x0 - sx(c, 200), width: sx(c, 200), top: y - h - sy(c, 62), textAlign: 'right', direction: 'rtl', fontFamily: FONT.ui, fontWeight: 700, fontSize: sx(c, 36), color: '#fff', filter: glowFilter(col, 0.5) }}>{L[0]}</div>
      {ks > 0.6 && <div style={{ position: 'absolute', left: x1, width: sx(c, 220), top: y - h - sy(c, 62), textAlign: 'left', direction: 'rtl', fontFamily: FONT.ui, fontWeight: 700, fontSize: sx(c, 36), color: '#fff', opacity: clamp((ks - 0.6) * 2.5), filter: glowFilter(col, 0.5) }}>{L[1]}</div>}
    </div>
  );
};
export const GLASS_STRETCH: FxDef = {
  desc: 'A long period: a glass timeline bar behind your head appears short on its first month, then stretches across the whole frame (behind the head) to the last month, then dulls (people got bored)',
  options: 'labels (first|last), at (appear | stretch | dull), y, color',
  Behind: StretchFx,
};

// ---------- glass-months: twelve glowing dots arc around your head and light one after another — the whole year ----------
const MonthsFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const T = ats(c, [0.1, 1.4]); const o = outK(c); const col = glowCol(c);
  const cx = c.face.x, cy = c.face.y + sy(c, 40), R = Math.min(sx(c, opt(c, 'r', 410)), cy - sy(c, 330));
  const n = 12; const kl = k01(c, T[0], Math.max(0.3, T[1] - T[0]), 'none');
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o }}>
      <svg style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible' }} width={c.W} height={c.H}>
        {Array.from({ length: n }, (_, i) => { const a = (340 - (140 * i) / (n - 1)) * Math.PI / 180; const x = cx + Math.cos(a) * R, y = cy + Math.sin(a) * R;
          const on = clamp(kl * n - i); const kin = k01(c, T[0] - 0.4 + i * 0.02, 0.4);
          return <g key={i} opacity={kin}><circle cx={x} cy={y} r={sx(c, opt(c, 'dot', 10) * (1 + 0.35 * on))} fill={on > 0 ? col : ka('#ffffff', 0.12)} stroke="#fff" strokeWidth={sx(c, 2)} style={{ filter: on > 0 ? glowFilter(col, 1.2) : undefined }} /></g>; })}
      </svg>
      {str(c, 'label', '') && <div style={{ position: 'absolute', left: 0, width: c.W, top: cy - R - sy(c, 10), textAlign: 'center', direction: 'rtl', fontFamily: FONT.ui, fontWeight: 900, fontSize: sx(c, 52), color: '#fff', opacity: k01(c, T[1] - 0.2, 0.4), filter: glowFilter(col, 0.9) }}>{str(c, 'label', '')}</div>}
    </div>
  );
};
export const GLASS_MONTHS: FxDef = {
  desc: 'The whole year: twelve glowing dots arc over your head (behind it) and light one after another; an optional word appears above when they are all lit',
  options: 'at (start | all lit), label, r, color',
  Behind: MonthsFx,
};

// ======================= V1.9 — ads & persuasion set: a phone beside you, a cart that fills, a leaking funnel =======================

const PhoneAd: React.FC<{ c: FxCtx; x: number; y: number; w: number; k: number; swipes: number[]; tired: number; gone: number }> = ({ c, x, y, w, k, swipes, tired, gone }) => {
  const h = w * 1.95, col = glowCol(c), pitch = h * 0.9;
  const off = swipes.reduce((a, t) => a + k01(c, t, 0.5, 'power3.inOut'), 0) + gone * 5;
  const n = swipes.length + 8;
  return (
    <div style={{ position: 'absolute', left: x, top: y + (1 - k) * sy(c, 90), width: w, height: h, opacity: clamp(k * 1.3), borderRadius: w * 0.17, overflow: 'hidden',
      transform: `perspective(${sx(c, 1100)}px) rotateY(16deg) rotateZ(-3deg)`, filter: `saturate(${1 - 0.85 * tired}) brightness(${1 - 0.3 * tired})`,
      background: `linear-gradient(160deg, ${ka('#ffffff', 0.2)}, ${ka('#0d0a08', 0.62)} 45%)`, border: `${sx(c, 2.4)}px solid ${ka('#ffffff', 0.78)}`,
      boxShadow: `0 0 ${sx(c, 26)}px ${ka(col, 0.4 * (1 - tired))}, 0 ${sy(c, 14)}px ${sy(c, 34)}px rgba(0,0,0,0.5)` }}>
      <div style={{ position: 'absolute', inset: 0, filter: gone > 0 && gone < 1 ? `blur(${Math.sin(gone * Math.PI) * 5}px)` : undefined }}>
        {Array.from({ length: n }, (_, i) => {
          const ty = h * 0.05 + (i - off) * pitch; if (ty > h || ty < -pitch) return null;
          return (
            <div key={i} style={{ position: 'absolute', left: w * 0.09, right: w * 0.09, top: ty, height: pitch * 0.93, borderRadius: w * 0.11,
              background: `linear-gradient(170deg, ${ka(col, 0.5)}, ${ka(col, 0.1)})`, border: `1px solid ${ka('#ffffff', 0.35)}` }}>
              <svg viewBox="0 0 100 100" style={{ position: 'absolute', left: '18%', top: '16%', width: '64%' }} fill="none" stroke="#fff" strokeWidth={4} strokeLinejoin="round" strokeLinecap="round">
                <path d="M50 12 L86 30 V70 L50 90 L14 70 V30 Z" fill={ka('#ffffff', 0.14)} /><path d="M14 30 L50 49 L86 30 M50 49 V90 M32 21 L68 40" /></svg>
              <div style={{ position: 'absolute', left: '12%', right: '12%', bottom: '9%', height: '15%', borderRadius: 99, background: ka('#ffffff', 0.92), color: '#1d1510',
                display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: FONT.ui, fontWeight: 700, fontSize: w * 0.125, direction: 'rtl' }}>اشترِ الآن</div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

// ---------- glass-ad-feed: a small glass phone beside your head where the SAME ad keeps coming back; a day counter; then the viewer flicks it away ----------
const AdFeedFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const S = list(c, 'swipes', []).map(Number); const o = outK(c); const tIn = opt(c, 'in', 0.05); const tGone = opt(c, 'gone', -1);
  const k = k01(c, tIn, 0.8, 'power3.out'); const w = sx(c, opt(c, 'w', 172)), x = sx(c, opt(c, 'x', 78)), y = sy(c, opt(c, 'y', 520));
  const done = S.filter((t) => c.t >= t + 0.2).length; const d0 = opt(c, 'day', 1); const tired = clamp(opt(c, 'tired0', 0) + (S.length ? S.reduce((a, t) => a + k01(c, t, 0.6), 0) / S.length : 0) * opt(c, 'tired', 0));
  const last = S.filter((t) => c.t >= t + 0.2).slice(-1)[0] ?? tIn; const pop = k01(c, last + 0.05, 0.35, 'power2.out');
  const unit = str(c, 'unit', '');
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, filter: `blur(${(1 - o) * 8}px)` }}>
      <PhoneAd c={c} x={x} y={y} w={w} k={k} swipes={S} tired={tired} gone={tGone >= 0 ? k01(c, tGone, 0.8, 'power3.out') : 0} />
      {unit && <div style={{ position: 'absolute', left: x - sx(c, 30), width: w + sx(c, 60), top: y - sy(c, 66), textAlign: 'center', direction: 'rtl', fontFamily: FONT.ui, fontWeight: 700, fontSize: sx(c, 38), color: '#fff',
        opacity: k * (0.4 + 0.6 * pop), transform: `translateY(${(1 - pop) * sy(c, 10)}px)`, filter: glowFilter(glowCol(c), 0.5) }}>{unit} {d0 + done}</div>}
    </div>
  );
};
export const GLASS_AD_FEED: FxDef = {
  desc: 'Ad repetition: a small glass phone rises beside your head showing an ad; on each `swipes` word the feed scrolls and the SAME ad comes back while a day counter ticks and the ad loses its colour; on `gone` the viewer flicks it away',
  options: 'swipes (seconds |), gone (second), unit (counter word), day (first number), tired (0..1 colour loss), tired0, x, y, w, color',
  Behind: AdFeedFx,
};

// ---------- glass-cart: persuasion as a cart that fills — each message travels behind your head and drops into it; it glows only when full ----------
const CartFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const H = list(c, 'hits', []).map(Number), L = list(c, 'levels', H.map((_, i) => String((i + 1) / H.length))).map(Number);
  const o = outK(c), col = glowCol(c); const tIn = opt(c, 'in', 0.05), k = k01(c, tIn, 0.7, 'power3.out');
  const s = sx(c, opt(c, 'size', 168)), x = sx(c, opt(c, 'x', 846)), y = sy(c, opt(c, 'y', 560)); const fx0 = sx(c, opt(c, 'from', 250)), fy0 = sy(c, opt(c, 'fromY', 640)); const FL = 0.62;
  let lv = opt(c, 'level0', 0); H.forEach((t, i) => { lv = lerp(lv, L[i] ?? 1, k01(c, t, 0.6, 'power2.out')); });
  const shake = opt(c, 'shake', -1); const sk = shake >= 0 && c.t > shake ? Math.sin((c.t - shake) * 26) * Math.exp(-(c.t - shake) * 5) * sx(c, 8) : 0;
  const full = opt(c, 'full', -1); const kf = full >= 0 ? k01(c, full, 0.7, 'power2.out') : 0;
  const hit = H.reduce((a, t) => Math.max(a, c.t >= t ? Math.exp(-(c.t - t) * 6) : 0), 0);
  const top = 66 - 38 * lv; const wv = (p: number) => Math.sin(c.t * 4 + p) * 1.3 * (lv > 0.02 ? 1 : 0);
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, filter: `blur(${(1 - o) * 8}px)` }}>
      {H.map((t, i) => { const u = clamp((c.t - (t - FL)) / FL); if (u <= 0 || u >= 1) return null; const v = u * u * (3 - 2 * u);
        const px = lerp(fx0, x + s * 0.58, v), py = lerp(fy0, y + s * 0.3, v) - Math.sin(v * Math.PI) * sy(c, 150);
        return <div key={i} style={{ position: 'absolute', left: px - sx(c, 12), top: py - sx(c, 9), width: sx(c, 26), height: sx(c, 18), borderRadius: sx(c, 5), background: ka('#ffffff', 0.92), boxShadow: `0 0 ${sx(c, 18)}px ${sx(c, 4)}px ${ka(col, 0.65)}`, opacity: Math.min(1, u * 6) }} />; })}
      <svg viewBox="0 0 100 100" width={s} height={s} style={{ position: 'absolute', left: x + sk, top: y + (1 - k) * sy(c, 60), overflow: 'visible', opacity: clamp(k * 1.3), transform: `scale(${1 + 0.05 * hit + 0.07 * kf})`, filter: glowFilter(col, 0.8 + 0.9 * kf) }}>
        <defs><clipPath id="cartclip"><path d="M22 28 H94 L82 66 H32 Z" /></clipPath>
          <linearGradient id="cartliq" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={mix('#ffffff', col, 0.45)} /><stop offset="1" stopColor={col} /></linearGradient></defs>
        <path d="M22 28 H94 L82 66 H32 Z" fill={ka('#ffffff', 0.1)} />
        <g clipPath="url(#cartclip)"><path d={`M10 ${top + wv(0)} Q34 ${top - 2 + wv(1.5)} 58 ${top + wv(3)} T104 ${top + wv(4.5)} V80 H10 Z`} fill="url(#cartliq)" opacity={lv > 0.01 ? 0.9 : 0} /></g>
        <path d="M4 14 H17 L32 66 H82 L94 28 H22" fill="none" stroke="#fff" strokeWidth={3.4} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - k} />
        <circle cx={41} cy={81} r={5} fill="none" stroke="#fff" strokeWidth={3.2} opacity={k} /><circle cx={73} cy={81} r={5} fill="none" stroke="#fff" strokeWidth={3.2} opacity={k} />
        {kf > 0 && <path d="M45 47 L55 57 L74 37" fill="none" stroke="#fff" strokeWidth={5} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - kf} />}
      </svg>
    </div>
  );
};
export const GLASS_CART: FxDef = {
  desc: 'Persuasion: a thin glass shopping cart beside your head fills with light — each message travels behind your head and drops into it on its word (`hits`), raising the level; `shake` = not enough yet; `full` = it glows and gets a tick',
  options: 'hits (seconds |), levels (0..1 |), level0, shake (second), full (second), from, fromY, x, y, size, color',
  Behind: CartFx,
};

// ---------- glass-funnel: a tall thin glass funnel stands beside your head; people fall in from the top; on `leak` they slip out early; on `close` a lid shuts and the rest fade ----------
const FunnelFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const o = outK(c), col = glowCol(c); const k = k01(c, opt(c, 'in', 0.05), 0.9, 'power3.out'); const leak = opt(c, 'leak', 1e9), close = opt(c, 'close', 1e9);
  const cx = sx(c, opt(c, 'x', 152)), wT = sx(c, opt(c, 'w', 166)) / 2, wB = wT * 0.27, y0 = sy(c, opt(c, 'y', 540)), H = sy(c, opt(c, 'h', 400)); const kc = k01(c, close, 0.45, 'power3.out');
  const NECK = 0.62; const half = (u: number) => lerp(wT, wB, clamp(u / NECK)); const every = opt(c, 'every', 0.3), P = opt(c, 'speed', 2.6); const RED = '#ff7a66';
  const pts = (g: number) => `M${cx + g * wT},${y0} L${cx + g * wB},${y0 + H * NECK} V${y0 + H}`; const n = Math.ceil(c.d / every);
  const fade = c.t > close ? Math.exp(-(c.t - close) * 0.9) : 1;
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, filter: `blur(${(1 - o) * 8}px)` }}>
      <svg style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible' }} width={c.W} height={c.H}>
        <defs><linearGradient id="fnl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#fff" stopOpacity={0.2} /><stop offset="1" stopColor={col} stopOpacity={0.12} /></linearGradient></defs>
        <g opacity={k} style={{ filter: glowFilter(col, 0.7) }}>
          <path d={`M${cx - wT},${y0} L${cx - wB},${y0 + H * NECK} V${y0 + H} H${cx + wB} V${y0 + H * NECK} L${cx + wT},${y0} Z`} fill="url(#fnl)" />
          {[-1, 1].map((g) => <path key={g} d={pts(g)} fill="none" stroke="#fff" strokeWidth={sx(c, 3.4)} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - k} />)}
          <path d={`M${cx - wT * (1 - kc)},${y0} H${cx - wT} M${cx + wT * (1 - kc)},${y0} H${cx + wT}`} stroke={RED} strokeWidth={sx(c, 6)} strokeLinecap="round" opacity={kc > 0 ? 1 : 0} />
        </g>
        {Array.from({ length: n }, (_, i) => {
          const t0 = 0.4 + i * every; const age = c.t - t0; if (age < 0 || t0 > close - 0.1) return null;
          const rr = Math.abs((Math.sin((i + 1) * 12.9898) * 43758.5453) % 1), sd = rr * 2 - 1; const exitU = 0.2 + 0.28 * rr; const out = t0 + exitU * P > leak && i % 5 !== 0; const u = age / P;
          let x = cx + sd * 0.62 * half(Math.max(0, u)), y = lerp(y0 - sy(c, 46), y0 + H + sy(c, 30), Math.min(1, u)), op = clamp(u * 10) * clamp((1.02 - u) * 10), cc = u > 0.72 ? '#ffffff' : mix('#ffffff', col, 0.35), rot = 0;
          if (out && u > exitU) { const q = (u - exitU) * P, g = sd < 0 ? -1 : 1; const yE = lerp(y0 - sy(c, 46), y0 + H + sy(c, 30), exitU);
            x = cx + sd * 0.62 * half(exitU) + g * (sx(c, 95) * (1 - Math.exp(-q * 2.6))); y = yE + q * q * sy(c, 210); rot = g * q * 50; op = clamp(1.15 - q * 1.1); cc = RED; }
          if (op <= 0) return null;
          return (<g key={i} opacity={op * fade * k} style={{ filter: `drop-shadow(0 0 ${sx(c, 6)}px ${ka(cc === RED ? RED : col, 0.7)})` }} transform={`translate(${x},${y}) rotate(${rot})`}>
            <circle cx={0} cy={-sx(c, 8)} r={sx(c, 7)} fill={cc} /><path d={`M${-sx(c, 12)},${sx(c, 14)} a${sx(c, 12)},${sx(c, 12)} 0 0 1 ${sx(c, 24)},0 Z`} fill={cc} /></g>); })}
      </svg>
    </div>
  );
};
export const GLASS_FUNNEL: FxDef = {
  desc: 'Marketing funnel: a tall thin glass funnel stands beside your head (partly behind it), small people fall in from the top and pass through; from `leak` most of them slip out through the walls early (red); on `close` a lid shuts so nobody new enters and the rest fade',
  options: 'leak (second), close (second), x (centre), y, w, h, every (seconds between people), speed, color',
  Behind: FunnelFx,
};

// ======================= V1.9.2 — customer temperature set: cold = new to you, warm = knows you =======================
const COLD = '#a9cdea';
const Person: React.FC<{ x: number; y: number; s: number; col: string; fill?: number; k?: number; op?: number; glow?: number }> = ({ x, y, s, col, fill = 0.25, k = 1, op = 1, glow = 0.8 }) => (
  <g transform={`translate(${x},${y}) scale(${s / 100})`} opacity={op * clamp(k * 1.4)} style={{ filter: glowFilter(col, glow) }}>
    <circle cx={0} cy={-26} r={19} fill={ka(col, fill)} stroke={mix('#ffffff', col, 0.25)} strokeWidth={4.5} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - k} />
    <path d="M-36 42 C-36 12 -20 2 0 2 C20 2 36 12 36 42 Z" fill={ka(col, fill)} stroke={mix('#ffffff', col, 0.25)} strokeWidth={4.5} strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - k} />
  </g>
);
const Tag: React.FC<{ c: FxCtx; x: number; y: number; k: number; text: string; col: string; size?: number }> = ({ c, x, y, k, text, col, size = 34 }) => (
  <div style={{ position: 'absolute', left: x - sx(c, 200), width: sx(c, 400), top: y, textAlign: 'center', direction: 'rtl', whiteSpace: 'nowrap', fontFamily: FONT.ui, fontWeight: 700, fontSize: sx(c, size), color: '#fff',
    opacity: clamp(k * 1.3), transform: `translateY(${(1 - k) * sy(c, 12)}px)`, filter: glowFilter(col, 0.45) }}>{text}</div>
);
const svgFull: React.CSSProperties = { position: 'absolute', left: 0, top: 0, overflow: 'visible' };

// ---------- glass-two-people: a stranger (cold) on one side of you and someone who knows you (warm) on the other; the SAME message sent to both does not fit ----------
const TwoPeopleFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const T = ats(c, [0.2, 1.6]); const o = outK(c); const warm = glowCol(c); const L = list(c, 'labels', ['جديد', 'يعرفك']); const same = opt(c, 'same', -1), wrong = opt(c, 'wrong', -1);
  const xl = sx(c, opt(c, 'xl', 140)), xr = sx(c, opt(c, 'xr', 940)), y = sy(c, opt(c, 'y', 720)), s = sx(c, opt(c, 'size', 128));
  const ks = same >= 0 ? k01(c, same, 0.5, 'back.out(1.6)') : 0; const kw = wrong >= 0 ? k01(c, wrong, 0.35) : 0; const sh = kw > 0 ? Math.sin((c.t - wrong) * 28) * Math.exp(-(c.t - wrong) * 5) * sx(c, 9) : 0;
  const cols = [COLD, warm]; const bub = (x: number, i: number) => ks > 0 && (
    <div key={i} style={{ position: 'absolute', left: x - sx(c, 62) + (i === 0 ? sh : 0), top: y - sy(c, 190), width: sx(c, 124), height: sy(c, 74), borderRadius: sx(c, 24), transform: `scale(${ks})`, transformOrigin: '50% 100%',
      background: `linear-gradient(160deg, ${ka(i === 0 && kw > 0 ? mix('#ffffff', '#ff7a66', kw) : '#ffffff', 0.34)}, ${ka('#15100c', 0.5)})`, border: `${sx(c, 2.4)}px solid ${ka(i === 0 ? mix('#ffffff', '#ff7a66', kw) : '#ffffff', 0.85)}`, boxShadow: `0 0 ${sx(c, 18)}px ${ka(i === 0 && kw > 0.5 ? '#ff7a66' : warm, 0.35)}`,
      display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'center', gap: sy(c, 11) }}>
      {[0.62, 0.42].map((w, j) => <div key={j} style={{ width: `${w * 100}%`, height: sy(c, 8), borderRadius: 9, background: ka('#ffffff', 0.92) }} />)}
    </div>);
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, filter: `blur(${(1 - o) * 8}px)` }}>
      <svg style={svgFull} width={c.W} height={c.H}>{[xl, xr].map((x, i) => { const k = k01(c, T[i], 0.8, 'power2.out'); return k > 0 ? <Person key={i} x={x} y={y} s={s} col={cols[i]} fill={i ? 0.55 : 0.12} k={k} /> : null; })}</svg>
      {[xl, xr].map((x, i) => <Tag key={i} c={c} x={x} y={y + sy(c, 72)} k={k01(c, T[i] + 0.2, 0.45)} text={L[i] ?? ''} col={cols[i]} />)}
      {[xl, xr].map(bub)}
    </div>
  );
};
export const GLASS_TWO_PEOPLE: FxDef = {
  desc: 'New customer vs a customer who knows you: a cold outline person on one side of your head and a warm glowing one on the other, each on its word; `same` gives both the SAME message bubble; `wrong` shakes the stranger’s bubble red (it does not fit)',
  options: 'at (stranger | known), labels (|), same (second), wrong (second), xl, xr, y, size, color',
  Behind: TwoPeopleFx,
};

// ---------- glass-radar: prospecting — a glass radar sweeps and finds new (cold) people; on `exclude` the ones who already know you (warm) are pushed out ----------
const RadarFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const o = outK(c), warm = glowCol(c); const k = k01(c, opt(c, 'in', 0.05), 0.8, 'power3.out'); const ex = opt(c, 'exclude', -1), en = opt(c, 'enter', -1);
  const x = sx(c, opt(c, 'x', 146)), y = sy(c, opt(c, 'y', 700)), R = sx(c, opt(c, 'r', 98)); const P = 2.6, a0 = (c.t / P) * 360; const D = Math.PI / 180;
  const pts = [[-70, 0.62, 0], [15, 0.5, 1], [75, 0.72, 0], [140, 0.42, 0], [205, 0.7, 0], [262, 0.5, 1], [318, 0.8, 0]];
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, filter: `blur(${(1 - o) * 8}px)` }}>
      <svg style={svgFull} width={c.W} height={c.H}>
        <defs><radialGradient id="rdg"><stop offset="0" stopColor={COLD} stopOpacity={0.28} /><stop offset="1" stopColor="#0f1720" stopOpacity={0.4} /></radialGradient></defs>
        <g opacity={clamp(k * 1.3)} transform={`translate(${x},${y}) scale(${0.8 + 0.2 * k})`}>
          <g style={{ filter: glowFilter(COLD, 0.7) }}><circle r={R} fill="url(#rdg)" stroke="#fff" strokeWidth={sx(c, 3.2)} />
            {[0.66, 0.33].map((q) => <circle key={q} r={R * q} fill="none" stroke={ka('#ffffff', 0.35)} strokeWidth={sx(c, 1.6)} />)}</g>
          {Array.from({ length: 14 }, (_, i) => { const a = (a0 - i * 4) * D, b = (a0 - (i + 1) * 4) * D; return <path key={i} d={`M0 0 L${Math.cos(a) * R} ${Math.sin(a) * R} A${R} ${R} 0 0 0 ${Math.cos(b) * R} ${Math.sin(b) * R} Z`} fill={ka(COLD, 0.42 * (1 - i / 14))} />; })}
          {pts.map(([an, rr, known], i) => {
            const hit = (((an - 0) % 360) + 360) % 360 / 360 * P; const n = Math.floor((c.t - hit) / P); if (c.t < hit) return null; const since = c.t - hit - n * P; const first = clamp((c.t - hit) * 4); const pulse = Math.exp(-since * 2.2);
            const q = known && ex >= 0 ? k01(c, ex + i * 0.06, 0.8, 'power3.inOut') : 0; const d = (rr + q * (1.42 - rr)) * R; const col = known ? warm : COLD;
            return <g key={i} opacity={first * (1 - 0.4 * q) * (known && ex >= 0 ? 1 - k01(c, ex + 1.1, 0.8) : 1)}><Person x={Math.cos(an * D) * d} y={Math.sin(an * D) * d} s={sx(c, 27) * (1 + 0.25 * pulse)} col={col} fill={0.75} glow={0.35 + 0.6 * pulse} /></g>; })}
          {ex >= 0 && c.t > ex && <circle r={R} fill="none" stroke={warm} strokeWidth={sx(c, 6)} opacity={Math.exp(-(c.t - ex) * 1.6)} />}
          {en >= 0 && c.t > en && (() => { const q = k01(c, en, 1.0, 'power2.inOut'); return <Person x={0} y={lerp(-R * 1.6, 0, q)} s={sx(c, 48)} op={clamp(q * 5)} col={mix(COLD, warm, q)} fill={0.7} />; })()}
        </g>
      </svg>
      {str(c, 'label', '') && <Tag c={c} x={x} y={y + R + sy(c, 22)} k={k01(c, opt(c, 'in', 0.05) + 0.35, 0.45)} text={str(c, 'label', '')} col={COLD} size={32} />}
    </div>
  );
};
export const GLASS_RADAR: FxDef = {
  desc: 'Prospecting: a small glass radar beside your head sweeps and lights up new people (cold); on `exclude` the ones who already know you (warm) are pushed out of the circle; optional `enter`: one person walks in and warms up',
  options: 'exclude (second), enter (second), label, x, y, r, color',
  Behind: RadarFx,
};

// ---------- glass-return: retargeting — one person beside your head warms up as each follow-up (ad, reminder, answer) reaches them on its word ----------
const ICONS: Record<string, React.ReactNode> = {
  play: <path d="M-12 -17 L18 0 L-12 17 Z" />,
  bell: <><path d="M-17 12 C-12 6 -13 -2 -12 -7 C-10 -17 10 -17 12 -7 C13 -2 12 6 17 12 Z" /><path d="M-5 17 a5 5 0 0 0 10 0" /></>,
  ask: <><path d="M-10 -8 C-10 -21 11 -21 11 -8 C11 0 0 0 0 9" /><circle cx={0} cy={17} r={1.6} /></>,
  check: <path d="M-15 1 L-4 13 L17 -12" />,
};
const ReturnFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const o = outK(c), warm = glowCol(c); const T = ats(c, [1, 2, 3]), I = list(c, 'icons', ['play', 'bell', 'ask']); const solve = opt(c, 'solve', -1);
  const px = sx(c, opt(c, 'x', 940)), py = sy(c, opt(c, 'y', 800)), ix = sx(c, opt(c, 'ix', 146)), iy = sy(c, opt(c, 'iy', 520)), gap = sy(c, opt(c, 'gap', 122)); const kin = k01(c, opt(c, 'in', 0.05), 0.8, 'power2.out');
  const w = T.reduce((a, t) => a + k01(c, t + 0.55, 0.5), 0) / T.length; const col = mix(COLD, warm, w); const hit = T.reduce((a, t) => Math.max(a, c.t > t + 0.55 ? Math.exp(-(c.t - t - 0.55) * 5) : 0), 0);
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, filter: `blur(${(1 - o) * 8}px)` }}>
      <svg style={svgFull} width={c.W} height={c.H}>
        <Person x={px} y={py} s={sx(c, 136) * (1 + 0.06 * hit)} col={col} fill={0.12 + 0.5 * w} k={kin} glow={0.7 + 0.7 * hit} />
        {T.map((t, i) => { const k = k01(c, t, 0.45, 'back.out(1.7)'); if (k <= 0) return null; const y = iy + i * gap; const u = clamp((c.t - t - 0.1) / 0.5), v = u * u * (3 - 2 * u); const ks = i === T.length - 1 && solve >= 0 ? k01(c, solve, 0.5) : 0;
          return (<g key={i}>
            {u > 0 && u < 1 && <circle cx={lerp(ix, px, v)} cy={lerp(y, py - sy(c, 20), v) - Math.sin(v * Math.PI) * sy(c, 60)} r={sx(c, 9)} fill="#fff" style={{ filter: glowFilter(warm, 1.5) }} />}
            <g transform={`translate(${ix},${y}) scale(${(sx(c, 1.25)) * k})`} style={{ filter: glowFilter(warm, 0.7) }}>
              <rect x={-40} y={-40} width={80} height={80} rx={24} fill={ka(warm, 0.26)} stroke={ka('#ffffff', 0.85)} strokeWidth={2.4} />
              <g fill="none" stroke="#fff" strokeWidth={4.6} strokeLinecap="round" strokeLinejoin="round"><g opacity={1 - ks}>{ICONS[I[i]] ?? ICONS.play}</g>{ks > 0 && <g opacity={ks}>{ICONS.check}</g>}</g></g>
          </g>); })}
      </svg>
      {str(c, 'label', '') && <Tag c={c} x={px} y={py + sy(c, 78)} k={k01(c, 0.4, 0.45)} text={str(c, 'label', '')} col={col} />}
    </div>
  );
};
export const GLASS_RETURN: FxDef = {
  desc: 'Retargeting: a cold person on one side of your head warms up step by step — on each word a small glass follow-up (play = another ad, bell = reminder, ask = question) appears on the other side and sends a spark behind your head to them; `solve` turns the last one into a tick',
  options: 'at (|), icons (play|bell|ask|check), solve (second), label, x, y, ix, iy, gap, color',
  Behind: ReturnFx,
};

// ---------- glass-link: two teams on both sides of you joined by a glowing line that runs behind your head; pulses travel between them ----------
const LinkFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const o = outK(c), warm = glowCol(c); const T = ats(c, [0.1, 0.9]), L = list(c, 'labels', ['ميديا باير', 'كونتنت']), link = opt(c, 'link', 1.6), P = list(c, 'pulses', []).map(Number);
  const xr = sx(c, opt(c, 'xr', 938)), xl = sx(c, opt(c, 'xl', 142)), y = sy(c, opt(c, 'y', 640)), r = sx(c, 56); const kl = k01(c, link, 0.9, 'power2.inOut'); const bow = sy(c, opt(c, 'bow', 150));
  const at = (u: number) => [lerp(xr - r, xl + r, u), y - Math.sin(u * Math.PI) * bow] as const; const path = Array.from({ length: 41 }, (_, i) => at(i / 40)).map(([a, b], i) => `${i ? 'L' : 'M'}${a},${b}`).join(' ');
  const auto = c.t > link + 0.9 ? ((c.t - link) * 0.55) % 1 : -1;
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, filter: `blur(${(1 - o) * 8}px)` }}>
      <svg style={svgFull} width={c.W} height={c.H}>
        <path d={path} fill="none" stroke={mix('#ffffff', warm, 0.4)} strokeWidth={sx(c, 4)} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - kl} style={{ filter: glowFilter(warm, 0.9) }} />
        {auto >= 0 && [auto, 1 - auto].map((u, i) => { const [a, b] = at(u); return <circle key={i} cx={a} cy={b} r={sx(c, 7)} fill="#fff" style={{ filter: glowFilter(warm, 1.4) }} />; })}
        {[xr, xl].map((x, i) => { const k = k01(c, T[i], 0.6, 'back.out(1.5)'); if (k <= 0) return null; const p = P.reduce((a, t, j) => (j % 2 === i && c.t > t ? Math.max(a, Math.exp(-(c.t - t) * 3.5)) : a), 0);
          return (<g key={i} transform={`translate(${x},${y}) scale(${k * (1 + 0.09 * p)})`} style={{ filter: glowFilter(warm, 0.8 + p) }}>
            <circle r={r} fill={ka(warm, 0.24 + 0.3 * p)} stroke="#fff" strokeWidth={sx(c, 3.2)} />
            <g transform={`scale(${sx(c, 1.05)})`} fill="none" stroke="#fff" strokeWidth={4} strokeLinecap="round" strokeLinejoin="round">
              {i === 0 ? <path d="M-22 18 V4 M-7 18 V-6 M8 18 V-1 M23 18 V-18 M-22 -8 L-7 -18 L8 -13 L22 -26" /> : <><rect x={-24} y={-17} width={33} height={34} rx={8} /><path d="M9 -5 L25 -14 V14 L9 5" /></>}</g></g>); })}
      </svg>
      {[xr, xl].map((x, i) => <Tag key={i} c={c} x={x} y={y + r + sy(c, 16)} k={k01(c, T[i] + 0.2, 0.45)} text={L[i] ?? ''} col={warm} />)}
    </div>
  );
};
export const GLASS_LINK: FxDef = {
  desc: 'Two teams that must talk: a glass node on each side of your head (chart = media buyer, camera = content), a glowing line runs behind your head and joins them on `link`, light travels both ways; `pulses` flash the nodes in turn (right, left, right…) as each side speaks',
  options: 'at (right | left), labels (right|left), link (second), pulses (seconds |), xr, xl, y, bow, color',
  Behind: LinkFx,
};

// ---------- glass-stages: a customer walks down three stages beside your head and warms from cold to gold, one per word ----------
const StagesFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const o = outK(c), warm = glowCol(c); const T = ats(c, [0.4, 1.2, 2]), L = list(c, 'labels', ['البداية', 'النص', 'النهاية']); const x = sx(c, opt(c, 'x', 98)), y0 = sy(c, opt(c, 'y', 540)), gap = sy(c, opt(c, 'gap', 150)); const n = T.length;
  const kin = k01(c, opt(c, 'in', 0.05), 0.9, 'power2.out'); let pos = 0; T.forEach((t, i) => { if (i) pos = lerp(pos, i, k01(c, t - 0.05, 0.6, 'power3.inOut')); }); const seen = k01(c, T[0], 0.5, 'back.out(1.6)');
  const cl = (i: number) => mix(COLD, warm, i / (n - 1)); const all = opt(c, 'all', -1); const ka_ = all >= 0 ? k01(c, all, 0.6) : 0;
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, filter: `blur(${(1 - o) * 8}px)` }}>
      <svg style={svgFull} width={c.W} height={c.H}>
        <defs><linearGradient id="stg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={COLD} /><stop offset="1" stopColor={warm} /></linearGradient></defs>
        <rect x={x - sx(c, 2.5)} y={y0} width={sx(c, 5)} height={gap * (n - 1) * kin} rx={3} fill="url(#stg)" opacity={0.75} />
        {T.map((t, i) => { const k = k01(c, t, 0.5); const kn = clamp(kin * n - i); return <g key={i} style={{ filter: glowFilter(cl(i), 0.4 + 0.8 * k) }}><circle cx={x} cy={y0 + i * gap} r={sx(c, 15) * kn} fill={ka(cl(i), 0.2 + 0.8 * Math.max(k, ka_))} stroke="#fff" strokeWidth={sx(c, 3)} /></g>; })}
        {seen > 0 && <Person x={x} y={y0 + pos * gap - sy(c, 4)} s={sx(c, 74) * seen} col={mix(COLD, warm, pos / (n - 1))} fill={0.85} glow={1.1} />}
      </svg>
      {T.map((t, i) => <Tag key={i} c={c} x={x + sx(c, opt(c, 'labelX', 90))} y={y0 + i * gap - sy(c, 26)} k={k01(c, t, 0.45)} text={L[i] ?? ''} col={cl(i)} size={30} />)}
    </div>
  );
};
export const GLASS_STAGES: FxDef = {
  desc: 'Customer stages: a thin glass line with three stops beside your head; a small person walks down it, one stop per word, turning from cold to warm gold (top / middle / bottom of funnel)',
  options: 'at (|), labels (|), all (second: every stop lights), x, y, gap, color',
  Behind: StagesFx,
};

// ======================= V1.12 — build-your-own-funnel set =======================
const HOT = '#ff8a5c', RED2 = '#ff7a66';
const path2 = (p: readonly (readonly [number, number])[]) => p.map(([a, b], i) => `${i ? 'L' : 'M'}${a},${b}`).join(' ');

// ---------- glass-rebuild: the textbook funnel drops in slab by slab; on `remix` it comes apart and the same slabs rebuild into a shape of your own ----------
const RebuildFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const o = outK(c), warm = glowCol(c); const T = ats(c, [0.1, 0.6, 1.1, 1.6]), L = list(c, 'labels', ['Awareness', 'Traffic', 'Conversion', 'Retention']), N = list(c, 'own', []); const TO = list(c, 'ownAt', []).map(Number);
  const x = sx(c, opt(c, 'x', 912)), y = sy(c, opt(c, 'y', 520)), W0 = sx(c, opt(c, 'w', 206)), h = sy(c, 68), gap = sy(c, 82); const ask = opt(c, 'ask', -1), re = opt(c, 'remix', 1e9), same = opt(c, 'close', -1);
  const wO = [1, 0.91, 0.82, 0.73]; const kA = ask >= 0 ? k01(c, ask, 0.5) : 0;
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, filter: `blur(${(1 - o) * 8}px)` }}>
      {T.map((t, i) => {
        const k = k01(c, t, 0.6, 'back.out(1.3)'); if (k <= 0) return null;
        const m = k01(c, re + i * 0.09, 1.0, 'power3.inOut'), fly = Math.sin(m * Math.PI); const slot = [2, 0, 3, 1][i];                       // new order
        const w = W0 * lerp(wO[i], 0.77, m); const dir = i % 2 ? 1 : -1; const tl = TO.length ? k01(c, TO[slot] ?? 1e9, 0.5) : 0;
        const off = lerp(0, sx(c, slot % 2 ? 8 : 24), m) + dir * fly * sx(c, 26); const yy = y + lerp(i, slot, m) * gap - (1 - k) * sy(c, 60) + dir * fly * sy(c, 26);
        const lock = same >= 0 && c.t > same ? Math.exp(-(c.t - same) * 3) : 0; const sh = kA > 0 && m < 0.05 ? Math.sin((c.t - ask) * 9 + i) * Math.exp(-(c.t - ask) * 1.4) * 2.2 : 0;
        const g = mix(COLD, warm, m * (0.35 + 0.65 * tl)); const lit = Math.max(lock, tl);
        return (
          <div key={i} style={{ position: 'absolute', left: x - w / 2 + off, top: yy, width: w, height: h, borderRadius: sx(c, 20), opacity: clamp(k * 1.3) * (1 - 0.3 * kA * (1 - m)), transform: `rotate(${sh + dir * fly * 9}deg)`,
            background: `linear-gradient(165deg, ${ka('#ffffff', 0.26 + 0.12 * lit)}, ${ka('#120e0b', 0.42)} 55%, ${ka(g, 0.3 + 0.35 * tl)})`, border: `${sx(c, 2.2)}px solid ${ka('#ffffff', 0.72)}`,
            boxShadow: `0 0 ${sx(c, 14 + 22 * lit)}px ${ka(g, 0.3 + 0.35 * lit)}, 0 ${sy(c, 6)}px ${sy(c, 16)}px rgba(0,0,0,0.35)`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: FONT.ui, fontWeight: 700, color: '#fff' }}>
            <span style={{ position: 'absolute', fontSize: sx(c, 25), opacity: 1 - clamp(m * 3) }}>{L[i]}</span>
            {N.length > 0 && <span style={{ position: 'absolute', fontSize: sx(c, 29), direction: 'rtl', opacity: tl, transform: `translateY(${(1 - tl) * sy(c, 8)}px)`, whiteSpace: 'nowrap' }}>{N[slot]}</span>}
          </div>);
      })}
    </div>
  );
};
export const GLASS_REBUILD: FxDef = {
  desc: 'Textbook model → your own: four glass slabs stack beside your head as the classic funnel, one per word; `ask` makes them doubt (dim, wobble); on `remix` they come apart and rebuild in a new order and shape; the new labels light up on their words',
  options: 'at (|), labels (|), close (second: they lock), ask (second), remix (second), own (new labels |), ownAt (seconds |), x, y, w, color',
  Behind: RebuildFx,
};

// ---------- glass-pressure: ad pressure over time — a trembling pressure dial on one side, the customer on the other; ads fly behind your head to them, fewer as the needle drops ----------
const PressureFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const o = outK(c); const T = ats(c, [0.5, 3, 6]), LV = list(c, 'levels', ['0.95', '0.55', '0.25']).map(Number), NM = list(c, 'names', []), DU = list(c, 'durs', []), DT = list(c, 'dursAt', []).map(Number);
  const x = sx(c, opt(c, 'x', 148)), y = sy(c, opt(c, 'y', 640)), R = sx(c, opt(c, 'r', 88)), px = sx(c, opt(c, 'px', 930)), py = sy(c, opt(c, 'py', 700)); const D = Math.PI / 180;
  const lev = (t: number) => { let v = 0; T.forEach((s, i) => { v = lerp(v, LV[i] ?? 0, e('power3.inOut', t, s, 1.1)); }); return v; };
  const tone = (v: number) => (v > 0.55 ? mix('#ffc27a', HOT, clamp((v - 0.55) / 0.4)) : v > 0.25 ? mix(COLD, '#ffc27a', (v - 0.25) / 0.3) : COLD);
  const v = lev(c.t), col = tone(v); const wob = Math.sin(c.t * 31) * 0.55 + Math.sin(c.t * 47) * 0.45; const an = 135 + 270 * v + wob * 4.5 * Math.max(0, v - 0.35);
  const idx = T.filter((t) => c.t >= t).length - 1; const kin = k01(c, opt(c, 'in', 0.05), 0.9, 'power3.out'); const kp = k01(c, opt(c, 'person', 0.05), 0.8, 'power2.out');
  const out = opt(c, 'leave', -1), nxt = opt(c, 'next', -1); const ko = out >= 0 ? k01(c, out, 1.0, 'power2.inOut') : 0, kn = nxt >= 0 ? k01(c, nxt, 0.8, 'power2.out') : 0;
  const pings: number[] = []; for (let t = T[0] + 0.9; t < Math.min(c.d - 0.7, out >= 0 ? out - 0.5 : 1e9);) { pings.push(t); t += lerp(2.6, 0.36, Math.pow(lev(t), 0.75)); }
  const FL = 0.75; const hit = pings.reduce((a, t) => Math.max(a, c.t > t + FL ? Math.exp(-(c.t - t - FL) * 6) : 0), 0);
  const arc = (q: number, r: number) => path2(Array.from({ length: 49 }, (_, i) => { const a = (135 + 270 * q * (i / 48)) * D; return [Math.cos(a) * r, Math.sin(a) * r] as const; }));
  const cnt = opt(c, 'count', -1), ce = opt(c, 'countEnd', 1e9), cN = opt(c, 'n', 20); const kc = cnt >= 0 ? k01(c, cnt, 0.45) * (1 - k01(c, ce, 0.4)) : 0; const num = Math.round(cN * k01(c, cnt, 1.0, 'power2.out'));
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, filter: `blur(${(1 - o) * 8}px)` }}>
      <svg style={svgFull} width={c.W} height={c.H}>
        {pings.map((t, i) => { const u = (c.t - t) / FL; if (u <= 0 || u >= 1) return null; const q = u * u * (3 - 2 * u); const bx = lerp(x + R, px - sx(c, 30), q), by = lerp(y, py - sy(c, 10), q) - Math.sin(q * Math.PI) * sy(c, 70);
          return <g key={i} opacity={Math.min(1, u * 6, (1 - u) * 6)} style={{ filter: glowFilter(col, 0.9) }}><rect x={bx - sx(c, 15)} y={by - sx(c, 11)} width={sx(c, 30)} height={sx(c, 22)} rx={sx(c, 6)} fill={ka('#ffffff', 0.92)} /><path d={`M${bx - sx(c, 4)},${by - sx(c, 5)} l${sx(c, 9)},${sx(c, 5)} l${-sx(c, 9)},${sx(c, 5)} z`} fill={mix('#5a3a20', col, 0.4)} /></g>; })}
        <g transform={`translate(${x},${y}) scale(${0.8 + 0.2 * kin})`} opacity={clamp(kin * 1.3)}>
          <circle r={R} fill={ka('#120e0b', 0.45)} stroke={ka('#ffffff', 0.8)} strokeWidth={sx(c, 3)} style={{ filter: glowFilter(col, 0.6 + 0.5 * v) }} />
          <path d={arc(1, R * 0.76)} fill="none" stroke={ka('#ffffff', 0.18)} strokeWidth={sx(c, 9)} strokeLinecap="round" />
          {v > 0.01 && <path d={arc(v, R * 0.76)} fill="none" stroke={col} strokeWidth={sx(c, 9)} strokeLinecap="round" style={{ filter: glowFilter(col, 0.7) }} />}
          <g transform={`rotate(${an})`}><path d={`M${-R * 0.14} ${-sx(c, 5)} L${R * 0.6} 0 L${-R * 0.14} ${sx(c, 5)} Z`} fill="#fff" /></g><circle r={sx(c, 8)} fill="#fff" />
        </g>
        <Person x={px} y={py + ko * sy(c, 40)} s={sx(c, 128) * (1 + 0.06 * hit)} col={mix(COLD, col, clamp(v * 1.4))} fill={0.16 + 0.4 * hit} k={kp} op={1 - ko} glow={0.6 + 0.8 * hit} />
        {kn > 0 && <Person x={px + (1 - kn) * sx(c, 60)} y={py} s={sx(c, 128)} col={COLD} fill={0.14} k={kn} />}
      </svg>
      {T.map((t, i) => { const ki = k01(c, t + 0.1, 0.5) * (i < T.length - 1 ? 1 - k01(c, T[i + 1], 0.3) : 1); if (ki <= 0 || i < idx - 1) return null;
        return (<React.Fragment key={i}><Tag c={c} x={x} y={y + R + sy(c, 14)} k={ki} text={NM[i] ?? ''} col={col} size={34} />{DU[i] && <Tag c={c} x={x} y={y + R + sy(c, 58)} k={k01(c, DT[i] ?? t + 0.6, 0.45) * ki} text={DU[i]} col={col} size={36} />}</React.Fragment>); })}
      {str(c, 'label', '') && <Tag c={c} x={px} y={py + sy(c, 70)} k={kp * (1 - kc) * (1 - ko)} text={str(c, 'label', '')} col={COLD} size={32} />}
      {kc > 0 && <Tag c={c} x={px} y={py + sy(c, 66)} k={kc} text={`${num} ${str(c, 'countUnit', 'مرة باليوم')}`} col={col} size={31} />}
    </div>
  );
};
export const GLASS_PRESSURE: FxDef = {
  desc: 'Ad pressure over time: a glass pressure dial beside your head — the needle trembles when pressure is high and calms as it drops, with the stage name and its duration; ads fly behind your head to the customer on the other side, many at high pressure and few at low; optional counter, `leave` (customer goes out) and `next` (a new one arrives)',
  options: 'at (stage seconds |), levels (0..1 |), names (|), durs (|), dursAt (seconds |), person (second), label, count, countEnd, n, countUnit, leave, next, x, y, r, px, py',
  Behind: PressureFx,
};

// ---------- glass-follow: abandoned cart — a person adds to a cart, walks off behind your head, and the cart follows and peeks out from behind you ----------
const FollowFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const o = outK(c), warm = glowCol(c); const add = opt(c, 'add', 0.6), lv = opt(c, 'leave', 1.4), bh = opt(c, 'behind', 2.4), tk = opt(c, 'talk', -1); const k = k01(c, opt(c, 'in', 0.05), 0.7, 'power2.out');
  const x0 = sx(c, opt(c, 'x0', 146)), x1 = sx(c, opt(c, 'x1', 950)), y = sy(c, opt(c, 'y', 640)), cx1 = sx(c, opt(c, 'peek', 822)), cy0 = y + sy(c, 176); const S = sx(c, 120);
  const kl = k01(c, lv, 1.3, 'power2.inOut'), kb = k01(c, bh, 1.4, 'power3.inOut'), ka2 = k01(c, add, 0.55, 'power2.in'), kt = tk >= 0 ? k01(c, tk, 0.5, 'back.out(1.6)') : 0;
  const walk = (q: number) => Math.abs(Math.sin(q * Math.PI * 5)) * sy(c, 9) * Math.sin(q * Math.PI); const px = lerp(x0, x1, kl), cx = lerp(x0, cx1, kb), cy = lerp(cy0, y + sy(c, 96), kb) - walk(kb); const bob = kb >= 1 ? Math.sin((c.t - bh) * 2.4) * sy(c, 5) : 0; const wk = 1 - 0.0 * kl;
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, filter: `blur(${(1 - o) * 8}px)` }}>
      <svg style={svgFull} width={c.W} height={c.H}>
        <Person x={px} y={y - walk(kl)} s={S * wk} col={mix(COLD, warm, 0.25 + 0.75 * kt)} fill={0.18 + 0.4 * kt} k={k} />
        <g transform={`translate(${cx - S * 0.55},${cy - S * 0.42 + bob}) scale(${S * 0.0108})`} opacity={clamp(k * 1.3)} style={{ filter: glowFilter(warm, 0.5 + 0.7 * Math.max(kb, ka2 * 0.5)) }}>
          <path d="M22 28 H94 L82 66 H32 Z" fill={ka(warm, 0.12 + 0.35 * ka2)} /><path d="M4 14 H17 L32 66 H82 L94 28 H22" fill="none" stroke="#fff" strokeWidth={4.4} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - k} />
          <circle cx={41} cy={81} r={5.5} fill="none" stroke="#fff" strokeWidth={4} opacity={k} /><circle cx={73} cy={81} r={5.5} fill="none" stroke="#fff" strokeWidth={4} opacity={k} />
          {c.t > add - 0.1 && <rect x={46} y={lerp(-34, 32, ka2)} width={24} height={24} rx={5} fill={mix('#ffffff', warm, 0.45)} opacity={clamp((c.t - add + 0.1) * 8)} />}
        </g>
      </svg>
      {kt > 0 && <div style={{ position: 'absolute', left: x1 - sx(c, 62), top: y - sy(c, 178), width: sx(c, 124), height: sy(c, 76), borderRadius: sx(c, 24), transform: `scale(${kt})`, transformOrigin: '30% 100%', background: `linear-gradient(160deg, ${ka('#ffffff', 0.32)}, ${ka('#15100c', 0.5)})`,
        border: `${sx(c, 2.4)}px solid ${ka('#ffffff', 0.85)}`, boxShadow: `0 0 ${sx(c, 20)}px ${ka(warm, 0.4)}`, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: sx(c, 12) }}>
        {[0, 1, 2].map((i) => <div key={i} style={{ width: sx(c, 13), height: sx(c, 13), borderRadius: '50%', background: '#fff', transform: `translateY(${-Math.max(0, Math.sin((c.t - tk) * 5 - i * 0.7)) * sy(c, 9)}px)` }} />)}</div>}
    </div>
  );
};
export const GLASS_FOLLOW: FxDef = {
  desc: 'Abandoned cart / «it is following you»: a person beside your head drops an item in a glass cart (`add`), walks away behind your head to the other side (`leave`), and the cart follows and stops peeking out from behind you (`behind`); `talk` = a speech bubble reaches them',
  options: 'add, leave, behind, talk (seconds), x0, x1, peek, y, color',
  Behind: FollowFx,
};

// ---------- glass-direct: the direct jump fails, the steps work — a straight line behind your head from a cold customer to the sale snaps red; then stepping stones light one by one and he walks to it ----------
const DirectFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const o = outK(c), warm = glowCol(c); const jump = opt(c, 'jump', 1), hard = opt(c, 'hard', 2.4), st = opt(c, 'steps', 4), fl = opt(c, 'flow', 1e9); const L = list(c, 'labels', ['Prospecting', 'Conversion']);
  const xr = sx(c, opt(c, 'xr', 930)), yr = sy(c, opt(c, 'yr', 600)), xl = sx(c, opt(c, 'xl', 150)), yl = sy(c, opt(c, 'yl', 860)), S = sx(c, 116); const k0 = k01(c, opt(c, 'in', 0.05), 0.7, 'power2.out'), k1 = k01(c, opt(c, 'goal', jump), 0.6, 'back.out(1.4)');
  const kj = k01(c, jump, 0.9, 'power2.in'), kh = k01(c, hard, 0.8, 'power2.out'); const a = [xr - S * 0.5, yr + sy(c, 10)] as const, b = [xl + sx(c, 62), yl - sy(c, 20)] as const; const n = 16;
  const ST = [[xl + sx(c, 40), yl - sy(c, 350)], [xl - sx(c, 34), yl - sy(c, 245)], [xl + sx(c, 40), yl - sy(c, 140)]] as const; const P = [[xr, yr] as const, ...ST, [xl, yl] as const]; const hop = 0.62;
  let w: readonly [number, number] = P[0], pos = 0; for (let i = 0; i < 4; i++) { const q = k01(c, st + 0.15 + i * hop, hop * 0.92, 'power2.inOut'); if (q > 0) { pos = i + q; w = [lerp(P[i][0], P[i + 1][0], q), lerp(P[i][1], P[i + 1][1], q) - Math.sin(q * Math.PI) * sy(c, i ? 34 : 90)]; } }
  const won = clamp(pos - 3); const kf = k01(c, fl, 0.5); const ks = k01(c, st - 0.1, 0.5);
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, filter: `blur(${(1 - o) * 8}px)` }}>
      <svg style={svgFull} width={c.W} height={c.H}>
        {ks < 1 && Array.from({ length: n }, (_, i) => { const u = (i + 0.5) / n; if (u > kj) return null; const f = kh * (0.4 + 0.6 * Math.abs(Math.sin(i * 7.3))); const x = lerp(a[0], b[0], u), y = lerp(a[1], b[1], u) + f * f * sy(c, 90); const an = Math.atan2(b[1] - a[1], b[0] - a[0]) * 57.3 + f * (i % 2 ? 60 : -50);
          return <rect key={i} x={-sx(c, 15)} y={-sx(c, 3)} width={sx(c, 30)} height={sx(c, 6)} rx={3} fill={mix('#ffffff', RED2, clamp(kh * 3))} opacity={(1 - f * 0.75) * (1 - ks)} transform={`translate(${x},${y}) rotate(${an})`} style={{ filter: glowFilter(kh > 0.1 ? RED2 : COLD, 0.7) }} />; })}
        {ST.map(([x, y], i) => { const k = k01(c, st + i * 0.16, 0.5, 'back.out(1.5)'); if (k <= 0) return null; const on = clamp(pos - i); const g = mix(COLD, warm, (i + 1) / 4);
          return <g key={i} transform={`translate(${x},${y + sy(c, 40)}) scale(${k})`} style={{ filter: glowFilter(g, 0.4 + 0.9 * on) }}><rect x={-sx(c, 44)} y={-sy(c, 9)} width={sx(c, 88)} height={sy(c, 18)} rx={sy(c, 9)} fill={ka(g, 0.25 + 0.6 * on)} stroke="#fff" strokeWidth={sx(c, 2.4)} /></g>; })}
        {k1 > 0 && <g transform={`translate(${xl},${yl}) scale(${k1 * (1 + 0.1 * Math.sin(clamp(won) * Math.PI))})`} opacity={1 - 0.45 * kh * (1 - ks)} style={{ filter: glowFilter(warm, 0.7 + 1.0 * won) }}><circle r={sx(c, 54)} fill={ka(warm, 0.22 + 0.5 * won)} stroke="#fff" strokeWidth={sx(c, 3.2)} />
          <g transform={`scale(${sx(c, 1.15)})`} fill="none" stroke="#fff" strokeWidth={4.4} strokeLinecap="round" strokeLinejoin="round">{won > 0.3 ? <path d="M-17 1 L-5 14 L19 -13" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - clamp((won - 0.3) / 0.7)} /> : <path d="M-22 -14 H-15 L-9 10 H13 L19 -8 H-13 M-6 19 a2 2 0 1 0 .1 0 M9 19 a2 2 0 1 0 .1 0" />}</g></g>}
        {won < 1 && <Person x={w[0]} y={w[1] - (pos > 0 ? sy(c, 8) : 0)} s={S * lerp(1, 0.62, clamp(pos))} col={mix(COLD, warm, pos / 4)} fill={0.14 + 0.5 * (pos / 4)} k={k0} op={1 - won} />}
        {kf > 0 && Array.from({ length: 3 }, (_, j) => { const u = ((c.t - fl) * 0.42 + j / 3) % 1; const q = u * 4, i = Math.min(3, Math.floor(q)), r = q - i; return <Person key={j} x={lerp(P[i][0], P[i + 1][0], r)} y={lerp(P[i][1], P[i + 1][1], r) - Math.sin(r * Math.PI) * sy(c, i ? 30 : 80)} s={S * 0.5} col={mix(COLD, warm, u)} fill={0.6} op={kf * clamp(u * 8) * clamp((1 - u) * 8)} />; })}
      </svg>
      <Tag c={c} x={xr} y={yr + sy(c, 62)} k={k01(c, 0.35, 0.45) * (1 - 0.6 * clamp(pos) * (1 - kf))} text={L[0] ?? ''} col={COLD} size={29} /><Tag c={c} x={xl} y={yl + sy(c, 60)} k={k1} text={L[1] ?? ''} col={warm} size={29} />
    </div>
  );
};
export const GLASS_DIRECT: FxDef = {
  desc: 'Direct jump vs steps: a cold customer on one side, the sale on the other; a straight line shoots behind your head and snaps red on `hard`; on `steps` stepping stones light and he hops them one by one to the sale (tick); `flow` = customers keep walking it smoothly',
  options: 'goal, jump, hard, steps, flow (seconds), labels (|), xr, yr, xl, yl, color',
  Behind: DirectFx,
};

// ======================= V1.12 — paused-ads set =======================
const EYE = 'M-34 0 C-20 -22 20 -22 34 0 C20 22 -20 22 -34 0 Z';

// ---------- glass-pulse: ads button + sales heartbeat behind your head — pause it and the beat goes flat; press play again and it stays flat ----------
const PulseFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const o = outK(c), warm = glowCol(c); const pa = opt(c, 'pause', 1), re = opt(c, 'resume', 3), ds = opt(c, 'dead', re + 0.8); const k = k01(c, 0.05, 0.7, 'power3.out');
  const x = sx(c, opt(c, 'x', 920)), y = sy(c, opt(c, 'y', 640)), R = sx(c, opt(c, 'r', 74)), x0 = sx(c, opt(c, 'x0', 66)); const off = k01(c, pa, 0.4) * (1 - k01(c, re, 0.4)); const kp = k01(c, pa, 0.4), kd = k01(c, ds, 0.6);
  const press = Math.max(c.t > pa ? Math.exp(-(c.t - pa) * 6) : 0, c.t > re ? Math.exp(-(c.t - re) * 6) : 0); const V = sx(c, 330), H = sy(c, 78);
  // beats are born at the button and travel left; none are born after `pause` (a single weak one after `resume`)
  const beat = (d: number) => { const u = d / sx(c, 60); return Math.abs(u) > 1 ? 0 : (u < -0.35 ? -0.25 * Math.sin(((u + 1) / 0.65) * Math.PI) : u < 0.25 ? Math.sin(((u + 0.35) / 0.6) * Math.PI) : -0.4 * Math.sin(((u - 0.25) / 0.75) * Math.PI)); };
  const born: [number, number][] = []; for (let t = -2.4; t < pa; t += 0.62) born.push([t, 1]); born.push([re + 0.35, 0.22]);
  const xs = x - R, N = 150; const pts: [number, number][] = []; for (let i = 0; i <= N; i++) { const px = xs - ((xs - x0) * i) / N; let h = 0; for (const [t, g] of born) if (c.t > t) h += g * beat(px - (xs - (c.t - t) * V)); pts.push([px, y - h * H * k]); }
  const live = clamp(1 - kp); const col = mix(mix('#8d97a3', warm, live), RED2, 0.55 * kd);
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, filter: `blur(${(1 - o) * 8}px)` }}>
      <svg style={svgFull} width={c.W} height={c.H}>
        <path d={path2(pts)} fill="none" stroke={mix('#ffffff', col, 0.45)} strokeWidth={sx(c, 6)} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - k} style={{ filter: glowFilter(col, 0.6 + 0.5 * live) }} />
        <g transform={`translate(${x},${y}) scale(${(0.85 + 0.15 * k) * (1 - 0.1 * press)})`} opacity={clamp(k * 1.4)} style={{ filter: glowFilter(off > 0.5 ? '#8d97a3' : warm, 0.6 + 0.8 * press) }}>
          <circle r={R} fill={ka(mix(warm, '#20262c', off), 0.42)} stroke="#fff" strokeWidth={sx(c, 3.4)} />
          <g transform={`scale(${sx(c, 1)})`} fill="#fff"><g opacity={1 - off}><path d="M-17 -27 L29 0 L-17 27 Z" stroke="#fff" strokeWidth={6} strokeLinejoin="round" /></g><g opacity={off}><rect x={-23} y={-27} width={15} height={54} rx={5} /><rect x={8} y={-27} width={15} height={54} rx={5} /></g></g>
        </g>
      </svg>
      <Tag c={c} x={x} y={y + R + sy(c, 14)} k={k} text={str(c, 'label', 'إعلاناتك')} col={warm} size={32} />
      {str(c, 'deadLabel', 'المبيعات') && <Tag c={c} x={sx(c, opt(c, 'lx', 150))} y={y + sy(c, 44)} k={k01(c, opt(c, 'labelAt', 0.3), 0.5)} text={str(c, 'deadLabel', 'المبيعات')} col={col} size={32} />}
    </div>
  );
};
export const GLASS_PULSE: FxDef = {
  desc: 'Paused ads, dead sales: a glass play button beside your head sends a living sales heartbeat behind you; on `pause` it turns to pause and the line goes flat; on `resume` it plays again but only a faint blip comes, and on `dead` the flat line tints red',
  options: 'pause, resume, dead (seconds), label, deadLabel, labelAt, x, y, r, x0, lx, color',
  Behind: PulseFx,
};

// ---------- glass-drain: a glass funnel full of living light — people keep dropping in; the tap closes on `stop`, the level falls one step on every `drops` word, and on `refill` it starts again from drops ----------
const DrainFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const o = outK(c), warm = glowCol(c); const k = k01(c, 0.05, 0.9, 'power3.out'); const run = opt(c, 'run', 0.8), stop = opt(c, 'stop', 1e9), dr = list(c, 'drops', []).map(Number), rf = opt(c, 'refill', 1e9), rfd = opt(c, 'refillDur', 3), rt = opt(c, 'refillTo', 0.2);
  const x = sx(c, opt(c, 'x', 905)), y = sy(c, opt(c, 'y', 470)), W = sx(c, opt(c, 'w', 204)), H = sy(c, opt(c, 'h', 300)); const n = W * 0.12; const id = 'drain' + Math.round(x);
  const shape = `M${-W / 2},0 L${W / 2},0 C${W / 2},${H * 0.42} ${n},${H * 0.5} ${n},${H * 0.72} L${n},${H} L${-n},${H} L${-n},${H * 0.72} C${-n},${H * 0.5} ${-W / 2},${H * 0.42} ${-W / 2},0 Z`;
  let lv = 0.18 + 0.64 * k01(c, run, 1.6, 'power2.inOut'); lv -= 0.1 * k01(c, stop, 1.4, 'power1.inOut'); const L0 = 0.72; dr.forEach((t) => { lv -= (L0 / dr.length) * k01(c, t, 0.34, 'power2.out'); }); lv = Math.max(0, lv) + rt * k01(c, rf, rfd, 'sine.inOut');
  const Y = (v: number) => H * (1 - v); const surf = Y(lv) + sy(c, 10); const ag = dr.reduce((a, t) => a + (c.t > t ? Math.exp(-(c.t - t) * 4) : 0), 0); const am = sy(c, 5 + 9 * Math.min(1.4, ag)); const wave = (ph: number) => { let s = `M${-W / 2 - 4},${H + 4}`; for (let i = 0; i <= 24; i++) { const u = i / 24; s += ` L${-W / 2 - 4 + (W + 8) * u},${surf + Math.sin(u * 7 + c.t * 3.1 + ph) * am * (lv > 0.01 ? 1 : 0)}`; } return s + ` L${W / 2 + 4},${H + 4} Z`; };
  const emp = clamp(1 - lv / 0.12) * (c.t > stop ? 1 : 0); const col = mix(warm, '#8d97a3', emp);
  const flow = (t: number) => (t > run - 0.4 && t < stop) || t > rf; const items: React.ReactNode[] = [];
  for (let j = 0; j < 90; j++) { const t0 = j * 0.42 + 0.1; if (!flow(t0) || (t0 > rf && j % 2)) continue; const u = (c.t - t0) / 0.8; if (u <= 0 || u >= 1) continue; const xx = Math.sin(j * 2.7) * W * 0.26 * (1 - u * 0.4); const y1 = Math.max(sy(c, 20), surf - sy(c, 8)); items.push(<g key={'i' + j} opacity={clamp(u * 6) * clamp((1 - u) * 5)} transform={`translate(${xx},${lerp(-sy(c, 82), y1, u * u)}) scale(${sx(c, 0.4)})`}><circle cy={-22} r={16} fill={mix('#ffffff', warm, 0.35)} /><path d="M-30 34 C-30 8 -16 0 0 0 C16 0 30 8 30 34 Z" fill={mix('#ffffff', warm, 0.35)} /></g>); }
  const outT: number[] = []; for (let t = run + 1.2; t < c.d; t += 0.5) if (t < stop && lv > 0.05) outT.push(t); dr.forEach((t) => outT.push(t, t + 0.08, t + 0.16));
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, filter: `blur(${(1 - o) * 8}px)` }}>
      <svg style={svgFull} width={c.W} height={c.H}>
        <defs><clipPath id={id}><path d={shape} /></clipPath><linearGradient id={id + 'g'} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={mix('#ffffff', warm, 0.55)} stopOpacity={0.95} /><stop offset="1" stopColor={warm} stopOpacity={0.6} /></linearGradient></defs>
        <g transform={`translate(${x},${y + (1 - k) * sy(c, 30)})`} opacity={clamp(k * 1.3)}>
          {items}
          <path d={shape} fill={ka('#120e0b', 0.4)} />
          <g clipPath={`url(#${id})`}>{lv > 0.005 && <><path d={wave(2)} fill={ka(warm, 0.35)} transform={`translate(0,${-sy(c, 7)})`} /><path d={wave(0)} fill={`url(#${id}g)`} style={{ filter: glowFilter(warm, 0.8) }} /></>}<path d={`M${-W * 0.4},${H * 0.03} C${-W * 0.38},${H * 0.3} ${-W * 0.2},${H * 0.4} ${-W * 0.14},${H * 0.52}`} fill="none" stroke={ka('#ffffff', 0.4)} strokeWidth={sx(c, 6)} strokeLinecap="round" /></g>
          <path d={shape} fill="none" stroke={ka('#ffffff', 0.85)} strokeWidth={sx(c, 3.4)} strokeLinejoin="round" style={{ filter: glowFilter(col, 0.55 + 0.5 * lv) }} />
          {outT.map((t, i) => { const u = (c.t - t) / 0.55; return u > 0 && u < 1 ? <circle key={i} cx={Math.sin(i * 4.1) * n * 0.5} cy={H + u * u * sy(c, 74)} r={sx(c, 7) * (1 - 0.4 * u)} fill={mix('#ffffff', warm, 0.4)} opacity={1 - u} style={{ filter: glowFilter(warm, 0.8) }} /> : null; })}
        </g>
        {list(c, 'eyes', []).map(Number).map((t, i) => { const q = k01(c, t, 0.4, 'back.out(1.7)') * (1 - k01(c, opt(c, 'eyesEnd', 1e9), 0.5)); if (q <= 0) return null; const ex = sx(c, opt(c, 'ex', 148) + (i % 2 ? 26 : -18)), ey = sy(c, opt(c, 'ey', 520) + i * 104); const bl = Math.abs(Math.sin((c.t - t) * 1.3 + i)) < 0.06 ? 0.15 : 1;
          return <g key={'e' + i} transform={`translate(${ex},${ey}) scale(${sx(c, 1.25) * q})`} opacity={clamp(q)} style={{ filter: glowFilter(warm, 0.7) }}><g transform={`scale(1,${bl})`}><path d={EYE} fill={ka('#120e0b', 0.35)} stroke="#fff" strokeWidth={4.4} strokeLinejoin="round" /><circle r={9.5} fill={mix('#ffffff', warm, 0.6)} /></g></g>; })}
      </svg>
    </div>
  );
};
export const GLASS_DRAIN: FxDef = {
  desc: 'The funnel empties: a glass funnel beside your head, full of warm light, people keep dropping in and sales drip out; `eyes` open on the other side (people seeing you); on `stop` nobody comes in; on every `drops` word the level falls a step until it is empty; on `refill` it slowly starts again from a few drops',
  options: 'run, stop, drops (seconds |), refill, refillDur, refillTo, eyes (seconds |), eyesEnd, x, y, w, h, ex, ey, color',
  Behind: DrainFx,
};

// ---------- glass-toggle: a glass ON switch someone tries to turn off — it springs back every time ----------
const ToggleFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const o = outK(c), warm = glowCol(c); const T = list(c, 'tries', ['1']).map(Number), off = opt(c, 'off', 1e9); const k = k01(c, 0.05, 0.7, 'back.out(1.3)'); const x = sx(c, opt(c, 'x', 908)), y = sy(c, opt(c, 'y', 650)), W = sx(c, 176), H = sx(c, 92), r = H / 2 - sx(c, 11);
  let p = 1; T.forEach((t) => { const u = c.t - t; if (u > 0) { const pull = e('power2.out', u, 0, 0.42) * (1 - e('back.out(2.2)', u, 0.46, 0.5)); p -= 0.72 * pull; } }); p -= k01(c, off, 0.6, 'power2.inOut'); const q = clamp(p, 0, 1.08); const col = mix('#8d97a3', warm, clamp(q)); const pop = T.reduce((a, t) => a + (c.t > t + 0.5 ? Math.exp(-(c.t - t - 0.5) * 5) : 0), 0);
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, filter: `blur(${(1 - o) * 8}px)` }}>
      <svg style={svgFull} width={c.W} height={c.H}><g transform={`translate(${x},${y}) scale(${k * (1 + 0.05 * pop)})`}>
        <rect x={-W / 2} y={-H / 2} width={W} height={H} rx={H / 2} fill={ka(mix('#161310', col, 0.2 + 0.55 * clamp(q)), 0.62)} stroke="#fff" strokeWidth={sx(c, 3.4)} style={{ filter: glowFilter(col, 0.5 + 0.7 * clamp(q) + 0.5 * pop) }} />
        <circle cx={lerp(-1, 1, q) * (W / 2 - H / 2)} r={r} fill="#fff" style={{ filter: 'drop-shadow(0 3px 6px rgba(0,0,0,0.45))' }} /></g></svg>
      <Tag c={c} x={x} y={y + H / 2 + sy(c, 16)} k={k01(c, 0.3, 0.5)} text={str(c, 'label', 'الحملات شغالة')} col={col} size={30} />
    </div>
  );
};
export const GLASS_TOGGLE: FxDef = {
  desc: 'Never switch it off: a glass ON switch beside your head; on each `tries` word something pulls it toward OFF and it springs back on; optional `off` turns it off for real',
  options: 'tries (seconds |), off, label, x, y, color',
  Behind: ToggleFx,
};

// ---------- glass-circle: the customer circle behind your head — it draws from zero and turns with people on it; on `break` it cracks and the arcs drift down dark ----------
const CircleFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const o = outK(c), warm = glowCol(c); const dr = opt(c, 'draw', 0.1), dd = opt(c, 'drawDur', 1.2), rs = opt(c, 'restart', -1), rd = opt(c, 'restartDur', 3), br = opt(c, 'break', -1), sl = opt(c, 'slow', br); const cx = sx(c, opt(c, 'x', 535)), cy = sy(c, opt(c, 'y', 650)), R = sx(c, opt(c, 'r', 352)); const N = opt(c, 'n', 6), seg = 9;
  const back = rs >= 0 ? k01(c, rs, 0.5, 'power2.inOut') : 0; const q = rs >= 0 && c.t > rs + 0.5 ? opt(c, 'restartTo', 1) * k01(c, rs + 0.5, rd, 'sine.inOut') : k01(c, dr, dd, 'power2.inOut') * (1 - back);
  const kb = br >= 0 ? k01(c, br, 1.5, 'power2.out') : 0; const w = 0.42; const tt = sl >= 0 && c.t > sl ? sl + (1 - Math.exp(-(c.t - sl) * 1.6)) / 1.6 : c.t; const rot = tt * w; const P = (a: number, r = R) => [cx + Math.cos(a) * r, cy + Math.sin(a) * r * 0.98] as const; const col = mix(warm, '#8d97a3', clamp(kb * 1.4));
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, filter: `blur(${(1 - o) * 8}px)` }}>
      <svg style={svgFull} width={c.W} height={c.H}>
        {Array.from({ length: seg }, (_, i) => { const a0 = rot - Math.PI / 2 + (i / seg) * 2 * Math.PI, full = (2 * Math.PI) / seg; const vis = clamp(q * seg - i); if (vis <= 0) return null; const span = full * vis - (kb > 0 ? 0.06 * Math.min(1, kb * 8) : 0); const pts = Array.from({ length: 15 }, (_, j) => P(a0 + (span * j) / 14)); const m = P(a0 + span / 2); const h = Math.abs(Math.sin(i * 5.3)); const dx = Math.cos(a0 + span / 2) * kb * sx(c, 26), dy = kb * kb * sy(c, 60 + 120 * h);
          return <path key={i} d={path2(pts)} fill="none" stroke={mix('#ffffff', col, 0.4)} strokeWidth={sx(c, 8)} strokeLinecap="round" opacity={1 - 0.6 * kb} transform={`translate(${dx},${dy}) rotate(${(i % 2 ? 1 : -1) * kb * (10 + 16 * h)} ${m[0]} ${m[1]})`} style={{ filter: glowFilter(col, 0.8 - 0.4 * kb) }} />; })}
        {Array.from({ length: N }, (_, i) => { const f = (i + 0.5) / N; const v = clamp((q - f) * 12); if (v <= 0) return null; const [px, py] = P(rot - Math.PI / 2 + f * 2 * Math.PI); const fall = kb * kb * sy(c, 130 + 60 * (i % 3)); return <g key={i}><circle cx={px} cy={py + fall} r={sx(c, 40) * v} fill={mix('#1a130d', col, 0.35)} opacity={(1 - kb * 0.75) * 0.9} stroke="#fff" strokeWidth={sx(c, 3)} style={{ filter: glowFilter(col, 0.7) }} /><Person x={px} y={py + fall} s={sx(c, 40) * v} col={mix('#ffffff', col, 0.3)} fill={0.9} op={1 - kb * 0.75} glow={0.1} /></g>; })}
      </svg>
    </div>
  );
};
export const GLASS_CIRCLE: FxDef = {
  desc: 'The customer circle: a glowing ring behind your head draws itself and turns slowly with people riding on it; `restart` wipes it and it draws again from zero (takes time); `slow` + `break` = it slows, cracks into arcs and falls dark',
  options: 'draw, drawDur, restart, restartDur, restartTo, slow, break (seconds), n, x, y, r, color',
  Behind: CircleFx,
};

// ======================= V1.12 — market-to-new / sell-to-old set =======================
const Ico: React.FC<{ kind: string; col: string; k?: number }> = ({ kind, col, k = 1 }) => {
  const p = { fill: 'none', stroke: '#fff', strokeWidth: 5, strokeLinecap: 'round' as const, strokeLinejoin: 'round' as const, pathLength: 1, strokeDasharray: 1, strokeDashoffset: 1 - k };
  const soft = ka(col, 0.45 * k);
  switch (kind) {
    case 'magnet': return <g transform="rotate(38)" opacity={clamp(k * 1.5)}><path d="M-19 -22 V4 A19 19 0 0 0 19 4 V-22" fill="none" stroke="#fff" strokeWidth={19} /><path d="M-19 -9 V4 A19 19 0 0 0 19 4 V-9" fill="none" stroke={mix(col, '#2a3a48', 0.45)} strokeWidth={13} /><path d="M-19 -34 V-40 M19 -34 V-40 M-8 -36 L-5 -41 M8 -36 L5 -41" stroke="#fff" strokeWidth={4} strokeLinecap="round" /></g>;
    case 'tag': return <g><path d="M-28 -6 L-6 -28 H24 A4 4 0 0 1 28 -24 V6 L6 28 A5 5 0 0 1 -1 28 L-28 1 A5 5 0 0 1 -28 -6 Z" {...p} fill={soft} /><circle cx={13} cy={-13} r={5} {...p} /></g>;
    case 'msg': return <g><path d="M-30 -22 H30 V14 H-6 L-20 27 V14 H-30 Z" {...p} fill={soft} /><path d="M-16 -9 H16 M-16 2 H6" {...p} /></g>;
    case 'image': return <g><rect x={-31} y={-25} width={62} height={50} rx={8} {...p} fill={soft} /><path d="M-26 18 L-8 -3 L5 11 L13 3 L27 18" {...p} /><circle cx={14} cy={-11} r={5} {...p} /></g>;
    case 'video': return <g><rect x={-31} y={-25} width={62} height={50} rx={10} {...p} fill={soft} /><path d="M-8 -12 L13 0 L-8 12 Z" fill="#fff" opacity={k} /></g>;
    case 'left': return <g><path d="M30 0 H-26 M-6 -21 L-28 0 L-6 21" {...p} /></g>;
    case 'right': return <g><path d="M-30 0 H26 M6 -21 L28 0 L6 21" {...p} /></g>;
    case 'list': return <g><path d="M-8 -18 H28 M-8 0 H28 M-8 18 H28" {...p} />{[-18, 0, 18].map((y) => <circle key={y} cx={-24} cy={y} r={4.6 * k} fill="#fff" />)}</g>;
    case 'faq': return <g><path d="M13 -16 C9 -28 -14 -28 -14 -12 C-14 -1 0 -1 0 10" transform="scale(-1,1)" {...p} strokeWidth={6.5} /><circle cx={0} cy={24} r={4.6 * k} fill="#fff" /></g>;
    case 'star': return <path d="M0 -29 L8.6 -10 L29 -8 L13.5 6 L18 26 L0 15.5 L-18 26 L-13.5 6 L-29 -8 L-8.6 -10 Z" {...p} fill={soft} />;
    case 'alert': return <g><path d="M0 -27 L31 25 H-31 Z" {...p} fill={soft} /><path d="M0 -9 V7" {...p} /><circle cx={0} cy={16} r={3.6 * k} fill="#fff" /></g>;
    default: return null;
  }
};
const GCard: React.FC<{ c: FxCtx; x: number; y: number; s: number; kind: string; col: string; k: number; lit?: number; dim?: number; rot?: number }> = ({ c, x, y, s, kind, col, k, lit = 0, dim = 0, rot = 0 }) => k <= 0 ? null : (
  <g transform={`translate(${x},${y}) rotate(${rot}) scale(${sx(c, s) / 100 * (0.82 + 0.18 * k) * (1 + 0.07 * lit)})`} opacity={clamp(k * 1.4) * (1 - 0.62 * dim)} style={{ filter: glowFilter(col, 0.45 + 0.8 * lit) }}>
    <rect x={-58} y={-50} width={116} height={100} rx={26} fill={ka(mix('#1b140f', col, 0.25 + 0.35 * lit), 0.56)} stroke={ka('#ffffff', 0.88)} strokeWidth={3} /><path d="M-40 -42 H22" stroke={ka('#ffffff', 0.35)} strokeWidth={3} strokeLinecap="round" />
    <Ico kind={kind} col={col} k={clamp((k - 0.25) / 0.75)} />
  </g>);

// ---------- glass-content: two kinds of content — marketing (magnet) and selling (price tag); choose one, or give each its customer ----------
const ContentFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const o = outK(c), warm = glowCol(c); const T = ats(c, [0.2, 1.2]), L = list(c, 'labels', ['تسويقي', 'بيعي']), W2 = list(c, 'who', ['للجديد', 'للقديم']); const pick = opt(c, 'pick', -1), pull = opt(c, 'pull', -1); const A = list(c, 'assign', []).map(Number);
  const X = [sx(c, opt(c, 'xr', 918)), sx(c, opt(c, 'xl', 150))], y = sy(c, opt(c, 'y', 540)), C = [COLD, warm]; const kp = pick >= 0 ? k01(c, pick, 0.7) : 0; const kd = [0, kp];
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, filter: `blur(${(1 - o) * 8}px)` }}>
      <svg style={svgFull} width={c.W} height={c.H}>
        {pull >= 0 && Array.from({ length: 40 }, (_, j) => { const u = (c.t - pull - j * 0.55) / 1.5; if (u <= 0 || u >= 1) return null; const q = u * u; const sd = Math.sin(j * 3.7); return <Person key={j} x={lerp(X[0] - sx(c, 330), X[0] - sx(c, 40), q)} y={y + sy(c, 190) + sd * sy(c, 60) - q * sy(c, 150 + sd * 50)} s={sx(c, 52) * (1 - 0.45 * q)} col={COLD} fill={0.7} op={clamp(u * 6) * clamp((1 - u) * 4)} glow={0.5} />; })}
        {[0, 1].map((i) => { const ka1 = A[i] !== undefined ? k01(c, A[i], 0.5) : 0; return <GCard key={i} c={c} x={X[i]} y={y + Math.sin(c.t * 1.5 + i * 2) * sy(c, 4)} s={118} kind={i ? 'tag' : 'magnet'} col={C[i]} k={k01(c, T[i], 0.7, 'power3.out')} lit={i === 0 ? Math.max(kp * 0.7, ka1) : ka1} dim={kd[i]} />; })}
        {A.length > 0 && [0, 1].map((i) => { const k = k01(c, A[i] ?? 1e9, 0.7, 'power2.out'); return k > 0 ? <Person key={'p' + i} x={X[i]} y={y + sy(c, 236)} s={sx(c, 96)} col={C[i]} fill={0.2 + 0.4 * i} k={k} /> : null; })}
      </svg>
      {[0, 1].map((i) => <Tag key={i} c={c} x={X[i]} y={y + sy(c, 68)} k={k01(c, T[i] + 0.15, 0.45) * (1 - 0.55 * kd[i])} text={L[i]} col={C[i]} size={36} />)}
      {A.map((t, i) => <Tag key={'w' + i} c={c} x={X[i]} y={y + sy(c, 288)} k={k01(c, t + 0.2, 0.45)} text={W2[i]} col={C[i]} size={33} />)}
    </div>
  );
};
export const GLASS_CONTENT: FxDef = {
  desc: 'Marketing vs selling content: a magnet card and a price-tag card on both sides of your head; `pick` lights marketing and dims selling, `pull` = new people drift to the magnet; `assign` gives each card its customer (marketing → new, selling → old)',
  options: 'at (|), labels (|), pick, pull (seconds), assign (seconds |), who (|), xr, xl, y, color',
  Behind: ContentFx,
};

// ---------- glass-gate: two glass circles (Prospecting / Retargeting); people who already know you are pulled out of the first, cross behind your head to the second, and one who tries to go back bounces off the closed circle ----------
const GateFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const o = outK(c), warm = glowCol(c); const mk = opt(c, 'mark', 1), out = opt(c, 'out', 3), bk = opt(c, 'back', -1), wn = opt(c, 'warm', 1e9); const L = list(c, 'labels', ['Prospecting', 'Retargeting']);
  const xr = sx(c, opt(c, 'xr', 912)), xl = sx(c, opt(c, 'xl', 158)), y = sy(c, opt(c, 'y', 610)), R = sx(c, opt(c, 'r', 94)); const kR = k01(c, opt(c, 'right', 0.05), 0.8, 'power2.out'), kL = k01(c, opt(c, 'left', out), 0.8, 'power2.out'); const S = sx(c, 56);
  const home = [[-0.42, -0.4], [0.36, -0.46], [-0.02, 0.02], [-0.5, 0.42], [0.46, 0.36]] as const, old = [1, 3, 4]; const seat = [[-0.34, -0.3], [0.38, -0.12], [-0.08, 0.42]] as const;
  const bu = bk >= 0 ? (c.t - bk) / 1.7 : -1; const hit = bk >= 0 && c.t > bk + 0.8 ? Math.exp(-(c.t - bk - 0.8) * 4) : 0; const kw = k01(c, wn, 0.8);
  const ring = (x: number, k: number, col: string, g: number) => k > 0 ? <g style={{ filter: glowFilter(col, 0.55 + g) }}><circle cx={x} cy={y} r={R} fill={ka(mix('#15100c', col, 0.3 + 0.3 * g), 0.42 * k)} stroke={mix('#ffffff', col, 0.25 + 0.4 * g)} strokeWidth={sx(c, 3.6 + 2 * g)} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - k} transform={`rotate(-90 ${x} ${y})`} /></g> : null;
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, filter: `blur(${(1 - o) * 8}px)` }}>
      <svg style={svgFull} width={c.W} height={c.H}>
        {ring(xr, kR, mix(COLD, RED2, hit), hit)}{ring(xl, kL, warm, 0.5 * kw)}
        {home.map(([hx, hy], i) => { const j = old.indexOf(i); const br = Math.sin(c.t * 1.3 + i * 1.7) * sy(c, 4); const k = k01(c, 0.3 + i * 0.1, 0.5); let px = xr + hx * R, py = y + hy * R + br, w = 0;
          if (j >= 0) { w = k01(c, mk + j * 0.16, 0.5); const q = k01(c, out + j * 0.28, 1.25, 'power2.inOut'); px = lerp(px, xl + seat[j][0] * R, q); py = lerp(py, y + seat[j][1] * R + br, q) - Math.sin(q * Math.PI) * sy(c, 60);
            if (j === 0 && bu > 0 && bu < 1) { const go = bu < 0.47 ? e('power2.in', bu, 0, 0.47) : 1 - e('power2.out', bu, 0.47, 0.53); px = lerp(px, xr - R - S * 0.55, go); py -= Math.sin(go * Math.PI) * sy(c, 30); } }
          return <Person key={i} x={px} y={py} s={S * (1 + 0.12 * w * (j >= 0 ? 1 : 0))} col={mix(COLD, warm, w)} fill={0.35 + 0.4 * w} k={k} glow={0.5 + 0.5 * w} />; })}
      </svg>
      <Tag c={c} x={xr} y={y + R + sy(c, 14)} k={kR} text={L[0] ?? ''} col={COLD} size={30} /><Tag c={c} x={xl} y={y + R + sy(c, 14)} k={kL} text={L[1] ?? ''} col={warm} size={30} />
    </div>
  );
};
export const GLASS_GATE: FxDef = {
  desc: 'Exclude the old from prospecting: two glass circles with people inside; those who already know you turn warm (`mark`), leave (`out`) and cross behind your head to Retargeting; on `back` one tries to return and bounces off the closed circle',
  options: 'right, left, mark, out, back, warm (seconds), labels (|), xr, xl, y, r, color',
  Behind: GateFx,
};

// ---------- glass-angles: come at them from every side — glass cards (arrow, message, image, video, list, faq, star, alert) pop right and left of your head on their words; `swing` words make the two sides pulse in turn ----------
const AnglesFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const o = outK(c), warm = glowCol(c); const T = ats(c, [0.2, 0.9, 1.6]), K2 = list(c, 'icons', ['left', 'right', 'msg']), SW = list(c, 'swing', []).map(Number); const y0 = sy(c, opt(c, 'y', 470)), gap = sy(c, opt(c, 'gap', 142)); const X = [sx(c, opt(c, 'xr', 920)), sx(c, opt(c, 'xl', 146))]; const lab = list(c, 'labels', []);
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, filter: `blur(${(1 - o) * 8}px)` }}>
      <svg style={svgFull} width={c.W} height={c.H}>
        {T.map((t, i) => { const side = i % 2, row = Math.floor(i / 2); const k = k01(c, t, 0.6, 'back.out(1.25)'); if (k <= 0) return null; const dir = side ? 1 : -1; const nw = c.t > t ? Math.exp(-(c.t - t) * 1.6) : 0; const sw = SW.reduce((a, s, j) => a + (j % 2 === side && c.t > s ? Math.exp(-(c.t - s) * 4.5) * Math.min(1, (c.t - s) * 14) : 0), 0);
          return <GCard key={i} c={c} x={X[side] - dir * (1 - k) * sx(c, 90) + dir * sw * sx(c, 20)} y={y0 + row * gap + Math.sin(c.t * 1.4 + i * 1.3) * sy(c, 4)} s={104} kind={K2[i] ?? 'msg'} col={warm} k={k} lit={Math.min(1, Math.max(nw, sw))} rot={dir * (3 - 9 * (1 - k)) * (row % 2 ? -1 : 1)} />; })}
      </svg>
      {lab.map((s, i) => s && T[i] !== undefined ? <Tag key={i} c={c} x={X[i % 2]} y={y0 + Math.floor(i / 2) * gap + sy(c, 58)} k={k01(c, T[i] + 0.2, 0.45)} text={s} col={warm} size={30} /> : null)}
    </div>
  );
};
export const GLASS_ANGLES: FxDef = {
  desc: 'Come at them from every angle: glass icon cards pop on alternating sides of your head, one per word (right, left, message, image, video…); on `swing` words («يمين ويسار يمين ويسار») the sides nudge toward the viewer in turn',
  options: 'at (seconds |), icons (left|right|msg|image|video|list|faq|star|alert|tag|magnet), labels (|), swing (seconds |), xr, xl, y, gap, color',
  Behind: AnglesFx,
};

// ---------- glass-weight: light hook vs heavy hook — a feather-light balloon drifts away and a solid glass weight drops with real mass ----------
const WeightFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const o = outK(c), warm = glowCol(c); const li = opt(c, 'light', 0.2), hv = opt(c, 'heavy', 1.8); const xl = sx(c, opt(c, 'xl', 150)), xr = sx(c, opt(c, 'xr', 914)), y = sy(c, opt(c, 'y', 660)); const L = list(c, 'labels', ['هوك عادي', 'هوك ثقيل']); const k = k01(c, li, 0.7), go = k01(c, hv - 0.1, 1.8, 'power1.in'); const f = clamp((c.t - hv + 0.26) / 0.26); const fall = f * f; const im = c.t > hv ? Math.exp(-(c.t - hv) * 5) : 0; const wob = Math.sin(c.t * 1.8) * sx(c, 8); const S = sx(c, 1.5);
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, filter: `blur(${(1 - o) * 8}px)` }}>
      <svg style={svgFull} width={c.W} height={c.H}>
        <g transform={`translate(${xl + wob},${y - sy(c, 60) - go * sy(c, 190)}) scale(${S * (0.8 + 0.2 * k)}) rotate(${wob * 0.5})`} opacity={clamp(k * 1.3) * (1 - 0.75 * go)} style={{ filter: glowFilter(COLD, 0.5) }}><ellipse cx={0} cy={-14} rx={29} ry={35} fill={ka(COLD, 0.2)} stroke="#fff" strokeWidth={3} /><path d="M-5 25 L0 20 L5 25 Z" fill="#fff" /><path d={`M0 26 C${-8 + wob * 0.4} 42 ${8 + wob * 0.4} 52 0 68`} fill="none" stroke="#fff" strokeWidth={2.6} strokeLinecap="round" /></g>
        {f > 0 && <g transform={`translate(${xr},${y - (1 - fall) * sy(c, 360)}) scale(${S},${S * (1 - 0.1 * im)})`} opacity={clamp(f * 3)} style={{ filter: glowFilter(warm, 0.7 + 0.9 * im) }}><path d="M-20 -14 C-34 -58 34 -58 20 -14" fill="none" stroke="#fff" strokeWidth={13} strokeLinecap="round" /><path d="M-24 48 A40 40 0 1 1 24 48 Z" fill={mix('#2a1c10', warm, 0.62)} stroke="#fff" strokeWidth={3.6} strokeLinejoin="round" /><path d="M-26 4 A30 30 0 0 0 -27 26" fill="none" stroke={ka('#ffffff', 0.6)} strokeWidth={5} strokeLinecap="round" /></g>}
        {c.t > hv && [-1, 1].map((d) => [0, 1, 2].map((j) => { const u = clamp((c.t - hv) / 0.7); return <circle key={d + '' + j} cx={xr + d * (sx(c, 56) + e('power2.out', u, 0, 1) * sx(c, 22 + j * 10))} cy={y + sy(c, 74) - Math.sin(u * Math.PI) * sy(c, 10 + j * 10)} r={sx(c, 6 - j)} fill="#fff" opacity={(1 - u) * 0.8} />; }))}
      </svg>
      <Tag c={c} x={xl} y={y + sy(c, 84)} k={k * (1 - go)} text={L[0] ?? ''} col={COLD} size={32} /><Tag c={c} x={xr} y={y + sy(c, 84)} k={k01(c, hv + 0.05, 0.4)} text={L[1] ?? ''} col={warm} size={34} />
    </div>
  );
};
export const GLASS_WEIGHT: FxDef = {
  desc: 'Light vs heavy: a glass balloon (the ordinary hook) floats up and away while a solid glass weight (the heavy one) drops beside your head with real mass',
  options: 'light, heavy (seconds), labels (|), xl, xr, y, color',
  Behind: WeightFx,
};

// ======================= V1.12 — ad-factory set (hook × body × CTA) =======================
const MINT = '#86e3bd';
const partCols = (warm: string) => [warm, COLD, MINT] as const;
// a small vertical ad made of three parts (hook / body / CTA); v = per-part shade 0..1
const AdMini: React.FC<{ c: FxCtx; x: number; y: number; w: number; k?: number; warm: string; v?: number[]; lit?: number; dim?: number; parts?: number; play?: boolean; rot?: number }> = ({ c, x, y, w, k = 1, warm, v = [0.6, 0.6, 0.6], lit = 0, dim = 0, parts = 3, play = true, rot = 0 }) => {
  if (k <= 0) return null; const C = partCols(warm); const s = sx(c, w) / 100;
  return <g transform={`translate(${x},${y}) rotate(${rot}) scale(${s * (0.8 + 0.2 * k) * (1 + 0.08 * lit)})`} opacity={clamp(k * 1.5) * (1 - 0.72 * dim)} style={{ filter: glowFilter(warm, 0.35 + 0.9 * lit) }}>
    <rect x={-50} y={-82} width={100} height={164} rx={20} fill={ka('#15100c', 0.6)} stroke="#fff" strokeWidth={4 + lit} />
    {[[-73, 44], [-24, 60], [41, 32]].map(([yy, h], i) => { const q = clamp(parts - i); return q > 0 ? <rect key={i} x={-41} y={yy + (1 - q) * 14} width={82} height={h} rx={10} fill={ka(mix('#1c1612', C[i], 0.35 + 0.6 * (v[i] ?? 0.6)), 0.92)} opacity={q} /> : null; })}
    {play && <path d="M-9 -8 L15 6 L-9 20 Z" fill="#fff" opacity={0.95} />}
  </g>;
};

// ---------- glass-conveyor: a content production line — ads ride a belt behind your head, faster and faster, with a live counter ----------
const ConveyorFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const o = outK(c), warm = glowCol(c); const k = k01(c, 0.05, 0.8, 'power3.out'); const y = sy(c, opt(c, 'y', 560)); const A = opt(c, 'countAt', 1.4), B = opt(c, 'countTo', 2.6), n1 = opt(c, 'n1', 150), n2 = opt(c, 'n2', 750); const gap = sx(c, 172);
  const boost = k01(c, B, 1.2, 'power2.in'); const tB = Math.max(0, c.t - B); const dist = sx(c, 150) * c.t + sx(c, 95) * (tB > 1.2 ? tB - 0.8 : (tB * tB * tB) / (3 * 1.44)); const num = Math.round(lerp(n1 * k01(c, A, 0.9, 'power2.out'), n2, k01(c, B, 1.1, 'power2.inOut')));
  const by = y + sy(c, 104);
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, filter: `blur(${(1 - o) * 8}px)` }}>
      <svg style={svgFull} width={c.W} height={c.H}>
        <path d={`M${sx(c, 64)},${by} H${sx(c, 1016)}`} stroke="#fff" strokeWidth={sx(c, 5)} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - k} style={{ filter: glowFilter(warm, 0.6) }} />
        {Array.from({ length: 10 }, (_, i) => { const px = sx(c, 80) + ((i * sx(c, 100) - dist) % sx(c, 940) + sx(c, 940)) % sx(c, 940); return <circle key={'r' + i} cx={px} cy={by + sy(c, 14)} r={sx(c, 6)} fill="none" stroke={ka('#ffffff', 0.7 * k)} strokeWidth={sx(c, 2.4)} />; })}
        {Array.from({ length: 34 }, (_, i) => { const px = sx(c, 1010) + i * gap - dist - sx(c, 60); if (px < sx(c, 70) || px > sx(c, 1012)) return null; const ed = clamp((px - sx(c, 70)) / sx(c, 60)) * clamp((sx(c, 1012) - px) / sx(c, 50)); return <g key={i} opacity={ed}><AdMini c={c} x={px} y={y + sy(c, 10) + Math.sin(c.t * 5 + i) * sy(c, 1.5)} w={98} k={k} warm={warm} v={[0.35 + 0.6 * Math.abs(Math.sin(i * 1.9)), 0.35 + 0.6 * Math.abs(Math.sin(i * 2.7 + 1)), 0.35 + 0.6 * Math.abs(Math.sin(i * 3.3 + 2))]} lit={0.25 + 0.25 * boost} /></g>; })}
      </svg>
      <Tag c={c} x={sx(c, opt(c, 'cx', 908))} y={by + sy(c, 34)} k={k01(c, A, 0.45)} text={`${num}`} col={warm} size={opt(c, 'size', 64)} />
      {str(c, 'unit', '') && <Tag c={c} x={sx(c, opt(c, 'cx', 908))} y={by + sy(c, 112)} k={k01(c, opt(c, 'unitAt', B + 0.6), 0.45)} text={str(c, 'unit', '')} col={warm} size={31} />}
    </div>
  );
};
export const GLASS_CONVEYOR: FxDef = {
  desc: 'Content production line: glass ads (hook/body/CTA strips) ride a belt behind your head, the belt speeds up and a counter climbs n1 → n2',
  options: 'countAt, countTo, unitAt (seconds), n1, n2, unit, y, cx, color', Behind: ConveyorFx,
};

// ---------- glass-factory: hook × body × CTA — three glass decks fill up on their words, then on every `mix` word one card of each flies behind your head and snaps into a finished ad; the total climbs ----------
const FactoryFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const o = outK(c), warm = glowCol(c), C = partCols(warm); const T = ats(c, [0.2, 3, 6]), N = list(c, 'counts', ['50', '3-5', '1-3']), L = list(c, 'labels', ['هوك', 'محتوى', 'CTA']); const M = list(c, 'mix', []).map(Number); const tot = opt(c, 'total', 1e9), to2 = opt(c, 'totalTo', tot + 1.2), n1 = opt(c, 'n1', 150), n2 = opt(c, 'n2', 750);
  const xr = sx(c, opt(c, 'xr', 918)), xl = sx(c, opt(c, 'xl', 150)), y1 = sy(c, opt(c, 'y1', 455)), y2 = sy(c, opt(c, 'y2', 700)); const P = [[xr, y1], [xl, y1], [xr, y2]] as const, Q = [xl, y2 + sy(c, 26)] as const; const pw = sx(c, 122), H = [44, 60, 34]; const FL = 0.5;
  const done = M.filter((t) => c.t >= t + FL).length, last = done ? M[done - 1] + FL : -9; const pop = c.t > last ? Math.exp(-(c.t - last) * 5) : 0; const kq = M.length ? k01(c, M[0] - 0.1, 0.5) : 0; const kt = k01(c, tot, 0.45); const num = Math.round(lerp(n1 * k01(c, tot, 0.8, 'power2.out'), n2, k01(c, to2, 1.0, 'power2.inOut')));
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, filter: `blur(${(1 - o) * 8}px)` }}>
      <svg style={svgFull} width={c.W} height={c.H}>
        {P.map(([x, y], i) => { const n = [6, 4, 3][i]; return <g key={i}>{Array.from({ length: n }, (_, j) => { const q = k01(c, T[i] + j * [0.11, 0.16, 0.18][i], 0.5, 'back.out(1.3)'); if (q <= 0) return null; const jj = n - 1 - j; const off = jj * sy(c, 9); return <rect key={j} x={x - pw / 2 + jj * sx(c, 4) * (i === 1 ? -1 : 1)} y={y - off - (1 - q) * sy(c, 60)} width={pw} height={sy(c, H[i] + 14)} rx={sx(c, 16)} fill={ka(mix('#1a1410', C[i], j === n - 1 ? 0.62 : 0.38), 0.86)} stroke="#fff" strokeWidth={sx(c, 2.6)} opacity={clamp(q * 1.4) * (0.55 + 0.45 * ((j + 1) / n))} style={j === n - 1 ? { filter: glowFilter(C[i], 0.7) } : undefined} />; })}</g>; })}
        {M.map((t, m) => { const u = (c.t - t) / FL; if (u <= 0 || u >= 1) return null; const q = e('power2.inOut', u, 0, 1); return P.map(([x, y], i) => <rect key={m + '-' + i} x={lerp(x, Q[0], q) - pw * 0.36} y={lerp(y + sy(c, 20), Q[1] + sy(c, [-50, 2, 50][i]), q) - Math.sin(q * Math.PI) * sy(c, [50, 0, -20][i])} width={pw * 0.72} height={sy(c, H[i] * 0.8)} rx={sx(c, 11)} fill={ka(mix('#1a1410', C[i], 0.85), 0.95)} stroke="#fff" strokeWidth={sx(c, 2.2)} style={{ filter: glowFilter(C[i], 0.9) }} />); })}
        {kq > 0 && [2, 1].map((b) => done > b ? <AdMini key={b} c={c} x={Q[0] + sx(c, 13 * b)} y={Q[1] - sy(c, 12 * b)} w={92} warm={warm} dim={0.25 * b} play={false} v={[0.5, 0.5, 0.5]} /> : null)}
        <AdMini c={c} x={Q[0]} y={Q[1]} w={92} k={kq} warm={warm} parts={done ? 3 : 0} play={done > 0} lit={Math.max(pop, 0.5 * kt)} v={[0, 1, 2].map((i) => 0.4 + 0.6 * Math.abs(Math.sin((done + 1) * (i + 1.3) * 1.7)))} />
      </svg>
      {P.map(([x, y], i) => <Tag key={i} c={c} x={x} y={y + sy(c, H[i] + 26)} k={k01(c, T[i] + 0.35, 0.45)} text={`${N[i] ?? ''} ${L[i] ?? ''}`} col={C[i]} size={32} />)}
      <Tag c={c} x={Q[0]} y={Q[1] + sy(c, 84)} k={kt} text={`${num}`} col={warm} size={54} />
    </div>
  );
};
export const GLASS_FACTORY: FxDef = {
  desc: 'Ad factory (hook × body × CTA): three glass decks fill on their words with their counts; on every `mix` word one card from each deck flies behind your head and snaps into a finished ad, a new combination each time; then the total climbs n1 → n2',
  options: 'at (3 seconds |), counts (|), labels (|), mix (seconds |), total, totalTo (seconds), n1, n2, xr, xl, y1, y2, color', Behind: FactoryFx,
};

// ---------- glass-strength: how strong is each part — glass bars fill one by one, then tick when they are right ----------
const StrengthFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const o = outK(c), warm = glowCol(c), C = partCols(warm); const T = ats(c, [0.2, 2, 4]), L = list(c, 'labels', ['Hook', 'محتوى', 'CTA']); const ok = opt(c, 'ok', 1e9); const x = sx(c, opt(c, 'x', 914)), y = sy(c, opt(c, 'y', 450)), W = sx(c, 172), h = sy(c, 40), gap = sy(c, 128);
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, filter: `blur(${(1 - o) * 8}px)` }}>
      <svg style={svgFull} width={c.W} height={c.H}>{T.map((t, i) => { const k = k01(c, t - 0.15, 0.5), f = 0.06 + 0.9 * k01(c, t + 0.1, 1.0, 'power2.out') + 0.02 * Math.sin(c.t * 4 + i); const kk = k01(c, ok + i * 0.14, 0.45, 'back.out(1.6)'); const yy = y + i * gap; if (k <= 0) return null;
        return <g key={i} opacity={k} transform={`translate(${(1 - k) * sx(c, 40)},0)`}><rect x={x - W / 2} y={yy} width={W} height={h} rx={h / 2} fill={ka('#15100c', 0.5)} stroke="#fff" strokeWidth={sx(c, 2.8)} /><rect x={x - W / 2 + sx(c, 6)} y={yy + sx(c, 6)} width={Math.max(h - sx(c, 12), (W - sx(c, 12)) * f)} height={h - sx(c, 12)} rx={h / 2} fill={mix('#ffffff', C[i], 0.75)} style={{ filter: glowFilter(C[i], 0.8 + 0.7 * kk) }} />
          {kk > 0 && <g transform={`translate(${x + W / 2 - h / 2},${yy + h / 2}) scale(${kk * sx(c, 1)})`}><circle r={21} fill="#fff" /><path d="M-9 1 L-2.5 8 L10 -7" fill="none" stroke="#1d1510" strokeWidth={5} strokeLinecap="round" strokeLinejoin="round" /></g>}</g>; })}</svg>
      {T.map((t, i) => <Tag key={i} c={c} x={x} y={y + i * gap + sy(c, 44)} k={k01(c, t, 0.45)} text={L[i] ?? ''} col={C[i]} size={32} />)}
    </div>
  );
};
export const GLASS_STRENGTH: FxDef = { desc: 'Strength of each part: three glass bars beside your head fill on their words (hook, body, CTA) and get a tick on `ok`', options: 'at (seconds |), labels (|), ok (second), x, y, color', Behind: StrengthFx };

// ---------- glass-team: too heavy for one — a big ad block presses on one person; on `team` others slide in and lift it together ----------
const TeamFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const o = outK(c), warm = glowCol(c); const k = k01(c, 0.05, 0.7, 'power2.out'), hd = opt(c, 'hard', 1.2), tm = opt(c, 'team', 3); const x = sx(c, opt(c, 'x', 908)), y = sy(c, opt(c, 'y', 700)); const press = k01(c, hd, 0.7, 'power2.inOut'), lift = k01(c, tm + 0.35, 0.8, 'back.out(1.4)'); const shake = press * (1 - lift) * Math.sin(c.t * 26) * sx(c, 1.8); const by = y - sy(c, 178) + press * (1 - lift) * sy(c, 34) - lift * sy(c, 14);
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, filter: `blur(${(1 - o) * 8}px)` }}>
      <svg style={svgFull} width={c.W} height={c.H}>
        <g transform={`translate(${x + shake},${by}) scale(${0.85 + 0.15 * k})`} opacity={clamp(k * 1.4)} style={{ filter: glowFilter(mix(RED2, warm, 1 - press * (1 - lift)), 0.7) }}><rect x={-sx(c, 92)} y={-sy(c, 58)} width={sx(c, 184)} height={sy(c, 112)} rx={sx(c, 24)} fill={ka(mix('#1b140f', mix(warm, RED2, press * (1 - lift)), 0.45), 0.72)} stroke="#fff" strokeWidth={sx(c, 3.2)} /><g transform={`scale(${sx(c, 1.05)})`}><rect x={-34} y={-30} width={68} height={56} rx={9} fill="none" stroke="#fff" strokeWidth={4.4} /><path d="M-34 -13 H34 M-18 -30 L-26 -13 M4 -30 L-4 -13 M26 -30 L18 -13" stroke="#fff" strokeWidth={4.4} strokeLinecap="round" /><path d="M-7 -4 L11 6 L-7 16 Z" fill="#fff" /></g></g>
        {[-1, 1].map((d, i) => { const q = k01(c, tm + i * 0.15, 0.6, 'back.out(1.3)'); return <Person key={d} x={x + d * sx(c, 66) + d * (1 - q) * sx(c, 50)} y={y + sy(c, 6)} s={sx(c, 78)} col={warm} fill={0.5} k={q} glow={0.6} />; })}
        <Person x={x} y={y + press * (1 - lift) * sy(c, 16)} s={sx(c, 96) * (1 - 0.1 * press * (1 - lift))} col={mix(mix(COLD, RED2, press), warm, lift)} fill={0.2 + 0.4 * lift} k={k} />
      </svg>
      <Tag c={c} x={x} y={y + sy(c, 62)} k={k01(c, tm + 0.3, 0.45)} text={str(c, 'label', 'فريق عمل')} col={warm} size={33} />
    </div>
  );
};
export const GLASS_TEAM: FxDef = { desc: 'Too heavy for one person: a glass production block presses down on a lone person (`hard`), then on `team` two others slide in and they lift it together', options: 'hard, team (seconds), label, x, y, color', Behind: TeamFx };

// ---------- glass-winner: test many, keep the winner, copy it — a grid of ads fades except one; it crosses behind your head and multiplies on the other side ----------
const WinnerFx: React.FC<{ c: FxCtx }> = ({ c }) => {
  const o = outK(c), warm = glowCol(c); const tst = opt(c, 'test', 0.2), win = opt(c, 'win', 2), cp = opt(c, 'copy', 3.4); const xl = sx(c, opt(c, 'xl', 150)), xr = sx(c, opt(c, 'xr', 912)), y = sy(c, opt(c, 'y', 470)); const gx = sx(c, 84), gy = sy(c, 132), W = 3; const kw = k01(c, win, 0.7), go = k01(c, cp - 0.75, 0.95, 'power2.inOut'); const w0 = 62;
  const pos = (i: number) => [xl + ((i % 2) - 0.5) * gx, y + Math.floor(i / 2) * gy] as const; const vs = (i: number) => [0, 1, 2].map((j) => 0.25 + 0.75 * Math.abs(Math.sin((i + 1.2) * (j + 1.7) * 1.3))); const [wx, wy] = pos(W); const scan = c.t > tst + 0.9 && kw <= 0 ? Math.floor((c.t - tst - 0.9) / 0.22) % 6 : -1;
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, filter: `blur(${(1 - o) * 8}px)` }}>
      <svg style={svgFull} width={c.W} height={c.H}>
        {Array.from({ length: 6 }, (_, i) => { const [x, yy] = pos(i); const k = k01(c, tst + i * 0.1, 0.5, 'back.out(1.3)'); if (i === W && go > 0) return null; return <AdMini key={i} c={c} x={x} y={yy} w={w0} k={k} warm={warm} v={vs(i)} play={false} lit={i === W ? kw : scan === i ? 0.6 : 0} dim={i === W ? 0 : kw} />; })}
        {[[-1, 0], [1, 0], [-1, 1], [1, 1], [0, 1]].map(([dx, dy], i) => { const q = k01(c, cp + 0.12 + i * 0.13, 0.5, 'back.out(1.3)'); return <AdMini key={'c' + i} c={c} x={xr + dx * sx(c, 70) * q} y={y + sy(c, 60) + (dy ? sy(c, 158) : 0) * q} w={56} k={q} warm={warm} v={vs(W)} play={false} lit={0.35} />; })}
        {go > 0 && <AdMini c={c} x={lerp(wx, xr, go)} y={lerp(wy, y + sy(c, 60), go) - Math.sin(go * Math.PI) * sy(c, 40)} w={lerp(w0, 74, go)} warm={warm} v={vs(W)} lit={1} />}
      </svg>
    </div>
  );
};
export const GLASS_WINNER: FxDef = { desc: 'Test many, keep the winner, copy it: six small glass ads are scanned beside your head, all fade but one (`win`), which crosses behind your head and multiplies into copies (`copy`)', options: 'test, win, copy (seconds), xl, xr, y, color', Behind: WinnerFx };
