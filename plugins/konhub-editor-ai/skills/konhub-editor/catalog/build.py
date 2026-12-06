# -*- coding: utf-8 -*-
"""build.py — يبني كتالوج Hoss: catalog.json + CATALOG.md من قائمة وحدة (عدّل هني وأعد التشغيل: python3 build.py)
   كل أداة: id · الاسم · الفئة · وش تسوي · متى (المعنى) · متى لا · كيف (أمر/كود) · المحرّك · وسوم للبحث"""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
CATS = [
 ("A", "التحليل والتخطيط", "قبل أي مونتاج — المخرج"),
 ("X", "القص والتنظيف", "السكتات، التأتأة، الإعادات، الحذف"),
 ("U", "الصوت", "تنظيف الكلام، العلو، الموسيقى"),
 ("S", "المؤثرات الصوتية", "مفاتيح sfx.json + مكتبة 103 صوت حقيقي"),
 ("C", "الكابشن والكتابة", "الكابشن، حركات الكلمات، الكلام ورا الراس"),
 ("Z", "الكاميرا والزوم", "حركة الكادر على الوجه"),
 ("L", "التخطيطات", "وين الشخص ووين الرسم بكل لحظة"),
 ("M", "قطع الموشن (Canvas)", "قطع جاهزة تتلوّن بألوان الثيم — MK.* و B.*"),
 ("H", "الموشن HTML + مكتبة HyperFrames", "434 قطعة جاهزة + مشاهد GSAP"),
 ("T", "الانتقالات", "بين المراحل والمشاهد — كل وحدة بسبب"),
 ("F", "مؤثرات تتبع الوجه", "حول الوجه بدون ما تغطيه"),
 ("B", "الخلفيات والأساليب الخاصة", "كولاج، خلفية بديلة، أفاتار، مشاهد مولّدة (Studio)"),
 ("V", "الكفر والثمبنيل", "أول فريم وصورة يوتيوب"),
 ("R", "المسارات", "أنواع الشغل اللي لها مسار كامل"),
 ("E", "التصدير والفحص", "المقاسات، الفحص، التايملاين"),
 ("I", "الهوية والألوان", "ألوان، خط، شعار"),
 ("P", "وصفات أساليب (إلهام)", "أساليب كاملة من سكيلز ثانية — تتنفّذ بأدوات Hoss"),
]
E = []
def add(i, name, cat, what, when, how, eng="Hoss", tags="", avoid=""):
    E.append({"id": i, "name": name, "cat": cat, "what": what, "when": when, "avoid": avoid, "how": how, "engine": eng, "tags": tags})

