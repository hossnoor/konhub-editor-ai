#!/usr/bin/env python3
"""Clean cut from scratch with a real speech detector (Silero VAD) — every silence goes, no word loses its start or tail.
  1) per 10 ms: silence = level < room floor + 20 dB (breaths, hums), or VAD < 0.3 and level < floor + 28 dB.
  2) every silence ≥ 0.15 s goes — even mid-sentence — keeping 90 ms after the last sound and 60 ms before the next
     (soft first letters like ف ه س ش live there).
  3) slips.json [[from, to, "why"], …] (source seconds, word boundaries from verbatim.json) are removed;
     each edge snaps to the quietest 10 ms within ±80 ms so the cut never lands inside a syllable.
usage: python3 16_vadcut.py <work> [--dry]   → cut.json (keep/removed/total)  — then `reel.py cut <work>`"""
import sys, os, json, subprocess, importlib.util, numpy as np
SNAP = 0.04   # slip edges come from word timings — only nudge to the quietest 10 ms nearby
MIN = 15   # a silence ≥ 0.15 s is cut (shorter = inside the phrase)
QUIET = 20  # dB over the room floor: below this is not speech
W = os.path.abspath(sys.argv[1]); DRY = '--dry' in sys.argv; HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location('vad', os.path.join(HERE, '14_vad.py')); V = importlib.util.module_from_spec(sp); sp.loader.exec_module(V)
wav = os.path.join(W, 'a.wav'); P, a = V.probs(wav); FR = 0.032; dur = len(a) / 16000
h = 160; e = np.array([20 * np.log10(np.sqrt((a[i:i + h] ** 2).mean()) + 1e-9) for i in range(0, len(a) - h, h)])
floor = np.percentile(e, 8)
THR = max(floor + QUIET, np.percentile(e, 92) - 27)   # V1.9: a very quiet room (external mic) puts floor+20 below breaths and room tail — also measure down from the speech level
p10 = np.array([P[min(len(P) - 1, int(i * 0.01 / FR))] for i in range(len(e))])
# silence = level near the room floor, or (detector sure there is no voice and level low: soft breaths)
q = (e < THR) | ((p10 < 0.3) & (e < THR + 7))   # breaths and soft hums between phrases (≈ floor+10…20 dB) are silence; speech sits at floor+30…40
R, i, last = [], 0, 0.0
while i < len(q):
    if q[i]:
        j = i
        while j < len(q) and q[j]: j += 1
        if j - i >= MIN or i == 0 or j == len(q):
            s0, t0 = i / 100, j / 100
            if s0 > last: R.append([max(0, last), min(dur, s0 + 0.09)])   # speech before it, 90 ms tail kept (word endings fade)
            last = max(t0 - 0.06, s0 + 0.09)                               # 60 ms kept before the next first letter
        i = j
    else: i += 1
if last < dur - 0.05: R.append([last, dur])
R = [[s, t] for s, t in R if t - s > 0.1]
def quiet(t):
    i0, i1 = int((t - SNAP) * 100), int((t + SNAP) * 100); i = i0 + int(np.argmin(e[max(0, i0):i1])); return i / 100
slips = json.load(open(os.path.join(W, 'slips.json'))) if os.path.exists(os.path.join(W, 'slips.json')) else []
keep = R
for f, to, *_ in slips:
    f, to = quiet(f), quiet(to); nk = []
    for s, t in keep:
        if t <= f or s >= to: nk.append([s, t]); continue
        if s < f - 0.05: nk.append([s, f])
        if t > to + 0.05: nk.append([to, t])
    keep = nk
keep = [[round(s, 3), round(t, 3)] for s, t in keep if t - s > 0.08]
rem, p = [], 0
for s, t in keep:
    if s > p: rem.append([round(p, 3), s])
    p = t
if p < dur: rem.append([p, round(dur, 3)])
tot = sum(t - s for s, t in keep)
print(f'🎙️ VAD: {len(R)} مقطع كلام · {len(slips)} غلطة تنشال · الناتج {tot:.2f}ث من {dur:.2f}ث ({len(keep)} مقطع)')
if not DRY:
    json.dump({'keep': keep, 'total': round(tot, 3), 'src_dur': round(dur, 3), 'removed': rem, 'method': 'vadcut', 'slips': slips}, open(os.path.join(W, 'cut.json'), 'w'), ensure_ascii=False, indent=1)
    print('✅ cut.json — الحين: reel.py cut <work>')
