# -*- coding: utf-8 -*-
"""16_analyze.py — عين المخرج وأذنه (Hoss V5)
   python3 16_analyze.py <work>                 ← بعد init (يقرا probe.json و a.wav). بعد التفريغ عيده: يضيف المحتوى والنبرة.
   python3 16_analyze.py <work> --video <ملف>  ← بدون init (فيديو أي مقاس)
   يقيس كل شي ينقاس، ويترك للمخرج الحكم:
     الشكل (المقاس · المنصات · المساحات الآمنة · الدقة · HDR · هل هو ممنتج أصلاً)
     الناس (كم شخص · حجم الوجه · التأطير · مكانه · فراغ فوق الراس · تسجيل شاشة/شاشة مقسومة)
     الكاميرا (ثابتة/بيده · اهتزاز) · الخلفية (مزحومة/نظيفة · عمق/بوكيه · ألوانها)
     الإضاءة (سطوع · تباين · احتراق/ظلام · إضاءة خلفية · دفا/برودة · تشبّع)
     الصوت (العلو · الذروة · الضوضاء · وضوح الكلام · قصّ/تشبّع · صدى الغرفة · موسيقى/ضجيج تحت الكلام · نوع المايك غالباً)
     الكلام والنبرة (سرعة · وقفات · تنوّع العلو والطبقة: هادي/حماسي/رسمي/عالي) · المحتوى (أرقام · خطوات · مقارنة · دعوة لإجراء · ضحك · مؤشرات النوع)
     الهوية (شعار ثابت بزاوية؟ ألوان مسيطرة)
   يكتب: analysis.json · analysis.jpg (ورقة لقطات + شريط الألوان) · brief_draft.md (مسودة للمخرج يكمّلها)
"""
import sys, os, json, glob, math, re, subprocess
import numpy as np, cv2

W = os.path.abspath(sys.argv[1]); ENGINE = os.path.dirname(os.path.abspath(__file__))
J = lambda f, d=None: json.load(open(os.path.join(W, f), encoding="utf-8")) if os.path.exists(os.path.join(W, f)) else d
os.makedirs(W, exist_ok=True)
probe = J("probe.json", {}) or {}
video = sys.argv[sys.argv.index("--video") + 1] if "--video" in sys.argv else probe.get("video")
if not video or not os.path.exists(video): sys.exit("❌ حدّد الفيديو: --video <ملف> (أو شغّل init أول)")
run = lambda c: subprocess.run(c, capture_output=True, text=True)
pj = json.loads(run(["ffprobe", "-v", "error", "-show_entries", "format=duration,bit_rate:stream=codec_type,codec_name,width,height,r_frame_rate,color_transfer,sample_rate,channels",
                     "-of", "json", video]).stdout or "{}")
vs = next((s for s in pj.get("streams", []) if s.get("codec_type") == "video"), {}); aus = next((s for s in pj.get("streams", []) if s.get("codec_type") == "audio"), None)
dur = float(pj.get("format", {}).get("duration", 0) or 0); w0, h0 = int(vs.get("width", 0)), int(vs.get("height", 0))
try: fps = eval(vs.get("r_frame_rate", "30/1"))
except Exception: fps = 30.0
# ── التدوير (فيديو الجوال أحياناً مخزّن بالعرض ومعلّم بدوران) ──
rot = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream_side_data=rotation", "-of", "csv=p=0", video]).stdout.strip()
import re as _re
if any(abs(int(x)) in (90, 270) for x in _re.findall(r"-?\d+", rot)): w0, h0 = h0, w0   # ffprobe يطلّع ",90" أحياناً
ar = w0 / max(1, h0)
def aspect(a):
    for name, v in (("9:16", 9/16), ("4:5", 4/5), ("1:1", 1.0), ("16:9", 16/9), ("4:3", 4/3), ("21:9", 21/9)):
        if abs(a - v) / v < 0.04: return name
    return f"{a:.2f}:1"
A = aspect(ar)

