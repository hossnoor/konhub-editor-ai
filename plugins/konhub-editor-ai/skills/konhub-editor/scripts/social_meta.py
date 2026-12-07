# -*- coding: utf-8 -*-
"""social_meta.py <الأصل> <الناتج.mp4|mov>  — V1.3
ينقل بيانات الأصل للناتج **بنفس الملف بلا إعادة ترميز** (الحجم والألوان ما تتغيّر):
- صندوق أبل `moov/meta` (com.apple.quicktime.creationdate · الموقع ISO6709 · الجهاز · أي مفتاح) و`moov/udta` — بايت ببايت.
  هذا اللي يقراه تطبيق الصور عشان يحط الفيديو جنب الأصل. (لا تكتبه بـexiftool أو ffmpeg use_metadata_tags: يوزّعونه بأماكن ما يقراها الصور.)
- تواريخ الإنشاء والتعديل للحاوية والمسارات (mvhd · tkhd · mdhd) ولغة المسارات.
مواقع البيانات (stco/co64) تتصحّح لو moov قبل mdat (faststart). مصدر بلا بيانات أبل ← ما يسوي شي."""
import sys, struct

src, out = sys.argv[1], sys.argv[2]
CONT = {b"moov", b"trak", b"mdia", b"minf", b"edts", b"dinf", b"stbl"}


def parse(b, o, end):
    res = []
    while o + 8 <= end:
        sz, t = struct.unpack(">I4s", b[o:o + 8]); h = 8
        if sz == 1: sz = struct.unpack(">Q", b[o + 8:o + 16])[0]; h = 16
        if sz == 0: sz = end - o
        if sz < 8: break
        res.append([t, b[o:o + sz], h]); o += sz
    return res


def tree(n):
    t, data, h = n
    if t in CONT: return [t, [tree(c) for c in parse(data, h, len(data))], h]
    return [t, data, h]


def ser(n):
    t, v, h = n
    if isinstance(v, list):
        body = b"".join(ser(c) for c in v); return struct.pack(">I4s", 8 + len(body), t) + body
    return v


kids = lambda n, t: [c for c in n[1] if c[0] == t]


def kind(trak):
    hd = kids(kids(trak, b"mdia")[0], b"hdlr")[0][1]; return hd[16:20]


def times(dst, srcb):
    d = bytearray(dst)
    if d[8] == 0 and srcb[8] == 0: d[12:20] = srcb[12:20]          # v0: creation(4) + modification(4)
    elif d[8] == 1 and srcb[8] == 1: d[12:28] = srcb[12:28]
    return bytes(d)


S = open(src, "rb").read(); M = open(out, "rb").read()
stop, mtop = parse(S, 0, len(S)), parse(M, 0, len(M))
sm = next((x for x in stop if x[0] == b"moov"), None); mm = next((x for x in mtop if x[0] == b"moov"), None)
if not sm or not mm: print("ℹ️ ما فيه moov"); sys.exit()
smoov, mmoov = tree(sm), tree(mm)
apple = [c for c in smoov[1] if c[0] in (b"meta", b"udta")]
if not apple: print("ℹ️ الأصل ما فيه بيانات أبل — ما فيه شي ينقل"); sys.exit()

for c in mmoov[1]:
    if c[0] == b"mvhd" and kids(smoov, b"mvhd"): c[1] = times(c[1], kids(smoov, b"mvhd")[0][1])
straks = {}
for t in kids(smoov, b"trak"):
    try: straks.setdefault(kind(t), t)
    except Exception: pass
for mt in kids(mmoov, b"trak"):
    try: st = straks.get(kind(mt))
    except Exception: st = None
    if not st: continue
    for c in mt[1]:
        if c[0] == b"tkhd": c[1] = times(c[1], kids(st, b"tkhd")[0][1])
    for c in kids(mt, b"mdia")[0][1]:
        if c[0] == b"mdhd":
            sd = kids(kids(st, b"mdia")[0], b"mdhd")[0][1]; d = bytearray(times(c[1], sd))
            lo = 8 + (20 if d[8] == 0 else 32); slo = 8 + (20 if sd[8] == 0 else 32)
            d[lo:lo + 2] = sd[slo:slo + 2]; c[1] = bytes(d)
mmoov[1] = [c for c in mmoov[1] if c[0] not in (b"meta", b"udta")] + apple

old = mm[1]; new = ser(mmoov); order = [x[0] for x in mtop]
if order.index(b"moov") < order.index(b"mdat"):
    delta = len(new) - len(old)

    def fix(n):
        t, v, h = n
        if isinstance(v, list): [fix(c) for c in v]; return
        if t in (b"stco", b"co64"):
            d = bytearray(v); cnt = struct.unpack(">I", d[12:16])[0]; w_ = 4 if t == b"stco" else 8; f_ = ">I" if t == b"stco" else ">Q"
            for i in range(cnt):
                p = 16 + w_ * i; d[p:p + w_] = struct.pack(f_, struct.unpack(f_, d[p:p + w_])[0] + delta)
            n[1] = bytes(d)
    fix(mmoov); new = ser(mmoov)
open(out, "wb").write(b"".join(new if t == b"moov" else d for t, d, h in mtop))
keys = [k.decode("latin1") for k in (b"com.apple.quicktime.creationdate", b"com.apple.quicktime.location.ISO6709", b"com.apple.quicktime.make", b"com.apple.quicktime.model") if k in b"".join(ser(a) for a in apple)]
print("✅ بيانات الأصل انتقلت (بلا إعادة ترميز): " + (" · ".join(k.split(".")[-1] for k in keys) or "تواريخ الحاوية"))
