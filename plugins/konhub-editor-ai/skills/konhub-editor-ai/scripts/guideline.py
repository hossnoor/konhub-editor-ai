#!/usr/bin/env python3
"""guideline — بلاقن «konhub-editor-ai-guideline»: ذوق وهوية وقواعد ومراجع كل مستخدم، والمخرج يرجع لها دايمًا.

  python3 guideline.py init <slug> --name "المستخدم" [--answers answers.json]
  python3 guideline.py show [slug]                   ← المخرج يقراها أول كل مشروع (يطبع identity + taste + digest)
  python3 guideline.py learn <slug> "قاعدة" [--from user|reviewer] [--type reel|podcast|...]
  python3 guideline.py refs add <slug> <file|url> [--type reel] [--note "ليش يعجبني"]
  python3 guideline.py refs digest <slug>            ← يلخّص كل المراجع لكل نوع فيديو (إيقاع، حركة، وجه، ألوان)
  python3 guideline.py package <slug> [--out dir]    ← <slug>-guideline.plugin (للتثبيت أو الرفع لجيت هب)
  python3 guideline.py sync <slug> <git-repo-dir>    ← ينسخ للمستودع ويعمل commit (الدفع push يكون من المستخدم/الجلسة)

المكان: ~/.konhub-editor-ai/guideline/<slug>/ + أي بلاقن konhub-editor-ai-guideline مثبّتة  (أو HOSS_GUIDELINE_DIR). الأولوية: طلب المستخدم الحالي > Guideline > افتراضات Hoss.
"""
import datetime, glob, json, os, re, shutil, subprocess, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(HERE, "..", "engine")
ROOT = os.environ.get("HOSS_GUIDELINE_DIR") or os.path.expanduser("~/.konhub-editor-ai/guideline")
PID = "konhub-editor-ai-guideline"
TYPES = ["reel", "talking-head", "podcast", "montage", "motion", "youtube", "ad", "thumbnail", "other"]
TODAY = lambda: datetime.date.today().isoformat()

QUESTIONS = [
    ("brand", "عندك هوية جاهزة؟ (ألوان HEX، شعار، خط) ولا نسحب الألوان من كل فيديو؟"),
    ("font", "الخط المفضل (ثمانية افتراضي — أو أي خط من مكتبة Hoss: Cairo، Tajawal، Almarai، Lalezar…)"),
    ("caption", "شكل الكابشن: سطر/سطرين، وزن، مع خلفية ولا بدون، ستايل (brand · karaoke · pop · pill · marker…)"),
    ("intensity", "مستوى المونتاج اللي تحبه: هادي ورسمي / متوسط / سريع يزغلل العين — أو حسب كل فيديو"),
    ("platforms", "المنصات والمقاسات (ريلز، تيك توك، شورتس، يوتيوب عرضي، لينكدإن…)"),
    ("audience", "جمهورك ونبرة المحتوى (بيزنس رسمي، تعليمي، ترفيهي، سرد قصص…)"),
    ("sound", "المؤثرات الصوتية: همس / واضحة / بدون — والميمز الصوتية مسموحة؟"),
    ("music", "موسيقى خلفية: أبدًا / بطلب فقط / دايمًا هادية"),
    ("never", "أشياء ما تبيها أبدًا (مثال: زوم كثير، إيموجي، ألوان نيون، كلمة خلف الراس…)"),
    ("love", "أشياء تحبها دايمًا (مثال: عدّاد للأرقام، كرت للمتحدث، قص مشدود…)"),
    ("refs", "روابط أو ملفات فيديوهات تعجبك كمرجع (لأي نوع: ريلز، بودكاست، مونتاج، موشن)"),
]


def gdir(slug): return os.path.join(ROOT, slug)
def J(p, d=None):
    try: return json.load(open(p, encoding="utf-8"))
    except Exception: return d