# ── V5.6
add("P-21", "36 مؤثر Dryxio (معرّبة)", "P", "pastel-word · spotlight · glitch · comic-book · breaking-news · polaroid · tier-list · countdown · neon-frame … على مقطع من الفيديو، تحفظ HDR", "لحظة وحدة ملفتة — الشدة 1–2", "reel.py fx36 <work> <video> <effect> <start> <dur> --word ..", eng="fx36", tags="مؤثر مؤثرات 36 dryxio كلمة خلف ورا glitch كوميك أخبار عاجل بولارويد", avoid="الشدة 0 والفيديو الرسمي")
add("P-22", "شريط المتحدث + مسرح موشن (kevs)", "P", "المتحدث بشريط مدوّر ثابت تحت، فوقه عناوين/عدّاد آبل/شرائح/قوائم/صور/اقتباس بتوقيت الكلمة", "شرح خطوات، أرقام، قوائم — الشدة 1", "reel.py band <work> band.json", eng="band", tags="شريط سبلت kevs عدّاد آبل قائمة شرائح نص")
add("P-23", "11 أسلوب Novitckii", "P", "split-screen · explainer · storytelling · ranking-list · behind-the-person · trial-reels · orbit-reel · picture-stack · scene-switch · shape-shift · visual-notes", "حسب نوع المحتوى", "reel.py style <work> <name> <spec.json>", eng="novitckii", tags="أسلوب ستايل قالب سبلت شرح قصة ترتيب تير صور مدار")
add("P-24", "وصفات ghost-editor (18)", "P", "clean-os · whiteboard · news-package · kinetic-doc · data-story · step-deck · hologram-hud …", "فيديو كامل بأسلوب جاهز متكامل", "python3 pro/ghost/recipes/<r>/<builder>.py --api", eng="ghost", tags="ghost وصفة clean os وايتبورد أخبار وثائقي")
add("C-20", "ستايلات كابشن حديثة", "C", "karaoke · pop · outline · glow · pill · marker (بلا ظل)", "بطلب أو Guideline أو شدة 2", "reel.json ← caption.style", tags="كابشن ستايل كاريوكي بوب حدود توهج كبسولة ماركر")
add("S-20", "أصوات بالمعنى (auto)", "S", "حدث بصري ← صوت ومستوى وتوقيت (semantic.json) + سقف بالدقيقة حسب الشدة", "كل فيديو فيه موشن", "sfx.json ← auto: [[t, \"card-in\"], …]", tags="صوت أصوات مؤثرات صوتية معنى whoosh pop ميمز")
add("P-25", "مكتبة حركات majed (109)", "P", "حركات موشن مرقّمة (كابشن، نص، انتقال، كاميرا، كرت، توقيت) بمعاينات — FX.<id>", "داخل مشاهد playbooks/talking-head.md / playbooks/motion-film.md", "studio/references/moves.md · studio/motion/moves/catalog.json (+ previews/)", eng="Studio", tags="حركة حركات moves موشن انتقال كابشن majed")
add("P-26", "ستايلات majed (19)", "P", "أسطح وكروت وخطوط (paper · kraft · riso · newspaper · blueprint · glass · hairline …)", "شكل المشاهد كامل", "studio/references/styles.md · studio/motion/styles/catalog.json", eng="Studio", tags="ستايل ستايلات styles ورق جريدة بلوبرنت majed")
add("I-10", "مكتبة الخطوط العربية (41)", "I", "Cairo · Tajawal · Almarai · IBM Plex · Lalezar · Rakkas · Amiri · Reem Kufi · El Messiri …", "بطلب أو Guideline أو سبب إخراجي", "theme.json ← font (fonts/specimen.jpg)", tags="خط خطوط عربي فونت")
add("E-20", "المراجع الداخلي", "E", "وكيل مستقل يفحص اللقطات والتوقيت والمناطق الآمنة والشدة ويرجع إصلاحات", "كل فيديو قبل التسليم — إلزامي", "review.py pack ← konhub-reviewer ← review.py apply", tags="مراجعة مراجع فحص جودة reviewer")
add("A-21", "Guideline المستخدم", "A", "ذوق وهوية ومراجع كل مستخدم بلاقن صغيرة «<الاسم> Guideline» تتحدّث دوريًا", "أول كل مشروع", "guideline.py show / init / learn / refs add / package", tags="ذوق هوية guideline مراجع مستخدم")
add("A-20", "محاذاة دقيقة بالنموذج", "A", "MMS forced alignment لكل كلمة (لو مثبت) ثم ضبط الطاقة", "تلقائي داخل sync", "reel.py sync <work>", tags="توقيت محاذاة align")

