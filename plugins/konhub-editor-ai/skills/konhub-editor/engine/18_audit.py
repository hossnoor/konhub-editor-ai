#!/usr/bin/env python3
"""Objective audit for the reviewer — what frame sheets cannot show.
  · cut joins: every join in the output is measured; a word that starts already loud (no rise) = clipped first letter,
    a word that stops while still loud = clipped tail.
  · leftover slips: the kept words (verbatim.json mapped through cut.json) are scanned for repeated words / phrases
    and filler sounds (اه، امم، ايوة…).
  · zoom rhythm: changes per minute, instant jumps, shortest gap (calm style: ≤ 3/min, no click spam).
  · leftover silences ≥ 0.25 s in the output.
usage: python3 18_audit.py <work> [video] → <work>/review/audit.md"""
import sys, os, re, json, subprocess, numpy as np
W = os.path.abspath(sys.argv[1]); os.makedirs(os.path.join(W, 'review'), exist_ok=True)
J = lambda n, d=None: json.load(open(os.path.join(W, n))) if os.path.exists(os.path.join(W, n)) else d
def nz(s):
    s = re.sub(r'[ًٌٍَُِّْـ؟?،.!,]', '', s or ''); return s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ة', 'ه').replace('ى', 'ي')
def lev(p):
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
    h = 160; return np.array([20 * np.log10(np.sqrt((a[i:i + h] ** 2).mean()) + 1e-9) for i in range(0, len(a) - h, h)])
out = []; bad = 0
cut = J('cut.json', {}); keep = cut.get('keep', [])
FPS = (J('probe.json', {}) or {}).get('fps') or 30
DUR = lambda s, e: max(1, round((e - s) * FPS)) / FPS   # reel.py cut keeps round(len·fps) frames per segment — sum those or joins drift late
# map source → output
def s2o(t):
    acc = 0
    for s, e in keep:
        if s <= t <= e: return acc + t - s
        acc += DUR(s, e)
    return None
# 1) joins
sp = os.path.join(W, 'speech.wav')
if os.path.exists(sp) and keep:
    e = lev(sp); fl = np.percentile(e, 8); acc = 0; clip = []
    for k, (s, t) in enumerate(keep):
        if k:
            i = int(acc * 100)
            if 2 < i < len(e) - 4:
                pre_tail = e[i - 2:i].max(); head = e[i:i + 2].max()
                if head > fl + 25 and e[i] > e[i + 3] - 3: clip.append((acc, 'بداية كلمة مقطوعة (يبدأ عالي بلا صعود)'))
                if pre_tail > fl + 25 and e[i - 1] >= e[i - 4] - 3: clip.append((acc, 'ذيل كلمة مقطوع (يوقف وهو عالي)'))
        acc += DUR(s, t)
    out.append(f'## نقاط القص ({len(keep) - 1}) — مشبوه: {len(clip)}')
    out += [f'- ⚠️ {t:.2f}ث: {w}' for t, w in clip]; bad += len(clip)
    # leftover silences
    q = e < fl + 12; runs = []; i = 0
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]: j += 1
            if j - i >= 25 and i > 0 and j < len(q): runs.append((i / 100, (j - i) / 100))
            i = j
        else: i += 1
    out.append(f'## سكتات باقية ≥ 0.25ث: {len(runs)}'); out += [f'- {t:.2f}ث ({d:.2f}ث)' for t, d in runs[:30]]
# 2) leftover slips
vb = J('verbatim.json')
if vb and keep:
    kept = []
    for t, w in vb:                                   # 17_verbatim chunks overlap by ~0.25 s: drop the echo of the same word
        o = s2o(t)
        if o is not None and not (kept and nz(kept[-1][1]) == nz(w) and abs(kept[-1][0] - o) < 0.45): kept.append((o, w))
    fill = {'اه', 'ااه', 'امم', 'ام', 'ايوه', 'ايوة', 'اا', 'آآ'}
    rep = []
    for i in range(1, len(kept)):
        a, b = nz(kept[i - 1][1]), nz(kept[i][1])
        if a == b and len(a) > 1: rep.append((kept[i][0], f'«{kept[i][1]}» مكررة'))
        if nz(kept[i][1]) in {nz(x) for x in fill}: rep.append((kept[i][0], f'حشو «{kept[i][1]}»'))
        for n in (2, 3):
            if i >= 2 * n - 1 and [nz(x[1]) for x in kept[i - 2 * n + 1:i - n + 1]] == [nz(x[1]) for x in kept[i - n + 1:i + 1]]:
                rep.append((kept[i - n + 1][0], 'عبارة مكررة: ' + ' '.join(x[1] for x in kept[i - n + 1:i + 1])))
    out.append(f'## كلام مكرر/حشو باقي: {len(rep)} (اسمعها — التكرار المقصود للتأكيد يبقى)'); out += [f'- ⚠️ {t:.2f}ث: {w}' for t, w in rep]; bad += len(rep)
    out.append('## النص كما يُسمع بالناتج (اقرأه كجمل — أي بداية غلط أو تصحيح باقي؟)')
    line, last = [], 0
    for t, w in kept:
        if t - last > 6 and line: out.append(f'- {last:.0f}ث: ' + ' '.join(line)); line = []; last = t
        line.append(w)
    if line: out.append(f'- {last:.0f}ث: ' + ' '.join(line))
# 3) zoom rhythm
z = J('zoom.json', {}); mv = z.get('moves', []); dur = cut.get('total') or 60
if mv:
    ch = [m for i, m in enumerate(mv) if i == 0 or abs(m['to'] - mv[i - 1]['to']) > 0.005]
    jumps = [m for m in ch if m.get('dur', 0) == 0]
    gaps = np.diff([m['t'] for m in ch]) if len(ch) > 1 else [99]
    rate = len(ch) / dur * 60
    out.append(f'## الزوم: {len(ch)} تغيير · {rate:.1f}/دقيقة · قفزات فورية {len(jumps)} · أقصر فاصل {min(gaps):.2f}ث')
    out.append('- (وصف بس — الحكم بالعين: هل الزوم يمشي مع الفكرة ولا يقفز مع القصات؟)')
    cuts = []; acc = 0
    for s_, e_ in keep: acc += DUR(s_, e_); cuts.append(acc)
    on_cut = [m for m in jumps if any(abs(m['t'] - c) < 0.12 for c in cuts)]
    run = 0; worst = 0
    for i in range(1, len(on_cut)):
        run = run + 1 if on_cut[i]['t'] - on_cut[i - 1]['t'] < 6 else 0; worst = max(worst, run)
    if worst >= 2: out.append(f'- ⚠️ قفزات زوم ورا بعض على قصات متتالية ({worst + 1} بأقل من 6ث بين كل وحدة) — العين تتعب'); bad += 1
# 4) motion share
pro = J('pro.json', {})
if pro.get('beats'):
    tot = sum(b.get('dur', 0) for b in pro['beats']); out.append(f'## الموشن: {len(pro["beats"])} لحظة · {tot / dur * 100:.0f}٪ من الوقت')
open(os.path.join(W, 'review', 'audit.md'), 'w').write('# تدقيق آلي (Konhub 18_audit)\n\n' + '\n'.join(out) + '\n')
print('\n'.join(out[:60])); print(f'\n{"❌" if bad else "✅"} مشاكل: {bad} ← {W}/review/audit.md')
