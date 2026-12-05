# السكيلز المدموجة — كل وحدة بطريقة صاحبها

**القاعدة:** لما تستخدم سكل، افتح `SKILL.md` الأصلي حقها واتبعه **كما هو**: خطواته، أدواته، أسلوبه، برومبتاته، أرقامه، وقواعده الحرجة. هذا الافتراضي.
وإذا استعرت أداة من سكل ثاني، استخدمها **بطريقة صاحبها** (نفس قواعدها وتوقيتها وحدودها).

اللي يتغيّر بس:
1. **التكيّف العربي:** النص يمين لليسار، وخط عربي احتياطي للحروف العربية (الخط الأصلي يبقى للاتيني).
2. **إصلاحات Konhub:** الأشياء اللي كانت معطلة أو فيها تأخير أو أخطاء وتصلّحت (تحت).
3. **الـGuideline:** ذوق المستخدم الخاص يغلب افتراضيات السكل، وطلبه الحالي يغلب الكل.

| السكل (صاحبها) | متى | الأصل — اتبعه حرفياً | التشغيل داخل Konhub | التكيّف والإصلاحات |
|---|---|---|---|---|
| **video-ad-editor** (majed-video، ماجد الزعابي) | **الكلام للكاميرا — الافتراضي** | `skills/video-ad-editor/SKILL.md` (= `studio/ENGINE-GUIDE.md`) | `cd studio` والسكربتات مثل ما هي | HDR: `reel.py finish` بعد التصدير · المراجع الداخلي |
| podcast-video · montage-video · motion-video · thumbnail-video · davinci-video (majed-video) | بودكاست · مونتاج على الإيقاع · موشن بلا تصوير · كفر/ثمبنيل · دافنشي | `skills/<الاسم>/SKILL.md` (النص الأصلي + قسم Konhub بالآخر) | نفس محرّك `studio` | نفس اللي فوق |
| **facecammaxxing** (aaksa) | لحظات talking-head مبهرة (كلمة ورا الراس، إضاءة، زجاج، ريلز تدور، zoom-punch…) | `pro/facecam/SKILL.md` | `pro/facecam` مباشرة، أو `scripts/pro.py` لمزجه مع فيديو مقصوص | خطوطه الأصلية + احتياطي عربي · تقسيم كلمات عربي وRTL · رندر بقطع (كان يطيح WebGL) · swangle على لينكس · مسار Chrome محلي · يحفظ HDR (`hdrGfx`) |
| **effects-skill — 36 مؤثر** (Dryxio) | مؤثر واحد على مقطع | `pro/fx36/SKILL.md` | `pro/fx36` (`node scripts/effects.mjs`) أو `scripts/fx36.py` للفيديو النهائي | خطوطه الأصلية + احتياطي عربي · نصوصه الافتراضية مترجمة · قص الشخص بـRVM على المعالج · مسار Chrome · `fx36.py` يحفظ HDR |
| **split-animated-talking-head** (kevinbadi/kevs) | المتحدث بشريط تحت + مسرح موشن فوق | `pro/sources/kevinbadi_kevs-talking-head-editor/skills/split-animated-talking-head/SKILL.md` + `pro/split/kevs-references/` | قوالبه بـ`pro/split/kevs/` · `pro/split/split.py` (نسخة جاهزة بإعداداته: CHAR، ORANGE، Oswald/Luckiest Guy، كلمة وحدة على خط اللون، الشريط 1056×960 عند y=936) | العربي: Lalezar للكابشن وKonhubBase للعناوين · HDR على الإشارة |
| longform-animated-talking-head · split-animated-short · fireship-style · reverse-engineer (kevinbadi/open-edits) | يوتيوب طويل · أفاتار · Fireship بلا وجه · تحليل مرجع | `pro/sources/kevinbadi_open-edits/skills/<s>/SKILL.md` | قوالبه بنفس المجلد | — |
| **claude-editing-skills — 11 أسلوب** (Artem Novitckii) | split-screen · explainer · storytelling · ranking-list · behind-the-person · trial-reels · orbit-reel · picture-stack · scene-switch · shape-shift · visual-notes | `pro/novitckii/skills/<s>/SKILL.md` | `reel.py style <work> <s> <spec.json>` أو `kit/.venv/bin/python skills/<s>/build.py spec.json` | الكلمات من تفريغ Konhub بدل Groq (بلا مفتاح) · احتياطي عربي بكل عائلات خطوطه + RTL تلقائي |
| **ghost-editor** (kurbaitaev) | فيديو كامل بوصفة: clean-os · whiteboard · news-package · kinetic-doc · data-story · step-deck · hologram-hud · seoul-list… | `pro/ghost/SKILL.md` + `pro/ghost/recipes/<r>/README.md` و`SYSTEM.md` | `pro/ghost` مثل ما هو (`scripts/doctor.sh` أول) | — (أصلي بالكامل) |
| talking-head-editor (griffinwooldridge) · talking-head-video (jacobksamuelson) · naive-video-skill · video-editor (malenaaza) | لو المستخدم طلبها بالاسم أو الخطة احتاجت طريقتها | `pro/sources/<s>/SKILL.md` | من مجلدها | — |
| **Hoss** (محرّك Konhub — تفرّع من محرّك majed) | لو الـGuideline اختاره (`engine.route: "hoss"`)، أو الخطة تحتاج اللي عنده بس: قص نظيف آلي، توقيت بالمحاذاة، مزج Pro، HDR داخل الرندر | `skills/konhub-editor-ai/SKILL.md` (قسم «مسار الكلام للكاميرا») | `scripts/reel.py` | — |
| **HyperFrames** (heygen) | قطع جاهزة (إشعارات، رسوم بيانية، UI، كابشن) | `engine/html/registry/<item>/` + `references/hyperframes/` | داخل Hoss أو أي صفحة HTML | المعرض `catalog/gallery/sheets` |

## إصلاحات Konhub (تنطبق على أي مسار يحتاجها — جودة، مو ذوق)
- **ما تنقطع كلمة:** `reel.py joins` (حارس نهايات الكلمات من griffin).
- **التوقيت:** `realign` ← `sync` (محاذاة بالنموذج + الطاقة) — `sync --check` ≥ 90٪ ضمن 70ms.
- **HDR والآيفون:** `reel.py finish` يرجّع Apple SEI وDolby Vision وamve لأي ناتج.
- **العربي:** RTL، تقسيم بالكلمات مو بالحروف، `letter-spacing:0`.
- **بيئات بلا GPU أو نت:** swangle، Chrome محلي، `HOSS_OFFLINE_FONTS=1` (الخطوط الأصلية ما تنحمّل، والعربي يغطي).
- **المراجع الداخلي** قبل أي تسليم (`review.py` + `agents/hoss-reviewer.md`) — يفحص على قواعد السكل المستخدمة + الـGuideline.
