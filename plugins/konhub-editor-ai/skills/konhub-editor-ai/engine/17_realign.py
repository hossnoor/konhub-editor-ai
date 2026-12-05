# -*- coding: utf-8 -*-
"""17_realign.py — تفريغ دقيق بالتوقيت (Hoss V5.1)
ليش: التفريغ الكامل (ملف دقيقتين مرة وحدة) ينزاح توقيته لين نص ثانية، ويحذف التأتأة والبدايات المقطوعة.
الحل: نقسم الصوت على الوقفات الطبيعية لمقاطع ~4–6 ث، ونفرّغ كل مقطع لحاله (سياق قصير = توقيت أدق + يكتب
التردد والتكرار اللي قاله فعلاً)، وبعدين كل كلمة تبدأ على أول صوت فعلي (طاقة الصوت).
الناتج: words.json (يستبدل القديم — القديم ينحفظ words_full.json) + realign.json (احتمال كل كلمة).
الاستخدام: python3 17_realign.py <work>"""
import sys, os, json, subprocess, re, wave
import numpy as np

w = sys.argv[1]; A = os.path.join(w, "a.wav")
E = {}
for ln in open(os.path.expanduser("~/.konhub-editor-ai/env"), encoding="utf-8"):
    m = re.match(r'export (\w+)="?([^"]*)"?', ln.strip())
    if m: E[m.group(1)] = m.group(2)
WB, WM = E["WHISPER_BIN"], E["WHISPER_MODEL"]
RNN = os.path.expanduser("~/.konhub-editor-ai/models/sh.rnnn")

wf = wave.open(A); sr = wf.getframerate(); a = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(float)
if wf.getnchannels() > 1: a = a.reshape(-1, wf.getnchannels()).mean(1)
hop = sr // 100; n = len(a) // hop
db = np.array([20 * np.log10(np.sqrt((a[i*hop:(i+1)*hop] ** 2).mean()) + 1) - 90 for i in range(n)])
dur = n / 100
floor = float(np.percentile(db, 8)); speech = float(np.percentile(db, 75))
TH = max(floor + 0.45 * (speech - floor), speech - 22)        # عتبة الكلام من الملف نفسه
voiced = db > TH

# ── تقسيم على الوقفات: كل مقطع 3.5–6.5 ث، القطع بأطول/أهدأ وقفة
def quiet_runs(lo, hi):
    runs, i = [], lo
    while i < hi:
        if not voiced[i]:
            j = i
            while j < hi and not voiced[j]: j += 1
            runs.append((i, j)); i = j
        else: i += 1
    return runs
cuts = [0]; i = 0
while i < n:
    lo, hi = i + 350, min(n, i + 650)
    if hi >= n: break
    rs = [r for r in quiet_runs(lo, hi) if r[1] - r[0] >= 4]
    if rs: r = max(rs, key=lambda r: (r[1] - r[0], -abs((r[0] + r[1]) / 2 - (i + 500)))); c = (r[0] + r[1]) // 2
    else: c = lo + int(np.argmin(db[lo:hi]))
    cuts.append(c); i = c
cuts.append(n)

tmp = os.path.join(w, ".ra"); os.makedirs(tmp, exist_ok=True)
words = []
for k in range(len(cuts) - 1):
    c0, c1 = cuts[k] / 100, cuts[k + 1] / 100
    if not voiced[cuts[k]:cuts[k + 1]].any(): continue
    s0 = max(0, c0 - 0.6); e0 = min(dur, c1 + 0.6)
    clip = os.path.join(tmp, f"{k:03d}.wav")
    af = "highpass=f=80" + (f",arnndn=m='{RNN}'" if os.path.exists(RNN) else "")
    subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{s0}", "-t", f"{e0 - s0}", "-i", A, "-af", af, "-ar", "16000", "-ac", "1", "-y", clip], check=True)
    subprocess.run([WB, "-m", WM, "-l", "ar", "-ml", "1", "-sow", "-ojf", "-of", clip[:-4], "-f", clip, "-t", str(os.cpu_count() or 2)],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try: d = json.load(open(clip[:-4] + ".json", encoding="utf-8"))
    except Exception: continue
    for x in d.get("transcription", []):
        t = re.sub(r"^[\s،,.؛:!؟?\-\"]+|[\s،,.؛:!\-\"]+$", "", x["text"])
        if not t: continue
        ws, we = s0 + x["offsets"]["from"] / 1000, s0 + x["offsets"]["to"] / 1000
        if not (c0 - 0.05 <= (ws + we) / 2 < c1 + 0.05): continue           # كل كلمة من مقطعها الأساسي بس
        ps = [tk.get("p", 1) for tk in x.get("tokens", []) if not tk.get("text", "").startswith("[")]
        words.append([round(ws, 3), round(we, 3), t, round(float(np.mean(ps)) if ps else 1.0, 3)])
    print(f"  {k+1}/{len(cuts)-1}  {c0:6.2f}–{c1:6.2f}  " + " ".join(x[2] for x in words if c0 - 0.05 <= (x[0] + x[1]) / 2 < c1 + 0.05), flush=True)

# هلوسة نهاية المقاطع («ترجمة…» «اشتركوا…»)
BAD = re.compile(r"ترجمة|اشترك|نانسي|قنقر|موسيقى|شكرا للمشاهدة")
words = [x for x in words if not BAD.search(x[2])]
words.sort(key=lambda x: x[0])
# بداية كل كلمة على أول صوت فعلي، ونهايتها على آخر صوت قبل الكلمة الجاية
for k, x in enumerate(words):
    i = int(x[0] * 100); lim = int(max(x[1], x[0] + 0.06) * 100)
    if i < n and not voiced[max(0, i - 2):i + 3].any():
        j = i
        while j < min(n, lim) and not voiced[j]: j += 1
        x[0] = j / 100
    else:                                        # بداية الكلمة بنص صوت: ارجع لأقرب انخفاض (≤ 0.12ث)
        j = i; best = i
        while j > max(0, i - 12):
            if db[j] < db[best] - 1: best = j
            j -= 1
        x[0] = best / 100 if db[best] < db[i] - 4 else x[0]
    nxt = words[k + 1][0] if k + 1 < len(words) else dur
    e = int(min(x[1], nxt) * 100)
    while e > int(x[0] * 100) + 4 and e < n and not voiced[e - 1]: e -= 1
    x[1] = max(x[0] + 0.05, e / 100)
src = os.path.join(w, "words.json")
if os.path.exists(src) and not os.path.exists(os.path.join(w, "words_full.json")): os.rename(src, os.path.join(w, "words_full.json"))
json.dump([[x[0], x[1], x[2]] for x in words], open(src, "w", encoding="utf-8"), ensure_ascii=False)
json.dump({"th": TH, "words": words}, open(os.path.join(w, "realign.json"), "w", encoding="utf-8"), ensure_ascii=False)
print(f"✅ {len(words)} كلمة بتوقيت دقيق (عتبة الصوت {TH:.0f} dB) ← words.json")
