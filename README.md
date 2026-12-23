# Zark Animation Studio

![Zark Animation Studio — 40 named roles, 18 production stages, 80–90 minute film plan](docs/presentation/studio-overview.svg)

**Organize an original animated film from story to delivery.** Zark Animation Studio is an agent skill and production-helper package for an **80–90 minute 2D, 3D or hybrid movie**. It gives your local agent a workflow, 40 named role definitions, handoffs, consistency rules and project checks.

**Visual presentation below:** original character and scene examples built in Blender for this README. They illustrate the production workflow; the installed skill does not automatically supply finished movie characters or these results from a story prompt.

## 1. Character design and consistency

![Original courier-ant character: front, three-quarter, side and back views of the same editable model, with a fixed material palette](docs/presentation/character-design.png)

A film uses one approved character design across shots: face, proportions, costume, colors and asset version. The example above shows **the same Blender model**, photographed from four cameras. Zark's records help track the approved asset; the artist or production agent still builds and inspects it.

## 2. Shot planning and camera presentation

![Three camera studies: wide establishing view, medium character view and close-up in a miniature garden](docs/presentation/shot-layout.png)

Plan what the audience sees before producing every shot. This example compares **wide, medium and close views** of one scene. It is a camera-layout study made from actual renders, not a hand-drawn storyboard or finished animated sequence.

## 3. A rendered scene example

![Original Blender illustration of a courier ant with an orange scarf and green satchel in a miniature garden, using materials, lighting and camera depth of field](docs/presentation/scene-result.png)

This is a **real conventional Blender render created for this documentation**, with editable geometry, materials, lighting and camera depth of field. [The construction script and provenance are included](docs/presentation/README.md). It demonstrates a possible visual direction, not Disney-level production quality, an approved film asset, a production rig, animation smoothness or lip-sync performance.

## 4. How the production is organized

![Story and script, design and boards, assets and sample, shot production, edit and audio, quality control and delivery](docs/presentation/production-workflow.svg)

| What you want | What the skill helps manage | Production output to create and inspect |
| --- | --- | --- |
| An original story | Development order and writing handoffs | Treatment and screenplay |
| Consistent characters | Design, costume, palette and asset records | Character sheets and reusable editable assets |
| Clear presentation | Shot breakdowns and camera/board instructions | Storyboard, camera layout and animatic |
| Acting and animation | Department handoffs and shot dependencies | Tested rigs, poses, expressions and animation |
| Voices, music and SFX | Voice identity, audio records and timing checks; v4 adds audio adapter code | Listened audio, mouth animation and final mix |
| A finished film | Editing, continuity, QC and delivery workflow | Approved master and release package |

**AI-generated media is limited to voiceover, background music and sound effects.** Visuals follow conventional drawing, modeling, rigging and animation workflows. Forty roles are definitions and responsibilities, not forty independent employees already running on your PC.

## Current package and actual validation

The stable `main` implementation provides project scaffolding, role routing, asset/reference checks, measured WAV-duration and locked-runtime checks, and a read-only Blender scene audit. The documentation examples above are new illustrations; they are not bundled finished-film capabilities.

The **v4 review branch** adds storage confirmation, versioned approvals, a serial workload queue, available hardware telemetry, software readiness reports and an audio-only OpenSpeaker MCP adapter. [Read the illustrated v4 guide](https://github.com/jabbarulhaq45-hub/zark-animation-studio/tree/feature/studio-v4) and [draft PR #1](https://github.com/jabbarulhaq45-hub/zark-animation-studio/pull/1).

[Recorded v4 validation](https://github.com/jabbarulhaq45-hub/zark-animation-studio/blob/feature/studio-v4/reports/v4_test_results.json) contains **21 passing automated tests** for controls and mocked audio. A separate small Blender save/reload/12-frame render and export rehearsal is [documented here](https://github.com/jabbarulhaq45-hub/zark-animation-studio/blob/feature/studio-v4/reports/v4_rehearsal.json). Neither establishes finished character quality, real dialogue or lip sync. Actual Windows laptop control, After Effects/CapCut integration and live audio-provider output still need testing.

## Install the v4 review version

1. Open Codex with local file and command access on your laptop. If needed, use the Windows option in the [official setup instructions](https://learn.chatgpt.com/docs/codex/cli).
2. Copy this message into Codex:

```text
Install this skill using your skill installer:

Repository:
https://github.com/jabbarulhaq45-hub/zark-animation-studio

Branch: feature/studio-v4
Skill folder: repository root

Install the complete folder, including scripts, references
and agents. Preserve any previous installation as a backup.
Do not install the older main branch or merge anything.

Read the README and audit report, run the included tests,
and report whether installation succeeded.
```

3. Run `/skills` and select **zark-animation-studio**, or mention `$zark-animation-studio`. Restart Codex if the update does not appear.
4. Send this startup message:

```text
$zark-animation-studio

Check my laptop and installed production tools.
Ask where I want project, tools, cache and backup folders.

Plan an 80–90 minute animated movie.
Use AI media only for voices, music and sound effects.
Wait for my story before developing the film.
Test each available integration and report missing ones.
```

For manual installation, keep the complete skill folder together. An example Codex location is `C:\Users\YOUR_NAME\.agents\skills\zark-animation-studio\SKILL.md`; Claude Code uses `~/.claude/skills/zark-animation-studio/SKILL.md` and `/zark-animation-studio`. See [Codex skills](https://learn.chatgpt.com/docs/build-skills) and [Claude Code skills](https://code.claude.com/docs/en/skills). Claude Code behavior remains untested for this package.

Installation loads instructions and helper scripts. It does not install all production software, grant unrestricted PC access or provide audio credits. Start by producing and reviewing a representative 30–60 second scene before scaling the feature.

## Read more

[Named team](references/team.json) · [Production records](references/production.md) · [Consistency rules](references/consistency.md) · [Audio notes](references/audio.md) · [Reference studies](references/reference-lessons.md) · [v4 audit](https://github.com/jabbarulhaq45-hub/zark-animation-studio/blob/feature/studio-v4/reports/v4_audit.md)

This homepage update changes documentation and its visual examples only. The v4 implementation remains in its review branch.
