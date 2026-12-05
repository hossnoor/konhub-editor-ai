# -*- coding: utf-8 -*-
"""13_matte.py — قص الشخص من الخلفية + تتبع الوجه (V4)
   python3 13_matte.py <work>            ← يقص بس اللقطات اللي يحتاجها التخطيط (headout · cutout · behind) + يتتبع الوجه بكل الفيديو
   python3 13_matte.py <work> --force    ← من الصفر

   الفكرة من facecammaxxing (aaksa · MIT): RobustVideoMatting (ONNX، يمشي فريم ورا فريم فيثبت الشعر والحواف) + كاشف الوجه YuNet.
   يكتب:
     bt/person/NNNNN.png   الشخص مقصوص (ألوانه الأصلية بالضبط + شفافية) بنفس ترقيم vfr
     behind.json           ranges · faces (كل الفيديو) · headouts · cutouts · lines (كلام ورا الراس) · headbox
   المحرّك (compose) يقراها تلقائياً: «راسك برّا الكرت» · «واقف قدّام اللوحة» · «الكلام ورا الراس» · FACE_(t) للمؤثرات.
"""
import sys, os, json, glob, math
import numpy as np, cv2

W = os.path.abspath(sys.argv[1]); FORCE = "--force" in sys.argv
ENGINE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.join(os.path.expanduser("~"), ".konhub-editor-ai", "models")
FPS = 30
J = lambda f, d=None: json.load(open(os.path.join(W, f), encoding="utf-8")) if os.path.exists(os.path.join(W, f)) else d
reel = J("reel.json", {}) or {}; caps = J("caps.json", {"cards": []})
frames = sorted(glob.glob(os.path.join(W, "vfr", "*.jpg")))
if not frames: sys.exit("❌ ما فيه vfr — شغّل cut أول")
N = len(frames)

def jsnum(x):                                   # نفس String(n) بالجافاسكربت (12.0 ← "12")
    x = round(float(x), 3); return str(int(x)) if x == int(x) else repr(x)

def mot_list():
    out = []
    for m in reel.get("motion", []) or []:
        if isinstance(m, dict): out.append((float(m["s"]), float(m["e"]), m.get("layout", "card"), m))
        else: out.append((float(m[0]), float(m[1]), m[2] if len(m) > 2 else "card", {}))
    return out
MOT = mot_list()
need = [(s, e, lay, o) for s, e, lay, o in MOT if lay in ("headout", "cutout", "behind")]
for b in reel.get("behind", []) or []: need.append((float(b["s"]), float(b["e"]), "behind", b))

# ── 1) تتبّع الوجه بكل الفيديو (YuNet على 540×960، كل فريمين، وتنعيم بالاتجاهين بلا تأخير) ──
fd = cv2.FaceDetectorYN.create(os.path.join(ENGINE, "models", "yunet.onnx"), "", (540, 960), 0.6, 0.3, 20)
raw = [None] * (N + 1)
for i in range(1, N + 1, 2):
    im = cv2.imread(frames[i - 1]); sm = cv2.resize(im, (540, 960))
    _, f = fd.detect(sm)
    if f is not None and len(f):
        r = max(f, key=lambda r: r[2] * r[3] * r[-1]); raw[i] = (r[0] * 2, r[1] * 2, r[2] * 2, r[3] * 2)
idx = [i for i in range(1, N + 1) if raw[i]]
faces = {}
if idx:
    arr = np.array([raw[i] if raw[i] else (np.nan,) * 4 for i in range(1, N + 1)], float)
    for c in range(4):
        col = arr[:, c]; g = ~np.isnan(col); col[~g] = np.interp(np.where(~g)[0], np.where(g)[0], col[g]); arr[:, c] = col
    a = 1 - math.exp(-1 / (FPS * 0.18))
    for k in range(1, len(arr)): arr[k] = arr[k - 1] + a * (arr[k] - arr[k - 1])
    for k in range(len(arr) - 2, -1, -1): arr[k] = arr[k + 1] + a * (arr[k] - arr[k + 1])
    faces = {str(i): {"x": round(arr[i - 1][0]), "y": round(arr[i - 1][1]), "w": round(arr[i - 1][2]), "h": round(arr[i - 1][3])} for i in range(1, N + 1)}
print(f"🙂 الوجه: انلقى بـ{len(idx)} من {len(range(1, N + 1, 2))} فريم مفحوص")

