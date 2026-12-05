#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Re-render the 36 moments (pro/fx36) previews in the Konhub Look, on the shared stand-in figure.

  python3 render_fx36.py [--palette night] [--only glitch,polaroid] [--stills] [--job /tmp/kh_fx_job]

Prepares one work folder (FX_JOB) the engine reuses: clip.mp4, face.json, the cut-out frames (cut15/fg/*.webp)
and card images — so no detection model is needed. Writes pro/fx36/previews/<id>.mp4 (720×1280) + <id>.webp.
"""
import argparse, json, math, os, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
FX = ROOT / "pro" / "fx36"
SECS = 5.0

def env(job, palette):
    return dict(os.environ, FX_JOB=str(job), KONHUB_LOOK=palette)

def prepare(job, palette, face_job):
    job.mkdir(parents=True, exist_ok=True)
    if not (face_job / "source.mp4").exists():
        subprocess.run([sys.executable, str(HERE / "standin_job.py"), str(face_job), "--palette", palette, "--seconds", str(SECS)], check=True)
    if not (job / "clip.mp4").exists():
        shutil.copy(face_job / "source.mp4", job / "clip.mp4")
    (job / "face.json").write_text(json.dumps({"found": True, "x": 0.5, "y": round(770 / 1920, 4), "size": round(344 / 1080, 4), "top": round(545 / 1920, 4)}))
    for fps in (15, 30):
        fg = job / f"cut{fps}" / "fg"; fr = job / f"cut{fps}" / "frames"
        if fg.exists() and any(fg.iterdir()): continue
        fg.mkdir(parents=True, exist_ok=True); fr.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(job / "clip.mp4"), "-vf", f"fps={fps}", "-q:v", "2", str(fr / "%06d.jpg")], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-c:v", "libvpx-vp9", "-i", str(face_job / "person.webm"), "-vf", f"fps={fps}",
                        "-c:v", "libwebp", "-lossless", "0", "-q:v", "90", str(fg / "%06d.webp")], check=True)
    img = job / "_images"
    if not img.exists():
        img.mkdir(); [shutil.copy(p, img / p.name) for p in sorted((face_job / "thumbs").glob("*.jpg"))] if (face_job / "thumbs").exists() else None
    return img

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--palette", default="night"); ap.add_argument("--only", default="")
    ap.add_argument("--stills", action="store_true"); ap.add_argument("--job", default="/tmp/kh_fx_job")
    ap.add_argument("--face-job", default="/tmp/kh_face_job"); ap.add_argument("--out", default=str(FX / "previews"))
    a = ap.parse_args()
    job = Path(a.job); img = prepare(job, a.palette, Path(a.face_job))
    ids = [e["id"] for e in json.loads((FX / "effects.json").read_text(encoding="utf-8"))]
    ids = [i for i in ids if not a.only or i in a.only.split(",")]
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    base = ["--name", "سارة", "--handle", "@sara", "--images", str(img)]
    for i in ids:
        if a.stills:
            dst = job / "stills" / f"{i}.png"; dst.parent.mkdir(exist_ok=True)
            subprocess.run(["node", str(FX / "scripts" / "effects.mjs"), "still", i, str(job / "clip.mp4"), "--out", str(dst), *base], env=env(job, a.palette), check=False)
            continue
        tmp = job / f"{i}.mp4"
        r = subprocess.run(["node", str(FX / "scripts" / "effects.mjs"), "render", i, str(job / "clip.mp4"), "--hd", "--out", str(tmp), *base], env=env(job, a.palette))
        if r.returncode or not tmp.exists(): print("✗", i); continue
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-an", "-vf", "scale=720:1280:flags=lanczos", "-c:v", "libx264", "-crf", "24", "-preset", "veryfast",
                        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out / f"{i}.mp4")], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-vf", "fps=12,scale=240:-2", "-frames:v", "60", "-loop", "0", "-q:v", "70", str(out / f"{i}.webp")], check=True)
        print("✅", i, flush=True)

if __name__ == "__main__":
    main()
