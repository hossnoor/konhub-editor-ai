# -*- coding: utf-8 -*-
"""pro.py — محرّك Pro (Hoss V5.2): مؤثرات الكلام للكاميرا الاحترافية (facecammaxxing · Remotion + GSAP + Three.js) داخل مونتاج Hoss
الاستخدام (بعد cut — الكابشن والقص جاهزين):
    python3 pro.py <work> [pro.json] [--pick N] [--only-seg K] [--still]
pro.json (بمجلد الشغل):
  {"beats": [
     {"fx": "text-behind", "on": "مستفزة", "after": 0, "pre": 0.12, "dur": 2.6, "text": "مستفزة", "hideCaption": true},
     {"fx": "glass-graph", "on": "تسعين", "dur": 3.0, "text": "فاهمين الـUGC غلط", "from": 0, "to": 90, "hideCaption": true},
     {"fx": "lean-in", "on": "شح", "pre": 0.08, "dur": 1.2}
  ]}
  on = الكلمة اللي يبدأ عليها (من الكابشن بعد القص) · after = ابحث بعد هالثانية · pre = يبدأ قبل الكلمة بكم · dur = المدة
  باقي المفاتيح = خيارات المؤثر نفسه (← pro/facecam/SKILL.md · `fcm.py list`). "times": "auto" = بدايات كلمات النافذة.
الناتج: <work>/<name> Pro.mp4 — فيديو HDR: HDR بألوانه الأصلية بالضبط + بيانات الآيفون (المؤثرات تنرسم على الإشارة نفسها). --sdr للتحويل.
نوافذ موشن Hoss (كرت/شاشة كاملة/راس برّا…) تبقى مع Pro لو pro.json ← "keepMotion": true — امزجهم بالإخراج."""
import sys, os, json, re, subprocess, shutil, glob
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
FCM = os.path.join(ROOT, "pro", "facecam"); PYF = os.path.join(FCM, ".venv", "bin", "python")
w = os.path.abspath(sys.argv[1]); planf = next((a for a in sys.argv[2:] if a.endswith(".json")), os.path.join(w, "pro.json"))
J = lambda f, d=None: json.load(open(os.path.join(w, f), encoding="utf-8")) if os.path.exists(os.path.join(w, f)) else d
WJ = lambda f, o: json.dump(o, open(os.path.join(w, f), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
sh = lambda c, **k: subprocess.run(c, check=True, **k)
ENV = dict(os.environ)
for ln in open(os.path.expanduser("~/.konhub-editor-ai/env"), encoding="utf-8"):
    m = re.match(r'export (\w+)="?([^"]*)"?', ln.strip())
    if m: ENV[m.group(1)] = m.group(2)
ENV["FCM_BROWSER"] = ENV.get("CHROME_PATH", "")
FPS = 30
plan = json.load(open(planf, encoding="utf-8"))
caps = J("caps.json"); WS = [x for cd in caps["cards"] for x in cd["w"]]
nz = lambda s: re.sub(r"[ً-ْـ]", "", s or "").replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ة", "ه").replace("ى", "ي")
def word(t, after=0, nth=0):
    k = 0
    for x in WS:
        if x["s"] >= after - 0.01 and nz(t) in nz(x["t"]):
            if k == nth: return x
            k += 1
    sys.exit(f"❌ ما لقيت «{t}» بالكابشن بعد {after}ث")

# ── 1) نوافذ المؤثرات بزمن الناتج
beats = []
for b in plan["beats"]:
    x = word(b["on"], b.get("after", 0), b.get("nth", 0))
    s = round(x["s"] - b.get("pre", 0.07), 3)   # V5.5: الافتراضي يسبق الكلمة بفريمين
    e = round(s + b.get("dur", 2.5), 3)
    opts = {k: v for k, v in b.items() if k not in ("on", "after", "nth", "pre", "dur", "hideCaption")}
    if opts.get("times") == "auto": opts["times"] = [round(y["s"] - s, 3) for y in WS if s <= y["s"] < e]
    beats.append({"s": s, "e": e, "opts": opts, "hide": b.get("hideCaption", False), "on": b["on"]})
beats.sort(key=lambda b: b["s"])
segs = []
for b in beats:
    a, z = max(0, b["s"] - 0.35), min(caps["total"], b["e"] + 0.35)
    if segs and a <= segs[-1]["b"] + 0.6: segs[-1]["b"] = max(segs[-1]["b"], z); segs[-1]["beats"].append(b)
    else: segs.append({"a": a, "b": z, "beats": [b]})
print(f"🎬 Pro: {len(beats)} مؤثر بـ{len(segs)} مقطع")

# ── 2) نسخة SDR ثابتة من الفريمات النظيفة (بعد القص والملابس)
raw = os.path.join(w, "vfr_raw_hlg") if os.path.exists(os.path.join(w, "vfr_raw_hlg")) else os.path.join(w, "vfr_raw")
probe = J("probe_hdr.json") or J("probe.json"); hdr = probe.get("hdr")
MODE = "sdr" if ("--sdr" in sys.argv or not hdr) else "hdr"
# hdr (الافتراضي لفيديو الآيفون): المؤثرات تنرسم على إشارة HLG نفسها بلا أي تحويل لوني — الفيديو يطلع HDR بألوانه الأصلية
#   وبيانات الآيفون، والرسوم تنخفض لمستوى الأبيض المنتشر (hdrGfx 0.75). sdr: تحويل ثابت لـSDR (لما المصدر SDR أو بطلب)
sdr = os.path.join(w, "sdr" if MODE == "sdr" else "pframes"); n = len(glob.glob(os.path.join(raw, "*.jpg")))
TONE = ("format=gbrpf32le,zscale=pin=bt2020:tin=arib-std-b67:rin=full:min=gbr:p=bt2020:t=linear:m=gbr:r=full:npl=203,tonemap=mobius:param=0.3:desat=0,"
        "zscale=pin=bt2020:tin=linear:min=gbr:p=bt709:t=bt709:m=gbr:r=full,format=rgb24") if MODE == "sdr" and hdr else "format=rgb24"
if len(glob.glob(os.path.join(sdr, "*.jpg"))) != n:
    shutil.rmtree(sdr, ignore_errors=True); os.makedirs(sdr)
    print(f"🎨 تجهيز {n} فريم ({'SDR' if MODE == 'sdr' else 'إشارة HDR كما هي'})…", flush=True)
    if MODE == "hdr": shutil.copytree(raw, sdr, dirs_exist_ok=True)
    else: sh(["ffmpeg", "-v", "error", "-framerate", str(FPS), "-i", os.path.join(raw, "%05d.jpg"), "-vf", TONE, "-q:v", "2", "-y", os.path.join(sdr, "%05d.jpg")])
base_sdr = os.path.join(w, "sdr_base");
if not os.path.exists(base_sdr) or len(glob.glob(os.path.join(base_sdr, "*.jpg"))) != n:
    shutil.rmtree(base_sdr, ignore_errors=True); shutil.copytree(sdr, base_sdr)          # نسخة بلا مؤثرات (لإعادة مقطع)
# V1.3: كل تشغيل يبدأ من فريمات نظيفة — قبل: مؤثرات تشغيل قديم (مدة أطول/مكان ثاني) تبقى محروقة بالفريمات اللي برا المقطع الجديد
if "--still" not in sys.argv:
    if "--only-seg" in sys.argv:
        _k = int(sys.argv[sys.argv.index("--only-seg") + 1]); _sg = segs[_k]
        _rng = range(int(round(_sg["a"] * FPS)) + 1, min(n, int(round(_sg["b"] * FPS))) + 1)
    else: _rng = range(1, n + 1)
    for _i in _rng:
        _f = os.path.join(base_sdr, f"{_i:05d}.jpg")
        if os.path.exists(_f): shutil.copyfile(_f, os.path.join(sdr, f"{_i:05d}.jpg"))

# ── 3) كل مقطع: تتبّع ← خطة ← رندر Remotion ← فريماته ترجع مكانها
pro_dir = os.path.join(w, "pro"); os.makedirs(pro_dir, exist_ok=True)
only = int(sys.argv[sys.argv.index("--only-seg") + 1]) if "--only-seg" in sys.argv else None
for k, sg in enumerate(segs):
    if only is not None and k != only: continue
    i0 = int(round(sg["a"] * FPS)) + 1; i1 = min(n, int(round(sg["b"] * FPS)))
    cnt = i1 - i0 + 1; a0 = (i0 - 1) / FPS
    sd = os.path.join(pro_dir, f"s{k}"); os.makedirs(sd, exist_ok=True); clip = os.path.join(sd, "clip.mp4")
    sh(["ffmpeg", "-v", "error", "-framerate", str(FPS), "-start_number", str(i0), "-i", os.path.join(base_sdr, "%05d.jpg"), "-ss", f"{a0:.3f}", "-t", f"{cnt / FPS:.3f}",
        "-i", os.path.join(w, "speech.wav"), "-frames:v", str(cnt), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "12", "-preset", "veryfast",
        "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "aac", "-y", clip])
    job = os.path.join(sd, "job"); key = f"{i0}-{cnt}"; kf = os.path.join(sd, "range.txt")
    if os.path.exists(kf) and open(kf).read() != key: shutil.rmtree(job, ignore_errors=True)   # المقطع تغيّر ← تتبّع جديد
    open(kf, "w").write(key)
    if not os.path.exists(os.path.join(job, "track.json")):
        print(f"  ✂️ مقطع {k}: {sg['a']:.2f}–{sg['b']:.2f}ث · قص الشخص وتتبع الوجه…", flush=True)
        sh([PYF, os.path.join(FCM, "scripts", "track.py"), clip, job], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    eff = []
    for b in sg["beats"]:
        o = dict(b["opts"]); o["start"] = round(b["s"] - a0, 3); o["end"] = round(b["e"] - a0, 3)
        if "times" in o: o["times"] = [round(t, 3) for t in o["times"]]
        eff.append(o)
    pf = os.path.join(sd, "plan.json"); _th = J("theme.json", {}) or {}; _old = open(pf, encoding="utf-8").read() if os.path.exists(pf) else None; json.dump({"effects": eff, "look": plan.get("look") or ({k: _th[k] for k in ("acc", "acc2", "bg", "ink", "surface") if isinstance(_th.get(k), str) and _th[k].startswith("#")} or "night"), "font": plan.get("font") or _th.get("font"), "hdrGfx": plan.get("hdrGfx", 0.75) if MODE == "hdr" else None}, open(pf, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if _old is not None and open(pf, encoding="utf-8").read() != _old:          # V1.3: الخطة تغيّرت ← رندر جديد (قبل: يعيد استخدام القديم)
        for _o in glob.glob(os.path.join(sd, "out_*.mp4")): os.remove(_o)
    if "--still" in sys.argv:
        ts = ",".join(f"{(b['s'] - a0) + (b['e'] - b['s']) * f:.2f}" for b in sg["beats"] for f in (0.35, 0.7))
        sh(["node", os.path.join(FCM, "remotion", "render.mjs"), "--job", job, "--plan", pf, "--still", ts, "--out-dir", os.path.join(sd, "stills")], env=ENV, stdout=subprocess.DEVNULL)
        print(f"  🖼️ {sd}/stills"); continue
    print(f"  🎬 رندر مقطع {k} ({', '.join(e['fx'] for e in eff)})…", flush=True)
    # رندر على قطع ~2ث (كروم بلا GPU يفقد سياق WebGL بالرندر الطويل لمؤثرات Three.js) — كل قطعة فريماتها ترجع بمكانها
    CH = 60; got = []
    for c0 in range(0, cnt, CH):
        c1 = min(cnt, c0 + CH); out = os.path.join(sd, f"out_{c0:04d}.mp4")
        if not os.path.exists(out):
            for tr in range(3):
                r_ = subprocess.run(["node", os.path.join(FCM, "remotion", "render.mjs"), "--job", job, "--plan", pf, "--out", out, "--crf", "12", "--concurrency", "1",
                                     "--range", f"{c0 / FPS:.4f}-{c1 / FPS:.4f}"], env=ENV, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                if r_.returncode == 0 and os.path.exists(out): break
            else: sys.exit(f"❌ رندر مقطع {k} قطعة {c0} فشل 3 مرات")
        tmp = os.path.join(sd, "fr"); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
        sh(["ffmpeg", "-v", "error", "-i", out, "-vf", "scale=1080:1920:flags=lanczos,format=rgb24", "-frames:v", str(c1 - c0), "-q:v", "2", os.path.join(tmp, "%05d.jpg")])
        fs_ = sorted(glob.glob(os.path.join(tmp, "*.jpg")))
        for j, f in enumerate(fs_): shutil.copy(f, os.path.join(sdr, f"{i0 + c0 + j:05d}.jpg")); got.append(f)
    print(f"  ✅ مقطع {k}: {len(got)} فريم رجعت مكانها", flush=True)
if "--still" in sys.argv: sys.exit()

# ── 4) الشغل يصير SDR: الفريمات + الألوان + الكابشن يختفي وقت المؤثر اللي فيه نص + بلا زوم داخل المؤثرات
if not os.path.exists(os.path.join(w, "vfr_raw_hlg")): os.rename(os.path.join(w, "vfr_raw"), os.path.join(w, "vfr_raw_hlg"))
if os.path.islink(os.path.join(w, "vfr_raw")) or os.path.exists(os.path.join(w, "vfr_raw")):
    p_ = os.path.join(w, "vfr_raw"); os.unlink(p_) if os.path.islink(p_) else shutil.rmtree(p_)
os.symlink(sdr, os.path.join(w, "vfr_raw")); shutil.rmtree(os.path.join(w, "vfr"), ignore_errors=True)
if MODE == "sdr":
    if not J("probe_hdr.json"): WJ("probe_hdr.json", J("probe.json"))
    pr = J("probe.json"); pr["hdr"] = False; WJ("probe.json", pr)
r = J("reel.json"); cap = r.get("caption") or {}
if not plan.get("keepMotion"): r["motion"] = []; r.pop("html", None); r.pop("behind", None)   # Pro يستبدل نوافذ موشن Hoss
for f_ in ("hoss.js", "motion-kit.js", "blocks.js", "mblur.js", "hlayer.js"):                    # آخر نسخة من المحرّك
    src_ = os.path.join(HERE, "..", "engine", f_)
    if os.path.exists(src_): shutil.copy(src_, os.path.join(w, f_))
cap["hide"] = [[b["s"], b["e"]] for b in beats if b["hide"]]; r["caption"] = cap
r["name"] = (r.get("name") or "reel").replace(" Pro", "") + " Pro"; WJ("reel.json", r)
z = J("zoom.json", {"moves": []})
z["moves"] = [m for m in z["moves"] if m.get("why") != "رجوع قبل مؤثر Pro" and not any(b["s"] - 0.8 <= m["t"] <= b["e"] + 0.2 for b in beats)]
for b in beats: z["moves"].append({"t": round(b["s"] - 0.05, 2), "dur": 0, "to": 1.0, "why": "رجوع قبل مؤثر Pro"})
z["moves"].sort(key=lambda m: m["t"]); WJ("zoom.json", z)
S = os.path.join(HERE, "reel.py")
pick = sys.argv[sys.argv.index("--pick") + 1] if "--pick" in sys.argv else None
if pick and MODE == "sdr": sh([sys.executable, S, "palette", w, "--pick", pick], stdout=subprocess.DEVNULL)
for c in (["zoom", w, "--force"], ["config", w], ["render", w, "--force", "--anyway"] if "--anyway" in sys.argv else ["render", w, "--force"]):
    print("→ reel.py " + c[0], flush=True); sh([sys.executable, S] + c)
