# -*- coding: utf-8 -*-
"""14_cleancut.py — قص نظيف مشدود (Hoss V5.1) — يطبّق مباشرة بدون قائمة
يشيل:
  • السكتات — حتى القصيرة بين الجمل (≥ 0.14ث) ← يبقي نَفَس قصير (0.06 + 0.05ث، وبين الجمل 0.09 + 0.06)
  • التردد «آآ/امم/اه» — من التفريغ الحرفي ومن الصوت (صوت بلا كلمة)
  • الكلمة المقطوعة ثم المعادة («ال… المحتوى»)
  • التكرار بالغلط («عن عن» · «نبرة الصوت نبرة الصوت») — التكرار 3 مرات أو كلمات التأكيد (جدا جدا جدا) يبقى
  • البداية المعادة: يبدأ الجملة، يوقف/يتردد، ويعيدها ← تنشال المحاولة الأولى
  • التصحيح: كلمة وبعدها نفس الكلمة مصحّحة («صار صارت» · «يعطيك يعطيكم») ← تنشال الأولى
المدخل: words.json (من 17_realign.py) + words_full.json (التفريغ الكامل — للمقارنة) + a.wav
الناتج: cut.json (keep + removed) + cleancut.json (تقرير كل قصة وسببها)
الاستخدام: python3 14_cleancut.py <work> [--style tight|natural]"""
import sys, os, json, re, wave, difflib
import numpy as np

w = sys.argv[1]; style = sys.argv[sys.argv.index("--style") + 1] if "--style" in sys.argv else "tight"
J = lambda f, d=None: json.load(open(os.path.join(w, f), encoding="utf-8")) if os.path.exists(os.path.join(w, f)) else d
RA = J("realign.json", {}) or {}
R = [list(x[:3]) for x in (RA.get("words") or J("words.json"))]   # التفريغ الدقيق (17_realign)
F = J("words_full.json") or []
probs = {round(x[0], 3): x[3] for x in RA.get("words", [])}

wf = wave.open(os.path.join(w, "a.wav")); sr = wf.getframerate()
a = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(float)
if wf.getnchannels() > 1: a = a.reshape(-1, wf.getnchannels()).mean(1)
hop = sr // 100; n = len(a) // hop
db = np.array([20 * np.log10(np.sqrt((a[i*hop:(i+1)*hop] ** 2).mean()) + 1) - 90 for i in range(n)])
TH = RA.get("th") or max(np.percentile(db, 8) + 0.45 * (np.percentile(db, 75) - np.percentile(db, 8)), np.percentile(db, 75) - 22)
V = db > TH
dur = n / 100

def norm(t):
    t = re.sub(r"[ً-ْـ.,،؟?!\"]", "", t)
    return t.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ة", "ه").replace("ى", "ي").strip()
def core(t):                                   # بدون و/ف/ال بالبداية — للمقارنة
    t = norm(t)
    for p in ("وال", "فال", "و", "ف"):
        if t.startswith(p) and len(t) - len(p) >= 2: return t[len(p):]
    return t
FILL = re.compile(r"^(ا{2,}|ا*م{2,}|ء{2,}|ه*م{2,}|ا+ه{1,}|اه|امم+|ااه|مم+|ههه?)$")
EMPH = {"جدا", "كثير", "مره", "والله", "ابدا", "مرره", "كذا", "كده", "لا", "بس", "يا"}

# ── 1) العمود الفقري = التفريغ الكامل (نصه أثبت) بتوقيت التفريغ الدقيق؛ الزيادات بالدقيق = دليل تردد/تكرار
RW = R
if not F: F = [list(x) for x in RW]
nF = [norm(x[2]) for x in F]; nR = [norm(x[2]) for x in RW]
sm = difflib.SequenceMatcher(a=nF, b=nR, autojunk=False)
match = {}
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == "equal":
        for i, j in zip(range(i1, i2), range(j1, j2)): match[i] = j
    elif tag == "replace":                                    # نفس الكلمة بإملاء مختلف (UDC/الوجسي) — طابق بالترتيب لو العدد متساوي
        if i2 - i1 == j2 - j1:
            for i, j in zip(range(i1, i2), range(j1, j2)): match[i] = j
mi = sorted(match)
B = []
for i, x in enumerate(F):
    if i in match: s_, e_ = RW[match[i]][0], RW[match[i]][1]
    else:
        near = [k for k in mi if abs(k - i) <= 4]
        off = float(np.median([RW[match[k]][0] - F[k][0] for k in near])) if near else 0.0
        s_, e_ = F[i][0] + off, max(F[i][1] + off, F[i][0] + off + 0.12)
    B.append([round(s_, 3), round(e_, 3), x[2], "b"])
