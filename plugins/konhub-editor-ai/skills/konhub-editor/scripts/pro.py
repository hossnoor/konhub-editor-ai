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
import numpy as np
from PIL import Image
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
    # V1.4.1 — التوقيت بالكلمة مو بالثواني: أي قيمة فيها «@كلمة» (أو «@كلمة+0.1») تصير بداية صوت هالكلمة بالضبط (نسبة لبداية المؤثر).
    #   "at": "@كل|@كل|@كل" ← كل وحدة أول ظهور بعد اللي قبلها · "ai": "@AI" ← لحظة ما ينطق الكلمة، مو تقدير بالثواني
    cur = s - 0.01   # من بداية المؤثر (مو كلمته) — عشان «@كلمة» قبل الكلمة الأساسية داخل pre تنلقى
    def _resolve(v):
        nonlocal_cur = [cur]
        def one(tok):
            tok = tok.strip()
            if not tok.startswith("@"): return tok
            m = re.match(r"@(.+?)([+-][0-9.]+)?$", tok); y = word(m.group(1), nonlocal_cur[0]); nonlocal_cur[0] = y["s"] + 0.05
            return round(y["s"] - s + float(m.group(2) or 0), 3)
        if isinstance(v, str) and "@" in v:
            parts = [one(t) for t in v.split("|")]
            return parts[0] if len(parts) == 1 else "|".join(str(p) for p in parts)
        return v
    for k_ in list(opts): opts[k_] = _resolve(opts[k_])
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

def _match_lut(outs, bases, pre):
    """V1.3.1 — المقطع اللي رجع من رندر المؤثرات لازم ألوانه = ألوان باقي الفيديو. كروم يركّب الطبقات بفرق بسيط (~1–1.5 درجة)
    يبان كـ«قفزة إضاءة» وقت المؤثر. نقيسه على فريمات ما قبل المؤثر (بلا مؤثر ولا كاميرا) ونعكسه بجدول لكل قناة."""
    n = max(0, min(pre, len(outs), 8))
    if n < 2: return None
    X = [[], [], []]; Y = [[], [], []]
    for o_, b_ in list(zip(outs, bases))[1:n]:
        if not os.path.exists(b_): continue
        O = np.asarray(Image.open(o_).convert("RGB"), dtype=np.float32)[::4, ::4]; B = np.asarray(Image.open(b_).convert("RGB"), dtype=np.float32)[::4, ::4]
        if O.shape != B.shape: return None
        m = np.abs(O - B).max(axis=2) < 14
        for ch in range(3): X[ch].append(B[..., ch][m]); Y[ch].append(O[..., ch][m])
    if not X[0]: return None
    lut = np.zeros((3, 256), np.uint8); v = np.arange(256, dtype=np.float32); info = []
    for ch in range(3):
        x = np.concatenate(X[ch]); y = np.concatenate(Y[ch])
        if x.size < 5000: return None
        g, o = np.polyfit(x, y, 1)
        if abs(g - 1) > 0.06 or abs(o) > 10: return None                      # مو فرق ألوان بسيط — لا تلمس
        lut[ch] = np.clip(np.round((v - o) / g), 0, 255).astype(np.uint8); info.append(round(float(np.mean(y - x)), 2))
    print(f"  🎨 مطابقة ألوان المقطع مع الأصل (الفرق قبل التصحيح R/G/B: {info})", flush=True)
    return lut


def _behind_only(fxs):
    """effects that only draw BETWEEN the room and you (no camera, no grade, nothing over you) — read from the effect sources."""
    ok = set()
    for f_ in glob.glob(os.path.join(FCM, "remotion", "src", "effects", "*.tsx")):
        t_ = open(f_, encoding="utf-8").read()
        for m_ in re.finditer(r"export const (\w+): FxDef = \{(.*?)\n\};", t_, re.S):
            keys = set(re.findall(r"^  (\w+)\s*[:(]", m_.group(2), re.M))
            if "Behind" in keys and not keys - {"desc", "options", "Behind", "blur"}: ok.add(m_.group(1))
    idx = open(os.path.join(FCM, "remotion", "src", "effects", "index.tsx"), encoding="utf-8").read()
    names = {k for k, v in re.findall(r"'([\w-]+)':\s*(\w+),", idx) if v in ok}
    return all(x in names for x in fxs)

