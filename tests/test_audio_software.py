import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from audio import AudioClient


class AudioTests(unittest.TestCase):
    def client(self):
        def mock(packet):
            method = packet['method']
            if method == 'initialize': return {'result': {'protocolVersion': '2025-03-26'}}
            if method == 'tools/list':
                return {'result': {'tools': [{'name': 'text_to_speech', 'inputSchema': {'required': ['text']}},
                                             {'name': 'get_credits'}, {'name': 'generate_image'}]}}
            if method == 'tools/call': return {'result': {'content': [{'type': 'text', 'text': 'fixture-task'}]}}
            return {}
        return AudioClient('fixture_secret_only', mock)

    def test_image_disabled(self):
        c = self.client(); c.connect()
        self.assertNotIn('generate_image', c.tools)
        with self.assertRaises(ValueError): c.call('generate_image', {})

    def test_paid_requires_explicit_scope(self):
        with self.assertRaises(ValueError): self.client().call('text_to_speech', {'text': 'test'})

    def test_budget_and_no_duplicate_submission(self):
        with tempfile.TemporaryDirectory() as temp:
            ledger = Path(temp) / 'job.json'; c = self.client()
            with self.assertRaises(ValueError): c.call('text_to_speech', {'text': 'x'}, True, 11, 10, ledger)
            c.call('text_to_speech', {'text': 'x'}, True, 2, 10, ledger)
            self.assertEqual(json.loads(ledger.read_text())['status'], 'response_received')
            with self.assertRaises(FileExistsError): c.call('text_to_speech', {'text': 'x'}, True, 2, 10, ledger)
            self.assertNotIn('fixture_secret_only', ledger.read_text())

    def test_schema_and_override(self):
        with self.assertRaises(ValueError): self.client().call('text_to_speech', {}, True, 1, 2, '/unused')
        with self.assertRaises(ValueError): self.client().call('text_to_speech', {'text': 'x', 'confirm_cost': True}, True, 1, 2, '/unused')

    def test_nonfinite_budget_rejected(self):
        for estimate, remaining in [(float('nan'), 5), (1, float('inf')), (True, 5)]:
            with self.assertRaises(ValueError):
                self.client().call('text_to_speech', {'text': 'x'}, True, estimate, remaining, '/unused')

    def test_read_only_credits(self):
        self.assertIn('content', self.client().call('get_credits', {}))


class RegistryTests(unittest.TestCase):
    def test_all_roles_tools_and_identity(self):
        roles = json.loads((ROOT / 'references/role_registry.json').read_text())['roles']
        original = json.loads((ROOT / 'references/team.json').read_text())['roles']
        tools = json.loads((ROOT / 'references/software_registry.json').read_text())['software']
        self.assertEqual({r['id'] for r in roles}, set(range(1, 41)))
        self.assertEqual({(r['id'], r['name']) for r in roles}, {(r['id'], r['name']) for r in original})
        ids = {t['id'] for t in tools}
        self.assertTrue(all(set(r['software']) <= ids for r in roles))
        self.assertTrue(all(t['official_url'].startswith('https://') for t in tools))
        self.assertTrue(all(r['readiness'] == 'DEFINITION_ONLY' for r in roles))


if __name__ == '__main__':
    unittest.main()
