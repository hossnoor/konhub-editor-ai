---
name: hoss-montage
description: "Konhub Editor AI · مونتاج مقاطع بلا كلام على الإيقاع (مقهى، سفرة، منتج، مكان، فعالية، سفر) — يختار أحلى لحظة من كل مقطع ويقطع على النبضات. Use when user says مونتاج من هالمقاطع، ركّب المقاطع على الأغنية، مونتاج على الإيقاع، or sends a folder of clips without speech — after the Hoss director planned it."
---

# مونتاج مقاطع بلا كلام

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

1. **الأدوات:** `$STUDIO/references/start.md` — الخطوة 0 بس.
   ⛔ بلا أسئلة ألوان ولا شعار — المونتاج ما فيه نص أصلاً.
2. **الوضع:** اقرأ `$STUDIO/references/montage.md` ونفّذه.
3. **مؤثرات على النبضة** (زوم، رجّة، فلاش، مسح) ← `$STUDIO/references/beat-fx.md`
4. **دوّر لقطة بالمعنى** («قهوة تنصب»، «لقطة قريبة للمنتج») ← `$STUDIO/references/find-shots.md`

## ⛔ أسلوبك مع المستخدم

- تحتاج منه شي واحد: **مجلد المقاطع.**
- **أنت اللي تجهّز، مو هو.** بلا مصطلحات، وقل له وين احنا وكم ياخذ.
- وريه ورقة لقطات مرقّمة قبل التجميع.

## قواعد ثابتة

- ⛔ بلا تفريغ ولا كابشن ولا مشاهد مرسومة.
- سمّها «ملف صوتي بالخلفية» لا «موسيقى» — المحتوى يحدّده هو.
- صفر تعديل لوني إلا بطلب صريح.
- لا نشر ولا جدولة — التسليم ملف بس.
