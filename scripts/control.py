#!/usr/bin/env python3
"""Storage planning and owner gates. Confirmation must originate with the host's
owner interaction, never a model assertion. Flags are audit evidence, not identity
security; filesystem owners can replace records. No installation or publication.
"""
import argparse
import contextlib
import datetime
import io
import json
import os
from pathlib import Path
import shutil
import sys
from types import SimpleNamespace

try:
    from . import studio
except ImportError:
    import studio

PATH_KEYS = ('project', 'tools', 'cache', 'backup')
KINDS = ('brief', 'script', 'storyboard', 'animatic', 'design', 'test-scene', 'final-master', 'publication')
DEPENDENCIES = {'brief': (), 'script': ('brief',), 'design': ('script',), 'storyboard': ('script',),
                'animatic': ('script', 'storyboard'),
                'test-scene': ('script', 'storyboard', 'animatic', 'design'),
                'final-master': ('test-scene',), 'publication': ('final-master',)}
SYSTEM = ('/bin', '/sbin', '/usr', '/etc', '/dev', '/proc', '/sys', '/boot', '/run',
          '/lib', '/lib64', '/System', '/Library', '/Applications', '/Windows',
          '/Program Files', '/Program Files (x86)', '/ProgramData')


def storage_paths(values):
    paths = {}
    for key in PATH_KEYS:
        raw = values.get(key)
        if not isinstance(raw, str) or not raw or '..' in Path(raw).parts or not Path(raw).is_absolute():
            raise ValueError(f'{key}: choose an explicit absolute path without traversal')
        p = Path(raw).resolve()
        system = [Path(p.anchor) / s.lstrip('/') for s in SYSTEM]
        if p == Path(p.anchor) or any(p == s or p.is_relative_to(s) for s in system):
            raise ValueError(f'{key}: root/system paths are forbidden')
        if p.exists() and not p.is_dir():
            raise ValueError(f'{key}: path is not a directory')
        paths[key] = p
    for i, a in enumerate(paths.values()):
        for b in list(paths.values())[i + 1:]:
            if a.is_relative_to(b) or b.is_relative_to(a):
                raise ValueError('storage paths must be separate and must not overlap')
    return paths


def volume_info(path):
    while not path.exists():
        path = path.parent
    usage = shutil.disk_usage(path)
    return {'path': str(path), 'writable': os.access(path, os.W_OK),
            'total_bytes': usage.total, 'free_bytes': usage.free}


def storage_plan(args):
    paths = storage_paths(vars(args))
    volumes = {Path(p.anchor) for p in paths.values()}
    if hasattr(os, 'listdrives'):
        volumes.update(map(Path, os.listdrives()))
    elif Path('/proc/mounts').is_file():
        for line in Path('/proc/mounts').read_text().splitlines():
            fields = line.split()
            if len(fields) > 1:
                mount = Path(fields[1].replace('\\040', ' '))
                if mount.is_dir() and (fields[0].startswith('/dev/') or mount == Path('/')):
                    volumes.add(mount)
    accessible = []
    for p in sorted(volumes):
        try:
            accessible.append(volume_info(p))
        except OSError:
            pass
    return {'schema_version': 1, 'paths': {k: str(v) for k, v in paths.items()},
            'locations': {k: volume_info(v) for k, v in paths.items()},
            'accessible_volumes': accessible, 'title': args.title, 'mode': args.mode,
            'note': 'Execution host only. Read-only proposal; no folders created. Confirm every path before setup.'}


def setup(args):
    if not args.confirm_paths:
        raise ValueError('setup requires explicit --confirm-paths from the host owner')
    plan = studio.read_json(Path(args.plan))
    paths = storage_paths(plan['paths'])
    if paths['project'].exists():
        raise ValueError('project already exists; setup never overwrites projects')
    if plan.get('mode') not in ('2d', '3d', 'hybrid') or not isinstance(plan.get('title'), str):
        raise ValueError('plan requires a title and valid mode')
    # Recheck every location before the first mutation.
    for p in paths.values():
        if not volume_info(p)['writable']:
            raise ValueError(f'location is not writable: {p}')
    with contextlib.redirect_stdout(io.StringIO()):
        studio.init(SimpleNamespace(project=str(paths['project']), title=plan['title'],
                                    mode=plan['mode'], story_file=None))
    for key, p in paths.items():
        p.mkdir(parents=True, exist_ok=True)
        if key != 'project':
            readme = p / 'ZARK_STORAGE_README.md'
            if not readme.exists():
                readme.write_text(f'# Zark {key}\n\nSelected storage for {key}. No tools installed.\n', encoding='utf-8')
    root = paths['project']
    for folder in studio.FOLDERS:
        (root / folder / 'README.md').write_text(
            f'# {folder}\n\nDepartment workspace. Keep versioned sources and review evidence here.\n'
            'Owner approval is separate from structural validation.\n', encoding='utf-8')
    config = {'schema_version': 1, 'paths': {k: str(v) for k, v in paths.items()},
              'owner_confirmed_paths': True,
              'approval_policy': 'Host must obtain explicit owner confirmation; CLI flags do not authenticate identity.'}
    (root / 'studio_config.json').write_text(json.dumps(config, indent=2) + '\n', encoding='utf-8')
    return {'created': str(root), 'config': config}


def encode(record):
    return json.dumps(record, sort_keys=True, separators=(',', ':')).encode('utf-8')


def record_id(record):
    import hashlib
    return hashlib.sha256(encode(record)).hexdigest()


