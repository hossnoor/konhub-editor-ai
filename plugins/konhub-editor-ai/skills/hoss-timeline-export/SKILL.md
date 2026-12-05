---
name: hoss-timeline-export
description: "Konhub Editor AI · تصدير المونتاج كتايملاين تعدّل عليه بيدك: دافنشي ريزولف ستوديو (كل شي على مساره والنص خانات) أو كاب كت. Use when user says دافنشي، DaVinci، Resolve، كاب كت، CapCut، أبي أعدّل بنفسي، حطه بتايملاين."
---

# دافنشي — نفس العقل، والمخرج تايملاين تعدّل عليه بإيدك

## 🎬 جزء من Konhub Editor AI — اقرأ قبل أي شي
1. **المخرج أولاً:** التحليل الشامل والخطة يصيرون بسكل **konhub-editor-ai** (`${CLAUDE_SKILL_DIR}/../konhub-editor-ai/director/DIRECTOR.md`) — `brief.md` و`plan.md` لازم يكونون جاهزين قبل ما تنفّذ هالمسار. هالسكل **ينفّذ** القرار، ما يقرّره.
2. **المحرّك المشترك (Studio)** — من majed-video لماجد الزعابي (MIT): `STUDIO=${CLAUDE_SKILL_DIR}/../../studio`.
   وين ما يقول دليله `${CLAUDE_SKILL_DIR}` أو `scripts/` أو `references/` أو `motion/` ← استخدم `$STUDIO/...`. الدليل الكامل: `$STUDIO/ENGINE-GUIDE.md`.
   من `$STUDIO/references/start.md` نفّذ **الخطوة 0 (الأدوات)**، وصفحة التعارف بس لو ما فيه Guideline — لو طبع «فيه إصدار أحدث» تجاهله (يخص majed-video الأصلي).
3. **الذوق والهوية — Guideline أولاً:** `python3 ${CLAUDE_SKILL_DIR}/../konhub-editor-ai/scripts/guideline.py show` — لو عند المستخدم Guideline (بلاقن `konhub-editor-ai-guideline`) فهو يغلب، وبعده **تعليمات هالمسار ودليل المحرّك كما هي** (`$STUDIO/ENGINE-GUIDE.md` + المراجع). ما فيه Guideline؟ اتبع صفحة التعارف بالمحرّك (`$STUDIO/references/start.md`) واحفظ الأجوبة بـ`guideline.py init`.
   أدوات متاحة (مو إلزامية إلا لو الـGuideline قال): `reel.py palette` (ألوان من الفيديو) · `reel.py clothes` (تنظيف الملابس) · `reel.py finish` (إرجاع بيانات HDR/Dolby Vision للآيفون) · `director/formats.md` (المساحات الآمنة لكل منصة).
   - بلا مبالغة: كل قطعة/مؤثر/حركة لها معنى (اختبار المبالغة بـ`DIRECTOR.md`).
4. **أدوات Hoss متاحة هني بعد:** الكتالوج (`${CLAUDE_SKILL_DIR}/../konhub-editor-ai/catalog/CATALOG.md` · بحث: `python3 ${CLAUDE_SKILL_DIR}/../konhub-editor-ai/scripts/reel.py find - <كلمة>`) — أصوات حقيقية، مكتبة HyperFrames، قطع MK، موسيقى أصلية.



## أول شي — النسخة والربط

- يحتاج **دافنشي ريزولف ستوديو 21.1 أو أحدث، من موقع بلاك ماجك**.
- **نسخة آب ستور ما تنفع:** ما فيها البرمجة أبداً (توثيق بلاك ماجك)، فما تقدر تتحكم فيها — وترخيصها ما يتحوّل. قله هالشي بوضوح قبل ما يشتري.
- **المجانية ما تنفع** من 21.1: شالوا منها البرمجة بالبايثون.
- افحص بنفسك إن أدوات دافنشي (إم سي بي) موجودة بالجلسة قبل أي شغل. مو موجودة؟ قله شنو ناقص بجملة وحدة — لا تبدأ.

## الخطوات

1. **البداية:** `$STUDIO/references/start.md` — الخطوة 0 (الأدوات) بس؛ الهوية من `brief.md`.
2. **الوضع:** اقرأ `$STUDIO/references/davinci.md` ونفّذه — قواعده كلها إلزامية (السكربتات بـ`$STUDIO/scripts/davinci/`).
3. **الافتراضي القابل للتعديل:** `$STUDIO/scripts/davinci/davinci_editable.py` — كل شي قطعة على مساره، والكابشن والعناوين خانات بالإنسبكتر.

## ⛔ أسلوبك

- **ولا نص فوق الوجه أبداً.**
- **ابنِ 12-20 ثانية أول** وخلّه يشوف، بعدين كمّل — البناء الطويل بنداء واحد يعلّق دافنشي.
- اعرض لقطات من الفيديو المصدَّر قبل ما تقول خلصت.

## كاب كت (CapCut)
مشروع كاب كت جاهز تكمّل عليه بالجوال أو الكمبيوتر ← `$STUDIO/references/capcut.md` (السكربت `$STUDIO/scripts/40_capcut.py`).
