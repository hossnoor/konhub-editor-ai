#!/usr/bin/env python3
"""auto — الخطوات الثابتة بأمر واحد، بترتيبها، وتكمل من وين وقفت (V1.11). القرارات (القص بالمعنى، الموشن، الزوم) تبقى للمخرج.

  auto.py prep <video> <work>     قبل الإخراج: init ← transcribe ← realign ← verbatim ← retakes ← analyze (بالمحتوى)
                                  الناتج: <work>/prep.md — كل اللي تحتاج تقراه بملف واحد
  auto.py finish <work>           بعد ما تكتب cut/zoom/reel/pro: فحص القص (joins · audit) ← pro.py أو (zoom · layout · render) ← review pack
        --check                   الفحوص الرخيصة بس، بدون رندر
  auto.py endcard <work> <out.mp4> --source <الأصل> [--script <endcard.py>]
                                  بطاقة الختام حقة الـGuideline، والفيديو ينسخ كما هو وما ينضغط من جديد إلا ذيله
كل خطوة ووقتها بـ<work>/auto.log. خطوة طاحت؟ صلّح السبب وأعد نفس الأمر: الجاهز ما ينعاد. --redo <خطوة> يعيدها."""
import glob, hashlib, importlib.util, json, os, re, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.normpath(os.path.join(HERE, "..", "engine")); PY = sys.executable
REEL = os.path.join(HERE, "reel.py")

def sig(*files):
    h = hashlib.sha1()
    for f in files:
        if os.path.exists(f): st = os.stat(f); h.update(f"{os.path.basename(f)}{st.st_size}{st.st_mtime_ns}".encode())
    return h.hexdigest()[:16]

class Run:
    def __init__(s, w):
        s.w = w; s.sf = os.path.join(w, "auto.json"); s.t0 = time.time(); s.out = {}
        try: s.st = json.load(open(s.sf, encoding="utf-8"))
        except Exception: s.st = {}
    def step(s, name, cmd, key="", must=True, redo=False):
        lf = os.path.join(s.w, "auto", name + ".txt"); os.makedirs(os.path.dirname(lf), exist_ok=True)
        if s.st.get(name) == key and key and os.path.exists(lf) and not redo and name not in REDO:
            print(f"⏭️ {name} (جاهز)", flush=True); s.out[name] = open(lf, encoding="utf-8").read(); return True
        t = time.time(); print(f"▶ {name}…", flush=True)
        r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace"); d = time.time() - t
        s.out[name] = r.stdout; open(lf, "w", encoding="utf-8").write(r.stdout)
        open(os.path.join(s.w, "auto.log"), "a", encoding="utf-8").write(f"{time.strftime('%F %T')} {name} {d:.0f}s {'ok' if not r.returncode else 'FAIL'}\n")
        if r.returncode:
            s.st.pop(name, None); json.dump(s.st, open(s.sf, "w")); print(f"{'❌' if must else '⚠️'} {name} طاح ({d:.0f}ث) — {lf}\n" + "\n".join(r.stdout.strip().splitlines()[-6:]), flush=True)
            if must: sys.exit(1)
            return False
        s.st[name] = key; json.dump(s.st, open(s.sf, "w")); print(f"   ✅ {d:.0f}ث", flush=True); return True

