# صندوق الأدوات — مخ واحد

كل اللي تعلّمه Konhub Editor من أقوى سكيلز المونتاج المفتوحة، مرتّب **حسب القدرة** مو حسب المصدر. أي أداة تقدر تستخدمها مع أي ثانية بنفس الفيديو: القص من مكان، والكابشن من مكان، ولحظة مؤثر من مكان ثالث، وكلها بمنطق واحد. اختر بالمعنى، مو بالمصدر.

المحرّكات (وين تشتغل الأداة فعلياً) — تفاصيل تقنية بس:
`$HOSS` = `scripts/reel.py` (هذا السكل) · `$STUDIO` = `../../studio` · `$PRO` = `../../pro/facecam` · `$FX` = `../../pro/fx36` (أو `scripts/fx36.py`) · `$BAND` = `../../pro/split/split.py` (أو `reel.py band`) · `$STYLE` = `../../pro/novitckii` (أو `reel.py style`) · `$GHOST` = `../../pro/ghost` · `$HF` = `engine/html/registry/` (434 قطعة HTML).
دليل كل محرّك ومراجعه موجودة بمجلده (`SKILL.md` أو `ENGINE-GUIDE.md` و`references/`) — افتحها لما تستخدم أداة منه عشان تطبّقها صح (أرقامها، توقيتها، حدودها).

---

## 1. القص والتنظيف
| القدرة | الأداة |
|---|---|
| خطة قص السكتات | `$STUDIO scripts/01_cut_plan.py` · `$HOSS init` |
| قص نظيف مشدود (سكتات قصيرة، تردد، تكرار بالغلط، تأتأة، تصحيح) | `$HOSS realign` ← `cleancut` |
| الجمل المعادة واختيار أحسن محاولة | `$HOSS retakes` · `$STUDIO scripts/10_script_edit.py show/drop/keep` |
| حارس نهايات الكلمات (ما تنقطع كلمة) | `$HOSS joins` · `$STUDIO scripts/19_seam_check.py` |
| تصحيح كلمات التفريغ (تنحفظ) | `$HOSS correct` |
| أحسن لقطة من حلقة طويلة | `$STUDIO scripts/20_episode_cuts.py` · `$GHOST scripts/takes.py` |

## 2. التوقيت
| القدرة | الأداة |
|---|---|
| تفريغ عربي بتوقيت الكلمة | `$HOSS transcribe` · `$STUDIO scripts/02_captions.py` |
| محاذاة دقيقة بالنموذج + ضبط على بداية الصوت | `$HOSS sync` (`--check` ≥ 90٪ ضمن 70ms) |
| الحركة على كلمتها | `WT("كلمة")` بمشاهد Hoss · `trel`/`t0` بقوالب الشريط · `R.t("كلمة")` بوصفات ghost |

## 3. الكابشن
| الشكل | الأداة |
|---|---|
| سطر/سطرين بخلفية أو بدون (card · brand · bar · underline · big · type · karaoke · pop · outline · glow · pill · marker) | `$HOSS reel.json ← caption.style` |
| كابشن كاريوكي داخل كبسولة، كلمات تطلع من ضباب، حركات كلمة (`fx`) | `$STUDIO references/word-fx.md` · حركات النص بالقسم 4 |
| كلمة وحدة حركية واقفة على خط فوق الشريط | `$BAND` (الكابشن الافتراضي) |
| كلمات تنزل وحدة وحدة تحريرياً | `$PRO kinetic-caption` |
| كابشن أخبار بمسح للكلمات المهمة | `$GHOST recipes/caption-news` |

## 4. حركات النص والكلمة
| القدرة | الأداة |
|---|---|
| 109 حركة جاهزة مرقّمة (28 نص، 40 كرت، 20 انتقال، 18 كاميرا، 3 توقيت) بمعاينات | `$STUDIO references/moves.md` · `motion/moves/catalog.json` · `FX.<id>` |
| كلمة ضخمة خلف المتحدث | `$PRO text-behind` · `$PRO backdrop-word` · `$FX pastel-word` · `$FX cover-star` · `$HOSS behind` |
| كلمة تضرب بلحظة | `$PRO lean-in` · `$FX zoom-punch` · `$BAND word` |
| نص يتكتب / يتخربط / ينطبع | `$FX typewriter` · `$FX glitch` · حركة `decrypt` |
| 67 قطعة كتابة HTML | `$HF` (المعرض: `catalog/gallery/sheets/type-*.jpg`) |

## 5. الكروت والأرقام والبيانات
| القدرة | الأداة |
|---|---|
| عدّاد أرقام (يتدحرج) | `$BAND counter` (عدّاد آبل) · حركة `counter` · `$PRO glass-graph` |
| قوائم وخطوات وصح | `$BAND list/chips` · حركة `checklist` · `$FX checklist` · `$STYLE split-screen (checklist)` |
| تير ليست / ترتيب | `$PRO tier-list` · `$FX tier-list` · `$STYLE ranking-list` |
| رسوم بيانية، محادثات، إشعارات، واجهات | `$HF` (بيانات 21، سوشال 25، واجهات 14) · `$PRO chat-render` |
| كروت زجاج وويدجتات | `$PRO glass-widgets` · `$FX glass-widgets` |
| سعر، خصم، قبل وبعد | حركات `priceTag` · `compare` · `$PRO over-the-shoulder` |

