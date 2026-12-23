#!/usr/bin/env python3
"""Opt-in local queue. Never signals creative processes; stale active jobs block admission."""
import argparse
from contextlib import contextmanager
import importlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import uuid

DEFAULT = dict(allow_light_overlap=False, cpu_percent=70, ram_percent=80,
               gpu_percent=70, vram_percent=75, min_free_bytes=5 * 1024**3,
               cpu_temp_c=85, gpu_temp_c=85, sustained_samples=1,
               required_metrics=['cpu_percent', 'ram_percent', 'gpu_percent',
                                 'vram_percent', 'disk_free_bytes'])


def sample_metrics(path: Path) -> dict:
    """Unavailable measurements are absent, never reported as zero."""
    result = {'timestamp': time.time()}
    try:
        result['disk_free_bytes'] = shutil.disk_usage(path).free
    except OSError:
        pass
    try:
        import psutil
        result.update(cpu_percent=psutil.cpu_percent(interval=.1),
                      ram_percent=psutil.virtual_memory().percent)
        temperatures = psutil.sensors_temperatures()
        cpu = [x.current for key, values in temperatures.items()
               if key in ('coretemp', 'k10temp', 'cpu_thermal') for x in values]
        if cpu:
            result['cpu_temp_c'] = max(cpu)
    except (ImportError, AttributeError, OSError):
        try:
            def cpu_ticks():
                values = list(map(int, Path('/proc/stat').read_text().splitlines()[0].split()[1:9]))
                return sum(values), values[3] + values[4]
            total, idle = cpu_ticks()
            time.sleep(.1)
            total2, idle2 = cpu_ticks()
            if total2 > total:
                result['cpu_percent'] = 100 * (1 - (idle2-idle)/(total2-total))
            mem = dict((line.split(':')[0], int(line.split()[1]))
                       for line in Path('/proc/meminfo').read_text().splitlines())
            result['ram_percent'] = 100 * (1 - mem['MemAvailable']/mem['MemTotal'])
        except (OSError, ValueError, KeyError, IndexError):
            pass
    try:
        output = subprocess.run(['nvidia-smi', '--query-gpu=utilization.gpu,memory.used,memory.total,temperature.gpu',
                                 '--format=csv,noheader,nounits'], capture_output=True,
                                text=True, timeout=2, check=True).stdout
        rows = [list(map(float, line.split(','))) for line in output.splitlines() if line.strip()]
        if rows and all(len(row) == 4 and row[2] > 0 for row in rows):
            result.update(gpu_percent=max(r[0] for r in rows),
                          vram_percent=max(100*r[1]/r[2] for r in rows),
                          gpu_temp_c=max(r[3] for r in rows))
    except (OSError, ValueError, subprocess.SubprocessError):
        pass
    return result


def known(metrics, key):
    value = metrics.get(key)
    return isinstance(value, (int, float)) and math.isfinite(value) and value >= 0


def admission(active, candidate, metrics, policy=None):
    """Return blocking reasons. History, if supplied, contains preceding samples."""
    config = {**DEFAULT, **(policy or {})}
    reasons = []
    heavy = candidate.get('weight') == 'heavy'
    if candidate.get('weight') not in ('heavy', 'light'):
        reasons.append('invalid workload weight')
    if active and (not config['allow_light_overlap'] or len(active) >= 2):
        reasons.append('active job limit')
    if heavy and any(j.get('weight') == 'heavy' for j in active):
        reasons.append('only one heavy job permitted')
    if heavy or active:
        for key in candidate.get('required_metrics', config['required_metrics']):
            if not known(metrics, key):
                reasons.append('missing telemetry: ' + key)
    for key in ('cpu_percent', 'ram_percent', 'gpu_percent', 'vram_percent'):
        count = max(1, int(config['sustained_samples']))
        samples = (metrics.get('history', []) + [metrics])[-count:]
        if len(samples) == count and all(known(s, key) and s[key] >= config[key] for s in samples):
            reasons.append('sustained threshold: ' + key)
    if known(metrics, 'disk_free_bytes') and metrics['disk_free_bytes'] < config['min_free_bytes']:
        reasons.append('disk reserve below minimum')
    for key in ('cpu_temp_c', 'gpu_temp_c'):
        if known(metrics, key) and metrics[key] >= config[key]:
            reasons.append('thermal threshold: ' + key)
    return reasons


def queue_path(project):
    raw = Path(project).absolute()
    root = raw.resolve(strict=True)
    system = ('bin', 'sbin', 'usr', 'etc', 'dev', 'proc', 'sys', 'boot', 'run', 'lib', 'lib64', 'System', 'Library', 'Applications', 'Windows', 'Program Files', 'ProgramData')
    if (raw != root or root == Path(root.anchor) or root.parts[1] in system
            or not root.is_dir() or not (root / 'production.json').is_file()
            or not (root / 'production.json').resolve().is_relative_to(root)):
        raise ValueError('queue requires an existing project with production.json outside system directories')
    path = root / '00_production' / 'queue.json'
    if not path.resolve().is_relative_to(root):
        raise ValueError('queue path escapes project')
    return path


