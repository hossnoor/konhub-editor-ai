---
name: hoss-thumbnail
description: "Konhub Editor AI · كفر الريل (أول فريم، كل المهم بمربع 1:1) وثمبنيل يوتيوب 16:9 بثلاث أفكار تنقرا بالجوال. Use when user says سو كفر، غلاف، ثمبنيل، صورة مصغرة، thumbnail، الكفر ما يبين، or after any finished video."
---

# الكفر والثمبنيل — اللي ينقرا بالجوال

## 🎬 جزء من Konhub Editor AI — اقرأ قبل أي شي
1. **المخرج أولاً:** التحليل الشامل والخطة يصيرون بسكل **konhub-editor-ai** (`${CLAUDE_SKILL_DIR}/../konhub-editor-ai/director/DIRECTOR.md`) — `brief.md` و`plan.md` لازم يكونون جاهزين قبل ما تنفّذ هالمسار. هالسكل **ينفّذ** القرار، ما يقرّره.
2. **المحرّك المشترك (Studio)** — من majed-video لماجد الزعابي (MIT): `STUDIO=${CLAUDE_SKILL_DIR}/../../studio`.
   وين ما يقول دليله `${CLAUDE_SKILL_DIR}` أو `scripts/` أو `references/` أو `motion/` ← استخدم `$STUDIO/...`. الدليل الكامل: `$STUDIO/ENGINE-GUIDE.md`.
   من `$STUDIO/references/start.md` نفّذ **الخطوة 0 (الأدوات)**، وصفحة التعارف بس لو ما فيه Guideline — لو طبع «فيه إصدار أحدث» تجاهله (يخص majed-video الأصلي).
3. **الذوق والهوية — Guideline أولاً:** `python3 ${CLAUDE_SKILL_DIR}/../konhub-editor-ai/scripts/guideline.py show` — لو عند المستخدم Guideline (بلاقن `konhub-editor-ai-guideline`) فهو يغلب، وبعده **تعليمات هالمسار ودليل المحرّك كما هي** (`$STUDIO/ENGINE-GUIDE.md` + المراجع). ما فيه Guideline؟ اتبع صفحة التعارف بالمحرّك (`$STUDIO/references/start.md`) واحفظ الأجوبة بـ`guideline.py init`.
   أدوات متاحة (مو إلزامية إلا لو الـGuideline قال): `reel.py palette` (ألوان من الفيديو) · `reel.py clothes` (تنظيف الملابس) · `reel.py finish` (إرجاع بيانات HDR/Dolby Vision للآيفون) · `director/formats.md` (المساحات الآمنة لكل منصة).
   - بلا مبالغة: كل قطعة/مؤثر/حركة لها معنى (اختبار المبالغة بـ`DIRECTOR.md`).
4. **أدوات Hoss متاحة هني بعد:** الكتالوج (`${CLAUDE_SKILL_DIR}/../konhub-editor-ai/catalog/CATALOG.md` · بحث: `python3 ${CLAUDE_SKILL_DIR}/../konhub-editor-ai/scripts/reel.py find - <كلمة>`) — أصوات حقيقية، مكتبة HyperFrames، قطع MK، موسيقى أصلية.



**اقرأ أول شي:** `$STUDIO/references/thumbnails.md` — الأحجام الدنيا ومصادرها. الشبكة تصغّر الكفر لـ12٪، فاللي تحت الحد ما ينقرا.

## قبل ما تبدأ — سؤال واحد
**«آخذ صورتك من الفيديو، ولا عندك صور تعطيني؟»**
- **من الفيديو:** السكربت يختار أوضح فريم ووجهك كبير فيه، ويقصّك على خلفية كريمية (`--cut` للكفر · `--video` للثمبنيل — يحتاج ماك).
- **صورك:** صورة مقصوصة بخلفية شفافة (`--photo`) — الأحسن للثمبنيل: انفعال واضح (ابتسامة كبيرة، دهشة).
- لو ما رد: من الفيديو.

**التصميم من موضوع الفيديو كل مرة — مو قالب:** العنوان من كلامه، والشعارات/العناصر من اللي يتكلم عنه (أداة، شركة، رقم). الهيكل ثابت والمحتوى يتغيّر.
**الخلفية كريمية مثل كلود** (`#F0EEE6`، أو `bg` الثيم لو فاتح) — `--bg` يغيّرها، و`--bg video` ياخذ لون خلفية الفيديو.

## كفر الريل (9:16) — ويصير أول فريم بالفيديو

```bash
python3 $STUDIO/scripts/28_cover.py <work> "سطر|*كلمة مميزة*" [--photo me.png | --cut] [--x قديم.png --ok جديد.png] [--first ad-master.mp4]
python3 $STUDIO/scripts/34_phone_preview.py <work>/cover.jpg
```

- كل المهم داخل مربع 1:1 بالنص — وهمي، بلا إطار.
- العنوان 5 كلمات بالكثير، سطرين، ≈9 أحرف بالسطر (السكربت ينبّهك).
- ✕ و✓ **مو قاعدة** — بس لو الفيديو «من كذا لكذا». الشعارات صف فوق الراس داخل المربع، والكلام تحت على الصدر.
- `--first` يركّب الكفر أول فريم ← `<الاسم>-cover.mp4`.
- اعرض `cover_phone.jpg` (بحجمه الحقيقي بالجوال) — لو ما قريته فيها، ما ينقرا.

## ثمبنيل يوتيوب (16:9) — ثلاث أفكار

```bash
python3 $STUDIO/scripts/33_thumb.py <work> "سطر|*كلمة مميزة*" [--photo me.png | --video src.mov] [--logo شي.png] [--x قديم.png --ok جديد.png]
python3 $STUDIO/scripts/34_phone_preview.py <work>/thumb_A_1280.jpg --youtube
```

- يطلّع 3840×2160 (الموصى) + 1280×720 (للجوال، أقل من 2 ميقا) لكل فكرة، وورقة `thumbs_sheet.jpg` — اعرضها وخلّه يختار.
- الوجه كبير بانفعال واضح · تحت يمين فاضي (مدة الفيديو) · 3-5 كلمات.

## ⛔ أسلوبك

- العنوان من محتوى الفيديو نفسه — هوك مختصر، لا تخترع كلام ما قاله.
- ولا كلمة على الوجه. الخط من الـGuideline أو هوية العميل (`brief.md`)، وإلا خط المحرّك الافتراضي.
- اعرض الصورة قبل أي رفع أو نشر — لا نشر ولا جدولة.
