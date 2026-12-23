# Zark Animation Studio

![Zark Animation Studio: 40 named role definitions, 18 production stages and an 80–90 minute film plan](docs/images/studio-overview.svg)

**A production workflow and agent skill for original 80–90 minute animated films.** Use it with a local coding agent to organize story development, coordinate 40 named roles, track approvals and assets, and run the included production helpers. It supports planning for **2D, 3D and hybrid animation**.

Final visuals follow an editable drawing, modeling, rigging and animation workflow. AI-generated media is restricted to **voiceover, background music and sound effects**. This version does not include a visual-generation service.

**You are viewing the v4 review branch.** [Review the changes](https://github.com/jabbarulhaq45-hub/zark-animation-studio/pull/1) · [Installation](#install-on-your-laptop) · [Actual result](#see-the-actual-test-result) · [Detailed controls](references/v4-controls.md)

## What can it help you do?

| Your need | What the package provides | What you still produce and review |
| --- | --- | --- |
| Turn an idea into a film plan | Story-to-delivery instructions, 18 stages and role handoffs | Original treatment, screenplay and creative decisions |
| Organize a studio team | 40 named role definitions with responsibilities, inputs and outputs | Tested deliverables from each role; these are not 40 independent running employees |
| Keep characters consistent | Asset versions, file hashes, costume/palette/voice records and continuity rules | Approved designs, reusable rigs and visual/listening checks |
| Keep shots and voices together | Shot records, audio-duration checks and timing guidance | Actual acting, mouth shapes and inspected lip sync |
| Manage project files | Explicit project/tools/cache/backup path planning and project scaffolding | Owner-selected storage and a confirmed setup |
| Control work on limited hardware | A saved serial job queue, available telemetry and resource admission checks | Local tool connections and tested commands on the real computer |
| Connect audio services | An audio-only OpenSpeaker MCP adapter with explicit paid-call scope and a submission ledger | Credentials, credits, a live connection test and listened output |
| Review progress | Versioned approval records, downstream invalidation and QC instructions | Real owner decisions and representative scene approval |

The package coordinates production and supplies helper code. It does not include finished film characters, a complete animation engine, unrestricted PC control or a guaranteed Disney-level result. Installing it does not automatically install or connect Blender, After Effects, CapCut or an audio service.

## How the workflow works

![Production workflow: story and script; design and boards; assets and a sample scene; shot production; edit and audio; quality control and delivery](docs/images/production-workflow.svg)

The agent reads the skill, checks available tools, routes the next task and saves handoffs. Your approved script, designs and animatic guide later work. Reusable assets and shot records support consistency; inspection decides whether the result actually looks and sounds right.

Start with a representative **30–60 second finished scene** before scaling the 80–90 minute feature. The diagram describes the production process; it does not mean every artistic step is automated.

## What files and results should you expect?

| Stage | Planned production deliverables | Included support |
| --- | --- | --- |
| Development | Brief, treatment, screenplay and shot breakdown | Workflow and role instructions |
| Preproduction | Character sheets, palette/costume records, storyboard and animatic | Consistency rules and approval tracking |
| Asset and shot work | Editable 2D sources or Blender models/rigs/scenes; shot previews | Asset/reference validation, queue and scene audit |
| Postproduction | Picture edit, dialogue, music, SFX and reviewed master | Audio adapter, duration/runtime checks and QC guidance |
| Delivery | Approved master, metadata and release package | Handoff instructions and publication gate |

These are **target deliverables of a production using the skill**, not finished files bundled with the download. Browse the [40-role register](references/role_registry.json) and [original named team](references/team.json) for responsibilities and handoffs.

## See the actual test result

![Actual Blender test: first and last frames of a rigged blue cube, rendered at 320 by 180 pixels over 12 frames at 24 fps. This is a technical fixture, not a finished character.](docs/images/technical-result.png)

This image comes from a real run of [`scripts/blender_rehearsal.py`](scripts/blender_rehearsal.py), reproduced on **23 December 2026** with Blender 4.3.2 on a Linux host. The script created a simple rigged cube, keyframed its rotation, saved and reopened the `.blend` file, and rendered 12 PNG frames. The first and last frames are shown above. Cycles CPU rendering used four samples with denoising disabled.

**What this proves:** the small fixture can save, reload, animate and render. **What it does not prove:** finished character design, cinematic quality, dialogue, lip sync or compatibility with your Windows laptop.

The [recorded v4 validation](reports/v4_test_results.json) contains **21 passing automated tests** for controls and mocked audio behavior, dated 17 December 2026. The [earlier engineering report](reports/v4_rehearsal.json) records a 0.5-second H.264/AAC test export using a test tone. A completed movie or live generated audio sample is not included.

## Install on your laptop

Use **Codex with local file and command access**, or Claude Code. A GitHub link alone does not connect your computer. This review version lives on **`feature/studio-v4`**; select that branch explicitly.

### 1. Open Codex

If needed, follow the Windows option in the [official Codex setup instructions](https://learn.chatgpt.com/docs/codex/cli). Sign in using an available supported method, such as ChatGPT sign-in.

### 2. Copy this installation message into Codex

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

### 3. Activate the installed skill

In Codex, run `/skills` and select **zark-animation-studio**, or mention `$zark-animation-studio`. If the update does not appear, restart Codex and check again. See the [official skill instructions](https://learn.chatgpt.com/docs/build-skills).

### 4. Copy this startup message

```text
$zark-animation-studio

Check my laptop and installed production tools.
Ask where I want project, tools, cache and backup folders.

Plan an 80–90 minute animated movie.
Use AI media only for voices, music and sound effects.
Wait for my story before developing the film.
Test each available integration and report missing ones.
```

Supply the story in the same conversation when ready. A voice API key is not required to begin story development. Keep credentials in the host secret store or environment, never in GitHub or ordinary project files.

### Manual installation or Claude Code

Download the complete source from this branch using **Code → Download ZIP**, then extract it. Keep `SKILL.md`, `scripts`, `references` and `agents` together. Copy the folder containing `SKILL.md` into the client's supported skill directory, preserving any previous version.

| Client | Example instruction-file location | Invocation |
| --- | --- | --- |
| Codex on Windows | `C:\Users\YOUR_NAME\.agents\skills\zark-animation-studio\SKILL.md` | `/skills` or `$zark-animation-studio` |
| Claude Code | `~/.claude/skills/zark-animation-studio/SKILL.md` | `/zark-animation-studio` |

On Windows, `~` normally means your user directory. Claude Code execution has not been tested for this package; verify local behavior against its [official skill documentation](https://code.claude.com/docs/en/skills).

## Run and verify the helpers

Use Python **3.10 or newer**. Run these commands from the source folder:

```bash
python -m unittest discover -s tests -v
python scripts/software.py
python scripts/studio.py team
```

For a real project, start with `scripts/control.py storage-plan` using four explicit paths, then confirmed `setup`. See [v4 controls](references/v4-controls.md) for the exact commands, approval gates, queue, audio configuration and rollback instructions. Keep production files outside the installed skill folder.

To reproduce the engineering image, use Blender and a new output folder:

```bash
blender -b --python scripts/blender_rehearsal.py -- --output /path/to/new-rehearsal-folder
```

This creates an editable `.blend` and twelve low-resolution test PNGs. Initialization refuses an existing output folder. To audit an existing shot without modifying it:

```bash
blender -b /path/to/shot.blend --python scripts/blender_scene_audit.py -- --output /path/to/new-audit.json
```

## Current limits and review status

- **Art and quality:** role definitions and checks support the workflow. Finished designs, rigs, acting and a representative scene still need production and review.
- **Local software:** Windows laptop control, After Effects/CapCut adapters, GUI installation and Kitsu/Flamenco deployment remain unverified or unimplemented. Detected software is not automatically marked ready.
- **Audio:** the adapter has mocked tests. No live voice, music or SFX generation has been verified. Its estimated-credit admission is not a provider-enforced billing cap.
- **Scheduling:** jobs normally run serially. Missing required metrics block heavy work. A checkpoint request does not guarantee an application's autosave or pause support.
- **Approvals:** approval records must reflect actual owner decisions. No creative approvals are supplied by this download.
- **GitHub:** v4 remains a draft review in [PR #1](https://github.com/jabbarulhaq45-hub/zark-animation-studio/pull/1); main and existing personal installations are unchanged. The publication-blocker paragraph in the earlier audit records a historical connector failure; the review branch was subsequently published through the browser.

Read the [implementation audit](reports/v4_audit.md), [change log](CHANGELOG.md), [software register](references/software_registry.json), [consistency rules](references/consistency.md) and [audio notes](references/audio.md) for details.

## References and image provenance

[Screenplay and animation-process references](references/reference-lessons.md) are linked for study. Their scripts, artwork and videos are not bundled.

The two SVG illustrations in this README are original diagrams made for this repository. The result image contains actual renders from the included conventional Blender fixture, with labels added for explanation. No AI-generated character art or third-party movie still is presented as an output of this tool.
