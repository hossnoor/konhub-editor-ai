#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Konhub Editor AI V1.1 — أداة واحدة لكل مراحل الريل.  python3 reel.py <أمر> <work> [...]

  init <video> <work>        يجهّز مجلد الشغل: فحص (HDR؟)، الصوت، خطة قص السكتات، صفحة الرسم
  transcribe <work>          تفريغ بتوقيت الكلمة (whisper.cpp) + تقسيم جمل تلقائي → a.json · fixes.json
  regroup <work> 0-13 14-25  يعيد تقسيم الجمل بأرقام الكلمات (اطبعها بـ words) — الكلمات خارج المجموعات تنشال من الكابشن
  remove <work> 86.8 108.4   يشيل فترة من الأصل (ضيّع، أعاد، تلعثم)
  silence <work> 86 88       طاقة الصوت لاختيار نقطة القص على صمت
  fillers <work> [--apply all|1,3]  يلقى «آآ/امم» والتأتأة ويقصها مع السكتات
  words <work>               يطبع الكلمات مرقّمة بتوقيتها (للحذف الدقيق والتقسيم)
  captions <work>            يبني caps.json من fixes.json (محرّك ماجد)
  palette <work> [--pick N | --bg #hex --acc #hex]   يحلل ألوان الفيديو ويقترح/يكتب theme.json
  cut <work>                 يقص من الأصل بلا لمس الألوان (HDR يبقى HDR) + تنظيف صوت معتدل حسب الضوضاء + الفريمات
  zoomplan <work>            مسودة خطة زوم من الكلام (تراجعها وتعدّلها)
  zoom <work>                يطبّق zoom.json على الفريمات بعد فحص قواعد الزوم
  layout <work>              قص الكرت (من فوق وتحت) لكل نافذة موشن (reel.json ← motion)
  config <work>              reel.json → reel.js + ستايل الكابشن بالثيم
  preview <work> t1 t2 ...   لقطات + ورقة sheet.jpg
  check <work>               فحص الرأس تحت الموشن + المناطق الآمنة
  (وضع HD: reel.json ← "hd": true — بس لو طلبه بوضوح · يتطبّق داخل cut)
  listen <work> 41 44         يفرّغ فترة قصيرة لحالها بتوقيت دقيق — إلزامي قبل أي قص «آآ/اه» أو remove
  split <work> [--seam=0.5]  وضع الشاشة المقسومة (شير سكرين فوق + الشخص تحت): بلا زوم، كابشن سطر واحد على الحد، الشاشة تنزل وقت الموشن
  render <work> --draft      معاينة فيديو سريعة بالصوت (720p · 15 فريم) لمراجعتك الداخلية قبل النهائي — ما ترسل للمستخدم
  render <work> [--force]    المؤثرات → الرسم → الفحص → التجميع النهائي (HDR/SDR) → srt
"""
import glob, sys, os, json, subprocess, shutil, math, hashlib, re

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.normpath(os.path.join(HERE, "..", "engine"))
HOME = os.path.expanduser("~/.konhub-editor-ai")
PY = sys.executable

def env():
    e = dict(os.environ)
    f = os.path.join(HOME, "env")
    if os.path.exists(f):
        for ln in open(f):
            ln = ln.strip()
            if ln.startswith("export ") and "=" in ln:
                k, v = ln[7:].split("=", 1); e[k] = v.strip('"')
    # البلقن ينتقل لمجلد جديد مع كل تحديث — مسار whisper القديم بـenv يصير ميت: ارجع للنسخة الجاهزة داخل البلقن
    if not os.path.exists(e.get("WHISPER_BIN", "")):
        for c in [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bin", "linux-x64", "whisper-cli"),
                  os.path.join(HOME, "whisper.cpp", "build", "bin", "whisper-cli")]:
            if os.path.exists(c): e["WHISPER_BIN"] = os.path.abspath(c); break
    return e

def sh(cmd, **kw):
    kw.setdefault("env", env()); r = subprocess.run(cmd, shell=isinstance(cmd, str), **kw)   # V5.4: كان يطيح لما المستدعي يمرّر env (مشاهد HTML)
    if r.returncode != 0: sys.exit(f"❌ فشل: {cmd if isinstance(cmd,str) else ' '.join(cmd)}")
    return r

def out(cmd):
    return subprocess.run(cmd, shell=isinstance(cmd, str), capture_output=True, text=True, env=env()).stdout.strip()

def _mot(reel, layouts=None):
    """V4: نوافذ الموشن كأزواج (s, e) — تقبل [s,e] و[s,e,"layout"] و{s,e,layout}. layouts = تصفية حسب التخطيط"""
    out = []
    for m in (reel or {}).get("motion", []) or []:
        s_, e_, lay = (float(m["s"]), float(m["e"]), m.get("layout", "card")) if isinstance(m, dict) else (float(m[0]), float(m[1]), m[2] if len(m) > 2 else "card")
        if layouts is None or lay in layouts: out.append((s_, e_))
    return out

def J(w, f, d=None):
    p = os.path.join(w, f)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else d

def WJ(w, f, obj):
    json.dump(obj, open(os.path.join(w, f), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ───────────────────────── init ─────────────────────────
def cmd_init(video, w):
    os.makedirs(w, exist_ok=True); video = os.path.abspath(video)
    src = os.path.join(w, "src.mov")
    if os.path.lexists(src): os.remove(src)
    os.symlink(video, src)
    p = json.loads(out(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
        "stream=width,height,pix_fmt,color_transfer,color_primaries,color_range,codec_name,bit_rate,r_frame_rate:stream_side_data=rotation:format=duration,bit_rate", "-of", "json", video]))
    st = p["streams"][0]; rot = 0
    for sd in st.get("side_data_list", []) or []:
        if "rotation" in sd: rot = abs(int(sd["rotation"]))
    wd, ht = st["width"], st["height"]
    if rot in (90, 270): wd, ht = ht, wd
    hdr = st.get("color_transfer") in ("arib-std-b67", "smpte2084")
    pq = st.get("color_transfer") == "smpte2084"
    probe = {"video": video, "w": wd, "h": ht, "hdr": hdr, "pq": pq, "pix_fmt": st.get("pix_fmt"),
             "transfer": st.get("color_transfer"), "duration": float(p["format"]["duration"])}
    # V1.3 — التسليم للسوشيال (المعيار): ملف SDR ‏BT.709 واحد لكل المنصات. مصدر HDR يتحوّل لـSDR **مرة وحدة هنا** بتحويل محسوب
    #   (بدل ما كل منصة تحوّله بطريقتها وتغيّر الإضاءة). reel.json ← "deliver": "hdr" يخلّيه HDR (للعرض على أجهزة HDR بس).
    deliver = (J(w, "reel.json", {}) or {}).get("deliver", "social")
    if hdr and deliver != "hdr":
        probe.update({"hdr": False, "tonemap": True, "hdr_source": st.get("color_transfer")})
    probe["src"] = _src_report(st, p["format"], video)
    # V2.2 — فيديو «سينماتك» من الآيفون: الملف فيه الفيديو الخام + بيانات العمق، وتطبيق الصور يرسم الشكل النهائي وقت العرض
    #   (ضبابية الخلفية + إضاءة وألوان خاصة). أي برنامج تعديل يستلم الخام فقط ← النتيجة تختلف عن اللي يشوفه المستخدم بجواله.
    probe["cinematic"] = _is_cinematic(video)
    WJ(w, "probe.json", probe)
    if wd / ht > 0.62: print("⚠️ الفيديو بالعرض — هالنسخة مبنية لفيديو عمودي 9:16. قصّه عمودي أول أو استخدم مسار البودكاست من majed-video.")
    sh(["ffmpeg", "-v", "error", "-i", video, "-vn", "-ac", "1", "-ar", "16000", "-y", os.path.join(w, "a.wav")])
    for f in ["motion-kit.js", "hoss.js", "blocks.js", "split.js", "mblur.js", "hlayer.js"]: shutil.copy(os.path.join(ENGINE, f), w)
    shutil.copy(os.path.join(ENGINE, "compose.base.html"), os.path.join(w, "compose.html"))
    if os.path.exists(os.path.join(w, "fonts")): shutil.rmtree(os.path.join(w, "fonts"))
    shutil.copytree(os.path.join(ENGINE, "fonts"), os.path.join(w, "fonts"))
    os.makedirs(os.path.join(w, "html"), exist_ok=True)            # V3: مشاهد HTML + GSAP (reel.json ← html)
    for tf in ("scene.template.html",):
        if os.path.exists(os.path.join(ENGINE, "html", tf)): shutil.copy(os.path.join(ENGINE, "html", tf), os.path.join(w, "html", "_" + tf))
    if not os.path.exists(os.path.join(w, "scenes.js")):
        open(os.path.join(w, "scenes.js"), "w").write("/* مشاهد الموشن لهالفيديو — تنكتب حسب الكلام (شوف references/motion.md) */\n")
    from PIL import Image
    Image.new("RGBA", (8, 8), (0, 0, 0, 0)).save(os.path.join(w, "logo.png"))
    if not J(w, "reel.json"):
        WJ(w, "reel.json", {"motion": [], "cover": None, "caption": {"style": "brand", "maxLines": 1, "anchor": 700, "hideInMotion": True},
                            "endFade": 1.0, "cutZoom": False, "audio": {"clean": "auto"}, "progressBar": False})
    if not J(w, "sfx.json"): WJ(w, "sfx.json", {"outro": 0.8})
    sh([PY, os.path.join(ENGINE, "01_cut_plan.py"), w], stdout=subprocess.DEVNULL)
    nf = _noise_floor(os.path.join(w, "a.wav"))
    if nf > -46: _replan_denoised(w); print(f"🔇 ضوضاء الخلفية عالية ({nf:.0f} dB) — السكتات انقاست على نسخة منظّفة من الصوت")
    k = J(w, "cut.json")["keep"]
    if probe.get("tonemap"):
        _tonemap_preview(w, video, probe)
        print(f"🌗 المصدر HDR ({st.get('color_transfer')}) ← يتحوّل لـSDR مرة وحدة للسوشيال (tonemap.jpg = لقطة بعد التحويل — شوفها). "
              f"تحويل HDR→SDR تفسير مو نسخ: الأدق إن التصوير يكون SDR ‏Rec.709 من الأساس. (reel.json ← \"deliver\": \"hdr\" يخلّيه HDR)")
    for m_ in probe["src"]["notes"]: print("⚠️ " + m_)
    print(f"✅ جاهز · {wd}×{ht} · {'HDR (' + str(st.get('color_transfer')) + ') — بيبقى HDR بطلب' if hdr and not probe.get('tonemap') else 'SDR'} · "
          f"المدة {probe['duration']:.1f} ث → بعد شيل السكتات {sum(b-a for a,b in k):.1f} ث ({len(k)} مقطع)")


TONEMAP = ("zscale=t=linear:npl=270,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
           "zscale=t=bt709:m=bt709:r=full,format=gbrp")   # HDR (HLG/PQ) ← SDR BT.709: هابل بنقطة مرجعية 270 (الأقرب بالقياس للأصل SDR)


def _src_report(st, fmt, video):
    """V1.3 — يعرّف على المصدر: الترميز، العمق، النطاق، المعدّل، الفريمات — ويطلّع ملاحظات تأثر على جودة التسليم."""
    br = int(st.get("bit_rate") or fmt.get("bit_rate") or 0); fps = st.get("r_frame_rate", "30/1")
    try: n_, d_ = fps.split("/"); fpsv = float(n_) / float(d_)
    except Exception: fpsv = 30.0
    px = (st.get("width") or 1080) * (st.get("height") or 1920); bits = 10 if "10" in (st.get("pix_fmt") or "") else 8
    notes = []
    need = 12e6 * px / (1080 * 1920)                                   # تقريباً أقل معدّل لمصدر نظيف 1080p (H.264)
    if st.get("codec_name") == "hevc": need *= 0.6
    if br and br < need:
        notes.append(f"المصدر مضغوط ({br/1e6:.0f} ميقابت، {st.get('codec_name')} {bits}-bit) — الضغط قبل المونتاج يضيّع جودة ما ترجع. الأفضل الملف الأصلي أو تصوير 1080p ‏HEVC بمعدّل High.")
    if "compressed" in os.path.basename(video).lower() and not notes: notes.append("اسم الملف يقول إنه مضغوط — تأكد إنه الأصل.")
    if abs(fpsv - 30) > 0.5 and abs(fpsv - 29.97) > 0.05:
        notes.append(f"المصدر {fpsv:.2f} فريم/ث — المحرّك يطلّع 30 (الأنسب للمنصات). صوّر 30 من الأساس عشان الحركة تطلع ناعمة.")
    return {"codec": st.get("codec_name"), "bits": bits, "range": st.get("color_range") or "tv", "bitrate": br, "fps": round(fpsv, 3), "notes": notes}


def _tonemap_preview(w, video, probe):
    try:
        t = min(3.0, probe["duration"] / 2)
        sh(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1", "-vf", TONEMAP + ",format=rgb24,scale=540:-2", "-y", os.path.join(w, "tonemap.jpg")])
    except Exception: pass


def _noise_floor(wav):
    """ضوضاء الخلفية = أهدى 10٪ من مقاطع 50ms (RMS). ‏astats «Noise floor» يتخدّع بلحظة صمت رقمي وحدة (يعطي ‎-90 والفيديو فيه مكيف)"""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    if len(a) < 1600: return -60
    w = a[:len(a)//800*800].reshape(-1, 800); r = 20*np.log10(np.sqrt((w**2).mean(1)) + 1e-9)
    r = r[r > -85]                                  # تجاهل الصمت الرقمي
    return float(np.percentile(r, 10)) if len(r) else -60

def _replan_denoised(w, noise=None, mind=0.5, pad=0.20, merge=0.20):
    """ضوضاء خلفية عالية (مكيف/مروحة) تخلي silencedetect ما يلقى ولا سكتة — نقيس على نسخة معزولة بـRNNoise"""
    import re
    dn = os.path.join(w, "a_dn.wav"); model = os.path.join(HOME, "models", "sh.rnnn")
    af = "highpass=f=80" + (f",arnndn=m='{model}'" if os.path.exists(model) else ",afftdn=nr=20:nf=-40")
    sh(["ffmpeg", "-v", "error", "-i", os.path.join(w, "a.wav"), "-af", af, "-y", dn])
    dur = J(w, "probe.json")["duration"]
    if noise is None:   # V1.9.1: نفس العتبة المتكيّفة على النسخة المعزولة
        nf, sp = _speech_snr(dn); noise = f"{max(nf + 10, sp - 30):.1f}dB"
    o = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", dn, "-af", f"silencedetect=noise={noise}:d={mind}", "-f", "null", "-"], capture_output=True, text=True).stderr
    sil = []; st = None
    for m in re.finditer(r"silence_(start|end): ([0-9.]+)", o):
        if m.group(1) == "start": st = float(m.group(2))
        else: sil.append((0.0 if st is None else st, float(m.group(2)))); st = None
    if st is not None: sil.append((st, dur))
    keep = []; cur = 0.0
    for a, b in sil:
        if a - cur > 0.01: keep.append([cur, a])
        cur = b
    if dur - cur > 0.01: keep.append([cur, dur])
    keep = [[max(0, a - pad), min(dur, b + pad)] for a, b in keep]; mg = []
    for seg in keep:
        if mg and seg[0] - mg[-1][1] < merge: mg[-1][1] = seg[1]
        else: mg.append(seg)
    mg = [x for x in mg if x[1] - x[0] >= 0.30]
    WJ(w, "cut.json", {"keep": mg, "total": sum(b - a for a, b in mg), "src_dur": dur})

def cmd_listen(w, a, b):
    """يتأكد من الكلام بفترة قصيرة: يفرّغ المقطع من الأصل لحاله بتوقيت كلمة دقيق (توقيت التفريغ الكامل ينزاح أحياناً ثانية كاملة)"""
    a, b = float(a), float(b); E = env(); tmp = os.path.join(w, "_listen.wav")
    # نسخة منظّفة (الضوضاء تخلي whisper يهلوس «امم» و«اشتركوا في القناة») · ‏بلا برومبت (البرومبت يجرّه للهلوسة بالمقاطع القصيرة)
    model = os.path.join(HOME, "models", "sh.rnnn"); af = "highpass=f=80" + (f",arnndn=m='{model}'" if os.path.exists(model) else "")
    pad = 1.0; a0 = max(0.0, a - pad)
    sh(["ffmpeg", "-v", "error", "-ss", f"{a0}", "-t", f"{b-a0+pad}", "-i", os.path.join(w, "a.wav"), "-af", af, "-ar", "16000", "-ac", "1", "-y", tmp])
    o = subprocess.run([E["WHISPER_BIN"], "-m", E["WHISPER_MODEL"], "-l", "ar", "-ml", "1", "-sow", "-f", tmp], capture_output=True, text=True).stdout
    a = a0
    import re
    for m in (re.match(r"\[(\d+):(\d+):([\d.]+) --> (\d+):(\d+):([\d.]+)\][ \t]*(.*)", ln) for ln in o.splitlines()):
        if not m: continue
        g = m.groups(); s0 = a + int(g[0])*3600 + int(g[1])*60 + float(g[2]); e0 = a + int(g[3])*3600 + int(g[4])*60 + float(g[5])
        if g[6].strip(): print(f"{s0:7.2f}–{e0:7.2f}  {g[6].strip()}")
    os.remove(tmp)

# ───────────────────────── split (شير سكرين فوق + الشخص تحت) ─────────────────────────
def cmd_split(w, args):
    """يجهّز وضع الشاشة المقسومة: يلقى الحد، بلا زوم، كابشن سطر واحد على الحد، الكفر فوق الشاشة"""
    import numpy as np
    from PIL import Image
    probe = J(w, "probe.json"); dur = probe["duration"]; seam = None; screen = "top"
    for a in args:
        if a.startswith("--seam="): seam = float(a.split("=")[1])
        if a == "--screen=bottom": screen = "bottom"
    if seam is None:
        cand = []
        for i in range(1, 7):
            f = os.path.join(w, f"_seam{i}.png")
            sh(["ffmpeg", "-v", "error", "-ss", f"{dur*i/7:.2f}", "-i", os.path.join(w, "src.mov"), "-frames:v", "1", "-vf", "scale=360:640", "-y", f])
            g = np.asarray(Image.open(f).convert("L")).astype(float); os.remove(f)
            d = np.abs(np.diff(g.mean(1)))[int(640*0.3):int(640*0.7)]
            j = int(np.argmax(d)); cand.append((j + int(640*0.3) + 1) / 640)
        seam = float(np.median(cand)); spread = max(cand) - min(cand)
        if spread > 0.03: print(f"⚠️ الحد مو ثابت بين اللقطات ({[round(c,3) for c in cand]}) — تأكد بعينك أو مرّر --seam=0.5")
    reel = J(w, "reel.json", {}) or {}
    reel["layout"] = "split"; reel["split"] = {"seam": round(seam, 4), "screen": screen}
    cap = reel.get("caption") or {}; cap.update({"maxLines": 1, "hideInMotion": True}); reel["caption"] = cap
    reel["cutZoom"] = False
    if reel.get("cover") and "y" not in reel["cover"]: reel["cover"]["y"] = max(400, int(seam * 1920 * 0.55))
    WJ(w, "reel.json", reel); WJ(w, "zoom.json", {"moves": []})
    print(f"✅ شاشة مقسومة · الحد عند {seam*100:.1f}٪ (y≈{seam*1920:.0f}) · الشاشة {'فوق' if screen=='top' else 'تحت'} · بلا زوم · كابشن سطر واحد على الحد")
    print("   الكفر: حط reel.json ← cover.y فوق جزء الشاشة (ما يغطي الوجه) — الافتراضي ≈ نص الشاشة")

# ───────────────────────── transcribe ─────────────────────────
def _energy(w):
    import wave, numpy as np
    wf = wave.open(os.path.join(w, "a.wav")); a = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(float)
    hop = 160; n = len(a) // hop
    return np.array([20 * np.log10(np.sqrt((a[i*hop:(i+1)*hop] ** 2).mean()) + 1) - 90 for i in range(n)])

def cmd_transcribe(w):
    e = env(); wb, wm = e.get("WHISPER_BIN"), e.get("WHISPER_MODEL")
    if not wb or not os.path.exists(wb): sys.exit("❌ شغّل setup.sh أول")
    th = str(os.cpu_count() or 2)
    # البرومبت فيه أصوات تردد عشان التفريغ يكتبها (whisper يحذفها افتراضياً) — بدونها ما نقدر نقصها
    sh([wb, "-m", wm, "-f", os.path.join(w, "a.wav"), "-l", "ar", "-t", th, "-ml", "1", "-sow", "-oj", "-of", os.path.join(w, "wcpp"),
        "--prompt", "يعني، آآ، امم، آآ، في في، يعني"],
       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    d = json.load(open(os.path.join(w, "wcpp.json"), encoding="utf-8"))
    import re
    cl = lambda t: re.sub(r"^[\s،,.؛:!؟?\-]+|[\s،,.؛:!\-]+$", "", t)
    ws = [[x["offsets"]["from"] / 1000, x["offsets"]["to"] / 1000, cl(x["text"])] for x in d["transcription"] if cl(x["text"])]
    db = _energy(w); n = len(db)
    for k in range(len(ws)):                                       # بداية الكلمة على أول صوت فعلي
        i = int(ws[k][0] * 100)
        if i < n and db[max(0, i-2):i+3].max() <= -38:
            j = i
            while j < n and j < int(max(ws[k][1], ws[k][0] + .05) * 100) and db[j] < -38: j += 1
            ws[k][0] = j / 100
    WJ(w, "words.json", ws)
    def sil(t):                                                    # طول الصمت قبل بداية الكلمة (من طاقة الصوت)
        i = int(t * 100) - 1; c = 0
        while i > 0 and db[i] < -40 and c < 150: c += 1; i -= 1
        return c / 100
    groups, cur = [], [0]
    for k in range(1, len(ws)):
        if len(cur) >= 10 or ws[k-1][2][-1:] in ".؟?!،": groups.append((cur[0], k-1)); cur = [k]   # تقريبي — Claude يعيد التقسيم بالمعنى (regroup)
        else: cur.append(k)
    groups.append((cur[0], len(ws) - 1))
    _write_groups(w, groups)

def _removed(w):
    c = J(w, "cut.json", {}) or {}; return c.get("removed", [])

def _gone(rm, a, b):
    m = (a + b) / 2; return any(x <= m <= y for x, y in rm)

def _write_groups(w, groups):
    ws = J(w, "words.json"); segs = []; rm = _removed(w); dropped = []
    for g in groups:
        s, e = g[0], g[1]; force = len(g) > 2 and g[2]
        ks = [k for k in range(s, e+1) if force or not _gone(rm, ws[k][0], max(ws[k][1], ws[k][0] + .08))]   # كلمات انشالت (تأتأة/أخطاء) ما تدخل الكابشن
        dropped += [f"{k}:{ws[k][2]}" for k in range(s, e+1) if k not in ks]
        if not ks: continue
        wl = [{"word": " " + ws[k][2], "start": round(ws[k][0], 3), "end": round(max(ws[k][1], ws[k][0] + .08), 3)} for k in ks]
        segs.append({"id": len(segs), "start": wl[0]["start"], "end": wl[-1]["end"], "text": "".join(x["word"] for x in wl), "words": wl, "_w": [s, e]})
    json.dump({"text": " ".join(s["text"] for s in segs), "segments": segs, "language": "ar"}, open(os.path.join(w, "a.json"), "w", encoding="utf-8"), ensure_ascii=False)
    old = J(w, "fixes.json", {})
    WJ(w, "fixes.json", {"fix": [[x["word"].strip() for x in s["words"]] for s in segs], "hot": old.get("hot", []), "fx": old.get("fx", {})})
    _apply_corrections(w)                                              # V4: قائمة التصحيح المحفوظة
    for s in segs: print(f'{s["id"]:>2} [{s["start"]:6.2f}] w{s["_w"][0]}-{s["_w"][1]}  {s["text"].strip()}')
    if dropped: print("✂️ انشالت من الكابشن (داخل فترات محذوفة): " + " ".join(dropped) +
                      "\n   ⚠️ توقيت التفريغ أحياناً يتأخر — لو كلمة منها انقالت فعلاً قبل القص، أعد المجموعة بعلامة ! (مثال 178-182!)")
    print("→ التقسيم تقريبي: اطبع words وأعد التقسيم بالمعنى (regroup)، ثم صحّح fixes.json (نفس عدد الكلمات)، ثم captions")

def cmd_words(w):
    ws = J(w, "words.json")
    print(" ".join(f"{i}:{t}@{a:.1f}" for i, (a, b, t) in enumerate(ws)))

def cmd_regroup(w, specs):
    groups = []
    for s in specs:
        f = s.endswith("!"); a, b = s.rstrip("!").split("-"); groups.append((int(a), int(b), f))
    _write_groups(w, groups)

def cmd_captions(w):
    sh([PY, os.path.join(ENGINE, "02_captions.py"), w], stdout=subprocess.DEVNULL)
    c = J(w, "caps.json")
    for i, cd in enumerate(c["cards"]): print(f'{i:>2} [{cd["s"]:6.2f}] ' + " ".join(x["t"] for x in cd["w"]))
    print(f"المدة {c['total']:.2f} ث · لحذف جملة: python3 engine/10_script_edit.py <work> drop <رقم 1-based>")


def cmd_remove(w, a, b, quiet=False):
    """يشيل فترة زمنية من الأصل (ثواني الأصل) من خطة القص — على حدود الكلام (استخدم words وطاقة الصوت)."""
    a, b = float(a), float(b); c = J(w, "cut.json"); keep = []
    for s, e in c["keep"]:
        if e <= a or s >= b: keep.append([s, e])
        else:
            if s < a: keep.append([s, a])
            if e > b: keep.append([b, e])
    c["keep"] = keep; c.setdefault("removed", []).append([a, b]); WJ(w, "cut.json", c)
    if not quiet: print(f"✅ انشال {a}–{b} · المدة الحين {sum(e-s for s,e in keep):.1f} ث · ثم regroup (كلمات الفترة تنشال تلقائياً) و captions")

FILL = {"آآ","اا","ااا","أأ","ءء","آه","امم","مم","ممم","همم","اممم","إإ","آآآ","اه اه"}
SHORT = {"في","من","هو","هي","لا","ما","يا","او","و","ان","انت","اي","مع","عن","كل","لك","له","ها","يعني","لي","هذا","ذا","قد","لو","بس","شي","ام"}
def _norm(t):
    import re
    t = re.sub(r"[\u064B-\u0652\u0640.,،؟?!]", "", t); return t.replace("أ","ا").replace("إ","ا").replace("آ","ا").replace("ة","ه").replace("ى","ي")

def _isfill(t):
    import re
    n = _norm(t)
    if n in ("ام", "اه", "ا", "م", "ه"): return t in FILL          # «أم» و«آه» كلمات حقيقية غالباً
    return t in FILL or (bool(re.fullmatch(r"(ا{2,}|ا*م{2,}|ء{2,}|ه+م{2,}|ا+ه{2,})", n)) and len(n) <= 6)

def _snap(db, t, lo, hi):
    """أقرب أهدأ نقطة بالصوت بين lo و hi (بالثواني) — القص يصير على نَفَس مو وسط حرف"""
    a, b = max(0, int(lo * 100)), min(len(db) - 1, int(hi * 100))
    if b <= a: return t
    j = min(range(a, b + 1), key=lambda i: (db[i], abs(i - t * 100))); return j / 100

def cmd_fillers(w, args):
    """يلقى «آآ/امم» والتأتأة (كلمة تتكرر ورا بعض) ويقترح قصها. --apply all أو --apply 1,3"""
    ws = J(w, "words.json"); db = _energy(w); rm = _removed(w); cands = []; keep = J(w, "cut.json")["keep"]
    for k, (a, b, t) in enumerate(ws):
        if _gone(rm, a, b) or not any(x <= (a + b) / 2 <= y for x, y in keep): continue
        nxt = ws[k+1][0] if k + 1 < len(ws) else b + .3
        prv = ws[k-1][1] if k > 0 else max(0, a - .3)
        if _isfill(t):
            s0 = _snap(db, a, prv - .05, a + .08); e0 = _snap(db, nxt, nxt - .12, nxt + .05)
            if e0 - s0 > 1.2: s0, e0 = _snap(db, a, a - .1, a + .1), _snap(db, b, b - .1, b + .15)   # توقيت التفريغ مو دقيق — لا تقص أكثر من الكلمة
            if 0.12 <= e0 - s0 <= 1.2: cands.append({"type": "تأتأة/صوت تردد", "k": [k], "text": t, "s": s0, "e": e0})
        elif (len(_norm(t)) <= 3 and _norm(t) not in SHORT and k + 1 < len(ws)
              and any(_norm(ws[j][2]).startswith(_norm(t)) and len(_norm(ws[j][2])) > len(_norm(t)) for j in range(k+1, min(k+4, len(ws))))):
            s0 = _snap(db, a, prv - .05, a + .08); e0 = _snap(db, nxt, nxt - .12, nxt + .05)
            if 0.08 <= e0 - s0 <= 1.0: cands.append({"type": "كلمة مقطوعة ثم أعادها", "k": [k], "text": t, "s": s0, "e": e0})
        elif k + 1 < len(ws) and _norm(t) == _norm(ws[k+1][2]) and len(_norm(t)) >= 1:
            s0 = _snap(db, a, prv - .05, a + .08); e0 = _snap(db, ws[k+1][0], ws[k+1][0] - .12, ws[k+1][0] + .05)
            if 0.12 <= e0 - s0 <= 1.2: cands.append({"type": "تكرار ورا بعض", "k": [k], "text": f"{t} {ws[k+1][2]}", "s": s0, "e": e0})
    WJ(w, "fillers.json", cands)
    if "--apply" not in args:
        if not cands: print("✅ ما فيه تأتأة أو «آآ» واضحة"); return
        for i, c in enumerate(cands, 1):
            ctx = " ".join(x[2] for x in ws[max(0, c["k"][0]-4):c["k"][-1]+5])
            print(f'{i}) [{c["s"]:.2f}–{c["e"]:.2f}] {c["type"]}: «{c["text"]}»   … {ctx} …')
        print("→ راجع بالمعنى: التكرار المقصود للتأكيد (مثل «يزاحمك يزاحمك يزاحمك») لا تشيله. ثم: fillers <work> --apply all | 1,2,5"); return
    sel = args[args.index("--apply") + 1] if len(args) > args.index("--apply") + 1 else "all"
    ids = range(1, len(cands) + 1) if sel == "all" else [int(x) for x in sel.split(",") if x]
    for i in ids: c = cands[i-1]; cmd_remove(w, round(c["s"], 3), round(c["e"], 3), quiet=True)
    k = J(w, "cut.json")["keep"]
    print(f"✅ انشال {len(list(ids))} مقطع تأتأة/تردد · المدة {sum(e-s for s,e in k):.1f} ث → regroup ثم captions")

def cmd_silence(w, a, b):
    """يطبع طاقة الصوت كل 50ms بين ثانيتين — لاختيار نقطة قص على صمت"""
    db = _energy(w); a, b = float(a), float(b)
    print(" ".join(f"{t/100:.2f}:{db[t:t+5].max():.0f}" for t in range(int(a*100), int(b*100), 5)))

# ───────────────────────── palette ─────────────────────────
def _hlg(hexc):
    h = hexc.lstrip("#"); r, g, b = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    R, G, B = map(lin, (r, g, b))
    M = [[0.6274, 0.3293, 0.0433], [0.0691, 0.9195, 0.0114], [0.0164, 0.0880, 0.8956]]
    v = [sum(M[i][j] * x for j, x in enumerate((R, G, B))) for i in range(3)]
    a, bb, c = 0.17883277, 0.28466892, 0.55991073
    oetf = lambda E: math.sqrt(3 * max(E, 0)) if E <= 1 / 12 else a * math.log(12 * E - bb) + c
    return "#" + "".join("%02X" % round(min(1, oetf(0.2647 * x)) * 255) for x in v)

def _hsv2hex(h, s, v):
    import colorsys
    r, g, b = colorsys.hsv_to_rgb((h % 360) / 360, s, v); return "#%02X%02X%02X" % (round(r*255), round(g*255), round(b*255))

def _lum(hexc):
    h = hexc.lstrip("#"); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

def _contrast(a, b):
    la, lb = sorted([_lum(a), _lum(b)]); return (lb + 0.05) / (la + 0.05)

def _luma(hexc):
    h = hexc.lstrip("#"); r, g, b = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return 0.2126*r + 0.7152*g + 0.0722*b

def _ink_for(hexc):
    """لون النص فوق خلفية الكابشن: أسود أو أبيض — الأوضح (دليل الهوية: برتقالي/بيج ← أسود · بنفسجي/بني غامق ← أبيض)"""
    return "#FFFFFF" if _contrast(hexc, "#FFFFFF") >= 3.0 else "#111111"     # الأبيض أولى (مثل البنفسجي بالدليل) إلا لو اللون فاتح

def _palette_sheet(w, tmp, sw, opts):
    """V1.10: شريط ألوان الفيديو (مثل دليل الهوية) + كل خيار مرسوم فوق لقطة حقيقية: لوحة موشن سوداء بعناصر فاتحة + الكابشن"""
    from PIL import Image, ImageDraw
    fr = [Image.open(f"{tmp}/{i}.png").convert("RGB").resize((270, 480)) for i in (1, 4, 6)]
    tiles = []
    for k, o in enumerate(opts, 1):
        im = fr[(k - 1) % len(fr)].copy(); d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 270, 160], fill=o["bg"])                                     # لوحة الموشن (سادة بدون شبكة)
        for j, c in enumerate([o["acc"], o.get("acc2") or "#FFFFFF", "#FFFFFF"]):        # عناصر outline بألوان فاتحة
            d.ellipse([20 + j*85, 30, 80 + j*85, 90], outline=c, width=5)
        d.line([20, 125, 250, 125], fill=o["acc"], width=6)
        if o["cap"] == "outline":
            for dx in (-3, 0, 3):
                for dy in (-3, 0, 3): d.rounded_rectangle([40+dx, 392+dy, 230+dx, 412+dy], 6, fill="#000")
            d.rounded_rectangle([40, 392, 230, 412], 6, fill="#FFFFFF")
        else:
            d.rounded_rectangle([28, 380, 242, 424], 12, fill=o["cap"]); d.rounded_rectangle([48, 395, 222, 409], 5, fill=o["capInk"])
        d.rectangle([0, 0, 34, 26], fill="#000"); d.text((10, 6), str(k), fill="#fff")
        tiles.append(im)
    row = Image.new("RGB", (270 * len(tiles), 70), "#FFFFFF"); dr = ImageDraw.Draw(row)
    for i, c in enumerate(sw): dr.ellipse([14 + i*66, 8, 68 + i*66, 62], fill=c["hex"])
    sheet = Image.new("RGB", (270 * len(tiles), 550), "#000"); sheet.paste(row, (0, 0))
    for i, t in enumerate(tiles): sheet.paste(t, (270 * i, 70))
    sheet.save(os.path.join(w, "palette.jpg"), quality=90)

def _kmeans(P, k=7, it=18, seed=3):
    import numpy as np
    rng = np.random.RandomState(seed); C = P[rng.choice(len(P), k, replace=False)]
    for _ in range(it):
        d = ((P[:, None, :] - C[None]) ** 2).sum(-1); lab = d.argmin(1)
        for j in range(k):
            m = lab == j
            if m.any(): C[j] = P[m].mean(0)
    return C, np.bincount(lab, minlength=k) / len(P)

def cmd_palette(w, args):
    """V1.10 — ألوان من الفيديو نفسه (أداة اختيارية — الـGuideline أو الطلب يقرّر):
    1) الألوان تنستخرج من الفيديو نفسه (درجات غامقة وفاتحة) + الأسود والأبيض.
    2) الكابشن سطر واحد بخط وسط، خلفيته من ألوان الفيديو — أو بدون خلفية بحد أسود عريض.
    3) خلفية الموشن سوداء (أو سوداء مائلة للون الرئيسي) بدون خطوط/مربعات، والعناصر بالدرجات الفاتحة الأعلى إنارة أو الأبيض."""
    import numpy as np, colorsys
    from PIL import Image
    probe = J(w, "probe.json"); hdr = probe["hdr"]
    brand = (J(w, "reel.json", {}) or {}).get("colors")
    if brand and "--pick" not in args and "--bg" not in args:
        args = ["--bg", brand.get("bg", "#0E0E0E"), "--acc", brand["acc"]] + (["--cap", brand["cap"]] if brand.get("cap") else []); print("🎨 ألوان المستخدم من reel.json ← colors")
    if "--bg" in args or "--pick" in args:
        if "--pick" in args: o = dict(J(w, "palette.json")["options"][int(args[args.index("--pick") + 1]) - 1])
        else:
            o = {"bg": args[args.index("--bg") + 1], "acc": args[args.index("--acc") + 1]}
            o["acc2"] = args[args.index("--acc2") + 1] if "--acc2" in args else None
            o["cap"] = args[args.index("--cap") + 1] if "--cap" in args else "outline"
        for f in ("--acc2", "--cap"):                                         # تعديل خيار جاهز: --pick 2 --cap #hex
            if f in args and "--pick" in args: o[f[2:]] = args[args.index(f) + 1]
        o.update({"ink": "#FFFFFF", "mut": "#A7A7A7", "clay": o["acc"]})
        o["capInk"] = o.get("capInk") or (_ink_for(o["cap"]) if o["cap"] != "outline" else "#FFFFFF")
        th = J(w, "theme.json", {}) or {}
        th.update({"font": "Cairo", "handle": " ", "logo": "logo.png", "grade": False, "badgeUntil": 0, "hookZoom": 0, "grid": False,
                   "capStyle": "card", "sdr": o})
        conv = _hlg if hdr else (lambda x: x)
        for k in ("bg", "ink", "acc", "clay", "mut"): th[k] = conv(o[k])
        th["acc2"] = conv(o["acc2"]) if o.get("acc2") else None
        th["capBg"] = None if o["cap"] == "outline" else conv(o["cap"]); th["capInk"] = conv(o["capInk"])
        th["onAcc"] = conv(_ink_for(o["acc"]))
        WJ(w, "theme.json", th)
        print(f"✅ theme.json — خلفية الموشن {o['bg']} · عناصر {o['acc']}" + (f" + {o['acc2']}" if o.get("acc2") else "") +
              f" · كابشن {'بدون خلفية + حد أسود' if o['cap']=='outline' else o['cap']+' بنص '+o['capInk']}" + (" (محوّلة لفضاء HDR)" if hdr else "")); return
    tmp = os.path.join(w, ".pal"); os.makedirs(tmp, exist_ok=True)
    vf = "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p," if hdr else ""
    dur = probe["duration"]
    for i in range(8):
        sh(["ffmpeg", "-v", "error", "-ss", f"{dur*(i+.5)/8:.2f}", "-i", probe["video"], "-frames:v", "1", "-vf", vf + "scale=270:480", "-y", f"{tmp}/{i}.png"])
    A = np.concatenate([np.asarray(Image.open(f"{tmp}/{i}.png").convert("RGB")).astype(float).reshape(-1, 3) / 255 for i in range(8)])[::5]
    C, wt = _kmeans(A, 8)
    sw = []
    for c, f in sorted(zip(C, wt), key=lambda x: -x[1]):
        h, s_, v = colorsys.rgb_to_hsv(*c); hx = "#%02X%02X%02X" % tuple(int(round(x * 255)) for x in c)
        if f < 0.02 or any(sum((a - b) ** 2 for a, b in zip(c, x["rgb"])) < 0.006 for x in sw): continue
        sw.append({"hex": hx, "rgb": list(c), "h": h * 360, "s": s_, "v": v, "L": _luma(hx), "share": round(float(f), 3)})
    # تقوية الدرجات: لون فاتح ساطع من كل لون مشبّع (لعناصر الموشن)، ولون غامق منه (لخلفية الكابشن)
    vivid = sorted([x for x in sw if x["s"] > 0.22 and x["v"] > 0.30], key=lambda x: -x["s"] * x["share"] ** 0.3)
    main = vivid[0] if vivid else None
    bg = _hsv2hex(main["h"], 0.40, 0.10) if main else "#0E0E0E"
    lights = []
    isskin = lambda x: (x["h"] <= 35 or x["h"] >= 335) and x["s"] < 0.55          # البشرة: للكابشن بس، مو لعناصر الموشن
    for x in [y for y in vivid if not isskin(y)]:
        hx = _hsv2hex(x["h"], min(0.80, max(0.55, x["s"] * 1.1)), 0.90)
        if all(abs(((x["h"] - y["h"]) + 180) % 360 - 180) > 25 for y in lights): lights.append({"hex": hx, "h": x["h"]})
    darks = [x["hex"] for x in sorted(sw, key=lambda x: x["L"]) if 0.04 < x["L"] < 0.22]
    skin = [x["hex"] for x in sw if 8 <= x["h"] <= 35 and 0.25 < x["s"] < 0.65 and 0.35 < x["L"] < 0.7]
    L1 = lights[0]["hex"] if lights else "#F2B33D"; L2 = lights[1]["hex"] if len(lights) > 1 else "#FFFFFF"
    opts = [
        {"why": "كابشن بخلفية أفتح لون بالفيديو + عناصر الموشن بنفس اللون والأبيض", "bg": bg, "acc": L1, "acc2": L2, "cap": L1},
        {"why": "كابشن بخلفية ثاني لون فاتح بالفيديو — تنويع هادي", "bg": bg, "acc": L2 if L2 != "#FFFFFF" else L1, "acc2": L1 if L2 != "#FFFFFF" else "#FFFFFF", "cap": L2 if L2 != "#FFFFFF" else _hsv2hex(lights[0]["h"] if lights else 40, 0.6, 0.62)},
        {"why": "كابشن بخلفية غامقة من الفيديو ونص أبيض — أنيق وما يسحب العين", "bg": bg, "acc": L1, "acc2": L2, "cap": (darks[0] if darks else _hsv2hex(main["h"] if main else 20, 0.45, 0.22))},
        {"why": "كابشن بدون خلفية — نص أبيض بحد أسود عريض (لما الخلفيات الملوّنة تزحم الكادر)", "bg": "#0B0B0B", "acc": L1, "acc2": L2, "cap": "outline"},
    ]
    if skin: opts.append({"why": "كابشن بدرجة البشرة/البيج من الفيديو ونص أسود — دافي ومتناغم", "bg": bg, "acc": L1, "acc2": L2, "cap": skin[0]})
    for x in opts: x["capInk"] = _ink_for(x["cap"]) if x["cap"] != "outline" else "#FFFFFF"
    WJ(w, "palette.json", {"swatches": [{k: x[k] for k in ("hex", "share")} for x in sw], "options": opts})
    _palette_sheet(w, tmp, sw, opts); shutil.rmtree(tmp)
    print("🎨 ألوان الفيديو: " + " · ".join(f"{x['hex']}({x['share']:.0%})" for x in sw))
    for i, x in enumerate(opts, 1):
        print(f"  {i}) موشن: خلفية {x['bg']} · عناصر {x['acc']} + {x['acc2']} · كابشن {'outline' if x['cap']=='outline' else x['cap']+'/'+x['capInk']} — {x['why']}")
    print("→ افتح palette.jpg واختر الأنسب والأجمل لهالفيديو (references/colors.md):  palette <work> --pick N   (تعديل: --cap #hex|outline · --acc2 #hex)  أو  --bg .. --acc .. --cap ..")

# ───────────────────────── cut ─────────────────────────
def _zscale_rgb(): return "zscale=min=2020_ncl:rin=limited:m=2020_ncl:r=full:d=error_diffusion,format=gbrp,format=rgb24"

def _tailguard(w, k):
    """V4 (من talking-head-editor لـGriffin Wooldridge · MIT): نهاية كل مقطع تنتظر نهاية الكلمة الحقيقية بالصوت —
    حتى الذيل اللي يرجع بعد انخفاض صغير («ـنس» «ـتس» «ـه»). وبدايته ترجع لأول النَفَس. حدود: +0.16ث للنهاية، −0.06ث للبداية،
    وما يدخل على كلام/تردد بعده (فجوة صمت ≥ 45ms = خلاص انتهت الكلمة)."""
    import numpy as np, wave as _wv
    f = os.path.join(w, "a.wav")
    if not os.path.exists(f) or not k: return k, 0
    wv = _wv.open(f); sr = wv.getframerate(); x = np.frombuffer(wv.readframes(wv.getnframes()), "<i2").astype(np.float32) / 32768; wv.close()
    hop = int(sr * 0.005); n = len(x) // hop
    env = 20 * np.log10(np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-7)
    nf = float(np.percentile(env, 12)); thr = nf + 10
    v = env > thr; out = []; moved = 0
    for i, (a, b) in enumerate(k):
        nxt = k[i + 1][0] if i + 1 < len(k) else 1e9; prv = out[-1][1] if out else -1e9
        j = int(b / 0.005); last = j if j < n and v[min(j, n - 1)] else None; gap = 0; lim = int(min(b + 0.16, nxt - 0.02) / 0.005)
        while j < min(n, lim):
            if v[j]: last = j; gap = 0
            else:
                gap += 1
                if gap * 5 >= 45: break
            j += 1
        nb = b if last is None else max(b, min((last + 3) * 0.005, b + 0.16, nxt - 0.02))
        j = int(a / 0.005) - 1; first = None; lim2 = int(max(a - 0.06, prv + 0.02) / 0.005)
        while j > max(0, lim2):
            if v[j]: first = j
            else: break
            j -= 1
        na = a if first is None else max(a - 0.06, prv + 0.02, (first - 2) * 0.005)
        if abs(nb - b) > 0.004 or abs(na - a) > 0.004: moved += 1
        out.append([round(na, 4), round(nb, 4)])
    return out, moved

def cmd_cut(w):
    if J(w, "probe_hdr.json"):                                        # V1.3: Pro عدّل probe بعد قص قديم — رجّع الأصل
        WJ(w, "probe.json", J(w, "probe_hdr.json")); os.remove(os.path.join(w, "probe_hdr.json"))
    probe = J(w, "probe.json"); hdr = probe["hdr"]; reel = J(w, "reel.json", {})
    k = J(w, "cut.json")["keep"]; video = probe["video"]
    if reel.get("tailGuard", True) and J(w, "cut.json").get("method") != "vadcut":   # V1.8: 16_vadcut already pads by voice, and its slip edges are verified by ear — never move them
                                                                      # V4: نهايات الكلمات بالصوت (reel.json ← tailGuard:false يقفله)
        k2, moved = _tailguard(w, k)
        if moved:
            cj = J(w, "cut.json"); cj["keep_before_tailguard"] = cj.get("keep_before_tailguard", k); cj["keep"] = k2; WJ(w, "cut.json", cj); k = k2
            print(f"🔚 حارس نهايات الكلمات: {moved} حد اتعدّل عشان ما ينقص ذيل كلمة — الكابشن ينعاد محاذاته")
            if os.path.exists(os.path.join(w, "caps.json")): sh([PY, os.path.join(ENGINE, "02_captions.py"), w], stdout=subprocess.DEVNULL)
    Z = [1.00, 1.06, 1.00, 1.04, 1.00, 1.08, 1.03, 1.10, 1.00, 1.06] if reel.get("cutZoom", False) else [1.0]   # V1.9: off by default — a new static scale on every cut reads as random sudden zoom
    sd = os.path.join(w, "segs"); shutil.rmtree(sd, ignore_errors=True); os.makedirs(sd)
    W_, H_ = 1080, 1920; exact = not hdr; fmt = "yuv420p10le" if (hdr or "10" in (probe.get("pix_fmt") or "")) else "yuv420p"
    sw, sh_ = probe["w"], probe["h"]; fr = []
    raw = os.path.join(w, "vfr_raw")
    if os.path.islink(raw): os.unlink(raw)
    shutil.rmtree(raw, ignore_errors=True); os.makedirs(raw)
    # ⚡ V1.10: SDR — كل مقطع يطلع فريمات مباشرة. قبل: نسخة بلا فقد ← دمج بلا فقد ← فريمات (نفس البكسلات بالضبط، بثلاث أضعاف الوقت)
    jobs = []
    # vfr لازم: قص بين فريمين يكرر أول فريم من المقطع لو كتبنا صور بالوضع الافتراضي
    vm = re.search(r"version n?(\d+)\.(\d+)", out(["ffmpeg", "-version"])); vfr = ["-vsync", "vfr"] if vm and (int(vm[1]), int(vm[2])) < (5, 1) else ["-fps_mode", "vfr"]
    for i, (s, e) in enumerate(k):
        n = max(1, round((e - s) * 30)); z = Z[i % len(Z)]
        # يملأ 1080×1920 من المصدر العمودي (أي دقة) ثم زوم القص الثابت
        base = f"scale={W_}:{H_}:force_original_aspect_ratio=increase:flags=lanczos,crop={W_}:{H_}"
        cw, ch = int(W_ / z) // 2 * 2, int(H_ / z) // 2 * 2
        # V1.3 — ألوان مطابقة للأصل: تحويل واحد دقيق لـRGB هنا، وبعدها كل الوسيط بلا فقد (قبل: تحويلين yuv420 بتقريب عادي ≈ ‎-1.5 درجة بالأخضر)
        to_rgb = TONEMAP if probe.get("tonemap") else "scale=flags=accurate_rnd+full_chroma_int+full_chroma_inp:in_color_matrix=bt709,format=gbrp"
        vf = f"fps=30,{base},crop={cw}:{ch}:{(W_-cw)//2}:{int((H_-ch)*0.3)},scale={W_}:{H_}:flags=lanczos,setsar=1," + (to_rgb if exact else f"format={fmt}")
        if exact:
            o = os.path.join(sd, f"{i:03d}"); os.makedirs(o)
            jobs.append(["ffmpeg", "-v", "error", "-ss", f"{s:.4f}", "-i", video, "-frames:v", str(n), "-an", "-vf", vf + ",format=rgb24", *vfr, "-q:v", "2", "-y", os.path.join(o, "%05d.jpg")]); continue
        o = os.path.join(sd, f"{i:03d}.mkv")
        sh(["ffmpeg", "-v", "error", "-ss", f"{s:.4f}", "-i", video, "-frames:v", str(n), "-an", "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "10", "-y", o])
        fr.append(int(out(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", o]).split(",")[0].strip()))
    if exact:
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max(1, min(8, (os.cpu_count() or 2) // 2 + 1))) as P: list(P.map(sh, jobs))
        num = 0
        for i in range(len(k)):
            fs_ = sorted(glob.glob(os.path.join(sd, f"{i:03d}", "*.jpg"))); fr.append(len(fs_))
            if not fs_: sys.exit(f"❌ مقطع {i} ({k[i][0]:.2f}–{k[i][1]:.2f}) طلع بلا فريمات")
            for f in fs_: num += 1; os.rename(f, os.path.join(raw, f"{num:05d}.jpg"))
    json.dump(fr, open(os.path.join(sd, "frames.json"), "w"))
    if not exact: open(os.path.join(sd, "list.txt"), "w").write("".join(f"file '{i:03d}.mkv'\n" for i in range(len(k))))
    if not exact: sh(["ffmpeg", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(sd, "list.txt"), "-vf", "setpts=N/30/TB", "-r", "30",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "10", "-pix_fmt", fmt, "-y", os.path.join(w, "hcut.mkv")])
    parts, lab = [], ""
    for i, ((s, e), n) in enumerate(zip(k, fr)):
        parts.append(f"[0:a]atrim=start={s:.4f}:duration={n/30:.5f},asetpts=PTS-STARTPTS,aresample=48000[a{i}]"); lab += f"[a{i}]"
    enh, note = _audio_chain(w)
    split = f"[0:a]aresample=48000{(',' + enh) if enh else ''},asplit={len(k)}" + "".join(f"[s{i}]" for i in range(len(k)))
    parts = [p.replace("[0:a]", f"[s{i}]", 1).replace(",aresample=48000", "") for i, p in enumerate(parts)]
    tail = f";{lab}concat=n={len(k)}:v=0:a=1,afade=t=in:st=0:d=0.06" + (",dynaudnorm=f=200:g=5:p=0.9" if enh else "")   # V1.9: الصوت الممتاز ما ينلمس — بس توحيد العلو بالرندر
    sh(["ffmpeg", "-v", "error", "-i", video, "-filter_complex", split + ";" + ";".join(parts) + tail + "[ao]", "-map", "[ao]", "-ac", "2", "-ar", "48000", "-y", os.path.join(w, "speech.wav")])
    if enh:   # عيّنة قبل/بعد (9 ث) للحكم بالأذن
        split0 = split.replace("," + enh, "")
        sh(["ffmpeg", "-v", "error", "-i", video, "-filter_complex", split0 + ";" + ";".join(parts) + tail + "[ao]", "-map", "[ao]", "-ac", "2", "-ar", "48000", "-y", os.path.join(w, ".speech_raw.wav")])
        t0 = 1.5
        sh(f'ffmpeg -v error -ss {t0} -t 9 -i "{w}/.speech_raw.wav" -ss {t0} -t 9 -i "{w}/speech.wav" -f lavfi -t 0.8 -i anullsrc=r=48000:cl=stereo '
           f'-filter_complex "[0:a]loudnorm=I=-16[a];[1:a]loudnorm=I=-16[b];[a][2:a][b]concat=n=3:v=0:a=1" -c:a aac -b:a 192k -y "{w}/audio-before-after.m4a"')
    print("🔊 " + note)
    # محاذاة الكابشن على الفريمات الفعلية
    c = J(w, "caps.json")
    if c:
        old, new, a, b = [], [], 0.0, 0.0
        for (s, e), n in zip(k, fr): old.append(a); new.append(b); a += e - s; b += n / 30
        def m(t):
            i = max([j for j in range(len(old)) if old[j] <= t + 1e-6] or [0]); return round(t + new[i] - old[i], 3)
        if not c.get("_aligned"):
            for cd in c["cards"]:
                for key in ("s", "e"):
                    if key in cd: cd[key] = m(cd[key])
                for x in cd["w"]:
                    for key in ("s", "e"):
                        if key in x: x[key] = m(x[key])
        c["total"] = round(b, 3); c["_aligned"] = True; WJ(w, "caps.json", c)
    for d_ in ("vfr_raw_hlg", "sdr", "sdr_base", "pframes"): shutil.rmtree(os.path.join(w, d_), ignore_errors=True)   # V1.3: مشتقات Pro من قص قديم
    if hdr: sh(["ffmpeg", "-v", "error", "-i", os.path.join(w, "hcut.mkv"), "-vf", _zscale_rgb(), "-q:v", "2", "-y", os.path.join(raw, "%05d.jpg")])
    hdm = (J(w, "reel.json", {}) or {}).get("hd")
    if hdm:   # وضع HD — بس لو المستخدم طلبه بوضوح (reel.json ← hd: true أو رقم للقوة 0.5–1.5)
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import hd
        n = hd.apply(raw, 1.0 if hdm is True else float(hdm)); print(f"🎚️ وضع HD على {n} فريم (اكسبوجر أقل · كونتراست · أسود أعمق)")
        shutil.rmtree(os.path.join(w, "vfr"), ignore_errors=True)
    gr = (J(w, "reel.json", {}) or {}).get("grade")
    if isinstance(gr, dict) and any(k != "gains" and v for k, v in gr.items()):   # V5: تدخّل المخرج بالإضاءة/الألوان — بس لحاجة ماسة (← director/DEFAULTS.md)
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import grade
        n = grade.apply(raw, gr); print(f"🎚️ تدخّل الإضاءة/الألوان على {n} فريم: {', '.join(f'{k} {v}' for k, v in gr.items() if k != 'gains')}")
        shutil.rmtree(os.path.join(w, "vfr"), ignore_errors=True)
    cl = (J(w, "reel.json", {}) or {}).get("clothes", "auto")   # فحص الملابس تلقائياً (V1.8) — بدون ما يطلبه
    if cl != "off":
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import clothes
        dt = clothes.detect(raw) if cl == "auto" else {"specks": bool(cl.get("specks")), "wrinkles": bool(cl.get("wrinkles"))}
        if dt.get("specks") or dt.get("wrinkles"):
            n = clothes.apply(raw, dt.get("specks"), dt.get("wrinkles")); shutil.rmtree(os.path.join(w, "vfr"), ignore_errors=True)
            print(f"👕 الملابس: {n} فريم · {'قشور انشالت' if dt.get('specks') else ''}{' · ' if dt.get('specks') and dt.get('wrinkles') else ''}{'تجاعيد انعّمت' if dt.get('wrinkles') else ''}  ({dt.get('specks_rate','')}/{dt.get('wrinkle_score','')})")
        elif dt.get("light"): print(f"👕 اللبس فاتح — فحص القشور ما يشتغل عليه (قماش غامق بالصدر {int(dt.get('dark_frac',0)*100)}٪)")
        else: print(f"👕 الملابس نظيفة — ما انلمست ({dt.get('specks_rate','')}/{dt.get('wrinkle_score','')})")
    v = os.path.join(w, "vfr")
    if not os.path.exists(v): shutil.copytree(raw, v)
    print(f"✅ قص {len(k)} مقطع · {sum(fr)} فريم ({sum(fr)/30:.2f} ث) · {'HDR بإشارته الأصلية' if hdr else 'SDR'} · الكابشن محاذى")

def _speech_snr(wav):
    """(ضوضاء الخلفية، مستوى الكلام) بالـdB: أهدى 10٪ وأعلى 10٪ من مقاطع 50ms"""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    if len(a) < 1600: return -60.0, -20.0
    w_ = a[:len(a)//800*800].reshape(-1, 800); r = 20*np.log10(np.sqrt((w_**2).mean(1)) + 1e-9); r = r[r > -85]
    return (float(np.percentile(r, 10)), float(np.percentile(r, 90))) if len(r) else (-60.0, -20.0)

# V1.9: صوت المايك الخارجي (مثبّت على الملابس/قدامه) نظيف أصلاً ← ما ينلمس. مايك الجوال ← بودكاست.
# معايرة: مايك الجوال بغرفة هادية ≈ ضوضاء ‎-49 dB والكلام فوقها بـ29 dB · المايك الخارجي عادة ضوضاء ≤ ‎-58 والكلام فوقها ≥ 40
CLEAN_NF, CLEAN_SNR = -54.0, 33.0

def _audio_chain(w):
    """reel.json ← audio.clean: "auto" (الافتراضي: يفحص الصوت — ممتاز = ما ينلمس، غيره = بودكاست) · "podcast" (إجبار) · "light"/"medium"/"strong" · "off"
    المستخدم: «إذا مثبّت مايك لا تحسّن الصوت إلا إذا طلبت. لو مايك الجوال المباشر حسّنه. إذا الصوت ممتاز لا تلعب فيه»"""
    reel = J(w, "reel.json", {}) or {}; mode = (reel.get("audio") or {}).get("clean", "auto")
    if mode == "off": return "", "الصوت بدون تنظيف (audio.clean=off)"
    nf, sp = _speech_snr(os.path.join(w, "a.wav")); snr = sp - nf
    model = os.path.join(HOME, "models", "sh.rnnn")
    if mode == "auto":
        if nf <= CLEAN_NF and snr >= CLEAN_SNR:
            return "", f"🎙️ الصوت ممتاز (مايك خارجي غالباً: ضوضاء {nf:.0f} dB · الكلام فوقها {snr:.0f} dB) — ما انلمس، بس توحيد العلو"
        mode = "podcast"; why = f"مايك الجوال غالباً (ضوضاء {nf:.0f} dB · الكلام فوقها {snr:.0f} dB)"
    else: why = f"ضوضاء الأصل {nf:.0f} dB"
    if mode == "podcast":   # صوت بودكاست: عزل أقوى + EQ (دفا · وضوح) + كمبرسر يثبّت المستوى + تنعيم السين + ليمتر
        rn = f",arnndn=m='{model}':mix=0.85" if os.path.exists(model) else ""
        chain = ("highpass=f=80" + rn + ",afftdn=nr=10:nf=-45:tn=1"
                 ",equalizer=f=120:t=q:w=1:g=2,equalizer=f=350:t=q:w=1.2:g=-3,equalizer=f=3500:t=q:w=1.5:g=3,equalizer=f=10000:t=q:w=1:g=1.5"
                 ",acompressor=threshold=-22dB:ratio=3:attack=8:release=120:makeup=3,deesser=i=0.35,alimiter=limit=0.89")
        return chain, f"صوت بودكاست — {why} · عزل 85٪ + EQ + كمبرسر — audio-before-after.m4a للمقارنة"
    mix, nr = {"light": (0.4, 4), "medium": (0.6, 6), "strong": (0.8, 10)}.get(mode, (0.6, 6))
    chain = "highpass=f=75" + (f",arnndn=m='{model}':mix={mix}" if os.path.exists(model) else "") + f",afftdn=nr={nr}:nf=-50:tn=1,deesser=i=0.25"
    return chain, f"تنظيف صوت معتدل ({why} · عزل {int(mix*100)}٪ ممزوج بالأصل) — audio-before-after.m4a للمقارنة"

# ───────────────────────── zoom ─────────────────────────
def _face_center(w):
    import cv2, numpy as np
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import facecc; cc = facecc.load()
    fs = sorted(glob.glob(os.path.join(w, "vfr_raw", "*.jpg"))); pts = []
    for f in fs[::max(1, len(fs)//60)]:
        g = cv2.resize(cv2.imread(f, 0), (540, 960)); d = cc.detectMultiScale(g, 1.1, 6, minSize=(110, 110))
        if len(d): x, y, ww, hh = max(d, key=lambda r: r[2]*r[3]); pts.append(((x+ww/2)*2, (y+hh*0.45)*2))
    if not pts: return [540, 720]
    a = np.array(pts); return [int(np.median(a[:, 0])), int(np.median(a[:, 1]))]

def _zplan(w):
    z = J(w, "zoom.json", {"moves": []}); mv = sorted(z.get("moves", []), key=lambda m: m["t"])
    return z, mv

def _zat(mv, t, c0=None):
    """الزوم عند t. لو c0 معطى يرجّع (z, cx, cy): كل حركة تقدر تحدد "at":[x,y] (نقطة يتجه لها الزوم — منتج، شي وراه، يده) وإلا الوجه"""
    zc = 1.0; cc = list(c0) if c0 else None
    def ret(z, c): return (z, c[0], c[1]) if c0 else z
    for m in mv:
        a, d, tg = m["t"], m.get("dur", 0), m["to"]
        tc = list(m.get("at") or (c0 or [0, 0]))
        if t < a: break
        if d > 0 and t < a + d:
            k = (t - a) / d
            e = 1 - (1 - k) ** 3 if d <= 0.4 else k * k * (3 - 2 * k)
            return ret(zc + (tg - zc) * e, [cc[0] + (tc[0] - cc[0]) * e, cc[1] + (tc[1] - cc[1]) * e] if c0 else None)
        zc = tg; cc = tc if c0 else None
    return ret(zc, cc)

def cmd_zoom(w):
    if (J(w, "reel.json", {}) or {}).get("layout") == "split" and (J(w, "zoom.json", {}) or {}).get("moves"):
        sys.exit("❌ وضع الشاشة المقسومة: بلا زوم (قاعدة ثابتة) — فرّغ zoom.json")
    from PIL import Image
    from multiprocessing import Pool
    z, mv = _zplan(w); reel = J(w, "reel.json", {}); mot = _mot(reel)
    warn = []; prev_end = -9; prev_t = None
    for m in mv:
        if not (1.0 <= m["to"] <= 1.32): warn.append(f"{m['t']:.2f}: الزوم {m['to']} برّا المدى 1.0–1.32")
        if m["t"] - prev_end < (1.0 if m.get("dur", 0) == 0 else 1.2): warn.append(f"{m['t']:.2f}: قريبة من الحركة اللي قبلها ({m['t']-prev_end:.2f} ث) — حركتين ورا بعض = تشويش")
        for s, e in mot:
            if s - 0.6 < m["t"] < e: warn.append(f"{m['t']:.2f}: داخل/قبيل نافذة موشن {s}-{e} — لا زوم وقت الموشن")
        prev_end = m["t"] + m.get("dur", 0)
    for s, e in mot:
        if abs(_zat(mv, s - 0.05) - 1.0) > 0.01: warn.append(f"قبل الموشن {s}: الزوم {round(_zat(mv, s-0.05),2)} — لازم يرجع 1.0")
    kinds = {"jump": sum(1 for m in mv if m.get("dur", 0) == 0), "fast": sum(1 for m in mv if 0 < m.get("dur", 0) <= 0.4),
             "slow": sum(1 for m in mv if m.get("dur", 0) > 0.4)}
    for x in warn: print("⚠️ " + x)
    print(f"الحركات: {len(mv)} (مباشر {kinds['jump']} · تصاعدي سريع {kinds['fast']} · تصاعدي بطيء {kinds['slow']})")
    if warn and "--force" not in sys.argv: sys.exit("❌ صلّح zoom.json (أو --force لو مقصود)")
    c = z.get("center") or _face_center(w); z["center"] = c; WJ(w, "zoom.json", z)
    v = os.path.join(w, "vfr"); shutil.rmtree(v, ignore_errors=True); shutil.copytree(os.path.join(w, "vfr_raw"), v)
    n = len(os.listdir(v))
    with Pool(max(1, os.cpu_count() or 2), initializer=_zinit, initargs=((v, mv, c),)) as P: P.map(_zone, range(1, n + 1), chunksize=40)
    print(f"✅ الزوم مطبّق · مركز الوجه {c}")

def _zinit(x):
    global _ZW; _ZW = x

def _zone(i):
    # V1.9: sub-pixel warp (was: resize + crop rounded to whole pixels → a slow zoom trembled)
    import cv2, numpy as np
    v, mv, c0 = _ZW; z, CX, CY = _zat(mv, (i - 1) / 30, c0)
    if z <= 1.0005: return
    p = os.path.join(v, f"{i:05d}.jpg"); im = cv2.imread(p); H_, W_ = im.shape[:2]
    x = max(0.0, min(W_ * z - W_, CX * z - CX)); y = max(0.0, min(H_ * z - H_, CY * z - CY))
    cv2.imwrite(p, cv2.warpAffine(im, np.float32([[z, 0, -x], [0, z, -y]]), (W_, H_), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE), [cv2.IMWRITE_JPEG_QUALITY, 96])


def cmd_zoomplan(w):
    """مسودة خطة زوم من الكلام (بداية الجمل + الكلمات المهمة hot) تحترم قواعد المسافة والموشن — Claude يراجعها ويعدّلها"""
    c = J(w, "caps.json"); mot = _mot(J(w, "reel.json", {}) or {})
    def inmot(t, pad=0.7): return any(a - pad <= t <= b + 0.2 for a, b in mot)
    mv = []; z = 1.0; last_end = -9; last_start = -9
    def add(t, d, to, why):
        nonlocal z, last_end, last_start
        gap_ok = t - last_end >= (1.0 if d == 0 else 1.2) and t - last_start >= 2.2
        if not gap_ok or inmot(t) or inmot(t + d): return False
        nxt = [a for a, b in mot if a > t]
        if nxt and to != 1.0 and nxt[0] - (t + d) < 1.6: return False   # لا تبدأ زوم قبيل الموشن مباشرة
        mv.append({"t": round(t, 2), "dur": d, "to": to, "why": why}); z = to; last_end = t + d; last_start = t; return True
    first = c["cards"][0]["w"]; hot0 = next((x for x in first if x.get("hot")), None)
    add(0.0, round(min(4.5, max(2.0, (hot0["s"] if hot0 else 3.0) + 0.6)), 1), 1.1, "افتتاح — حركة بأول ثانية تبني للسؤال")
    for i, cd in enumerate(c["cards"][1:], 1):
        t0 = cd["w"][0]["s"]
        # قبل الموشن: رجّع 1.0
        for a, b in mot:
            if t0 < a and z != 1.0 and a - t0 < 4 and not inmot(t0): add(t0, 0, 1.0, "رجوع قبل الموشن")
        hot = [x for x in cd["w"] if x.get("hot")]
        if hot and z <= 1.12 and not inmot(hot[0]["s"]):
            if add(hot[0]["s"] - 0.05, 0.35, round(min(1.28, z + 0.15), 2), f"«{hot[0]['t']}» — الكلمة الأهم بالجملة"): continue
        if len(cd["w"]) >= 9 and z == 1.0 and add(t0, round(min(3.0, cd["e"] - t0 - 0.3), 1), 1.12, "جملة طويلة تبني — تصاعدي بطيء"): continue
        add(t0, 0, 1.0 if z > 1.0 else 1.12, "فكرة جديدة — قفزة" if z == 1.0 else "فكرة جديدة — رجوع")
    end = c["total"]
    if z != 1.0: add(max(last_end + 1.2, end - 1.8), 1.0, 1.0, "ختام — زوم آوت بطيء")
    mv.sort(key=lambda m: m["t"])
    for a, b in mot:                                                   # تأكد يرجع 1.0 قبل كل نافذة موشن
        if abs(_zat(mv, a - 0.05) - 1.0) > 0.01:
            prev = [m for m in mv if m["t"] + m["dur"] < a]; lo = (prev[-1]["t"] + prev[-1]["dur"] + 1.0) if prev else 0.5
            starts = [cd["w"][0]["s"] for cd in c["cards"] if lo <= cd["w"][0]["s"] <= a - 0.6]
            t = starts[-1] if starts else max(lo, a - 0.8)
            mv.append({"t": round(t, 2), "dur": 0, "to": 1.0, "why": "رجوع لـ1.0 قبل الموشن"}); mv.sort(key=lambda m: m["t"])
    WJ(w, "zoom.json", {"moves": mv})
    for m in mv: print(f'{m["t"]:6.2f}  {"قفزة" if m["dur"]==0 else ("سريع" if m["dur"]<=0.4 else "بطيء")} → {m["to"]}   {m["why"]}')
    print(f"→ مسودة ({len(mv)} حركة) بـzoom.json — راجعها بالمعنى: احذف اللي بلا سبب، غيّر النوع، أضف لحظة فاتته. ثم zoom")

# ───────────────────────── layout (motion) ─────────────────────────
CARD = {"x": 200, "y": 700, "w": 680, "h": 780}   # كرت الشخص وقت الموشن — نفس قيم hoss.js (V1.7: داخل المنطقة الآمنة)
LOWQ = CARD["y"] + CARD["h"] * 0.75                 # الربع الأخير من الكرت

def _heads(w, a, b, step=3):
    import cv2
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import facecc; cc = facecc.load(); out = []
    for i in range(int(a * 30) + 1, int(b * 30) + 1, step):
        f = os.path.join(w, "vfr", f"{i:05d}.jpg")
        if not os.path.exists(f): continue
        g = cv2.resize(cv2.imread(f, 0), (540, 960)); d = cc.detectMultiScale(g, 1.1, 5, minSize=(110, 110))
        if len(d): x, y, ww, hh = max(d, key=lambda r: r[2]*r[3]); out.append((i, (y - 0.3*hh)*2, (y + hh/2)*2, (y + hh*1.15)*2))
    return out

def cmd_layout(w):
    if (J(w, "reel.json", {}) or {}).get("layout") == "split": print("ℹ️ شاشة مقسومة: الشاشة تنزل لكرت تحت تلقائياً (split.js) — ما يحتاج layout"); return
    """قص ثابت من فوق وتحت لكل نافذة موشن: من فوق أعلى نقطة وصلها الرأس بالمشهد بهامش — بلا تتبع"""
    import numpy as np
    reel = J(w, "reel.json", {}); mot = _mot(reel); crops = []; warn = []; cardlike = set(_mot(reel, ("card",)))
    sc = CARD["w"] / 1080; ch = CARD["h"] / sc                 # طول المقطع من المصدر اللي يدخل الكرت
    for a, b in mot:
        if (a, b) not in cardlike: crops.append(0); continue           # V4: القص الثابت بس لتخطيط card
        hs = _heads(w, a, b)
        if not hs: crops.append(0); warn.append(f"{a}-{b}: ما لقيت الوجه — القص من فوق الكادر"); continue
        tops = np.array([h[1] for h in hs]); chins = np.array([h[3] for h in hs]); ctr = np.array([h[2] for h in hs])
        top = max(0.0, float(np.percentile(tops, 1)) - 55)          # فوق أعلى نقطة وصلها الرأس (تقريباً) بهامش
        top = min(top, 1920 - ch)
        if np.percentile(chins, 98) > top + ch: warn.append(f"{a}-{b}: الذقن يطلع تحت الكرت بلحظات (قرّب كثير)")
        fc = CARD["y"] + (float(np.median(ctr)) - top) * sc
        crops.append(round(top))
        print(f"نافذة {a}-{b}: القص من y={round(top)} · مركز الوجه بالشاشة ≈ {int(fc)} ({int(fc/19.2)}٪ من الطول)")
    open(os.path.join(w, "shift.js"), "w").write("window.SHIFT={};window.CROPTOP=" + json.dumps(crops) + ";")
    html = open(os.path.join(w, "compose.html"), encoding="utf-8").read()
    if "shift.js" not in html:
        html = html.replace('<script src="hoss.js"></script>', '<script src="shift.js"></script>\n<script src="hoss.js"></script>')
        open(os.path.join(w, "compose.html"), "w", encoding="utf-8").write(html)
    for x in warn: print("⚠️ " + x)
    print("✅ تخطيط الموشن جاهز (كرت مقصوص من فوق وتحت)")

def _cover_face(w, probe):
    """[أعلى الرأس، أسفل الذقن/اللحية] بإحداثيات 1080×1920 من لقطة الكوفر (أول المقطع المحفوظ + 0.25 ث). None لو ما لقى وجه"""
    import cv2, numpy as np
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import facecc; cc = facecc.load()
        k = (J(w, "cut.json") or {}).get("keep") or [[0, 1]]; boxes = []
        for dt in (0.15, 0.3, 0.45):
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{k[0][0]+dt:.3f}", "-i", probe["video"], "-frames:v", "1",
                                  "-vf", "scale=540:960:force_original_aspect_ratio=increase,crop=540:960", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
            if len(raw) != 540*960: continue
            g = np.frombuffer(raw, np.uint8).reshape(960, 540); d = cc.detectMultiScale(g, 1.1, 5, minSize=(90, 90))
            if len(d): x, y, ww, hh = max(d, key=lambda q: q[2]*q[3]); boxes.append(((y - 0.35*hh)*2, (y + hh*1.15)*2))   # الشعر فوق · اللحية تحت
        if not boxes: return None
        a = np.array(boxes); return [int(a[:, 0].min()), int(a[:, 1].max())]
    except Exception as e:
        print(f"⚠️ ما قدرت أحدد الوجه للكوفر ({e}) — العنوان بمكانه الافتراضي"); return None

def cmd_retakes(w, args):
    """V4 (من ghost-editor لـkurbaitaev · MIT): يلقى الجمل اللي انعادت (نفس الكلام انقال مرتين أو أكثر) ويقترح أحسن محاولة.
    القاعدة: الأخيرة الكاملة غالباً هي الصح (يعيد لأنه غلط بالأولى) — بس احكم بالمعنى واسمع (listen) قبل الحذف."""
    import difflib
    ws = J(w, "words.json"); rm = _removed(w); keep = J(w, "cut.json")["keep"]
    live = [(i, a, b, t) for i, (a, b, t) in enumerate(ws) if not _gone(rm, a, b) and any(x <= (a + b) / 2 <= y for x, y in keep)]
    toks = [_norm(t) for _, _, _, t in live]; found = []; used = set()
    for L in (9, 8, 7, 6, 5, 4, 3):
        for i in range(len(live) - L):
            if any(k in used for k in range(i, i + L)): continue
            A = toks[i:i + L]
            if len("".join(A)) < 8: continue
            for j in range(i + L, min(len(live) - L + 1, i + L + 60)):
                if live[j][1] - live[i + L - 1][2] > 25: break
                if any(k in used for k in range(j, j + L)): continue
                r = difflib.SequenceMatcher(None, A, toks[j:j + L]).ratio()
                if r >= 0.72:
                    found.append({"a": (live[i][1], live[i + L - 1][2]), "b": (live[j][1], live[j + L - 1][2]), "ta": " ".join(x[3] for x in live[i:i + L]),
                                  "tb": " ".join(x[3] for x in live[j:j + L]), "r": r, "between": (live[i + L - 1][2], live[j][1])})
                    used.update(range(i, i + L)); used.update(range(j, j + L)); break
    found.sort(key=lambda f: f["a"][0])
    if not found: print("✅ ما لقيت جمل معادة"); return
    print("🔁 جمل انعادت — الاقتراح: احذف المحاولة الأولى (من بدايتها لين بداية الإعادة) إلا لو الأولى أوضح:")
    for n, f in enumerate(found, 1):
        print(f"{n}. [{f['a'][0]:.2f}–{f['a'][1]:.2f}] «{f['ta']}»\n   ↻ [{f['b'][0]:.2f}–{f['b'][1]:.2f}] «{f['tb']}»  (تشابه {int(f['r']*100)}٪)\n   ← remove <work> {f['a'][0]:.2f} {f['b'][0]:.2f}")
    print("→ اسمع الثنتين (listen) واختر الأوضح والأكمل — لا تحذف تأكيد مقصود. بعد الحذف: captions")

def _corr_files(w):
    return [os.path.join(HOME, "corrections.json"), os.path.join(w, "corrections.json")]

def _apply_corrections(w, quiet=False):
    """V4 (من video-editor-skill لـmalenaaza · MIT): قائمة تصحيح كلمات تنحفظ وتتطبّق على كل فيديو (أسماء، ماركات، كلمات أجنبية)"""
    cm = {}
    for f in _corr_files(w):
        if os.path.exists(f): cm.update(json.load(open(f, encoding="utf-8")))
    if not cm: return 0
    n = 0; ws = J(w, "words.json")
    if ws:
        for x in ws:
            for a, b in cm.items():
                if a in x[2]: x[2] = x[2].replace(a, b); n += 1
        WJ(w, "words.json", ws)
    fx = J(w, "fixes.json")
    if fx and fx.get("fix"):
        def fixw(t):
            for a, b in cm.items(): t = t.replace(a, b)
            return t
        fx["fix"] = [[fixw(t) for t in seg] for seg in fx["fix"]]; WJ(w, "fixes.json", fx)
    if n and not quiet: print(f"✏️ تصحيحات محفوظة: {n} كلمة اتصلّحت")
    return n

def cmd_correct(w, args):
    """correct <work> «الغلط» «الصح» [--here]  ← يحفظها (لكل الفيديوهات، أو لهالفيديو بس بـ--here) ويطبّقها · بدون وسائط: يعرض القائمة"""
    here = "--here" in args; args = [a for a in args if a != "--here"]
    f = _corr_files(w)[1 if here else 0]; os.makedirs(os.path.dirname(f), exist_ok=True)
    cm = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}
    if len(args) >= 2: cm[args[0]] = args[1]; json.dump(cm, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for a, b in cm.items(): print(f"  {a} ← {b}")
    _apply_corrections(w); print("→ بعدها: captions")

def cmd_inspect(w):
    """V4 — الفحص الأولي للمخرج: كيف انصوّر الفيديو، وش فيه، وكم يتحمّل. يطلع inspect.json + inspect.jpg — اقرأهم قبل أي قرار (director/DIRECTOR.md)"""
    import numpy as np, cv2
    probe = J(w, "probe.json"); fs = sorted(glob.glob(os.path.join(w, "vfr_raw", "*.jpg"))) or sorted(glob.glob(os.path.join(w, "vfr", "*.jpg")))
    if not fs: sys.exit("❌ ما فيه فريمات — شغّل cut أول")
    fd = cv2.FaceDetectorYN.create(os.path.join(ENGINE, "models", "yunet.onnx"), "", (540, 960), 0.6, 0.3, 20)
    step = max(1, len(fs) // 90); faces, lum, edges, diffs, prev, picks = [], [], [], [], None, []
    for f in fs[::step]:
        im = cv2.resize(cv2.imread(f), (540, 960)); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        _, d = fd.detect(im); fc = max(d, key=lambda r: r[2]*r[3]) if d is not None and len(d) else None
        faces.append(None if fc is None else (float(fc[0] + fc[2]/2) / 540, float(fc[1] + fc[3]/2) / 960, float(fc[2]) / 540))
        lum.append(float(g.mean())); m = np.ones_like(g, bool)
        if fc is not None: x, y, ww, hh = [int(v) for v in fc[:4]]; m[max(0, y-hh//2):y+hh*4, max(0, x-ww):x+ww*2] = False   # الخلفية = برّا الشخص تقريباً
        e = cv2.Canny(g, 60, 160); edges.append(float(e[m].mean() / 255))
        sm = cv2.resize(g, (135, 240)).astype(np.float32)
        if prev is not None: diffs.append(float(np.abs(sm - prev).mean()))
        prev = sm
    F = [x for x in faces if x]; fx = np.array(F) if F else np.zeros((0, 3))
    c = J(w, "caps.json", {"cards": [], "total": 0}) or {"cards": []}; words = [x["t"] for cd in c.get("cards", []) for x in cd.get("w", [])]
    dur = c.get("total") or probe.get("duration", 0); wpm = len(words) / max(1e-6, dur / 60)
    numw = set("واحد اثنين ثلاث ثلاثة اربع أربع خمس ست سبع ثمان تسع عشر عشرة مية مئة ميه ألف الف مليون نص ربع ضعف نسبة بالمية٪%".split())
    nums = [t for t in words if any(ch.isdigit() for ch in t) or _norm(t) in {_norm(x) for x in numw}]
    seq = set("أول اول ثاني ثالث رابع خطوة خطوات أولاً اولا ثانياً ثانيا أخيراً اخيرا".split()); steps = [t for t in words if _norm(t) in {_norm(x) for x in seq}]
    cmpw = set("فرق بين مقارنة أحسن افضل أفضل أكثر اكثر أقل اقل قبل بعد بدل مقابل".split()); cmps = [t for t in words if _norm(t) in {_norm(x) for x in cmpw}]
    R = {"duration": round(dur, 1), "orientation": "vertical" if probe["h"] >= probe["w"] else "horizontal", "hdr": probe.get("hdr"),
         "face_found": round(len(F) / max(1, len(faces)), 2),
         "face_center_y": round(float(np.median(fx[:, 1])), 2) if len(F) else None, "face_size": round(float(np.median(fx[:, 2])), 2) if len(F) else None,
         "face_drift": round(float(np.std(fx[:, 0]) + np.std(fx[:, 1])), 3) if len(F) else None,
         "camera": "handheld/moving" if (np.median(diffs) if diffs else 0) > 6 else "static", "motion_level": round(float(np.median(diffs)), 1) if diffs else 0,
         "background_busy": round(float(np.median(edges)), 3), "brightness": round(float(np.median(lum)), 1),
         "words": len(words), "wpm": round(wpm), "numbers": nums[:30], "sequence_words": steps[:20], "comparison_words": cmps[:20],
         "split_screen": (J(w, "reel.json", {}) or {}).get("layout") == "split"}
    tips = []
    if R["camera"] != "static": tips.append("الكاميرا تتحرك ← القص من الخلفية (cutout/headout/behind) يحتاج حذر؛ fixed crops أخطر")
    if R["background_busy"] > 0.035: tips.append("الخلفية مزحومة ← full/cutout يريّح العين وقت الشرح؛ الكلام ورا الراس يضيع")
    else: tips.append("الخلفية نظيفة ← الكلام ورا الراس (behind) يطلع حلو لو فيه كلمة تستاهل")
    if R["face_size"] and R["face_size"] > 0.42: tips.append("الوجه قريب مرة ← headout/cutout يحتاج تصغير؛ زوم إضافي ممنوع تقريباً")
    if R["face_size"] and R["face_size"] < 0.22: tips.append("الوجه بعيد ← الزوم له معنى أكبر، والشخص بكرت يصغر زيادة")
    if R["wpm"] > 175: tips.append("كلام سريع ← لا تكثّر النوافذ؛ المشاهد يحتاج وقت يقرا")
    if len(nums) >= 2: tips.append(f"فيه أرقام ({len(nums)}) ← مرشّحة لرقم إثبات/عدّاد/أعمدة")
    if len(steps) >= 2: tips.append("فيه خطوات/ترتيب ← مرشّح لقائمة تنبني أو خط زمن")
    if len(cmps) >= 2: tips.append("فيه مقارنة ← مرشّح لعمودين/قبل-بعد")
    R["tips"] = tips; WJ(w, "inspect.json", R)
    idx = np.linspace(0, len(fs) - 1, 6).astype(int)
    tiles = [cv2.resize(cv2.imread(fs[i]), (270, 480)) for i in idx]; cv2.imwrite(os.path.join(w, "inspect.jpg"), np.hstack(tiles))
    for k, v in R.items():
        if k != "tips": print(f"  {k}: {v}")
    print("💡 " + "\n💡 ".join(tips)); print(f"→ {os.path.join(w, 'inspect.jpg')} — شوفها، ثم اكتب plan.md (director/DIRECTOR.md)")

def cmd_plan(w):
    """V4 (من video-editing-skill · MIT): ملخّص القص للخطة — الطول الجديد، كم انشال من داخل الكلام وكم من السكتات، والسرعة"""
    probe = J(w, "probe.json"); k = J(w, "cut.json")["keep"]; c = J(w, "caps.json", {"cards": []}) or {"cards": []}
    src = probe.get("duration", 0); kept = sum(b - a for a, b in k); words = sum(len(cd.get("w", [])) for cd in c.get("cards", []))
    gaps = [k[i + 1][0] - k[i][1] for i in range(len(k) - 1)]; big = [g for g in gaps if g >= 1.0]
    print(f"المدة: {src:.1f}ث ← {kept:.1f}ث (−{(1 - kept/max(src,1e-6))*100:.0f}٪) · {len(k)} مقطع · قصّات فوق ثانية: {len(big)} (مجموعها {sum(big):.1f}ث) · صغيرة: {sum(gaps)-sum(big):.1f}ث")
    print(f"السرعة بعد القص: {words / max(kept/60, 1e-6):.0f} كلمة/دقيقة · نوافذ الموشن: {len(_mot(J(w,'reel.json',{}) or {}))}")
    if os.path.exists(os.path.join(w, "plan.md")): print("✅ plan.md موجود — حدّثه لو تغيّر شي")
    else: print("⚠️ اكتب plan.md (القالب بـdirector/DIRECTOR.md) قبل الرندر")

def cmd_matte(w, args):
    sh([PY, os.path.join(ENGINE, "13_matte.py"), w] + args)

def cmd_ref(w, args):
    """V4 (من open-edits/reverse-engineer لـkevinbadi · MIT): يحلّل ريل مرجعي ويطلّع «وصفته» — ref <work> <video>"""
    sh([PY, os.path.join(ENGINE, "15_ref_analyze.py"), args[0], w])

def cmd_export(w, args):
    """Hoss V5: نسخ مقاسات ثانية من الريل النهائي — export <work> 4:5|1:1 [الملف]
    4:5 (فيد انستقرام/فيسبوك/لينكدإن) = يقص y 285–1635 → المنطقة الآمنة كلها (300–1480) داخلة.
    1:1 = يقص y 420–1500 → أعلى المنطقة الآمنة (300–420) يطيح — شوف الناتج (الكفر والرسم العلوي)."""
    reel = J(w, "reel.json", {}) or {}; src = args[1] if len(args) > 1 else os.path.join(w, f"{reel.get('name') or 'reel'}.mp4")
    if not os.path.exists(src): sys.exit(f"❌ ما لقيت {src} — render أول")
    fmt = args[0] if args else "4:5"; crops = {"4:5": (1080, 1350, 285), "1:1": (1080, 1080, 420)}
    if fmt not in crops: sys.exit("المقاسات: 4:5 · 1:1  (للعرض 16:9 من فيديو عرضي ← playbooks/podcast.md «الحلقة كاملة بالعرض»)")
    cw, ch, y = crops[fmt]
    st = json.loads(out(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=codec_name,color_transfer,color_primaries,color_space", "-of", "json", src]))["streams"][0]
    hdr = st.get("color_transfer") in ("arib-std-b67", "smpte2084")
    v = (["-c:v", "libx265", "-preset", "medium", "-crf", "20", "-tag:v", "hvc1", "-pix_fmt", "yuv420p10le", "-color_primaries", "bt2020", "-color_trc", st["color_transfer"], "-colorspace", "bt2020nc",
          "-x265-params", f"log-level=error:keyint=30:min-keyint=30:open-gop=0:colorprim=bt2020:transfer={st['color_transfer']}:colormatrix=bt2020nc"] if hdr else ["-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p"])
    o = src[:-4] + "-" + fmt.replace(":", "x") + ".mp4"
    sh(["ffmpeg", "-v", "error", "-i", src, "-vf", f"crop={cw}:{ch}:0:{y}", *v, "-c:a", "copy", "-movflags", "+faststart", "-y", o])
    if hdr and os.path.exists(os.path.join(w, "probe.json")):      # ⛔ بيانات الأصل (رسائل أبل، Dolby Vision، amve) ترجع للنسخة بعد
        pr = J(w, "probe.json"); _finish_like_source(w, pr, o); _amve(pr["video"], o)
    print(f"✅ {o} ({fmt} · {'HDR' if hdr else 'SDR'}) — شوف أول فريم (الكفر) ولقطة من كل نافذة موشن قبل التسليم")

def _amve(src, outp):
    r = subprocess.run([PY, os.path.join(os.path.dirname(os.path.abspath(__file__)), "amve.py"), src, outp], capture_output=True, text=True)
    if r.stdout.strip(): print("💡 " + r.stdout.strip())

def _vinfo(f):
    st = json.loads(out(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=codec_name,color_transfer,r_frame_rate,width,height:stream_side_data=side_data_type:format=duration", "-of", "json", f]))
    v = st["streams"][0]; n, d = (v.get("r_frame_rate") or "30/1").split("/")
    return {"codec": v.get("codec_name"), "trc": v.get("color_transfer"), "hdr": v.get("color_transfer") in ("arib-std-b67", "smpte2084"),
            "dv": "DOVI" in json.dumps(v.get("side_data_list", [])), "fps": float(n) / float(d or 1), "dur": float(st["format"]["duration"])}

def cmd_finish(args):
    """Hoss V5 — ⛔ بيانات الأصل ترجع لأي ناتج (مسارات Studio: بودكاست، مونتاج، كفر فيديو…):
    finish - <الناتج.mp4> --src <الأصل> [--from ث] [--to ث]
    رسائل أبل SEI (إضاءة المشاهدة 148 + 5 أبل + 137/144) لكل keyframe · Dolby Vision فريم بفريم · صندوق amve.
    --from/--to = الفترة من الأصل اللي طلع منها الناتج (كليب بودكاست مثلاً). بدونها = الناتج يبدأ من أول الأصل."""
    o = args[0]; g = lambda k, d=None: args[args.index(k) + 1] if k in args else d
    src = g("--src"); assert src, "--src <الأصل> لازم"
    si, oi = _vinfo(src), _vinfo(o)
    if not si["hdr"] and not si["dv"] and si["codec"] != "hevc": print("ℹ️ الأصل SDR بلا بيانات إضاءة خاصة — ما فيه شي ينقل"); return
    if si["hdr"] and not oi["hdr"]:
        sys.exit("⛔ الأصل HDR والناتج SDR — المحرّك حوّل الإضاءة. لا تسلّمه: طلّع الكليب HDR (للكلام: مسار Hoss `init` على الفترة) ثم finish")
    if oi["codec"] != "hevc": sys.exit("⛔ الناتج لازم HEVC (x265 · keyint=30) عشان تنحط فيه رسائل الأصل")
    a = float(g("--from", 0)); b = float(g("--to", a + oi["dur"]))
    import tempfile; tw = tempfile.mkdtemp(prefix="fin_")
    _finish_like_source(tw, {"video": src}, o, keep=[[a, b]]); _amve(src, o); shutil.rmtree(tw, ignore_errors=True)

def _reencode(src, raw, o, vi):
    """فريمات rgb ← فيديو بنفس الإضاءة والألوان (HDR يبقى HDR) + بيانات الأصل"""
    import tempfile
    if vi["hdr"]:
        venc = ["-vf", "zscale=min=470bg:rin=full:m=2020_ncl:r=limited:d=error_diffusion,format=yuv420p10le", "-c:v", "libx265", "-preset", "medium", "-crf", "16", "-tag:v", "hvc1",
                "-x265-params", f"log-level=error:keyint=30:min-keyint=30:open-gop=0:colorprim=bt2020:transfer={vi['trc']}:colormatrix=bt2020nc:range=limited",
                "-color_primaries", "bt2020", "-color_trc", vi["trc"], "-colorspace", "bt2020nc", "-color_range", "tv"]
    else:
        venc = ["-vf", "scale=in_range=pc:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p",
                "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv"]
    sh(["ffmpeg", "-v", "error", "-framerate", f"{vi['fps']:g}", "-i", os.path.join(raw, "%06d.jpg"), "-i", src, "-map", "0:v", "-map", "1:a?", *venc, "-c:a", "copy", "-movflags", "+faststart", "-y", o])
    if vi["hdr"] or vi["dv"]:
        tw = tempfile.mkdtemp(prefix="fin_"); _finish_like_source(tw, {"video": src}, o, keep=[[0, vi["dur"]]]); _amve(src, o); shutil.rmtree(tw, ignore_errors=True)


def cmd_clothes(args):
    """Hoss V5 — 👕 فحص الملابس لأي فيديو (مسارات Studio — بمسار الكلام يشتغل تلقائياً داخل cut):
    clothes - <الفيديو> [الناتج] [--force specks,wrinkles]
    قشور/وبر على قماش غامق ← تنشال · تجاعيد (غير مكوي) ← تنعيم خفيف للقماش بس. نظيفة؟ ما ينلمس شي.
    الناتج بنفس الإضاءة والألوان (HDR يبقى HDR) + بيانات الأصل (رسائل أبل، Dolby Vision، amve). بعدها استخدم الناتج كمصدر للمسار."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import clothes, tempfile
    src = args[0]; o = args[1] if len(args) > 1 and not args[1].startswith("--") else src[:-4] + "-clean.mp4"
    vi = _vinfo(src); td = tempfile.mkdtemp(prefix="cl_"); raw = os.path.join(td, "f"); os.makedirs(raw)
    vf = _zscale_rgb() if vi["hdr"] else "format=rgb24"
    if "--force" in args:
        f = args[args.index("--force") + 1]; dt = {"specks": "specks" in f, "wrinkles": "wrinkles" in f}
    else:
        smp = os.path.join(td, "s"); os.makedirs(smp)
        sh(["ffmpeg", "-v", "error", "-i", src, "-vf", f"fps={min(1.0, 14 / max(vi['dur'], 1)):.4f},{vf}", "-q:v", "2", os.path.join(smp, "%05d.jpg")])
        dt = clothes.detect(smp)
    if not (dt.get("specks") or dt.get("wrinkles")):
        print("👕 " + ("اللبس فاتح — فحص القشور ما يشتغل عليه" if dt.get("light") else "الملابس نظيفة — ما انلمس شي") + " · استخدم الأصل كما هو"); shutil.rmtree(td, ignore_errors=True); return
    sh(["ffmpeg", "-v", "error", "-i", src, "-vf", vf, "-q:v", "2", "-y", os.path.join(raw, "%06d.jpg")])
    n = clothes.apply(raw, dt.get("specks"), dt.get("wrinkles"))
    _reencode(src, raw, o, vi)
    shutil.rmtree(td, ignore_errors=True)
    print(f"👕 {n} فريم · {'قشور انشالت' if dt.get('specks') else ''}{' · ' if dt.get('specks') and dt.get('wrinkles') else ''}{'تجاعيد انعّمت' if dt.get('wrinkles') else ''} ← {o} (نفس الإضاءة والألوان + بيانات الأصل)")

