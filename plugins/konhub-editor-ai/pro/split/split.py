#!/usr/bin/env python3
"""Hoss Split — قالب kevs «split-animated-talking-head» مفعّل ومعرّب.

المتحدث بشريط مدوّر ثابت أسفل الشاشة (1056×960 عند y=936)، والجزء العلوي مسرح موشن
(عدّاد آبل، عناوين، شرائح، قوائم، صور، اقتباس) بتوقيت الكلمة، مع لمسات kevs: light_hit،
hyperframe على القطع، punch للمسرح فقط (المتحدث ما يتحرك أبدًا).

  python3 split.py <plan.json> [--out out.mp4] [--still T] [--from S --to E]

plan.json:
{
  "src": "clean.mp4",               # فيديو مقصوص — الصوت منه أو من "audio" (نفس الزمن)
  "caps": "caps.json",              # اختياري: [{s,e,text}] أو قائمة كلمات [{w,s,e}] بزمن الفيديو
  "faceY": 0.36,                    # مركز الوجه (نسبة من الارتفاع) لقص الشريط
  "font": null (Cairo افتراضي — "latinFonts": "original" يرجّع Oswald/Luckiest Guy للاتيني), "accent": "#FF7A18" (ORANGE), "bg": "#30323A" (CHAR), "ink": "#FFFFFF",
  "beats": [
    {"t": 0.4, "end": 3.0, "kind": "title",   "text": "كيف تبدأ مشروعك", "sub": "بثلاث خطوات"},
    {"t": 3.2, "end": 6.0, "kind": "counter", "value": 1500000, "label": "ريال", "suffix": ""},
    {"t": 6.2, "end": 9.0, "kind": "chips",   "items": ["فكرة", "عميل", "قيمة"]},
    {"t": 9.2, "end": 12,  "kind": "list",    "items": ["…", "…"], "title": "…"},
    {"t": 12,  "end": 15,  "kind": "image",   "path": "logo.png", "label": "…"},
    {"t": 15,  "end": 18,  "kind": "quote",   "text": "…", "by": "…"},
    {"t": 18,  "end": 20,  "kind": "word",    "text": "ركّز"}           # كلمة حركية تملأ المسرح (مرة وحدة بالفيديو)
  ],
  "hits": [3.2], "cuts": [6.2]       # light_hit / hyperframe — اللحظة الدرامية فقط
}
HDR (HLG): يشتغل على الإشارة مباشرة بدون تحويل، والرسوم تتخفّف ×0.75 (hdrGfx) — نفس منطق Pro.
"""
import glob, json, math, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "kevs"))
from apple_counter import apple_counter            # noqa: E402  (kevs)
from light_fx import light_hit, slot_vignette      # noqa: E402
from hyper_edits import hyperframe, punch_scale, ease_out_expo, ease_back_out, entrance  # noqa: E402

W, H, FPS = 1080, 1920, 30
BAND_X, BAND_Y, BAND_W, BAND_H = 12, 936, 1056, 960
SLOT = (0, 90, 1080, 770)        # منطقة الموشن (فوق الكابشن)
CAP_Y = BAND_Y - 26
FONTS = os.path.abspath(os.path.join(HERE, "..", "..", "fonts"))


def hexrgb(h, a=255):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


KEVF = os.path.join(HERE, "kevs", "fonts")
_ARX = __import__("re").compile("[\u0600-\u06FF]")


