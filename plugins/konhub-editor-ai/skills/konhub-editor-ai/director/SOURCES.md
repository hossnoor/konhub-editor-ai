# السكيلز المدموجة — كل وحدة بطريقة صاحبها

**القاعدة:** لما تستخدم سكل، افتح `SKILL.md` الأصلي حقها واتبعه **كما هو**: خطواته، أدواته، أسلوبه، برومبتاته، أرقامه، وقواعده الحرجة. هذا الافتراضي.
وإذا استعرت أداة من سكل ثاني، استخدمها **بطريقة صاحبها** (نفس قواعدها وتوقيتها وحدودها).

اللي يتغيّر بس:
1. **العربي افتراضي:** اللغة عربي، النص يمين لليسار، والخط **Cairo** لكل النص (عربي ولاتيني). خطوط صاحب السكل الأصلية للاتيني بس لو انطلبت (`latinFonts: "original"` بالخطة أو `HOSS_LATIN_FONTS=original`)، والعربي يبقى Cairo. خط ثاني؟ من الـGuideline.
2. **إصلاحات Konhub:** الأشياء اللي كانت معطلة أو فيها تأخير أو أخطاء وتصلّحت (تحت).
3. **الـGuideline:** ذوق المستخدم الخاص يغلب افتراضيات السكل، وطلبه الحالي يغلب الكل.

| السكل (صاحبها) | متى | الأصل — اتبعه حرفياً | التشغيل داخل Konhub | التكيّف والإصلاحات |
|---|---|---|---|---|
| **video-ad-editor** (majed-video 6.11، عبدالمجيد الزعابي) | كلام للكاميرا: ريل/إعلان بمشاهد موشن مرسومة (109 حركة · 19 ستايل · كروت · خلفيات · أفاتار) | `skills/video-ad-editor/SKILL.md` (= `studio/ENGINE-GUIDE.md`) | `cd studio` والسكربتات مثل ما هي | HDR: `reel.py finish` بعد التصدير · المراجع الداخلي |
| podcast-video · montage-video · motion-video · thumbnail-video · review-video (majed-video 6.11) | بودكاست · مونتاج على الإيقاع · موشن بلا تصوير · كفر/ثمبنيل · مراجعة منتج | `skills/<الاسم>/SKILL.md` (النص الأصلي + قسم Konhub بالآخر) | نفس محرّك `studio` | نفس اللي فوق |
| **facecammaxxing** (aaksa) | لحظات talking-head مبهرة (كلمة ورا الراس، إضاءة، زجاج، ريلز تدور، zoom-punch…) | `pro/facecam/SKILL.md` | `pro/facecam` مباشرة، أو `scripts/pro.py` لمزجه مع فيديو مقصوص | Cairo افتراضي (خطوطه الأصلية للاتيني بالطلب) · تقسيم كلمات عربي وRTL · رندر بقطع (كان يطيح WebGL) · swangle على لينكس · مسار Chrome محلي · يحفظ HDR (`hdrGfx`) |
| **effects-skill — 36 مؤثر** (Dryxio) | مؤثر واحد على مقطع | `pro/fx36/SKILL.md` | `pro/fx36` (`node scripts/effects.mjs`) أو `scripts/fx36.py` للفيديو النهائي | Cairo افتراضي (خطوطه الأصلية للاتيني بالطلب) · نصوصه الافتراضية مترجمة · قص الشخص بـRVM على المعالج · مسار Chrome · `fx36.py` يحفظ HDR |
| **split-animated-talking-head** (kevinbadi/kevs) | المتحدث بشريط تحت + مسرح موشن فوق | `pro/sources/kevinbadi_kevs-talking-head-editor/skills/split-animated-talking-head/SKILL.md` + `pro/split/kevs-references/` | قوالبه بـ`pro/split/kevs/` · `pro/split/split.py` (نسخة جاهزة بإعداداته: CHAR، ORANGE، Oswald/Luckiest Guy، كلمة وحدة على خط اللون، الشريط 1056×960 عند y=936) | Cairo لكل النص (Oswald/Luckiest Guy بالطلب) · HDR على الإشارة |
| longform-animated-talking-head · split-animated-short · fireship-style · reverse-engineer (kevinbadi/open-edits) | يوتيوب طويل · أفاتار · Fireship بلا وجه · تحليل مرجع | `pro/sources/kevinbadi_open-edits/skills/<s>/SKILL.md` | قوالبه بنفس المجلد | — |
| **claude-editing-skills — 11 أسلوب** (Artem Novitckii) | split-screen · explainer · storytelling · ranking-list · behind-the-person · trial-reels · orbit-reel · picture-stack · scene-switch · shape-shift · visual-notes | `pro/novitckii/skills/<s>/SKILL.md` | `reel.py style <work> <s> <spec.json>` أو `kit/.venv/bin/python skills/<s>/build.py spec.json` | الكلمات من تفريغ Konhub بدل Groq (بلا مفتاح) · Cairo لكل النص + RTL تلقائي (خطوطه للاتيني بالطلب) |
| **ghost-editor** (kurbaitaev) | فيديو كامل بوصفة: clean-os · whiteboard · news-package · kinetic-doc · data-story · step-deck · hologram-hud · seoul-list… | `pro/ghost/SKILL.md` + `pro/ghost/recipes/<r>/README.md` و`SYSTEM.md` | `pro/ghost` مثل ما هو (`scripts/doctor.sh` أول) | نص عربي ← Cairo + RTL تلقائياً، واللغة الافتراضية عربي (كانت روسي) |
| **مكتبة majed للموشن** (6.11) | حركات وستايلات جاهزة لأي مشهد | `studio/references/moves.md` · `styles.md` · `studio/motion/moves/catalog.json` (109 حركة + معاينات `previews/`) · `motion/styles/catalog.json` (19 ستايل) | داخل مشاهد video-ad-editor / motion-video | — |
| talking-head-editor (griffinwooldridge) · talking-head-video (jacobksamuelson) · naive-video-skill · video-editor (malenaaza) | لو المستخدم طلبها بالاسم أو الخطة احتاجت طريقتها | `pro/sources/<s>/SKILL.md` | من مجلدها | — |
| **Hoss** (محرّك Konhub — تفرّع من محرّك majed) | لو الـGuideline اختاره (`engine.route: "hoss"`)، أو الخطة تحتاج اللي عنده بس: قص نظيف آلي، توقيت بالمحاذاة، مزج Pro، HDR داخل الرندر | `skills/konhub-editor-ai/SKILL.md` (قسم «مسار الكلام للكاميرا») | `scripts/reel.py` | — |
| **HyperFrames** (heygen) | قطع جاهزة (إشعارات، رسوم بيانية، UI، كابشن) | `engine/html/registry/<item>/` + `references/hyperframes/` | داخل Hoss أو أي صفحة HTML | المعرض `catalog/gallery/sheets` |

