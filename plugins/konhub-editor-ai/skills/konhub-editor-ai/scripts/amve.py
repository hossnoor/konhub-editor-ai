"""ينسخ صندوق amve (Ambient Viewing Environment) من فيديو الآيفون الأصلي ويحطه بالملف النهائي.
الآيفون يحدد سطوع عرض فيديو HDR حسب amve (إضاءة المكان وقت التصوير). بدونه يعرض الفيديو أسطع من الأصل.
الاستخدام: python3 amve.py <الأصل> <الملف النهائي>   (يعدّل الملف النهائي بمكانه)"""
import struct, sys

CONT = {b"moov", b"trak", b"mdia", b"minf", b"stbl", b"stsd", b"edts", b"dinf", b"udta"}

def boxes(d, s, e):
    i = s
    while i + 8 <= e:
        size, typ = struct.unpack(">I4s", d[i:i+8]); hdr = 8
        if size == 1: size = struct.unpack(">Q", d[i+8:i+16])[0]; hdr = 16
        elif size == 0: size = e - i
        yield i, size, typ, hdr
        i += size

def find_amve(d):
    i = d.find(b"amve")
    return d[i-4:i+12] if i > 4 and struct.unpack(">I", d[i-4:i])[0] == 16 else None

def insert(path, amve):
    d = bytearray(open(path, "rb").read())
    if b"amve" in d: return "موجود"
    # مسار: moov > trak(video) > mdia > minf > stbl > stsd > hvc1
    def walk(s, e, chain):
        for i, size, typ, hdr in boxes(d, s, e):
            if typ == b"stsd":
                body = i + hdr + 8                        # version/flags + entry_count
                for j, sz2, t2, h2 in boxes(d, body, i + size):
                    if t2 in (b"hvc1", b"hev1", b"dvh1"):
                        return chain + [(i, hdr)], (j, sz2, h2)
            elif typ in CONT:
                r = walk(i + hdr, i + size, chain + [(i, hdr)])
                if r: return r
        return None
    r = walk(0, len(d), [])
    if not r: return "ما لقيت hvc1"
    chain, (j, sz2, h2) = r
    ins = j + sz2                                         # آخر صندوق داخل hvc1
    d[ins:ins] = amve
    for (off, hdr) in chain + [(j, h2)]:                   # تكبير أحجام الآباء
        if hdr == 8: struct.pack_into(">I", d, off, struct.unpack(">I", d[off:off+4])[0] + 16)
        else: struct.pack_into(">Q", d, off + 8, struct.unpack(">Q", d[off+8:off+16])[0] + 16)
    # لو moov قبل mdat: إزاحة جداول المواقع (stco/co64) بـ16
    moov = next((i for i, s_, t, h in boxes(d, 0, len(d)) if t == b"moov"), None)
    mdat = next((i for i, s_, t, h in boxes(d, 0, len(d)) if t == b"mdat"), None)
    if moov is not None and mdat is not None and moov < mdat:
        def fix(s, e):
            for i, size, typ, hdr in boxes(d, s, e):
                if typ == b"stco":
                    n = struct.unpack(">I", d[i+hdr+4:i+hdr+8])[0]
                    for k in range(n):
                        p = i + hdr + 8 + 4*k; struct.pack_into(">I", d, p, struct.unpack(">I", d[p:p+4])[0] + 16)
                elif typ == b"co64":
                    n = struct.unpack(">I", d[i+hdr+4:i+hdr+8])[0]
                    for k in range(n):
                        p = i + hdr + 8 + 8*k; struct.pack_into(">Q", d, p, struct.unpack(">Q", d[p:p+8])[0] + 16)
                elif typ in CONT: fix(i + hdr, i + size)
        fix(0, len(d))
    open(path, "wb").write(d)
    return "تم"

if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    a = find_amve(open(src, "rb").read())
    if not a: print("الأصل ما فيه amve"); sys.exit(0)
    lux = struct.unpack(">I", a[8:12])[0] / 10000
    print(f"amve: {lux:.0f} lux ←", insert(dst, a))
