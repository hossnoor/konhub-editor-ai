"""تدخّل المخرج بالإضاءة والألوان — بس لما فيه **حاجة ماسة** (الافتراضي: صفر لمس).
حاجة ماسة = مشكلة يلاحظها أي مشاهد وتضر الفيديو:
  • الوجه غامق (تعريض ناقص، أو إضاءة خلفية أقوى من الوجه)
  • صبغة لون واضحة (أصفر/أزرق/أخضر) مو مقصودة — البشرة تطلع غلط
  • ضباب/باهت (التباين ضعيف جداً — عدسة متسخة، شباك وراه)
مو حاجة ماسة: «ممكن يصير أحلى»، ستايل، دفا/برودة مقصودة، إضاءة درامية، فيديو ممتاز أصلاً.

التعديلات محافظة دايماً — نفس المنحنى لكل الفريمات (بلا وميض)، الهايلايت محمي، والبشرة طبيعية:
  exposure  0–0.35   رفع الدرجات المتوسطة (جاما) بدون حرق الهايلايت
  shadows   0–0.5    رفع الظلال بس (للوجه الغامق ضد إضاءة خلفية)
  wb        0–0.6    تحييد الصبغة جزئياً (نسبة من تصحيح الرمادي) — مو للصفر، يحفظ جو المكان
  dehaze    0–0.5    نقطة سواد + تباين ناعم للصورة الباهتة
  highlights 0–0.4   تنعيم الهايلايت القريب من الاحتراق (المحروق فعلاً ما يرجع)
الاستخدام: python3 grade.py <مجلد فريمات> --suggest            ← يقترح من عيّنة
          python3 grade.py <مجلد فريمات> --apply '{"exposure":0.2}'"""
import sys, os, glob, json
import numpy as np, cv2
from multiprocessing import Pool

LIM = {"exposure": 0.35, "shadows": 0.5, "wb": 0.6, "dehaze": 0.5, "highlights": 0.4}
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def _clip(p): return {k: float(min(max(0.0, float(v)), LIM[k])) for k, v in (p or {}).items() if k in LIM and k != "gains"}

