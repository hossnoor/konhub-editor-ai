#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Re-render the face-engine (pro/facecam) previews in the Konhub Look, on the shared stand-in figure.

  python3 render_face.py [--palette night] [--only glass-graph,name-tag] [--stills] [--job /tmp/kh_face_job]

Writes pro/facecam/demo/<name>.mp4 (720×1280) and <name>.webp (animated thumbnail, 240×426).
--stills renders one frame per effect into <job>/stills for a quick check instead.
"""
import argparse, json, os, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
FC = ROOT / "pro" / "facecam"
LOOK = json.loads((HERE.parent / "konhub-look.json").read_text(encoding="utf-8"))
SECS = 5.0

E = lambda fx, **o: dict(fx=fx, start=0.25, end=SECS - 0.05, **o)
PLANS = {
    "glass-graph":      E("glass-graph", text="المشاهدات هالشهر", **{"from": "1,204"}, to="412K"),
    "locked-on":        E("locked-on"),
    "lean-in":          dict(fx="lean-in", start=1.2, end=SECS - 0.05),
    "slow-push":        E("slow-push"),
    "spotlight":        E("spotlight", text="ركّز"),
    "backdrop-word":    E("backdrop-word", text="كون هب"),
    "carousel-spin":    E("carousel-spin"),
    "orbit":            E("orbit"),
    "glass-widgets":    E("glass-widgets"),
    "grade":            E("grade", grade="warm"),
    "over-the-shoulder": E("over-the-shoulder", before="1,204 مشاهدة", after="412K مشاهدة", before_label="قبل", after_label="بعد"),
    "freeze-frame":     dict(fx="freeze-frame", start=1.4, end=SECS - 0.05),
    "tier-list":        E("tier-list"),
    "text-behind":      E("text-behind", text="ينتشر"),
    "color-grade":      E("color-grade"),
    "editorial-hook":   E("kinetic-caption", style="editorial", text="_لو تبي_ / محتوى أقوى"),
    "podcast-hook":     E("kinetic-caption", style="podcast", text="_السر كله_ / بأول ثانية"),
    "kinetic-caption":  E("kinetic-caption", text="_كل كلمة_ / بوقتها"),
    "window-cards":     E("window-cards", title="أعمالي"),
    "name-tag":         E("name-tag", name="سارة الأحمد", role="صانعة محتوى"),
    "silhouette-intro": E("silhouette-intro"),
    "bottom-fade":      E("bottom-fade"),
    "prop-3d":          E("prop-3d", model="trophy"),
    "kallaway-split":   E("kallaway-split"),
    "chat-render":      {"effects": [], "intro": {"command": "/konhub", "description": "منتج هالفيديو بأسلوبي", "seconds": 3.5}},
}

def env():
    return dict(os.environ, FCM_BROWSER=os.environ.get("FCM_BROWSER", "/usr/bin/google-chrome"))

def thumbs(job, pal):
    """Card images in the theme colours (carousel-spin, orbit, window-cards)."""
    from PIL import Image, ImageDraw, ImageFont
    d = job / "thumbs"; shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
    font = ImageFont.truetype(str(ROOT / "skills" / "konhub-editor" / "engine" / "fonts" / "cairo-900.ttf"), 92)
    titles = ["فكرة", "هوك", "قصة", "إيقاع", "كابشن", "صوت", "ألوان", "نشر", "تفاعل"]
    hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
    for i, t in enumerate(titles):
        a, b = (hx(pal["acc"]), hx(pal["acc2"])) if i % 2 == 0 else (hx(pal["surface"]), hx(pal["acc"]))
        im = Image.new("RGB", (540, 960)); px = im.load()
        for y in range(960):
            k = y / 959; c = tuple(int(a[j] + (b[j] - a[j]) * k) for j in range(3))
            for x in range(540): px[x, y] = c
        dr = ImageDraw.Draw(im); dr.ellipse((300, 120, 500, 320), fill=tuple(min(255, v + 40) for v in a))
        dr.text((270, 700), t, font=font, fill=hx(pal["onAcc"]) if i % 2 == 0 else hx(pal["ink"]), anchor="mm", direction="rtl")
        im.save(d / f"{i:02d}.jpg", quality=88)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--palette", default="night"); ap.add_argument("--only", default="")
    ap.add_argument("--stills", action="store_true"); ap.add_argument("--job", default="/tmp/kh_face_job")
    ap.add_argument("--at", default="3.0"); ap.add_argument("--out", default=str(FC / "demo"))
    a = ap.parse_args()
    pal = dict(LOOK["palettes"][a.palette]); pal.pop("label", None)
    job = Path(a.job)
    if not (job / "track.json").exists():
        subprocess.run([sys.executable, str(HERE / "standin_job.py"), str(job), "--palette", a.palette, "--seconds", str(SECS)], check=True)
    thumbs(job, pal)
    names = [n for n in PLANS if not a.only or n in a.only.split(",")]
    pdir = job / "plans"; pdir.mkdir(exist_ok=True)
    for n in names:
        p = PLANS[n]; plan = p if "effects" in p else {"effects": [p]}
        plan = dict(plan, look=a.palette)
        (pdir / f"{n}.json").write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8")
    render = FC / "remotion" / "render.mjs"
    if a.stills:
        out = job / "stills"; shutil.rmtree(out, ignore_errors=True)
        plans = ",".join(str(pdir / f"{n}.json") for n in names if n != "chat-render")
        subprocess.run(["node", str(render), "--job", str(job), "--plan", plans, "--still", a.at, "--out-dir", str(out)], env=env(), check=True)
        if "chat-render" in names:
            subprocess.run(["node", str(render), "--job", str(job), "--plan", str(pdir / "chat-render.json"), "--still", "i2.6", "--out-dir", str(out)], env=env(), check=True)
        print(out); return
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    for n in names:
        tmp = job / f"{n}.mp4"
        cmd = ["node", str(render), "--job", str(job), "--plan", str(pdir / f"{n}.json"), "--out", str(tmp), "--scale", "0.5", "--crf", "20"]
        if n == "chat-render": cmd += ["--range", "0-1.2"]
        subprocess.run(cmd, env=env(), check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-an", "-vf", "scale=720:1280:flags=lanczos", "-c:v", "libx264", "-crf", "24", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out / f"{n}.mp4")], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-vf", "fps=12,scale=240:-2", "-frames:v", "60", "-loop", "0", "-q:v", "70", str(out / f"{n}.webp")], check=True)
        print("✅", n)

if __name__ == "__main__":
    main()
