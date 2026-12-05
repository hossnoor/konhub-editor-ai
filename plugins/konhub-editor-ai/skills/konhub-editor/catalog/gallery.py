# -*- coding: utf-8 -*-
"""gallery.py — صفحات تجميعية لمعرض HyperFrames (بعد engine/18_gallery.js)
python3 gallery.py            ← catalog/gallery/sheets/<الفئة>-N.jpg (اللقطة الوسطى لكل قطعة + اسمها) + gallery/index.json
python3 gallery.py --tag captions   ← فئة وحدة"""
import os, sys, json, glob
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(D, "gallery"); REG = os.path.join(D, "..", "engine", "html", "registry")
only = sys.argv[sys.argv.index("--tag") + 1] if "--tag" in sys.argv else None
CAT = [("captions", ["caption", "captions", "subtitle"]), ("type", ["typography", "text", "kinetic", "title", "headline", "type"]),
       ("data", ["data", "chart", "statistics", "graph", "number", "counter", "stats"]), ("social", ["social", "instagram", "tiktok", "youtube", "x", "twitter", "notification", "chat", "message"]),
       ("ui", ["ui", "app", "device", "phone", "browser", "product", "mockup", "screen"]), ("lower", ["lower-third", "lower third", "name", "label", "badge"]),
       ("transition", ["transition", "wipe", "reveal"]), ("camera", ["camera", "3d", "depth", "parallax"]), ("map", ["map", "geo", "globe"]),
       ("bg", ["background", "texture", "gradient", "pattern", "grain"]), ("fx", ["effect", "glitch", "particles", "light", "overlay"])]
idx = []
for t in ("blocks", "components", "examples"):
    for f in sorted(glob.glob(os.path.join(G, t, "*.jpg"))):
        n = os.path.basename(f)[:-4]; meta = {}
        try: meta = json.load(open(os.path.join(REG, t, n, "registry-item.json")))
        except Exception: pass
        tags = [x.lower() for x in meta.get("tags", [])] + n.lower().split("-")
        cat = next((c for c, keys in CAT if any(k in tags for k in keys)), "other")
        idx.append({"name": n, "type": t, "cat": cat, "title": meta.get("title", n), "ar": (json.load(open(os.path.join(G, "ar.json"), encoding="utf-8")).get(n) if os.path.exists(os.path.join(G, "ar.json")) else None), "desc": meta.get("description", ""), "tags": meta.get("tags", []),
                    "dims": meta.get("dimensions"), "dur": meta.get("duration"), "img": os.path.relpath(f, D)})
json.dump(idx, open(os.path.join(G, "index.json"), "w"), ensure_ascii=False, indent=1)
os.makedirs(os.path.join(G, "sheets"), exist_ok=True)
AR = json.load(open(os.path.join(G, "ar.json"), encoding="utf-8")) if os.path.exists(os.path.join(G, "ar.json")) else {}
FD = os.path.join(D, "..", "engine", "fonts")
try: font = ImageFont.truetype(os.path.join(FD, "cairo-700.ttf"), 17); small = ImageFont.truetype(os.path.join(FD, "cairo-400.ttf"), 12)
except Exception: font = small = ImageFont.load_default()
cats = sorted(set(x["cat"] for x in idx))
for c in cats:
    if only and c != only: continue
    its = [x for x in idx if x["cat"] == c]
    for p in range(0, len(its), 12):
        page = its[p:p + 12]; cw, ch = 400, 250
        sheet = Image.new("RGB", (cw * 4, ch * 3), (12, 14, 20)); dr = ImageDraw.Draw(sheet)
        for i, x in enumerate(page):
            im = Image.open(os.path.join(D, x["img"])); w, h = im.size
            mid = im.crop((w // 3 + 2, 0, 2 * w // 3, h)) if w > h * 2 else im
            mid.thumbnail((cw - 8, ch - 30)); X, Y = (i % 4) * cw, (i // 4) * ch
            sheet.paste(mid, (X + (cw - mid.width) // 2, Y + 4)); t = AR.get(x["name"], {}).get("t", x["title"])
            dr.text((X + cw - 8, Y + ch - 24), t, fill=(244, 242, 238), font=font, anchor="ra", direction="rtl") if hasattr(ImageFont, "Layout") else dr.text((X + 8, Y + ch - 24), t, fill=(244, 242, 238), font=font)
            dr.text((X + 8, Y + ch - 20), x["name"][:30], fill=(139, 108, 255), font=small)
        sheet.save(os.path.join(G, "sheets", f"{c}-{p // 12 + 1}.jpg"), quality=80)
from collections import Counter
print("✅", len(idx), "قطعة ·", dict(Counter(x["cat"] for x in idx)))
