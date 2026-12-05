# -*- coding: utf-8 -*-
"""15_ref_analyze.py — «سوّه زي هالريل» (V4)
   python3 15_ref_analyze.py <ريل_مرجعي.mp4> <work>
   الفكرة من reverse-engineer (open-edits لـkevinbadi · MIT) و«اعمل زي هالريل» (ghost-editor · MIT):
   ما ننسخ الريل — نقيس «قواعده» ونمشي عليها بمحتوى المستخدم وهويته:
     إيقاع القطع (لقطة كل كم ثانية) · كم من الوقت فيه حركة · حجم الوجه ومكانه · نسبة الوقت اللي الشخص فيه بالشاشة كاملة
     · الألوان · علو الصوت · وصفة مختصرة بالعربي.
   يكتب <work>/ref.json + <work>/ref.jpg (لقطة من نص كل مشهد) — شوف الصورة واقرأ الوصفة قبل plan.md
"""
import sys, os, json, subprocess, re
import numpy as np, cv2

src, W = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
ENGINE = os.path.dirname(os.path.abspath(__file__))
run = lambda c: subprocess.run(c, capture_output=True, text=True)
dur = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src]).stdout.strip() or 0)

# 1) القطعات (تغيّر المشهد)
log = run(["ffmpeg", "-hide_banner", "-i", src, "-vf", "select='gt(scene,0.32)',showinfo", "-an", "-f", "null", "-"]).stderr
cuts = [float(x) for x in re.findall(r"pts_time:([\d.]+)", log)]
bounds = [0.0] + cuts + [dur]; shots = [b - a for a, b in zip(bounds, bounds[1:]) if b - a > 0.05]

# 2) فريمات مصغّرة: حركة · وجه · ألوان
fd = cv2.FaceDetectorYN.create(os.path.join(ENGINE, "models", "yunet.onnx"), "", (270, 480), 0.6, 0.3, 20)
p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-vf", "fps=10,scale=270:480:force_original_aspect_ratio=decrease,pad=270:480:(ow-iw)/2:(oh-ih)/2", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
prev = None; moving = 0; total = 0; fsz, fy, fullface, pix = [], [], 0, []
while True:
    b = p.stdout.read(270 * 480 * 3)
    if len(b) < 270 * 480 * 3: break
    im = np.frombuffer(b, np.uint8).reshape(480, 270, 3); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
    if prev is not None:
        total += 1
        if (np.abs(g - prev) > 12).mean() > 0.01: moving += 1      # أكثر من 1٪ من الكادر تغيّر بوضوح
    prev = g
    _, d = fd.detect(im)
    if d is not None and len(d):
        r = max(d, key=lambda r: r[2] * r[3]); fsz.append(r[2] / 270); fy.append((r[1] + r[3] / 2) / 480)
        if r[2] / 270 > 0.28: fullface += 1
    if total % 5 == 0: pix.append(cv2.resize(im, (27, 48)).reshape(-1, 3))
n = max(1, total + 1)
P = np.concatenate(pix).astype(np.float32) if pix else np.zeros((1, 3), np.float32)
K = min(6, len(P)); _, lab, cen = cv2.kmeans(P, K, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0), 3, cv2.KMEANS_PP_CENTERS)
cnt = np.bincount(lab.ravel(), minlength=K); order = np.argsort(-cnt)
pal = ["#%02X%02X%02X" % tuple(int(v) for v in cen[i][::-1]) for i in order]

# 3) الصوت
ln = run(["ffmpeg", "-hide_banner", "-i", src, "-af", "ebur128", "-f", "null", "-"]).stderr
I = re.findall(r"I:\s+(-?[\d.]+) LUFS", ln); lufs = float(I[-1]) if I else None

R = {"duration": round(dur, 1), "cuts": len(cuts), "cuts_per_min": round(len(cuts) / max(dur / 60, 1e-6), 1),
     "shot_avg": round(float(np.mean(shots)), 2) if shots else None, "shot_median": round(float(np.median(shots)), 2) if shots else None,
     "moving_share": round(moving / max(1, total), 2), "face_seen": round(len(fsz) / n, 2),
     "face_size": round(float(np.median(fsz)), 2) if fsz else None, "face_y": round(float(np.median(fy)), 2) if fy else None,
     "talking_full_share": round(fullface / n, 2), "palette": pal, "lufs": lufs}
rec = []
rec.append(f"الإيقاع: لقطة جديدة كل ~{R['shot_median']}ث ({R['cuts_per_min']} قطع/دقيقة)" if cuts else "لقطة وحدة متصلة بلا قطع — الحركة داخلها")
rec.append(f"الحركة موجودة بـ{int(R['moving_share']*100)}٪ من الوقت" + (" — نشيط: شي يتحرك أغلب الوقت" if R['moving_share'] > 0.6 else " — هادي: يثبت ويخلي الكلام يشتغل"))
if fsz: rec.append(f"الشخص ظاهر {int(R['face_seen']*100)}٪ من الوقت، وجهه بملء الشاشة {int(R['talking_full_share']*100)}٪" + (" — الرسم ياخذ مساحة كبيرة (full/cutout)" if R['face_seen'] < 0.6 else " — الوجه هو البطل والرسم حوله"))
else: rec.append("ما فيه وجه — ريل رسومات بالكامل")
rec.append("الألوان المسيطرة: " + " ".join(pal[:4]) + " (للإحساس فقط — ألوان المستخدم من فيديوه)")
if lufs is not None: rec.append(f"العلو {lufs:.0f} LUFS")
R["recipe_ar"] = rec
json.dump(R, open(os.path.join(W, "ref.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

mids = [(a + b) / 2 for a, b in zip(bounds, bounds[1:]) if b - a > 0.05][:12] or [dur / 2]
tiles = []
for t in mids:
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", src, "-frames:v", "1", "-vf", "scale=180:320:force_original_aspect_ratio=decrease,pad=180:320:(ow-iw)/2:(oh-ih)/2", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    if len(r) == 180 * 320 * 3: tiles.append(np.frombuffer(r, np.uint8).reshape(320, 180, 3))
if tiles:
    while len(tiles) % 6: tiles.append(np.zeros_like(tiles[0]))
    rows = [np.hstack(tiles[i:i + 6]) for i in range(0, len(tiles), 6)]; cv2.imwrite(os.path.join(W, "ref.jpg"), np.vstack(rows))
for k, v in R.items():
    if k != "recipe_ar": print(f"  {k}: {v}")
print("📐 الوصفة:\n  " + "\n  ".join(rec)); print(f"→ {os.path.join(W, 'ref.jpg')} — خذ القواعد (إيقاع، مساحة الرسم، الهدوء) مو الشكل؛ الهوية تبقى هوية المستخدم")