def prep(video, w):
    os.makedirs(w, exist_ok=True); r = Run(w); k = sig(video); p = lambda f: os.path.join(w, f); R = lambda *a: [PY, REEL, *a]
    r.step("init", R("init", video, w), k)
    r.step("transcribe", R("transcribe", w), k)
    r.step("realign", R("realign", w), k, must=False)
    r.step("verbatim", [PY, os.path.join(ENG, "17_verbatim.py"), w], k)
    r.step("retakes", R("retakes", w), k, must=False)
    r.step("words", R("words", w), "", must=False)
    r.step("analyze", R("analyze", w), k, must=False)
    rd = lambda f: open(p(f), encoding="utf-8").read().strip() if os.path.exists(p(f)) else "(ما طلع)"
    open(p("prep.md"), "w", encoding="utf-8").write(
        f"# تجهيز — اقرأه كامل قبل أي قرار\n\n## الملف\n{r.out['init'].strip()}\n\n## التفريغ الحرفي (زمن الأصل) ← منه slips.json\n```\n{rd('verbatim.txt')}\n```\n\n"
        f"## الكلمات المرقّمة ← منها regroup\n```\n{r.out.get('words', '').strip()}\n```\n\n## إعادات محتملة\n```\n{r.out.get('retakes', '').strip()}\n```\n\n## التحليل\n{rd('brief_draft.md')}\n")
    print(f"✅ {p('prep.md')} · {time.time() - r.t0:.0f}ث\n→ الجاي (إخراج): slips.json · regroup · fixes.json · brief.md · plan.md")

def finish(w):
    r = Run(w); p = lambda f: os.path.join(w, f); R = lambda *a: [PY, REEL, *a]
    if not os.path.exists(p("speech.wav")): sys.exit("❌ شغّل cut أول")
    kc = sig(p("cut.json"), p("speech.wav"))
    r.step("joins", R("joins", w), kc, must=False); r.step("audit", [PY, os.path.join(ENG, "18_audit.py"), w], sig(p("cut.json"), p("speech.wav"), p("zoom.json")), must=False)
    for n in ("joins", "audit"):
        bad = [l for l in r.out.get(n, "").splitlines() if "⚠️" in l or "❌" in l]
        if bad: print(f"👂 {n}:\n" + "\n".join("   " + b for b in bad[:12]), flush=True)
    if "--check" in sys.argv: return
    if os.path.exists(p("pro.json")): r.step("pro+render", [PY, os.path.join(HERE, "pro.py"), w])
    else:
        r.step("zoom", R("zoom", w, *(["--force"] if "--force" in sys.argv else []))); r.step("layout", R("layout", w)); r.step("render", R("render", w, "--force"))
    print("\n".join(r.out.get("pro+render", r.out.get("render", "")).strip().splitlines()[-3:]))
    r.step("review-pack", [PY, os.path.join(HERE, "review.py"), "pack", w], must=False)
    print(f"✅ خلص بـ{time.time() - r.t0:.0f}ث ← المراجع الداخلي على {p('review')}")

# ── الختام: endcard.py يبقى مثل ما هو عند المستخدم؛ نبدّل بس آخر ضغطة (كل الفيديو) بنسخ + ذيل
def frames(f): return int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip().strip(",") or 0)

