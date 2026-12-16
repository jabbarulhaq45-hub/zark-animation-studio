"""OpenSpeaker audio-only MCP adapter. Live credentials and outputs require separate tests."""
import argparse
import json
import math
import os
from pathlib import Path
import sys
import urllib.error
import urllib.request
import uuid

URL = 'https://mcp.openspeaker.ai/mcp'
READ = {'get_credits', 'list_voices', 'get_task_status', 'list_tasks'}
PAID = {'text_to_speech', 'text_to_dialogue', 'speech_to_text', 'generate_sound_effect', 'v3_dubbing', 'generate_music'}


class AudioClient:
    def __init__(self, key=None, transport=None):
        self.key = key or os.environ.get('OPENSPEAKER_API_KEY') or os.environ.get('AI33_API_KEY')
        if not self.key:
            raise ValueError('Set OPENSPEAKER_API_KEY or AI33_API_KEY through the host secret store/environment')
        self.session = None
        self.version = '2025-03-26'
        self.counter = 0
        self.tools = None
        self.transport = transport or self.http

    def http(self, payload):
        headers = {'Authorization': 'Bearer ' + self.key,
                   'Content-Type': 'application/json', 'Accept': 'application/json, text/event-stream'}
        if self.session:
            headers.update({'Mcp-Session-Id': self.session, 'MCP-Protocol-Version': self.version})
        req = urllib.request.Request(URL, data=json.dumps(payload).encode(), headers=headers, method='POST')
        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                self.session = response.headers.get('Mcp-Session-Id') or self.session
                raw = response.read(4 * 1024 * 1024 + 1).decode('utf-8')
                if len(raw.encode()) > 4 * 1024 * 1024:
                    raise ValueError('MCP response too large')
                if not raw.strip():
                    return {}
                if 'text/event-stream' in response.headers.get('Content-Type', ''):
                    for event in raw.replace('\r\n', '\n').split('\n\n'):
                        data = '\n'.join(line[5:].strip() for line in event.splitlines() if line.startswith('data:'))
                        if data:
                            item = json.loads(data)
                            if item.get('id') == payload.get('id'):
                                return item
                    raise ValueError('No matching MCP response')
                return json.loads(raw)
        except urllib.error.HTTPError as e:
            raise RuntimeError('MCP HTTP ' + str(e.code)) from None
        except urllib.error.URLError:
            raise RuntimeError('MCP network failure; do not repeat an uncertain paid submission') from None

    def rpc(self, method, params=None, notify=False):
        packet = {'jsonrpc': '2.0', 'method': method, 'params': params or {}}
        if not notify:
            self.counter += 1
            packet['id'] = self.counter
        result = self.transport(packet)
        if result.get('error'):
            raise RuntimeError('MCP rejected request; inspect service configuration and task history')
        return result.get('result', {})

    def connect(self):
        result = self.rpc('initialize', {'protocolVersion': self.version, 'capabilities': {},
                                        'clientInfo': {'name': 'zark-audio-only', 'version': '4.0'}})
        self.version = result.get('protocolVersion', self.version)
        self.rpc('notifications/initialized', notify=True)
        self.tools = {}
        cursor = None
        for _ in range(10):
            data = self.rpc('tools/list', {'cursor': cursor} if cursor else {})
            for tool in data.get('tools', []):
                if tool.get('name') in READ | PAID:
                    self.tools[tool['name']] = tool
            cursor = data.get('nextCursor')
            if not cursor:
                break
        else:
            raise ValueError('Too many MCP tool pages')
        return {'tools': list(self.tools.values()), 'version': self.version,
                'limits': 'Audio tools only. Provider billing and real outputs remain subject to live validation.'}

    def call(self, name, arguments, allow_paid=False, estimate=None, remaining=None, ledger=None):
        if name not in READ | PAID:
            raise ValueError('Tool disabled: this studio adapter allows audio and account/task reads only')
        if not isinstance(arguments, dict):
            raise ValueError('Arguments must be a JSON object matching the discovered tool schema')
        if self.tools is None:
            self.connect()
        if name not in self.tools:
            raise ValueError('Tool is not exposed by the connected server')
        schema = self.tools[name].get('inputSchema', {})
        if any(key not in arguments for key in schema.get('required', [])):
            raise ValueError('Missing argument from the discovered provider schema')
        record = None
        if name in PAID:
            if not allow_paid or type(estimate) not in (int, float) or not math.isfinite(estimate) or estimate <= 0 or type(remaining) not in (int, float) or not math.isfinite(remaining) or estimate > remaining or not ledger:
                raise ValueError('Paid call requires explicit authorization, a positive estimate within budget, and a new ledger path')
            # This limits admission using an estimate, not the provider's final bill.
            if arguments.get('confirm_cost') is True:
                raise ValueError('Cost-confirmation override is disabled; review provider quote separately')
            ledger = Path(ledger)
            ledger.parent.mkdir(parents=True, exist_ok=True)
            record = {'request_id': str(uuid.uuid4()), 'tool': name, 'estimated_credits': estimate,
                      'budget_remaining_before': remaining, 'status': 'submission_pending',
                      'limit': 'Estimate gate, not a guaranteed server-side billing cap. No automatic retries.'}
            with ledger.open('x', encoding='utf-8') as f:
                json.dump(record, f, indent=2)
        try:
            result = self.rpc('tools/call', {'name': name, 'arguments': arguments})
        except Exception:
            if record:
                record['status'] = 'submission_outcome_unknown_check_task_history_before_retry'
                ledger.write_text(json.dumps(record, indent=2), encoding='utf-8')
            raise
        if record:
            record.update({'status': 'response_received', 'response': result})
            ledger.write_text(json.dumps(record, indent=2).replace(self.key, '[REDACTED]'), encoding='utf-8')
        return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='command', required=True)
    sub.add_parser('config')
    sub.add_parser('connect-check')
    call = sub.add_parser('call')
    call.add_argument('--tool', required=True, choices=sorted(READ | PAID))
    call.add_argument('--arguments-json', default='{}')
    call.add_argument('--allow-paid', action='store_true')
    call.add_argument('--estimated-credits', type=float)
    call.add_argument('--budget-remaining', type=float)
    call.add_argument('--ledger')
    a = p.parse_args()
    if a.command == 'config':
        print(json.dumps({'url': URL, 'bearer_token_env_var': 'OPENSPEAKER_API_KEY',
                          'tool_allowlist': sorted(READ | PAID), 'generate_image': 'disabled',
                          'key_values': 'never place in public config'}, indent=2))
        return 0
    try:
        client = AudioClient()
        if a.command == 'connect-check':
            result = client.connect()
            result['credits'] = client.call('get_credits', {})
        else:
            result = client.call(a.tool, json.loads(a.arguments_json), a.allow_paid,
                                 a.estimated_credits, a.budget_remaining, a.ledger)
        print(json.dumps(result, indent=2).replace(client.key, '[REDACTED]'))
        return 0
    except Exception as e:
        print('Audio operation unavailable: ' + type(e).__name__ + '. Check configuration, discovered schema and task ledger; no automatic retry.', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
