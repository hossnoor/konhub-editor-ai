#!/usr/bin/env python3
"""fx36 — يركّب واحد من الـ36 مؤثر (Dryxio، مُعرّب) على مقطع من الفيديو النهائي ويرجّعه مكانه.

  python3 fx36.py list
  python3 fx36.py <video> <effect> <start> <dur> [--word ..] [--headline ..] [--title ..] [--name ..]
                  [--handle ..] [--comment ..] [--kicker ..] [--accent #hex] [--grade none] [--props JSON]
                  [--font Cairo] [--out out.mp4] [--still]

- الصوت الأصلي يبقى كما هو (المؤثر يغيّر الصورة فقط).
- فيديو HDR (HLG): المقطع يتحول SDR للرندر ثم يرجع HLG بنفس الإشارة، وباقي الفيديو ما ينلمس (إعادة ترميز بنفس الخصائص).
- الخط: --font أو theme.json بمجلد الشغل أو ثمانية.
- الشدة: هذي مؤثرات «لحظة» — للشدة 1–2 فقط، لحظة وحدة لكل 20–30 ث بالكثير (COMPOSER.md).
"""
import json, os, subprocess, sys, tempfile, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
FX = os.path.abspath(os.path.join(HERE, "..", "..", "..", "pro", "fx36"))


def env():
    e = dict(os.environ)
    p = os.path.expanduser("~/.konhub-editor-ai/env")
    if os.path.exists(p):
        for ln in open(p):
            ln = ln.strip().replace("export ", "")
            if "=" in ln and not ln.startswith("#"):
                k, v = ln.split("=", 1); e.setdefault(k, v.strip('"'))
    if e.get("CHROME_PATH"): e.setdefault("FCM_BROWSER", e["CHROME_PATH"])
    return e


def probe(v):
    js = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
        "stream=width,height,color_transfer,color_primaries,r_frame_rate,pix_fmt", "-of", "json", v],
        capture_output=True, text=True).stdout)["streams"][0]
    js["hdr"] = js.get("color_transfer") in ("arib-std-b67", "smpte2084")
    return js


def main():
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"): print(__doc__); return
    E = env()
    if a[0] == "list":
        subprocess.run(["node", "scripts/effects.mjs", "list"], cwd=FX, env=E); return
    video, eff, start, dur = a[0], a[1], float(a[2]), float(a[3]); rest = a[4:]
    opt = {}; i = 0; passthru = []
    while i < len(rest):
        k = rest[i]
        if k in ("--out", "--font"): opt[k[2:]] = rest[i + 1]; i += 2; continue
        if k == "--still": opt["still"] = True; i += 1; continue
        passthru += [k, rest[i + 1]]; i += 2
    wd = os.path.dirname(os.path.abspath(video))
    font = opt.get("font")
    if not font:
        try: font = json.load(open(os.path.join(wd, "theme.json"))).get("font")
        except Exception: font = None
    if font: E["HOSS_FONT"] = font
    # التلوين (grade): افتراضي Dryxio نفسه (warm) — الـGuideline أو المخرج يمرّر --grade none|cool|bw
    P = probe(video); tmp = tempfile.mkdtemp(prefix="fx36_")
    seg = os.path.join(tmp, "seg.mp4")
    vf = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
    if P["hdr"]:
        vf = ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,"
              "zscale=t=bt709:m=bt709:r=tv,format=yuv420p," + vf)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(start), "-t", str(dur), "-i", video, "-vf", vf,
                    "-c:v", "libx264", "-crf", "14", "-preset", "veryfast", "-c:a", "aac", seg], check=True)
    rend = os.path.join(tmp, "fx.mp4" if not opt.get("still") else "fx.jpg")
    cmd = ["node", "scripts/effects.mjs", "still" if opt.get("still") else "render", eff, seg, "--hd", "--fast", "--out", rend] + passthru
    r = subprocess.run(cmd, cwd=FX, env=E)
    if r.returncode or not os.path.exists(rend): sys.exit("❌ فشل رندر المؤثر")
    if opt.get("still"):
        out = opt.get("out") or os.path.join(wd, f"fx36_{eff}.jpg"); shutil.copy(rend, out); print("→", out); return
    out = opt.get("out") or os.path.splitext(video)[0] + f"_fx-{eff}.mp4"
    W, H = int(P["width"]), int(P["height"])
    back = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setpts=PTS-STARTPTS+{start}/TB"
    enc = ["-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p"]
    if P["hdr"]:
        back = ("setparams=range=pc:color_primaries=bt709:color_trc=bt709:colorspace=bt470bg,zscale=t=linear:npl=203,format=gbrpf32le,"
                "zscale=t=arib-std-b67:p=bt2020:m=bt2020nc:r=tv:npl=203,format=yuv420p10le," + back)
        enc = ["-c:v", "libx265", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p10le", "-tag:v", "hvc1",
               "-color_primaries", "bt2020", "-color_trc", "arib-std-b67", "-colorspace", "bt2020nc",
               "-x265-params", "log-level=error:colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc"]
    fc = f"[1:v]{back}[fx];[0:v][fx]overlay=eof_action=pass:enable='between(t,{start},{start + dur})'[v]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", rend, "-filter_complex", fc, "-map", "[v]", "-map", "0:a?",
                    "-c:a", "copy"] + enc + [out], check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    print("→", out, "(لو المصدر آيفون: شغّل reel.py finish لإرجاع بيانات Dolby Vision/amve)" if P["hdr"] else "")


if __name__ == "__main__":
    main()