# ── A التحليل والتخطيط
add("A-01", "التحليل الشامل", "A", "يقيس المقاس، الناس، الكاميرا، الخلفية، الإضاءة، الصوت، النبرة، المحتوى، الهوية ← analysis.json + analysis.jpg + brief_draft.md", "أول شي بكل فيديو، وعيده بعد التفريغ", "reel.py analyze <work>", tags="فحص تحليل مخرج نوع نبرة اضاءة خلفية صوت analyze")
add("A-02", "فحص التصوير السريع", "A", "الوجه، الكاميرا، الخلفية، السرعة، مرشّحات الرسم ← inspect.json", "بعد cut، قبل التخطيطات", "reel.py inspect <work>", tags="inspect فحص")
add("A-03", "سوّه زي هالريل", "A", "يقيس ريل مرجعي: إيقاع القطع، الحركة، مساحة الوجه، الألوان، العلو ← وصفة", "العميل عطاك ريل يعجبه", "reel.py ref <work> <ريل.mp4>", tags="مرجع reference قلّد ستايل")
add("A-04", "أرقام الخطة", "A", "الطول قبل/بعد، كم انشال، السرعة بعد القص", "وقت كتابة plan.md", "reel.py plan <work>", tags="plan خطة")
add("A-05", "الملخّص والخطة", "A", "قوالب brief.md و plan.md", "بعد التحليل وقبل التنفيذ — إلزامي", "director/templates/", tags="brief plan قالب")
add("A-06", "بحث بالمعنى عن لقطة", "A", "يلقى لقطة بالوصف داخل فيديوهات كثيرة («يد تضغط زر»)", "مونتاج من مقاطع كثيرة أو b-roll", "$STUDIO/references/find-shots.md", "Studio", "بحث لقطة broll")
# ── X القص والتنظيف
add("X-00", "⛔ القص النظيف المشدود (V5.1)", "X", "يطبّق مباشرة: سكتات قصيرة بين الجمل، «آآ/امم»، تكرار بالغلط، كلمة مقطوعة، تصحيح، همهمة ما انكتبت (تحقق صوتي)", "كل فيديو كلام — الافتراضي", "reel.py realign <work> ← cleancut <work> [--style tight|natural] ← regroup ← captions ← cut", tags="قص تأتأة تكرار تردد سكتات نظيف cleancut realign")
add("X-01", "خطة قص السكتات", "X", "يقيس السكتات ويقترح القص (على أهدى نقطة)", "init يسويها تلقائياً", "reel.py init / silence <work>", tags="سكتات صمت silence")
add("X-02", "التأتأة و«آآ»", "X", "يلقى أصوات التردد والكلمة المقطوعة ثم المعادة", "كل فيديو كلام", "reel.py fillers <work> [--apply 1,2]", tags="تأتأة آآ امم filler")
add("X-03", "الإعادات (أحسن محاولة)", "X", "يلقى الجمل اللي انقالت مرتين ويقترح حذف الأولى", "صوّر الجملة كذا مرة", "reel.py retakes <work>", tags="اعادة تكرار retake")
add("X-04", "حذف بطلب", "X", "يشيل فترة كاملة ويحدّث الكابشن", "ملاحظات المستخدم / حذف فكرة", "reel.py remove <work> من إلى", tags="حذف remove")
add("X-05", "حارس نهايات الكلمات", "X", "نهاية كل مقطع تنتظر نهاية الكلمة بالصوت (حتى الذيل)", "تلقائي داخل cut", "reel.json ← tailGuard (افتراضي true)", tags="نهاية كلمة ذيل")
add("X-06", "فحص اللحامات", "X", "يقارن كل نقطة قص بالأصل — كلمة مقطوعة؟", "قبل التسليم — إلزامي", "reel.py joins <work>", tags="joins لحام قطع")
add("X-07", "سماع فترة", "X", "يفرّغ فترة لحالها بتوقيت دقيق", "قبل أي قص تردد أو remove", "reel.py listen <work> من إلى", tags="listen سماع")
add("X-08", "تصحيحات محفوظة", "X", "أسماء وماركات التفريغ يغلط فيها ← تتصلّح بكل فيديو", "اسم يتكرر غلط", "reel.py correct <work> «غلط» «صح»", tags="تصحيح اسم ماركة")
add("X-09", "حذف جملة كاملة", "X", "يشيل جملة من السكربت", "جملة زايدة", "engine/10_script_edit.py <work> drop N", tags="جملة حذف")
add("X-10", "قفزات القص (Jump cut zoom)", "X", "كل مقطع بعد قص بزوم ثابت مختلف شوي — يخفي القطعة", "تلقائي (cutZoom)", "reel.json ← cutZoom", tags="jump cut قفزة")
add("X-12", "فحص الملابس (قشور، غير مكوية)", "X", "قشور/وبر تنشال، تجاعيد تنعّم — بنفس الإضاءة والبيانات", "كل فيديو — تلقائي بمسار الكلام", "تلقائي داخل cut (reel.json ← clothes) · Studio: reel.py clothes - <الفيديو>", tags="ملابس قشور وبر تجاعيد مكوي كوي clothes")
add("X-11", "الضحكة ووقفة النكتة", "X", "قاعدة: محتوى، ما تنقص", "كوميدي/عفوي", "references/cutting.md", tags="ضحك نكتة وقفة")
# ── U الصوت
add("U-01", "تنظيف تلقائي", "U", "ممتاز = ما ينلمس · جوال = بودكاست", "الافتراضي", "reel.json ← audio.clean: auto", tags="تنظيف صوت")
add("U-02", "صوت بودكاست", "U", "عزل + EQ دفا/وضوح + كمبرسر + تنعيم السين + ليمتر", "مايك جوال، ضوضاء", "audio.clean: podcast", tags="بودكاست عزل ضوضاء")
add("U-03", "تنظيف معتدل/خفيف", "U", "عزل ممزوج بالأصل", "صدى خفيف، مكيف", "audio.clean: medium | light", tags="صدى مكيف")
add("U-04", "بدون تنظيف", "U", "الصوت كما هو + توحيد العلو", "صوت استوديو", "audio.clean: off", tags="off")
add("U-05", "موسيقى أصلية", "U", "باد هادي + نبض خفيف، بلا حقوق", "⛔ بس لو طلب موسيقى بوضوح", "node engine/score/bed.mjs <work> --mood calm|warm|tech + reel.json ← music:true", tags="موسيقى خلفية music bed", avoid="ما طلبها")
add("U-06", "موسيقى من ملفه", "U", "bg-audio.mp3 تنخفض تحت الكلام", "⛔ بس بطلب واضح", "bg-audio.* + reel.json ← music:true", tags="موسيقى ملف")
add("U-07", "قبل/بعد الصوت", "U", "audio-before-after.m4a للمقارنة", "بعد cut لو نظّف", "تلقائي", tags="مقارنة")
# ── S المؤثرات الصوتية (مفاتيح)
for i, (k, n, w) in enumerate([("whoosh_up", "ووش صاعد", "دخول عنصر/نافذة"), ("whoosh_down", "ووش نازل", "خروج/تبديل"), ("soft", "ووش ناعم", "حركة هادية"),
                                ("thud", "ضربة ناعمة", "رقم يخبط/نتيجة"), ("sub", "ضربة سينمائية", "اللحظة الكبيرة بس"), ("pop", "بوب", "ظهور عنصر صغير"),
                                ("click", "كليك", "ضغطة مؤشر/زر"), ("tap", "نقرة", "لمسة خفيفة"), ("riser", "رايزر", "تشويق ينتهي على الكشف"),
                                ("counter", "تكّات عدّاد", "أرقام تعدّ"), ("type", "كيبورد", "كتابة/بحث"), ("shimmer", "جرس زجاجي", "لمعة/نجاح"), ("glitch", "قلتش", "خطأ/تقني")], 1):
    FMT = {"counter": "[[ث, مدة]]", "type": "[[ث, مدة]]", "riser": "[[ث النهاية, مدة]]", "soft": "[[ث, قوة ≤0.05]]"}
    add(f"S-{i:02d}", f"{n} ({k})", "S", f"صوت حقيقي مسجّل — {w}", w, f'sfx.json ← "{k}": ' + FMT.get(k, "[ث, ث…]"), tags=f"صوت مؤثر sfx {k} {n}")
