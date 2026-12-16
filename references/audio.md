# Audio providers and credentials

The user mentioned ai33.pro / OpenSpeaker and Fish Audio as candidates. These are not configured integrations. Verify current official documentation, supported APIs/models, costs, output formats and usage terms before writing adapters. Website subscriptions and API entitlements can differ. Never invent endpoints, fields, available voices or prices.

Use supplied recordings when present. Generate/listen to auditions before bulk dialogue. If access is missing, continue writing, designs, boards and temporary timing; leave final generation/sync blocked on the exact missing resource.

Keep keys in the host's secret store or environment, never in skill files, manifests, logs, URLs, arguments or deliverables. Refer only to variable names such as ZARK_VOICE_API_KEY, ZARK_MUSIC_API_KEY and ZARK_SFX_API_KEY. Avoid requesting keys in ordinary chat; use the host's secure credential flow when available.

Version provider/model/voice/settings per character. Keep performance notes outside spoken text. Use stable dialogue IDs and short turns with intentional pauses. Preserve originals, working WAV copies, accepted takes and measured cue timings. Lock takes before final acting timing.

Once access exists, run one small scoped request, confirm valid audio, format/duration, voice identity, pronunciation and emotion by listening. Confirm credits/costs before large paid batches. Use bounded retries and a job ledger; do not repeat a possibly accepted billable submission without checking its status. Keep request IDs without secrets.

Implement adapters only for verified APIs with explicit configuration, timeouts, errors and resumability. Return unsupported-provider rather than claiming one generic adapter works everywhere. Music and effects may need different tools. Do not promise untested multi-character quality or universal commercial rights.

Maintain a music cue sheet and separate dialogue, ambience, action effects and music tracks. Check clipping, sync and intelligibility against the delivery target; preserve stems and rights/attribution records.
