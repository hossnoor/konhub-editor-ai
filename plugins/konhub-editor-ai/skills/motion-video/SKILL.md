---
name: motion-video
description: فيلم موشن قرافيكس ثلاثي الأبعاد بلا شخص ولا تصوير — من نص أو فكرة أو سكربت، بصوته أو صوت مولّد، 60 فريم. وشرح موقع أو تطبيق بلقطات حقيقية داخل آيفون أو ماك بوك 3D. Use when user says "فيديو موشن"، "شرح بالموشن"، "سو فيديو من هالنص"، "موشن قرافيكس"، "اشرح هالموقع بفيديو"، "اشرح التطبيق بفيديو"، "ديمو آيفون". Not for editing a talking video (use video-ad-editor).
---

# شرح بالموشن — فيلم من نص، بلا تصوير

**المحرّك مشترك** مع سكل الريل. كل `scripts/` و`references/` و`motion/` من هني:
`${CLAUDE_SKILL_DIR}/../../studio`

## الخطوات

1. **البداية:** اقرأ `references/start.md` ونفّذه (الأدوات، الذوق، الهوية).
2. **الوضع:** اقرأ `references/motion-mode.md` ونفّذه — قواعده كلها إلزامية.
3. **الأوامر:** `motion/README.md`، ودليل كاتب المشاهد `motion/ENGINE-API.md`.
4. **شرح موقع أو تطبيق:** `references/web-app-explainer.md`
5. **ونشوت (فيديو كله لقطة وحدة، بلا قص):** `references/one-take.md` + المثال الشغّال `motion/examples/one-take/`. لإعلان تطبيق أو أداة، أو خطوات، أو فكرة بمشاهد داخل بعض.
6. **أمثلة من الناس (إلهام، مو نسخ):** `references/examples.md`

## ⛔ أسلوبك مع المستخدم

- **أنت اللي تجهّز، مو هو.** لا تعطيه أوامر ينفّذها، ولا تسأله «عندك جذيه؟» — افحص بنفسك.
- **بلا مصطلحات،** وقل له وين احنا كل خطوة وكم ياخذ.
- **شي واحد بكل مرة،** ووريه لقطة بعد كل مرحلة مهمة.
- ⛔ لا تسأله «أي وضع تبي؟» — قل بجملة شنو فهمت وكمّل.

## قواعد ثابتة

- أرقام غربية (1 2 3).
- الألوان من `theme.json` لا غير.
- ولا رقم أو اسم على الشاشة من برّا `facts.md` ← `references/motion-rules.md`
- لا نشر ولا جدولة — التسليم ملف بس.
- يشتغل على جهازه عبر Claude Code. بالشات: السكربت والخطة والثيم بس.

---

## 🧩 داخل Konhub Editor AI (إضافة — ما تغيّر أسلوب السكل فوق)
- **المحرّك:** ملفات majed-video كاملة بـ`${CLAUDE_SKILL_DIR}/../../studio` — أي `scripts/` أو `references/` أو `motion/` فوق = `$STUDIO/...` (`STUDIO=${CLAUDE_SKILL_DIR}/../../studio`).
- **الـGuideline أولاً:** `python3 ${CLAUDE_SKILL_DIR}/../konhub-editor-ai/scripts/guideline.py show` — لو عند المستخدم Guideline، أجوبة الذوق والهوية (خطوة 0.5 و1 من `start.md`) تجي منه وما تنسأل. ما فيه؟ نفّذ التعارف مثل ما هو، واحفظ الأجوبة بـ`guideline.py init` (← `konhub-editor-ai/director/GUIDELINE.md`). قواعد الـGuideline تغلب الافتراضيات اللي فوق، وطلب المستخدم يغلب الكل.
- **العربي:** النص يمين لليسار بكل الرسوم والمؤثرات، والأرقام والأسماء بالضبط.
- **إصلاحات Konhub (جودة، مو ذوق):**
  - مصدر HDR (آيفون): المحرّك يحوّل لـSDR على الماك — بعد التصدير `python3 ${CLAUDE_SKILL_DIR}/../konhub-editor-ai/scripts/reel.py finish - <الناتج> --src <الأصل>` يرجّع بيانات أبل وDolby Vision وamve. ناتج SDR من أصل HDR بدون سبب = راجعه قبل التسليم.
  - قبل التسليم: المراجع الداخلي (`konhub-editor-ai/scripts/review.py pack <work>` ← وكيل `konhub-editor-ai:hoss-reviewer`) يفحص على قواعد هالسكل + الـGuideline.
- **أدوات إضافية متاحة لو الخطة احتاجتها** (مو بديل عن طريقة السكل): كتالوج Konhub (`konhub-editor-ai/catalog/CATALOG.md`) — مؤثرات fx36، قطع HyperFrames، خطوط عربية (`fonts/`).
