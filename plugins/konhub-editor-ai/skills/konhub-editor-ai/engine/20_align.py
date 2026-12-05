#!/usr/bin/env python3
"""20_align — محاذاة صوتية دقيقة (forced alignment) لكل كلمة على الصوت نفسه.

whisper يعطي توقيت تقريبي؛ هنا نعطي النموذج النص المعروف (words.json) ويرجع بداية ونهاية كل كلمة
بالضبط من الموجة الصوتية (نموذج MMS متعدد اللغات، يدعم العربي عبر uroman، ONNX على المعالج).

  python3 20_align.py <work>            يكتب words.json الجديد (النسخة القديمة words_prealign.json) + align.json
  python3 20_align.py <work> --check    يقارن فقط بدون كتابة

المتطلبات: pip install ctc_forced_aligner (setup.sh يثبته) + أول تشغيل ينزّل النموذج (~1.2GB) من huggingface.
لو مو متوفر أو النت مقفول ← يطلع برسالة واضحة والمسار يكمل بـ 19_sync (المحاذاة بالطاقة).
"""
import json, os, sys

W = os.path.abspath(sys.argv[1]); CHECK = "--check" in sys.argv
try:
    import numpy as np
    from ctc_forced_aligner import (AlignmentSingleton, generate_emissions, get_alignments, get_spans,
                                    load_audio, postprocess_results, preprocess_text)
except Exception as e:
    print(f"⏭️ المحاذاة الدقيقة مو مثبتة ({e.__class__.__name__}) — يكمل بـ sync (19_sync.py)"); sys.exit(3)

words = json.load(open(os.path.join(W, "words.json"), encoding="utf-8"))      # [[s, e, w], ...] بزمن المصدر
wav = os.path.join(W, "a.wav")
try:
    svc = AlignmentSingleton()
except Exception as e:
    print(f"⏭️ ما قدرت أحمّل نموذج المحاذاة ({str(e)[:90]}) — يكمل بـ sync"); sys.exit(3)
audio = load_audio(wav)
SR = 16000

# نشتغل بمقاطع (~30 ث تنقطع عند السكتات) — أدق وأخف على الذاكرة
chunks, cur = [], []
for i, w in enumerate(words):
    if cur and (w[0] - words[cur[0]][0] > 28 or (w[0] - words[cur[-1]][1] > 0.6 and w[0] - words[cur[0]][0] > 12)):
        chunks.append(cur); cur = []
    cur.append(i)
if cur: chunks.append(cur)

new = [list(w) for w in words]; ok = 0; moved = []
for ch in chunks:
    a = max(0.0, words[ch[0]][0] - 0.4); b = words[ch[-1]][1] + 0.4
    seg = audio[int(a * SR):int(b * SR)]
    text = " ".join(words[i][2] for i in ch)
    try:
        em, stride = generate_emissions(svc.alignment_model, seg)
        tok, txt = preprocess_text(text, romanize=True, language="ara")
        segs, scores, blank = get_alignments(em, tok, svc.alignment_tokenizer)
        spans = get_spans(tok, segs, blank)
        res = postprocess_results(txt, spans, stride, scores)
    except Exception as e:
        print(f"⚠️ مقطع {a:.1f}–{b:.1f}: {str(e)[:80]}"); continue
    if len(res) != len(ch):
        print(f"⚠️ مقطع {a:.1f}–{b:.1f}: عدد الكلمات ما تطابق ({len(res)}≠{len(ch)}) — أتركه"); continue
    for i, r in zip(ch, res):
        s, e = a + r["start"], a + r["end"]
        if e - s < 0.04 or abs(s - words[i][0]) > 0.6: continue          # نتيجة شاذة ← نخلي القديم
        moved.append(abs(s - words[i][0])); new[i][0], new[i][1] = round(s, 3), round(max(e, s + 0.05), 3); ok += 1

for k in range(1, len(new)):                                             # ترتيب بلا تداخل
    if new[k][0] < new[k - 1][1]: new[k - 1][1] = max(new[k - 1][0] + 0.04, new[k][0])
mv = sorted(moved)
print(f"🎯 محاذاة دقيقة: {ok}/{len(words)} كلمة · إزاحة وسطية {1000 * (mv[len(mv) // 2] if mv else 0):.0f}ms · أكبر {1000 * (mv[-1] if mv else 0):.0f}ms")
if CHECK: sys.exit(0)
if ok < 0.6 * len(words):
    print("⚠️ التطابق أقل من 60% — ما كتبت شي، يكمل بـ sync"); sys.exit(3)
p = os.path.join(W, "words_prealign.json")
if not os.path.exists(p): json.dump(words, open(p, "w", encoding="utf-8"), ensure_ascii=False)
json.dump(new, open(os.path.join(W, "words.json"), "w", encoding="utf-8"), ensure_ascii=False)
json.dump({"aligned": ok, "total": len(words), "median_shift_ms": round(1000 * (mv[len(mv) // 2] if mv else 0))},
          open(os.path.join(W, "align.json"), "w"), ensure_ascii=False)
print("✅ words.json محدّث (النسخة السابقة words_prealign.json) — بعده: sync --check للتأكيد")
