# -*- coding: utf-8 -*-
"""19_sync.py — مزامنة الكلمات بالصوت نفسه (Hoss V5.5)
ليش: توقيت التفريغ (حتى الدقيق) ينزاح عشرات أو مئات الملي ثانية داخل الكلام المتصل. الكابشن والموشن لازم يبدأون
     **مع بداية صوت الكلمة بالضبط**. هذا يثبّت بداية كل كلمة على حدّ صوتي حقيقي (هبوط/صعود طاقة أو بداية مقطع)
     بترتيب الكلمات (برمجة ديناميكية)، ثم يقيس الدقة.
    python3 19_sync.py <work>            ← يعدّل words.json (النسخة القديمة words_presync.json) + sync.json (تقرير)
    python3 19_sync.py <work> --check    ← يقيس بس: كل كلمة بالكابشن (بعد القص) كم تبعد عن أقرب بداية صوت
بعده: regroup ← captions (أو cut لو ما قصّيت)."""
import sys, os, json, wave
import numpy as np

w = sys.argv[1]; CHECK = "--check" in sys.argv
J = lambda f, d=None: json.load(open(os.path.join(w, f), encoding="utf-8")) if os.path.exists(os.path.join(w, f)) else d

def feats(path):
    wf = wave.open(path); sr = wf.getframerate(); a = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(np.float32)
    if wf.getnchannels() > 1: a = a.reshape(-1, wf.getnchannels()).mean(1)
    hop = sr // 200                                                     # 5ms
    n = len(a) // hop; fr = a[:n * hop].reshape(n, hop)
    db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1) - 90
    win = np.hanning(hop * 4); spec = []
    for i in range(n):
        s = a[i * hop:i * hop + hop * 4]
        if len(s) < hop * 4: s = np.pad(s, (0, hop * 4 - len(s)))
        spec.append(np.log(np.abs(np.fft.rfft(s * win))[: hop * 4 * 4000 // sr + 1] + 1))
    S = np.array(spec); flux = np.r_[0, np.maximum(S[1:] - S[:-1], 0).sum(1)]
    sm = np.convolve(db, np.ones(6) / 6, "same")                         # 30ms
    return db, sm, flux, 0.005

def onsets(db, sm, flux, dt):
    """بدايات صوتية: (1) صمت ← صوت، (2) قاع طاقة ثم صعود ≥ 4dB خلال 60ms، (3) قمة تدفق طيفي قوية"""
    floor = np.percentile(db, 8); speech = np.percentile(db, 75); th = max(floor + 0.45 * (speech - floor), speech - 22)
    on = set(); n = len(db)
    for i in range(1, n):
        if sm[i] >= th and sm[i - 1] < th: on.add(i)
    for i in range(3, n - 12):
        if sm[i] <= sm[i - 3:i + 4].min() + 1e-6 and sm[i + 1:i + 13].max() - sm[i] >= 4 and sm[i + 1:i + 13].max() >= th: on.add(i + 1)
    fz = (flux - np.median(flux)) / (np.std(flux) + 1e-6)
    for i in range(2, n - 2):
        if fz[i] > 2.2 and fz[i] == fz[i - 2:i + 3].max() and sm[i] >= th - 6: on.add(i)
    return np.array(sorted(on)) * dt, th

def align(words, cand, maxd=0.3):
    """لكل كلمة: أقرب بداية صوتية لبداية التفريغ (±maxd) بترتيب صارم — برمجة ديناميكية"""
    N = len(words); C = []
    for s, e, t in words:
        c = [x for x in cand if abs(x - s) <= maxd]
        C.append([(x, abs(x - s)) for x in c] + [(s, maxd * 0.9)])    # بدون حدّ قريب = يبقى توقيت التفريغ (بتكلفة)
    INF = 1e9; cost = [[INF] * len(C[i]) for i in range(N)]; back = [[-1] * len(C[i]) for i in range(N)]
    for j, (x, c) in enumerate(C[0]): cost[0][j] = c
    for i in range(1, N):
        for j, (x, c) in enumerate(C[i]):
            for k, (y, _) in enumerate(C[i - 1]):
                if x >= y + 0.05 and cost[i - 1][k] + c < cost[i][j]: cost[i][j] = cost[i - 1][k] + c; back[i][j] = k
            if cost[i][j] >= INF:                                          # ما فيه ترتيب ممكن — خذ أقل تكلفة
                k = int(np.argmin(cost[i - 1])); cost[i][j] = cost[i - 1][k] + c + 1; back[i][j] = k
    j = int(np.argmin(cost[-1])); out = [0.0] * N
    for i in range(N - 1, -1, -1): out[i] = C[i][j][0]; j = back[i][j] if i else j
    return out

if CHECK:
    caps = J("caps.json"); sp = os.path.join(w, "speech.wav")
    db, sm, fl, dt = feats(sp); cand, th = onsets(db, sm, fl, dt)
    WS = [x for c in caps["cards"] for x in c["w"]]
    d = np.array([min(abs(cand - x["s"])) if len(cand) else 9 for x in WS])
    lag = np.array([x["s"] - cand[np.argmin(abs(cand - x["s"]))] for x in WS])
    print(f"📏 {len(WS)} كلمة بالكابشن مقابل بدايات الصوت بالفيديو النهائي:")
    for lim in (0.035, 0.07, 0.1, 0.2): print(f"   ≤ {int(lim*1000)}ms: {np.mean(d <= lim) * 100:5.1f}٪")
    print(f"   متوسط الفرق {np.mean(d) * 1000:.0f}ms · الوسيط {np.median(d) * 1000:.0f}ms · أسوأ {np.max(d) * 1000:.0f}ms")
    bad = [(x["t"], round(x["s"], 2), round(l * 1000)) for x, l, dd in zip(WS, lag, d) if dd > 0.1]
    if bad: print("   ⚠️ أبعد من 100ms: " + " · ".join(f"«{t}» {s}ث ({'+' if l > 0 else ''}{l}ms)" for t, s, l in bad[:15]))
    json.dump({"within35": float(np.mean(d <= 0.035)), "within70": float(np.mean(d <= 0.07)), "mean_ms": float(np.mean(d) * 1000)}, open(os.path.join(w, "sync_check.json"), "w"))
    sys.exit()

words = J("words.json"); db, sm, fl, dt = feats(os.path.join(w, "a.wav")); cand, th = onsets(db, sm, fl, dt)
new = align(words, cand, 0.3)
for k in range(len(words)): words[k] = [new[k]] + list(words[k][1:]) if False else words[k]
# تمريرة ثانية أوسع للكلمات اللي ما لقت حد قريب (التفريغ بعيد عنها أكثر من 0.3ث)
far = [k for k, x in enumerate(new) if len(cand) and min(abs(cand - x)) > 0.08]
if far:
    w2 = [[new[k]] + list(words[k][1:]) for k in range(len(words))]
    new2 = align(w2, cand, 0.5)
    for k in far: new[k] = new2[k]
    for k in range(1, len(new)):
        if new[k] < new[k - 1] + 0.05: new[k] = new[k - 1] + 0.05
if not os.path.exists(os.path.join(w, "words_presync.json")): json.dump(words, open(os.path.join(w, "words_presync.json"), "w", encoding="utf-8"), ensure_ascii=False)
sh = []
for k, (x, s) in enumerate(zip(words, new)):
    sh.append(s - x[0]); x[0] = round(s, 3)
    if x[1] < x[0] + 0.06: x[1] = round(x[0] + 0.06, 3)
for k in range(len(words) - 1):                                         # النهاية ما تتجاوز بداية اللي بعدها
    if words[k][1] > words[k + 1][0]: words[k][1] = max(words[k][0] + 0.04, words[k + 1][0])
json.dump(words, open(os.path.join(w, "words.json"), "w", encoding="utf-8"), ensure_ascii=False)
sh = np.abs(np.array(sh))
json.dump({"moved": int(np.sum(sh > 0.005)), "mean_shift_ms": float(np.mean(sh) * 1000), "max_shift_ms": float(np.max(sh) * 1000)}, open(os.path.join(w, "sync.json"), "w"))
print(f"🎯 مزامنة {len(words)} كلمة على بدايات الصوت: تحرّكت {int(np.sum(sh > 0.005))} · متوسط التحريك {np.mean(sh)*1000:.0f}ms · أقصى {np.max(sh)*1000:.0f}ms ← regroup ثم captions")