add("S-20", "أي صوت من المكتبة بالاسم", "S", "103 صوت CC0: whoosh · transition · pop · click · ding · impact · riser · tick · typing · ui-blip · glitch · ambience", "تبي صوت معيّن", 'sfx.json ← "file": [[ث, "ding/…ogg", 0.1]] · القائمة engine/sfx/manifest.json', tags="مكتبة اصوات manifest")
add("S-21", "علو المؤثرات", "S", "مستوى كل المؤثرات (1.0 افتراضي)", "حسب تعليمات المستخدم", "reel.json ← sfxGain", tags="علو مستوى")
add("S-22", "ضربات على الإيقاع", "S", "مؤثرات بصرية تضرب مع نبضات الصوت/الموسيقى", "مونتاج على أغنية، ضربات فوق كلام", "$STUDIO/references/beat-fx.md", "Studio", "beat ايقاع نبض")
# ── C الكابشن والكتابة
add("C-01", "الكفر داخل الفيديو", "C", "عنوان أبيض بأول نص ثانية بعيد عن الوجه", "كل ريل", "reel.json ← cover — references/cover.md", tags="كفر غلاف عنوان")
add("C-02", "كابشن الهوية brand", "C", "سطر واحد Medium بخلفية من ألوان الفيديو أو حد أسود — بلا ظل", "الافتراضي والوحيد", "reel.json ← caption.style: brand", tags="كابشن ترجمة")
add("C-03", "كلمات hot", "C", "2–4 كلمات مفتاحية بلون مميز", "الجمل المهمة بس", "fixes.json ← hot", tags="كلمة ملونة hot")
add("C-04", "حركات الكلمة", "C", "حركة على الكلمة لحظة نطقها (بلا ما تنفك حروفها)", "كلمة تستاهل", "fixes.json ← fx — $STUDIO/references/word-fx.md", "Hoss/Studio", "حركة كلمة word fx")
add("C-05", "الكلام ورا الراس", "C", "كلمة ضخمة بالكشيدة تمرّ ورا راسه", "كلمة القلب، خلفية نظيفة", 'motion ← [s,e,"behind"] أو reel.json ← behind', tags="ورا الراس behind كشيدة")
add("C-06", "طبقات الهوك", "C", "الجملة بثلاث طبقات حول الشخص", "هوك قوي", "$STUDIO/references/cut-styles.md §7.5.1", "Studio", "طبقات هوك")
add("C-07", "SRT", "C", "ملف ترجمة", "يوتيوب/منصات", "$STUDIO/scripts/09_srt.py", "Studio", "srt ترجمة")
# ── Z الكاميرا والزوم
for i, (n, w) in enumerate([("زوم إن مباشر (قفزة)", "بداية فكرة — كأنها لقطة ثانية"), ("زوم آوت مباشر", "رجوع مع فكرة جديدة"), ("تصاعدي سريع", "الكلمة الأهم (رقم، مفاجأة)"),
                            ("تصاعدي بطيء", "جملة تبني/تشويق"), ("زوم آوت بطيء", "تهدئة أو ختام"), ("punch-in على ردة فعل", "كوميدي/مفاجأة")], 1):
    add(f"Z-{i:02d}", n, "Z", n, w, "zoom.json — references/zoom.md (zoomplan يطلّع مسودة)", tags="زوم كاميرا zoom")