@contextmanager
def lock(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    try:
        os.write(fd, str(os.getpid()).encode())
        yield
    finally:
        os.close(fd)
        path.unlink()


def read_queue(project):
    path = queue_path(project)
    return json.loads(path.read_text()) if path.exists() else {'paused': False, 'policy': {}, 'jobs': [], 'events': []}


def write_queue(project, queue):
    path = queue_path(project)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name('.queue-' + uuid.uuid4().hex)
    try:
        with temp.open('x', encoding='utf-8') as stream:
            os.chmod(temp, 0o600)
            json.dump(queue, stream, indent=2)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def update(project, change):
    with lock(queue_path(project).with_suffix('.lock')):
        queue = read_queue(project)
        result = change(queue)
        write_queue(project, queue)
        return result


def event(queue, kind, **fields):
    queue['events'].append(dict(timestamp=time.time(), event=kind, **fields))


def enqueue(project, job):
    argv = job.get('argv')
    if not isinstance(argv, list) or not argv or not all(isinstance(x, str) and x and '\x00' not in x for x in argv):
        raise ValueError('argv must be a nonempty JSON array of strings; do not include secrets')
    if (job.get('weight') not in ('heavy', 'light') or not job.get('id')
            or type(job.get('stage')) is not int or not 1 <= job['stage'] <= 18):
        raise ValueError('id, integer stage 1..18, and heavy/light weight required')
    def change(queue):
        if any(j['id'] == job['id'] for j in queue['jobs']):
            raise ValueError('duplicate job id')
        queue['jobs'].append({**job, 'state': 'queued'})
        event(queue, 'enqueued', id=job['id'])
    update(project, change)


def stage_reasons(project, stage):
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        result = importlib.import_module('scripts.control').check_stage(Path(project), stage)
        if isinstance(result, list):
            return result
        return ['stage not approved']
    except Exception as exc:
        return ['stage check unavailable: ' + type(exc).__name__]


def checkpoint(project, job_id, reasons):
    """Persist a cooperative request; renderer integrations must observe this flag."""
    def change(queue):
        job = next(j for j in queue['jobs'] if j['id'] == job_id)
        if not job.get('checkpoint_requested'):
            job['checkpoint_requested'] = True
            event(queue, 'checkpoint_requested', id=job_id, reasons=reasons)
    update(project, change)


def run_next(project, execute=False):
    project = queue_path(project).parents[1]
    with lock(queue_path(project).with_name('queue.worker.lock')):
        def select(queue):
            job = next((j for j in queue['jobs'] if j['state'] == 'queued'), None)
            if not job:
                return {'started': False, 'reasons': ['no queued jobs']}
            samples = [sample_metrics(project) for _ in range(max(1, int(queue.get('policy', {}).get('sustained_samples', 1))))]
            metrics = {**samples[-1], 'history': samples[:-1]}
            reasons = (['queue paused'] if queue['paused'] else [])
            reasons += stage_reasons(project, job['stage'])
            active = [j for j in queue['jobs'] if j['state'] == 'running']
            reasons += admission(active, job, metrics, queue.get('policy'))
            event(queue, 'admission', id=job['id'], reasons=reasons, execute=execute, metrics=samples[-1])
            if not reasons and execute:
                job['state'] = 'running'
                event(queue, 'started', id=job['id'])
            return {'started': not reasons and execute, 'reasons': reasons, 'job': dict(job)}
        result = update(project, select)
        if not result['started']:
            return result
        job = result['job']
        process = None
        try:
            process = subprocess.Popen(job['argv'], cwd=project, shell=False, start_new_session=True)
            def record_pid(queue):
                next(j for j in queue['jobs'] if j['id'] == job['id'])['pid'] = process.pid
            update(project, record_pid)
            history = []
            while process.poll() is None:
                metrics = sample_metrics(project)
                metrics['history'] = history[-100:]
                policy = read_queue(project).get('policy', {})
                update(project, lambda queue: event(queue, 'metrics', id=job['id'], metrics={k: v for k, v in metrics.items() if k != 'history'}))
                reasons = admission([], job, metrics, policy)
                if reasons:
                    checkpoint(project, job['id'], reasons)
                history.append({k: v for k, v in metrics.items() if k != 'history'})
                time.sleep(max(1, min(60, float(policy.get('sample_interval_seconds', 5)))))
            code = process.returncode
        except KeyboardInterrupt:
            checkpoint(project, job['id'], ['supervisor interrupted; reconcile running job before retry'])
            raise
        except OSError as exc:
            if process is not None:
                raise  # Leave running state intact; a live creative job must never be retried.
            code = None
            result['error'] = str(exc)
        def finish(queue):
            saved = next(j for j in queue['jobs'] if j['id'] == job['id'])
            saved.update(state='completed' if code == 0 else 'failed', returncode=code)
            event(queue, saved['state'], id=job['id'], returncode=code)
        update(project, finish)
        return {**result, 'returncode': code}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    for name in ('enqueue', 'status', 'run-next', 'pause', 'resume'):
        command = sub.add_parser(name)
        command.add_argument('--project', type=Path, required=True)
        if name == 'enqueue':
            for flag in ('id', 'argv-json'):
                command.add_argument('--' + flag, required=True)
            command.add_argument('--stage', type=int, choices=range(1, 19), required=True)
            command.add_argument('--weight', choices=('heavy', 'light'), required=True)
        if name == 'run-next':
            mode = command.add_mutually_exclusive_group()
            mode.add_argument('--execute', action='store_true')
            mode.add_argument('--dry-run', action='store_true')
    args = parser.parse_args(argv)
    try:
        if args.command == 'enqueue':
            enqueue(args.project, dict(id=args.id, stage=args.stage, weight=args.weight, argv=json.loads(args.argv_json)))
        elif args.command in ('pause', 'resume'):
            def change(queue):
                queue['paused'] = args.command == 'pause'
                event(queue, args.command)
            update(args.project, change)
        elif args.command == 'run-next':
            result = run_next(args.project, execute=args.execute)
            print(json.dumps(result, indent=2))
            return int(bool(result['reasons']) or (result['started'] and result.get('returncode') != 0))
        result = read_queue(args.project)
        if args.command == 'status':
            result['metrics'] = sample_metrics(args.project)
        print(json.dumps(result, indent=2))
        return 0
    except (OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    sys.exit(main())