def suggest(folder, n=12):
    """يقيس عيّنة ويرجّع (params, أسباب). params فاضية = ما فيه حاجة ماسة."""
    import facecc
    CC = facecc.load()
    fs = sorted(glob.glob(os.path.join(folder, "*.jpg")))
    fs = fs[:: max(1, len(fs) // n)][:n]
    face, bg, con, blown, means, p5 = [], [], [], [], [], []
    for f in fs:
        im = cv2.imread(f); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        con.append(float(np.percentile(g, 95) - np.percentile(g, 5))); p5.append(float(np.percentile(g, 5))); blown.append(float((g > 250).mean()))
        d = CC.detectMultiScale(cv2.resize(g, (g.shape[1] // 2, g.shape[0] // 2)), 1.1, 6, minSize=(60, 60))
        if len(d):
            x, y, w, h = [int(v * 2) for v in max(d, key=lambda r: r[2] * r[3])]
            fc = im[y + h // 4:y + 3 * h // 4, x + w // 4:x + 3 * w // 4]; face.append(float(cv2.cvtColor(fc, cv2.COLOR_BGR2GRAY).mean()))
            m = np.ones(g.shape, bool); m[max(0, y - h // 2):y + 2 * h, max(0, x - w // 2):x + w + w // 2] = False; bg.append(float(g[m].mean()))
        # ألوان الأجزاء المحايدة تقريباً (قليلة التشبع) — لقياس الصبغة
        hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); nm = (hsv[:, :, 1] < 60) & (hsv[:, :, 2] > 50) & (hsv[:, :, 2] < 235)
        if nm.mean() > 0.03: means.append(im[nm].reshape(-1, 3).mean(0))
    P, why = {}, []
    fl = float(np.median(face)) if face else None; bl = float(np.median(bg)) if bg else None
    if fl is not None and fl < 85:
        P["exposure"] = round(min(0.35, (95 - fl) / 120), 2); why.append(f"الوجه غامق (سطوع {fl:.0f}/255)")
    if fl is not None and bl is not None and bl - fl > 35:
        P["shadows"] = round(min(0.5, (bl - fl) / 140), 2); why.append(f"إضاءة خلفية أقوى من الوجه بـ{bl - fl:.0f}")
    if means:
        b, g_, r = np.median(np.array(means), 0); avg = (b + g_ + r) / 3
        cast = max(abs(r - avg), abs(g_ - avg), abs(b - avg)) / max(avg, 1)
        if cast > 0.10:
            P["wb"] = round(min(0.6, cast * 2.5), 2); P["gains"] = [round(float(avg / max(c, 1)), 4) for c in (b, g_, r)]
            nm_ = ["أزرق", "أخضر", "أحمر/أصفر"][int(np.argmax([b - avg, g_ - avg, r - avg]))]
            why.append(f"صبغة {nm_} واضحة ({cast * 100:.0f}٪)")
    c = float(np.median(con))
    if c < 120 and float(np.median(p5)) > 22: P["dehaze"] = round(min(0.5, (140 - c) / 120), 2); why.append(f"الصورة باهتة (مدى {c:.0f})")
    if float(np.median(blown)) > 0.02 and ("exposure" in P or "shadows" in P): P["highlights"] = 0.3; why.append("هايلايت قريب من الاحتراق — محمي")
    return P, why

def lut(p):
    x = np.arange(256, dtype=np.float32) / 255.0; y = x.copy()
    hl = p.get("highlights", 0)
    if p.get("dehaze"):
        d = p["dehaze"]; bp = 0.06 * d; y = np.clip((y - bp) / (1 - bp), 0, 1); sm = y * y * (3 - 2 * y); y = y * (1 - 0.3 * d) + sm * 0.3 * d
    if p.get("exposure"): y = np.power(y, 1 / (1 + 1.4 * p["exposure"]))
    if p.get("shadows"):
        s = p["shadows"]; w = np.clip(1 - y / 0.55, 0, 1) ** 2; y = y + w * s * 0.35 * (1 - y)
    if hl:
        k = 0.8; m = y > k; y[m] = k + (y[m] - k) * (1 - hl * (y[m] - k) / (1 - k) * 0.6)
    return np.clip(y * 255 + 0.5, 0, 255).astype(np.uint8)

_S = None
def _init(p):
    global _S
    g = np.array(p.get("gains", [1, 1, 1]), np.float32); wb = p.get("wb", 0)
    _S = (lut(p), (1 + (g - 1) * wb).astype(np.float32) if wb else None)

def _one(f):
    im = cv2.imread(f); L, G = _S
    if G is not None:
        lum0 = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32).mean()
        im = np.clip(im.astype(np.float32) * G, 0, 255)
        im = np.clip(im * (lum0 / max(cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_BGR2GRAY).mean(), 1)), 0, 255).astype(np.uint8)   # التحييد ما يغيّر السطوع
    cv2.imwrite(f, cv2.LUT(im, L), [cv2.IMWRITE_JPEG_QUALITY, 95]); return 1

def apply(folder, p):
    gains = (p or {}).get("gains"); p = _clip(p)
    if gains: p["gains"] = gains
    fs = sorted(glob.glob(os.path.join(folder, "*.jpg")))
    with Pool(os.cpu_count() or 2, initializer=_init, initargs=(p,)) as pool: return sum(pool.map(_one, fs, chunksize=40))

def compare(src_jpg, p, out):
    """قبل | بعد جنب بعض — لازم تشوفها قبل ما تعتمد"""
    im = cv2.imread(src_jpg); _init(dict(_clip(p), **({"gains": p["gains"]} if p.get("gains") else {})))
    tmp = out + ".tmp.jpg"; cv2.imwrite(tmp, im); _one(tmp); af = cv2.imread(tmp); os.remove(tmp)
    h = 900; r = lambda a: cv2.resize(a, (int(a.shape[1] * h / a.shape[0]), h))
    a, b = r(im), r(af); bar = np.full((h, 12, 3), 255, np.uint8)
    cv2.imwrite(out, np.hstack([a, bar, b]), [cv2.IMWRITE_JPEG_QUALITY, 90])

if __name__ == "__main__":
    f = sys.argv[1]
    if "--suggest" in sys.argv: P, w = suggest(f); print(json.dumps({"grade": P, "why": w}, ensure_ascii=False))
    elif "--apply" in sys.argv: print(f"✅ {apply(f, json.loads(sys.argv[sys.argv.index('--apply') + 1]))} فريم")