add("Z-07", "زوم سريع بموشن بلور", "Z", "زوم حاد ينسحب بالبلور", "لحظة قوية", 'reel.json ← motionBlur.extra: [[s,e]]', tags="بلور زوم سريع")
add("Z-08", "كاميرا داخل المشهد", "Z", "تقرّب وتتحرك لنقطة بنابض", "تركيز داخل رسم مزحوم", "MK.camera(t,{cx,cy,keys})", tags="كاميرا camera")
# ── L التخطيطات
for i, (k, n, w, a) in enumerate([("—", "الوجه بس", "رأي، إحساس، قصة — الافتراضي", ""), ("card", "كرت: الرسم فوق والشخص تحت", "شرح والوجه لازم يبقى", "رسم كبير"),
                                  ("headout", "راسه طالع من الكرت", "شرح أطول، أول نافذة", "كاميرا تتحرك"), ("cutout", "مقصوص قدّام الرسم", "رقم إثبات، قائمة، صورة يتكلم عنها", "الخلفية جزء من المعنى"),
                                  ("full", "الرسم ياخذ الشاشة", "أعقد آلية — مرة أو مرتين", "جملة عاطفية"), ("lower", "كرت صغير تحت", "الرسم هو الأساس", "التعبير مهم"),
                                  ("behind", "كلمة ورا الراس", "كلمة القلب", "خلفية مزحومة"), ("split", "شاشة مقسومة", "تسجيل شاشة + وجه", "")], 1):
    add(f"L-{i:02d}", n, "L", n, w, (f'reel.json ← motion: [[s,e,"{k}"]]' if k not in ("—", "split") else ("بلا نافذة" if k == "—" else "reel.py split <work> — references/split-screen.md")), tags=f"تخطيط layout {k}", avoid=a)
add("L-10", "حجم الشخص بـcutout", "L", "طول الشخص المقصوص (900 افتراضي)", "تصوير قريب — كبّره 1000–1100", "theme.json ← cutoutH", tags="cutout حجم الشخص")
add("L-09", "مساحة الرسم لأي تخطيط", "L", "AREA_(t) · stage_(t,s,e,fn) · box:'area' بـHTML", "غير card", "director/layouts.md", tags="area stage")
# ── M قطع الموشن Canvas
MKS = [("morph", "شكل واحد يتحوّل", "خطوة تولّد خطوة — مشهد بلقطة وحدة"), ("proof", "رقم الإثبات", "توفير/ربح/تكلفة — بنود تغيّر الرقم"), ("stack", "هوك مكدّس", "جمل قصيرة متوازية"),
       ("title", "عنوان بالبلور/الحبر", "كل عنوان"), ("slot", "كلمة تتدحرج", "مقارنة مدد/أسعار"), ("donut", "دائرة نسبة", "نسبة مئوية"), ("odometer", "عدّاد بعجلات", "رقم كبير يعدّ"),
       ("statCard", "بطاقة رقم", "رقم مع وصف"), ("statGrid", "شبكة أرقام", "2–4 أرقام"), ("compareBars", "أعمدة مقارنة", "قبل/بعد، خيارين"), ("lineChart", "خط بياني", "نمو/اتجاه"),
       ("timeline", "خط زمني", "مراحل/تاريخ"), ("iconArray", "صف أيقونات", "عدد من كل/نسبة بصرية"), ("kinetic", "كتابة حركية", "جملة قوية"), ("commentBox", "صندوق تعليق", "تعليق/سؤال جمهور"),
       ("stamp", "ختم", "حكم/نتيجة"), ("burst", "انفجار خطوط", "لحظة إثارة"), ("techFrame", "إطار تقني", "شاشة/أداة"), ("cursor", "مؤشر يضغط", "أداة/تطبيق"),
       ("marker", "قلم تظليل", "كلمة بجملة"), ("icon", "أيقونة خطية", "مع أي عنصر"), ("camera", "كاميرا", "تركيز"), ("shake", "رجّة", "ضربة")]