## 6. الكاميرا والزوم
| القدرة | الأداة |
|---|---|
| زوم له سبب (حركة وحدة بكل لحظة) | `$HOSS zoomplan` ← `zoom.json` · `$STUDIO scripts/03_cut_zoom.py` |
| دفّة سينمائية، ضربة، تتبّع الوجه | `$PRO slow-push` · `$PRO lean-in` · `$PRO locked-on` · حركات الكاميرا (18) |
| رجّة وومضة على الضربة الدرامية | `$BAND hits` (light_hit + punch) · `$STUDIO references/beat-fx.md` |

## 7. الانتقالات
| القدرة | الأداة |
|---|---|
| 20 انتقال جاهز | حركات `transition` بـ`$STUDIO` |
| 68 انتقال HTML | `$HF` (`transition-*.jpg`) |
| فريم ومضة / مسح على القطع | `$BAND cuts` (hyperframe) · `$STUDIO beat-fx` |

## 8. مؤثرات حول المتحدث
> **طابع زجاجي مشع (V1.3.1، اختياري):** أي موشن (كرت، شارت، أيقونة، رسمة) يقدر يطلع زجاجي شفاف بحافة ضوء وتوهّج. مؤثرات جاهزة بهالطابع: `step-climb` (سلّم يطلع درجة درجة) · `glow-chevrons` (تكرار يطلع) · `level-lines` (هنا ← هنا) · `glass-loop` (روتين يتكرر · تسليمه للـAI) · `glass-equation` (معادلة) · `glass-network` (أنت والفريق) · `glass-chart` (نمو يتصاعد ورا الراس) · `glass-workflow` (أتمتة مثل n8n) · `glass-lock` (أسرار تنفك) · `glass-years` (سنة تتقلب) · `glass-checklist` (قائمة تنشطب) · `glass-flip` (كرت يقلب لمعنى جديد) · `glass-gauge` (عداد أداء) · `glass-calendar` (فترة طويلة) · `glass-chart` بـ`fall`/`wave` (هبوط · طلوع ونزول) · **عمق ورا الراس (V1.7، للتصوير الأبعد):** `glass-bigword` (كلمة ضخمة ورا الراس تطيح/تبهت) · `glass-halo-gauge` (قوس أداء حول الراس) · `glass-library` (مكتبة إعلانات تبهت) · `glass-stamp` (نفس الشي يتكرر) · `glass-stretch` (فترة تتمدد) · `glass-months` (السنة كلها). المخرج يختار الأنسب للحظة؛ هذي أمثلة مو حدود.
> **الاستديو رايق، مو مزعج ولا فاضي (V1.8.1):** زوم حاضر ومتنوّع ~10–14 تغيير بالدقيقة (دفع بطيء · دفعة سريعة على كلمة قوية · قطع مباشر على بداية جملة · سحب ناعم) — مو قفزة مع كل قص ولا 6 بالفيديو كله. موشن صغير بتوهّج خفيف، واللحظات المهمة (الهوك، المصطلح الأساسي) تاخذ لحظة مصممة. `18_audit.py` يرجّع الزوم القليل والكثير.
> **المخرج فاهم، مو حافظ:** ادرس تأطير كل فيديو (مساحة جنب الراس وورا) وابنِ استعارة بصرية لكل جملة من معناها. لا تبدأ من أدوات الفيديو اللي قبله، ولا تكرر نفس الأداة بنفس الشكل أكثر من مرتين بالفيديو. ما فيه أداة تعبّر؟ ابنِ وحدة جديدة بنفس الطابع.
| القدرة | الأداة |
|---|---|
| قص الشخص من الخلفية | `$HOSS matte` · `$PRO` (RVM) · `$FX` (مؤثرات ✂) |
| راس طالع من الكرت، مقصوص قدّام الرسم، كلمة ورا الراس | `$HOSS headout / cutout / behind` · `$STYLE explainer / behind-the-person` |
| ريلز تدور حوله، كاروسيل، صور تطفو | `$PRO orbit / carousel-spin` · `$FX orbit / phone-fan` · `$STYLE orbit-reel / picture-stack` |
| إضاءة درامية، تجميد، اسم ودور | `$PRO spotlight / freeze-frame / name-tag` · `$FX spotlight` |
| مجسم 3D جنبه | `$PRO prop-3d` |