def cmd_grade(w, args):
    """Hoss V5 — تدخّل المخرج بالإضاءة والألوان، **بس لحاجة ماسة** (وجه غامق، إضاءة خلفية، صبغة واضحة، باهت):
    grade <work>                      ← يقيس ويقترح + grade.jpg (قبل | بعد) — افتحها وشوف
    grade <work> --set '{"exposure":0.2}' | --set suggest   ← يحفظ بـreel.json ← grade (يتطبّق بـcut — عيد cut)
    grade <work> --off                ← يرجّع صفر لمس
    grade - <الفيديو> [الناتج] [--set …]   ← مسارات Studio: ملف جديد -grade.mp4 بنفس البيانات (HDR، رسائل أبل، DV، amve)"""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import grade, tempfile
    studio = w.endswith(os.sep + "-") or os.path.basename(w) == "-"
    if studio: src = args[0]; o = args[1] if len(args) > 1 and not args[1].startswith("--") else src[:-4] + "-grade.mp4"; vi = _vinfo(src); hdr = vi["hdr"]; dur = vi["dur"]
    else:
        if "--off" in args: r = J(w, "reel.json", {}) or {}; r.pop("grade", None); WJ(w, "reel.json", r); print("✅ صفر لمس — عيد cut"); return
        pr = J(w, "probe.json"); src = pr["video"]; hdr = pr["hdr"]; dur = _vinfo(src)["dur"]
    td = tempfile.mkdtemp(prefix="gr_"); smp = os.path.join(td, "s"); os.makedirs(smp); vf = _zscale_rgb() if hdr else "format=rgb24"
    sh(["ffmpeg", "-v", "error", "-i", src, "-vf", f"fps={min(1.0, 12 / max(dur, 1)):.4f},{vf}", "-q:v", "2", os.path.join(smp, "%05d.jpg")])
    sug, why = grade.suggest(smp)
    st = args[args.index("--set") + 1] if "--set" in args else None
    P = sug if st == "suggest" else (json.loads(st) if st else sug)
    cmpf = os.path.join(os.path.dirname(o) if studio else w, "grade.jpg"); fr = sorted(glob.glob(os.path.join(smp, "*.jpg")))
    if P and fr: grade.compare(fr[len(fr) // 2], P, cmpf)
    print("🔎 " + ("؛ ".join(why) if why else "ما فيه حاجة ماسة — الإضاءة والألوان تبقى مثل الأصل"))
    if P: print(f"   مقترح: {json.dumps(P, ensure_ascii=False)} · قبل|بعد: {cmpf} (افتحها — لو ما تحسّنت بوضوح، لا تطبّق)")
    if not st or not P: shutil.rmtree(td, ignore_errors=True); return
    if not studio:
        r = J(w, "reel.json", {}) or {}; r["grade"] = P; WJ(w, "reel.json", r); print("✅ انحفظ بـreel.json ← grade — عيد cut، واكتبه بـbrief.md (خروج عن الافتراضي + السبب)")
    else:
        raw = os.path.join(td, "f"); os.makedirs(raw)
        sh(["ffmpeg", "-v", "error", "-i", src, "-vf", vf, "-q:v", "2", "-y", os.path.join(raw, "%06d.jpg")])
        n = grade.apply(raw, P); _reencode(src, raw, o, vi); print(f"🎚️ {n} فريم ← {o} (استخدمه مصدر للمسار)")
    shutil.rmtree(td, ignore_errors=True)

def cmd_realign(w, args):
    """V5.1 — تفريغ دقيق: كل مقطع 4–6ث لحاله (توقيت كلمة دقيق + يكتب التكرار والتردد). بعد transcribe. ~15 دقيقة لفيديو دقيقتين"""
    if not os.path.exists(os.path.join(w, "words_full.json")) and os.path.exists(os.path.join(w, "words.json")):
        shutil.copy(os.path.join(w, "words.json"), os.path.join(w, "words_full.json"))
    sh([PY, os.path.join(ENGINE, "17_realign.py"), w])

def cmd_sync(w, args):
    """V5.5 — كل كلمة تبدأ على بداية صوتها الفعلي (بعد realign، قبل cleancut). sync <work> --check = يقيس الكابشن النهائي"""
    if "--check" not in args and "--no-align" not in args:          # V5.6: محاذاة دقيقة بالنموذج أولاً (لو مثبتة) ثم sync يضبط على بدايات الصوت
        subprocess.run([PY, os.path.join(ENGINE, "20_align.py"), w], env=env())
    sh([PY, os.path.join(ENGINE, "19_sync.py"), w] + [a for a in args if a != "--no-align"])

def cmd_cleancut(w, args):
    """V5.1 — القص النظيف المشدود (يطبّق مباشرة): سكتات قصيرة بين الجمل، تردد، تكرار بالغلط، كلمة مقطوعة، تصحيح، همهمة (تحقق صوتي).
    cleancut <work> [--style tight|natural] ← بعدها regroup بالمعنى ثم captions ثم cut"""
    sh([PY, os.path.join(ENGINE, "14_cleancut.py"), w] + args)

def cmd_analyze(w, args):
    """Hoss V5 — التحليل الشامل للمخرج (16_analyze.py). بعد init، وعيده بعد التفريغ"""
    sh([PY, os.path.join(ENGINE, "16_analyze.py"), w] + args)

def cmd_find(w, args):
    """Hoss V5 — بحث بالكتالوج: find - <كلمة...>"""
    sh([PY, os.path.join(os.path.dirname(ENGINE), "catalog", "find.py")] + args)

def cmd_joins(w):
    """V1.9.1: يقارن كل نقطة قص بالأصل — تفريغ الأصل المتصل (±2.2 ث) مقابل تفريغ النسخة المقصوصة. أي كلمة ناقصة أو مقطوعة ← رجّع الحدود."""
    k = J(w, "cut.json")["keep"]; A = os.path.join(w, "a.wav"); t = os.path.join(w, ".jc"); os.makedirs(t, exist_ok=True)
    e = env(); wb = e.get("WHISPER_BIN", "whisper-cli"); model = e.get("WHISPER_MODEL", "")
    def tr(f): return " ".join(subprocess.run([wb, "-m", model, "-l", "ar", "-nt", "-f", f], capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout.split())
    for (a, b), (c, d) in zip(k, k[1:]):
        x0, y1 = max(a, b - 2.2), min(d, c + 2.2)
        subprocess.run(["ffmpeg", "-v", "error", "-i", A, "-filter_complex", f"[0]atrim={x0:.3f}:{b:.3f},asetpts=N/SR/TB[x];[0]atrim={c:.3f}:{y1:.3f},asetpts=N/SR/TB[y];[x][y]concat=n=2:v=0:a=1",
                        "-ar", "16000", "-ac", "1", "-y", os.path.join(t, "j.wav")], stdin=subprocess.DEVNULL)
        subprocess.run(["ffmpeg", "-v", "error", "-i", A, "-af", f"atrim={x0:.3f}:{y1:.3f}", "-ar", "16000", "-ac", "1", "-y", os.path.join(t, "o.wav")], stdin=subprocess.DEVNULL)
        print(f"[{b:.2f}→{c:.2f} · {c-b:.2f}ث]\n  قص: {tr(os.path.join(t, 'j.wav'))}\n  أصل: {tr(os.path.join(t, 'o.wav'))}", flush=True)
    shutil.rmtree(t, ignore_errors=True)

def _fonts_lib():
    """V5.6: مكتبة الخطوط العربية (fonts/fonts.json بجذر البلاقن)"""
    root = os.path.abspath(os.path.join(ENGINE, "..", "..", "..", "fonts"))
    try: return root, json.load(open(os.path.join(root, "fonts.json"), encoding="utf-8"))
    except Exception: return root, []

USER_FONT_DIRS = [os.path.expanduser("~/.konhub-editor-ai/fonts"), os.path.expanduser("~/Library/Fonts"), "/Library/Fonts",
                  os.path.expanduser("~/.local/share/fonts"), os.path.expanduser("~/.fonts")]

def _user_font_files(fam):
    """خطوط المستخدم الخاصة (أي خط ما يجي مع الأداة): ملفات اسمها فيه اسم الخط بـ~/.konhub-editor-ai/fonts أو مجلدات خطوط الجهاز"""
    import glob as _g
    key = re.sub(r"[\s_-]", "", fam.lower()); out = []
    for d in USER_FONT_DIRS:
        for p in _g.glob(os.path.join(d, "**", "*"), recursive=True):
            if p.lower().endswith((".otf", ".ttf")) and key in re.sub(r"[\s_-]", "", os.path.basename(p).lower()): out.append(p)
    return sorted(set(out))

def _apply_font(w):
    """theme.json ← font (أي خط من المكتبة: Cairo · Tajawal · Almarai · Lalezar …) ← ينسخ ملفاته ويحقن @font-face بـcompose.html"""
    import glob as _g
    th = J(w, "theme.json", {}) or {}; fam = th.get("font")
    if not fam or fam == "Cairo": return
    root, lib = _fonts_lib(); f = next((x for x in lib if x["family"].lower() == fam.lower()), None)
    if f:
        pat = f["files"] if "*" in f["files"] else _g.escape(f["files"]); files = sorted(_g.glob(os.path.join(root, "arabic", pat)))
    else:
        files = _user_font_files(fam); f = {"family": fam}
        if files: print(f"🔤 خط خاص بالمستخدم: {fam} ({len(files)} ملف)")
    if not files:
        print(f"⚠️ الخط «{fam}» مو موجود — حط ملفاته بـ~/.konhub-editor-ai/fonts/ — يرجع للخط الافتراضي Cairo")
        th["font"] = "Cairo"; WJ(w, "theme.json", th); return
    os.makedirs(os.path.join(w, "fonts"), exist_ok=True); faces = []
    for fp in files:
        nm = os.path.basename(fp).replace("[", "_").replace("]", "_").replace(",", "_"); shutil.copy(fp, os.path.join(w, "fonts", nm))
        b = os.path.basename(fp); wt = "100 900" if "wght" in b else next((v for k, v in (("Black", "900"), ("ExtraBold", "800"), ("SemiBold", "600"), ("Bold", "700"), ("Medium", "500"), ("ExtraLight", "200"), ("Light", "300"), ("Thin", "100")) if k in b), "400")
        faces.append(f"@font-face{{font-family:'{f['family']}';font-weight:{wt};src:url(fonts/{nm});}}")
    cp = os.path.join(w, "compose.html"); html = open(cp, encoding="utf-8").read()
    html = re.sub(r"<style id=\"hossfont\">.*?</style>", "", html, flags=re.S)
    html = html.replace("<style>", f"<style id=\"hossfont\">{''.join(faces)}</style><style>", 1)
    open(cp, "w", encoding="utf-8").write(html); print(f"🔤 الخط: {f['family']} ({len(files)} ملف)")

def cmd_band(w, rest):
    """V5.6: قالب kevs «شريط المتحدث تحت + مسرح موشن فوق» (pro/split/split.py) — band.json بمجلد الشغل"""
    plan = rest[0] if rest and rest[0].endswith(".json") else os.path.join(w, "band.json")
    sh(["python3", os.path.abspath(os.path.join(ENGINE, "..", "..", "..", "pro", "split", "split.py")), plan] + [x for x in rest if not x.endswith(".json")])

def cmd_fx36(w, rest):
    """V5.6: واحد من الـ36 مؤثر على مقطع من الفيديو: fx36 <work> <video> <effect> <start> <dur> [--word ..]"""
    _look_env(w)
    sh(["python3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "fx36.py")] + rest)

def _look_env(w):
    """🎨 Konhub Look للمحركات الخارجية (fx36 · facecam): ألوان الفيديو/الثيم ← KONHUB_LOOK (إلا لو محددة)"""
    if os.environ.get("KONHUB_LOOK"): return
    th = (J(w, "theme.json", {}) or {}) if (w and os.path.isdir(w)) else {}
    pal = {k: th[k] for k in ("acc", "acc2", "bg", "ink", "surface") if isinstance(th.get(k), str) and th[k].startswith("#")}
    os.environ["KONHUB_LOOK"] = json.dumps(pal) if pal else (th.get("look") or "night")

def cmd_style(w, rest):
    """V5.6: قوالب Novitckii المفعّلة (11 أسلوب): style <work> <name> <spec.json>
    names: split-screen explainer storytelling ranking-list behind-the-person trial-reels orbit-reel picture-stack scene-switch shape-shift visual-notes
    الكلمات من caps.json حق Hoss (بزمن الفيديو المقصوص) — بلا Groq. العربي: Cairo + RTL تلقائي."""
    if len(rest) < 2: sys.exit(cmd_style.__doc__)
    nv = os.path.abspath(os.path.join(ENGINE, "..", "..", "..", "pro", "novitckii"))
    e = env(); e.setdefault("HOSS_WORDS", os.path.join(w, "caps.json")); e.setdefault("HOSS_HF", "hyperframes@0.8.159")
    if e.get("CHROME_PATH"): e.setdefault("HYPERFRAMES_BROWSER_PATH", e["CHROME_PATH"])
    py = os.path.join(nv, "kit", ".venv", "bin", "python")
    sh([py if os.path.exists(py) else "python3", os.path.join(nv, "skills", rest[0], "build.py"), os.path.abspath(rest[1])], env=e)

def _refresh_engine(w):
    """V5.6: تحديثات المحرك توصل لمجلدات الشغل القديمة (كانت تنسخ مرة وحدة عند البداية بس)"""
    fs = ["motion-kit.js", "hoss.js", "blocks.js", "split.js", "mblur.js", "hlayer.js", "compose.base.html"]
    hs = hashlib.md5(b"".join(open(os.path.join(ENGINE, f), "rb").read() for f in fs if os.path.exists(os.path.join(ENGINE, f)))).hexdigest()
    hp = os.path.join(w, ".engine_hash")
    if os.path.exists(hp) and open(hp).read().strip() == hs: return
    for f in fs[:-1]:
        if os.path.exists(os.path.join(ENGINE, f)): shutil.copy(os.path.join(ENGINE, f), w)
    shutil.copy(os.path.join(ENGINE, "compose.base.html"), os.path.join(w, "compose.html"))
    os.makedirs(os.path.join(w, "fonts"), exist_ok=True)
    for f in os.listdir(os.path.join(ENGINE, "fonts")): shutil.copy(os.path.join(ENGINE, "fonts", f), os.path.join(w, "fonts"))
    open(hp, "w").write(hs); print("🔄 تحدّثت ملفات المحرك بمجلد الشغل")

def _apply_guideline(w):
    """قيم المحرّك من الـGuideline (identity.json ← engine): font · caption · sfxGain · colors — بس لو reel.json/theme.json ما حددوها"""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import guideline as _gl; e = _gl.engine_defaults()
    except Exception: e = {}
    if not e: return
    reel = J(w, "reel.json", {}) or {}; th = J(w, "theme.json", {}) or {}; ch = False
    if e.get("caption") and not (reel.get("caption") or {}).get("style"):
        reel["caption"] = {**e["caption"], **(reel.get("caption") or {})}; ch = True
    if "sfxGain" in e and "sfxGain" not in reel: reel["sfxGain"] = e["sfxGain"]; ch = True
    if e.get("colors") and not reel.get("colors"): reel["colors"] = e["colors"]; ch = True
    if ch: WJ(w, "reel.json", reel)
    if e.get("font") and th.get("font") in (None, "Cairo") and not th.get("_fontLocked"):
        th["font"] = e["font"]; WJ(w, "theme.json", th)
    print("📘 Guideline: " + " · ".join(f"{k}={v}" for k, v in e.items() if k != "notes"))

def cmd_config(w):
    _refresh_engine(w)
    _apply_guideline(w)
    _apply_font(w)                                                   # V5.6: خط الثيم من المكتبة
    reel = J(w, "reel.json", {}); probe = J(w, "probe.json")
    th0 = J(w, "theme.json", {}) or {}
    if not (th0.get("sdr") and th0.get("acc") and th0.get("bg")):
        print("ℹ️ ما فيه ألوان مختارة — أطبّق أول خيار من palette تلقائياً (غيّرها بـpalette --pick N أو reel.json ← colors أو الـGuideline)")
        cmd_palette(w, ["--pick", "1"]); th0 = J(w, "theme.json", {}) or {}
    reel["white"] = "#BFBFBF" if probe["hdr"] else "#FFFFFF"
    if reel.get("cover") and reel["cover"].get("y") is None:      # V1.9: مكان الوجه بلحظة الكوفر ← العنوان يتحط بعيد عنه تلقائياً
        fb = _cover_face(w, probe)
        if fb: reel["cover"]["face"] = fb
    # V4: تخطيطات تحتاج قص الشخص (headout · cutout · behind) ← 13_matte.py تلقائياً لو behind.json ناقص أو نوافذه تغيّرت
    def _lay(m): return (m.get("layout", "card") if isinstance(m, dict) else (m[2] if len(m) > 2 else "card"))
    want_h = [list(p) for p, m in zip(_mot(reel), reel.get("motion", []) or []) if _lay(m) == "headout"]
    want_c = [list(p) for p, m in zip(_mot(reel), reel.get("motion", []) or []) if _lay(m) == "cutout"]
    want_b = len([m for m in reel.get("motion", []) or [] if _lay(m) == "behind"]) + len(reel.get("behind", []) or [])
    bj = J(w, "behind.json", None)
    if want_h or want_c or want_b:
        stale = (not bj) or [list(map(float, x)) for x in bj.get("headouts", [])] != want_h or [list(map(float, x)) for x in bj.get("cutouts", [])] != want_c or len(bj.get("lines", [])) != want_b
        if stale:
            print("✂️ التخطيط يحتاج قص الشخص — أشغّل 13_matte.py (القديم ينعاد استخدامه)")
            sh([PY, os.path.join(ENGINE, "13_matte.py"), w])
    elif bj and (bj.get("headouts") or bj.get("cutouts") or bj.get("lines")):
        bj.update({"headouts": [], "cutouts": [], "lines": []}); WJ(w, "behind.json", bj)   # ما عاد فيه نوافذ تحتاج القص
    mw = sorted(_mot(reel))                                            # V4: قواعد المخرج للنوافذ
    for (a1, b1), (a2, b2) in zip(mw, mw[1:]):
        if 0 < a2 - b1 < 1.2: print(f"⚠️ بين نافذة {a1}-{b1} و{a2}-{b2} {a2-b1:.2f}ث بس — الوجه يرمش والانتقال يمرّ بأسفل الشاشة. ادمجهم (خلّ {a2}={b1}) أو بعّدهم ≥ 1.2ث")
    for a, b in mw:
        if b - a < 2: print(f"⚠️ نافذة {a}-{b} أقل من ثانيتين — رمشة؛ طوّلها أو شيلها")
    for h in reel.get("html", []) or []:                               # V3: مشهد HTML باللوحة يحتاج نافذة موشن (الكرت ينزل والكابشن يختفي)
        if h.get("box", "panel") == "panel" and not any(a <= h["s"] + 0.05 and h["e"] - 0.05 <= b for a, b in _mot(reel)):
            print(f"⚠️ مشهد HTML «{h['id']}» باللوحة ({h['s']}–{h['e']}) بدون نافذة motion تغطيه — أضف [{h['s']}, {h['e']}] لـmotion ثم layout")
    open(os.path.join(w, "reel.js"), "w", encoding="utf-8").write("window.REEL=" + json.dumps(reel, ensure_ascii=False) + ";")
    th = J(w, "theme.json", {}) or {}
    th["capStyle"] = (reel.get("caption") or {}).get("style") or "card"; th["hookZoom"] = 0   # الستايل من reel.json (الـGuideline أو المخرج) — الافتراضي ستايل المحرّك الأصلي
    WJ(w, "theme.json", th)
    if not os.path.exists(os.path.join(w, "shift.js")): open(os.path.join(w, "shift.js"), "w").write("window.SHIFT={};")
    print(f"✅ reel.js · كابشن {th['capStyle']} · {(reel.get('caption') or {}).get('maxLines',2)} سطر · موشن {len(reel.get('motion',[]))} نافذة · كفر {'نعم' if reel.get('cover') else 'لا'}")

def _node(script, *a):
    sh(["node", os.path.join(ENGINE, script), *a], cwd=w_global)

def cmd_preview(w, ts):
    cmd_config(w)
    shutil.rmtree(os.path.join(w, "prev"), ignore_errors=True)
    for f in ("ad-final.mp4",):
        if os.path.exists(os.path.join(w, f)): os.remove(os.path.join(w, f))
    if (J(w, "reel.json", {}) or {}).get("html"):                      # V3: طبقة HTML ← بس الفريمات اللي تحتاجها المعاينة
        sh(["node", os.path.join(ENGINE, "12_html_layer.js"), w, "--at", *ts], env=env())
    sh(["node", os.path.join(ENGINE, "04_render_frames.js"), w, "preview", *ts], stdout=subprocess.DEVNULL)
    sh(["bash", os.path.join(ENGINE, "07_contact_sheet.sh"), w, os.path.join(w, "sheet.jpg"), *ts], stdout=subprocess.DEVNULL)
    print(f"→ {os.path.join(w,'sheet.jpg')}  (لقطات HDR تبان باهتة بالمعاينة — طبيعي، الملف النهائي موسوم HDR)" if J(w,'probe.json')['hdr'] else f"→ {os.path.join(w,'sheet.jpg')}")

def cmd_check(w):
    import numpy as np
    reel = J(w, "reel.json", {}); bad = 0; low = 0
    import re
    p = os.path.join(w, "shift.js"); crops = []
    if os.path.exists(p):
        m = re.search(r"window\.CROPTOP=(\[.*?\]);", open(p).read()); crops = json.loads(m.group(1)) if m else []
    sc = CARD["w"] / 1080
    cardw = set(_mot(reel, ("card",)))
    for n, (a, b) in enumerate(_mot(reel)):
        if (a, b) not in cardw: continue                               # V4: فحص الرأس داخل الكرت بس لتخطيط card
        ct = crops[n] if n < len(crops) else 0
        for i, top, cy, chin in _heads(w, a + 0.6, b, 6):
            if top < ct - 25 and ct > 0: bad += 1                      # الرأس انقص من فوق الكرت (لو القص من أعلى الكادر = حد المصدر نفسه)
            if CARD["y"] + (cy - ct) * sc > LOWQ: low += 1             # الوجه بالربع الأخير
    print(("✅ الرأس كامل داخل الكرت بكل اللقطات" if not bad else f"❌ {bad} لقطة الرأس مقصوص من فوق") + " · " +
          ("✅ الوجه ما نزل للربع الأخير" if not low else f"⚠️ {low} لقطة الوجه بالربع الأخير"))
    r = subprocess.run(["node", os.path.join(ENGINE, "08_safe_check.js"), w], capture_output=True, text=True, env=env())
    print("\n".join(l for l in r.stdout.splitlines() if l.startswith(("✅", "❌", "⚠️"))))
    return bad == 0 and r.returncode == 0



def _is_cinematic(video):
    with open(video, "rb") as fh:
        head = fh.read(16_000_000); fh.seek(max(0, os.path.getsize(video) - 16_000_000)); tail = fh.read()
    return b"cinematic-video" in head or b"cinematic-video" in tail

def _hevc_nals(d):
    idx = []; i = 0
    while True:
        j = d.find(b"\x00\x00\x01", i)
        if j < 0: break
        idx.append(j - 1 if j > 0 and d[j-1] == 0 else j); i = j + 3
    return [d[s_:(idx[k+1] if k + 1 < len(idx) else len(d))] for k, s_ in enumerate(idx)]

def _nal_info(n):
    k = n.find(b"\x00\x00\x01") + 3; t = (n[k] >> 1) & 0x3f
    return t, (n[k+2] if len(n) > k + 2 else None), k

def _sei_uuid(n, k):
    """UUID رسالة SEI نوع 5 (يتعامل مع أحجام > 255)"""
    i = k + 2
    while n[i] == 0xFF: i += 1
    i += 1
    while n[i] == 0xFF: i += 1
    i += 1
    return n[i:i+16]

APPLE_UUID = bytes.fromhex("47564adc5c4c433f94efc5113cd143a8")
X265_UUID = bytes.fromhex("2ca2de09b51747dbbb55a4fe7fc2fc4e")

def _finish_like_source(w, probe, outp, keep=None):
    """⛔ V2.4 — السبب الحقيقي لسطوع الوجه (اتأكد بتجربة المستخدم على جواله: A=D):
    فيديو الآيفون داخله رسائل SEI عند كل keyframe (كل ثانية تقريباً):
      • 148 Ambient Viewing Environment (إضاءة المكان وقت التصوير — الجوال يضبط سطوع العرض منها)
      • 5 رسالة أبل الخاصة (UUID 47564adc…)
    إعادة التصدير كانت تمسحها ← الجوال يعرض الفيديو بسطوعه الكامل (الوجه يطلع أسطع، وبالسوشال أكثر).
    هنا ننسخها من الأصل لكل keyframe بالناتج (حسب الوقت المقابل بالأصل) + نشيل رسائل x265 + ننقل Dolby Vision + صندوق amve.
    يشتغل تلقائياً لأي فيديو HEVC/HDR فيه هالرسائل (آيفون، كاميرات فيها mastering/CLL)."""
    import bisect
    src = probe["video"]
    codec = out(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=codec_name", "-of", "csv=p=0", src]).strip().split(",")[0]
    if codec != "hevc": return
    d = os.path.join(w, ".fin"); os.makedirs(d, exist_ok=True)
    sh(["ffmpeg", "-v", "error", "-i", src, "-c:v", "copy", "-bsf:v", "hevc_mp4toannexb", "-f", "hevc", "-y", f"{d}/src.hevc"])
    sn = _hevc_nals(open(f"{d}/src.hevc", "rb").read())
    # رسائل الأصل مجمّعة لكل keyframe (بترتيب الفك = ترتيب وقت الـkeyframes)
    KEEP = (148, 137, 144)
    groups, cur = [], []
    for n in sn:
        t, p, k = _nal_info(n)
        if t == 39 and (p in KEEP or (p == 5 and _sei_uuid(n, k) == APPLE_UUID)): cur.append(n if n.startswith(b"\x00\x00\x00\x01") else b"\x00" + n)
        elif 16 <= t <= 21 and n[k+2] >> 7:
            groups.append(cur); cur = []
    kpts = sorted(float(x.split(",")[0]) for x in out(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts_time,flags", "-of", "csv=p=0", src]).split() if x.endswith("K") or x.endswith("K_") or ",K" in x)
    have_sei = any(groups)
    sd = out(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream_side_data=side_data_type", "-of", "csv=p=0", src])
    has_dv = "DOVI" in sd
    if not have_sei and not has_dv: shutil.rmtree(d, ignore_errors=True); return
    keep = keep or J(w, "cut.json")["keep"]; tot = sum(b_ - a for a, b_ in keep)
    fr = out(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", outp]).strip().split(",")[0]
    FPS = (lambda a, b=1: float(a) / float(b))(*fr.split("/")) if fr else 30.0
    def src_time(t):
        t = min(t, tot - 1e-3); acc = 0
        for a, b_ in keep:
            if t < acc + (b_ - a): return a + (t - acc)
            acc += b_ - a
        return keep[-1][1]
    sh(["ffmpeg", "-v", "error", "-i", outp, "-c:v", "copy", "-bsf:v", "hevc_mp4toannexb", "-f", "hevc", "-y", f"{d}/out.hevc"])
    sh(["ffmpeg", "-v", "error", "-i", outp, "-vn", "-c:a", "copy", "-y", f"{d}/a.m4a"])
    okpts = sorted(float(x.split(",")[0]) for x in out(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts_time,flags", "-of", "csv=p=0", outp]).split() if ",K" in x)
    on = _hevc_nals(open(f"{d}/out.hevc", "rb").read()); res = []; ki = 0; tagged = 0
    for n in on:
        t, p, k = _nal_info(n)
        if t == 39 and (p == 147 or (p == 5 and _sei_uuid(n, k) != APPLE_UUID)): continue      # رسائل x265
        if have_sei and 16 <= t <= 21 and n[k+2] >> 7:
            ts = src_time(okpts[min(ki, len(okpts) - 1)]); gi = max(0, bisect.bisect_right(kpts, ts + 1e-4) - 1)
            g = groups[min(gi, len(groups) - 1)] or next((x for x in groups if x), [])
            res.extend(g); ki += 1; tagged += bool(g)
        res.append(n)
    open(f"{d}/sei.hevc", "wb").write(b"".join(res))
    vin = f"{d}/sei.hevc"
    DV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bin", "linux-x64", "dovi_tool"); MB = shutil.which("MP4Box")
    if not MB: print("⚠️ MP4Box ناقص (apt install gpac) — ما قدرت أرجّع رسائل أبل؛ الفيديو ممكن يطلع أسطع بالجوال"); shutil.rmtree(d, ignore_errors=True); return
    n_out = len(okpts) and int(out(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", outp]).strip().split(",")[0])
    if has_dv and os.path.exists(DV):
        subprocess.run([DV, "extract-rpu", f"{d}/src.hevc", "-o", f"{d}/src_rpu.bin"], capture_output=True)
        pts = sorted(float(x) for x in out(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts_time", "-of", "csv=p=0", src]).split() if x.strip())
        rp = [b"\x00\x00\x00\x01" + x for x in open(f"{d}/src_rpu.bin", "rb").read().split(b"\x00\x00\x00\x01")[1:]]
        if len(rp) == len(pts):
            open(f"{d}/out_rpu.bin", "wb").write(b"".join(rp[max(0, bisect.bisect_right(pts, src_time(i / FPS) + 1e-4) - 1)] for i in range(n_out)))
            subprocess.run([DV, "inject-rpu", "-i", vin, "--rpu-in", f"{d}/out_rpu.bin", "-o", f"{d}/dv.hevc"], capture_output=True)
            if os.path.exists(f"{d}/dv.hevc"): vin = f"{d}/dv.hevc"
    tmp = f"{d}/final.mp4"
    add = f"{vin}:fps={FPS:g}" + (":dvp=8.4" if vin.endswith("dv.hevc") else "")
    subprocess.run([MB, "-add", add, "-add", f"{d}/a.m4a", "-new", tmp], capture_output=True)
    chk = out(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames:stream_side_data=side_data_type", "-of", "csv=p=0", tmp])
    if str(n_out) in chk:
        shutil.move(tmp, outp)
        print(f"✅ مثل الأصل: رسائل أبل (إضاءة المشاهدة) على {tagged} keyframe" + (" · Dolby Vision" if "DOVI" in chk else ""))
    else: print("⚠️ ما قدرت أرجّع رسائل الأصل — الملف بدونها")
    shutil.rmtree(d, ignore_errors=True)

ENC_CRF, ENC_PRESET, ENC_CHUNK = "14.6", "medium", 300        # ← references/technical.md «سرعة بلا نقص جودة»: medium بـ14.6 ≥ slow بـ15 (PSNR وSSIM)
VENC = ["-c:v", "libx264", "-preset", ENC_PRESET, "-profile:v", "high", "-crf", ENC_CRF, "-maxrate", "25M", "-bufsize", "50M",
        "-g", "60", "-bf", "2", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv"]   # auto.py endcard يستخدم نفسها عشان اللصق

def _encode_chunks(w, folder, n, fs, fd, venc, outp):
    """⚡ V1.10 — ترميز على قطع 10 ثواني، كل قطعة محفوظة ببصمة فريماتها. تعديل صغير = القطع اللي تغيّرت بس تنرمز من جديد، والباقي ينسخ بايت ببايت.
    القطع تبدأ بفريم أساسي (نفس -g 60)، فاللصق بلا إعادة ترميز وبلا فريم زايد أو ناقص (يتأكد من العدد)."""
    from concurrent.futures import ThreadPoolExecutor
    cd = os.path.join(w, "enc"); os.makedirs(cd, exist_ok=True); parts = []; todo = []
    conv = "scale=in_range=pc:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p"
    for a in range(0, n, ENC_CHUNK):
        m = min(ENC_CHUNK, n - a); t0 = a / 30
        vf = (f"setpts=PTS+{t0:.6f}/TB,fade=t=out:st={fs}:d={fd},setpts=PTS-{t0:.6f}/TB," if (a + m) / 30 > fs else "") + conv
        h = hashlib.sha1(json.dumps([vf, venc, m]).encode())
        for i in range(a, a + m):
            with open(os.path.join(folder, f"{i:05d}.jpg"), "rb") as fh: h.update(hashlib.sha1(fh.read()).digest())
        f = os.path.join(cd, h.hexdigest() + ".mp4"); parts.append(f)
        if not os.path.exists(f) and f not in [x[-1] for x in todo]: todo.append((a, m, vf, f))
    par = max(1, (os.cpu_count() or 2) // 6)                         # x264 يستغل ~6 معالجات للقطعة؛ الأجهزة الأكبر ترمز أكثر من قطعة مع بعض
    def one(x):
        a, m, vf, f = x
        sh(["ffmpeg", "-v", "error", "-framerate", "30", "-start_number", str(a), "-i", os.path.join(folder, "%05d.jpg"), "-frames:v", str(m), "-vf", vf, *venc,
            "-video_track_timescale", "15360", "-y", f + ".part.mp4"]); os.replace(f + ".part.mp4", f)
    with ThreadPoolExecutor(par) as P: list(P.map(one, todo))
    lst = os.path.join(cd, "list.txt"); open(lst, "w").write("".join(f"file '{os.path.basename(p)}'\n" for p in parts))
    sh(["ffmpeg", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-video_track_timescale", "15360", "-y", outp])
    got = int(out(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", outp]).strip().strip(",") or 0)
    if got != n: sys.exit(f"❌ عدد الفريمات بعد اللصق {got} مو {n}")
    old = sorted((p for p in glob.glob(os.path.join(cd, "*.mp4")) if p not in parts), key=os.path.getmtime)
    for p in old[:-2 * len(parts)] if len(old) > 2 * len(parts) else []: os.remove(p)      # نحتفظ بآخر نسختين (للتراجع السريع) ونمسح الأقدم
    print(f"⚡ الترميز: {len(todo)} قطعة جديدة من {len(parts)}", flush=True)

def _draft(w):
    """معاينة فيديو سريعة (720×1280 · 15 فريم) — لمراجعة السكيل الداخلية قبل الرندر النهائي. ما ترسل للمستخدم."""
    sh(["node", os.path.join(ENGINE, "04_render_frames.js"), w, "draft"], stdout=subprocess.DEVNULL)
    o = os.path.join(w, "draft.mp4")
    sh(["ffmpeg", "-v", "error", "-framerate", "15", "-i", os.path.join(w, "draft", "%05d.jpg"), "-i", os.path.join(w, "speech.wav"), "-i", os.path.join(w, "sfx.wav"),
        "-filter_complex", "[0:v]scale=720:1280:in_range=pc:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709,format=yuv420p[v];[1:a]apad=pad_dur=2[s];[s][2:a]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]",
        "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-shortest", "-movflags", "+faststart", "-y", o])
    shutil.rmtree(os.path.join(w, "draft"), ignore_errors=True)
    print(f"✅ {o} — للمراجعة الداخلية بس (ما ترسل للمستخدم)")

def cmd_render(w, force):
    probe = J(w, "probe.json"); reel = J(w, "reel.json", {}); hdr = probe["hdr"]
    cmd_config(w)
    sfx = J(w, "sfx.json", {}); sfx["outro"] = 0.8; WJ(w, "sfx.json", sfx)
    sh([PY, os.path.join(ENGINE, "05_sfx.py"), w], stdout=subprocess.DEVNULL)
    if reel.get("html"):                                               # V3: طبقة HTML + GSAP قبل الرسم
        sh(["node", os.path.join(ENGINE, "12_html_layer.js"), w], env=env())           # ⚡ V1.10: يعيد المشهد اللي تغيّر بس (بصمة كاملة)
    if "--draft" in sys.argv: return _draft(w)
    a = ["node", os.path.join(ENGINE, "04_render_frames.js"), w, "all"] + (["--force"] if force else [])
    sh(a, stdout=subprocess.DEVNULL)
    ok = cmd_check(w)
    if not ok and "--anyway" not in sys.argv: sys.exit("❌ صلّح قبل التسليم (أو --anyway)")
    c = J(w, "caps.json"); dur = round(c["total"] + sfx["outro"], 3); fd = reel.get("endFade", 1.0); fs = max(0, dur - fd)
    bg = next((p for p in [os.path.join(w, f"{n}.{e}") for n in ("bg-audio", "bg", "music") for e in ("mp3", "m4a", "wav", "aac")] if os.path.exists(p)), None)
    if bg and reel.get("music") is not True:                           # V3 (المستخدم): موسيقى الخلفية بس لو طلبها بوضوح بهالمونتاج
        print(f"🔇 لقيت {os.path.basename(bg)} بس ما انضاف — الموسيقى بس لو المستخدم طلبها بوضوح (reel.json ← \"music\": true)"); bg = None
    mix = os.path.join(w, ".mix.wav")
    ins = ["-i", os.path.join(w, "speech.wav"), "-i", os.path.join(w, "sfx.wav")] + (["-stream_loop", "-1", "-i", bg] if bg else [])
    fc = "[0:a]apad=pad_dur=8[sp];[sp]asplit=2[v0][sc];"
    if bg: fc += f"[2:a]aresample=48000,volume=0.28,atrim=0:{dur}[m];[m][sc]sidechaincompress=threshold=0.035:ratio=9:attack=8:release=320[md];[v0][1:a][md]amix=inputs=3:duration=first:normalize=0[am]"
    else: fc += "[sc]anullsink;[v0][1:a]amix=inputs=2:duration=first:normalize=0[am]"
    fc += f";[am]atrim=0:{dur},asetpts=PTS-STARTPTS[ao]"
    sh(["ffmpeg", "-v", "error", *ins, "-filter_complex", fc, "-map", "[ao]", "-ac", "2", "-ar", "48000", "-y", mix])
    m = subprocess.run(["ffmpeg", "-hide_banner", "-i", mix, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    js = json.loads(m[m.rindex("{"):m.rindex("}")+1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
          f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    if "inf" in str(js.get("input_i")): ln = "anull"                    # V5.4: فيديو بلا صوت (عرض) — loudnorm يطيح على الصمت
    af = f"{ln},alimiter=limit=0.75:level=false,afade=t=out:st={fs}:d={fd},aresample=48000"
    name = reel.get("name") or "reel"; outp = os.path.join(w, f"{name}.mp4")
    if False: pass
    elif hdr:
        hdr_out = True
        # ⛔ V2.0.1 (إصلاح خلل الإضاءة — المستخدم): فريمات out/*.jpg يقراها ffmpeg كـ YUV بمصفوفة BT.601 (هذا معيار JPEG)،
        #    والكود القديم كان يعاملها كأنها BT.2020 (min=2020_ncl) ← الوجه والبشرة يطلعون أفتح بـ~3٪ وبالهايلايت أكثر، والألوان تنزاح.
        #    الحين: min=470bg (BT.601) ← BT.2020 — رحلة الذهاب والرجوع تطابق الأصل (فرق الإضاءة ≈ 0.08 من 1023).
        vf = f"fade=t=out:st={fs}:d={fd},zscale=min=470bg:rin=full:m=2020_ncl:r=limited:d=error_diffusion,format=yuv420p10le"
        tr = "arib-std-b67" if not probe.get("pq") else "smpte2084"
        venc = ["-c:v", "libx265", "-preset", "veryfast", "-crf", "23", "-tag:v", "hvc1",
                "-x265-params", f"log-level=error:keyint=30:min-keyint=30:open-gop=0:colorprim=bt2020:transfer={tr}:colormatrix=bt2020nc:range=limited:vbv-maxrate=2400:vbv-bufsize=4800",
                "-color_primaries", "bt2020", "-color_trc", tr, "-colorspace", "bt2020nc", "-color_range", "tv"]
    else:
        hdr_out = False
        # التحويل اللوني بـ_encode_chunks: scale=in_range=pc:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p"   # V2.0.1: JPEG = BT.601 صراحة
        # V1.3 — ملف رفع بجودة عالية لكل المنصات (كلها تعيد الضغط — الملف الضعيف ينضغط مرتين ويطيح)
        venc = VENC
    if hdr_out: vin, vopt = ["-framerate", "30", "-i", os.path.join(w, "out", "%05d.jpg")], ["-vf", vf, *venc]
    else:
        vonly = os.path.join(w, ".video.mp4"); _encode_chunks(w, os.path.join(w, "out"), round(dur * 30), fs, fd, venc, vonly)
        vin, vopt = ["-i", vonly], ["-c:v", "copy"]
    sh(["ffmpeg", "-v", "error", *vin, "-i", mix, "-map", "0:v", "-map", "1:a",
        *vopt, "-af", af, "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", "-shortest", "-y", outp])
    if hdr_out: _finish_like_source(w, probe, outp)
    else:   # V1.3: تاريخ التصوير والموقع وبيانات أبل من الأصل (بايت ببايت، بلا إعادة ترميز) — تطبيق الصور يحط الفيديو جنب الأصل
        r_ = subprocess.run([PY, os.path.join(os.path.dirname(os.path.abspath(__file__)), "social_meta.py"), probe["video"], outp], capture_output=True, text=True)
        if r_.stdout.strip(): print("🗂 " + r_.stdout.strip().splitlines()[-1])
    # V2.0.3: صندوق amve (إضاءة المكان وقت التصوير) — الآيفون يحدد سطوع العرض منه؛ بدونه الفيديو يتعرض أسطع من الأصل
    if hdr_out:
        r = subprocess.run([PY, os.path.join(os.path.dirname(os.path.abspath(__file__)), "amve.py"), probe["video"], outp], capture_output=True, text=True)
        if r.stdout.strip(): print("💡 " + r.stdout.strip())
    shutil.copy(outp, os.path.join(w, "ad-master.mp4"))
    subprocess.run([PY, os.path.join(ENGINE, "09_srt.py"), w, "ad-master"], capture_output=True)
    for ext in ("srt", "txt"):
        if os.path.exists(os.path.join(w, f"ad-master.{ext}")): shutil.move(os.path.join(w, f"ad-master.{ext}"), os.path.join(w, f"{name}.{ext}"))
    os.remove(os.path.join(w, "ad-master.mp4"))
    st = os.path.getsize(outp) / 1048576
    lo = subprocess.run(["ffmpeg", "-hide_banner", "-i", outp, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = ([l.split(":")[1].strip() for l in lo.splitlines() if l.strip().startswith("I:")] or ["?"])[-1]
    Pk = ([l.split(":")[1].strip() for l in lo.splitlines() if "Peak:" in l] or ["?"])[-1]
    subprocess.run([PY, os.path.join(ENGINE, "19_sync.py"), w, "--check"])   # V5.5: تقرير التزامن بكل رندر
    print(f"✅ {outp} · {dur:.1f} ث · {st:.1f} ميقا · {'HDR بإشارته الأصلية' if hdr_out else 'SDR'} · العلو {I} · الذروة {Pk}")

if __name__ == "__main__":
    if len(sys.argv) < 3: print(__doc__); sys.exit(1)
    c = sys.argv[1]
    if c == "init": cmd_init(sys.argv[2], os.path.abspath(sys.argv[3])); sys.exit()
    w = os.path.abspath(sys.argv[2]); w_global = w; rest = sys.argv[3:]
    {"transcribe": lambda: cmd_transcribe(w), "words": lambda: cmd_words(w), "regroup": lambda: cmd_regroup(w, rest),
     "captions": lambda: cmd_captions(w), "remove": lambda: cmd_remove(w, *rest[:2]), "silence": lambda: cmd_silence(w, *rest[:2]), "fillers": lambda: cmd_fillers(w, rest), "palette": lambda: cmd_palette(w, rest), "cut": lambda: cmd_cut(w),
     "zoom": lambda: cmd_zoom(w), "zoomplan": lambda: cmd_zoomplan(w), "layout": lambda: cmd_layout(w), "config": lambda: cmd_config(w),
     "preview": lambda: cmd_preview(w, rest), "check": lambda: cmd_check(w), "render": lambda: cmd_render(w, "--force" in rest), "split": lambda: cmd_split(w, rest), "listen": lambda: cmd_listen(w, *rest[:2]), "joins": lambda: cmd_joins(w), "retakes": lambda: cmd_retakes(w, rest), "correct": lambda: cmd_correct(w, rest), "inspect": lambda: cmd_inspect(w), "plan": lambda: cmd_plan(w), "matte": lambda: cmd_matte(w, rest), "ref": lambda: cmd_ref(w, rest), "export": lambda: cmd_export(w, rest), "analyze": lambda: cmd_analyze(w, rest), "find": lambda: cmd_find(w, rest), "finish": lambda: cmd_finish(rest), "clothes": lambda: cmd_clothes(rest), "grade": lambda: cmd_grade(w, rest), "realign": lambda: cmd_realign(w, rest), "cleancut": lambda: cmd_cleancut(w, rest), "sync": lambda: cmd_sync(w, rest), "band": lambda: cmd_band(w, rest), "fx36": lambda: cmd_fx36(w, rest), "style": lambda: cmd_style(w, rest)}[c]()