for i, (k, n, w) in enumerate(MKS, 1): add(f"M-{i:02d}", f"{n} (MK.{k})", "M", n, w, f"MK.{k}(t,{{…}}) — references/motion-pro.md · motion.md", tags=f"موشن mk {k} {n}")
for i, (k, n) in enumerate([("counter", "عدّاد"), ("bar", "عمود"), ("card", "كرت"), ("pill", "حبّة"), ("badge", "شارة"), ("arrow", "سهم"), ("line", "خط"), ("text", "نص"), ("icon", "أيقونة"), ("stagger", "تتابع")], 1):
    add(f"M-B{i:02d}", f"{n} (B.{k})", "M", f"قطعة بناء {n}", "تركيب مشهد خاص", f"B.{k}(…) — engine/blocks.js", tags=f"blocks {k} {n}")
add("M-90", "نوابض فيزيائية", "M", "MK.spr / MK.track / MK.ctrack — حركة تستقر بنعومة بلا ارتداد", "كل حركة", "references/motion-pro.md §2", tags="نابض spring")
add("M-91", "موشن بلور", "M", "لقطات فرعية على غالق 180°", "تلقائي بنوافذ الموشن", "reel.json ← motionBlur", tags="blur بلور")
# ── H HTML
add("H-01", "مشهد HTML + GSAP", "H", "مشهد غني بالنص العربي، SVG يرتسم، تسلسل معقّد", "Canvas ما يكفي", "html/_scene.template.html + reel.json ← html — references/engines.md", tags="html gsap")
add("H-02", "مكتبة HyperFrames (434)", "H", "رسوم بيانية، عدّادات، كتابة حركية، lower thirds، إشعارات، محادثات، خرائط، 3D", "قبل ما تبني من الصفر", "engine/html/registry/INDEX.md — find - <كلمة>", tags="hyperframes بلوك مكتبة")
add("H-03", "لوتي", "H", "أنيميشن Lottie", "أيقونة/شخصية متحركة", "HL.add(lottie.loadAnimation(…))", tags="lottie")
add("H-00", "⛔ توقيت الكلمة WT()", "H", "وقت بداية الكلمة بالنص من التفريغ الدقيق — ما يتأثر بإعادة التقسيم", "كل دخول عنصر موشن", "WT('الكلمة', بعد_ث, رقم_التكرار)", tags="توقيت تزامن timing sync WT")
add("H-04", "عدّاد حاد تحت البلور", "H", "countAt + onFrame", "أي رقم يعدّ بـHTML", "references/engines.md", tags="عداد count")
for i, (q, n) in enumerate([("chart", "رسوم بيانية"), ("count", "عدّادات"), ("lower third", "شريط اسم أسفل"), ("notification", "إشعارات"), ("chat", "محادثات"), ("map", "خرائط"), ("kinetic", "كتابة حركية"), ("transition", "انتقالات"), ("caption", "كابشن"), ("logo", "شعار")], 5):
    add(f"H-{i:02d}", f"بلوكات: {n}", "H", f"ابحث بالمكتبة عن {q}", f"تحتاج {n}", f"python3 catalog/find.py {q}", tags=f"hyperframes {q} {n}")
# ── T الانتقالات
for i, (k, n, w) in enumerate([("morph", "الحاوية تتمدد", "خطوة تولّد خطوة"), ("iris", "فتحة من الضغطة", "زر ← صفحة"), ("flood", "الأرضية تتلوّن", "قلب الفكرة/النتيجة"),
                                ("whip", "دخول مسحوب", "بنود متوازية"), ("withVis", "تبديل بالبلور", "محتوى بنفس المسرح"), ("—", "تلاشي الفيديو بمكانه", "دخول/خروج full (تلقائي)"),
                                ("—", "الغرفة تتلاشى ورا الشخص", "دخول cutout (تلقائي)")], 1):
    add(f"T-{i:02d}", n, "T", n, w, (f"MK.{k}(…)" if k != "—" else "تلقائي"), tags=f"انتقال transition {k}")