def WJ(p, o): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(o, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def skill_md(slug, ident):
    nm = ident.get("name") or slug
    return f"""---
name: konhub-editor-ai-guideline
description: "{nm} Guideline — personal taste, identity and reference digest for {nm}'s videos. Konhub Editor AI's director reads it at the start of every project and the reviewer checks the final edit against it. Use whenever editing, directing or reviewing any video for {nm}."
---

# {nm} Guideline

Read this before planning any edit for {nm}: run `python3 <konhub-editor-ai>/skills/konhub-editor-ai/scripts/guideline.py show`, or read the files next to this SKILL.md. Priority order: what {nm} asks for in the current request, then this Guideline, then Hoss defaults.

- `identity.json` holds the brand: colours, font, logo, handle, platforms and caption preferences.
- `profile.md` (if present) holds {nm}'s full standing rules and defaults. Treat them as binding unless the current request says otherwise.
- `taste.md` holds dated rules learned from {nm}'s own words and from the reviewer. Newer rules win over older ones.
- `references/digest.md` measures {nm}'s reference videos per video type (pacing, motion share, framing, palette). Use them as targets, never as templates to copy.

Updating: when {nm} corrects an edit or states a preference, record it with
`python3 <hoss>/skills/konhub-editor-ai/scripts/guideline.py learn {slug} "<rule>" --from user`, then re-package. Do not wait to be asked.
"""


def init(slug, name, answers=None, profile=None):
    d = gdir(slug); os.makedirs(os.path.join(d, "references", "files"), exist_ok=True)
    a = J(answers, {}) if answers else {}
    ident = {"name": name, "slug": slug, "created": TODAY(), "version": 1,
             "brand": a.get("brand") or None, "font": a.get("font") or "KonhubBase", "caption": a.get("caption") or None,
             "intensity": a.get("intensity") or "حسب الفيديو", "platforms": a.get("platforms") or None,
             "audience": a.get("audience") or None, "sound": a.get("sound") or "همس", "music": a.get("music") or "بطلب فقط"}
    eng = a.get("engine") or {}
    if a.get("font") and "font" not in eng: eng["font"] = a["font"]
    if a.get("captionStyle") and "caption" not in eng: eng["caption"] = {"style": a["captionStyle"]}
    if a.get("sfxGain") is not None and "sfxGain" not in eng: eng["sfxGain"] = a["sfxGain"]
    if eng: ident["engine"] = eng
    WJ(os.path.join(d, "identity.json"), ident)
    lines = [f"# ذوق {name}", "", "> كل سطر قاعدة بتاريخها ومصدرها. الأحدث يغلب.", ""]
    for k in ("never", "love"):
        for it in (a.get(k) or []) if isinstance(a.get(k), list) else ([a[k]] if a.get(k) else []):
            lines.append(f"- [{TODAY()} · user · all] {'لا: ' if k == 'never' else 'نعم: '}{it}")
    open(os.path.join(d, "taste.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    if profile and os.path.exists(profile): shutil.copy(profile, os.path.join(d, "profile.md"))
    if not os.path.exists(os.path.join(d, "references", "refs.json")): WJ(os.path.join(d, "references", "refs.json"), [])
    open(os.path.join(d, "SKILL.md"), "w", encoding="utf-8").write(skill_md(slug, ident))
    for r in (a.get("refs") or []): refs_add(slug, r, "reel", "")
    print(f"✅ {d}\n   أسئلة الإعداد (لو ما جاوبها): " + " · ".join(q for _, q in QUESTIONS[:3]) + " …")


def show(slug=None):
    ds = [gdir(slug)] if slug else sorted(glob.glob(os.path.join(ROOT, "*")))
    if not slug:   # بلاقن konhub-editor-ai-guideline مثبّتة (Claude Code / Cowork)
        for base in (os.path.expanduser("~/.claude/plugins"), os.path.expanduser("~/.claude/skills"), "/mnt/.plugins", "/mnt/.local-plugins"):
            ds += [os.path.dirname(p) for p in glob.glob(os.path.join(base, "**", PID, "identity.json"), recursive=True)]
    ds = [d for d in dict.fromkeys(ds) if os.path.isdir(d)]
    if not ds or not os.path.isdir(ds[0]): print("ℹ️ ما فيه Guideline — اسأل المستخدم أسئلة الإعداد (guideline.py questions) وسوّ init"); return
    for d in ds:
        print(f"══ {os.path.basename(d)} Guideline ══")
        print(json.dumps(J(os.path.join(d, "identity.json"), {}), ensure_ascii=False, indent=1))
        for f in ("profile.md", "taste.md"):
            if os.path.exists(os.path.join(d, f)): print(open(os.path.join(d, f), encoding="utf-8").read())
        dg = os.path.join(d, "references", "digest.md")
        if os.path.exists(os.path.join(d, "branding.pdf")): print(f"📎 دليل هوية: {os.path.join(d, 'branding.pdf')}")
        if os.path.exists(dg): print(open(dg, encoding="utf-8").read())


def engine_defaults():
    """قيم المحرّك من أول Guideline موجود (identity.json ← engine) — reel.py config يطبّقها لو reel.json ما حددها"""
    ds = sorted(glob.glob(os.path.join(ROOT, "*", "identity.json")))
    for base in (os.path.expanduser("~/.claude/plugins"), os.path.expanduser("~/.claude/skills"), "/mnt/.plugins", "/mnt/.local-plugins"):
        ds += glob.glob(os.path.join(base, "**", PID, "identity.json"), recursive=True)
    for p in ds:
        e = (J(p, {}) or {}).get("engine")
        if e: return e
    return {}


def learn(slug, rule, src="user", vtype="all"):
    d = gdir(slug)
    if not os.path.isdir(d): sys.exit(f"❌ ما فيه Guideline باسم {slug} — init أول")
    p = os.path.join(d, "taste.md"); txt = open(p, encoding="utf-8").read()
    if rule.strip() in txt: print("ℹ️ القاعدة موجودة"); return
    open(p, "a", encoding="utf-8").write(f"- [{TODAY()} · {src} · {vtype}] {rule.strip()}\n")
    ip = os.path.join(d, "identity.json"); ident = J(ip, {}); ident["version"] = int(ident.get("version", 1)) + 1; ident["updated"] = TODAY(); WJ(ip, ident)
    print(f"✅ تعلّمت: {rule}  (نسخة {ident['version']})")


def refs_add(slug, src, vtype="reel", note=""):
    d = gdir(slug); rd = os.path.join(d, "references"); os.makedirs(os.path.join(rd, "files"), exist_ok=True)
    lst = J(os.path.join(rd, "refs.json"), []) or []; n = len(lst) + 1
    local = src
    if re.match(r"https?://", src):
        local = os.path.join(rd, "files", f"ref{n:03d}.mp4")
        r = subprocess.run(["yt-dlp", "-q", "-f", "mp4/bestvideo[ext=mp4]+bestaudio/best", "--merge-output-format", "mp4", "-o", local, src], capture_output=True, text=True)
        if r.returncode or not os.path.exists(local):
            lst.append({"id": n, "type": vtype, "url": src, "note": note, "status": "تعذّر التحميل — أرسل الملف نفسه", "added": TODAY()})
            WJ(os.path.join(rd, "refs.json"), lst); print(f"⚠️ ما قدرت أحمّل {src} ({(r.stderr or '')[:80]}) — انحفظ الرابط فقط"); return
    elif os.path.exists(src):
        local = os.path.join(rd, "files", f"ref{n:03d}{os.path.splitext(src)[1] or '.mp4'}"); shutil.copy(src, local)
    else: sys.exit(f"❌ ما لقيت {src}")
    wd = os.path.join(rd, f"ref{n:03d}"); os.makedirs(wd, exist_ok=True)
    subprocess.run([sys.executable, os.path.join(ENGINE, "15_ref_analyze.py"), local, wd], capture_output=True)
    m = J(os.path.join(wd, "ref.json"), {})
    lst.append({"id": n, "type": vtype, "src": src, "file": os.path.relpath(local, d), "note": note, "metrics": m, "added": TODAY()})
    WJ(os.path.join(rd, "refs.json"), lst); print(f"✅ مرجع {n} ({vtype}): " + " · ".join((m or {}).get("recipe_ar", [])[:2]))


def refs_digest(slug):
    d = gdir(slug); rd = os.path.join(d, "references"); lst = [r for r in (J(os.path.join(rd, "refs.json"), []) or []) if r.get("metrics")]
    out = [f"# ملخّص المراجع ({len(lst)}) — {TODAY()}", "> أهداف قياس، مو قوالب. المحتوى والهوية من فيديو المستخدم نفسه.", ""]
    import statistics as st
    for t in TYPES:
        g = [r["metrics"] for r in lst if r.get("type") == t]
        if not g: continue
        med = lambda k: (round(st.median([x[k] for x in g if x.get(k) is not None]), 2) if any(x.get(k) is not None for x in g) else "—")
        cols = {}
        for x in g:
            for c in (x.get("palette") or [])[:3]: cols[c] = cols.get(c, 0) + 1
        out += [f"## {t} ({len(g)} مرجع)",
                f"- الإيقاع: قطع كل ~{med('shot_median')}ث · {med('cuts_per_min')} قطع/دقيقة",
                f"- الحركة: {med('moving_share')} من الوقت · الوجه ظاهر {med('face_seen')} · وجه بملء الشاشة {med('talking_full_share')}",
                f"- مكان الوجه y≈{med('face_y')} · حجمه {med('face_size')} · العلو {med('lufs')} LUFS",
                f"- ألوان متكررة (إحساس فقط): {' '.join(sorted(cols, key=cols.get, reverse=True)[:5]) or '—'}",
                *[f"- ملاحظة المستخدم: {r['note']}" for r in lst if r.get('type') == t and r.get('note')], ""]
    open(os.path.join(rd, "digest.md"), "w", encoding="utf-8").write("\n".join(out)); print("\n".join(out))


def package(slug, outdir="/tmp"):
    d = gdir(slug); ident = J(os.path.join(d, "identity.json"), {})
    pid = PID; tmp = os.path.join("/tmp", f"_{pid}"); shutil.rmtree(tmp, ignore_errors=True)
    sk = os.path.join(tmp, "skills", pid); os.makedirs(sk)
    WJ(os.path.join(tmp, ".claude-plugin", "plugin.json"), {"name": pid, "version": f"1.0.{ident.get('version', 1)}",
        "description": f"{ident.get('name', slug)} Guideline — personal taste and identity for Konhub Editor AI", "author": {"name": ident.get("name", slug)}})
    open(os.path.join(sk, "SKILL.md"), "w", encoding="utf-8").write(skill_md(slug, ident))
    for f in ("identity.json", "taste.md", "profile.md", "branding.pdf"):
        if os.path.exists(os.path.join(d, f)): shutil.copy(os.path.join(d, f), sk)
    os.makedirs(os.path.join(sk, "references"))
    for f in ("refs.json", "digest.md"):
        if os.path.exists(os.path.join(d, "references", f)): shutil.copy(os.path.join(d, "references", f), os.path.join(sk, "references"))
    for r in glob.glob(os.path.join(d, "references", "ref*", "ref.jpg")):
        shutil.copy(r, os.path.join(sk, "references", os.path.basename(os.path.dirname(r)) + ".jpg"))
    out = os.path.join(outdir, f"{pid}.plugin")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for root, _, fs in os.walk(tmp):
            for f in fs: z.write(os.path.join(root, f), os.path.relpath(os.path.join(root, f), tmp))
    print(f"📦 {out}  (ملفات الفيديو المرجعية نفسها ما تنضم — بس قياساتها ولقطاتها)")
    return out


def sync(slug, repo):
    d = gdir(slug); dst = os.path.join(repo, "guidelines", slug); os.makedirs(dst, exist_ok=True)
    for f in ("identity.json", "taste.md", "SKILL.md", "profile.md"):
        if os.path.exists(os.path.join(d, f)): shutil.copy(os.path.join(d, f), dst)
    os.makedirs(os.path.join(dst, "references"), exist_ok=True)
    for f in ("refs.json", "digest.md"):
        if os.path.exists(os.path.join(d, "references", f)): shutil.copy(os.path.join(d, "references", f), os.path.join(dst, "references"))
    subprocess.run(["git", "-C", repo, "add", os.path.join("guidelines", slug)])
    subprocess.run(["git", "-C", repo, "commit", "-q", "-m", f"guideline: {slug} v{J(os.path.join(d, 'identity.json'), {}).get('version', 1)}"])
    print(f"✅ {dst} (commit جاهز — push من الجلسة)")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(0)
    def opt(k, dflt=None):
        return a[a.index(k) + 1] if k in a and a.index(k) + 1 < len(a) else dflt
    c = a[0]
    if c == "questions": print("\n".join(f"{i + 1}. {q}" for i, (_, q) in enumerate(QUESTIONS)))
    elif c == "init": init(a[1], opt("--name", a[1]), opt("--answers"), opt("--profile"))
    elif c == "show": show(a[1] if len(a) > 1 else None)
    elif c == "learn": learn(a[1], a[2], opt("--from", "user"), opt("--type", "all"))
    elif c == "refs" and a[1] == "add": refs_add(a[2], a[3], opt("--type", "reel"), opt("--note", ""))
    elif c == "refs" and a[1] == "digest": refs_digest(a[2])
    elif c == "package": package(a[1], opt("--out", "/tmp"))
    elif c == "sync": sync(a[1], a[2])
    else: print(__doc__)
