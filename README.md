# Konhub Editor AI

مخرج ومونتير فيديو بالذكاء الاصطناعي، عربي أولاً، لكل أنواع الفيديو — يشتغل كبلاقن لـ Claude (Claude Code و Claude app).
An Arabic-first AI video director and editor for every kind of video, packaged as a Claude plugin.

## التثبيت · Install

```
/plugin marketplace add hossnoor/konhub-editor-ai
/plugin install konhub-editor-ai@konhub
/plugin install konhub-editor-ai-guideline@konhub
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
| **الخطوط** | 41 خط عربي مفتوح (OFL) — الافتراضي KonhubBase (Cairo) |
| **المراجع الداخلي** | وكيل مستقل يراجع الفيديو النهائي (التوقيت، المناطق الآمنة، الشدة، الجمال) ويصلّح قبل التسليم |

## الـGuideline (لكل مستخدم)

الأداة ما فيها ذوق مفروض. ذوقك وهويتك وقواعدك ومراجعك تكون في بلاقن صغيرة اسمها **konhub-editor-ai-guideline**:

- **أول مرة:** يسألك 3–4 أسئلة (الهوية، الخط، الكابشن، مستوى المونتاج) ويبني نسختك. تثبّتها وتحل محل النسخة الفاضية.
- **كل مرة:** المخرج يقراها قبل أي قرار، وقيمها التقنية (الخط، ستايل الكابشن، علو المؤثرات، الألوان) تتطبّق تلقائياً.
- **تتحدّث:** أي تصحيح منك ينحفظ فيها، وتقدر تضيف فيديوهات مرجعية لأي نوع (ريلز، بودكاست، مونتاج، موشن، يوتيوب، إعلان).

ترتيب القرار: **طلبك الحالي ← الـGuideline ← تعليمات المسار نفسه ← قرار المخرج من التحليل.**

## الاستخدام

Send a video and say what you want, for example «منتج هذا الفيديو», «طلّع ريلات من الحلقة», «سو فيلم موشن من هالنص» or «سو كفر». It analyses the video, plans the edit, executes it, reviews the result and delivers the file. You don't review plans along the way.

## خط ثمانية

رخصة خط ثمانية تسمح بالاستخدام التجاري لكنها تمنع إعادة نشر ملفات الخط، فهو مو داخل المستودع. لو تبيه: نزّله من [thmanyah.com](https://thmanyah.com)، ثبّته، وشغّل `setup.sh`، وهو ينسخه للمكتبة. بعدها اختره من الـGuideline (`font: Thmanyah`).

## الرخص · Licenses

The core is MIT. The integrated engines and assets keep their own licences (MIT, CC0 and SIL OFL), with every source credited in [`plugins/konhub-editor-ai/THIRD_PARTY.md`](plugins/konhub-editor-ai/THIRD_PARTY.md). The model used for precise alignment carries a non-commercial licence, so check it before commercial use.