# ── 2) القص (RVM) بس للنوافذ اللي تحتاجه (± نص ثانية للانتقالات) ──
ranges = []
for s, e, lay, o in sorted(need):
    a, b = max(1, int((s - 0.6) * FPS) + 1), min(N, int((e + 0.6) * FPS) + 1)
    if ranges and a <= ranges[-1][1] + 1: ranges[-1][1] = max(ranges[-1][1], b)
    else: ranges.append([a, b])
out = os.path.join(W, "bt", "person"); os.makedirs(out, exist_ok=True)
if ranges:
    mp = os.path.join(HOME, "rvm_mobilenetv3_fp32.onnx")
    if not os.path.exists(mp): sys.exit("❌ نموذج القص ناقص (~/.konhub-editor-ai/models/rvm_mobilenetv3_fp32.onnx) — شغّل setup.sh")
    import onnxruntime as ort
    sess = ort.InferenceSession(mp, providers=["CPUExecutionProvider"])
    for a, b in ranges:
        rec = [np.zeros([1, 1, 1, 1], np.float32)] * 4; dr = np.array([0.25], np.float32); done = 0
        for i in range(max(1, a - 15), b + 1):           # 15 فريم تسخين قبل النافذة: الشبكة متكررة وتثبت بعد كم فريم
            f = os.path.join(out, f"{i:05d}.png")
            im = cv2.imread(frames[i - 1]); rgb = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
            src = (rgb.astype(np.float32) / 255).transpose(2, 0, 1)[None]
            fgr, pha, *rec = sess.run(None, {"src": src, "r1i": rec[0], "r2i": rec[1], "r3i": rec[2], "r4i": rec[3], "downsample_ratio": dr})
            if i < a or (os.path.exists(f) and not FORCE): continue
            al = (pha[0, 0] * 255).clip(0, 255).astype(np.uint8)
            al = cv2.GaussianBlur(al, (3, 3), 0)          # حافة ناعمة بدون هالة
            cv2.imwrite(f, np.dstack([im, al]), [cv2.IMWRITE_PNG_COMPRESSION, 1]); done += 1
        print(f"✂️ قص الشخص: فريمات {a}–{b} ({(b-a+1)/FPS:.1f}ث) · {done} جديد")

# ── 3) behind.json ──
def pbox(a, b):
    xs0, xs1, ys0, ys1 = [], [], [], []
    for i in range(a, b + 1, 3):
        f = os.path.join(out, f"{i:05d}.png")
        if not os.path.exists(f): continue
        al = cv2.imread(f, cv2.IMREAD_UNCHANGED)[:, :, 3]; ys, xs = np.where(al[::4, ::4] > 140)
        if len(xs): xs0.append(xs.min() * 4); xs1.append(xs.max() * 4); ys0.append(ys.min() * 4); ys1.append(ys.max() * 4)
    if not xs0: return None
    return {"x0": int(np.percentile(xs0, 5)), "x1": int(np.percentile(xs1, 95)), "y0": int(np.percentile(ys0, 5)), "y1": int(np.percentile(ys1, 95))}

cards = caps.get("cards", [])
def words_in(s, e):
    for ci, c in enumerate(cards):
        ws = [w for w in c.get("w", []) if s - 0.05 <= w["s"] < e]
        if ws: return ci, ws
    return None, []
lines = []
for s, e, lay, o in need:
    if lay != "behind": continue
    ci, ws = words_in(s, e)
    want = o.get("words") or o.get("w")
    if want: ws = [w for w in ws if any(x in w["t"] for x in want)] or ws
    ws = ws[:3]
    if ws: lines.append({"s": s, "e": e, "card": ci, "style": o.get("style", "plain"), "words": [{"t": w["t"], "s": w["s"], "e": w["e"]} for w in ws]})
heads = [[s, e] for s, e, lay, o in MOT if lay == "headout"]; cuts = [[s, e] for s, e, lay, o in MOT if lay == "cutout"]
hb = {}
for s, e in heads:
    bx = pbox(int(s * FPS) + 1, int(e * FPS) + 1)
    if bx: hb[jsnum(s)] = bx
B = {"ranges": ranges, "faces": faces, "lines": lines, "headouts": heads, "cutouts": cuts, "headbox": hb}
json.dump(B, open(os.path.join(W, "behind.json"), "w", encoding="utf-8"), ensure_ascii=False)
print(f"✅ behind.json · قص {sum(b-a+1 for a,b in ranges)} فريم · راس برّا الكرت {len(heads)} · قدّام اللوحة {len(cuts)} · كلام ورا الراس {len(lines)}")