def font_path(fam, weight=700):
    if not fam or fam == "Cairo":
        w = min((300, 400, 500, 700, 900), key=lambda x: abs(x - weight))
        return os.path.join(FONTS, "arabic", f"cairo-{w}.ttf")
    try:
        import glob
        lib = json.load(open(os.path.join(FONTS, "fonts.json"), encoding="utf-8"))
        f = next(x for x in lib if x["family"].lower() == fam.lower())
        files = sorted(glob.glob(os.path.join(FONTS, "arabic", f["files"] if "*" in f["files"] else glob.escape(f["files"]))))
        pick = next((p for p in files if "Bold" in p), files[0])
        return pick
    except Exception:
        # خط خاص بالمستخدم (~/.konhub-editor-ai/fonts أو خطوط الجهاز)
        key = re.sub(r"[\s_-]", "", fam.lower()); cands = []
        W = [("thin", 100), ("extralight", 200), ("light", 300), ("medium", 500), ("semibold", 600), ("extrabold", 800), ("bold", 700), ("black", 900), ("heavy", 900)]
        for d in ("~/.konhub-editor-ai/fonts", "~/Library/Fonts", "/Library/Fonts", "~/.local/share/fonts", "~/.fonts"):
            for p in glob.glob(os.path.join(os.path.expanduser(d), "**", "*"), recursive=True):
                n = re.sub(r"[\s_-]", "", os.path.basename(p).lower())
                if p.lower().endswith((".otf", ".ttf")) and key in n:
                    cands.append((abs(next((v for k, v in W if k in n), 400) - weight), p))
        return min(cands)[1] if cands else font_path("Cairo", weight)


_FC = {}
def F(size, weight=700, role="ar", txt=""):
    """الافتراضي عربي: كل النص بـCairo (أو خط الخطة/الـGuideline) — الكابشن بوزن 900.
    خطوط kevs الأصلية للاتيني (Oswald Bold للعناوين · Luckiest Guy للكابشن) بس لو "latinFonts": "original"."""
    arabic = bool(_ARX.search(txt or ""))
    k = (size, weight, role, arabic)
    if k not in _FC:
        if not arabic and PLAN.get("latinFonts") == "original":
            p = os.path.join(KEVF, "LuckiestGuy-Regular.ttf" if role == "cap" else "Oswald-Bold.ttf")
        else:
            p = font_path(PLAN.get("font"), 900 if role == "cap" else weight)
        f = ImageFont.truetype(p, size, layout_engine=ImageFont.Layout.RAQM)
        if "wght" in os.path.basename(p):
            try: f.set_variation_by_axes([weight])
            except Exception: pass
        _FC[k] = f
    return _FC[k]


def text_img(txt, size, fill, weight=700, maxw=960, role="ar"):
    f = F(size, weight, role, txt)
    while f.getlength(txt) > maxw and size > 30:
        size = int(size * 0.92); f = F(size, weight, role, txt)
    l, t, r, b = f.getbbox(txt)
    im = Image.new("RGBA", (int(r - l) + 8, int(b - t) + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - l, 4 - t), txt, font=f, fill=fill)
    return im


def card(w, h, fill, r=40):
    im = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([30, 42, w + 30, h + 42], r, fill=(0, 0, 0, 90))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(16)))
    ImageDraw.Draw(im).rounded_rectangle([30, 30, w + 30, h + 30], r, fill=fill)
    return im


def place(layer, img, cx, cy, lt, t0, end, k=0):
    """دخول سريع (expo.out) بتنويع kevs، وخروج سريع قبل النهاية."""
    p = (lt - t0) / 0.32
    if p < 0 or lt > end: return
    e = entrance(k); frm = e.get("frm", "up")
    q = ease_out_expo(min(1, p)); out = max(0.0, min(1.0, (lt - (end - 0.22)) / 0.22))
    dx = {"left": -1, "right": 1}.get(frm, 0) * 160 * (1 - q); dy = {"up": 1, "down": -1}.get(frm, 0) * 140 * (1 - q)
    sc = (0.86 + 0.14 * ease_back_out(min(1, p))) if e.get("scale_pop") else 1.0
    im = img
    if sc != 1.0: im = img.resize((max(1, int(img.width * sc)), max(1, int(img.height * sc))), Image.LANCZOS)
    tilt = e.get("tilt", 0) * (1 - q)
    if tilt: im = im.rotate(tilt, resample=Image.BICUBIC, expand=True)
    a = (min(1, p * 2.5)) * (1 - out)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    layer.alpha_composite(im, (int(cx - im.width / 2 + dx), int(cy - im.height / 2 + dy - out * 40)))


