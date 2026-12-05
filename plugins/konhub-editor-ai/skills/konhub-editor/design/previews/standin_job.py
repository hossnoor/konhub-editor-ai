#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Stand-in talking-head job for the face / effects engine previews (same figure as the moves previews).

  python3 standin_job.py <job-dir> [--palette night] [--seconds 6]

Writes what scripts/track.py would: source.mp4 (person + room), room.mp4 (room only), person.webm (person with alpha),
matte.mp4, track.json (face path from the figure's own geometry — exact, no detection needed).
"""
import argparse, json, math, os, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
MOTION = ROOT / "studio" / "motion"
LOOK = json.loads((HERE.parent / "konhub-look.json").read_text(encoding="utf-8"))

SCENES = {
    "source": "FX.K.video(ctx)(ctx.X);",
    "room": "FX.K.video(ctx,{figure:false})(ctx.X);",
    "matte": "ctx.X.fillStyle='#000';ctx.X.fillRect(0,0,1080,1920);FX.K.figure(ctx.X,ctx.P,lt,{matte:true});",
}

def env():
    return dict(os.environ, CHROME=os.environ.get("CHROME", "/usr/bin/google-chrome"),
                NODE_PATH=os.pathsep.join(filter(None, [os.path.expanduser("~/.konhub-editor-ai/node_modules"), "/opt/npm-tools/node_modules", os.environ.get("NODE_PATH")])))

def render(kind, work, pal, secs, fps):
    d = work / kind; shutil.rmtree(d, ignore_errors=True); (d / "scenes").mkdir(parents=True)
    (d / "scenes" / "s.js").write_text(
        f"MOTION.scene({{id:'s',start:0,end:{secs},draw(T,lt,ctx){{const FX=ctx.FX;FX._kt=lt;{SCENES[kind]}}}}});", encoding="utf-8")
    proj = {"name": kind, "fps": fps, "width": 1080, "height": 1920, "bpm": 120, "beatsPerBar": 4, "beatOffset": 0, "palette": pal,
            "fonts": {"display": "Cairo", "body": "Cairo", "num": "Cairo"}, "post": {"grain": 0.0 if kind == "matte" else 0.02, "vignette": 0.0},
            "scenes": [{"id": "s", "file": "scenes/s.js", "start": 0, "end": secs}]}
    (d / "project.json").write_text(json.dumps(proj), encoding="utf-8")
    subprocess.run(["node", str(MOTION / "render.js"), str(d), "all", "--fresh", "--workers", "4"], env=env(), check=True)
    return next((d / "renders").glob("video*.mp4"))

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("job"); ap.add_argument("--palette", default="night")
    ap.add_argument("--seconds", type=float, default=6.0); ap.add_argument("--fps", type=int, default=30)
    a = ap.parse_args()
    job = Path(a.job).resolve(); job.mkdir(parents=True, exist_ok=True); work = job / "_standin"
    pal = dict(LOOK["palettes"][a.palette]); pal.pop("label", None)
    vids = {k: render(k, work, pal, a.seconds, a.fps) for k in SCENES}
    shutil.copy(vids["source"], job / "source.mp4"); shutil.copy(vids["room"], job / "room.mp4"); shutil.copy(vids["matte"], job / "matte.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(vids["source"]), "-i", str(vids["matte"]), "-filter_complex",
                    "[1:v]format=gray[m];[0:v][m]alphamerge,format=yuva420p", "-c:v", "libvpx-vp9", "-b:v", "0", "-crf", "30",
                    "-pix_fmt", "yuva420p", "-auto-alt-ref", "0", str(job / "person.webm")], check=True)
    # face path: the figure's head (moves.js FX.K.figure) — centre x 540+6·sin(1.3t), centre y 770+5·sin(2.1t), width 344, top 545
    n = int(round(a.seconds * a.fps)); face, top = [], []
    for i in range(n):
        t = i / a.fps; sw = 6 * math.sin(t * 1.3); nod = 5 * math.sin(t * 2.1)
        face.append([round((540 + sw) / 1080, 5), round((770 + nod) / 1920, 5), round(344 / 1080, 5)]); top.append(round((545 + nod) / 1920, 5))
    lum = 0.3 * int(pal["bg"][1:3], 16) + 0.59 * int(pal["bg"][3:5], 16) + 0.11 * int(pal["bg"][5:7], 16)
    (job / "track.json").write_text(json.dumps({"fps": a.fps, "fr": f"{a.fps}/1", "width": 1080, "height": 1920, "frames": n, "duration": n / a.fps,
                                                "static": True, "audio": False, "matte": "standin", "bg_luma": round(lum / 255, 3), "face": face, "top": top}), encoding="utf-8")
    shutil.rmtree(work, ignore_errors=True)
    print("✅ stand-in job:", job)

if __name__ == "__main__":
    main()
