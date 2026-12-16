"""Read-only per-host software discovery. Detection is not a functional integration."""
import argparse
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import urllib.request

ROOT = Path(__file__).resolve().parents[1]


def windows_apps():
    found = []
    if os.name != 'nt':
        return found
    import winreg
    for hive in [winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE]:
        for flags in [winreg.KEY_READ | winreg.KEY_WOW64_64KEY, winreg.KEY_READ | winreg.KEY_WOW64_32KEY]:
            try:
                with winreg.OpenKey(hive, r'SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall', 0, flags) as k:
                    for n in range(winreg.QueryInfoKey(k)[0]):
                        try:
                            with winreg.OpenKey(k, winreg.EnumKey(k, n)) as sub:
                                name = winreg.QueryValueEx(sub, 'DisplayName')[0]
                                try: location = winreg.QueryValueEx(sub, 'InstallLocation')[0]
                                except OSError: location = None
                                found.append({'name': name, 'location': location})
                        except OSError:
                            pass
            except OSError:
                pass
    return found


def audit(check_urls=False):
    registry = json.loads((ROOT / 'references/software_registry.json').read_text())['software']
    apps = windows_apps()
    result = []
    for item in registry:
        paths = [shutil.which(x) for x in item['executables']]
        paths = [x for x in paths if x]
        matches = [a for a in apps if item['name'].lower() in a['name'].lower()]
        row = {'id': item['id'], 'name': item['name'], 'paths': paths,
               'installed_metadata': matches, 'status': 'UNTESTED' if paths or matches else ('OPTIONAL' if item['optional'] else 'MISSING'),
               'detected': bool(paths or matches), 'functional_test': 'not_run',
               'official_url': item['official_url'], 'manual_fallback': item['installation'],
               'url_check': 'not_run', 'configured_version': 'unverified',
               'licensing': 'vendor terms not reviewed for this host'}
        if paths and item['id'] in {'python', 'git', 'blender', 'ffmpeg', 'ffprobe', 'mediainfo'}:
            try:
                flag = '-version' if item['id'] in {'ffmpeg', 'ffprobe'} else '--version'
                p = subprocess.run([paths[0], flag], capture_output=True, text=True, timeout=15)
                lines = (p.stdout or p.stderr).splitlines()
                row['version_probe'] = {'exit_code': p.returncode, 'first_line': lines[0] if lines else ''}
            except (OSError, subprocess.TimeoutExpired):
                row['version_probe'] = {'error': 'probe failed or timed out'}
        if check_urls:
            try:
                request = urllib.request.Request(item['official_url'], method='HEAD')
                with urllib.request.urlopen(request, timeout=8) as r:
                    row['url_check'] = {'http_status': r.status, 'final_url': r.url,
                                        'limit': 'HTTP availability only, not installer or license validation'}
            except Exception as e:
                row['url_check'] = {'error_type': type(e).__name__}
        result.append(row)
    team = json.loads((ROOT / 'references/role_registry.json').read_text())['roles']
    by_id = {r['id']: r for r in result}
    roles = [{'id': r['id'], 'name': r['name'], 'job': r['job'], 'readiness': 'UNTESTED',
              'reason': 'role-specific functional output has not been produced and reviewed',
              'software': [{'id': x, 'status': by_id[x]['status']} for x in r['software']]} for r in team]
    return {'schema_version': 1, 'platform': platform.platform(), 'scope': 'current execution host only',
            'software': result, 'roles': roles,
            'limits': 'GUI/API automation, Windows laptop access, compatibility and licenses require actual tests. Nothing installed.'}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--check-urls', action='store_true')
    p.add_argument('--output')
    args = p.parse_args()
    report = audit(args.check_urls)
    text = json.dumps(report, indent=2) + '\n'
    if args.output:
        output = Path(args.output)
        with output.open('x', encoding='utf-8') as f:
            f.write(text)
    else:
        print(text)
