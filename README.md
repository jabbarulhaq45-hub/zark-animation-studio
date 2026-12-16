# Zark Animation Studio

## Version 4 review branch

This branch adds storage confirmation, artifact approval gates, a resource-aware serial queue, software/role readiness registries, and an audio-only OpenSpeaker MCP adapter. **Main and existing personal installations are unchanged.** Start with [v4 controls](references/v4-controls.md), [audit and limitations](reports/v4_audit.md), and [test evidence](reports/v4_test_results.json).

For new production setup use `scripts/control.py storage-plan` and confirmed `setup`; legacy `studio.py init` remains for compatibility/disposable technical fixtures. No owner creative approvals are supplied by this repository. No Windows connection, live paid audio or complete 40-role artistic automation is claimed.

To install this review version, ask your local agent: “Install Zark Animation Studio from jabbarulhaq45-hub/zark-animation-studio, branch feature/studio-v4, using the repository root as the skill folder. Keep the previous installed version as a backup.” See the usual Codex/Claude locations below. This is a review update; do not merge main automatically.


A reusable agent skill for planning and coordinating **original 80–90 minute animated features** in 2D, 3D or a hybrid workflow.

The production agreement uses drawn, modeled, rigged and keyframed final visuals, with AI-generated media restricted to **voiceover, music and sound effects**. Storyboard concept generation requires an explicit request.

## What this version provides

- Forty named department roles, responsibilities, stage assignments and handoffs.
- An 18-stage workflow from story development to delivery.
- Character, costume, palette, asset-version, continuity and voice-identity rules.
- Project scaffolding, saved-state inspection and stage-based task lists.
- Structural checks for asset hashes, references, measured WAV duration and a locked feature's 80–90 minute running time.
- A read-only Blender scene-settings audit.

**This is a production coordinator and helper foundation.** It does not supply finished characters, production-ready rigs, an autonomous feature-animation engine, a connected voice-provider API, unrestricted computer control or a guarantee of artistic quality. Forty role definitions are not forty running employees.

## Install in Codex

Use a Codex client with local file and command execution. Ask its built-in installer:

```text
$skill-installer Install the skill from https://github.com/jabbarulhaq45-hub/zark-animation-studio
```

Then open `/skills` or mention `$zark-animation-studio` to verify it is available. Installation behavior depends on the client and workspace permissions. Installing a skill does not install Python, Blender or audio access.

For a manual local installation, copy the complete skill source folder into the documented user-skill location. On Windows, the resulting instruction file can be:

```text
C:\Users\YOUR_NAME\.agents\skills\zark-animation-studio\SKILL.md
```

Keep `scripts`, `references` and `agents` alongside `SKILL.md`; copying only the instruction file loses the helpers and team register.

Official instructions: [OpenAI skills](https://learn.chatgpt.com/docs/build-skills).

## Install in Claude Code

Copy the complete skill folder so the instruction file is at:

```text
~/.claude/skills/zark-animation-studio/SKILL.md
```

On Windows, `~` normally means your user directory. Invoke `/zark-animation-studio`. The standard skill instructions are portable, but this version has not been executed in Claude Code; verify paths, Python commands, tools and behavior there.

Official instructions: [Claude Code skills](https://code.claude.com/docs/en/skills).

## Start a film

Select the skill and provide the story idea. Example:

```text
Use Zark Animation Studio for my original 80–90 minute movie.
Use 2D and 3D animation, and AI-generated media only for voices,
music and sound effects. Check the actual tools and initialize
a new project. Use my story idea, load the department roles,
save progress and continue the next ready task.
```

The agent should work from the supplied idea rather than repeatedly request it. If none was supplied, project setup can proceed while story development waits. An audio API key is not required to write a treatment.

## Run the helpers directly

Requirements: Python 3.10 or newer. The project helper uses the standard library. Blender is needed only for the Blender audit. FFmpeg/FFprobe are optional tools reported by the environment checker. Commands below assume the repository is your current folder and `python` selects the intended interpreter.

```bash
python scripts/studio.py init --project /path/to/new-film --title "Working title" --mode hybrid
python scripts/studio.py doctor --project /path/to/new-film
python scripts/studio.py status --project /path/to/new-film
python scripts/studio.py team
python scripts/studio.py tasks --stage 6
python scripts/studio.py validate --project /path/to/new-film
```

Use a new project folder: initialization refuses to overwrite an existing path. Keep production files outside the installed skill. Project state lives in `production.json`, `STATUS.md` and department folders. See [production.md](references/production.md) for record schemas and handoffs.

Audit a Blender scene without modifying it:

```bash
blender -b /path/to/shot.blend --python scripts/blender_scene_audit.py -- --output /path/to/new-audit.json
```

The audit reads cameras, focus, frame rate, resolution and object inventory. It does not judge visual quality, fix rigs, render the movie or prove lip sync. Inspect unfamiliar project files before opening them with an application's scripting capabilities enabled.

## Production order

Brief and story → screenplay and design exploration → boards → animatic → reusable assets and a representative quality test → approved voices → layout and acting → effects, lighting and rendering → compositing, edit and sound → QC and delivery.

Stages overlap. Keep the 80–90 minute feature goal while first making a 30–60 second representative finished scene. Review actual moving pictures and listened audio before scaling the work.

## Consistency and sound

Reuse approved turnarounds, expression sheets, costumes, palette values, models, rigs, asset versions and voice settings. Hash checks detect changed bytes; they cannot decide whether a face looks correct. Voice identity must also be checked by listening.

Version 4 includes an audio-only MCP adapter tested with mocked responses; live provider behavior remains untested. Verify a provider's official API, access, models, pricing and usage terms before integrating it. Keep credentials in the host's secret store or environment, never in this repository or ordinary project files. Candidate providers mentioned in the instructions are not endorsements or preconfigured connections.

## Verification scope

The project helper was exercised with test fixtures for initialization, non-overwrite behavior, 40-role routing, asset hashes, file boundaries, WAV duration, shot dependencies and locked 80–90 minute runtime checks. The read-only audit ran with Blender 4.3.2 on a Linux cloud host. An independent trial initialized a hybrid feature project and made a story-development handoff without a voice API.

Windows laptop access, Claude Code execution, After Effects/CapCut integration, final character models, production animation, voice-provider output and feature-film quality have **not** been verified by these checks. Local app access and each integration must be tested on the actual machine.

## References

The package links to screenplay and animation-process references for study. It does not bundle their screenplays, artwork or videos. See [reference-lessons.md](references/reference-lessons.md) for sources and the limits of the research.
