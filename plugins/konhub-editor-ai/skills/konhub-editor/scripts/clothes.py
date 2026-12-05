"""فحص الملابس تلقائياً (V1.8 · V1.9: يفحص منطقة الصدر تحت الوجه بس، ويتجاهل الملابس الفاتحة) — يشتغل داخل `cut` بدون ما يطلبه المستخدم.
  • قشور/وبر/غبار أبيض على قماش غامق  ← تنشال (نقطة نقطة، الذقن والشعر محميين)
  • تجاعيد (غير مكوي)                   ← تنعيم خفيف للقماش بس، يحافظ على الخياطة والحواف — V5: حتى اللبس الفاتح/الملوّن (القشور للغامق بس)
يقرّر من عيّنة لقطات، ويطبّق على كل الفريمات بس لو لقى مشكلة.
reel.json ← "clothes": "auto" (الافتراضي) · "off" · {"specks":true,"wrinkles":true} (إجبار)

الاستخدام اليدوي: python3 clothes.py <مجلد فريمات> [--detect] [--specks] [--wrinkles]"""
import sys, os, glob
import numpy as np, cv2
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import facecc
CC = facecc.load()
K9 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))

def face_box(img, prev=None):
    """(x0,x1,yTop,yChin) لصندوق الذقن — كل شي تحت مستوى الفم ينفحص ما عدا الذقن"""
    g = cv2.cvtColor(cv2.resize(img, (img.shape[1] // 2, img.shape[0] // 2)), cv2.COLOR_BGR2GRAY)
    d = CC.detectMultiScale(g, 1.1, 6, minSize=(90, 90))
    if len(d) == 0: return prev
    x, y, w, h = max(d, key=lambda r: r[2] * r[3])
    return (int((x + 0.12 * w) * 2), int((x + 0.88 * w) * 2), int((y + 0.8 * h) * 2), int((y + h * 1.12) * 2))

def _region(img, box):
    H, W = img.shape[:2]
    if box is None: box = (int(W * .2), int(W * .8), int(H * .5), int(H * .64))
    bx0, bx1, y0, cy = box; y0 = max(0, min(H - 1, y0))
    return box, y0, cy

def torso_mask(shape, box, y0):
    """V1.9: الصدر بس — عرض الوجه ×1.6 يمين ويسار مركزه، من تحت الفم لتحت. يمنع إن حزام السيارة/المقعد/الظلال تنحسب ملابس"""
    H, W = shape[:2]; m = np.zeros((H - y0, W), bool)
    if box is None: m[:, int(W*.15):int(W*.85)] = True; return m
    x0, x1 = box[0], box[1]; fw = (x1 - x0) / 0.76; cx = (x0 + x1) / 2
    m[:, max(0, int(cx - 1.6*fw)):min(W, int(cx + 1.6*fw))] = True
    return m

DARK_MIN = 0.40      # لازم ٤٠٪ من منطقة الصدر قماش غامق — غيره = لبس فاتح (ثوب/تيشيرت فاتح) فما نلمس شي

def fabric_mask(sub):
    """القماش الغامق (أسود/كحلي/رمادي غامق): إضاءة منخفضة + تشبّع قليل، بعد تنعيم"""
    base = cv2.medianBlur(sub, 11)
    hsv = cv2.cvtColor(base, cv2.COLOR_BGR2HSV)
    return (hsv[..., 2] < 85) & (hsv[..., 1] < 110), base

def cloth_mask(sub, tm, cy_rel):
    """V5: القماش بأي لون (فاتح أو غامق) — البكسلات القريبة من لون الصدر الغالب، بدون جلد (يد/رقبة)، تحت الذقن"""
    lab = cv2.cvtColor(cv2.medianBlur(sub, 11), cv2.COLOR_BGR2LAB).astype(np.float32)
    if not tm.any(): return np.zeros(sub.shape[:2], bool)
    ref = np.median(lab[tm][::7], 0); d = np.linalg.norm(lab - ref, axis=2)
    ycc = cv2.cvtColor(sub, cv2.COLOR_BGR2YCrCb); skin = (ycc[..., 1] > 135) & (ycc[..., 1] < 180) & (ycc[..., 2] > 85) & (ycc[..., 2] < 135)
    m = (d < 22) & tm & ~skin; m[:max(0, cy_rel)] = False
    return m

def specks_mask(sub, dark, cy_rel, bx0, bx1):
    g = cv2.cvtColor(sub, cv2.COLOR_BGR2GRAY)
    th = cv2.subtract(g, cv2.morphologyEx(g, cv2.MORPH_OPEN, K9))
    sp = ((th > 12) & dark).astype(np.uint8)
    sp[:max(0, cy_rel), max(0, bx0):max(0, bx1)] = 0          # الذقن ما ينلمس
    return sp

def clean(img, box, specks=True, wrinkles=False):
    box, y0, cy = _region(img, box); bx0, bx1 = box[0], box[1]
    sub = img[y0:]; dark, base = fabric_mask(sub); dark &= torso_mask(img.shape, box, y0); out = sub.copy()
    if wrinkles:
        # تنعيم القماش بس: bilateral يحفظ الحواف القوية (الياقة، الخياطة) ويذوّب التجاعيد الناعمة
        tm = torso_mask(img.shape, box, y0)
        if dark.sum() >= DARK_MIN * max(1, tm.sum()):
            sm = cv2.bilateralFilter(sub, 15, 18, 9)
            m = dark.copy(); m[:max(0, cy - y0), max(0, bx0):max(0, bx1)] = False
            m = cv2.GaussianBlur(m.astype(np.float32), (21, 21), 0)[..., None] * 0.75
        else:                                                        # V5: لبس فاتح/ملوّن (تيشيرت، ثوب) — تمريرتين أنعم
            # سريع: التنعيم بنص الدقة (التجاعيد ترددات متوسطة) + نرجّع نسيج القماش الناعم من الأصل
            hh, ww = sub.shape[:2]; sm_ = cv2.resize(sub, (ww // 2, hh // 2), interpolation=cv2.INTER_AREA)
            sm_ = cv2.bilateralFilter(cv2.bilateralFilter(sm_, 9, 14, 5), 9, 14, 5)
            fine = sub.astype(np.float32) - cv2.GaussianBlur(sub, (0, 0), 0.8).astype(np.float32)
            sm = np.clip(cv2.resize(sm_, (ww, hh), interpolation=cv2.INTER_LINEAR).astype(np.float32) + fine, 0, 255).astype(np.uint8)
            m = cloth_mask(sub, tm, cy - y0)
            m = cv2.GaussianBlur(m.astype(np.float32), (31, 31), 0)[..., None] * 0.8
        out = (out * (1 - m) + sm * m).astype(np.uint8)
    if specks:
        sp = cv2.dilate(specks_mask(sub, dark, cy - y0, bx0, bx1), np.ones((3, 3), np.uint8)).astype(bool)
        out[sp] = base[sp]
    img = img.copy(); img[y0:] = out
    return img

def detect(folder, n=12):
    """يرجّع {"specks":bool,"wrinkles":bool,"specks_rate":x,"wrinkle_score":y} من عيّنة لقطات"""
    fs = sorted(glob.glob(os.path.join(folder, "*.jpg")))
    if not fs: return {"specks": False, "wrinkles": False}
    pick = [fs[int(i)] for i in np.linspace(len(fs) * 0.05, len(fs) * 0.95, n)]
    rates, wr, fracs, lw = [], [], [], []; box = None
    for f in pick:
        im = cv2.imread(f); box = face_box(im, box); b, y0, cy = _region(im, box)
        sub = im[y0:]; dark, _ = fabric_mask(sub); tm = torso_mask(im.shape, box, y0)
        frac = float(dark[tm].mean()) if tm.any() else 0.0; fracs.append(frac)
        if frac < DARK_MIN:                                           # لبس فاتح — القشور ما تنفحص، بس التجاعيد (V5)
            cm = cloth_mask(sub, tm, cy - y0); er = cv2.erode(cm.astype(np.uint8), np.ones((15, 15), np.uint8)).astype(bool)
            if er.sum() > 20000:
                g = cv2.cvtColor(sub, cv2.COLOR_BGR2GRAY).astype(np.float32)
                lw.append(float(np.std((cv2.GaussianBlur(g, (0, 0), 3) - cv2.GaussianBlur(g, (0, 0), 14))[er])))
            continue
        dark &= tm; area = dark.sum()
        sp = specks_mask(sub, dark, cy - y0, b[0], b[1])
        nlab = cv2.connectedComponentsWithStats(sp, 8)[0] - 1
        rates.append(nlab / (area / 1e5))                             # نقاط لكل 100 ألف بكسل قماش
        g = cv2.cvtColor(sub, cv2.COLOR_BGR2GRAY).astype(np.float32)
        band = cv2.GaussianBlur(g, (0, 0), 3) - cv2.GaussianBlur(g, (0, 0), 14)   # تموّجات متوسطة الحجم = تجاعيد
        er = cv2.erode(dark.astype(np.uint8), np.ones((15, 15), np.uint8)).astype(bool)
        if er.sum() > 1000: wr.append(float(np.std(band[er])))
    if len(rates) < max(2, n // 3):                                    # أغلب اللقطات لبسها فاتح
        lws = float(np.median(lw)) if len(lw) >= max(2, n // 3) else 0.0
        return {"specks": False, "wrinkles": lws > 4.5, "light": True, "wrinkle_score": round(lws, 2), "dark_frac": round(float(np.median(fracs)) if fracs else 0, 2)}
    sr = float(np.median(rates)) if rates else 0.0
    ws = float(np.median(wr)) if wr else 0.0
    return {"specks": sr > 25, "wrinkles": ws > 6.0, "specks_rate": round(sr, 1), "wrinkle_score": round(ws, 2)}

_O = None
def _init(o):
    global _O; _O = o
def _chunk(chunk):
    box = None
    for i, f in enumerate(chunk):
        im = cv2.imread(f)
        if i % 5 == 0: box = face_box(im, box)
        cv2.imwrite(f, clean(im, box, _O["specks"], _O["wrinkles"]), [cv2.IMWRITE_JPEG_QUALITY, 95])
    return len(chunk)

def apply(folder, specks=True, wrinkles=False):
    fs = sorted(glob.glob(os.path.join(folder, "*.jpg"))); k = max(1, len(fs) // ((os.cpu_count() or 2) * 4))
    with Pool(os.cpu_count() or 2, initializer=_init, initargs=({"specks": specks, "wrinkles": wrinkles},)) as p:
        return sum(p.map(_chunk, [fs[i:i + k] for i in range(0, len(fs), k)]))

if __name__ == "__main__":
    d = sys.argv[1]
    if "--detect" in sys.argv: print(detect(d)); sys.exit()
    sp, wk = "--specks" in sys.argv, "--wrinkles" in sys.argv
    if not (sp or wk): r = detect(d); sp, wk = r["specks"], r["wrinkles"]; print(r)
    print(f"✅ الملابس: {apply(d, sp, wk)} فريم · قشور {'✓' if sp else '—'} · تجاعيد {'✓' if wk else '—'}")
