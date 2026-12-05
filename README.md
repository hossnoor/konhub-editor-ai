# Konhub Editor AI

مخرج ومونتير فيديو بالذكاء الاصطناعي، عربي أولاً، لكل أنواع الفيديو — يشتغل كبلاقن لـ Claude (Claude Code و Claude app).
An Arabic-first AI video director and editor for every kind of video, packaged as a Claude plugin.

🌐 **الموقع:** https://hossnoor.github.io/konhub-editor-ai/ — نبذة، الأساليب، والكتالوج الكامل (حركات، قوالب، مؤثرات، كابشن، أصوات، خطوط).
💬 **ملاحظات:** [مشكلة](https://github.com/hossnoor/konhub-editor-ai/issues/new?template=bug.yml) · [اقتراح](https://github.com/hossnoor/konhub-editor-ai/issues/new?template=idea.yml) · [طلب أسلوب](https://github.com/hossnoor/konhub-editor-ai/issues/new?template=style.yml)

## التثبيت

**[دليل التثبيت الكامل خطوة بخطوة](INSTALL.md)**: تطبيق Claude، و Claude Code، و ChatGPT/Codex (تجريبي).

الأسهل: في تطبيق Claude افتح

**Customize**

ثم

**Plugins**

ثم

**Add marketplace**

والصق:

```
hossnoor/konhub-editor-ai
```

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

## مخ واحد

Konhub Editor مهارة وحدة، كأنه مونتير واحد درس أقوى سكيلز المونتاج المفتوحة وجمعها كلها في خبرته. ما تختار «سكل»: تطلب اللي تبيه، وهو يختار الأدوات المناسبة لكل لحظة من أي مكان ويمزجها بمنطق واحد.
صندوق الأدوات حسب القدرة (قص، توقيت، كابشن، حركات، كروت، كاميرا، انتقالات، مؤثرات حول المتحدث، قوالب، صوت، لون، تسليم) مع قواعد الصنعة: [`director/TOOLBOX.md`](plugins/konhub-editor-ai/skills/konhub-editor/director/TOOLBOX.md).
وأدلة التنفيذ لكل نوع فيديو: [`playbooks/`](plugins/konhub-editor-ai/skills/konhub-editor/playbooks).

تعلّم من (مع حفظ رخصهم، التفاصيل في THIRD_PARTY): majed-video لعبدالمجيد الزعابي · facecammaxxing · Dryxio effects · kevs وopen-edits · claude-editing-skills · ghost-editor · HyperFrames · griffin · jacob · naive · malenaaza.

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