def _add_graphics(job, pairs):
    """V1.9.1 — you are never redrawn. حسام: «بحس الشخصية مقصوصة من الخلفية». The effect is rendered over the plain shot (noPerson);
    only what it ADDED (render − shot) goes onto the untouched frame, and less of it where the matte says you are.
    Every pixel without graphics stays exactly the camera's, so there is no edge line and no lifted shadow around you."""
    import cv2
    H, W = cv2.imread(pairs[0][1]).shape[:2]
    p_ = subprocess.Popen(["ffmpeg", "-v", "error", "-i", os.path.join(job, "matte.mkv"), "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE)
    M = np.zeros((H, W), np.uint8)
    for dst, base in pairs:
        b_ = p_.stdout.read(H * W)
        if len(b_) == H * W: M = np.frombuffer(b_, np.uint8).reshape(H, W)
        R = cv2.imread(dst); B = cv2.imread(base)
        diff = cv2.absdiff(R, B).max(axis=2); m_ = cv2.GaussianBlur(cv2.medianBlur(diff, 5), (0, 0), 5)
        on = np.clip((m_.astype(np.float32) - 1.6) / 3.0, 0, 1)                      # codec noise → 0, glow and glass → 1
        if on.max() <= 0: shutil.copyfile(base, dst); continue
        keep = (on * (1 - M.astype(np.float32) / 255))[..., None]
        ys, xs = np.where(keep[..., 0] > 0.004)
        if not len(ys): shutil.copyfile(base, dst); continue
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; r_ = (slice(y0, y1), slice(x0, x1))
        O = B.copy(); O[r_] = np.clip(B[r_] + (R[r_].astype(np.float32) - B[r_]) * keep[r_] + 0.5, 0, 255).astype(np.uint8)
        cv2.imwrite(dst, O, [cv2.IMWRITE_JPEG_QUALITY, 96])
    p_.stdout.close(); p_.wait()


def _person_fix(job, pairs):
    """V1.8.1 — while an effect is on, Remotion redraws you from person.webm (VP9 + alpha), and Chrome decodes that a few
    levels darker in the shadows (black shirt −6…−8) — حسام: «مع لقطات الموشن لون الفيديو يتغير». Measure the drift on your
    solid core (matte ≈ 1, no graphics over you) against the untouched frame and pull it back, only where you are."""
    import cv2
    mk = os.path.join(job, "matte.mkv")
    if not os.path.exists(mk) or not pairs: return 0
    H, W = cv2.imread(pairs[0][1]).shape[:2]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mk, "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    M = np.frombuffer(raw, np.uint8).reshape(-1, H, W)
    fixed = 0
    for dst, base, j in pairs:
        if j >= len(M) or not os.path.exists(base): continue
        O = cv2.imread(dst); B = cv2.imread(base); m = M[j]
        core = (m > 250)[::4, ::4]; o4 = O[::4, ::4].astype(np.int16); b4 = B[::4, ::4].astype(np.int16)
        ok = core & (np.abs(o4 - b4).max(axis=2) < 25)
        if ok.sum() < 2000: continue
        if np.abs(np.median((o4 - b4)[ok], axis=0)).max() < 1.5: continue      # no drift on this frame (person layer not drawn)
        lut = np.zeros((3, 256), np.uint8); v = np.arange(256, dtype=np.float32)
        for ch in range(3):
            x = b4[..., ch][ok].astype(np.float32); y = o4[..., ch][ok].astype(np.float32)
            g, o = np.polyfit(x, y, 1)
            if abs(g - 1) > 0.15 or abs(o) > 20: break
            lut[ch] = np.clip(np.round((v - o) / g), 0, 255).astype(np.uint8)
        else:
            C = np.stack([cv2.LUT(O[..., ch], lut[ch]) for ch in range(3)], axis=2)
            a = cv2.GaussianBlur(m, (0, 0), 1.5).astype(np.float32)[..., None] / 255
            cv2.imwrite(dst, (O * (1 - a) + C * a + 0.5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95]); fixed += 1
    return fixed


# ── 3) كل مقطع: تتبّع ← خطة ← رندر Remotion ← فريماته ترجع مكانها
pro_dir = os.path.join(w, "pro"); os.makedirs(pro_dir, exist_ok=True)
only = int(sys.argv[sys.argv.index("--only-seg") + 1]) if "--only-seg" in sys.argv else None
for k, sg in enumerate(segs):
    if only is not None and k != only: continue
    i0 = int(round(sg["a"] * FPS)) + 1; i1 = min(n, int(round(sg["b"] * FPS)))
    cnt = i1 - i0 + 1; a0 = (i0 - 1) / FPS
    sd = os.path.join(pro_dir, f"s{k}"); os.makedirs(sd, exist_ok=True); clip = os.path.join(sd, "clip.mp4")
    sh(["ffmpeg", "-v", "error", "-framerate", str(FPS), "-start_number", str(i0), "-i", os.path.join(base_sdr, "%05d.jpg"), "-ss", f"{a0:.3f}", "-t", f"{cnt / FPS:.3f}",
        "-i", os.path.join(w, "speech.wav"), "-frames:v", str(cnt), "-map", "0:v", "-map", "1:a",
        # V1.3.1: الفريمات JPEG (‏BT.601 كامل) ← فيديو BT.709 عادي بتحويل دقيق — قبل: مصفوفة غلط + تقريب = الإضاءة تتغيّر وقت المؤثر
        "-vf", "scale=flags=accurate_rnd+full_chroma_int:in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p",
        "-c:v", "libx264", "-crf", "12", "-preset", "veryfast",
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
    pf = os.path.join(sd, "plan.json"); _th = J("theme.json", {}) or {}; _np = _behind_only([e_["fx"] for e_ in eff]) and "--still" not in sys.argv; json.dump({"effects": eff, "noPerson": _np, "look": plan.get("look") or ({k: _th[k] for k in ("acc", "acc2", "bg", "ink", "surface") if isinstance(_th.get(k), str) and _th[k].startswith("#")} or "night"), "font": plan.get("font") or _th.get("font"), "hdrGfx": plan.get("hdrGfx", 0.75) if MODE == "hdr" else None}, open(pf, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # V1.3: الرندر المحفوظ (out_*.mp4) مربوط بالخطة اللي انرسم بها (out.plan) — أي تغيير بالخطة أو المحرّك ← رندر جديد
    _cur = open(pf, encoding="utf-8").read() + "".join(str(os.path.getmtime(p_)) for p_ in sorted(glob.glob(os.path.join(FCM, "remotion", "src", "**", "*.tsx"), recursive=True) + [os.path.join(FCM, "remotion", "render.mjs"), os.path.abspath(__file__)]))
    _op = os.path.join(sd, "out.plan")
    if "--still" not in sys.argv and (not os.path.exists(_op) or open(_op, encoding="utf-8").read() != _cur):
        for _o in glob.glob(os.path.join(sd, "out_*.mp4")): os.remove(_o)
        open(_op, "w", encoding="utf-8").write(_cur)
    if "--still" in sys.argv:
        ts = ",".join(f"{(b['s'] - a0) + (b['e'] - b['s']) * f:.2f}" for b in sg["beats"] for f in (0.35, 0.7))
        sh(["node", os.path.join(FCM, "remotion", "render.mjs"), "--job", job, "--plan", pf, "--still", ts, "--out-dir", os.path.join(sd, "stills")], env=ENV, stdout=subprocess.DEVNULL)
        print(f"  🖼️ {sd}/stills"); continue
    print(f"  🎬 رندر مقطع {k} ({', '.join(e['fx'] for e in eff)})…", flush=True)
    # رندر على قطع ~2ث (كروم بلا GPU يفقد سياق WebGL بالرندر الطويل لمؤثرات Three.js) — كل قطعة فريماتها ترجع بمكانها
    # ⚡ V1.10: تجهيز المحرّك مرة وحدة للمقطع، والقطع ترسم أكثر من وحدة مع بعض (نفس الفريمات بالضبط). لو طاحت: القطع الجاهزة تبقى والإعادة وحدة وحدة
    CH = 60; got = []; par = max(2, min(4, (os.cpu_count() or 2) // 2))
    want = [os.path.join(sd, f"out_{c0:04d}.mp4") for c0 in range(0, cnt, CH)]
    for tr in range(4):
        if all(os.path.exists(o) for o in want): break
        subprocess.run(["node", os.path.join(FCM, "remotion", "render.mjs"), "--job", job, "--plan", pf, "--chunks", str(CH), "--parallel", str(par if tr == 0 else 1), "--out-dir", sd,
                        "--crf", "12", "--concurrency", "1"], env=ENV, stdout=subprocess.DEVNULL, stderr=open(os.path.join(sd, "render.log"), "w"))
    miss = [o for o in want if not os.path.exists(o)]
    if miss: sys.exit(f"❌ رندر مقطع {k}: {len(miss)} قطعة فشلت — السبب بـ{sd}/render.log")
    for c0 in range(0, cnt, CH):
        c1 = min(cnt, c0 + CH); out = os.path.join(sd, f"out_{c0:04d}.mp4")
        tmp = os.path.join(sd, "fr"); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
        sh(["ffmpeg", "-v", "error", "-i", out, "-vf", "scale=1080:1920:flags=lanczos+accurate_rnd+full_chroma_int:in_color_matrix=bt709:in_range=tv,format=rgb24", "-frames:v", str(c1 - c0), "-q:v", "2", os.path.join(tmp, "%05d.jpg")])
        fs_ = sorted(glob.glob(os.path.join(tmp, "*.jpg")))
        if c0 == 0: lut_ = _match_lut(fs_, [os.path.join(base_sdr, f"{i0 + j:05d}.jpg") for j in range(len(fs_))], int(max(0, (sg["beats"][0]["s"] - a0) * FPS)) - 1)
        for j, f in enumerate(fs_):
            dst_ = os.path.join(sdr, f"{i0 + c0 + j:05d}.jpg")
            if lut_ is None: shutil.copy(f, dst_)
            else: A_ = np.asarray(Image.open(f).convert("RGB")); Image.fromarray(np.stack([lut_[q_][A_[..., q_]] for q_ in range(3)], axis=2)).save(dst_, quality=95)
            got.append(f)
    if _np:
        nf = 0; _add_graphics(job, [(os.path.join(sdr, f"{i0 + j:05d}.jpg"), os.path.join(base_sdr, f"{i0 + j:05d}.jpg")) for j in range(len(got))])
    else: nf = _person_fix(job, [(os.path.join(sdr, f"{i0 + j:05d}.jpg"), os.path.join(base_sdr, f"{i0 + j:05d}.jpg"), j) for j in range(len(got))])
    print(f"  ✅ مقطع {k}: {len(got)} فريم رجعت مكانها" + (f" · لون الشخص انضبط بـ{nf} فريم" if nf else ""), flush=True)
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
# V1.9: الزوم يمشي بنعومة داخل الموشن (الرسومات محروقة بالفريمات فتتحرك مع الكادر). قبل: كان ينحذف ويرجع 1.0 بقفزة قبل كل مؤثر ← زوم مفاجئ.
z["moves"] = [m for m in z["moves"] if m.get("why") != "رجوع قبل مؤثر Pro"]
z["moves"].sort(key=lambda m: m["t"]); WJ("zoom.json", z)
S = os.path.join(HERE, "reel.py")
pick = sys.argv[sys.argv.index("--pick") + 1] if "--pick" in sys.argv else None
if pick and MODE == "sdr": sh([sys.executable, S, "palette", w, "--pick", pick], stdout=subprocess.DEVNULL)
for c in (["zoom", w, "--force"], ["config", w], ["render", w, "--force", "--anyway"] if "--anyway" in sys.argv else ["render", w, "--force"]):
    print("→ reel.py " + c[0], flush=True); sh([sys.executable, S] + c)
