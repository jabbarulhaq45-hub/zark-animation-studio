"""All approvals below are synthetic fixtures, never real owner approvals."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import control


class ControlTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.paths = {k: str(self.base / k) for k in control.PATH_KEYS}
        self.root = Path(self.paths['project'])

    def plan(self):
        return control.storage_plan(SimpleNamespace(**self.paths, title='Fixture', mode='hybrid'))

    def setup_project(self):
        plan_file = self.base / 'plan.json'
        plan_file.write_text(json.dumps(self.plan()))
        return control.setup(SimpleNamespace(plan=str(plan_file), confirm_paths=True))

    def approval(self, kind, **extra):
        artifact = self.root / (kind + '.txt')
        artifact.write_text('Synthetic test fixture ' + kind)
        args = dict(project=str(self.root), kind=kind, artifact=[artifact.name],
                    actor='owner', owner_confirmed=True)
        args.update(extra)
        return control.approve(SimpleNamespace(**args))

    def test_plan_is_read_only(self):
        plan = self.plan()
        self.assertEqual(plan['paths'], self.paths)
        self.assertTrue(plan['accessible_volumes'])
        self.assertFalse(any(Path(p).exists() for p in self.paths.values()))

    def test_setup_requires_confirmation_and_never_overwrites(self):
        plan_file = self.base / 'plan.json'
        plan_file.write_text(json.dumps(self.plan()))
        with self.assertRaises(ValueError):
            control.setup(SimpleNamespace(plan=str(plan_file), confirm_paths=False))
        self.assertFalse(self.root.exists())
        self.setup_project()
        self.assertEqual(json.loads((self.root / 'studio_config.json').read_text())['paths'], self.paths)
        self.assertTrue((self.root / '01_story/README.md').is_file())
        before = (self.root / 'production.json').read_bytes()
        with self.assertRaises(ValueError):
            self.setup_project()
        self.assertEqual(before, (self.root / 'production.json').read_bytes())

    def test_unsafe_paths(self):
        for bad in ['/', '/usr/studio', '/etc/studio', str(self.base / 'a/../project'),
                    'relative/project', self.paths['tools'], str(Path(self.paths['tools']) / 'nested')]:
            with self.subTest(path=bad), self.assertRaises(ValueError):
                control.storage_paths(dict(self.paths, project=bad))

    def test_symlink_overlap(self):
        tools = Path(self.paths['tools'])
        tools.mkdir()
        link = self.base / 'alias'
        link.symlink_to(tools, target_is_directory=True)
        with self.assertRaises(ValueError):
            control.storage_paths(dict(self.paths, project=str(link / 'nested')))

    def test_approval_requires_owner_confirmation_and_actual_artifact(self):
        self.setup_project()
        for extra in [{'owner_confirmed': False}, {'actor': 'agent'}, {'artifact': ['missing.txt']},
                      {'artifact': ['../outside.txt']}, {'artifact': [str(self.base / 'outside')]}]:
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                self.approval('script', **extra)
        self.assertFalse((self.root / '00_production/approvals').exists())
        self.assertTrue(control.check_stage(self.root, 5))

    def test_gate_ordering_and_thresholds(self):
        self.setup_project()
        self.assertEqual(control.check_stage(self.root, 1), [])
        for stage in range(2, 19):
            self.assertTrue(control.check_stage(self.root, stage))
        with self.assertRaises(ValueError):
            self.approval('script')
        self.approval('brief')
        self.assertEqual(control.check_stage(self.root, 4), [])
        with self.assertRaises(ValueError):
            self.approval('animatic')
        self.approval('script')
        self.assertEqual(control.check_stage(self.root, 6), [])
        self.assertTrue(control.check_stage(self.root, 7))
        for kind in ('storyboard', 'animatic', 'design'):
            self.approval(kind)
        self.assertEqual(control.check_stage(self.root, 12), [])
        self.assertTrue(control.check_stage(self.root, 13))
        with self.assertRaises(ValueError):
            self.approval('publication')
        self.approval('test-scene')
        self.assertEqual(control.check_stage(self.root, 17), [])
        self.assertTrue(control.check_stage(self.root, 18))
        self.approval('final-master')
        self.assertTrue(control.check_stage(self.root, 18))
        self.approval('publication')
        self.assertEqual(control.check_stage(self.root, 18), [])

    def test_changed_artifact_invalidates_downstream(self):
        self.setup_project()
        for kind in control.KINDS:
            self.approval(kind)
        original = list((self.root / '00_production/approvals').glob('script-*.json'))[0]
        original_bytes = original.read_bytes()
        (self.root / 'script.txt').write_text('Changed script')
        self.assertTrue(control.check_stage(self.root, 5))
        self.assertTrue(control.check_stage(self.root, 18))
        self.approval('script')
        self.assertEqual(control.check_stage(self.root, 5), [])
        self.assertTrue(control.check_stage(self.root, 7))
        self.assertTrue(control.check_stage(self.root, 18))
        self.assertEqual(original.read_bytes(), original_bytes)
        self.assertEqual(len(list(original.parent.glob('script-*.json'))), 2)

    def test_record_tampering_blocks(self):
        self.setup_project()
        self.approval('brief')
        result = self.approval('script')
        p = Path(result['record'])
        p.chmod(0o644)
        record = json.loads(p.read_text())
        record['actor'] = 'agent'
        p.write_text(json.dumps(record))
        self.assertTrue(control.check_stage(self.root, 5))

    def test_cli_exit_status(self):
        self.setup_project()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(control.main(['gate', 'check', '--project', str(self.root), '--stage', '5']), 1)
            self.assertEqual(control.main(['gate', 'check', '--project', str(self.root), '--stage', '1']), 0)
            self.assertEqual(control.main(['setup', '--plan', str(self.base / 'plan.json')]), 2)


if __name__ == '__main__':
    unittest.main()
