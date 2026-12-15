#!/usr/bin/env python3
"""review — حزمة المراجعة الداخلية (V5.6). المراجع وكيل مستقل (agents/konhub-reviewer.md) ما شاف الشغل وهو ينبني.

  python3 review.py pack <work> [video]     ← <work>/review/: sheets (لقطات مرقّمة بالوقت) + pack.md (كل التقارير)
  python3 review.py apply <work>            ← يقرأ review/verdict.json ويطبّق الإصلاحات الآلية الآمنة ويطبع الباقي للمخرج

اللقطات: الكفر، بداية ووسط كل نافذة موشن، كل زوم، ولقطة كل 4 ث — HDR يتحوّل للعرض فقط.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def J(w, f, d=None):
    try: return json.load(open(os.path.join(w, f), encoding="utf-8"))
    except Exception: return d


def probe(v):
    js = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
        "stream=color_transfer:format=duration", "-of", "json", v], capture_output=True, text=True).stdout)
    return float(js["format"]["duration"]), js["streams"][0].get("color_transfer") in ("arib-std-b67", "smpte2084")


def grab(v, t, out, hdr):
    vf = "scale=360:-2"
    if hdr: vf = "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p," + vf
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", v, "-frames:v", "1", "-vf", vf, out])


def pack(w, video=None):
    from PIL import Image, ImageDraw, ImageFont
    reel = J(w, "reel.json", {}) or {}
    video = video or os.path.join(w, f"{reel.get('name') or 'reel'}.mp4")
    if not os.path.exists(video): sys.exit(f"❌ ما لقيت الفيديو النهائي: {video}")
    dur, hdr = probe(video); R = os.path.join(w, "review"); os.makedirs(os.path.join(R, "f"), exist_ok=True)
    ts = {0.05: "كفر"}
    for m in reel.get("motion", []):
        a, b = float(m[0]), float(m[1]); kind = m[2] if len(m) > 2 else "موشن"
        ts[a + 0.35] = f"دخول {kind}"; ts[(a + b) / 2] = f"وسط {kind}"; ts[max(a, b - 0.3)] = f"خروج {kind}"
    for z in (J(w, "zoom.json", {}) or {}).get("zooms", [])[:30]:
        try: ts[float(z[0]) + 0.3] = "زوم"
        except Exception: pass
    t = 2.0
    while t < dur - 0.5:
        if all(abs(t - k) > 1.2 for k in ts): ts[t] = ""
        t += 4.0
    ts = dict(sorted((k, v) for k, v in ts.items() if 0 <= k < dur))
    frames = []
    for i, (t, lab) in enumerate(ts.items()):
        p = os.path.join(R, "f", f"{i:03d}.jpg"); grab(video, t, p, hdr); frames.append((t, lab, p))
    try: font = ImageFont.truetype(os.path.join(HERE, "..", "engine", "fonts", "cairo-500.ttf"), 22, layout_engine=ImageFont.Layout.RAQM)
    except Exception: font = ImageFont.load_default()
    sheets = []
    for s in range(0, len(frames), 12):
        part = frames[s:s + 12]; cols = 6; rows = (len(part) + cols - 1) // cols
        sh = Image.new("RGB", (cols * 360, rows * 680), (16, 16, 18)); d = ImageDraw.Draw(sh)
        for j, (t, lab, p) in enumerate(part):
            try: im = Image.open(p)
            except Exception: continue
            x, y = (j % cols) * 360, (j // cols) * 680; sh.paste(im, (x, y + 40))
            d.text((x + 8, y + 8), f"{t:6.2f}s  {lab}", font=font, fill=(255, 210, 120))
        out = os.path.join(R, f"sheet_{s // 12 + 1}.jpg"); sh.save(out, quality=86); sheets.append(out)
    # التقارير
    sync = J(w, "sync_check.json", {}) or {}
    an = J(w, "analysis.json", {}) or {}
    brief = ""
    for b in ("brief.md", "brief_draft.md"):
        if os.path.exists(os.path.join(w, b)): brief = open(os.path.join(w, b), encoding="utf-8").read()[:4000]; break
    e = dict(os.environ); e["NODE_PATH"] = os.path.expanduser("~/.konhub-editor-ai/node_modules") + os.pathsep + e.get("NODE_PATH", "")
    safe = subprocess.run(["node", os.path.join(HERE, "..", "engine", "08_safe_check.js"), w], capture_output=True, text=True, timeout=900, env=e) if os.path.exists(os.path.join(w, "compose.html")) else None
    md = [f"# حزمة مراجعة — {os.path.basename(video)}", f"المدة {dur:.1f} ث · {'HDR' if hdr else 'SDR'} · {len(frames)} لقطة",
          "", "## اللقطات", *[f"- {s}" for s in sheets],
          "", "## التوقيت (sync --check)", f"ضمن 35ms: {sync.get('within35', '؟')} · ضمن 70ms: {sync.get('within70', '؟')} · المتوسط {sync.get('mean_ms', '؟')}ms (الهدف ≥0.90 ضمن 70ms)",
          "", "## التحليل", "\n".join(f"- {h}" for h in (an.get("hints") or [])[:14]) or "—",
          "", "## نوافذ الموشن", *[f"- {m}" for m in reel.get("motion", [])],
          "", "## فحص المناطق الآمنة", ((safe.stdout + safe.stderr)[-1500:] if safe else "—"),
          "", "## البريف", brief or "—"]
    au = subprocess.run([sys.executable, os.path.join(HERE, "..", "engine", "18_audit.py"), w], capture_output=True, text=True, timeout=900)
    md += ["", "## ⛔ التدقيق الآلي (18_audit — نقاط القص، التكرار الباقي، إيقاع الزوم)", open(os.path.join(R, "audit.md"), encoding="utf-8").read() if os.path.exists(os.path.join(R, "audit.md")) else (au.stdout + au.stderr)[-2000:]]
    open(os.path.join(R, "pack.md"), "w", encoding="utf-8").write("\n".join(md))
    print(f"→ {os.path.join(R, 'pack.md')} · {len(sheets)} ورقة لقطات")


def apply(w):
    v = J(w, "review/verdict.json")
    if not v: sys.exit("❌ ما فيه review/verdict.json")
    print(f"الحكم: {v.get('verdict')} · الدرجة {v.get('score')}")
    reel = J(w, "reel.json", {}) or {}; changed = False
    for f in v.get("fixes", []):
        k = f.get("kind"); auto = False
        if k == "drop_motion" and "t" in f:
            n0 = len(reel.get("motion", [])); reel["motion"] = [m for m in reel.get("motion", []) if not (m[0] - 0.3 <= f["t"] <= m[1] + 0.3)]
            auto = len(reel["motion"]) < n0
        elif k == "shift_motion" and "t" in f and "by" in f:
            for m in reel.get("motion", []):
                if m[0] - 0.3 <= f["t"] <= m[1] + 0.3: m[0] = round(m[0] + f["by"], 3); m[1] = round(m[1] + f["by"], 3); auto = True
        elif k == "sfx_gain" and "value" in f:
            reel["sfxGain"] = float(f["value"]); auto = True
        elif k == "caption_style" and f.get("value"):
            reel.setdefault("caption", {})["style"] = f["value"]; auto = True
        print(("✅ طُبّق: " if auto else "🛠️ للمخرج: ") + json.dumps(f, ensure_ascii=False))
        changed |= auto
    if changed:
        json.dump(reel, open(os.path.join(w, "reel.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("↻ reel.json تحدّث — config ثم render --force ثم pack من جديد (جولتين بالكثير)")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2: print(__doc__); sys.exit(0)
    w = os.path.abspath(a[1])
    {"pack": lambda: pack(w, a[2] if len(a) > 2 else None), "apply": lambda: apply(w)}[a[0]]()
