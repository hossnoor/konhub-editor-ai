---
name: montage-video
description: مونتاج مقاطع بلا كلام على الإيقاع — مجلد مقاطع (مقهى، سفرة، منتج، مكان، فعالية) يتحوّل لفيديو واحد 9:16 يختار أحلى لحظة من كل مقطع ويقطع على نبضات الصوت. Use when user says "مونتاج من هالمقاطع"، "سو فيديو من هالكلبات"، "ركّب المقاطع على الأغنية"، "مونتاج على الإيقاع"، or sends a folder of clips without speech. Not for a talking video (use video-ad-editor).
---
> **مسار السكل:** لو `${CLAUDE_SKILL_DIR}` مو معرّف (Codex وغيره)، فهو المجلد الحقيقي لهالملف (`realpath` بعد فك أي رابط).


# مونتاج مقاطع بلا كلام

**المحرّك مشترك** مع سكل الريل. كل `scripts/` و`references/` من هني:
`${CLAUDE_SKILL_DIR}/../../studio`

## الخطوات

1. **الأدوات:** «Step -1 — Model suggestion» ثم الخطوة 0 بس من `references/start.md`.
   ⛔ بلا أسئلة ألوان ولا شعار — المونتاج ما فيه نص أصلاً.
2. **الوضع:** اقرأ `references/montage.md` ونفّذه.
3. **مؤثرات على النبضة** (زوم، رجّة، فلاش، مسح) ← `references/beat-fx.md`
4. **دوّر لقطة بالمعنى** («قهوة تنصب»، «لقطة قريبة للمنتج») ← `references/find-shots.md`

## ⛔ أسلوبك مع المستخدم

- تحتاج منه شي واحد: **مجلد المقاطع.**
- **أنت اللي تجهّز، مو هو.** بلا مصطلحات، وقل له وين احنا وكم ياخذ.
- وريه ورقة لقطات مرقّمة قبل التجميع.

## قواعد ثابتة

- ⛔ بلا تفريغ ولا كابشن ولا مشاهد مرسومة.
- سمّها «ملف صوتي بالخلفية» لا «موسيقى» — المحتوى يحدّده هو.
- صفر تعديل لوني إلا بطلب صريح.
- لا نشر ولا جدولة — التسليم ملف بس.

---

## 🧩 داخل Konhub Editor AI (إضافة — ما تغيّر أسلوب السكل فوق)
- **المحرّك:** ملفات majed-video كاملة بـ`${CLAUDE_SKILL_DIR}/../../studio` — أي `scripts/` أو `references/` أو `motion/` فوق = `$STUDIO/...` (`STUDIO=${CLAUDE_SKILL_DIR}/../../studio`).
- **الـGuideline أولاً:** `python3 ${CLAUDE_SKILL_DIR}/../konhub-editor-ai/scripts/guideline.py show` — لو عند المستخدم Guideline، أجوبة الذوق والهوية (خطوة 0.5 و1 من `start.md`) تجي منه وما تنسأل. ما فيه؟ نفّذ التعارف مثل ما هو، واحفظ الأجوبة بـ`guideline.py init` (← `konhub-editor-ai/director/GUIDELINE.md`). قواعد الـGuideline تغلب الافتراضيات اللي فوق، وطلب المستخدم يغلب الكل.
- **العربي افتراضي:** اللغة عربي، النص يمين لليسار بكل الرسوم والمؤثرات، والخط الافتراضي **Cairo** (إلا لو الـGuideline أو الطلب حدد غيره)، والأرقام والأسماء بالضبط.
- **إصلاحات Konhub (جودة، مو ذوق):**
  - مصدر HDR (آيفون): المحرّك يحوّل لـSDR على الماك — بعد التصدير `python3 ${CLAUDE_SKILL_DIR}/../konhub-editor-ai/scripts/reel.py finish - <الناتج> --src <الأصل>` يرجّع بيانات أبل وDolby Vision وamve. ناتج SDR من أصل HDR بدون سبب = راجعه قبل التسليم.
  - قبل التسليم: المراجع الداخلي (`konhub-editor-ai/scripts/review.py pack <work>` ← وكيل `konhub-editor-ai:hoss-reviewer`) يفحص على قواعد هالسكل + الـGuideline.
- **أدوات إضافية متاحة لو الخطة احتاجتها** (مو بديل عن طريقة السكل): كتالوج Konhub (`konhub-editor-ai/catalog/CATALOG.md`) — مؤثرات fx36، قطع HyperFrames، خطوط عربية (`fonts/`).