for i in range(1, len(B)):                                    # ترتيب زمني بدون تداخل
    if B[i][0] < B[i-1][0] + 0.03: B[i][0] = round(B[i-1][0] + 0.03, 3)
used = set(match.values())
extra = [j for j in range(len(RW)) if j not in used]
# كتل الزيادات المتتالية
blocks, cur = [], []
for j in extra:
    if cur and j == cur[-1] + 1: cur.append(j)
    else:
        if cur: blocks.append(cur)
        cur = [j]
if cur: blocks.append(cur)
cuts = []                                       # [s, e, سبب, كلمات]
for blk in blocks:
    toks = [RW[j] for j in blk]; cs_ = [core(t[2]) for t in toks]; s_, e_ = toks[0][0], toks[-1][1]
    nxt = [x for x in B if x[0] >= s_ - 0.05][:len(blk) + 1]
    prv = [x for x in B if x[1] <= e_ + 0.05][-len(blk):]
    why = None
    if all(FILL.match(norm(t[2])) for t in toks): why = "تردد"
    elif cs_ == [core(x[2]) for x in nxt[:len(cs_)]] or cs_ == [core(x[2]) for x in prv[-len(cs_):]]:
        why = f"تكرار بالغلط ({len(cs_)} كلمة)"
    elif len(cs_) == 1 and 1 <= len(cs_[0]) <= 3 and nxt and core(nxt[0][2]).startswith(cs_[0]) and len(core(nxt[0][2])) > len(cs_[0]):
        why = "كلمة مقطوعة"
    elif len(cs_) <= 3 and nxt and cs_ == [core(x[2]) for x in nxt[:len(cs_)]][:len(cs_)]:
        why = "بداية معادة"
    if why and e_ - s_ >= 0.06 and core(toks[0][2]) not in EMPH:
        # لا تقص لو الزيادة متداخلة مع كلمة من العمود الفقري (يعني هي نفس الكلمة بس انكتبت مرتين)
        if not any(x[0] < e_ - 0.05 and x[1] > s_ + 0.05 for x in B):
            cuts.append([s_ - 0.02, e_ + 0.01, why, " ".join(t[2] for t in toks)])
R = B
N = [norm(x[2]) for x in R]; C = [core(x[2]) for x in R]

def gap_before(k):
    if k == 0: return 0
    i0, i1 = int(R[k-1][1] * 100), int(R[k][0] * 100)
    if i1 <= i0: return 0
    run = best = 0
    for i in range(i0, i1):
        run = run + 1 if not V[i] else 0; best = max(best, run)
    return best / 100

def cut_words(k0, k1, why):
    s = R[k0][0] - 0.03; e = R[k1][0] - 0.02 if k1 < len(R) else R[k1-1][1] + 0.03
    if e - s < 0.06: return
    cuts.append([s, e, why, " ".join(x[2] for x in R[k0:k1])])

k = 0; dropped = set()
while k < len(R):
    t = N[k]
    if FILL.match(t) or FILL.match(core(R[k][2])):
        cut_words(k, k + 1, "تردد"); dropped.add(k); k += 1; continue
    hit = False
    for m in (3, 2, 1):                                      # تكرار ورا بعض بالعمود الفقري
        if k + 2 * m <= len(R) and C[k:k + m] == C[k + m:k + 2 * m]:
            reps = 2
            while k + (reps + 1) * m <= len(R) and C[k + reps * m:k + (reps + 1) * m] == C[k:k + m]: reps += 1
            if reps >= 3 or (m == 1 and C[k] in EMPH) or (m == 1 and C[k] in {"يو", "جي", "سي", "اليو"}): break
            cut_words(k, k + m, f"تكرار بالغلط ({m} كلمة)"); dropped.update(range(k, k + m)); k += m; hit = True; break
    if hit: continue
    if k + 1 < len(R) and len(C[k]) >= 3 and len(C[k + 1]) >= 3 and C[k] != C[k + 1] and C[k] not in EMPH:
        p_, q_ = C[k], C[k + 1]
        if (q_.startswith(p_) or p_.startswith(q_)) and abs(len(p_) - len(q_)) <= 2:
            cut_words(k, k + 1, f"تصحيح «{R[k][2]}» ← «{R[k+1][2]}»"); dropped.add(k); k += 1; continue
    k += 1

# صوت بلا كلمة (همهمة/«آآ» ما انكتب) — بس لو ولا تفريغ (كامل أو دقيق) حط فيه كلمة
for k in range(1, len(R)):
    s, e = R[k-1][1], R[k][0]
    if e - s < 0.3: continue
    if any(x[0] < e - 0.06 and x[1] > s + 0.06 for x in RW): continue
    i0, i1 = int(s * 100) + 3, int(e * 100) - 3
    seg = V[i0:i1]
    if seg.size and seg.mean() > 0.6 and (i1 - i0) / 100 <= 1.2:
        cuts.append([s + 0.03, e - 0.03, "صوت تردد بلا كلمة", ""])