add("T-08", "انتقالات HyperFrames", "T", "zoom-through، whip-pan، iris، light sweep…", "انتقال خاص", "find - transition", tags="انتقال hyperframes")
# ── F الوجه
for i, (k, n, w) in enumerate([("lockOn", "إطار يقفل على الوجه", "«ركّز هنا»"), ("nameTag", "بطاقة اسم", "تعريف ضيف/متحدث"), ("bottomFade", "تغميق أسفل الكادر", "كابشن على خلفية مزحومة"),
                                ("besideFace", "نقطة جنب الوجه", "كرت رقم صغير جنبه")], 1):
    add(f"F-{i:02d}", n, "F", n, w, f"MK.{k}(t,{{…}}) — يحتاج FACE_ (13_matte.py)", tags=f"وجه face {k}")
add("F-05", "قص الشخص + تتبع الوجه", "F", "RobustVideoMatting + YuNet", "تلقائي مع headout/cutout/behind", "engine/13_matte.py (config يشغّله)", tags="قص matte")
# ── B الأساليب الخاصة (Studio)
for i, (r, n, w) in enumerate([("collage", "كولاج: الشاشة ورقة وهو قصاصة", "محتوى قصصي/مرح"), ("backdrop", "خلفية بديلة", "خلفية التصوير سيئة"), ("gen-scenes", "مشاهد مولّدة خلف الرسم", "جملة ما ينرسم لها"),
                               ("talking-avatar", "أفاتار يتكلم بمكان", "«تخيلني بالمكتب»"), ("explainer-and-pace", "الشخص يختفي والشاشة إنفوقرافيك", "شرح كامل"), ("screen-recording", "تسجيل شاشة بنسبته", "شرح تطبيق"),
                               ("one-take", "ونشوت بلا قص", "إعلان تطبيق/خطوات"), ("web-app-explainer", "شرح موقع/تطبيق بلقطات حقيقية", "ديمو")], 1):
    add(f"B-{i:02d}", n, "B", n, w, f"$STUDIO/references/{r}.md", "Studio", f"studio {r}")
# ── V الكفر
add("V-01", "كفر الريل", "V", "أول فريم، المهم بمربع 1:1", "كل ريل", "playbooks/thumbnail.md (28_cover.py)", "Studio", "كفر غلاف cover")
add("V-02", "ثمبنيل يوتيوب", "V", "3 أفكار 16:9", "يوتيوب", "playbooks/thumbnail.md (33_thumb.py)", "Studio", "ثمبنيل thumbnail")
add("V-03", "معاينة بحجم الجوال", "V", "يبين الكفر بحجمه الحقيقي", "قبل التسليم", "$STUDIO/scripts/34_phone_preview.py", "Studio", "معاينة جوال")
# ── R المسارات
for i, (s_, n, w) in enumerate([("konhub-editor-ai", "كلام للكاميرا", "شخص يتكلم — أي مقاس ← ريل"), ("playbooks/podcast.md", "بودكاست ومقابلات", "قصقصة حلقة، كاميرتين، حلقة 16:9"),
                                 ("playbooks/montage.md", "مونتاج على الإيقاع", "مقاطع بلا كلام"), ("playbooks/motion-film.md", "فيلم/إعلان موشن", "بلا تصوير، ديمو تطبيق"),
                                 ("playbooks/thumbnail.md", "كفر وثمبنيل", "صور"), ("playbooks/product-review.md", "مراجعة منتج", "تعليق صوتي فوق لقطات المنتج"), ("playbooks/talking-head.md", "كاب كت", "يبي يعدّل بيده (capcut.md)"),
                                 ("split", "شاشة مقسومة", "تسجيل شاشة + وجه")], 1):
    add(f"R-{i:02d}", n, "R", n, w, s_, tags=f"مسار route {s_}")
