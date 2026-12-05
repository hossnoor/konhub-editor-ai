# الشكل الموحّد (Konhub Look)

كل المحركات والمكتبات تطلع بشكل واحد: نفس الألوان بالأدوار، نفس الخط (Cairo)، نفس الكروت والشارات، ونفس طريقة الحركة.
المصدر الوحيد: `konhub-look.json`.

## الألوان بالأدوار
| الدور | المعنى |
|---|---|
| `bg` | خلفية المشهد |
| `surface` | الكروت واللوحات |
| `ink` | النص الأساسي |
| `mut` | النص الثانوي والخطوط |
| `acc` | اللون الأساسي (التمييز، الأزرار، العمود المهم) |
| `acc2` | اللون الثاني (التدرجات، الشارات، الخطوط البيانية) |
| `onAcc` | النص فوق اللون الأساسي |
| `glow` | التوهج الناعم بالخلفية |

خمس لوحات جاهزة: ليل (`night`، الافتراضي) · رمل (`dune`) · ليمون (`lime`) · بحر (`ocean`) · ورد (`blush`).
تعليمات المستخدم الخاصة (Guideline) أو ألوان الفيديو تقدر تغيّر الألوان، والشكل يبقى نفسه.

## كيف كل محرك ياخذه
- **الحركات (109):** `studio/motion/engine.js` ياخذ مفاتيح الألوان من `project.palette` ويكمّل الناقص (`acc2 · surface · glow · text`).
  أدوات مشتركة داخل `moves.js`: `FX.K.stage` (الخلفية) · `FX.K.card` (كرت زجاجي) · `FX.K.chip` (شارة متدرجة).
- **القطع الجاهزة (434):** `engine/html/konhub-bridge.js` ينحقن بكل قطعة وقت الرسم:
  يحوّل كل لون حسب دوره (الخلفية، الكرت، النص، اللون الأساسي والثاني)، ويقلب القطع الفاتحة للثيم الداكن والعكس،
  ويحط Cairo، ويعرّب النص من `engine/html/registry/konhub-ar.json`.
  `engine/html/konhub-runtime.js` يركّب القطع المتداخلة (`data-composition-src`) ويوقّتها، ويحط صور بديلة بألوان الثيم لو الصور ناقصة.
  يطفيه للقطعة: `reel.json ← html[] ← konhub:false` (أو `recolor:false` / `translate:false`). نصوص إضافية: `html[] ← dict`.

- **مؤثرات حول المتحدث (25، `pro/facecam`):** كل المؤثرات تاخذ ألوانها من `src/lib/look.ts`،
  و`render.mjs` يكتب اللوحة من الخطة: `"look": "night"` (أو أي لوحة، أو ألوان `{acc, acc2, bg…}`)، أو `KONHUB_LOOK`.
- **اللحظات المؤثرة (36، `pro/fx36`):** نفس جسر الألوان حق القطع الجاهزة ينحقن داخل المحرك ويلوّن كل عنصر حسب دوره كل فريم.
  اللوحة من `KONHUB_LOOK` (اسم لوحة أو JSON)، و`KONHUB_LOOK=off` يطفيه.

## المعاينات
- الحركات: `python3 design/previews/render_moves.py` (المواصفات بـ`moves_demo.py`) ← `studio/motion/moves/previews/`.
- المتحدث: `python3 design/previews/render_face.py` ← `pro/facecam/demo/` · اللحظات: `python3 design/previews/render_fx36.py` ← `pro/fx36/previews/`
  (الاثنين على نفس الشخص التجريبي: `design/previews/standin_job.py`).
- القطع: `node engine/18_gallery.js --force` ← `catalog/gallery/` (الأسماء العربية: `catalog/gallery/ar.json`).