def draw_beat(layer, b, lt, k):
    A, INK = ACC, INKC
    cx, cy = 540, SLOT[1] + SLOT[3] // 2 + 40
    t0, end = b["t"], b.get("end", b["t"] + 2.5); kind = b["kind"]
    if kind == "title":
        im = text_img(b["text"], 160, INK, 800); place(layer, im, cx, cy - 50, lt, t0, end, k)
        if b.get("sub"): place(layer, text_img(b["sub"], 72, A, 500), cx, cy + 100, lt, t0 + 0.12, end, k + 1)
    elif kind == "counter":
        p = max(0.0, min(1.0, (lt - t0) / b.get("count", 1.1)))
        if lt < t0 or lt > end: return
        im = apple_counter(b, p, w=960, h=340, label="", accent=A[:3], fill=(20, 21, 26, 255), fg=INK)
        place(layer, im, cx, cy - 20, lt, t0, end, k)
        if b.get("label"): place(layer, text_img(b["label"], 64, INK, 500), cx, cy + 200, lt, t0 + 0.1, end, k)
    elif kind == "chips":
        items = b["items"][:4]; n = len(items)
        for i, it in enumerate(items):
            ti = text_img(it, 84, INK, 700); c = card(ti.width + 130, 150, GRAPHITE, 24)      # kevs: بطاقة جرافيت + شريط لون
            ImageDraw.Draw(c).rounded_rectangle([30 + ti.width + 130 - 18, 30, 30 + ti.width + 130, 30 + 150], 8, fill=A)
            c.alpha_composite(ti, (30 + 45, 30 + (150 - ti.height) // 2))
            y = cy - 20 - (n - 1) * 95 + i * 190
            place(layer, c, cx, y, lt, t0 + i * 0.14, end, k + i)
    elif kind == "list":
        items = b["items"][:5]
        if b.get("title"): place(layer, text_img(b["title"], 96, A, 800), cx, SLOT[1] + 120, lt, t0, end, k)
        for i, it in enumerate(items):
            ti = text_img(it, 68, INK, 600, 780); c = card(960, 128, (255, 255, 255, 30), 34)
            dot = text_img(f"{i + 1}", 64, A, 800)
            c.alpha_composite(dot, (30 + 960 - 44 - dot.width, 30 + (128 - dot.height) // 2))
            c.alpha_composite(ti, (30 + 960 - 120 - ti.width, 30 + (128 - ti.height) // 2))
            place(layer, c, cx, SLOT[1] + 260 + i * 150, lt, t0 + 0.12 * (i + 1), end, k + i)
    elif kind == "image":
        try: im = Image.open(b["path"]).convert("RGBA")
        except Exception: return
        im.thumbnail((620, 520), Image.LANCZOS)
        c = card(im.width + 40, im.height + 40, (255, 255, 255, 255), 36); c.alpha_composite(im, (50, 50))
        place(layer, c, cx, cy - 40, lt, t0, end, k)
        if b.get("label"): place(layer, text_img(b["label"], 60, INK, 700), cx, cy + im.height // 2 + 60, lt, t0 + 0.1, end, k)
    elif kind == "quote":
        ti = text_img("«" + b["text"] + "»", 84, INK, 700, 880)
        c = card(960, ti.height + 170, (255, 255, 255, 20), 40); c.alpha_composite(ti, (30 + 480 - ti.width // 2, 30 + 60))
        if b.get("by"):
            by = text_img(b["by"], 54, A, 500); c.alpha_composite(by, (30 + 480 - by.width // 2, 30 + ti.height + 90))
        place(layer, c, cx, cy - 20, lt, t0, end, k)
    elif kind == "word":
        if lt < t0 or lt > end: return
        p = ease_out_expo(min(1, (lt - t0) / 0.28))
        im = text_img(b["text"], 330, A, 900, 1400)
        s = 1.25 - 0.25 * p; im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        out = max(0.0, min(1.0, (lt - (end - 0.2)) / 0.2))
        if out: im.putalpha(im.getchannel("A").point(lambda v: int(v * (1 - out))))
        layer.alpha_composite(im, (540 - im.width // 2, cy - im.height // 2))


def load_caps(path, dur):
    if not path or not os.path.exists(path): return []
    js = json.load(open(path, encoding="utf-8"))
    if isinstance(js, dict) and js.get("cards"):   # caps.json حق Hoss ← كلمات
        js = [{"w": w["t"], "s": w["s"], "e": w["e"], "hot": bool(w.get("hot"))} for c in js["cards"] for w in c["w"]]
    if isinstance(js, dict): js = js.get("caps") or js.get("words") or []
    if js and "w" in js[0] and PLAN.get("captionMode", "word") == "word":   # kevs: كلمة وحدة حركية بوقتها
        return [{"s": w["s"], "e": max(w["e"], w["s"] + 0.12), "text": w["w"], "hot": w.get("hot")} for w in js]
    if js and "w" in js[0]:     # كلمات → سطر (captionMode: "line")
        out, cur = [], []
        for w in js:
            if cur and (len(cur) >= 4 or w["s"] - cur[-1]["e"] > 0.35):
                out.append({"s": cur[0]["s"], "e": cur[-1]["e"], "text": " ".join(x["w"] for x in cur)}); cur = []
            cur.append(w)
        if cur: out.append({"s": cur[0]["s"], "e": cur[-1]["e"], "text": " ".join(x["w"] for x in cur)})
        return out
    return [{"s": c.get("s", c.get("start")), "e": c.get("e", c.get("end")), "text": c.get("text", "")} for c in js]


def probe(v):
    js = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
        "stream=width,height,color_transfer:format=duration", "-of", "json", v], capture_output=True, text=True).stdout)
    s = js["streams"][0]
    return int(s["width"]), int(s["height"]), float(js["format"]["duration"]), s.get("color_transfer") in ("arib-std-b67", "smpte2084")


def main():
    global PLAN, ACC, INKC
    a = sys.argv[1:]
    if not a: print(__doc__); return
    pp = os.path.abspath(a[0]); PLAN = json.load(open(pp, encoding="utf-8")); base = os.path.dirname(pp)
    opt = {a[i]: a[i + 1] for i in range(1, len(a) - 1) if a[i].startswith("--")}
    src = os.path.join(base, PLAN["src"]); sw, sh, dur, hdr = probe(src)
    g = 0.75 if hdr else 1.0
    gx = lambda c: tuple(int(v * g) for v in c[:3]) + c[3:]
    ACC = gx(hexrgb(PLAN.get("accent", "#FF7A18"))); INKC = gx(hexrgb(PLAN.get("ink", "#FFFFFF")))
    global GRAPHITE
    BG = gx(hexrgb(PLAN.get("bg", "#30323A"))); GRAPHITE = gx(hexrgb("#24262E"))
    caps = load_caps(os.path.join(base, PLAN["caps"]) if PLAN.get("caps") else None, dur)
    beats = sorted(PLAN.get("beats", []), key=lambda b: b["t"]); hits = PLAN.get("hits", []); cuts = PLAN.get("cuts", [])
    t_from = float(opt.get("--from", 0)); t_to = min(dur, float(opt.get("--to", dur)))
    still = float(opt["--still"]) if "--still" in opt else None
    if still is not None: t_from, t_to = still, still + 1 / FPS
    # الشريط: قص 1056×960 حول الوجه من مصدر بعرض 1080
    sc_h = int(round(sh * 1080 / sw / 2) * 2); fy = float(PLAN.get("faceY", 0.36))
    top = int(max(0, min(sc_h - 1003, fy * sc_h - 960 * 0.55)))
    zoom = PLAN.get("bandZoom", 1.045)                       # قصّ الشريط أعرض شوي من 1056 (بدون أي تحجيم للمتحدث تحت 1056)
    cw, ch = int(1056 / zoom), int(960 / zoom)
    vf = (f"scale=1080:{sc_h}:in_color_matrix={'bt2020' if hdr else 'bt709'}:out_color_matrix={'bt2020' if hdr else 'bt709'},"
          f"crop={cw}:{ch}:{(1080 - cw) // 2}:{top},scale={BAND_W}:{BAND_H}:flags=lanczos,format=rgb24")
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(t_from), "-t", str(t_to - t_from), "-i", src, "-vf", vf,
                            "-r", str(FPS), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    out = opt.get("--out") or os.path.join(base, "split.mp4" if still is None else f"split_{still:.2f}.jpg")
    enc = None
    if still is None:
        venc = (["-c:v", "libx265", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p10le", "-tag:v", "hvc1",
                 "-color_primaries", "bt2020", "-color_trc", "arib-std-b67", "-colorspace", "bt2020nc",
                 "-x265-params", "log-level=error:colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc"]
                if hdr else ["-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p"])
        mat = "bt2020" if hdr else "bt709"
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                                "-ss", str(t_from), "-t", str(t_to - t_from), "-i", os.path.join(base, PLAN.get("audio") or PLAN["src"]), "-map", "0:v", "-map", "1:a?",
                                "-vf", f"scale=in_color_matrix={mat}:out_color_matrix={mat}", "-c:a", "aac", "-b:a", "256k"] + venc + [out],
                               stdin=subprocess.PIPE)
    mask = Image.new("L", (BAND_W, BAND_H), 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, BAND_W - 1, BAND_H - 1], 60, fill=255)
    bgimg = Image.new("RGBA", (W, H), BG); slot_vignette(bgimg, a=22)
    n = 0; fs = BAND_W * BAND_H * 3
    while True:
        buf = dec.stdout.read(fs)
        if len(buf) < fs: break
        t = t_from + n / FPS; n += 1
        frame = bgimg.copy()
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for k, b in enumerate(beats):
            if b["t"] - 0.05 <= t <= b.get("end", b["t"] + 2.5) + 0.05: draw_beat(layer, b, t, k)
        for h0 in hits:
            if h0 <= t <= h0 + 0.7: light_hit(layer, 540, SLOT[1] + SLOT[3] // 2, t, h0, ACC[:3])
        ps = punch_scale(t, hits)
        if ps != 1.0:
            sl = layer.crop((0, SLOT[1], W, SLOT[1] + SLOT[3])); nw, nh = int(W * ps), int(SLOT[3] * ps)
            sl = sl.resize((nw, nh), Image.LANCZOS).crop(((nw - W) // 2, (nh - SLOT[3]) // 2, (nw - W) // 2 + W, (nh - SLOT[3]) // 2 + SLOT[3]))
            layer.paste(sl, (0, SLOT[1]))
        frame.alpha_composite(layer)
        hyperframe(frame, t, cuts, FPS, region=SLOT)
        band = Image.frombuffer("RGB", (BAND_W, BAND_H), buf, "raw", "RGB", 0, 1)
        frame.paste(band, (BAND_X, BAND_Y), mask)
        # kevs: خط اللون فوق الشريط، والكابشن كلمة وحدة واقفة عليه (أبيض، الكلمة المفتاحية باللون وأكبر 18٪، حد أسود 7، نبضة على بداية الكلمة)
        ImageDraw.Draw(frame).rounded_rectangle([BAND_X + 40, BAND_Y - 8, BAND_X + BAND_W - 40, BAND_Y - 2], 3, fill=ACC)
        c = next((c for c in caps if c["s"] - 0.02 <= t <= c["e"] + 0.04), None)
        if c:
            txt = c["text"] if (_ARX.search(c["text"]) or PLAN.get("latinFonts") != "original") else c["text"].upper()
            sz = int(96 * (1.18 if c.get("hot") else 1.0) * (1.0 + 0.15 * max(0.0, 1 - (t - c["s"]) / 0.12)))
            f = F(sz, 400, "cap", txt); d = ImageDraw.Draw(frame)
            d.text((540, BAND_Y - 18), txt, font=f, fill=ACC if c.get("hot") else INKC, anchor="ms", stroke_width=7, stroke_fill=(0, 0, 0, 255))
        rgb = frame.convert("RGB")
        if still is not None:
            (rgb if not hdr else rgb).save(out, quality=92); print("→", out); dec.kill(); return
        enc.stdin.write(rgb.tobytes())
    enc.stdin.close(); enc.wait(); print("→", out, "· HDR" if hdr else "")


PLAN, ACC, INKC, GRAPHITE = {}, None, None, None
if __name__ == "__main__":
    main()