## 9. تخطيطات الشاشة
| القدرة | الأداة |
|---|---|
| الوجه بس · كرت · رسم كامل · شريط سفلي | `$HOSS motion: card / full / lower` |
| المتحدث بشريط تحت + مسرح موشن فوق | `$BAND` · `$PRO kallaway-split` · `$FX kallaway-split` · `$STYLE split-screen` |
| شاشة مقسومة (تسجيل شاشة + وجه) | `$HOSS` (`references/split-screen.md`) |
| خلفيات تتبدّل خلفه، كولاج، خلفية بديلة، أفاتار | `$STYLE scene-switch` · `$STUDIO references/collage.md · backdrop.md · talking-avatar.md` |

## 10. أساليب وقوالب كاملة (شكل الفيديو كامل)
| الشكل | الأداة |
|---|---|
| 19 ستايل (كينوت، ورق، جريدة، بلوبرنت، زجاج، خط شعرة…) | `$STUDIO references/styles.md` · `motion/styles/catalog.json` |
| 18 وصفة: Clean OS، سبورة، تقرير أخبار، وثائقي حركي، قصة بالأرقام، Swiss grid، ورق ملموس… | `$GHOST recipes/<r>/README.md + SYSTEM.md` |
| 11 أسلوب: شاشة مقسومة، شرح، قصة، تير ليست، رسوم خلفه، 3 تجارب، صور تدور، تبديل خلفيات… | `$STYLE skills/<s>/SKILL.md` |
| 36 لحظة مؤثر (كوميك، أخبار عاجلة، بولارويد، نيون، فيلم، كاميرا قديمة…) | `$FX` (`fx36.py list`) |
| يوتيوب طويل بأنيميشن، Fireship بلا وجه، تحليل ريل مرجعي | `../../pro/sources/kevinbadi_open-edits/skills/` |

## 11. الصوت
| القدرة | الأداة |
|---|---|
| تنظيف حسب المايك، علو ‎-14 LUFS | `$HOSS cut (audio.clean)` · `$STUDIO scripts/02b_enhance_audio.sh · 06c_loudfix.sh` |
| مؤثرات بالمعنى (حدث بصري ← صوت ومستوى وتوقيت، سقف حسب الشدة) | `$HOSS sfx.json ← auto` (`engine/sfx/semantic.json`) |
| بنك أصوات + أصوات على النبضة | `$STUDIO sfx/bank.npz` · `references/beat-fx.md` |
| موسيقى على الإيقاع | `$STUDIO references/montage.md` |

## 12. الصورة واللون
| القدرة | الأداة |
|---|---|
| فحص الإضاءة والألوان | `$STUDIO scripts/25_scopes.py` · `$HOSS analyze` |
| تصحيح عند الحاجة | `$HOSS grade` · `$PRO grade / color-grade` · `$FX --grade` |
| HDR وبيانات الآيفون (Dolby Vision · Apple · amve) | `$HOSS finish` (لأي ناتج) |
| تنظيف الملابس | `$HOSS clothes` |

## 13. التسليم
| القدرة | الأداة |
|---|---|
| مقاسات 4:5 · 1:1 · 16:9 | `$HOSS export` · `$STUDIO references/landscape.md` |
| كفر داخل الفيديو وثمبنيل يوتيوب | `$STUDIO scripts/28_cover.py · 33_thumb.py · 34_phone_preview.py` |
| ملف ترجمة | `$STUDIO scripts/09_srt.py` |
| مشروع كاب كت للتعديل اليدوي | `$STUDIO references/capcut.md` (`40_capcut.py`) |
| المراجع الداخلي | `scripts/review.py` + `agents/konhub-reviewer.md` |

---

## قواعد الصنعة — اللي تعلّمه المخ من الكل (تنطبق على أي أداة)
1. **المعنى أول:** كل رسم أو حركة أو صوت يقول اللي ينقال بنفس اللحظة. لو شلته وما نقص الفهم، شيله.
2. **التوقيت:** العنصر يدخل على كلمته، وبأقصى حد 0.1 ث قبلها، وما يتأخر. الپنشلاين يضرب في السكتة اللي قبله لو فيه سكتة ≥0.35 ث.
3. **الشدة من النبرة:** الهادي والرسمي ياخذ لحظات قليلة هادية، والحماسي ياخذ مزج كامل. المبالغة لإظهار القدرة خطأ.
4. **التنويع:** لا تعيد نفس الدخول مرتين ورا بعض، ولا صورة ثابتة أكثر من ~7 ث، ولا نبض متزامن متكرر. ضربة درامية وحدة لكل قسم.
5. **الوجه والمساحات:** ولا شي يغطي الوجه، وكل شي داخل المناطق الآمنة للمنصة.
6. **الدقة:** الأرقام والأسماء مثل ما انقالت بالضبط، وما تنقطع كلمة.
7. **العربي:** من اليمين لليسار، والكلمات متصلة ما تنقسم حروف، وخط Cairo افتراضي.
8. **الدخول سريع البداية** (expo/back out) والخروج قبل العنصر الجاي بشوي. ولا عنصرين كبار فوق بعض.
9. **صوت لكل حدث بصري مهم، مو لكل حدث.** والميمز الصوتية للفيديو المرح بس.
10. **قبل التسليم:** لقطات بعينك ← المراجع الداخلي ← تصليح ← تسليم.
