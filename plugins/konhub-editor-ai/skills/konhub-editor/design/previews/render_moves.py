#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Re-render the motion-moves previews in the Konhub Look.

  python3 render_moves.py [--palette night] [--only caption,counter] [--work /tmp/kmoves] [--scale 0.5] [--contact]

Builds one motion project (one scene per move, from moves_demo.py), renders it with studio/motion/render.js,
then cuts studio/motion/moves/previews/<n>.mp4 for each move. --contact only renders a still contact sheet (fast QA).
"""
import argparse, json, os, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]                      # plugins/konhub-editor-ai
MOTION = ROOT / "studio" / "motion"
LOOK = json.loads((HERE.parent / "konhub-look.json").read_text(encoding="utf-8"))
sys.path.insert(0, str(HERE))
from moves_demo import D  # noqa: E402

def js_str(s):
    return "'" + s.replace("\\", "\\\\").replace("'", "\\'") + "'"

def scene_js(mid, name, start, dur, spec):
    lines = [f"MOTION.scene({{id:'{mid}',start:{start:.3f},end:{start + dur:.3f},draw(T,lt,ctx){{",
             "const X=ctx.X,P=ctx.P,FX=ctx.FX; FX._kt=lt;",
             "const V=FX.K.video(ctx),PER=FX.K.person(ctx),VAT=FX.K.at(V),PAT=FX.K.at(PER),"
             "A=FX.K.scene(ctx,'المشهد الأول',0),B=FX.K.scene(ctx,'المشهد الثاني',1);",
             "FX.K.stage(ctx,lt);"]
    if spec.get("bg") == "video":
        lines.append("V(X);")
    if spec.get("card"):
        x, y, w, h = spec["card"]
        lines.append(f"FX.K.card(ctx,lt,{{x:{x},y:{y},w:{w},h:{h}}},{{s:0}});")
    lines.append("try{")
    if spec.get("o", "null") != "null":
        lines.append(f"const o={spec['o']}; FX['{mid}'](ctx,lt,o);")
    if spec.get("custom"):
        lines.append(spec["custom"])
    lines.append(f"}}catch(e){{ if(!FX._err) FX._err={{}}; if(!FX._err['{mid}']){{FX._err['{mid}']=1; console.error('MOVE {mid}: '+e.message);}} }}")
    lines.append(f"FX.K.chip(ctx,lt,{js_str(name)},540,150,{{s:0,size:36}});")
    lines.append("}});")
    return "\n".join(lines)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--palette", default="night"); ap.add_argument("--only", default="")
    ap.add_argument("--work", default="/tmp/kmoves"); ap.add_argument("--scale", default="0.5")
    ap.add_argument("--contact", action="store_true"); ap.add_argument("--out", default=str(MOTION / "moves" / "previews"))
    ap.add_argument("--at", type=float, default=0.62, help="contact-sheet time as a fraction of each preview")
    a = ap.parse_args()
    cat = json.loads((MOTION / "moves" / "catalog.json").read_text(encoding="utf-8"))["moves"]
    only = set(filter(None, a.only.split(",")))
    moves = [m for m in cat if (not only or m["id"] in only)]
    missing = [m["id"] for m in moves if m["id"] not in D]
    if missing: print("⚠ no demo spec:", ", ".join(missing))
    moves = [m for m in moves if m["id"] in D]
    work = Path(a.work) / a.palette
    shutil.rmtree(work, ignore_errors=True); (work / "scenes").mkdir(parents=True)
    pal = dict(LOOK["palettes"][a.palette]); pal.pop("label", None)
    scenes, t, spans = [], 0.0, []
    for m in moves:
        spec = D[m["id"]]; dur = spec.get("dur", 4.0)
        (work / "scenes" / f"{m['id']}.js").write_text(scene_js(m["id"], m["name"], t, dur, spec), encoding="utf-8")
        scenes.append({"id": m["id"], "file": f"scenes/{m['id']}.js", "start": round(t, 3), "end": round(t + dur, 3)})
        spans.append((m, t, dur)); t += dur
    proj = {"name": "konhub moves previews", "fps": 30, "width": 1080, "height": 1920, "bpm": 120, "beatsPerBar": 4, "beatOffset": 0,
            "palette": pal, "fonts": {"display": "Cairo", "body": "Cairo", "num": "Cairo"}, "post": {"grain": 0.03, "vignette": 0.1}, "scenes": scenes}
    (work / "project.json").write_text(json.dumps(proj, ensure_ascii=False, indent=1), encoding="utf-8")
    env = dict(os.environ, CHROME=os.environ.get("CHROME", "/usr/bin/google-chrome"),
               NODE_PATH=os.pathsep.join(filter(None, [os.path.expanduser("~/.konhub-editor-ai/node_modules"), "/opt/npm-tools/node_modules", os.environ.get("NODE_PATH")])))
    if a.contact:
        ts = [f"{s + d * a.at:.2f}" for _, s, d in spans]
        subprocess.run(["node", str(MOTION / "render.js"), str(work), "preview", *ts, "--scale", "0.25"], env=env, check=True)
        print(work / "renders" / "preview"); return
    subprocess.run(["node", str(MOTION / "render.js"), str(work), "all", "--scale", a.scale, "--fresh", "--workers", "4"], env=env, check=True)
    vid = next((work / "renders").glob("video*.mp4"))
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    for m, s, d in spans:
        dst = out / f"{m['n']:02d}.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s:.3f}", "-i", str(vid), "-t", f"{d:.3f}", "-an",
                        "-c:v", "libx264", "-crf", "24", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(dst)], check=True)
    print(f"✅ {len(spans)} previews → {out}")

if __name__ == "__main__":
    main()
