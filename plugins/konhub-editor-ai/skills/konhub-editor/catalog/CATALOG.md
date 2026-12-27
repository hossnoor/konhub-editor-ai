# كتالوج Hoss — كل الأدوات والمؤثرات والأصوات

229 أداة بـ17 فئة. **بحث:** `python3 catalog/find.py <كلمة>` (أو `reel.py find - <كلمة>`) — يدوّر هني وبمكتبة HyperFrames (434) والأصوات (103).
استخدم **الرقم** (مثل `L-04`) بخطة `plan.md`. المحرّك: **Hoss** = هذا السكل · **Studio** = `$STUDIO` (المسارات الثانية) · **إلهام** = وصفة من سكل ثاني.

| الفئة | | |
|---|---|---|
| **A** | [التحليل والتخطيط](#a) | قبل أي مونتاج — المخرج |
| **X** | [القص والتنظيف](#x) | السكتات، التأتأة، الإعادات، الحذف |
| **U** | [الصوت](#u) | تنظيف الكلام، العلو، الموسيقى |
| **S** | [المؤثرات الصوتية](#s) | مفاتيح sfx.json + مكتبة 103 صوت حقيقي |
| **C** | [الكابشن والكتابة](#c) | الكابشن، حركات الكلمات، الكلام ورا الراس |
| **Z** | [الكاميرا والزوم](#z) | حركة الكادر على الوجه |
| **L** | [التخطيطات](#l) | وين الشخص ووين الرسم بكل لحظة |
| **M** | [قطع الموشن (Canvas)](#m) | قطع جاهزة تتلوّن بألوان الثيم — MK.* و B.* |
| **H** | [الموشن HTML + مكتبة HyperFrames](#h) | 434 قطعة جاهزة + مشاهد GSAP |
| **T** | [الانتقالات](#t) | بين المراحل والمشاهد — كل وحدة بسبب |
| **F** | [مؤثرات تتبع الوجه](#f) | حول الوجه بدون ما تغطيه |
| **B** | [الخلفيات والأساليب الخاصة](#b) | كولاج، خلفية بديلة، أفاتار، مشاهد مولّدة (Studio) |
| **V** | [الكفر والثمبنيل](#v) | أول فريم وصورة يوتيوب |
| **R** | [المسارات](#r) | أنواع الشغل اللي لها مسار كامل |
| **E** | [التصدير والفحص](#e) | المقاسات، الفحص، التايملاين |
| **I** | [الهوية والألوان](#i) | ألوان، خط، شعار |
| **P** | [وصفات أساليب (إلهام)](#p) | أساليب كاملة من سكيلز ثانية — تتنفّذ بأدوات Hoss |

## A · التحليل والتخطيط
_قبل أي مونتاج — المخرج_

| # | الأداة | متى (المعنى) | كيف | محرّك |
|---|---|---|---|---|
| `A-21` | Guideline المستخدم | أول كل مشروع | `guideline.py show / init / learn / refs add / package` | Hoss |
| `A-20` | محاذاة دقيقة بالنموذج | تلقائي داخل sync | `reel.py sync <work>` | Hoss |
| `A-01` | التحليل الشامل | أول شي بكل فيديو، وعيده بعد التفريغ | `reel.py analyze <work>` | Hoss |
| `A-02` | فحص التصوير السريع | بعد cut، قبل التخطيطات | `reel.py inspect <work>` | Hoss |
| `A-03` | سوّه زي هالريل | العميل عطاك ريل يعجبه | `reel.py ref <work> <ريل.mp4>` | Hoss |
| `A-04` | أرقام الخطة | وقت كتابة plan.md | `reel.py plan <work>` | Hoss |
| `A-05` | الملخّص والخطة | بعد التحليل وقبل التنفيذ — إلزامي | `director/templates/` | Hoss |
| `A-06` | بحث بالمعنى عن لقطة | مونتاج من مقاطع كثيرة أو b-roll | `$STUDIO/references/find-shots.md` | Studio |

## X · القص والتنظيف
_السكتات، التأتأة، الإعادات، الحذف_

| # | الأداة | متى (المعنى) | كيف | محرّك |
|---|---|---|---|---|
| `X-00` | ⛔ القص النظيف المشدود (V5.1) | كل فيديو كلام — الافتراضي | `reel.py realign <work> ← cleancut <work> [--style tight|natural] ← regroup ← captions ← cut` | Hoss |
| `X-01` | خطة قص السكتات | init يسويها تلقائياً | `reel.py init / silence <work>` | Hoss |
| `X-02` | التأتأة و«آآ» | كل فيديو كلام | `reel.py fillers <work> [--apply 1,2]` | Hoss |
| `X-03` | الإعادات (أحسن محاولة) | صوّر الجملة كذا مرة | `reel.py retakes <work>` | Hoss |
| `X-04` | حذف بطلب | ملاحظات المستخدم / حذف فكرة | `reel.py remove <work> من إلى` | Hoss |
| `X-05` | حارس نهايات الكلمات | تلقائي داخل cut | `reel.json ← tailGuard (افتراضي true)` | Hoss |
| `X-06` | فحص اللحامات | قبل التسليم — إلزامي | `reel.py joins <work>` | Hoss |
| `X-07` | سماع فترة | قبل أي قص تردد أو remove | `reel.py listen <work> من إلى` | Hoss |
| `X-08` | تصحيحات محفوظة | اسم يتكرر غلط | `reel.py correct <work> «غلط» «صح»` | Hoss |
| `X-09` | حذف جملة كاملة | جملة زايدة | `engine/10_script_edit.py <work> drop N` | Hoss |
| `X-10` | قفزات القص (Jump cut zoom) | مطفي افتراضياً (cutZoom) | `reel.json ← cutZoom` | Hoss |
| `X-12` | فحص الملابس (قشور، غير مكوية) | كل فيديو — تلقائي بمسار الكلام | `تلقائي داخل cut (reel.json ← clothes) · Studio: reel.py clothes - <الفيديو>` | Hoss |
| `X-11` | الضحكة ووقفة النكتة | كوميدي/عفوي | `references/cutting.md` | Hoss |

## U · الصوت
_تنظيف الكلام، العلو، الموسيقى_

| # | الأداة | متى (المعنى) | كيف | محرّك |
|---|---|---|---|---|
| `U-01` | تنظيف تلقائي | الافتراضي | `reel.json ← audio.clean: auto` | Hoss |
| `U-02` | صوت بودكاست | مايك جوال، ضوضاء | `audio.clean: podcast` | Hoss |
| `U-03` | تنظيف معتدل/خفيف | صدى خفيف، مكيف | `audio.clean: medium | light` | Hoss |
| `U-04` | بدون تنظيف | صوت استوديو | `audio.clean: off` | Hoss |
| `U-05` | موسيقى أصلية | ⛔ بس لو طلب موسيقى بوضوح · ⛔ ما طلبها | `node engine/score/bed.mjs <work> --mood calm|warm|tech + reel.json ← music:true` | Hoss |
| `U-06` | موسيقى من ملفه | ⛔ بس بطلب واضح | `bg-audio.* + reel.json ← music:true` | Hoss |
| `U-07` | قبل/بعد الصوت | بعد cut لو نظّف | `تلقائي` | Hoss |

## S · المؤثرات الصوتية
_مفاتيح sfx.json + مكتبة 103 صوت حقيقي_

| # | الأداة | متى (المعنى) | كيف | محرّك |
|---|---|---|---|---|
| `S-20` | أصوات بالمعنى (auto) | كل فيديو فيه موشن | `sfx.json ← auto: [[t, "card-in"], …]` | Hoss |
| `S-01` | ووش صاعد (whoosh_up) | دخول عنصر/نافذة | `sfx.json ← "whoosh_up": [ث, ث…]` | Hoss |
| `S-02` | ووش نازل (whoosh_down) | خروج/تبديل | `sfx.json ← "whoosh_down": [ث, ث…]` | Hoss |
| `S-03` | ووش ناعم (soft) | حركة هادية | `sfx.json ← "soft": [[ث, قوة ≤0.05]]` | Hoss |
| `S-04` | ضربة ناعمة (thud) | رقم يخبط/نتيجة | `sfx.json ← "thud": [ث, ث…]` | Hoss |
| `S-05` | ضربة سينمائية (sub) | اللحظة الكبيرة بس | `sfx.json ← "sub": [ث, ث…]` | Hoss |
| `S-06` | بوب (pop) | ظهور عنصر صغير | `sfx.json ← "pop": [ث, ث…]` | Hoss |
| `S-07` | كليك (click) | ضغطة مؤشر/زر | `sfx.json ← "click": [ث, ث…]` | Hoss |
| `S-08` | نقرة (tap) | لمسة خفيفة | `sfx.json ← "tap": [ث, ث…]` | Hoss |
| `S-09` | رايزر (riser) | تشويق ينتهي على الكشف | `sfx.json ← "riser": [[ث النهاية, مدة]]` | Hoss |
| `S-10` | تكّات عدّاد (counter) | أرقام تعدّ | `sfx.json ← "counter": [[ث, مدة]]` | Hoss |
| `S-11` | كيبورد (type) | كتابة/بحث | `sfx.json ← "type": [[ث, مدة]]` | Hoss |
| `S-12` | جرس زجاجي (shimmer) | لمعة/نجاح | `sfx.json ← "shimmer": [ث, ث…]` | Hoss |
| `S-13` | قلتش (glitch) | خطأ/تقني | `sfx.json ← "glitch": [ث, ث…]` | Hoss |
| `S-20` | أي صوت من المكتبة بالاسم | تبي صوت معيّن | `sfx.json ← "file": [[ث, "ding/…ogg", 0.1]] · القائمة engine/sfx/manifest.json` | Hoss |
| `S-21` | علو المؤثرات | حسب تعليمات المستخدم | `reel.json ← sfxGain` | Hoss |
| `S-22` | ضربات على الإيقاع | مونتاج على أغنية، ضربات فوق كلام | `$STUDIO/references/beat-fx.md` | Studio |

## C · الكابشن والكتابة
_الكابشن، حركات الكلمات، الكلام ورا الراس_

| # | الأداة | متى (المعنى) | كيف | محرّك |
|---|---|---|---|---|
| `C-20` | ستايلات كابشن حديثة | بطلب أو Guideline أو شدة 2 | `reel.json ← caption.style` | Hoss |
| `C-01` | الكفر داخل الفيديو | كل ريل | `reel.json ← cover — references/cover.md` | Hoss |
| `C-02` | كابشن الهوية brand | الافتراضي والوحيد | `reel.json ← caption.style: brand` | Hoss |
| `C-03` | كلمات hot | الجمل المهمة بس | `fixes.json ← hot` | Hoss |
| `C-04` | حركات الكلمة | كلمة تستاهل | `fixes.json ← fx — $STUDIO/references/word-fx.md` | Hoss/Studio |
| `C-05` | الكلام ورا الراس | كلمة القلب، خلفية نظيفة | `motion ← [s,e,"behind"] أو reel.json ← behind` | Hoss |
| `C-06` | طبقات الهوك | هوك قوي | `$STUDIO/references/cut-styles.md §7.5.1` | Studio |
| `C-07` | SRT | يوتيوب/منصات | `$STUDIO/scripts/09_srt.py` | Studio |

## Z · الكاميرا والزوم
_حركة الكادر على الوجه_

| # | الأداة | متى (المعنى) | كيف | محرّك |
|---|---|---|---|---|
| `Z-01` | زوم إن مباشر (قفزة) | بداية فكرة — كأنها لقطة ثانية | `zoom.json — references/zoom.md (zoomplan يطلّع مسودة)` | Hoss |
| `Z-02` | زوم آوت مباشر | رجوع مع فكرة جديدة | `zoom.json — references/zoom.md (zoomplan يطلّع مسودة)` | Hoss |
| `Z-03` | تصاعدي سريع | الكلمة الأهم (رقم، مفاجأة) | `zoom.json — references/zoom.md (zoomplan يطلّع مسودة)` | Hoss |
| `Z-04` | تصاعدي بطيء | جملة تبني/تشويق | `zoom.json — references/zoom.md (zoomplan يطلّع مسودة)` | Hoss |
| `Z-05` | زوم آوت بطيء | تهدئة أو ختام | `zoom.json — references/zoom.md (zoomplan يطلّع مسودة)` | Hoss |
| `Z-06` | punch-in على ردة فعل | كوميدي/مفاجأة | `zoom.json — references/zoom.md (zoomplan يطلّع مسودة)` | Hoss |
| `Z-07` | زوم سريع بموشن بلور | لحظة قوية | `reel.json ← motionBlur.extra: [[s,e]]` | Hoss |
| `Z-08` | كاميرا داخل المشهد | تركيز داخل رسم مزحوم | `MK.camera(t,{cx,cy,keys})` | Hoss |

## L · التخطيطات
_وين الشخص ووين الرسم بكل لحظة_

| # | الأداة | متى (المعنى) | كيف | محرّك |
|---|---|---|---|---|
| `L-01` | الوجه بس | رأي، إحساس، قصة — الافتراضي | `بلا نافذة` | Hoss |
| `L-02` | كرت: الرسم فوق والشخص تحت | شرح والوجه لازم يبقى · ⛔ رسم كبير | `reel.json ← motion: [[s,e,"card"]]` | Hoss |
| `L-03` | راسه طالع من الكرت | شرح أطول، أول نافذة · ⛔ كاميرا تتحرك | `reel.json ← motion: [[s,e,"headout"]]` | Hoss |
| `L-04` | مقصوص قدّام الرسم | رقم إثبات، قائمة، صورة يتكلم عنها · ⛔ الخلفية جزء من المعنى | `reel.json ← motion: [[s,e,"cutout"]]` | Hoss |
| `L-05` | الرسم ياخذ الشاشة | أعقد آلية — مرة أو مرتين · ⛔ جملة عاطفية | `reel.json ← motion: [[s,e,"full"]]` | Hoss |
| `L-06` | كرت صغير تحت | الرسم هو الأساس · ⛔ التعبير مهم | `reel.json ← motion: [[s,e,"lower"]]` | Hoss |
| `L-07` | كلمة ورا الراس | كلمة القلب · ⛔ خلفية مزحومة | `reel.json ← motion: [[s,e,"behind"]]` | Hoss |
| `L-08` | شاشة مقسومة | تسجيل شاشة + وجه | `reel.py split <work> — references/split-screen.md` | Hoss |
| `L-10` | حجم الشخص بـcutout | تصوير قريب — كبّره 1000–1100 | `theme.json ← cutoutH` | Hoss |
| `L-09` | مساحة الرسم لأي تخطيط | غير card | `director/layouts.md` | Hoss |

## M · قطع الموشن (Canvas)
_قطع جاهزة تتلوّن بألوان الثيم — MK.* و B.*_

| # | الأداة | متى (المعنى) | كيف | محرّك |
|---|---|---|---|---|
| `M-01` | شكل واحد يتحوّل (MK.morph) | خطوة تولّد خطوة — مشهد بلقطة وحدة | `MK.morph(t,{…}) — references/motion-pro.md · motion.md` | Hoss |
| `M-02` | رقم الإثبات (MK.proof) | توفير/ربح/تكلفة — بنود تغيّر الرقم | `MK.proof(t,{…}) — references/motion-pro.md · motion.md` | Hoss |
| `M-03` | هوك مكدّس (MK.stack) | جمل قصيرة متوازية | `MK.stack(t,{…}) — references/motion-pro.md · motion.md` | Hoss |
| `M-04` | عنوان بالبلور/الحبر (MK.title) | كل عنوان | `MK.title(t,{…}) — references/motion-pro.md · motion.md` | Hoss |
| `M-05` | كلمة تتدحرج (MK.slot) | مقارنة مدد/أسعار | `MK.slot(t,{…}) — references/motion-pro.md · motion.md` | Hoss |
| `M-06` | دائرة نسبة (MK.donut) | نسبة مئوية | `MK.donut(t,{…}) — references/motion-pro.md · motion.md` | Hoss |
| `M-07` | عدّاد بعجلات (MK.odometer) | رقم كبير يعدّ | `MK.odometer(t,{…}) — references/motion-pro.md · motion.md` | Hoss |
| `M-08` | بطاقة رقم (MK.statCard) | رقم مع وصف | `MK.statCard(t,{…}) — references/motion-pro.md · motion.md` | Hoss |
| `M-09` | شبكة أرقام (MK.statGrid) | 2–4 أرقام | `MK.statGrid(t,{…}) — references/motion-pro.md · motion.md` | Hoss |
| `M-10` | أعمدة مقارنة (MK.compareBars) | قبل/بعد، خيارين | `MK.compareBars(t,{…}) — references/motion-pro.md · motion.md` | Hoss |
| `M-11` | خط بياني (MK.lineChart) | نمو/اتجاه | `MK.lineChart(t,{…}) — references/motion-pro.md · motion.md` | Hoss |
| `M-12` | خط زمني (MK.timeline) | مراحل/تاريخ | `MK.timeline(t,{…}) — references/motion-pro.md · motion.md` | Hoss |
| `M-13` | صف أيقونات (MK.iconArray) | عدد من كل/نسبة بصرية | `MK.iconArray(t,{…}) — references/motion-pro.md · motion.md` | Hoss |
| `M-14` | كتابة حركية (MK.kinetic) | جملة قوية | `MK.kinetic(t,{…}) — references/motion-pro.md · motion.md` | Hoss |
| `M-15` | صندوق تعليق (MK.commentBox) | تعليق/سؤال جمهور | `MK.commentBox(t,{…}) — references/motion-pro.md · motion.md` | Hoss |
| `M-16` | ختم (MK.stamp) | حكم/نتيجة | `MK.stamp(t,{…}) — references/motion-pro.md · motion.md` | Hoss |
| `M-17` | انفجار خطوط (MK.burst) | لحظة إثارة | `MK.burst(t,{…}) — references/motion-pro.md · motion.md` | Hoss |
| `M-18` | إطار تقني (MK.techFrame) | شاشة/أداة | `MK.techFrame(t,{…}) — references/motion-pro.md · motion.md` | Hoss |
| `M-19` | مؤشر يضغط (MK.cursor) | أداة/تطبيق | `MK.cursor(t,{…}) — references/motion-pro.md · motion.md` | Hoss |
| `M-20` | قلم تظليل (MK.marker) | كلمة بجملة | `MK.marker(t,{…}) — references/motion-pro.md · motion.md` | Hoss |
| `M-21` | أيقونة خطية (MK.icon) | مع أي عنصر | `MK.icon(t,{…}) — references/motion-pro.md · motion.md` | Hoss |
| `M-22` | كاميرا (MK.camera) | تركيز | `MK.camera(t,{…}) — references/motion-pro.md · motion.md` | Hoss |
| `M-23` | رجّة (MK.shake) | ضربة | `MK.shake(t,{…}) — references/motion-pro.md · motion.md` | Hoss |
| `M-B01` | عدّاد (B.counter) | تركيب مشهد خاص | `B.counter(…) — engine/blocks.js` | Hoss |
| `M-B02` | عمود (B.bar) | تركيب مشهد خاص | `B.bar(…) — engine/blocks.js` | Hoss |
| `M-B03` | كرت (B.card) | تركيب مشهد خاص | `B.card(…) — engine/blocks.js` | Hoss |
| `M-B04` | حبّة (B.pill) | تركيب مشهد خاص | `B.pill(…) — engine/blocks.js` | Hoss |
| `M-B05` | شارة (B.badge) | تركيب مشهد خاص | `B.badge(…) — engine/blocks.js` | Hoss |
| `M-B06` | سهم (B.arrow) | تركيب مشهد خاص | `B.arrow(…) — engine/blocks.js` | Hoss |
| `M-B07` | خط (B.line) | تركيب مشهد خاص | `B.line(…) — engine/blocks.js` | Hoss |
| `M-B08` | نص (B.text) | تركيب مشهد خاص | `B.text(…) — engine/blocks.js` | Hoss |
| `M-B09` | أيقونة (B.icon) | تركيب مشهد خاص | `B.icon(…) — engine/blocks.js` | Hoss |
| `M-B10` | تتابع (B.stagger) | تركيب مشهد خاص | `B.stagger(…) — engine/blocks.js` | Hoss |
| `M-90` | نوابض فيزيائية | كل حركة | `references/motion-pro.md §2` | Hoss |
| `M-91` | موشن بلور | تلقائي بنوافذ الموشن | `reel.json ← motionBlur` | Hoss |

## H · الموشن HTML + مكتبة HyperFrames
_434 قطعة جاهزة + مشاهد GSAP_

| # | الأداة | متى (المعنى) | كيف | محرّك |
|---|---|---|---|---|
| `H-01` | مشهد HTML + GSAP | Canvas ما يكفي | `html/_scene.template.html + reel.json ← html — references/engines.md` | Hoss |
| `H-02` | مكتبة HyperFrames (434) | قبل ما تبني من الصفر | `engine/html/registry/INDEX.md — find - <كلمة>` | Hoss |
| `H-03` | لوتي | أيقونة/شخصية متحركة | `HL.add(lottie.loadAnimation(…))` | Hoss |
| `H-00` | ⛔ توقيت الكلمة WT() | كل دخول عنصر موشن | `WT('الكلمة', بعد_ث, رقم_التكرار)` | Hoss |
| `H-04` | عدّاد حاد تحت البلور | أي رقم يعدّ بـHTML | `references/engines.md` | Hoss |
| `H-05` | بلوكات: رسوم بيانية | تحتاج رسوم بيانية | `python3 catalog/find.py chart` | Hoss |
| `H-06` | بلوكات: عدّادات | تحتاج عدّادات | `python3 catalog/find.py count` | Hoss |
| `H-07` | بلوكات: شريط اسم أسفل | تحتاج شريط اسم أسفل | `python3 catalog/find.py lower third` | Hoss |
| `H-08` | بلوكات: إشعارات | تحتاج إشعارات | `python3 catalog/find.py notification` | Hoss |
| `H-09` | بلوكات: محادثات | تحتاج محادثات | `python3 catalog/find.py chat` | Hoss |
| `H-10` | بلوكات: خرائط | تحتاج خرائط | `python3 catalog/find.py map` | Hoss |
| `H-11` | بلوكات: كتابة حركية | تحتاج كتابة حركية | `python3 catalog/find.py kinetic` | Hoss |
| `H-12` | بلوكات: انتقالات | تحتاج انتقالات | `python3 catalog/find.py transition` | Hoss |
| `H-13` | بلوكات: كابشن | تحتاج كابشن | `python3 catalog/find.py caption` | Hoss |
| `H-14` | بلوكات: شعار | تحتاج شعار | `python3 catalog/find.py logo` | Hoss |

## T · الانتقالات
_بين المراحل والمشاهد — كل وحدة بسبب_

| # | الأداة | متى (المعنى) | كيف | محرّك |
|---|---|---|---|---|
| `T-01` | الحاوية تتمدد | خطوة تولّد خطوة | `MK.morph(…)` | Hoss |
| `T-02` | فتحة من الضغطة | زر ← صفحة | `MK.iris(…)` | Hoss |
| `T-03` | الأرضية تتلوّن | قلب الفكرة/النتيجة | `MK.flood(…)` | Hoss |
| `T-04` | دخول مسحوب | بنود متوازية | `MK.whip(…)` | Hoss |
| `T-05` | تبديل بالبلور | محتوى بنفس المسرح | `MK.withVis(…)` | Hoss |
| `T-06` | تلاشي الفيديو بمكانه | دخول/خروج full (تلقائي) | `تلقائي` | Hoss |
| `T-07` | الغرفة تتلاشى ورا الشخص | دخول cutout (تلقائي) | `تلقائي` | Hoss |
| `T-08` | انتقالات HyperFrames | انتقال خاص | `find - transition` | Hoss |

## F · مؤثرات تتبع الوجه
_حول الوجه بدون ما تغطيه_

| # | الأداة | متى (المعنى) | كيف | محرّك |
|---|---|---|---|---|
| `F-01` | إطار يقفل على الوجه | «ركّز هنا» | `MK.lockOn(t,{…}) — يحتاج FACE_ (13_matte.py)` | Hoss |
| `F-02` | بطاقة اسم | تعريف ضيف/متحدث | `MK.nameTag(t,{…}) — يحتاج FACE_ (13_matte.py)` | Hoss |
| `F-03` | تغميق أسفل الكادر | كابشن على خلفية مزحومة | `MK.bottomFade(t,{…}) — يحتاج FACE_ (13_matte.py)` | Hoss |
| `F-04` | نقطة جنب الوجه | كرت رقم صغير جنبه | `MK.besideFace(t,{…}) — يحتاج FACE_ (13_matte.py)` | Hoss |
| `F-05` | قص الشخص + تتبع الوجه | تلقائي مع headout/cutout/behind | `engine/13_matte.py (config يشغّله)` | Hoss |

## B · الخلفيات والأساليب الخاصة
_كولاج، خلفية بديلة، أفاتار، مشاهد مولّدة (Studio)_

| # | الأداة | متى (المعنى) | كيف | محرّك |
|---|---|---|---|---|
| `B-01` | كولاج: الشاشة ورقة وهو قصاصة | محتوى قصصي/مرح | `$STUDIO/references/collage.md` | Studio |
| `B-02` | خلفية بديلة | خلفية التصوير سيئة | `$STUDIO/references/backdrop.md` | Studio |
| `B-03` | مشاهد مولّدة خلف الرسم | جملة ما ينرسم لها | `$STUDIO/references/gen-scenes.md` | Studio |
| `B-04` | أفاتار يتكلم بمكان | «تخيلني بالمكتب» | `$STUDIO/references/talking-avatar.md` | Studio |
| `B-05` | الشخص يختفي والشاشة إنفوقرافيك | شرح كامل | `$STUDIO/references/explainer-and-pace.md` | Studio |
| `B-06` | تسجيل شاشة بنسبته | شرح تطبيق | `$STUDIO/references/screen-recording.md` | Studio |
| `B-07` | ونشوت بلا قص | إعلان تطبيق/خطوات | `$STUDIO/references/one-take.md` | Studio |
| `B-08` | شرح موقع/تطبيق بلقطات حقيقية | ديمو | `$STUDIO/references/web-app-explainer.md` | Studio |

## V · الكفر والثمبنيل
_أول فريم وصورة يوتيوب_

| # | الأداة | متى (المعنى) | كيف | محرّك |
|---|---|---|---|---|
| `V-01` | كفر الريل | كل ريل | `playbooks/thumbnail.md (28_cover.py)` | Studio |
| `V-02` | ثمبنيل يوتيوب | يوتيوب | `playbooks/thumbnail.md (33_thumb.py)` | Studio |
| `V-03` | معاينة بحجم الجوال | قبل التسليم | `$STUDIO/scripts/34_phone_preview.py` | Studio |

## R · المسارات
_أنواع الشغل اللي لها مسار كامل_

| # | الأداة | متى (المعنى) | كيف | محرّك |
|---|---|---|---|---|
| `R-01` | كلام للكاميرا | شخص يتكلم — أي مقاس ← ريل | `konhub-editor-ai` | Hoss |
| `R-02` | بودكاست ومقابلات | قصقصة حلقة، كاميرتين، حلقة 16:9 | `playbooks/podcast.md` | Hoss |
| `R-03` | مونتاج على الإيقاع | مقاطع بلا كلام | `playbooks/montage.md` | Hoss |
| `R-04` | فيلم/إعلان موشن | بلا تصوير، ديمو تطبيق | `playbooks/motion-film.md` | Hoss |
| `R-05` | كفر وثمبنيل | صور | `playbooks/thumbnail.md` | Hoss |
| `R-06` | مراجعة منتج | تعليق صوتي فوق لقطات المنتج | `playbooks/product-review.md` | Hoss |
| `R-07` | كاب كت | يبي يعدّل بيده (capcut.md) | `playbooks/talking-head.md` | Hoss |
| `R-08` | شاشة مقسومة | تسجيل شاشة + وجه | `split` | Hoss |

## E · التصدير والفحص
_المقاسات، الفحص، التايملاين_

| # | الأداة | متى (المعنى) | كيف | محرّك |
|---|---|---|---|---|
| `E-20` | المراجع الداخلي | كل فيديو قبل التسليم — إلزامي | `review.py pack ← konhub-reviewer ← review.py apply` | Hoss |
| `E-01` | معاينة لقطات | بعد كل مرحلة | `reel.py preview <work> t1 t2 …` | Hoss |
| `E-02` | فحص المساحات الآمنة | قبل التسليم — إلزامي | `reel.py check <work>` | Hoss |
| `E-03` | الرندر | آخر خطوة | `reel.py render <work> --force` | Hoss |
| `E-04` | نسخة 4:5 / 1:1 | فيد انستقرام/لينكدإن | `reel.py export <work> 4:5|1:1` | Hoss |
| `E-05` | حلقة 16:9 كاملة | مصدر عرضي | `playbooks/podcast.md` | Studio |
| `E-07` | مشروع كاب كت | تعديل يدوي | `playbooks/talking-head.md (40_capcut.py · capcut.md)` | Studio |
| `E-09` | بيانات الأصل (آيفون/HDR) | كل ناتج من فيديو آيفون/HDR — إلزامي | `تلقائي بـrender و export · Studio: reel.py finish - <الناتج> --src <الأصل> [--from --to]` | Hoss |
| `E-08` | ورقة لقطات/سكوبات | شك بالإضاءة | `$STUDIO/scripts/25_scopes.py` | Studio |

## I · الهوية والألوان
_ألوان، خط، شعار_

| # | الأداة | متى (المعنى) | كيف | محرّك |
|---|---|---|---|---|
| `I-10` | مكتبة الخطوط العربية (41) | بطلب أو Guideline أو سبب إخراجي | `theme.json ← font (fonts/specimen.jpg)` | Hoss |
| `I-04` | تدخّل بالإضاءة والألوان (حاجة ماسة) | بس لحاجة ماسة: وجه غامق، إضاءة خلفية، صبغة واضحة، باهت — مو للتجميل · ⛔ الصورة كويسة أو جوّها مقصود | `reel.py grade <work> (يقترح + grade.jpg) ← --set suggest ← cut · Studio: grade - <الفيديو> --set suggest` | Hoss |
| `I-01` | ألوان من الفيديو | ما فيه هوية للعميل | `reel.py palette <work> [--pick N]` | Hoss |
| `I-02` | ألوان/خط العميل | عطاك هوية | `reel.json ← colors · theme.json ← font — director/identity.md` | Hoss |
| `I-03` | هوية الفيديو الافتراضية | الافتراضي | `الـGuideline` | Hoss |

## P · وصفات أساليب (إلهام)
_أساليب كاملة من سكيلز ثانية — تتنفّذ بأدوات Hoss_

| # | الأداة | متى (المعنى) | كيف | محرّك |
|---|---|---|---|---|
| `P-21` | 36 مؤثر Dryxio (معرّبة) | لحظة وحدة ملفتة — الشدة 1–2 · ⛔ الشدة 0 والفيديو الرسمي | `reel.py fx36 <work> <video> <effect> <start> <dur> --word ..` | fx36 |
| `P-22` | شريط المتحدث + مسرح موشن (kevs) | شرح خطوات، أرقام، قوائم — الشدة 1 | `reel.py band <work> band.json` | band |
| `P-23` | 11 أسلوب Novitckii | حسب نوع المحتوى | `reel.py style <work> <name> <spec.json>` | novitckii |
| `P-24` | وصفات ghost-editor (18) | فيديو كامل بأسلوب جاهز متكامل | `python3 pro/ghost/recipes/<r>/<builder>.py --api` | ghost |
| `P-25` | مكتبة حركات majed (109) | داخل مشاهد playbooks/talking-head.md / playbooks/motion-film.md | `studio/references/moves.md · studio/motion/moves/catalog.json (+ previews/)` | Studio |
| `P-26` | ستايلات majed (19) | شكل المشاهد كامل | `studio/references/styles.md · studio/motion/styles/catalog.json` | Studio |
| `P-07` | director | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/facecammaxxing/director.md` | إلهام |
| `P-08` | effects | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/facecammaxxing/effects.md` | إلهام |
| `P-09` | motion rules | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/facecammaxxing/motion-rules.md` | إلهام |
| `P-10` | broll | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/broll.md` | إلهام |
| `P-11` | cutout fx | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/cutout-fx.md` | إلهام |
| `P-12` | caption news README | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/recipes/caption-news-README.md` | إلهام |
| `P-13` | caption news SYSTEM | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/recipes/caption-news-SYSTEM.md` | إلهام |
| `P-14` | clean os README | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/recipes/clean-os-README.md` | إلهام |
| `P-15` | clean os SYSTEM | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/recipes/clean-os-SYSTEM.md` | إلهام |
| `P-16` | data story README | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/recipes/data-story-README.md` | إلهام |
| `P-17` | data story SYSTEM | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/recipes/data-story-SYSTEM.md` | إلهام |
| `P-18` | explainer vector README | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/recipes/explainer-vector-README.md` | إلهام |
| `P-19` | halftone dossier README | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/recipes/halftone-dossier-README.md` | إلهام |
| `P-20` | halftone dossier SYSTEM | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/recipes/halftone-dossier-SYSTEM.md` | إلهام |
| `P-21` | hologram hud README | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/recipes/hologram-hud-README.md` | إلهام |
| `P-22` | hologram hud SYSTEM | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/recipes/hologram-hud-SYSTEM.md` | إلهام |
| `P-23` | kinetic doc README | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/recipes/kinetic-doc-README.md` | إلهام |
| `P-24` | kinetic doc SYSTEM | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/recipes/kinetic-doc-SYSTEM.md` | إلهام |
| `P-25` | news package README | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/recipes/news-package-README.md` | إلهام |
| `P-26` | news package SYSTEM | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/recipes/news-package-SYSTEM.md` | إلهام |
| `P-27` | pov montage README | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/recipes/pov-montage-README.md` | إلهام |
| `P-28` | product page README | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/recipes/product-page-README.md` | إلهام |
| `P-29` | product page SYSTEM | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/recipes/product-page-SYSTEM.md` | إلهام |
| `P-30` | result podcast README | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/recipes/result-podcast-README.md` | إلهام |
| `P-31` | result podcast SYSTEM | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/recipes/result-podcast-SYSTEM.md` | إلهام |
| `P-32` | seoul list README | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/recipes/seoul-list-README.md` | إلهام |
| `P-33` | seoul list SYSTEM | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/recipes/seoul-list-SYSTEM.md` | إلهام |
| `P-34` | stan style README | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/recipes/stan-style-README.md` | إلهام |
| `P-35` | stan style SYSTEM | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/recipes/stan-style-SYSTEM.md` | إلهام |
| `P-36` | step deck README | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/recipes/step-deck-README.md` | إلهام |
| `P-37` | step deck SYSTEM | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/recipes/step-deck-SYSTEM.md` | إلهام |
| `P-38` | swiss grid README | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/recipes/swiss-grid-README.md` | إلهام |
| `P-39` | swiss grid SYSTEM | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/recipes/swiss-grid-SYSTEM.md` | إلهام |
| `P-40` | tactile paper README | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/recipes/tactile-paper-README.md` | إلهام |
| `P-41` | tactile paper SYSTEM | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/recipes/tactile-paper-SYSTEM.md` | إلهام |
| `P-42` | telestrator README | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/recipes/telestrator-README.md` | إلهام |
| `P-43` | telestrator SYSTEM | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/recipes/telestrator-SYSTEM.md` | إلهام |
| `P-44` | whiteboard README | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/recipes/whiteboard-README.md` | إلهام |
| `P-45` | whiteboard SYSTEM | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/recipes/whiteboard-SYSTEM.md` | إلهام |
| `P-46` | reference study prompt | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/reference-study-prompt.md` | إلهام |
| `P-47` | sound and memes | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/sound-and-memes.md` | إلهام |
| `P-48` | styles | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/styles.md` | إلهام |
| `P-49` | take selection | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/ghost-editor/take-selection.md` | إلهام |
| `P-50` | griffin talking head editor | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/griffin-talking-head-editor.md` | إلهام |
| `P-51` | malenaaza video editor | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/malenaaza-video-editor.md` | إلهام |
| `P-52` | behind the person | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/novitckii/behind-the-person.md` | إلهام |
| `P-53` | explainer | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/novitckii/explainer.md` | إلهام |
| `P-54` | orbit reel | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/novitckii/orbit-reel.md` | إلهام |
| `P-55` | picture stack | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/novitckii/picture-stack.md` | إلهام |
| `P-56` | ranking list | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/novitckii/ranking-list.md` | إلهام |
| `P-57` | scene switch | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/novitckii/scene-switch.md` | إلهام |
| `P-58` | shape shift | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/novitckii/shape-shift.md` | إلهام |
| `P-59` | split screen | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/novitckii/split-screen.md` | إلهام |
| `P-60` | storytelling | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/novitckii/storytelling.md` | إلهام |
| `P-61` | trial reels | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/novitckii/trial-reels.md` | إلهام |
| `P-62` | visual notes | إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل | `recipes/novitckii/visual-notes.md` | إلهام |
