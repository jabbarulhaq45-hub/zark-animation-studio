# Version 4: production controls

Keep the existing 40 roles, 18 stages, project IDs and legacy files. Use the following workflow for new production. These controls coordinate work; they do not make every artistic role production-ready.

## First setup and storage

Ask the owner for **separate project, portable-tools, cache and backup paths on the actual machine**. Show accessible volumes and free capacity; never choose C: silently. A cloud audit describes that cloud host, not the owner's laptop. Existing layout mappings take priority over alternative folder examples in the PDF.

```bash
python scripts/control.py storage-plan --project /chosen/film --tools /chosen/tools --cache /chosen/cache --backup /other/backup --title "Working title" --mode hybrid > storage-plan.json
```

This is a read-only proposal. Show it to the owner before running:

```bash
python scripts/control.py setup --plan storage-plan.json --confirm-paths
```

The confirmation must originate from actual owner authorization. Setup rejects root/system/overlapping paths, preserves existing projects, and creates department explanations and studio_config.json. Confirm the physical independence of backups separately: four different folders may still be on the same physical device. No software installer is run. Windows system components may still require system-managed locations. A missing/remapped volume requires owner action; never silently redirect production to another drive.

## Owner approvals

Review actual artifacts before recording approval. The host must obtain the owner's decision; an agent must never manufacture it by supplying CLI flags. Filesystem records and hashes are audit evidence, not owner authentication or protection against a filesystem administrator.

Approval kinds: brief, script, storyboard, animatic, design, test-scene, final-master and publication. Each captures actual project-relative artifact hashes and prerequisite approval versions. Changes upstream invalidate dependent approvals.

```bash
python scripts/control.py gate check --project /chosen/film --stage 7
```

Only after the owner approves the referenced artifact:

```bash
python scripts/control.py gate approve --project /chosen/film --kind brief --artifact 00_production/brief.md --actor owner --owner-confirmed
```

Stage 2+ requires the brief; stage 5+ requires script approval; stage 7+ also requires storyboard, animatic and designs; stage 13+ additionally requires an approved representative test scene; stage 18 requires final-master and publication approval. Preserve these human gates in direct application work as well as queued jobs. The queue cannot police unrelated external programs or prevent an agent from ignoring its instructions.

## Software readiness

```bash
python scripts/software.py --output new-environment-report.json
```

The registry maps 40 roles to 25 candidate tools/services. Detection, installed-app metadata and version probes are separate from functional readiness. A detected executable is **UNTESTED**, not READY. Role outputs need their own reviewed smoke tests. Use optional `--check-urls` to check HTTP reachability; this does not validate installers, licensing or ownership. Install only within real host permissions and existing owner authorization; show exact source URLs and manual steps if an installer cannot run. Do not reinstall working software.

This version supplies discovery and honest readiness reports. It does not bundle working GUI adapters for every application, a Kitsu deployment, a Flamenco render farm, privileged installers or Windows desktop access. Verify each integration separately.

## Queue and telemetry

```bash
python scripts/scheduler.py status --project /chosen/film
python scripts/scheduler.py enqueue --project /chosen/film --id review-notes --stage 2 --weight light --argv-json '["python", "approved_project_script.py"]'
python scripts/scheduler.py run-next --project /chosen/film --dry-run
python scripts/scheduler.py run-next --project /chosen/film --execute
python scripts/scheduler.py pause --project /chosen/film
python scripts/scheduler.py resume --project /chosen/film
```

Review job arguments before enqueueing; never include API keys in them. The runner uses argument arrays without a shell and checks owner gates. Default execution is serial. Policy can admit at most one heavy plus one light task with sufficient telemetry, but this runner deliberately uses one supervisor lock, so its actual workers remain serial. Never describe that policy option as tested parallel rendering.

Telemetry uses available OS counters and optional nvidia-smi. Missing counters remain missing. Default admission limits: CPU 70%, RAM 80%, GPU 70%, VRAM 75%, 5 GiB free reserve; available temperature limits are configurable. The 80% RAM value follows the consolidated v4 directive over older 75% examples. Calibrate on the actual host. Heavy/overlap admission fails closed when required counters are absent; explicitly configure CPU-only jobs' required metrics rather than inventing GPU data.

During a supervised job, telemetry is logged at a default five-second cadence. Overload records a cooperative checkpoint request and prevents further admission. It does **not** kill, suspend or autosave an arbitrary renderer; that requires an application-specific checkpoint adapter. Preserve and manually reconcile stale locks/running jobs after a supervisor crash rather than blindly rerunning them. Queue pause stops new work and does not pretend to pause the operating-system process.

## Audio-only OpenSpeaker adapter

Official references checked: https://openspeaker.ai/mcp-server and https://openspeaker.ai/developers . AI33 is the earlier service name. The documented MCP endpoint is https://mcp.openspeaker.ai/mcp . Runtime discovery supplies real tool schemas; do not invent argument names or voice IDs. The provider's public REST guides differ on some legacy/v3 endpoints, so use discovered MCP schemas and verify live behavior before production.

```bash
python scripts/audio.py config
python scripts/audio.py connect-check
```

`config` is offline and contains no secret. Before connect-check, provide OPENSPEAKER_API_KEY or AI33_API_KEY through the host secret store/environment. It initializes MCP, discovers audio/account tools and reads credits; no media is generated. Do not put keys in source control or ordinary chat.

Paid calls require explicit --allow-paid, a positive finite --estimated-credits within --budget-remaining, and a fresh --ledger path. Pass --arguments-json only from the discovered schema. This is an **estimate-based admission check, not a guaranteed provider billing cap**. Cost-confirmation overrides are blocked. No automatic paid retries occur; an uncertain submission must be reconciled through task history before resubmission. Image-generation tools are filtered out and refused. Listen to auditions, keep voice identity/configuration versions and measure accepted audio before animation.

The adapter is tested with mocked MCP responses. No live credential, provider billing, generated voice, music/SFX quality or commercial usage entitlement has been tested in this update.

## Tests and technical rehearsal

```bash
python -m unittest discover -s tests -v
blender -b --factory-startup --python scripts/blender_rehearsal.py -- --output /new/disposable/rehearsal
```

The Blender fixture saves/reloads a simple rigged mesh and renders 12 frames at 320×180/24 fps. It is an engineering check, **not approved feature artwork, a storyboard or a cinematic quality sample**. Render it only in an explicitly disposable technical location. The real screenplay, storyboard, designs and representative finished scene still require owner review before production scales.

## Updates and rollback

Keep main unchanged until review. Current work is on feature/studio-v4; baseline is 0550a6d77e707d1bf847aceac8ad5c9fafd857d9, with backup/pre-v4-20261216 as the rollback branch. Never force-push or rewrite history. Existing projects are preserved; there is no automatic destructive migration. Inspect diffs, tests and host-specific blockers before an owner-approved merge. Personal installed-skill updates are a separate step after review; publishing this branch alone does not upgrade a laptop installation.
