#!/usr/bin/env python3
"""whisper_cached — نفس whisper-cli بالضبط، بس ما يعيد تفريغ نفس الصوت بنفس الإعدادات (V1.11).
التحقق من القصات يفرّغ نفس المقاطع مرات كثيرة، وكل مرة تاخذ دقيقة على المعالج. البصمة = بايتات الصوت + كل الخيارات + الموديل.
KONHUB_WHISPER_CACHE=0 يوقفه."""
import glob, hashlib, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.expanduser("~/.konhub-editor-ai"); CD = os.path.join(HOME, "whisper-cache")

def real():
    c = [os.environ.get("WHISPER_REAL", "")]
    try: c += re.findall(r'export WHISPER_REAL="?([^"\n]*)', open(os.path.join(HOME, "env"), encoding="utf-8").read())
    except OSError: pass
    c += [os.path.join(HOME, "whisper.cpp", "build", "bin", "whisper-cli"), os.path.join(HERE, "..", "bin", "linux-x64", "whisper-cli")]
    for p in c:
        if p and os.path.exists(p): return p
    sys.exit("❌ ما لقيت whisper-cli — شغّل setup.sh")

def main():
    a = sys.argv[1:]; R = real(); val = lambda *k: next((a[i + 1] for i, x in enumerate(a[:-1]) if x in k), None)
    f, of, model = val("-f", "--file"), val("-of", "--output-file"), val("-m", "--model")
    writes = [x for x in a if re.fullmatch(r"-o(txt|vtt|srt|lrc|wts|csv|j|jf)|--output-[a-z-]+", x) and x not in ("--output-file",)]
    if os.environ.get("KONHUB_WHISPER_CACHE") == "0" or not f or not os.path.isfile(f) or (writes and not of):
        os.execv(R, [R] + a)
    key = [x for i, x in enumerate(a) if not (x in ("-f", "--file", "-of", "--output-file", "-t", "--threads") or (i and a[i - 1] in ("-f", "--file", "-of", "--output-file", "-t", "--threads", "-m", "--model")))]
    h = hashlib.sha1(json.dumps([key, os.path.basename(model or ""), os.path.getsize(model) if model and os.path.exists(model) else 0]).encode())
    with open(f, "rb") as fh: h.update(fh.read())
    d = os.path.join(CD, h.hexdigest()); done = os.path.join(d, "done.json")
    if not os.path.exists(done):
        tmp = f"{d}.{os.getpid()}"; os.makedirs(tmp, exist_ok=True)
        cmd = [R] + [os.path.join(tmp, "o") if i and a[i - 1] in ("-of", "--output-file") else x for i, x in enumerate(a)]
        r = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True)
        if r.returncode:
            sys.stdout.buffer.write(r.stdout); sys.stderr.buffer.write(r.stderr); sys.exit(r.returncode)      # الفشل ما ينحفظ
        open(os.path.join(tmp, "stdout"), "wb").write(r.stdout); open(os.path.join(tmp, "stderr"), "wb").write(r.stderr)
        json.dump({"ok": 1}, open(os.path.join(tmp, "done.json"), "w"))
        try: os.rename(tmp, d)
        except OSError: d = tmp
    if of:
        for p in glob.glob(os.path.join(d, "o.*")):
            with open(p, "rb") as s, open(of + os.path.basename(p)[1:], "wb") as t: t.write(s.read())
    sys.stderr.buffer.write(open(os.path.join(d, "stderr"), "rb").read()); sys.stdout.buffer.write(open(os.path.join(d, "stdout"), "rb").read())

main()
