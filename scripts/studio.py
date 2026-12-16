#!/usr/bin/env python3
"""Offline project scaffolding and structural checks; no media generation or installs."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import wave

SKILL = Path(__file__).resolve().parents[1]
STAGES = [
    'Production brief and setup', 'Story development', 'Screenplay and continuity',
    'Character and world design', 'Storyboard', 'Animatic and previs',
    'Assets and representative quality test', 'Final voice performances',
    'Layout and camera', 'Character and facial animation', 'Simulation and effects',
    'Shot lighting', 'Rendering', 'Compositing and color', 'Picture assembly',
    'Music, sound and mix', 'QC, subtitles and mastering', 'Release preparation',
]
FOLDERS = ['00_production', '01_story', '02_design', '03_storyboards', '04_animatic',
           '05_assets', '06_audio/voices', '06_audio/music', '06_audio/sfx',
           '07_shots', '08_renders', '09_edit', '10_delivery', '11_reviews']
REVIEW = {'draft', 'reviewed', 'approved', 'needs_changes', 'blocked'}


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def emit(value):
    print(json.dumps(value, indent=2, ensure_ascii=False))


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1048576), b''):
            h.update(block)
    return h.hexdigest()


def inside(root, relative):
    if not isinstance(relative, str) or not relative:
        raise ValueError('missing project-relative file path')
    p = Path(relative)
    if p.is_absolute() or '..' in p.parts:
        raise ValueError('path must be relative and remain within the project')
    target = (root / p).resolve()
    if not target.is_relative_to(root.resolve()):
        raise ValueError('path resolves outside project')
    return target


def integer(value):
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def positive(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) and value > 0


def init(args):
    root = Path(args.project).resolve()
    if root.exists():
        raise ValueError('project path already exists; use status to resume it or choose a new folder')
    story = Path(args.story_file).read_text(encoding='utf-8') if args.story_file else ''
    # Validate optional inputs before creating anything.
    roles = read_json(SKILL / 'references/team.json')
    root.mkdir(parents=True)
    for folder in FOLDERS:
        (root / folder).mkdir(parents=True, exist_ok=True)
    project = {
        'schema_version': 1, 'studio': 'Zark TV', 'title': args.title,
        'mode': args.mode, 'dialogue_language': None, 'target_minutes': [80, 90],
        'fps': 24, 'resolution': [1920, 1080], 'edit_locked': False,
        'current_stage': 1,
        'stages': [{'id': i + 1, 'name': name, 'status': 'draft'} for i, name in enumerate(STAGES)],
        'assets': [], 'voices': [], 'dialogue': [], 'shots': [],
        'tasks': [{'id': 'TASK_STORY_001', 'owner': 'Sami', 'stage': 2,
                   'status': 'todo' if story else 'blocked',
                   'next_action': 'Develop the supplied idea' if story else 'Receive the story idea',
                   'blockers': [] if story else ['story idea']}],
    }
    (root / 'production.json').write_text(json.dumps(project, indent=2) + '\n', encoding='utf-8')
    (root / '00_production/team.json').write_text(json.dumps(roles, indent=2) + '\n', encoding='utf-8')
    (root / '00_production/decisions.md').write_text('# Decisions\n\n- Feature: 80–90 minutes.\n- Final visuals: drawn/modeled/keyframed. Generative audio only.\n', encoding='utf-8')
    (root / '01_story/idea.md').write_text(story or '# Story idea\n\nWaiting for the original idea.\n', encoding='utf-8')
    (root / 'STATUS.md').write_text('# Production status\n\nStage: setup.\nCompleted: project folders and 40-role register.\nNext: audit actual tools and develop the story.\nAudio providers: not configured.\nFinal visual/voice quality: not tested.\n', encoding='utf-8')
    (root / '.gitignore').write_text('.env\n.env.*\n!.env.example\n__pycache__/\n*.pyc\n', encoding='utf-8')
    emit({'created': str(root), 'roles': len(roles['roles']), 'target_minutes': [80, 90],
          'next_action': project['tasks'][0]['next_action']})


def active_at(role, stage):
    return stage in role['active_stages']


def team(args):
    roles = read_json(SKILL / 'references/team.json')['roles']
    if args.command == 'tasks':
        roles = [r for r in roles if active_at(r, args.stage)]
    emit(roles if args.details else [
        {'name': r['name'], 'job': r['job'], 'first_stage': r['start'],
         'active_stages': r['main'], 'deliver': r['deliver']} for r in roles])


def doctor(args):
    tools = {}
    for name in ['python3', 'python', 'blender', 'ffmpeg', 'ffprobe', 'git']:
        path = shutil.which(name)
        entry = {'available': bool(path), 'path': path}
        if path and name in ['blender', 'ffmpeg', 'ffprobe']:
            try:
                proc = subprocess.run([path, '--version' if name == 'blender' else '-version'],
                                      capture_output=True, text=True, timeout=20)
                output = proc.stdout or proc.stderr
                entry.update({'exit_code': proc.returncode,
                              'version': output.splitlines()[0] if output else 'no output'})
            except (OSError, subprocess.TimeoutExpired):
                entry['probe'] = 'failed or timed out'
        tools[name] = entry
    emit({'execution_host_only': True, 'project_exists': (Path(args.project) / 'production.json').is_file(),
          'tools': tools, 'audio_key_variables_present': {
              key: bool(os.environ.get(key)) for key in
              ['ZARK_VOICE_API_KEY', 'ZARK_MUSIC_API_KEY', 'ZARK_SFX_API_KEY']},
          'note': 'Presence does not prove a provider connection or laptop control. No software was installed.'})


def validate(root, d):
    errors, warnings = [], []
    if d.get('schema_version') != 1:
        errors.append('unsupported schema_version')
    if d.get('target_minutes') != [80, 90]:
        errors.append('feature target must remain [80,90] unless the production agreement and checker are revised')
    if d.get('mode') not in {'2d', '3d', 'hybrid'}:
        errors.append('mode must be 2d, 3d or hybrid')
    fps = d.get('fps')
    if not integer(fps):
        errors.append('fps must be a positive integer')
    resolution = d.get('resolution')
    if not isinstance(resolution, list) or len(resolution) != 2 or not all(integer(v) for v in resolution):
        errors.append('resolution must contain positive integer width and height')
    if not integer(d.get('current_stage')) or d['current_stage'] > 18:
        errors.append('current_stage must be 1–18')
    if not isinstance(d.get('edit_locked'), bool):
        errors.append('edit_locked must be boolean')
    collections = {}
    for name in ['assets', 'voices', 'dialogue', 'shots', 'tasks']:
        data = d.get(name)
        if not isinstance(data, list) or not all(isinstance(x, dict) for x in data):
            errors.append(f'{name} must be a list of records')
            data = []
        collections[name] = data
    assets, voices, dialogue = {}, {}, {}
    for name, records in collections.items():
        seen = set()
        for i, record in enumerate(records):
            key = record.get('character_id') if name == 'voices' else record.get('id')
            label = f'{name}[{i}]'
            if not isinstance(key, str) or not key.strip():
                errors.append(f'{label}: missing stable ID')
                continue
            if name == 'assets':
                version = record.get('version')
                if not isinstance(version, str) or not version:
                    errors.append(f'{label}: missing version')
                    continue
                key = (key, version)
            if key in seen:
                errors.append(f'{label}: duplicate ID/version {key}')
            seen.add(key)
            if name != 'tasks' and record.get('status') not in REVIEW:
                errors.append(f'{label}: invalid review status')
            if name == 'assets':
                assets[key] = record
                try:
                    path = inside(root, record.get('path'))
                    if not path.is_file():
                        errors.append(f'{label}: asset file missing')
                    elif record.get('sha256') != digest(path):
                        errors.append(f'{label}: content hash mismatch; update the intentional asset version')
                except ValueError as e:
                    errors.append(f'{label}: {e}')
            elif name == 'voices':
                voices[key] = record
                for field in ['provider', 'voice_id', 'configuration_version']:
                    if not isinstance(record.get(field), str) or not record[field].strip():
                        errors.append(f'{label}: missing {field}')
            elif name == 'dialogue':
                dialogue[key] = record
                if not isinstance(record.get('character_id'), str):
                    errors.append(f'{label}: missing character_id')
                relative = record.get('audio_path')
                if relative:
                    try:
                        path = inside(root, relative)
                        if not path.is_file():
                            errors.append(f'{label}: dialogue audio missing')
                        elif record.get('status') == 'approved':
                            if path.suffix.lower() != '.wav':
                                errors.append(f'{label}: approved working audio must be measurable WAV')
                            else:
                                with wave.open(str(path), 'rb') as f:
                                    measured = f.getnframes() / f.getframerate()
                                stated = record.get('duration_seconds')
                                if not positive(stated) or abs(stated - measured) > 0.05:
                                    errors.append(f'{label}: duration differs from measured audio')
                    except (ValueError, wave.Error, EOFError, OSError) as e:
                        errors.append(f'{label}: invalid audio ({type(e).__name__})')
                elif record.get('status') == 'approved':
                    errors.append(f'{label}: approved dialogue requires audio')
            elif name == 'tasks':
                if record.get('status') not in REVIEW | {'todo', 'in_progress', 'done'}:
                    errors.append(f'{label}: invalid task status')
                if not integer(record.get('stage')) or record['stage'] > 18:
                    errors.append(f'{label}: task stage must be 1–18')
    for key, cue in dialogue.items():
        v = voices.get(cue.get('character_id'))
        if cue.get('status') == 'approved' and (not v or v.get('status') != 'approved'):
            errors.append(f'{key}: approved dialogue requires an approved mapped voice')
    total = 0
    for shot in collections['shots']:
        label = str(shot.get('id', 'shot'))
        duration = shot.get('duration_frames')
        if not integer(duration):
            errors.append(f'{label}: duration_frames must be a positive integer')
        else:
            total += duration
        if not isinstance(shot.get('scene_id'), str) or not shot['scene_id']:
            errors.append(f'{label}: missing scene_id')
        refs, cues = shot.get('asset_refs'), shot.get('dialogue_ids')
        if not isinstance(refs, list) or not all(isinstance(r, dict) for r in refs):
            errors.append(f'{label}: asset_refs must be a list of records')
            refs = []
        if not isinstance(cues, list) or not all(isinstance(c, str) for c in cues):
            errors.append(f'{label}: dialogue_ids must be a list of IDs')
            cues = []
        for ref in refs:
            aid, version = ref.get('id'), ref.get('version')
            asset = assets.get((aid, version)) if isinstance(aid, str) and isinstance(version, str) else None
            if not asset:
                errors.append(f'{label}: unknown asset/version')
            elif shot.get('status') == 'approved' and asset.get('status') != 'approved':
                errors.append(f'{label}: approved shot uses unapproved asset')
        for cue_id in cues:
            cue = dialogue.get(cue_id)
            if not cue:
                errors.append(f'{label}: unknown dialogue {cue_id}')
            elif shot.get('status') == 'approved' and cue.get('status') != 'approved':
                errors.append(f'{label}: approved shot uses unapproved dialogue')
    minutes = total / fps / 60 if integer(fps) else None
    if d.get('edit_locked'):
        if minutes is None or not 80 <= minutes <= 90:
            errors.append('locked feature assembly must total 80–90 minutes')
        if any(s.get('status') != 'approved' for s in collections['shots']):
            warnings.append('locked edit contains shots not approved; this may be an animatic, not final delivery')
    if not collections['shots']:
        warnings.append('no shots registered; setup only, no animation or feature quality verified')
    return {'passed': not errors, 'errors': errors, 'warnings': warnings,
            'registered_minutes': minutes, 'scope': 'structural checks only; artistic/audio/motion review is separate'}


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest='command', required=True)
    p = subs.add_parser('init')
    p.add_argument('--project', required=True)
    p.add_argument('--title', default='Untitled Zark feature')
    p.add_argument('--mode', choices=['2d', '3d', 'hybrid'], default='hybrid')
    p.add_argument('--story-file')
    for name in ['doctor', 'status', 'validate']:
        subs.add_parser(name).add_argument('--project', required=True)
    for name in ['team', 'tasks']:
        p = subs.add_parser(name)
        p.add_argument('--details', action='store_true')
        if name == 'tasks':
            p.add_argument('--stage', type=int, choices=range(1, 19), required=True)
    subs.add_parser('fingerprint').add_argument('--file', required=True)
    args = parser.parse_args()
    try:
        if args.command == 'init':
            init(args)
        elif args.command in ['team', 'tasks']:
            team(args)
        elif args.command == 'doctor':
            doctor(args)
        elif args.command == 'fingerprint':
            emit({'sha256': digest(Path(args.file))})
        else:
            root = Path(args.project).resolve()
            d = read_json(root / 'production.json')
            if args.command == 'status':
                emit({k: d.get(k) for k in ['title', 'current_stage', 'target_minutes', 'mode', 'tasks']})
            else:
                report = validate(root, d)
                emit(report)
                return 0 if report['passed'] else 1
    except (ValueError, OSError, TypeError) as e:
        print(f'Error: {e}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