def join_tail(video, seg0, newtail, audio_fc, out, tmp):
    """الفيديو لين آخر فريم أساسي قبل seg0 ينسخ بايت ببايت؛ الباقي + الذيل الجديد ينضغطون بنفس إعدادات الرندر. يرجع False لو ما ينفع اللصق."""
    sys.argv, keep = [REEL], sys.argv
    sp = importlib.util.spec_from_file_location("reel", REEL); rl = importlib.util.module_from_spec(sp); sp.loader.exec_module(rl); sys.argv = keep
    n0 = round(seg0 * 30)
    kf = [round(float(x.split(",")[0]) * 30) for x in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-skip_frame", "nokey", "-show_entries", "frame=pts_time", "-of", "csv=p=0", video], capture_output=True, text=True).stdout.split() if x[:1].isdigit()]
    K = max([k for k in kf if k <= n0], default=0)
    if K < 60: return False
    head, tail, lst, vo = (os.path.join(tmp, x) for x in ("j_head.mp4", "j_tail.mp4", "j.txt", "j_v.mp4"))
    sh = lambda *a: subprocess.run(a, check=True)
    nt = frames(newtail)
    sh("ffmpeg", "-v", "error", "-y", "-i", video, "-map", "0:v", "-c", "copy", "-frames:v", str(K), "-video_track_timescale", "15360", head)
    sh("ffmpeg", "-v", "error", "-y", "-ss", f"{(K - 0.5) / 30:.5f}", "-i", video, "-i", newtail, "-filter_complex",
       f"[0:v]trim=end_frame={n0 - K},setpts=N/30/TB,fps=30,setsar=1[a];[1:v]setpts=N/30/TB,fps=30,setsar=1[b];" + ("[a][b]concat=n=2:v=1:a=0,format=yuv420p[v]" if n0 > K else "[a]nullsink;[b]format=yuv420p[v]"),
       "-map", "[v]", *rl.VENC, "-video_track_timescale", "15360", tail)
    ex = lambda f: subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=extradata_hash", "-show_data_hash", "md5", "-of", "csv=p=0", f], capture_output=True, text=True).stdout
    if ex(head) != ex(tail): return False                                  # إعدادات ترميز مختلفة ← اللصق ما يصير آمن
    open(lst, "w").write("file 'j_head.mp4'\nfile 'j_tail.mp4'\n")
    sh("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-video_track_timescale", "15360", vo)
    if frames(vo) != n0 + nt: return False
    if subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", vo, "-f", "null", "-"], capture_output=True).returncode: return False
    sh("ffmpeg", "-v", "error", "-y", "-i", video, "-i", newtail, "-i", vo, "-filter_complex", audio_fc, "-map", "2:v", "-map", "[au]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", out)
    return True

def endcard(w, out):
    a = lambda k: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else None
    sc = a("--script") or next(iter(sorted(glob.glob(os.path.expanduser("~/.claude/plugins/**/konhub-editor-ai-guideline/scripts/endcard/endcard.py"), recursive=True), key=os.path.getmtime, reverse=True)), None)
    if not sc: sys.exit("❌ ما لقيت endcard.py بالـGuideline — حدده بـ--script")
    try: name = json.load(open(os.path.join(w, "reel.json"), encoding="utf-8")).get("name") or "reel"
    except Exception: name = "reel"
    video = a("--video") or os.path.join(w, name + ".mp4")
    sp = importlib.util.spec_from_file_location("endcard", sc); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); orig = m.sh
    def sh(*c, **k):
        fc = c[c.index("-filter_complex") + 1] if "-filter_complex" in c else ""
        mt = re.match(r"\[0:v\]trim=0:([\d.]+).*?\[v\];(.*\[au\])$", fc, re.S)
        if c[0] == "ffmpeg" and c[-1] == out and mt and "concat=n=2:v=1" in fc:
            try:
                if join_tail(video, float(mt[1]), c[[i for i, x in enumerate(c) if x == "-i"][1] + 1], mt[2], out, w): print("⚡ الختام: الفيديو انتسخ كما هو، والذيل بس انضغط"); return
            except subprocess.CalledProcessError as e: print("⚠️ اللصق السريع ما ضبط:", e)
            print("↩️ أرجع للطريقة الكاملة")
        return orig(*c, **k)
    m.sh = sh; sys.argv = [sc, video, out, "--work", os.path.join(w, "endcard")] + (["--source", a("--source")] if a("--source") else []) + (["--pill-y", a("--pill-y")] if a("--pill-y") else [])
    m.main()

if __name__ == "__main__":
    A = [x for x in sys.argv[1:] if not x.startswith("--")]; REDO = [sys.argv[i + 1] for i, x in enumerate(sys.argv[:-1]) if x == "--redo"]
    if len(A) < 2 or A[0] not in ("prep", "finish", "endcard"): sys.exit(__doc__)
    if A[0] == "prep": prep(os.path.abspath(A[1]), os.path.abspath(A[2]))
    elif A[0] == "finish": finish(os.path.abspath(A[1]))
    else: endcard(os.path.abspath(A[1]), os.path.abspath(A[2]))