def records(root):
    result = {}
    folder = studio.inside(root, '00_production/approvals')
    for path in sorted(folder.glob('*.json')):
        if path.is_symlink():
            raise ValueError('approval records must not be symlinks')
        record = studio.read_json(path)
        rid = record_id(record)
        kind, version = record['kind'], record['version']
        if (kind not in KINDS or type(version) is not int or version < 1 or
                path.name != f'{kind}-{version:06d}-{rid}.json' or
                record.get('actor') != 'owner' or record.get('owner_confirmed') is not True):
            raise ValueError(f'invalid approval record: {path.name}')
        versions = result.setdefault(kind, {})
        if version in versions:
            raise ValueError(f'duplicate approval version: {kind}')
        versions[version] = (rid, record)
    for versions in result.values():
        if sorted(versions) != list(range(1, max(versions) + 1)):
            raise ValueError('approval version history has gaps')
    return {k: v[max(v)] for k, v in result.items()}


def valid_approval(root, kind, latest, seen=None):
    seen = set() if seen is None else seen
    if kind in seen or kind not in latest:
        return False
    seen = seen | {kind}
    _, record = latest[kind]
    artifacts = record.get('artifacts')
    if (not isinstance(artifacts, list) or not artifacts or
            not isinstance(record.get('dependencies'), dict)):
        return False
    for artifact in artifacts:
        if not isinstance(artifact, dict):
            return False
        p = studio.inside(root, artifact['path'])
        if not p.is_file() or studio.digest(p) != artifact['sha256']:
            return False
    for dep in DEPENDENCIES[kind]:
        if (not valid_approval(root, dep, latest, seen) or
                record.get('dependencies', {}).get(dep) != latest[dep][0]):
            return False
    return True


def check_stage(project: Path, stage: int) -> list[str]:
    try:
        if type(stage) is not int or not 1 <= stage <= 18:
            return ['stage must be 1–18']
        root = Path(project).resolve()
        if not (root / 'production.json').is_file():
            return ['production.json is missing']
        latest = records(root)
        needed = ([] if stage < 2 else ['brief'])
        if stage >= 5:
            needed += ['script']
        if stage >= 7:
            needed += ['storyboard', 'animatic', 'design']
        if stage >= 13:
            needed += ['test-scene']
        if stage >= 18:
            needed += ['final-master', 'publication']
        return [f'{kind}: missing, changed or stale owner approval' for kind in needed
                if not valid_approval(root, kind, latest)]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return [f'invalid approval evidence: {exc}']


def approve(args):
    if args.actor != 'owner' or not args.owner_confirmed:
        raise ValueError('requires --actor owner --owner-confirmed from actual host owner interaction')
    root = Path(args.project).resolve()
    if not (root / 'production.json').is_file():
        raise ValueError('production.json is missing')
    latest = records(root)
    deps = DEPENDENCIES[args.kind]
    if any(not valid_approval(root, dep, latest) for dep in deps):
        raise ValueError('approve current dependencies first: ' + ', '.join(deps))
    artifacts = []
    for relative in args.artifact:
        p = studio.inside(root, relative)
        if not p.is_file() or p.is_relative_to(root / '00_production/approvals'):
            raise ValueError('approval requires actual project artifact files, outside approval records')
        artifacts.append({'path': str(p.relative_to(root)), 'sha256': studio.digest(p)})
    version = latest[args.kind][1]['version'] + 1 if args.kind in latest else 1
    record = {'schema_version': 1, 'kind': args.kind, 'version': version,
              'actor': 'owner', 'owner_confirmed': True, 'artifacts': artifacts,
              'dependencies': {dep: latest[dep][0] for dep in deps},
              'created_utc': datetime.datetime.now(datetime.timezone.utc).isoformat()}
    folder = studio.inside(root, '00_production/approvals')
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f'{args.kind}-{version:06d}-{record_id(record)}.json'
    with path.open('x', encoding='utf-8') as f:
        f.write(json.dumps(record, indent=2) + '\n')
    path.chmod(0o444)
    return {'record': str(path), 'version': version}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('storage-plan')
    for key in PATH_KEYS:
        p.add_argument('--' + key, required=True)
    p.add_argument('--title', default='Untitled Zark feature')
    p.add_argument('--mode', choices=('2d', '3d', 'hybrid'), default='hybrid')
    p = sub.add_parser('setup')
    p.add_argument('--plan', required=True)
    p.add_argument('--confirm-paths', action='store_true')
    gate = sub.add_parser('gate').add_subparsers(dest='gate_command', required=True)
    p = gate.add_parser('approve')
    p.add_argument('--project', required=True)
    p.add_argument('--kind', choices=KINDS, required=True)
    p.add_argument('--artifact', action='append', required=True, help='Project-relative artifact; repeat as needed')
    p.add_argument('--actor', required=True)
    p.add_argument('--owner-confirmed', action='store_true')
    p = gate.add_parser('check')
    p.add_argument('--project', required=True)
    p.add_argument('--stage', required=True, type=int)
    args = parser.parse_args(argv)
    try:
        if args.command == 'storage-plan':
            result = storage_plan(args)
        elif args.command == 'setup':
            result = setup(args)
        elif args.gate_command == 'approve':
            result = approve(args)
        else:
            blockers = check_stage(Path(args.project), args.stage)
            studio.emit({'passed': not blockers, 'blockers': blockers})
            return 1 if blockers else 0
        studio.emit(result)
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f'Error: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