# ── تحقق صوتي: مناطق مشبوهة (ذيل كلمة طويل بشكل غير طبيعي · صوت ثابت الطيف · صوت بين كلمتين) تنفرّغ لحالها
#    ما طلع منها كلام = همهمة/«آآ» ← تنقص. طلع كلام = تبقى. (يعوّض إن التفريغ يحذف التردد)
import subprocess
EV = {}
for ln in open(os.path.expanduser("~/.konhub-editor-ai/env"), encoding="utf-8"):
    m_ = re.match(r'export (\w+)="?([^"]*)"?', ln.strip())
    if m_: EV[m_.group(1)] = m_.group(2)
TMP = os.path.join(w, ".cc"); os.makedirs(TMP, exist_ok=True)
HALL = re.compile(r"اشترك|ترجم|موسيق|شكرا|المشاهد|نانسي|\[|\(")
HC = os.path.join(TMP, "heard.json"); HCACHE = json.load(open(HC, encoding="utf-8")) if os.path.exists(HC) else {}
def heard(s, e):
    key = f"{s:.2f}-{e:.2f}"
    if key in HCACHE: return HCACHE[key]
    f = os.path.join(TMP, "c.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{s}", "-t", f"{e - s}", "-i", os.path.join(w, "a.wav"), "-af", "highpass=f=80,apad=pad_dur=0.6,adelay=600|600",
                    "-ar", "16000", "-ac", "1", "-y", f], check=True)
    o = subprocess.run([EV["WHISPER_BIN"], "-m", EV["WHISPER_MODEL"], "-l", "ar", "-nt", "-f", f, "-t", str(os.cpu_count() or 2)], capture_output=True, text=True).stdout
    HCACHE[key] = " ".join(o.split()); json.dump(HCACHE, open(HC, "w", encoding="utf-8"), ensure_ascii=False)
    return HCACHE[key]
def is_noword(txt):
    t = re.sub(r"[^\u0621-\u064A ]", "", txt).strip()
    if not t or HALL.search(txt): return True
    return all(FILL.match(norm(x)) or core(x) in ("ا", "اه", "ام", "اا", "م", "ه", "هم") for x in t.split())
cand = []
for x in R:
    d = x[1] - x[0]; ex = 0.075 * len(x[2]) + 0.15
    if d > ex + 0.3:
        i0, i1 = int((x[0] + ex) * 100), int(x[1] * 100)
        vv = [i for i in range(i0, min(i1, n)) if V[i]]
        if len(vv) >= 25: cand.append((vv[0] / 100, (vv[-1] + 1) / 100, f"ذيل «{x[2]}»", x))
Sx = []
try:
    hopw = sr // 25; wnd = np.hanning(hopw); spec = []
    for i in range(n):
        seg_ = a[i * hop:i * hop + hopw]
        if len(seg_) < hopw: seg_ = np.pad(seg_, (0, hopw - len(seg_)))
        spec.append(np.log(np.abs(np.fft.rfft(seg_ * wnd))[:int(hopw * 4000 / sr)] + 1))
    S_ = np.array(spec); S_ -= S_.mean(1, keepdims=True)
    fl = np.convolve(np.r_[0, np.sqrt(((S_[1:] - S_[:-1]) ** 2).mean(1))], np.ones(5) / 5, "same")
    vv = db > TH + 8; thr = np.percentile(fl[vv], 18); st = (fl < thr) & vv; i = 0
    while i < n:
        if st[i]:
            j = i
            while j < n and st[j]: j += 1
            if j - i >= 20: cand.append((i / 100, j / 100, "صوت ثابت", None))
            i = j
        else: i += 1
except Exception: pass
cand.sort()
merged = []
for c_ in cand:
    if merged and c_[0] <= merged[-1][1]: merged[-1] = (merged[-1][0], max(merged[-1][1], c_[1]), merged[-1][2] + " + " + c_[2], merged[-1][3] or c_[3])
    else: merged.append(c_)