# ── 1) الصورة: 48 فريم موزّعة (+ كشف القطعات) ──
N = 48; ts = [dur * (i + 0.5) / N for i in range(N)]
def grab(t, wmax=480):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1", "-vf", f"scale='min({wmax},iw)':-2", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    return cv2.imdecode(np.frombuffer(r, np.uint8), cv2.IMREAD_COLOR) if r else None
frames = [f for f in (grab(t) for t in ts) if f is not None]
if not frames: sys.exit("❌ ما قدرت أقرا فريمات من الفيديو")
fh, fw = frames[0].shape[:2]
fd = cv2.FaceDetectorYN.create(os.path.join(ENGINE, "models", "yunet.onnx"), "", (fw, fh), 0.6, 0.3, 50)
faces, nfaces, lum, con, clipH, clipL, sat, warm, busy, bokeh, backlit, faceL = [], [], [], [], [], [], [], [], [], [], [], []
for im in frames:
    fd.setInputSize((im.shape[1], im.shape[0])); _, d = fd.detect(im); d = [] if d is None else [r for r in d if r[-1] > 0.6]
    nfaces.append(len(d)); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    lum.append(float(g.mean())); con.append(float(g.std())); clipH.append(float((g > 250).mean())); clipL.append(float((g < 6).mean()))
    sat.append(float(hsv[:, :, 1].mean())); b, gg, r = [float(im[:, :, c].mean()) for c in range(3)]; warm.append((r - b) / max(1, (r + b) / 2))
    m = np.ones_like(g, bool); fbox = None
    if d:
        x, y, ww, hh = [int(v) for v in max(d, key=lambda r: r[2] * r[3])[:4]]; fbox = (x, y, ww, hh)
        faces.append(((x + ww / 2) / fw, (y + hh / 2) / fh, ww / fw, y / fh))
        m[max(0, y - hh // 2):min(fh, y + hh * 5), max(0, x - ww):min(fw, x + ww * 2)] = False
        fl = float(g[max(0, y):y + hh, max(0, x):x + ww].mean()); faceL.append(fl); backlit.append(float(g[m].mean()) - fl if m.any() else 0)
    e = cv2.Canny(g, 60, 160); busy.append(float(e[m].mean() / 255) if m.any() else 0)
    lap = cv2.Laplacian(g, cv2.CV_64F)
    if fbox: x, y, ww, hh = fbox; inner = lap[max(0, y):y + hh, max(0, x):x + ww].var(); outer = lap[m].var() if m.any() else inner; bokeh.append(float(outer / max(inner, 1e-6)))
# حركة الكاميرا بين فريمات متتالية قريبة (3 أزواج بفارق 1/15ث)
shake = []
for t in (dur * 0.25, dur * 0.5, dur * 0.75):
    a, b = grab(t, 320), grab(t + 1 / 15, 320)
    if a is not None and b is not None:
        (dx, dy), _ = cv2.phaseCorrelate(np.float32(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY)), np.float32(cv2.cvtColor(b, cv2.COLOR_BGR2GRAY))); shake.append(math.hypot(dx, dy))
# قطعات المشهد (هل الفيديو ممنتج أصلاً / متعدد اللقطات)
sc = run(["ffmpeg", "-hide_banner", "-i", video, "-vf", "scale=320:-2,select='gt(scene,0.35)',showinfo", "-an", "-f", "null", "-"]).stderr
cuts = len(re.findall(r"pts_time:", sc))
# شعار/علامة مائية ثابتة بزاوية: زاوية تتغيّر أقل بكثير من باقي الكادر وفيها حواف
stack = np.stack([cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32) for f in frames[:24]])
sd = stack.std(0); q = (fh // 6, fw // 4); logo = None
for name, (yy, xx) in {"أعلى يمين": (0, fw - q[1]), "أعلى يسار": (0, 0), "أسفل يمين": (fh - q[0], fw - q[1]), "أسفل يسار": (fh - q[0], 0)}.items():
    reg = sd[yy:yy + q[0], xx:xx + q[1]]; edg = cv2.Canny(stack[0][yy:yy + q[0], xx:xx + q[1]].astype(np.uint8), 60, 160).mean() / 255
    if reg.mean() < sd.mean() * 0.25 and edg > 0.03 and sd.mean() > 6: logo = name
# تسجيل شاشة / شاشة مقسومة: نص كادر بلا وجه وفيه حواف كثيفة ثابتة
split = False
if faces:
    fy = np.median([f[1] for f in faces]); half = (0, fh // 2) if fy > 0.5 else (fh // 2, fh)
    sh_ = stack[:, half[0]:half[1]]; ed = np.mean([cv2.Canny(s.astype(np.uint8), 60, 160).mean() / 255 for s in sh_[:8]])
    split = bool(ed > 0.06 and sh_.std(0).mean() < sd.mean() * 1.2 and ar < 1)
# ألوان مسيطرة
P = np.concatenate([cv2.resize(f, (32, 32 * fh // fw)).reshape(-1, 3) for f in frames]).astype(np.float32)
_, lab, cen = cv2.kmeans(P, 6, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0), 3, cv2.KMEANS_PP_CENTERS)
order = np.argsort(-np.bincount(lab.ravel(), minlength=6)); pal = ["#%02X%02X%02X" % tuple(int(v) for v in cen[i][::-1]) for i in order]

# ── 2) الصوت ──
AU = {}
if aus:
    wav = os.path.join(W, "a.wav")
    if not os.path.exists(wav): run(["ffmpeg", "-v", "error", "-i", video, "-vn", "-ac", "1", "-ar", "16000", "-y", wav])
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout, np.int16).astype(np.float32) / 32768
    if len(x) > 16000:
        hop = 160; n = len(x) // hop; fr = x[:n * hop].reshape(n, hop); env = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
        nf, sp = float(np.percentile(env, 10)), float(np.percentile(env, 90)); thr = nf + 0.45 * (sp - nf); voiced = env > thr
        # صدى الغرفة: كم يبقى صوت بعد نهاية الكلام (30–150ms) نسبة للكلام
        tails = []
        for i in np.where(voiced[:-1] & ~voiced[1:])[0]:
            seg = env[i + 3:i + 15]
            if len(seg) == 12 and voiced[max(0, i - 20):i].all(): tails.append(float(np.median(seg) - nf))
        tail = float(np.median(tails)) if tails else 0.0
        # ضجيج/موسيقى تحت الكلام: تنوّع الطاقة بالوقفات (موسيقى = مستمرة ومو ثابتة)
        pauses = env[~voiced]; bedvar = float(np.std(pauses)) if len(pauses) > 50 else 0
        clipped = float((np.abs(x) > 0.985).mean())
        ln = run(["ffmpeg", "-hide_banner", "-i", video, "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
        I = re.findall(r"I:\s+(-?[\d.]+) LUFS", ln); TP = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", ln)
        # النبرة: تنوّع العلو بين المقاطع الصوتية + الطبقة (autocorrelation على 40ms)
        vr = env[voiced]; loud_var = float(np.std(vr)) if len(vr) else 0
        pitches = []
        for i in np.where(voiced)[0][::25][:400]:
            s0 = x[i * hop:i * hop + 640]
            if len(s0) < 640: continue
            s0 = s0 - s0.mean(); ac = np.correlate(s0, s0, "full")[639:]; lo, hi = 16000 // 400, 16000 // 70
            k = lo + int(np.argmax(ac[lo:hi]));
            if ac[k] > 0.3 * ac[0]: pitches.append(16000 / k)
        pv = float(np.std(np.log2(pitches)) * 12) if len(pitches) > 20 else None   # بالأنصاف الصوتية
        speech_ratio = float(voiced.mean())
        AU = {"lufs": float(I[-1]) if I else None, "true_peak": float(TP[-1]) if TP else None, "noise_floor_db": round(nf, 1), "speech_db": round(sp, 1),
              "snr_db": round(sp - nf, 1), "clipping_pct": round(clipped * 100, 3), "room_tail_db": round(tail, 1), "bed_variation_db": round(bedvar, 1),
              "loudness_variation_db": round(loud_var, 1), "pitch_variation_semitones": round(pv, 1) if pv else None, "speech_share": round(speech_ratio, 2),
              "pitch_median_hz": round(float(np.median(pitches))) if pitches else None}
        mic = "خارجي ممتاز غالباً (مايك ملابس/قدّامه)" if nf <= -54 and sp - nf >= 33 else ("جوال/مايك بعيد غالباً" if sp - nf < 28 else "متوسط")
        AU["mic_guess"] = mic

# ── 3) الكلام والمحتوى (لو فيه تفريغ) ──
words = []
c = J("caps.json"); ws = J("words.json")
if c: words = [x["t"] for cd in c.get("cards", []) for x in cd.get("w", [])]
elif ws: words = [w_[2] for w_ in ws]
norm = lambda t: re.sub(r"[ًٌٍَُِّْـ]", "", t).replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ة", "ه").replace("ى", "ي").strip("،.؟!:\"'")
NW = [norm(t) for t in words]; text = " ".join(NW)
LEX = {
 "بيزنس/أعمال": "شركه شركات مشروع مشاريع عميل عملاء مبيعات ارباح ربح ايرادات سوق استثمار تمويل راس مال فريق موظف ادارة مدير استراتيجيه نمو منافس براند علامه تجاريه",
 "مالية/استثمار": "اسهم سهم محفظه عائد فايده قرض تداول بتكوين عمله سيوله دخل ميزانيه ادخار",
 "تقنية/أدوات": "تطبيق موقع ذكاء اصطناعي برنامج ادوات اداه كود برمجه جوال ايفون اندرويد بوت",
 "تعليم/شرح": "طريقه خطوه خطوات كيف ليش السبب يعني نصيحه نصايح تعلم اتعلم درس",
 "أخبار": "اعلنت اعلن خبر اخبار رسميا قرار الحكومه وزاره اليوم امس عاجل تقرير",
 "إعلان/بيع": "عرض خصم اطلب احجز سجل الرابط كود اشتر اشتري سعر ريال توصيل متوفر جديد مجانا",
 "شخصي/قصة": "انا صار معي قصتي تجربتي كنت حسيت اول مره يوم",
 "كوميدي": "هههه ههه ضحك نكته تخيل",
 "مطاعم/أكل": "مطعم اكل طبخ قهوه كافيه طعم وجبه",
 "عقار": "شقه فيلا ارض عقار ايجار تمليك متر",
 "صحة/لياقة": "صحه رياضه نادي تمارين وزن دايت نوم",
}
genre = {k: sum(text.count(w_) for w_ in v.split()) for k, v in LEX.items()} if words else {}
numw = set("واحد اثنين ثلاث ثلاثه اربع خمس ست سبع ثمان تسع عشر عشره ميه مية الف مليون نص ربع ضعف نسبه بالميه".split())
nums = [t for t, n in zip(words, NW) if any(ch.isdigit() for ch in t) or n in numw]
steps = [t for t, n in zip(words, NW) if n in {"اول", "ثاني", "ثالث", "رابع", "خطوه", "خطوات", "اولا", "ثانيا", "اخيرا"}]
cmp_ = [t for t, n in zip(words, NW) if n in {"فرق", "مقارنه", "احسن", "افضل", "اكثر", "اقل", "قبل", "بعد", "بدل", "مقابل"}]
cta = [t for t, n in zip(words, NW) if n in {"اطلب", "احجز", "سجل", "الرابط", "تابع", "تابعني", "اشترك", "علق", "شارك", "كود", "خصم"}]
qs = sum(1 for t in words if "؟" in t)
CO = {"words": len(words), "wpm": round(len(words) / max(dur / 60, 1e-6)) if words else None,
      "genre_signals": dict(sorted(genre.items(), key=lambda kv: -kv[1])[:5]) if genre else {}, "numbers": nums[:25], "steps": steps[:12],
      "comparisons": cmp_[:12], "cta": cta[:10], "questions": qs}

# ── 4) التجميع + تلميحات المخرج ──
F = np.array(faces) if faces else np.zeros((0, 4))
R = {
 "format": {"w": w0, "h": h0, "aspect": A, "fps": round(fps, 2), "duration": round(dur, 1), "hdr": probe.get("hdr", vs.get("color_transfer") in ("smpte2084", "arib-std-b67")),
            "resolution": "4K" if max(w0, h0) >= 3000 else ("1080p" if max(w0, h0) >= 1900 else ("720p" if max(w0, h0) >= 1200 else "منخفضة")),
            "already_edited_cuts": cuts, "cuts_per_min": round(cuts / max(dur / 60, 1e-6), 1)},
 "people": {"max_faces": int(max(nfaces)), "face_seen": round(float(np.mean([n > 0 for n in nfaces])), 2), "multi_person_share": round(float(np.mean([n > 1 for n in nfaces])), 2),
            "face_size": round(float(np.median(F[:, 2])), 2) if len(F) else None, "face_x": round(float(np.median(F[:, 0])), 2) if len(F) else None,
            "face_y": round(float(np.median(F[:, 1])), 2) if len(F) else None, "headroom": round(float(np.median(F[:, 3])), 2) if len(F) else None,
            "framing": (None if not len(F) else ("قريب جداً" if np.median(F[:, 2]) > 0.45 else "قريب" if np.median(F[:, 2]) > 0.3 else "متوسط" if np.median(F[:, 2]) > 0.16 else "بعيد")),
            "screen_split": split},
 "camera": {"movement_px": round(float(np.median(shake)), 2) if shake else None, "type": ("ثابتة" if (np.median(shake) if shake else 0) < 1.2 else "بيده/تتحرك")},
 "background": {"busy": round(float(np.median(busy)), 3), "level": ("مزحومة" if np.median(busy) > 0.06 else "متوسطة" if np.median(busy) > 0.03 else "نظيفة"),
                "depth_blur": (None if not bokeh else ("خلفية مغبّشة (عمق)" if np.median(bokeh) < 0.35 else "حادة")), "palette": pal},
 "light": {"brightness": round(float(np.median(lum)), 1), "contrast": round(float(np.median(con)), 1), "blown_pct": round(float(np.median(clipH)) * 100, 2),
           "crushed_pct": round(float(np.median(clipL)) * 100, 2), "backlit": bool(backlit and np.median(backlit) > 25), "face_brightness": round(float(np.median(faceL)), 1) if faceL else None,
           "temperature": ("دافية" if np.median(warm) > 0.12 else "باردة" if np.median(warm) < -0.08 else "محايدة"), "saturation": round(float(np.median(sat)), 1)},
 "audio": AU, "content": CO, "identity": {"corner_logo": logo, "dominant_colors": pal[:4]},
}
H = []   # ملاحظات تقنية مستنتجة (المخرج يحكم)
p_ = R["people"]; L = R["light"]; B = R["background"]
if A in ("16:9", "4:3", "21:9"): H.append("الفيديو بالعرض ← قرّر المخرج: يطلع بالعرض (يوتيوب) أو يتقصّ بالطول (ريلات) — formats.md")
if R["format"]["cuts_per_min"] > 6: H.append(f"الفيديو فيه {cuts} قطعة جاهزة ← ممنتج أو متعدد الكاميرات؛ احترم القطعات (بودكاست؟ إعلان مصوّر؟)")
if p_["max_faces"] >= 2 and p_["multi_person_share"] > 0.2: H.append("شخصين أو أكثر بنفس الكادر ← مقابلة/بودكاست — مسار playbooks/podcast.md")
if p_["face_seen"] < 0.3: H.append("الوجه نادر ← مو كلام للكاميرا: مونتاج لقطات (playbooks/montage.md) أو موشن/شاشة")
if p_["screen_split"]: H.append("يبدو شاشة مقسومة (تسجيل شاشة + وجه) ← قواعد split-screen.md")
if R["camera"]["type"] != "ثابتة": H.append("الكاميرا تتحرك ← قصّ الشخص من الخلفية والقص الثابت أخطر؛ الزوم القوي يزيد الرجّة")
if B["level"] == "مزحومة": H.append("الخلفية مزحومة ← نص فوقها يضيع؛ الكابشن بخلفية ملوّنة، و full/cutout يريّح العين")
elif B["level"] == "نظيفة": H.append("الخلفية نظيفة ← الكلمة ورا الراس (behind) والمؤثرات حول الوجه تطلع حلوة")
if L["blown_pct"] > 2: H.append(f"احتراق بالإضاءة ({L['blown_pct']}٪) ← لا ترفع السطوع، والنص الأبيض فوق المناطق المحروقة يختفي")
if L["backlit"]: H.append("إضاءة خلفية أقوى من الوجه ← الوجه غامق: حاجة ماسة محتملة — reel.py grade <work> يقترح (قبل/بعد)")
if p_["framing"] in ("قريب جداً",): H.append("التأطير قريب جداً ← الزوم ممنوع تقريباً، وأي كرت للشخص يحتاج قص الراس بحذر")
if p_["framing"] == "بعيد": H.append("التأطير بعيد ← الزوم له معنى، وقصّ الشخص من الخلفية يطلع صغير")
if p_["headroom"] is not None and p_["headroom"] < 0.08 and A == "9:16": H.append("الراس قريب من حافة الكادر العلوية ← الكابشن/الرسم فوق الراس ما له مكان؛ الكابشن تحت")
if AU:
    if AU.get("clipping_pct", 0) > 0.05: H.append(f"الصوت مقصوص (تشبّع {AU['clipping_pct']}٪) ← ما ينصلح؛ ليمتر ناعم وقل للعميل")
    if AU.get("room_tail_db", 0) > 18: H.append("صدى غرفة واضح ← تنظيف متوسط + EQ؛ إزالة الصدى الكاملة غير متاحة حالياً (DeepFilterNet مو مثبّت)")
    if AU.get("snr_db", 99) < 25: H.append("ضوضاء عالية تحت الكلام ← تنظيف podcast")
    if AU.get("bed_variation_db", 0) > 6 and AU.get("speech_share", 1) < 0.85: H.append("فيه موسيقى/أصوات مستمرة تحت الكلام ← ما تنفصل؛ لا تضيف موسيقى فوقها")
    if AU.get("lufs") is not None and AU["lufs"] < -24: H.append("الصوت واطي ← توحيد العلو للمنصة (−14 LUFS)")
if CO["wpm"]:
    if CO["wpm"] > 170: H.append(f"كلام سريع ({CO['wpm']} كلمة/د) ← رسم أقل وأوضح، وقصّ وقفات خفيف")
    elif CO["wpm"] < 110: H.append(f"كلام هادي ({CO['wpm']} كلمة/د) ← مساحة لحركة أنعم وإيقاع أهدى؛ لا تسرّعه بالقص")
if AU.get("pitch_variation_semitones") is not None:
    pvv = AU["pitch_variation_semitones"]; lv = AU.get("loudness_variation_db") or 0; wpm = (R.get("content") or {}).get("wpm") or 0
    energy = (pvv > 7) + (lv > 8.5) + (wpm > 165)                    # V5.4: عتبات أعلى — الكلام العادي يتنوّع 4–6 نصف صوت
    calm = (pvv < 6.5) + (lv < 7.5) + (0 < wpm < 140)
    H.append("النبرة " + ("حماسية" if energy >= 2 else "هادية/رسمية" if calm >= 2 else "طبيعية") + f" (تنوّع الطبقة {pvv} · العلو {lv} dB · {wpm or '—'} كلمة/د)")
    H.append("⭐ الشدة المقترحة: " + ("2 — مزج كامل" if energy >= 2 else "0 — هادي" if calm >= 2 else "1 — متوسط") + " ← تأكد بالسماع والنوع (COMPOSER.md §0) — الشك = الأقل")
if len(nums) >= 2: H.append(f"أرقام ({len(nums)}) ← مرشّحة لرقم إثبات/عدّاد — بس الأرقام اللي تحمل الوعد")
if len(steps) >= 2: H.append("خطوات/ترتيب ← قائمة تنبني أو خط زمن")
if len(cmp_) >= 2: H.append("مقارنة ← عمودين/قبل-بعد")
if cta: H.append("فيه دعوة لإجراء (" + "، ".join(cta[:4]) + ") ← إعلان/بيع: الختام يركّز على الإجراء")
if logo: H.append(f"فيه عنصر ثابت بالزاوية ({logo}) ← غالباً شعار/علامة مائية: لا تغطيه، وخذه بالحسبان للهوية")
R["hints"] = H
json.dump(R, open(os.path.join(W, "analysis.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ── ورقة اللقطات ──
idx = np.linspace(0, len(frames) - 1, 8).astype(int); th = 360; tiles = [cv2.resize(frames[i], (int(th * fw / fh), th)) for i in idx]
sheet = np.hstack(tiles); strip = np.zeros((40, sheet.shape[1], 3), np.uint8); sw = sheet.shape[1] // len(pal)
for i, hx in enumerate(pal): strip[:, i * sw:(i + 1) * sw] = [int(hx[5:7], 16), int(hx[3:5], 16), int(hx[1:3], 16)]
cv2.imwrite(os.path.join(W, "analysis.jpg"), np.vstack([sheet, strip]))

# ── مسودة الملخّص للمخرج ──
gs = ", ".join(f"{k} ({v})" for k, v in CO["genre_signals"].items() if v) or "— (فرّغ أول ثم عيد التحليل)"
md = f"""# الملخّص الإبداعي (مسودة آلية — كمّلها بعينك وأذنك وفهمك للمحتوى)
> القياسات من 16_analyze.py. اللي بين [ ] **قرارك أنت** — ارجع لـdirector/analysis.md.

## 1. الفيديو
- المقاس: **{A}** ({w0}×{h0}، {R['format']['resolution']}، {R['format']['fps']} فريم، {'HDR' if R['format']['hdr'] else 'SDR'}) · المدة {dur:.0f}ث · قطعات جاهزة: {cuts}
- المنصة والمقاس النهائي: [ ] (formats.md)
- النوع: [ ] — إشارات الكلام: {gs}
- الوعد (جملة وحدة يطلع فيها المشاهد): [ ]
- الجمهور والهدف (يعرف/يقتنع/يشتري/يتابع/يضحك): [ ]

## 2. الشخص والتصوير
- أشخاص: {p_['max_faces']} · الوجه ظاهر {int(p_['face_seen']*100)}٪ · التأطير {p_['framing']} (حجم الوجه {p_['face_size']}) · مكانه x{p_['face_x']} y{p_['face_y']} · فراغ فوق الراس {p_['headroom']}
- الكاميرا: {R['camera']['type']} · الخلفية: {B['level']}{(' · ' + B['depth_blur']) if B['depth_blur'] else ''} · ألوانها {' '.join(pal[:4])}
- الإضاءة: سطوع {L['brightness']} · تباين {L['contrast']} · احتراق {L['blown_pct']}٪ · ظلام {L['crushed_pct']}٪ · {L['temperature']}{' · إضاءة خلفية' if L['backlit'] else ''}
- الانطباع البصري (لبس، مكان، طاقة الحضور): [ ]

## 3. الصوت والنبرة
""" + (f"""- العلو {AU.get('lufs')} LUFS · ذروة {AU.get('true_peak')} · ضوضاء {AU.get('noise_floor_db')} dB · وضوح {AU.get('snr_db')} dB · تشبّع {AU.get('clipping_pct')}٪ · ذيل الغرفة {AU.get('room_tail_db')} dB
- المايك: {AU.get('mic_guess')} · السرعة {CO['wpm'] or '—'} كلمة/د · الطبقة {AU.get('pitch_median_hz')} Hz (تنوّع {AU.get('pitch_variation_semitones')})
- النبرة (سريعة/بطيئة · رسمية/عفوية · عالية/هادية · جادّة/مرحة): [ ]
- يحتاج الصوت: [ ] (audio.md)
""" if AU else "- ما فيه صوت\n") + f"""
## 4. ملاحظات القياس
""" + "\n".join("- " + h for h in H) + """

## 5. القرارات (كمّلها)
- **المسار:** [ ] (كلام للكاميرا · بودكاست · مونتاج · موشن بلا تصوير · شاشة مقسومة)
- **النهج واللغة البصرية:** [ ] (genres.md + tone.md)
- **الهوية:** [ ] عند العميل هوية؟ وإلا: تعليمات المستخدم، وإلا ألوان من الفيديو + Cairo (identity.md)
- **الموشن:** يحتاج؟ كم؟ أي أسلوب ومحرّك؟ [ ]
- **الكاميرا والزوم:** [ ] · **التخطيطات:** [ ] · **المؤثرات:** [ ] · **الأصوات:** [ ] · **موسيقى:** لا (إلا لو انطلبت)
- **الكابشن:** [ ] · **الكفر/الثمبنيل:** [ ] · **التصدير:** [ ]
"""
open(os.path.join(W, "brief_draft.md"), "w", encoding="utf-8").write(md)
print(md); print(f"→ شوف {os.path.join(W, 'analysis.jpg')} ثم اكتب brief.md (director/DIRECTOR.md)")
