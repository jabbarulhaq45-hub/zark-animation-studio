---
name: zark-animation-studio
description: Develop and coordinate original Zark TV animated features of 80–90 minutes using 2D, 3D or hybrid animation. Use for studio setup, 40 named production roles, story development, screenplays, character and visual consistency, storyboards, animatics, Blender assets and shots, voice matching, music, sound, editing, quality review and resuming saved film projects. Keep this feature workflow separate from short Roblox episodes.
---

# Zark Animation Studio

## Version 4 control entry points

Read [v4-controls.md](references/v4-controls.md) before setup, approvals, queue execution or audio calls. Preserve all 40 role identities and the 18 stages. Use `scripts/control.py` for new production setup after owner-selected project/tools/cache/backup paths. Use `scripts/scheduler.py` for guarded jobs and `scripts/software.py` for per-host readiness. Use `scripts/audio.py` only for audio/account/task MCP tools. The legacy `studio.py` commands remain available for compatibility and structural checks; they are not a replacement for the v4 workflow.

Owner must approve the brief, screenplay, storyboard, animatic/designs, representative finished sample and final master/publication at their gates. Record actual owner decisions, never inferred approval or model self-approval. Explicit owner authorization is needed before setup creates production folders.

## Preserve the production agreement

- Target an **80–90 minute feature** unless the user changes it. Treat a short quality test as a sample of the feature, never a replacement for it.
- Reply in English for planning. Accept story ideas in Urdu, Hindi or English; record the film dialogue language separately.
- Make final visuals through drawn, modeled, rigged and keyframed animation. Restrict generative media to voices, music and SFX. Use editable conventional drawing for storyboards; do not generate visual media. Keep AI assistance to writing text and authorized voice/music/SFX generation.
- Create original characters and stories. Learn methods from references rather than copying their characters or plots.
- Treat 40 names as department responsibilities, not 40 installed workers. Delegate bounded tasks when the host supports agents and authorization covers it; otherwise work sequentially. Never claim parallel work that is not running.
- Preserve existing user authorization and continue reversible work within scope. Ask only for a decision/access that actually blocks dependent work or a consequential action not already authorized.

## Start or resume

1. Locate the active film and read production.json, STATUS.md and the latest decision record. Resolve ambiguity only if context does not identify the film.
2. For new production setup first enumerate available storage with control.py, obtain owner-selected separate paths, show the plan and use setup only after path confirmation. Preserve an existing project layout and save supplied ideas. Use legacy init below only for explicitly scoped disposable technical fixtures, not first-run production setup.

   ```bash
   python scripts/studio.py init --project /absolute/path/to/film --title "Working title" --mode hybrid
   python scripts/studio.py doctor --project /absolute/path/to/film
   python scripts/studio.py status --project /absolute/path/to/film
   ```

3. Read [production.md](references/production.md) for dependencies, schemas and QC, and [team.json](references/team.json) for all 40 duties and handoffs. Use `python scripts/studio.py team` or `tasks --stage 6` for compact assignment lists.
4. Distinguish the user's laptop from the actual execution host. A skill provides instructions/helpers; it does not grant computer access, install applications, buy audio credits or enable unattended work. Report actual access and tested capabilities.
5. Start story/design work without an API key. Reserve final dialogue and synchronization for tested provider access or supplied audio. Read [audio.md](references/audio.md) before integration or generation.
6. Read [consistency.md](references/consistency.md) before approving designs or making shots. Use [reference-lessons.md](references/reference-lessons.md) for the studied screenplay and animation methods.

## Execute and preserve progress

- Use stable IDs for characters, costumes, environments, props, dialogue, scenes and shots. Preserve approved source files and version revisions. Record output paths, versions, decisions, validation evidence and next owners in handoffs.
- Update production.json and STATUS.md after meaningful work. Track blockers and downstream shots affected by changed assets or audio. Save completed deliverables according to the host's storage rules; keep production assets outside the installed skill.
- Give delegated tasks a role, objective, approved inputs/versions, constraints, output path and review criteria. Allocate separate files/shots to avoid conflicting edits. Have one coordinator merge results and an independent reviewer assess material quality.
- Keep writing, designs, boards and editorial iterative. Do not wait for every asset to be final before testing an animatic.
- Record draft/reviewed/approved/needs_changes/blocked states with the decision maker. Never approve an uninspected image, unheard audio or unplayed animation. Reuse approved direction without requiring another approval for routine implementation.

## Produce and check

- Write performable action and dialogue, then numbered black-and-white boards and a timed animatic. A shot may need several panels; boards do not represent every rendered frame.
- Establish design references, voice identities and one representative finished scene before scaling production. Record exactly what each test proves and what remains untested.
- Use approved audio for acting timing. Animate intent, body, eyes, expressions and listening reactions as well as phoneme/viseme mouth shapes. Review actual motion in context.
- Reuse approved assets/model sheets to preserve faces, costumes, proportions, palette and materials. Use perspective, focus and lighting to support the story. More blur, polygons or fps do not automatically improve quality.
- Default to 1920×1080 at 24 fps as an editable planning choice, not a claim about reference-film settings. Maintain one timebase and explicit frame ranges.
- Run `python scripts/studio.py validate --project /absolute/path/to/film` for structural checks. These cannot certify artistic quality. Use the motion/audio/editorial checks in production.md.
- Audit existing Blender scenes with the read-only helper:

   ```bash
   blender -b /absolute/path/to/shot.blend --python scripts/blender_scene_audit.py -- --output /absolute/path/to/audit.json
   ```

  This reads scene settings and does not fix rigs or render films. Inspect unfamiliar assets and apply available host restrictions for external scripts/add-ons.
- Benchmark representative scenes on the actual render machine. Estimate creative labor separately from render time and provider costs. State revision assumptions; never promise Disney-quality output or an unmeasured feature deadline.

## Report

Lead with the actual artifact/result, current stage, evidence, blocker and next task. Distinguish templates, drafts, renders and inspected final output. State whether laptop control, APIs, visual quality and cross-host compatibility were actually tested.
