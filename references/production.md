# Production stages and handoffs

## Contents

- Stage order
- Records and delegation
- Script, boards and animatic
- Shot production and quality
- Manifest schema and helper commands

## Stage order

Stages overlap. Editorial begins with the animatic. Ezra manages assets, Nadia continuity, Layla sources/permissions and Amin review throughout. Translate modeling/rigging tasks into drawing or cutout construction for 2D; mark unused tasks not applicable with a reason.

| Stage | Work and output | Primary owners | Dependency |
| --- | --- | --- | --- |
| 01 | Brief, delivery targets, environment and project setup | Zara, Ayaan, Ezra, Hadi, Amin | Existing instructions |
| 02 | Premise, character goals, conflict, ending and treatment | Sami, Rumi, Zain | Story idea |
| 03 | Screenplay, scene/dialogue IDs and continuity | Sami, Rumi, Nadia, Liam | Treatment direction |
| 04 | Character, costume, environment and look exploration | Nora, Maya, Omar, Amal, Noor, Aria | Story and setting |
| 05 | Boards, poses, framing, screen direction and camera intent | Rafi, Kai | Script and exploratory designs |
| 06 | Timed animatic, temporary audio, revisions and effects feasibility | Iris, Ayaan, Rehan, Fahad, Musa, Echo | Script and boards |
| 07 | Assets, rigs, surface/deformation tests and representative finished sample | Dani, Faris, Umair, Lina, Yara, Sana, Arman, Jude, Hadi, Ava | Stable designs; tests may start earlier |
| 08 | Final voice identity, performances and measured dialogue cues | Liam, Sara, Echo | Stable lines and tested provider or recordings |
| 09 | Layout, lenses, focus, crowds and traffic routes | Kai, Rehan, Bilal | Animatic and usable assets |
| 10 | Body/face acting, lips, contacts and listening reactions | Rayan, Sara, Bilal, Jude | Layout, rigs/designs and approved audio |
| 11 | Hair/cloth motion and effects caches | Zoya, Fahad, Jude | Stable shot timing/animation |
| 12 | Lighting, material integration and render tests | Noor, Lina, Hadi | Assets, motion and caches |
| 13 | Rendered sequences/passes and failed-frame recovery | Hadi | Inspected setup |
| 14 | Composite and color-matched finished shots | Ava, Aria | Render passes |
| 15 | Picture assembly, titles, credits and edit tracking | Iris | Current shot assembly |
| 16 | Score, SFX, dialogue edit, mix and stems | Musa, Echo, Liam | Stable picture; theme work starts earlier |
| 17 | QC corrections, subtitles, masters and archive | Amin, Nadia, Rida, Adam | Inspected picture/audio |
| 18 | Release materials and authorized publication | Zed, Layla, Zara | Delivery package and release authorization |

## Records and delegation

Use production.json for structured state and STATUS.md for the next-session handoff. Each task needs id, owner, stage, status, input/output paths, blockers and next action. Review statuses are draft, reviewed, approved, needs_changes or blocked. Tasks also use todo, in_progress and done.

Assign concrete work, not an instruction for all 40 roles to independently remake the film. Supply approved references, constraints, files, output location and review criteria. Do not create pretend chat accounts or imply all roles are concurrently staffed. Hand off actual artifacts, evidence, decisions, limitations and the next owner. Do not expose secrets in handoffs or screenshots.

## Script, boards and animatic

Write an original premise, goal, opposing force and ending, then develop sequences through choices and consequences. Give characters distinctive behavior under pressure and an emotional journey. Mix action, humor, tension and quiet moments as the story requires. Do not pad duration with arbitrary dialogue counts.

Use scene headings, concise present-tense visible action, character names and dialogue. Separate performance notes from spoken lines. Include crucial viewpoint/reveal instructions where meaning requires them; develop detailed coverage in boards/layout. Page count alone cannot guarantee animation runtime.

Each board needs scene/shot/panel IDs, script beat, composition, poses, expressions, movement/camera notes and audio references. Use multiple panels for important changes within one shot. Keep initial sketches readable and black-and-white. Apply a requested 20–25-image review cap to the requested reference breakdown, not to an entire feature's necessary panel count.

Edit boards with temporary dialogue/sound and intentional pauses. Measure the animatic, then revise script, boards and timing together. Check geography, story clarity, emotion, readable action and pacing. A roughly timed animatic is not final lip sync. Flag dialogue changes that invalidate downstream work.

## Shot production and quality

For 2D, plan rough keys, breakdowns/in-betweens, cleanup, colors, shadows and compositing. For cutouts, define usable views and deformation limits. For 3D, plan meshes, topology, UVs/materials, rigs, layout, blocking, refined animation, simulations, lights and comp. Test perspective, line treatment, shadows and lighting in hybrid scenes.

Do not substitute camera zooms on stills for character animation. Review weight, arcs, overlaps, contacts, sliding feet, hands, eye lines, expressions and phoneme transitions. Give crowds and vehicles varied timing and plausible paths. Keep important background action readable when using depth of field. Review motion through played previews, not only stills.

Complete a representative 30–60 second sample with two speaking characters, movement/turns, environment depth and relevant effects. Add cloth, hair, crowds or complex action tests when the story requires them. Record actual work time, revisions, render seconds/frame, settings, machine and memory. Separate creative labor from rendering. Estimate render time from frame count × measured seconds/frame ÷ usable capacity, with failures/revisions explicitly stated. Do not extrapolate one empty scene into a feature schedule or assume linear gains from more agents.

Inspect missing/duplicate frames, artifacts, intersections, continuity, exposure/color mismatch, blur, credits, audio sync, clipping, intelligibility and music balance. Use ffprobe for duration, fps, resolution and audio streams, then play representative scenes and joins. Final full-film approval requires full-film review; disclose spot-check scope when that is all that occurred. Preserve source projects, masters, subtitles, stems and source/license records. Spending or publication follows existing authorization and actual cost limits.

## Manifest schema and helper commands

The helper creates department folders, a copy of the 40-role register and a starter manifest. It does not generate drawings, models or finished animation. Use init only for a new folder. doctor reports installed command-line tools on the current host; it does not inspect the user's laptop remotely or install applications. fingerprint prints a file hash for registration. validate performs structural checks only.

Project fields: schema_version, studio, title, mode (2d/3d/hybrid), target_minutes [80,90], fps (positive integer), resolution [width,height], edit_locked, current_stage (1–18), stages, assets, voices, dialogue, shots, tasks.

Asset record: id, version, path (project-relative), sha256, status. Retain old immutable versions and use an explicit new version for intentional changes. Identity is (id, version).

Voice record: character_id, provider, voice_id, configuration_version, status. Never include credential values. Store provider settings separately without secrets; keep accepted audio.

Dialogue record: id, character_id, audio_path (project-relative), duration_seconds (measured), status. A draft cue may have no audio; final approved cues need an existing WAV file, a measured positive duration and an approved mapped voice identity. For other audio formats first create a working WAV for measurement. Keep original provider audio separately.

Shot record: id, scene_id, duration_frames (positive integer), asset_refs [{id,version}], dialogue_ids, status. Approved shots may reference only approved assets and dialogue.

Set edit_locked only for a complete feature assembly. Validation then checks shot frames total 80–90 minutes; a shorter unfinished sample is allowed. Track cue placements and animation review in department files; the structural checker does not certify semantic quality or synchronization.

Examples:

```bash
python scripts/studio.py tasks --stage 6
python scripts/studio.py fingerprint --file /absolute/path/to/asset.blend
python scripts/studio.py validate --project /absolute/path/to/film
```
