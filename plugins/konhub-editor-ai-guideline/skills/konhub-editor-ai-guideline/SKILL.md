---
name: konhub-editor-ai-guideline
description: "Personal Guideline for Konhub Editor AI (starter, not filled yet). Use at the start of any video edit with konhub-editor-ai, or when the user wants to set, show or update their editing taste, brand identity, fonts, caption style or reference videos."
---

# Konhub Editor AI — Guideline (starter)

This starter has no taste or identity in it yet. Each user gets their own filled copy with the same plugin name.

## First run (no filled Guideline yet)
1. Check whether one already exists: `python3 <konhub-editor-ai>/skills/konhub-editor-ai/scripts/guideline.py show`.
2. If none, ask the user **once**, with AskUserQuestion, at most 3–4 questions taken from `guideline.py questions` (identity/brand, font, caption style, editing intensity). Use the editor's own route instructions for everything else.
3. Build it:
   `guideline.py init <slug> --name "<name>" --answers answers.json [--profile rules.md]`, then
   `guideline.py package <slug>`, which writes `/tmp/konhub-editor-ai-guideline.plugin`. Send that file to the user. If they add it, it replaces this starter under the same name.
4. Machine values go in `identity.json → engine`, and `reel.py config` applies them automatically: `font`, `caption.style`, `sfxGain`, `colors`.

## Keeping it current
- Every time the user corrects an edit or states a preference, record it with `guideline.py learn <slug> "<rule>" --from user`. Do not wait to be asked.
- Reference videos of any type go in with `guideline.py refs add <slug> <file|url> --type reel|podcast|montage|motion|youtube|ad --note "why"`. Then run `refs digest <slug>`.
- After any change, run `package` again and send the new file.
