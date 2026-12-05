"""وضع HD — يتطبّق بس لما المستخدم يطلبه بوضوح («وضع HD»).
الهدف صورة أنظف وأوضح (مو تغيير ألوان): اكسبوجر أقل شوي + كونتراست أكثر شوي + نقطة سواد أعمق شوي.
نفس المنحنى على القنوات الثلاث بالتساوي ← درجات الألوان والبشرة ما تتغيّر.
الاستخدام: python3 hd.py <مجلد فريمات> [--strength 1.0]   (يعدّل الفريمات بمكانها)"""
import sys, os, glob
import numpy as np, cv2
from multiprocessing import Pool

def lut(strength=1.0):
    x = np.arange(256, dtype=np.float32) / 255.0
    s = float(strength)
    y = x * (1 - 0.06 * s)                                   # اكسبوجر أقل ~6٪
    bp = 0.035 * s; y = np.clip((y - bp) / (1 - bp), 0, 1)   # نقطة السواد
    sm = y * y * (3 - 2 * y); y = y * (1 - 0.16 * s) + sm * 0.16 * s   # كونتراست ناعم (S)
    g = 1 + 0.15 * s; y = np.where(y < 0.5, 0.5 * np.power(2 * y, g), y)  # تعميق الظلال فقط
    return np.clip(y * 255 + 0.5, 0, 255).astype(np.uint8)

_L = None
def _init(st):
    global _L; _L = lut(st)
def _one(f):
    im = cv2.imread(f); cv2.imwrite(f, cv2.LUT(im, _L), [cv2.IMWRITE_JPEG_QUALITY, 95]); return 1

def apply(folder, strength=1.0):
    fs = sorted(glob.glob(os.path.join(folder, "*.jpg")))
    with Pool(os.cpu_count() or 2, initializer=_init, initargs=(strength,)) as p: n = sum(p.map(_one, fs, chunksize=40))
    return n

if __name__ == "__main__":
    st = float(sys.argv[sys.argv.index("--strength") + 1]) if "--strength" in sys.argv else 1.0
    print(f"✅ وضع HD · {apply(sys.argv[1], st)} فريم · قوة {st}")
