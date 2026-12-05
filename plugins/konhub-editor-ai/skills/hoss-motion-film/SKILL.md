---
name: hoss-motion-film
description: "Konhub Editor AI · فيلم موشن قرافيكس بلا شخص ولا تصوير — من نص أو فكرة أو سكربت (إعلان موشن، شرح، إطلاق منتج)، وشرح موقع أو تطبيق داخل آيفون/ماك 3D، ولقطة وحدة (ونشوت). Use when user says فيديو موشن، إعلان موشن، شرح بالموشن، سو فيديو من هالنص، اشرح التطبيق بفيديو — after the Hoss director planned it."
---

# شرح بالموشن — فيلم من نص، بلا تصوير

## 🎬 جزء من Konhub Editor AI — اقرأ قبل أي شي
1. **المخرج أولاً:** التحليل الشامل والخطة يصيرون بسكل **konhub-editor-ai** (`${CLAUDE_SKILL_DIR}/../konhub-editor-ai/director/DIRECTOR.md`) — `brief.md` و`plan.md` لازم يكونون جاهزين قبل ما تنفّذ هالمسار. هالسكل **ينفّذ** القرار، ما يقرّره.
2. **المحرّك المشترك (Studio)** — من majed-video لماجد الزعابي (MIT): `STUDIO=${CLAUDE_SKILL_DIR}/../../studio`.
   وين ما يقول دليله `${CLAUDE_SKILL_DIR}` أو `scripts/` أو `references/` أو `motion/` ← استخدم `$STUDIO/...`. الدليل الكامل: `$STUDIO/ENGINE-GUIDE.md`.
   من `$STUDIO/references/start.md` نفّذ **الخطوة 0 (الأدوات)**، وصفحة التعارف بس لو ما فيه Guideline — لو طبع «فيه إصدار أحدث» تجاهله (يخص majed-video الأصلي).
3. **الذوق والهوية — Guideline أولاً:** `python3 ${CLAUDE_SKILL_DIR}/../konhub-editor-ai/scripts/guideline.py show` — لو عند المستخدم Guideline (بلاقن `konhub-editor-ai-guideline`) فهو يغلب، وبعده **تعليمات هالمسار ودليل المحرّك كما هي** (`$STUDIO/ENGINE-GUIDE.md` + المراجع). ما فيه Guideline؟ اتبع صفحة التعارف بالمحرّك (`$STUDIO/references/start.md`) واحفظ الأجوبة بـ`guideline.py init`.
   أدوات متاحة (مو إلزامية إلا لو الـGuideline قال): `reel.py palette` (ألوان من الفيديو) · `reel.py clothes` (تنظيف الملابس) · `reel.py finish` (إرجاع بيانات HDR/Dolby Vision للآيفون) · `director/formats.md` (المساحات الآمنة لكل منصة).
   - بلا مبالغة: كل قطعة/مؤثر/حركة لها معنى (اختبار المبالغة بـ`DIRECTOR.md`).
4. **أدوات Hoss متاحة هني بعد:** الكتالوج (`${CLAUDE_SKILL_DIR}/../konhub-editor-ai/catalog/CATALOG.md` · بحث: `python3 ${CLAUDE_SKILL_DIR}/../konhub-editor-ai/scripts/reel.py find - <كلمة>`) — أصوات حقيقية، مكتبة HyperFrames، قطع MK، موسيقى أصلية.



## الخطوات

1. **البداية:** `$STUDIO/references/start.md` — الخطوة 0 (الأدوات) بس؛ الهوية من `brief.md`.
2. **الوضع:** اقرأ `$STUDIO/references/motion-mode.md` ونفّذه — قواعده كلها إلزامية.
3. **الأوامر:** `$STUDIO/motion/README.md`، ودليل كاتب المشاهد `$STUDIO/motion/ENGINE-API.md`.
4. **شرح موقع أو تطبيق:** `$STUDIO/references/web-app-explainer.md`
5. **ونشوت (فيديو كله لقطة وحدة، بلا قص):** `$STUDIO/references/one-take.md` + المثال الشغّال `$STUDIO/motion/examples/one-take/`. لإعلان تطبيق أو أداة، أو خطوات، أو فكرة بمشاهد داخل بعض.
6. **أمثلة من الناس (إلهام، مو نسخ):** `$STUDIO/references/examples.md`

## ⛔ أسلوبك مع المستخدم

- **أنت اللي تجهّز، مو هو.** لا تعطيه أوامر ينفّذها، ولا تسأله «عندك جذيه؟» — افحص بنفسك.
- **بلا مصطلحات،** وقل له وين احنا كل خطوة وكم ياخذ.
- **شي واحد بكل مرة،** ووريه لقطة بعد كل مرحلة مهمة.
- ⛔ لا تسأله «أي وضع تبي؟» — قل بجملة شنو فهمت وكمّل.

## قواعد ثابتة

- أرقام غربية (1 2 3).
- الألوان من `theme.json` لا غير.
- ولا رقم أو اسم على الشاشة من برّا `facts.md` ← `$STUDIO/references/motion-rules.md`
- لا نشر ولا جدولة — التسليم ملف بس.
- يشتغل على جهازه عبر Claude Code. بالشات: السكربت والخطة والثيم بس.