CORE = [(x[0], x[0] + 0.075 * len(x[2]) + 0.15) for x in R]      # جسم كل كلمة — ممنوع القص فيه
for s_, e_, why, wd in merged:
    if any(c[0] <= s_ and c[1] >= e_ for c in cuts): continue
    for c0, c1 in CORE:                                          # قصّ المرشّح عن أجسام الكلمات
        if c0 < e_ and c1 > s_:
            if c1 - s_ < e_ - c0: s_ = max(s_, c1)
            else: e_ = min(e_, c0)
    if e_ - s_ < 0.2: continue
    txt = heard(s_, e_)
    ok = is_noword(txt)
    if ok and wd is not None:                     # الذيل: لازم الكلمة نفسها تكون كاملة قبله، وإلا الذيل جزء منها (مدّ)
        head = heard(wd[0], s_); hc = core(head.split()[-1]) if head.split() else ""
        sim = difflib.SequenceMatcher(a=hc, b=core(wd[2])).ratio()
        if sim < 0.75: ok = False; txt += f" | الكلمة قبله «{head}» ناقصة"
    print(f"  🔎 {s_:6.2f}–{e_:6.2f} {why}: «{txt}» → {'قص' if ok else 'كلام — يبقى'}", flush=True)
    if ok: cuts.append([s_ + 0.04, e_ - 0.02, "همهمة/تردد (تحقق صوتي)", why])

# السكتات
pre, post = (0.06, 0.05) if style == "tight" else (0.12, 0.08)
SENT = re.compile(r"[.؟?!،]$")
kept_idx = [i for i in range(len(R)) if i not in dropped]
for a_, b_ in zip(kept_idx, kept_idx[1:]):
    s, e = R[a_][1], R[b_][0]
    i0, i1 = int(s * 100), int(e * 100)
    if i1 - i0 < 10: continue
    # أطول سكون بين الكلمتين
    run, bi, best = 0, i0, (0, i0)
    for i in range(i0, min(i1, len(V))):
        if not V[i]: run += 1
        else: run = 0
        if run > best[0]: best = (run, i - run + 1)
    L = best[0] / 100
    if L < 0.14: continue
    p_, q_ = (pre + 0.03, post + 0.01) if SENT.search(R[a_][2]) or L > 0.4 else (pre, post)
    cs, ce = best[1] / 100 + p_, best[1] / 100 + L - q_
    if ce - cs >= 0.05: cuts.append([cs, ce, "سكتة", f"{L:.2f}ث"])

# بداية ونهاية
first = R[0][0] if R else 0; last = R[-1][1] if R else dur
cuts.append([0, max(0, first - 0.12), "بداية", ""]); cuts.append([min(dur, last + 0.35), dur, "نهاية", ""])

# تنعيم: حدود القصة على أهدى نقطة قريبة (±50ms)، ودمج المتداخل
def snap(t, r=5):
    i = int(t * 100); lo, hi = max(0, i - r), min(n - 1, i + r)
    if hi <= lo: return t
    j = lo + int(np.argmin(db[lo:hi + 1])); return j / 100
cs = []
for s, e, why, txt in sorted(cuts):
    if e - s < 0.05: continue
    s2, e2 = (snap(s), snap(e)) if why not in ("بداية", "نهاية") else (s, e)
    if e2 - s2 < 0.04: continue
    if cs and s2 <= cs[-1][1] + 0.04: cs[-1][1] = max(cs[-1][1], e2); cs[-1][2] += " + " + why; cs[-1][3] = (cs[-1][3] + " " + txt).strip()
    else: cs.append([s2, e2, why, txt])
keep, t0 = [], 0.0
for s, e, _, _ in cs:
    if s > t0 + 0.04: keep.append([round(t0, 3), round(s, 3)])
    t0 = max(t0, e)
if t0 < dur - 0.04: keep.append([round(t0, 3), round(dur, 3)])
c = J("cut.json", {}) or {}
c["keep"] = keep; c["total"] = round(sum(e - s for s, e in keep), 3); c["src_dur"] = dur
c["removed"] = [[round(s, 3), round(e, 3)] for s, e, why, _ in cs if why not in ("سكتة",)]
json.dump(c, open(os.path.join(w, "cut.json"), "w"), indent=1)
json.dump([{"s": round(s, 2), "e": round(e, 2), "why": why, "text": txt} for s, e, why, txt in cs], open(os.path.join(w, "cleancut.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
# words.json بالكلمات المدموجة (عشان الكابشن يشوف الكلمات الراجعة)
json.dump([[x[0], x[1], x[2]] for x in R], open(os.path.join(w, "words.json"), "w", encoding="utf-8"), ensure_ascii=False)
from collections import Counter
cnt = Counter(why.split(" (")[0].split(" «")[0] for _, _, why, _ in cs for why in why.split(" + "))
print(f"✅ قص نظيف ({style}): {dur:.1f} ← {c['total']:.1f} ث · {len(keep)} مقطع · " + " · ".join(f"{k} {v}" for k, v in cnt.most_common()))
for s, e, why, txt in cs:
    if why not in ("سكتة", "بداية", "نهاية"): print(f"  ✂ {s:6.2f}–{e:6.2f}  {why}: {txt}")
