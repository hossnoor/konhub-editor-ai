#!/usr/bin/env python3
"""V1.6 — tighten: يقص كل سكتة باقية داخل المقاطع المحفوظة (خصوصاً وسط الجملة).

ليش: cleancut يشيل السكتات بين الجمل والتردد بالكلمات، لكن الوقفات القصيرة وسط الجملة (0.15–0.6ث) — وقت ما يفكّر
المتكلم بالكلمة الجاية — تبقى، وتخلي الإيقاع ثقيل. حسام (15 ديسمبر): «قص كل السكتات بالذات وأنا في نص الجملة».

الطريقة: طاقة الصوت كل 10ms على صوت المصدر (a.wav)، وأرضية الضجيج من المقاطع نفسها. أي سكون أطول من --min (0.14ث)
داخل مقطع محفوظ ينقص لين يبقى --pad (0.04ث) من كل جهة. والحروف الهامسة (س، ش، ف، ه) فوق العتبة فما تنقص كلمة.
وطرفي كل مقطع (أول وآخر سكون) ينقصون لنفس الحد.

usage: python3 15_tighten.py <work> [--min 0.14] [--pad 0.04] [--dry]
بعده: cut ← ثم تحقق بالتفريغ إن الجمل كاملة (reel.py listen أو retime --check).
"""
import json, os, subprocess, sys
import numpy as np

W = os.path.abspath(sys.argv[1])
arg = lambda k, d: float(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
MIN, PAD, DRY = arg('--min', 0.14), arg('--pad', 0.04), '--dry' in sys.argv

a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(W, 'a.wav'), '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
H = 160; e = np.array([20 * np.log10(np.sqrt((a[i:i + H] ** 2).mean()) + 1e-9) for i in range(0, len(a) - H, H)])
cut = json.load(open(os.path.join(W, 'cut.json'))); K = cut['keep']
inside = np.concatenate([e[int(s * 100):int(t * 100)] for s, t in K])
floor, speech = np.percentile(inside, 8), np.percentile(inside, 92)
thr = floor + max(7.0, 0.28 * (speech - floor))
print(f'🔈 أرضية {floor:.1f}dB · كلام {speech:.1f}dB · عتبة السكون {thr:.1f}dB')
quiet = e < thr
# a run counts as silence only if it is quiet for its whole length (with 1 loud frame forgiven — clicks)
new, removed, n = [], 0.0, 0
for s, t in K:
    i0, i1 = int(round(s * 100)), int(round(t * 100)); cur = s; i = i0
    while i < i1:
        if quiet[i]:
            j = i
            while j < i1 and (quiet[j] or (j + 1 < i1 and quiet[j + 1] and j > i)): j += 1
            a0, a1 = i / 100, j / 100
            if a1 - a0 >= MIN:
                lead = a0 <= s + 0.005; tail = a1 >= t - 0.005
                c0 = a0 if lead else a0 + PAD; c1 = a1 if tail else a1 - PAD
                if lead: c0 = a0; c1 = a1 - PAD
                if tail: c0 = a0 + PAD; c1 = a1
                if c1 - c0 > 0.02:
                    if c0 > cur + 0.01: new.append([round(cur, 3), round(c0, 3)])
                    removed += c1 - c0; n += 1; cur = c1
            i = j
        else: i += 1
    if t > cur + 0.01: new.append([round(cur, 3), round(t, 3)])
new = [k for k in new if k[1] - k[0] >= 0.06]
print(f'✂️ {n} سكتة داخل الكلام · {removed:.1f}ث انشالت · {len(K)} ← {len(new)} مقطع · المدة {sum(b - a for a, b in K):.1f} ← {sum(b - a for a, b in new):.1f}ث')
if not DRY:
    json.dump(dict(cut, keep=new, tightened={'min': MIN, 'pad': PAD, 'removed': round(removed, 2)}), open(os.path.join(W, 'cut.json'), 'w'), ensure_ascii=False, indent=1)
