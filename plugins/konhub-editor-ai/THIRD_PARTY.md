# Third-party sources — V2.5 / V3 motion upgrade

Ideas, formulas and rules below were adapted (rewritten for this plugin's canvas engine and Arabic brand). No source files were copied verbatim except where noted.

| Source | License | Used for |
|---|---|---|
| [Barty-Bart/motion-graphics](https://github.com/Barty-Bart/motion-graphics) — `motion-broll` | MIT, © Barty-Bart | Closed-form spring `S()`, `track`/`ctrack`, preset values, cursor arc + press, blur content swap `vis`, sub-frame motion blur approach. Icon path data in `MK.IC` comes from that repo's Lucide set. |
| [Lucide](https://lucide.dev) icons | ISC, © Lucide Contributors | Icon path data in `MK.IC`. |
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) — `skills/hyperframes/references/motion.md` | Apache-2.0, © HeyGen | Motion craft rules (durations, ease by role, overlap, stagger, holds, title entrances, transitions with a cause, anti-generic list), paraphrased in Arabic in `references/motion-pro.md`. |
| [Mort1d/motion-graphics-skills](https://github.com/Mort1d/motion-graphics-skills) | MIT, © 2026 Mort1d | "One shape, never cut", kinetic stacked hook, "proof number" patterns. |
| [LottieFiles/motion-design-skill](https://github.com/LottieFiles/motion-design-skill) | MIT, © LottieFiles | Disney principles adapted to UI, timing tables, quality checklist (paraphrased). |

MIT notice (applies to the MIT sources above): Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files, to deal in the Software without restriction, subject to including the copyright notice and this permission notice in all copies or substantial portions of the Software. THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND.

Apache-2.0: see http://www.apache.org/licenses/LICENSE-2.0. Material adapted from HyperFrames was modified (translated and condensed).

## V3 additions

| Component | Where | License | Notes |
|---|---|---|---|
| HyperFrames registry (blocks, components, examples) | `skills/konhub-editor-ai/engine/html/registry/` | Apache-2.0, © HeyGen — full text in `LICENSE-HyperFrames-Apache-2.0.txt` | Files copied unmodified. Removed: TypeScript sources, 13 items whose assets exceed 300 KB (removed entirely, not indexed), the catalog-artifact folder, duplicate copies of `lib/shaders.iife.js` (one shared copy in `_shared/`, served at render time). Added: `INDEX.md` (generated). |
| HyperFrames skill references | `skills/konhub-editor-ai/references/hyperframes/` | Apache-2.0, © HeyGen | Copied with an Arabic header note added at the top of each file. |
| Sound effects library | `skills/konhub-editor-ai/engine/sfx/` | CC0 1.0 (all 103 files) — via Barty-Bart/motion-graphics; creators listed in `manifest.json` and `CREDITS-TOP-PICKS.md` | Freesound and Kenney sounds. |
| Synth engine | `skills/konhub-editor-ai/engine/score/synth/`, `synth-api.md` | MIT, © 2026 Mort1d — `score/LICENSE-Mort1d-MIT.txt` | Unmodified. `bed.mjs` is new. |
| GSAP | installed by `setup.sh` from npm (not bundled) | GSAP Standard "No Charge" License (Webflow) — free including commercial use | Not redistributed in this plugin. |
| lottie-web | installed by `setup.sh` from npm (not bundled) | MIT, © Airbnb | Not redistributed in this plugin. |

## V4 additions (talking-head editing skills)

| Source | License | Used for |
|---|---|---|
| [griffinwooldridge/talking-head-editor](https://github.com/griffinwooldridge/talking-head-editor) | MIT | Idea of the word-tail guard (out points wait for the real end of the word), cut audit. Reimplemented in `reel.py _tailguard`. |
| [kurbaitaev/ghost-editor](https://github.com/kurbaitaev/ghost-editor) | MIT | Best-take selection from retakes (`reel.py retakes`), "make it like this reel". |
| [aaksa/facecammaxxing](https://github.com/aaksa/facecammaxxing) | MIT | Matting pipeline idea (RVM ONNX + YuNet, smoothed face path), face-tracking effects (lock-on, name tag, bottom fade). `engine/models/yunet.onnx` comes from that repo (YuNet, opencv_zoo, MIT). |
| [artemnovitckii/claude-editing-skills](https://github.com/artemnovitckii/claude-editing-skills) | MIT | Head breaking out over the panel, cut-out speaker over graphics. |
| [malenaaza/video-editor-skill](https://github.com/malenaaza/video-editor-skill) | MIT | Persistent word-correction list (`reel.py correct`). |
| [social-media-skills/video-editing-skill](https://github.com/social-media-skills/video-editing-skill) | MIT | Edit plan with a reason per decision (`plan.md`, `reel.py plan`). |
| [kevinbadi/open-edits](https://github.com/kevinbadi/open-edits) | MIT | Reference-video measurement (`engine/15_ref_analyze.py`). |
| [louisedesadeleer/cut-video](https://github.com/louisedesadeleer/cut-video) | MIT | Rule: laughs and comedic pauses are content. |
| RobustVideoMatting (PeterL1n) | GPL-3.0 | Person matting model — **not bundled**; `setup.sh` downloads it to `~/.konhub-editor-ai/models/`. |
| onnxruntime | MIT | Installed by `setup.sh` from pip (not bundled). |

## V5 — Konhub Editor AI

| Component | Where | License | Notes |
|---|---|---|---|
| majed-video (Majed Alzaabi) — `video-ad-editor` engine (v6.11.0: 109 motion moves, 19 styles, SFX bank) and the podcast, montage, motion, thumbnail, review skills | `studio/` (engine, references, scripts, motion) · route skills `skills/podcast-video`, `montage-video`, `motion-video`, `thumbnail-video`, `davinci-video` | MIT, © 2026 Majed Alzaabi — `studio/LICENSE-majed-video-MIT.txt` | Engine copied without `img/` and `onboarding/`; its SKILL.md kept as `studio/ENGINE-GUIDE.md`. Route SKILL.md files adapted (Hoss rules, paths). Thmanyah font files added to `studio/motion/fonts/`. |
| Style & effect recipes | `skills/konhub-editor-ai/catalog/recipes/` | MIT — ghost-editor (© kurbaitaev), facecammaxxing (© aaksa), claude-editing-skills (© Artem Novitckii), talking-head-editor (© Griffin Wooldridge), video-editor-skill (© malenaaza) | Copied as inspiration references with a header note; commands inside refer to the original projects. |

## V5.2
| Component | Where | License |
|---|---|---|
| facecammaxxing (© 2026 aaksa) — Pro engine: Remotion + GSAP + Three.js talking-head effects, tracker, props, demos. Fonts switched to local Arabic fonts (Cairo/Cairo, OFL), Arabic word-splitting, Linux GL option | `pro/facecam/` | MIT (`pro/facecam/LICENSE`) |
| Source skills kept for reference/reuse (media files excluded): Dryxio effects, Novitckii claude-editing-skills, Griffin talking-head-editor, jacobksamuelson talking-head-video, kevinbadi kevs-talking-head-editor & open-edits, kurbaitaev ghost-editor, naive-kun, malenaaza | `pro/sources/` | MIT each (LICENSE in each folder) |

## V5.6 — مفعّلة بالكامل
| المكوّن | المصدر | الرخصة | وين |
|---|---|---|---|
| 36 مؤثر (Remotion) — معرّب، خطوط محلية، RTL | Dryxio/effects-skill | MIT | pro/fx36 |
| قالب الشريط + عدّاد آبل + light_fx + hyper_edits | kevinbadi/kevs-talking-head-editor | MIT | pro/split/kevs |
| 11 أسلوب (split-screen، explainer، storytelling، ranking-list، behind-the-person، trial-reels، orbit-reel، picture-stack، scene-switch، shape-shift، visual-notes) | artemnovitckii/claude-editing-skills | MIT | pro/novitckii |
| ghost-editor كامل (18 وصفة، 7 ستايلات، مكتبة CC0) | kurbaitaev/ghost-editor | MIT | pro/ghost |
| 27 صوت CC0 (Freesound) عبر ghost-editor | Freesound (CC0 1.0) | CC0 | engine/sfx/ghost |
| 41 عائلة خط عربي | Google Fonts | SIL OFL 1.1 | fonts/arabic (OFL-*.txt) |
| المحاذاة الدقيقة (يُثبّت بالـsetup) | deskpai/ctc_forced_aligner + MMS | Apache-2.0 / CC-BY-NC للنموذج — راجع قبل استخدام تجاري | pip |
