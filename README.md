# Konhub Editor AI

مخرج ومونتير فيديو بالذكاء الاصطناعي، عربي أولاً، لكل أنواع الفيديو — يشتغل كبلاقن لـ Claude (Claude Code و Claude app).
An Arabic-first AI video director and editor for every kind of video, packaged as a Claude plugin.

🌐 **الموقع:** https://hossnoor.github.io/konhub-editor-ai/ — نبذة، الأساليب، والكتالوج الكامل (حركات، قوالب، مؤثرات، كابشن، أصوات، خطوط).
💬 **ملاحظات:** [مشكلة](https://github.com/hossnoor/konhub-editor-ai/issues/new?template=bug.yml) · [اقتراح](https://github.com/hossnoor/konhub-editor-ai/issues/new?template=idea.yml) · [طلب أسلوب](https://github.com/hossnoor/konhub-editor-ai/issues/new?template=style.yml)

## التثبيت · Install

```
/plugin marketplace add hossnoor/konhub-editor-ai
/plugin install konhub-editor-ai@konhub
```

Then run the setup once. It installs ffmpeg, the Whisper model, the Remotion and HyperFrames engines, the matting model and the optional extras:

```
bash plugins/konhub-editor-ai/skills/konhub-editor-ai/scripts/setup.sh
```

Requirements: macOS or Linux, Python 3.10+, Node 22+, and about 6 GB of disk for the models and engines.

## إيش يسوي

| | |
|---|---|
| **التحليل والإخراج** | تحليل شامل للفيديو (النوع، النبرة، الشخص، الإضاءة، الصوت، المقاس) ← ملخّص وخطة ← يختار المسار وشدة المونتاج من النبرة |
| **القص النظيف** | السكتات القصيرة، التردد، التكرار بالغلط، التأتأة، التصحيح — مع فحص إن ما تنقطع كلمة |
| **التوقيت** | محاذاة صوتية دقيقة لكل كلمة (MMS forced alignment + ضبط بالطاقة) — الكابشن والموشن على الكلمة بالضبط |
| **الكابشن العربي** | 11 ستايل (card · brand · karaoke · pop · outline · glow · pill · marker · bar · underline · big · type) |
| **الموشن** | محرّك Hoss (Canvas + HTML/GSAP) · Pro (Remotion + Three.js، 22 مؤثر) · 36 مؤثر · شريط المتحدث + مسرح موشن · 11 أسلوب Novitckii · 18 وصفة ghost-editor · 444 قطعة HyperFrames |
| **المسارات** | كلام للكاميرا · بودكاست ومقابلات · مونتاج على الإيقاع · فيلم موشن بلا تصوير · كفر وثمبنيل · تصدير دافنشي وكاب كت |
| **الصوت** | تنظيف تلقائي حسب المايك · 136 مؤثر صوتي CC0 مربوطة بالمعنى (مو عشوائية) |
| **الصورة** | يحفظ HDR وبيانات الآيفون (Dolby Vision · Apple SEI · amve) · تنظيف الملابس · تصحيح لون عند الحاجة |
| **العربي أولاً** | اللغة الافتراضية عربي بكل المحركات، النص يمين لليسار، والخط الافتراضي **Cairo** · 40 خط عربي مفتوح (OFL) |
| **المراجع الداخلي** | وكيل مستقل يراجع الفيديو النهائي (التوقيت، المناطق الآمنة، الشدة، الجمال) ويصلّح قبل التسليم |

## كل سكل بطريقة صاحبها

الأداة تجمع سكيلز مونتاج مفتوحة المصدر. كل سكل تشتغل **بطريقة صاحبها الأصلية**: خطواتها، أدواتها، أسلوبها، وبرومبتاتها. المتغيّر بس ثلاث أشياء: العربي افتراضي (RTL وخط Cairo)، إصلاحات الأعطال، وتعليماتك الخاصة.
الخريطة الكاملة: [`director/SOURCES.md`](plugins/konhub-editor-ai/skills/konhub-editor-ai/director/SOURCES.md).
- majed-video 6.11 (video-ad-editor · podcast · montage · motion · thumbnail · review — 109 حركة موشن و19 ستايل)
- facecammaxxing
- Dryxio effects
- kevs split-animated
- open-edits
- Novitckii (11 أسلوب)
- ghost-editor
- griffin · jacob · naive · malenaaza

## الـGuideline — تعليماتك الخاصة (مو بجيت هب)

الأداة ما فيها ذوق مفروض. **ذوقك وهويتك وقواعدك** تنحفظ في بلاقن صغيرة خاصة فيك اسمها `konhub-editor-ai-guideline`، وتعيش داخل Claude حقك بس. ما تحتاج أي صلاحية على المستودع.

- **أول مرة** (أو بأي وقت تقول «احفظ تعليماتي»): يسألك 3–4 أسئلة، يرتّب كل شي، ويعطيك ملف البلاقن.
  - تطبيق Claude: اضغط الملف واحفظه.
  - Claude Code: أمرين يطبعهم لك.
- **التحديث:** كل ما تصحّح شي أو تقول «دايماً سوّ كذا» ينحفظ. يعطيك نسخة جديدة تحفظها فوق القديمة (وفي Claude Code تتحدّث لحالها).
- **المراجع:** أرسل فيديوهات تعجبك (ريلز، بودكاست، مونتاج، موشن، يوتيوب، إعلان) وتنحفظ كأهداف قياس.

ترتيب القرار: **طلبك الحالي ← الـGuideline حقك ← تعليمات المسار نفسه ← قرار المخرج من التحليل.**

## الاستخدام

Send a video and say what you want, for example «منتج هذا الفيديو», «طلّع ريلات من الحلقة», «سو فيلم موشن من هالنص» or «سو كفر». It analyses the video, plans the edit, executes it, reviews the result and delivers the file. You don't review plans along the way.

## خط ثمانية

رخصة خط ثمانية تسمح بالاستخدام التجاري لكنها تمنع إعادة نشر ملفات الخط، فهو مو داخل المستودع. لو تبيه: نزّله من [thmanyah.com](https://thmanyah.com)، ثبّته، وشغّل `setup.sh`، وهو ينسخه للمكتبة. بعدها اختره من الـGuideline (`font: Thmanyah`).

## الرخص · Licenses

The core is MIT. The integrated engines and assets keep their own licences (MIT, CC0 and SIL OFL), with every source credited in [`plugins/konhub-editor-ai/THIRD_PARTY.md`](plugins/konhub-editor-ai/THIRD_PARTY.md). The model used for precise alignment carries a non-commercial licence, so check it before commercial use.
