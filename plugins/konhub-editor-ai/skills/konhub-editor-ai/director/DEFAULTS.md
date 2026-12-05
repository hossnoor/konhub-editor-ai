# الافتراضيات — من وين يجي كل قرار

ما فيه شروط ثابتة داخل الأداة. كل قرار يجي من أول مصدر متوفر بهالترتيب:

1. **طلب المستخدم الحالي** — يغلب الكل.
2. **Guideline المستخدم** (بلاقن `konhub-editor-ai-guideline`) — `python3 scripts/guideline.py show`. فيه هويته (ألوان، خط، شعار)، ذوقه، قواعده الثابتة، ومراجعه.
   ما فيه Guideline؟ بأول مشروع اسأل أسئلة `guideline.py questions` (3–4 بالكثير) وسوّه (`init` ← `package`) — بعدها ما تسأل مرة ثانية.
3. **تعليمات المسار/المحرّك نفسه كما هي** — كل مسار له دليله وبرومبتاته الأصلية وتتبع حرفياً:
   Studio (`studio/ENGINE-GUIDE.md` + `studio/references/`) · Pro (`pro/facecam/SKILL.md`) · الـ36 (`pro/fx36/SKILL.md`) · Novitckii (`pro/novitckii/skills/<style>/SKILL.md`) · kevs (`pro/split/kevs-references/`) · ghost-editor (`pro/ghost/SKILL.md` + `recipes/<r>/README.md`) · HyperFrames (`engine/html/registry/`).
4. **قرار المخرج من التحليل** (`DIRECTOR.md` · `COMPOSER.md`) — الشدة من نبرة الفيديو، وكل عنصر له معنى. أي قرار هني يتكتب بـ`brief.md` مع سببه.

## اختيار المحرّك
| | متى |
|---|---|
| **Hoss** (render العادي) | كلام للكاميرا: قص نظيف، كابشن بتوقيت الكلمة، موشن Canvas/HTML، يحفظ بيانات المصدر (HDR/Dolby Vision) |
| **Pro** (`scripts/pro.py` ← `pro/facecam`) | لحظات talking-head مبهرة (كلمة ورا الراس، إضاءة درامية، بطاقات زجاج، ريلز تدور) — للشدة 1–2 |
| **fx36** | لحظة وحدة ملفتة من 36 مؤثر |
| **band / style** | قوالب كاملة (شريط المتحدث + مسرح · 11 أسلوب Novitckii) |
| **ghost recipes** | فيديو كامل بوصفة جاهزة (clean-os، whiteboard، news-package…) |
| **Studio** | بودكاست · مونتاج على الإيقاع · فيلم موشن · كفر/ثمبنيل · تصدير دافنشي/كاب كت |
| **HyperFrames** (`catalog/gallery/sheets`) | قطع جاهزة (إشعارات، محادثات، رسوم بيانية، UI) — شوف المعرض قبل لا تختار |

## قيم تقنية بالمحرّك (تتغيّر من الـGuideline أو reel.json)
| | القيمة الافتراضية بالكود | وين تتغيّر |
|---|---|---|
| اللغة | **عربي** (التفريغ، الاتجاه RTL، النصوص الافتراضية) | الطلب / الـGuideline |
| الخط | **Cairo** لكل المحركات (عربي ولاتيني) — مكتبة 40 خط بـ`fonts/` · خطوط السكل الأصلية للاتيني بالطلب (`latinFonts: "original"`) | `theme.json ← font` · الـGuideline |
| الكابشن | `card` (ستايل المحرّك الأصلي) — 11 ستايل متاح | `reel.json ← caption.style` |
| الألوان | ألوان المحرّك، أو `palette` من الفيديو | `reel.json ← colors` · `palette --pick N` |
| علو المؤثرات | `sfxGain` 1.0 (مستويات كل حدث بـ`engine/sfx/semantic.json`) | `reel.json ← sfxGain` |
| الموسيقى | حسب دليل المسار (Studio يضيفها لمسارات الإيقاع) | Guideline / الطلب |
| الإضاءة واللون | بدون لمس إلا لو المخرج قرّر `grade` | `grade.py` |
| بيانات المصدر | تنحفظ (HDR يبقى HDR + Apple SEI + Dolby Vision + amve) | — |
| المساحات الآمنة | فحص آلي لكل منصة (`formats.md` · `safe-zones.md`) | `reel.json ← platform` |
| العلو | ‎-14 LUFS | `audio.md` |

## جودة عامة (أدوات فحص، مو ذوق)
- `joins` بعد القص (ما تنقطع كلمة) · `sync --check` (التوقيت) · `08_safe_check` (المناطق الآمنة) · المراجع الداخلي (`review.py` + `agents/hoss-reviewer.md`) قبل التسليم.