# ── E التصدير والفحص
add("E-01", "معاينة لقطات", "E", "sheet.jpg من لحظات تختارها", "بعد كل مرحلة", "reel.py preview <work> t1 t2 …", tags="preview معاينة")
add("E-02", "فحص المساحات الآمنة", "E", "يعدّ البكسلات بالمناطق المحظورة", "قبل التسليم — إلزامي", "reel.py check <work>", tags="check آمنة safe")
add("E-03", "الرندر", "E", "يرسم ويفحص ويجمّع (HDR محفوظ)", "آخر خطوة", "reel.py render <work> --force", tags="render")
add("E-04", "نسخة 4:5 / 1:1", "E", "قص من الريل للفيد", "فيد انستقرام/لينكدإن", "reel.py export <work> 4:5|1:1", tags="مقاس 4:5 مربع feed")
add("E-05", "حلقة 16:9 كاملة", "E", "يوتيوب بالعرض", "مصدر عرضي", "playbooks/podcast.md", "Studio", "16:9 يوتيوب عرض")
add("E-07", "مشروع كاب كت", "E", "تكمّل بالجوال", "تعديل يدوي", "playbooks/talking-head.md (40_capcut.py · capcut.md)", "Studio", "capcut")
add("E-09", "بيانات الأصل (آيفون/HDR)", "E", "HDR + رسائل أبل SEI + Dolby Vision + amve ترجع للناتج — بدونها يطلع أسطع بالجوال", "كل ناتج من فيديو آيفون/HDR — إلزامي", "تلقائي بـrender و export · Studio: reel.py finish - <الناتج> --src <الأصل> [--from --to]", tags="hdr dolby vision ايفون اضاءة سطوع بيانات metadata sei amve")
add("E-08", "ورقة لقطات/سكوبات", "E", "فحص بصري للألوان والإضاءة", "شك بالإضاءة", "$STUDIO/scripts/25_scopes.py", "Studio", "scopes")
# ── I الهوية
add("I-04", "تدخّل بالإضاءة والألوان (حاجة ماسة)", "I", "رفع وجه غامق، ظلال ضد إضاءة خلفية، تحييد صبغة، إزالة ضباب، حماية هايلايت — محافظ وبنفس البيانات", "بس لحاجة ماسة: وجه غامق، إضاءة خلفية، صبغة واضحة، باهت — مو للتجميل", "reel.py grade <work> (يقترح + grade.jpg) ← --set suggest ← cut · Studio: grade - <الفيديو> --set suggest", tags="اضاءة الوان تصحيح غامق صبغة باهت ضباب grade color", avoid="الصورة كويسة أو جوّها مقصود")
add("I-01", "ألوان من الفيديو", "I", "palette.jpg: خيارات فوق لقطات حقيقية", "ما فيه هوية للعميل", "reel.py palette <work> [--pick N]", tags="الوان palette")
add("I-02", "ألوان/خط العميل", "I", "هوية جاهزة", "عطاك هوية", "reel.json ← colors · theme.json ← font — director/identity.md", tags="هوية براند brand")
add("I-03", "هوية الفيديو الافتراضية", "I", "Cairo + ألوان الفيديو (palette) أو ألوان العميل", "الافتراضي", "الـGuideline", tags="هوية افتراضي")
# ── P وصفات
import glob
for f in sorted(glob.glob(os.path.join(D, "recipes", "**", "*.md"), recursive=True)):
    rel = os.path.relpath(f, D); nm = os.path.basename(f)[:-3]; src = rel.split(os.sep)[1] if rel.count(os.sep) >= 2 else nm
    add(f"P-{len([e for e in E if e['cat']=='P'])+1:02d}", nm.replace("-", " "), "P", f"وصفة أسلوب من {src}", "إلهام لنهج/أسلوب — خذ الفكرة ونفّذها بأدوات Hoss بهوية العميل", rel, "إلهام", f"وصفة recipe style {nm} {src}")

json.dump({"categories": [{"id": c, "name": n, "desc": d} for c, n, d in CATS], "items": E}, open(os.path.join(D, "catalog.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
md = ["# كتالوج Hoss — كل الأدوات والمؤثرات والأصوات", "", f"{len(E)} أداة بـ{len(CATS)} فئة. **بحث:** `python3 catalog/find.py <كلمة>` (أو `reel.py find - <كلمة>`) — يدوّر هني وبمكتبة HyperFrames (434) والأصوات (103).",
      "استخدم **الرقم** (مثل `L-04`) بخطة `plan.md`. المحرّك: **Hoss** = هذا السكل · **Studio** = `$STUDIO` (المسارات الثانية) · **إلهام** = وصفة من سكل ثاني.", "",
      "| الفئة | | |", "|---|---|---|"] + [f"| **{c}** | [{n}](#{c.lower()}) | {d} |" for c, n, d in CATS] + [""]
for c, n, d in CATS:
    md += [f"## {c} · {n}", f"_{d}_", "", "| # | الأداة | متى (المعنى) | كيف | محرّك |", "|---|---|---|---|---|"]
    for e in [e for e in E if e["cat"] == c]:
        when = e["when"] + (f" · ⛔ {e['avoid']}" if e["avoid"] else "")
        md.append(f"| `{e['id']}` | {e['name']} | {when} | `{e['how']}` | {e['engine']} |")
    md.append("")
open(os.path.join(D, "CATALOG.md"), "w", encoding="utf-8").write("\n".join(md))
print(f"✅ {len(E)} أداة")
