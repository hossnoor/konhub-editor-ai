---
name: facecammaxxing
description: 'Facecam maxxing - add pro motion-graphics effects to a real talking-head clip (a facecam / selfie / phone video of the user talking), rendered with Remotion + GSAP + Three.js (and headless Blender for modelled 3D props) over a clean cut-out of the person, directed with an award-level reel director''s workflow (brief, one idea per sentence, a beat plan where every effect says what it makes the viewer believe, hardest beat first, measured self-review). It is a library of 22 effects, all equal, grouped by the job they do: proof and numbers - over-the-shoulder (camera pushes over each shoulder to Before / After proof cards behind the head, with motion blur), kallaway-split (the clip drops into a card on grid paper and the creator''s numbers rise out of its top edge as a skyline that peaks behind their head), glass-graph, glass-widgets, tier-list (S-D tier list builds under the chin); type and captions - text-behind (a huge word rises from behind the head), backdrop-word, kinetic-caption…'
---

# Facecam maxxing

Work as an award-winning motion designer, UI designer and Three.js developer directing short vertical film: the person on camera
is the hero, every effect performs the sentence it lands on, every frame is worth a screenshot, and you judge your own stills and
render instead of self-certifying. **Read `docs/director.md` (the workflow, the judgment and which tool does which job, distilled
from pro-animation-director) and `docs/motion-rules.md` (the measured numbers) before planning, changing or adding an effect.**

The stack, one job each:
- **Remotion** - frames and layers: one stage stacks **room → behind → sticker → you → front → screen** under one camera; deeper
  layers zoom less (real parallax).
- **GSAP** - choreography: timelines built paused and seeked to the frame (seek-safe), eases for every move.
- **Three.js** - depth, light and material (`remotion/src/lib/three.tsx`): rings of cards, slabs, clearcoat, reflections, GLB props.
- **Blender**, headless - only when a beat needs a modelled object: a Python script (`scripts/blender/`) → GLB → `prop-3d`.

Under it, a Python pass (`scripts/track.py`) splits the clip into layers: `source.mp4` (8-bit H.264 at 1080 wide), `person.webm`
(the person cut out with alpha, RobustVideoMatting; MediaPipe fallback), a smoothed face path and head top (YuNet), and on a
still camera a clean plate + `room.mp4` with the person removed.

All paths below are relative to this skill's folder. Everything runs through `scripts/fcm.py` with the skill's own venv:
`PY=<skill>/.venv/bin/python`, `FCM="$PY <skill>/scripts/fcm.py"`.

## The workflow (in this order, never skip)