## اختيار سكل الكلام للكاميرا — قرار المخرج (ما فيه افتراضي ثابت)
1. **الـGuideline أول:** لو فيه `engine.route` (أو ذوق واضح لأسلوب) ← هو، إلا لو الفيديو ما يناسبه أبداً (اكتب السبب).
2. **ما فيه؟ اختر من الفيديو نفسه:**
| الفيديو | الأنسب غالباً |
|---|---|
| إعلان/ريل تسويقي، شرح بمشاهد مرسومة، بيزنس هادي | video-ad-editor (ستايلات وحركات majed) أو Hoss |
| صانع محتوى حماسي، لحظات تبهر حول الوجه | facecammaxxing (+ لحظة fx36) |
| شرح بخطوات/أرقام/أدوات بإيقاع سريع | kevs split · Novitckii split-screen/explainer |
| قصة · ترتيب · مقارنة | Novitckii storytelling/ranking-list |
| شرح هادي «داخل الجوال» · أخبار · وثائقي | ghost-editor (clean-os · news-package · kinetic-doc) |
| تجربة أشكال (أي ستايل يكسب) | Novitckii trial-reels |
3. **اكتب بـ`brief.md`:** السكل المختارة + ليش + البدائل اللي استبعدتها.
4. **تعلّم الذوق:** لو المستخدم مدح أسلوب/سكل بقوة، أو طلبها مرتين، أو رفض الباقي ← سجّلها: `guideline.py learn <slug> "يفضّل <السكل/الأسلوب> لـ<نوع الفيديو>"` وحدّث `identity.json ← engine.route` (أو `engine.styles`) — وقل له بسطر إنها صارت أسلوبه الافتراضي (يقدر يغيّرها).

## إصلاحات Konhub (تنطبق على أي مسار يحتاجها — جودة، مو ذوق)
- **ما تنقطع كلمة:** `reel.py joins` (حارس نهايات الكلمات من griffin).
- **التوقيت:** `realign` ← `sync` (محاذاة بالنموذج + الطاقة) — `sync --check` ≥ 90٪ ضمن 70ms.
- **HDR والآيفون:** `reel.py finish` يرجّع Apple SEI وDolby Vision وamve لأي ناتج.
- **العربي:** RTL، تقسيم بالكلمات مو بالحروف، `letter-spacing:0`.
- **بيئات بلا GPU أو نت:** swangle، Chrome محلي، `HOSS_OFFLINE_FONTS=1` (الخطوط الأصلية ما تنحمّل، والعربي يغطي).
- **المراجع الداخلي** قبل أي تسليم (`review.py` + `agents/hoss-reviewer.md`) — يفحص على قواعد السكل المستخدمة + الـGuideline.