### 0. First run
`$FCM setup` (or `bash scripts/setup.sh`) prints READY. It makes the venv (uv, Python 3.11), downloads the three models and
installs the Remotion project (needs Node 22+; nvm's v22 is found automatically). The first render downloads Remotion's headless
Chrome (~170 MB) once; offline, point it at a Chrome of your own with `FCM_BROWSER=/path/to/chrome`. Blender is optional: only
new props need it (see step 5).

### 1. Brief
Fill the BRIEF at the end of `docs/director.md` with the user: the one true thing the clip says, audience and language, the source
of every number, which side the room's key light is on, and (for a whole reel) the KEYWORD. Ask for the real numbers; a blank
line means stop and ask, not invent.

### 2. Track the clip (once per clip)
`$FCM track <video> [<job-dir>]` - default job dir `./<video-name>_facecam`. ~40 s for a 7 s 4K clip. It reports whether the
camera is still (parallax and the clean room need a still camera; on a moving camera those moves fall back to flat zooms).
If the clip is on an SD card or external drive, put the job dir in the project, not on the card.
Look at one frame of `person.webm` over a colour (see "Checking the cut-out") before going on: every behind-you effect is only as
good as this matte.

### 3. Listen: word times
`$FCM words <job>` (whisper word times into `words.json`). Read the transcript as a script (hook → proof → mechanism → payoff →
CTA) and mark the sentences that carry a claim: those are the beats; the rest stays clean footage. An effect lands ~2 frames
before its word. With no timing given, ask once, or place it where the clip is calm. Never let an effect run into the last ~0.8 s
if the person reaches for the camera there.

### 4. Beat plan
For each beat, find the idea that belongs only to that sentence (never the first association; cover the creator's name and ask if
anyone could run the same effect on the same line). Proof gets proof (real numbers, real UI), a claim gets a **literal prop**
(hours → `clock`, money → `coin`, the win → `trophy`, rejection → `x`, "the app" → `phone` with the real screenshot), opinions get
type, lists get a tier list, a reveal gets a camera move. One effect per sentence, one accent event each. Write it down next to
the job, every entry with `buys` (what the viewer believes after it) and `on` (its word) - effects ignore both, the review reads them:
```json
{"effects": [
  {"fx": "over-the-shoulder", "start": 0.3, "end": 3.1, "before": "1,204 views", "after": "412K views",
   "buys": "this format took them from 1K to 412K", "on": "views"},
  {"fx": "prop-3d", "start": 3.4, "end": 5.6, "model": "clock", "hours": 6, "light": "left",
   "buys": "it saves six hours a week", "on": "hours"},
  {"fx": "text-behind", "start": 5.8, "end": 8.8, "text": "VIRAL", "buys": "the result is the point", "on": "viral"}
]}
```

**Word-anchored timing (Konhub `pro.json`, v1.4.1):** never estimate in-effect moments in seconds. Any option value written as `@word` (or `@word+0.1`) resolves to that word's exact onset, relative to the beat start: `"at": "@كل|@كل|@كل"` (each one the next occurrence), `"ai": "@AI"`, `"glow": "@مرة"`. Plain numbers still work for steps (`"at": "@أتمتها|0.57"`). Words are looked up from the beat start (word − `pre`), so an anchor a little before the beat word is found too. An element or sound that lands before its word is a bug.

### 5. Pick the lane, model what is missing
Each beat's lane is the lightest that can carry its idea: HTML/CSS + GSAP for type, cards and UI; Three.js for depth, light and
material; Blender only for a modelled object. The built-in props (`trophy`, `clock`, `coin`, `phone`, `check`, `x`) ship as GLBs
in `props/` and need no Blender. For a new one, or a new colour:
```bash
$FCM blender <job> coin --color '#D97757' --name coin      # a built-in prop, recoloured  -> <job>/models/coin.glb
cp scripts/blender/template.py my_mic.py                   # a prop of your own, built with scripts/blender/kit.py
$FCM blender <job> my_mic.py --name mic                    # -> <job>/models/mic.glb, used as "model": "mic"
```
It finds Blender 3.6+ (`$BLENDER`, PATH, the macOS app, snap, flatpak) or a Python 3.11 with `pip install bpy` (`$BLENDER_PY`).
Prop conventions (front faces -Y, named moving parts, PBR only, low-poly) are in `docs/director.md`.

### 6. Hardest beat first, then check stills
Build the hero beat alone first. `$FCM check <job> plan.json` (or `--at 1.2,3.4`) renders stills at 30 % and 60 % of every effect
and a contact sheet `<job>/check/<plan>/sheet.jpg`. **Look at the sheet yourself.** Fix what covers the face, clips at an edge,
lands in a platform zone, reads too small, or (for a prop) is lit from the wrong side - then check again, then add the other beats.

### 7. Render, review, deliver
`$FCM render <job> plan.json [--out final.mp4] [--draft] [--range 0.3-3.3]`. ~25 s for a 7 s clip at 1080p. The original audio is
kept. `--draft` is half size. Watch it at real speed and answer the self-review in `docs/director.md` in writing; fix in the order
untrue → face / platform UI → idea → connections → hierarchy → timing → finish. Deliver the file path, the cover frame and the
short NOTE (each effect and what it buys, what is real vs illustrative, what you would still fix), and remind the user in one line
to watch it before posting.

Some effects are written against a set length (over-the-shoulder 2.8 s, kallaway-split 4 s, window-cards 1.8 s; freeze-frame,
tier-list, text-behind, color-grade and glass-graph 3 s). Give them that window; a longer window slows every move to match (the user
can ask "make it 4 seconds"). `$FCM list` prints every effect and its options (read from the code, so it is always current).

## The effect library
22 effects, all equal: one library, grouped here only by the job they do in a beat (proof gets proof, a claim gets a prop, a reveal
gets a camera move). Every effect has a ready plan in `examples/<fx>.json` and a demo render of it in `demo/<fx>.mp4`; two
combined plans show effects working together (`examples/editorial-hook.json`, `examples/podcast-hook.json`).

### Proof and numbers
| fx | What happens | Options |
|---|---|---|
| `over-the-shoulder` | Camera pushes over the left shoulder to a Before card, swings to the right for After, settles. Cards slide out from behind the head and tuck back; motion blur follows camera speed. | `before`, `after`, `before_label`, `after_label`, `parallax` |
| `kallaway-split` | "You're the peak": plays full frame, then drops (motion-blurred, its shadow tightening as it lands) into a rounded card on grained grid paper. The card's top edge is the chart's ground: bars rise out from behind it as a skyline that peaks behind your head, the best number in Claude orange, the rest hatched in ink falling away to both sides, values counting up from the outside in, the hero last. A marker loop circles the hero; the title's accent word gets a marker underline; opens back to full frame. | `bars` (`Label:Value\|...`), `title`, `by`, `accent`, `pop`, `card`, `scale` |
| `glass-graph` | A frosted glass card rises at chest height; the number counts up in 18 frames and an orange graph draws with it. | `text`, `from`, `to`, `color` |
| `glass-widgets` | Frosted glass widgets around your head: a counting stat, a climbing watch-time graph, a follow card, an "Edited by Claude" pill. | `text`, `label`, `delta`, `graph`, `hours`, `name`, `handle`, `pill`, `tone` (dark \| light), `place` (top \| chest — chest: two stacked cards under the chin, in front of the speaker, inside the 9:16 safe zone; use it for close framing where cards above the head would leave the safe zone or hide behind the head), `front` (on \| off — hide the follow card and pill). Text values without digits are shown as-is. |
| `step-climb` | **Studio glass (data as light, no boxes):** a glowing glass staircase drawn one step per word, with a light that climbs it and a gentle push/tilt up; lower steps in front of you, the top ones can pass behind you (`front`); optional dashed «fly» shortcut that shoots up and fades. For «step by step», gradual growth. | `at` (seconds per step, `\|`), `fly`, `front` (4), `x0` `y0` `tw` `rise` (1080×1920 units), `color`, `push` (1.05) |
| `glow-chevrons` | **Studio glass:** glowing chevrons stack upward beside your head, one per repeated word («improve, improve, improve»). | `at`, `side` (right \| left), `x`, `y`, `color` |
| `level-lines` | **Studio glass:** «here → there» — a glowing level in front of you at hand height, then a higher level that passes behind your head, joined by a rising arrow, with light labels. Place the levels where the speaker's hand shows them. | `at` (low \| high), `low`, `high` (1080×1920 units), `lowLabel`, `highLabel`, `color` |
| `glass-loop` | **Studio glass:** the routine that repeats — a glowing ring circles behind your head (follows the face, stays under the top safe line) with a light running laps; glass chips name each cycle on your chest; optional AI hand-off (ring turns blue and speeds up, an AI sparkle takes over). | `at` (per chip, `\|`), `labels` (`\|`), `x` `y` `r`, `labelY`, `gap`, `labelSize`, `ai` (s), `aiLabel`, `aiColor`, `color` |
| `glass-equation` | **Studio glass:** an equation in hollow glowing glass type on your chest, one token per spoken word (1 + 1 = 2); the result lands solid. | `tokens` (`\|`), `at` (`\|`), `x` `y` `size`, `color` |
| `glass-network` | **Studio glass:** you are the hub — glowing lines run from behind your head to glass person-nodes beside you (delegation, a team); `glow` lights the whole team. | `at` (per node), `nodes` (`x,y\|…`), `x` `y`, `node`, `glow` (s), `color` |
| `glass-chart` | **Studio glass:** growth — a glowing line chart climbs behind you, low on one side, passes behind your head, comes out high on the other with an arrow at the peak («توصل لمراحل», growth). `slow: 1` adds a flat dim line (slow vs fast launch) with end labels; `fall: 1` makes it drop in red (a failed season); `wave: 1` draws ups and downs. | `at` (start \| peak), `x0` `x1` `y0` `y1`, `rtl`, `slow`, `slowEnd`, `fastAt`, `labels`, `color` |
| `glass-workflow` | **Studio glass:** automation, n8n-style — glass nodes (bolt · mail · gear · ai · check · doc) arc around your head and a glowing task runs node to node, each lighting up with a green tick. Fast and short. | `at` (first \| second node = step), `icons` (`\|`), `r`, `node`, `okColor`, `color` |
| `glass-lock` | **Studio glass:** secrets — a glowing glass padlock whose shackle springs open on the word («تفك الأسرار»). | `at` (appear \| open), `x` `y` `size`, `label`, `color` |
| `glass-years` | **Studio glass:** time — a glass year counter that appears, rolls, then flips to the next year with a glow (2026 → 2027). | `at` (appear \| roll \| flip), `from` `to` `to2`, `labels`, `x` `y` `size`, `color` |
| `glass-checklist` | **Studio glass:** a spoken list — glass chips name each step on its word; on a later word they are struck through in red and dim ("the old way"). `layout: sides` alternates them right/left beside the head so the chest and caption stay clear. | `items`, `at`, `strike`, `layout`, `xr` `xl` `top` `gap`, `cols` `y`, `color` |
| `glass-flip` | **Studio glass:** a glass card names one thing then flips (rotateX) to its new meaning glowing in the accent («كماليات → أساسيات»). | `labels` (front \| back), `at` (appear \| flip), `x` `y` `w`, `color` |
| `glass-gauge` | **Studio glass:** performance — a glass dial (red → amber → green); the needle swings to each value on its word and shakes when low («الأداء كويس… مترنح»). | `values` (0..1, \|), `at`, `labels`, `x` `y` `r`, `color` |
| `glass-bigword` | **Studio depth:** a huge glowing glass word rises BEHIND the head (the head hides its middle). `mode: fall` = on `effect` it turns red and its words drop; `dim` = it fades grey; two words (`a\|b`) sit right/left of the head; `x` puts a short word beside the head. | `text`, `at`, `mode`, `effect`, `size`, `y`, `x`, `xr` `xl`, `colors` |
| `glass-halo-gauge` | **Studio depth:** a red→green performance arc wraps over the head; the marker swings to each value on its word (shakes when low). | `values` (0..1 \|), `at`, `labels`, `r` |
| `glass-library` | **Studio depth:** glass ad tiles (play button + label) appear behind the head right/left, one per word; on `fade` they grey out and droop (fatigue), with an optional big word behind the head. | `items`, `at`, `fade`, `fadeLabel`, `top`, `w`, `colors` |
| `glass-stamp` | **Studio depth:** repetition — the same glass tag is stamped around the head again and again, one per word. | `label`, `at` |
| `glass-stretch` | **Studio depth:** a long period — a timeline bar behind the head appears short, stretches across the frame, then dulls. | `labels` (first\|last), `at` (appear\|stretch\|dull), `y` |
| `glass-months` | **Studio depth:** the whole year — 12 glowing dots arc over the head and light one after another. | `at` (start\|all lit), `label`, `r` |
| `glass-ad-feed` | **Studio, close framing:** a small glass phone beside the head shows an ad; on each `swipes` word the feed scrolls and the SAME ad returns (day counter, colour loss); on `gone` it is flicked away. | `swipes`, `gone`, `unit`, `day`, `tired`, `tired0`, `x` `y` `w` |
| `glass-cart` | **Studio, close framing:** persuasion — a cart beside the head fills with light; each message travels behind the head and drops in on its word; `shake` = not enough; `full` = glow + tick. | `hits`, `levels`, `level0`, `shake`, `full`, `x` `y` `size` |
| `glass-funnel` | **Studio, close framing:** a tall funnel beside the head; people fall through; from `leak` most slip out early (red); on `close` a lid shuts. | `leak`, `close`, `x` `y` `w` `h`, `every`, `speed` |
| `glass-two-people` | **Studio, close framing:** a cold stranger and a warm known customer on both sides of the head; `same` = the same message to both, `wrong` = it does not fit the stranger. | `at`, `labels`, `same`, `wrong` |
| `glass-radar` | **Studio, close framing:** prospecting — a radar finds new (cold) people; `exclude` pushes out the ones who know you; `enter` = one walks in and warms up. | `exclude`, `enter`, `label` |
| `glass-return` | **Studio, close framing:** retargeting — each follow-up (ad, reminder, answer) reaches one person on its word and warms them. | `at`, `icons`, `solve`, `label` |
| `glass-link` | **Studio, close framing:** two teams joined by a line behind the head; `pulses` flash them in turn as each speaks. | `at`, `labels`, `link`, `pulses` |
| `glass-stages` | **Studio, close framing:** a person walks down 3 stages, cold → warm. | `at`, `labels`, `all` |
| `glass-rebuild` | **Studio:** textbook funnel stacks slab by slab, doubts, then rebuilds into your own order with new labels. | `at`, `labels`, `close`, `ask`, `remix`, `own`, `ownAt` |
| `glass-pressure` | **Studio:** ad-pressure dial (trembles high, calms low) + customer receiving ads behind your head, stage names and durations. | `at`, `levels`, `names`, `durs`, `dursAt`, `count`, `leave`, `next` |
| `glass-follow` | **Studio:** abandoned cart follows the person behind your head and peeks out. | `add`, `leave`, `behind`, `talk` |
| `glass-direct` | **Studio:** the direct jump to the sale snaps red; stepping stones get him there. | `goal`, `jump`, `hard`, `steps`, `flow`, `labels` |
| `glass-pulse` | **Studio:** ads play/pause button + sales heartbeat behind your head; pause flattens it and pressing play does not bring it back. | `pause`, `resume`, `dead`, `label`, `deadLabel` |
| `glass-drain` | **Studio:** glass funnel full of light with people dropping in; empties a step per word, then refills slowly. | `run`, `stop`, `drops`, `refill`, `eyes`, `eyesEnd` |
| `glass-toggle` | **Studio:** ON switch that springs back whenever something tries to turn it off. | `tries`, `off`, `label` |
| `glass-circle` | **Studio:** the customer ring behind your head draws, restarts from zero, or cracks and falls dark. | `draw`, `restart`, `slow`, `break`, `n` |
| `glass-content` | **Studio:** marketing card (magnet) vs selling card (price tag); pick one, or give each its customer. | `at`, `pick`, `pull`, `assign`, `labels`, `who` |
| `glass-gate` | **Studio:** Prospecting / Retargeting circles; old customers leave the first behind your head, one tries to return and bounces. | `mark`, `out`, `back`, `left`, `warm` |
| `glass-angles` | **Studio:** icon cards pop on alternating sides per word; `swing` pulses right/left in turn. | `at`, `icons`, `labels`, `swing` |
| `glass-weight` | **Studio:** ordinary hook = balloon drifting off, heavy hook = kettlebell dropping. | `light`, `heavy`, `labels` |
| `glass-conveyor` | **Studio:** content production line; ads ride a belt behind your head and the counter climbs. | `countAt`, `countTo`, `n1`, `n2`, `unit`, `unitAt` |
| `glass-factory` | **Studio:** hook × body × CTA decks; every `mix` word snaps a new ad together, then the total climbs. | `at`, `counts`, `labels`, `mix`, `total`, `totalTo` |
| `glass-strength` | **Studio:** three glass bars fill on their words, then tick. | `at`, `labels`, `ok` |
| `glass-team` | **Studio:** a heavy production block on one person, then the team lifts it. | `hard`, `team`, `label` |
| `glass-winner` | **Studio:** test many ads, keep the winner, copy it on the other side. | `test`, `win`, `copy` |
| `glass-calendar` | **Studio glass:** a long period — a glass calendar flips its month pages from the first month to the last. | `months` (\|), `at` (start \| end), `label`, `x` `y` `w`, `color` |
| `tier-list` | Classic creator tier list (pastel S-D tiles, charcoal bars, white items) under the chin; items drop in every 4 frames, rows nudge as they land, status rolls to "Ranked". | `text` (topic), `S` `A` `B` `C` `D` (items with `\|`), `logos` (folder; file names = items) |

### Type and captions
| fx | What happens | Options |
|---|---|---|
| `text-behind` | A huge condensed word rises out from behind the body, focusing, holds behind the head with a slow lift, sinks back (or `exit: blow`). | `text`, `color`, `height`, `y`, `exit` |
| `backdrop-word` | A giant word drops in behind you letter by letter, with motion blur, and stays still while the camera moves. | `text`, `color`, `font` (anton \| bold \| serif), `width`, `y` |
| `kinetic-caption` | Words land one at a time, each focusing up from a blur. Big words are condensed caps (editorial) or heavy tight sans (podcast); `_underscored_` words are the small voice (a script, or small white). At `y: top` the last line straddles the top of your head and sits behind you; lower down it is in front and keeps its size through a punch-in. Leaves by `drop` (falls out with vertical motion blur) or `blow` (grows past the camera, going soft). | `text` (`_If you want your_ / CONTENT`), `style` (editorial \| podcast), `y` (top \| chest \| low \| 0-1), `layer`, `times` (clip seconds per word from `fcm words`), `rate` (4 frames), `size`, `color`, `exit`, `exit_dur` |

### Camera, light and look
| fx | What happens | Options |
|---|---|---|
| `lean-in` (`punch-in`) | The hard punch on one word: in over 5 frames with camera motion blur while the room and the words behind you go soft (`dof`), a slow creep while it holds, out over 6 frames. | `zoom`, `parallax`, `dof`, `in`, `out` |
| `slow-push` | A slow cinematic push-in while the room melts out of focus; real parallax on a still camera. | `zoom`, `blur`, `parallax` |
| `spotlight` | The lights go down, you stay lit with a warm rim, an optional glowing word behind you. | `text`, `color`, `push` |
| `color-grade` | Flat LOG look; a line of light wipes across leaving a cinematic teal/warm grade; Before / After pills ride the line. | - |
| `grade` | A colour grade on the room and you, with a vignette. | `grade` (moody \| bw \| warm \| cool \| pop) |
| `locked-on` | Corner brackets snap onto your face, a tag and a readout, and the camera follows you. It uses page chrome the director's rules list under "never ship": use it when the user asks for it. | `zoom`, `text`, `color` |

### 3D and depth
| fx | What happens | Options |
|---|---|---|
| `prop-3d` | A modelled prop (Blender GLB) lands beside your head (the side with more room; under the chin when neither fits) from oversize, turning into place, sways or spins while it holds, and drops out with motion blur. Lit by the studio environment plus a key light from the room's side, with a soft shadow. A clock's hands sweep `hours` and land exactly on the new time; a phone shows `image` (the real screenshot) on its screen, unlit so the UI reads true. | `model` (`trophy` \| `clock` \| `coin` \| `phone` \| `check` \| `x` \| a name in `<job>/models/` \| a `.glb` path), `side` (auto \| left \| right \| chin), `size`, `y`, `layer` (front \| behind), `spin` (deg/s; 0 = sway), `sway`, `tilt`, `light` (left \| right), `key`, `hours`, `time` (10:10), `image` |
| `carousel-spin` | Your reels spin around you in a real 3D carousel (Three.js), the front cards passing under your chin, then settle. | `images` (folder), `count`, `size`, `radius`, `tilt`, `turns`, `dof` |
| `orbit` | Your reels orbit your head in 3D: behind you at the top, in front at the bottom. | `images` (folder), `count`, `size`, `speed`, `tilt` |

### People, openers and framing
| fx | What happens | Options |
|---|---|---|
| `freeze-frame` | Shot freezes with a 4 % pop, room greys over 12 frames, white sticker outline + name tag, slow push while frozen, then lets go. | `name`, `role`, `flash` (0/1) |
| `name-tag` | Lower third: an outlined pill open on the left edge, name + role, slides in from the left focusing, slides back out. | `name`, `role`, `y` |
| `silhouette-intro` | The first few frames show you as a flat cream silhouette over the real room, then the footage cuts in. Put it at 0. | `frames` (4), `color` |
| `window-cards` | Retro desktop windows showing your reels (`thumbs/` or `images`) slide in under the chin like a conveyor; a cursor flies in and clicks one; it grows to the centre while the others leave; all drop out. | `images`, `count` (4), `pick` (2), `grow`, `title`, `titles` |
| `bottom-fade` | The bottom of the frame fades to dark (over you, under the captions: list it before them), optional soft room. | `amount`, `from`, `soft` |

Combining them: run `$FCM words <job>` and pass each caption's word starts as `times`, so every word lands on the voice. Chest
captions, `window-cards`, `tier-list` and chin props share the band under the chin: don't overlap them in time. Yellow editorial
captions want a darker wall; on a light wall pass `color` (or use `style: podcast` with `color: "#ffffff"`). Put camera effects
first in the plan; don't stack a full-width word with a big push.

## Intro: ChatRender, and the Outro
**ChatRender** (~2.4 s) opens any render with the chat beat of the studied "36 effects" reel (`references/instagram/De7JFJdo4KX.mp4`,
local only): a warm dark chat (menu, a Chat / Code toggle, compose), the clip attached in the "Reply to Claude..." box. "/"
opens a command card, "e" is typed and the card tapped to autocomplete `/effects`, two letters of the effect are typed and
tapped to complete it; the command turns orange once recognised; letter keys pop a magnified balloon and the predictive bar
quotes the word. Send: the keyboard drops, the clip and the orange command go up as the sent message, "Editing with
<effect>..." spins beside a small `SPED UP` tag, and a big 9:16 tile of orange specks fills into a mosaic that resolves into
the clip. The clip **plays inside the tile** from that frame on, the tile grows to fill the screen, and the film carries on
from there (nothing plays twice).
```json
{"intro": {"command": "/effects kallaway-split", "description": "your numbers rise as a chart above you"},
 "effects": [{"fx": "kallaway-split", "start": 0.2, "end": 4.2}]}
```
- `intro` takes `command` (default `/effects <first effect>`), `description` (the effect's card line), `base` (the
  `/effects` card line, default "N video effects for your clips"), `tag` (`SPED UP`, `""` for none), `placeholder` and
  `seconds` (2.4; every beat stretches to match). `"intro": true` or `fcm render ... --intro` uses the defaults.
- With an intro, `--range 0.2-4.4` picks the part of the clip that follows it; start it where the first effect starts.
  `fcm check` adds stills of the intro's beats (`i0.6` is 0.6 s into the intro).
- Its message box and keyboard sit in the bottom platform zone by design: it is a phone screen, not an overlay.

**Outro** (~4.4 s) ends a reel on the comment keyword: the viewer's comment ("claude") is the sent message, Claude answers
word by word ("Comment “claude” and I'll send you all N effects"), a dot tile resolves into a grid of every effect segment
playing, which fills the screen under a "Comment “claude”" headline with an orange "to get all N effects" pill; a comment box
then types the keyword and posts it, and a heart lands. A plan with `"outro"` renders it:
```json
{"outro": {"segments": ["1_kallaway-split.mp4", "..."], "labels": ["kallaway-split", "..."], "keyword": "claude", "count": 22, "skip": 60}}
```
`segments` are rendered effect MP4s (paths relative to the plan), `skip` the frames to skip into each (its chat intro), `count`
what the DM really sends. A full reel = one render per effect with its intro, then the outro, joined with hard cuts
(`ffmpeg -f concat`); see `examples/reel/run.sh`. Components: `remotion/src/intro/ChatRender.tsx`, `remotion/src/intro/Outro.tsx`,
`remotion/src/Film.tsx`.

## Rules (read `docs/director.md` and `docs/motion-rules.md` before changing or adding an effect)
- **Never cover the face.** Cards go beside the head or below the chin; front layers that could cross it use `faceGuard`.
- **Platform zones** (1080 × 1920): nothing in y 0-250 or 1536-1920, nothing at x > 940 for y 864-1536. Panels under the chin
  shrink to fit (to ~0.72) instead of entering the caption zone. A face that sits low in the frame leaves little room under the
  chin: say so, and suggest framing with the eyes at about a third of the height next time.
- **Real numbers.** The defaults (1,204 → 412K, the AI-tools tier list) are examples. Ask for the user's real numbers; if they
  have none, mark the numbers as examples on screen or in the caption.
- **Motion**: entries do most of their travel in the first 4-8 frames, exits ease in; things arrive by moving, unmasking or
  focusing, almost never by fading; one visible spring per film (the freeze-frame pop); no light flashes; every hold keeps one
  living thing.
- Visuals only: sound effects and captions are added elsewhere (CapCut, or reelmaxxing's captions).

## Adding an effect
An effect is an `FxDef` in `remotion/src/effects/` (see `lib/core.ts`): optional `camera`, `room` / `person` / `world` CSS
filters, `Behind` / `Front` / `Screen` components, `freeze`, `sticker`, `personScale`, `split`, `card` + `Backdrop` (shrink the shot into a card over a set), `cameraBlur`, `depth`.
Every component is a pure function of `c.t` (seconds into the effect) and `c.face`; use `specFrame(c, N)` to write timings in
30 fps frames of an N-frame reference. 3D goes through `lib/three.tsx`: `PixelCanvas` (z = 0 is the frame in pixels, `at()` places
things), `roundedBox`, `usePainted` / `textCanvas`, and for Blender models `useGLB` + `useFitted` (+ `useMeshTexture` / `cover` for
an image on a named mesh); `effects/Prop3D.tsx` is the worked example. Use `useTimeline` (GSAP built paused, seeked per frame) or `e()` / `fr()` eases - never
a timeline that plays on its own clock, never `Math.random()` without a seed. Register it in `effects/index.tsx`, run
`npx tsc --noEmit` in `remotion/`, then check stills.

## Checking the cut-out
```bash
ffmpeg -v error -y -ss 2 -c:v libvpx-vp9 -i <job>/person.webm -frames:v 1 /tmp/p.png
ffmpeg -v error -y -f lavfi -i color=c=0xff3366:s=1080x1920 -i /tmp/p.png -filter_complex overlay -frames:v 1 /tmp/matte.jpg
```
Hair edges should be clean and props the person holds (a mic) kept. If it is soft or flickers, re-track with
`--matte mediapipe` to compare, or improve the light on the next shoot.

## Credits and licences
Based on [claude-video-effects](https://github.com/Vibha-Ramprakash/claude-video-effects) by Vibha Ramprakash
(@vibha.in.progress, MIT): the idea, many effect concepts and names, and the ChatRender / ending look. Keep this credit.
Face: OpenCV YuNet (MIT). Cut-out: RobustVideoMatting (GPL-3.0, downloaded at setup, not bundled) or MediaPipe Selfie
Segmenter (Apache 2.0). Fonts via @remotion/google-fonts (OFL). Remotion is free for individuals and companies of up to 3
people; larger teams need a Remotion company licence. GSAP and Three.js are free. Blender and the `bpy` module are GPL; they are only run as tools, and the props you make with them are
yours. The built-in props in `props/` were made with `scripts/blender/props.py` and are MIT like the rest of this skill's code.
