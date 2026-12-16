from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from scripts import scheduler as s


class SchedulerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.enterContext(patch('builtins.print'))
        self.project = Path(self.tmp.name)
        (self.project / 'production.json').write_text('{}')
        self.metrics = dict(cpu_percent=10, ram_percent=20, gpu_percent=5,
                            vram_percent=20, disk_free_bytes=10 * 1024**3)
        self.heavy = dict(id='render', stage=13, weight='heavy', argv=['renderer'])

    def test_admission_and_missing(self):
        self.assertEqual([], s.admission([], self.heavy, self.metrics))
        self.assertTrue(s.admission([], self.heavy, {}))
        self.assertEqual([], s.admission([], {'weight': 'light'}, {}))
        for key, limit in [('cpu_percent', 70), ('ram_percent', 80),
                           ('gpu_percent', 70), ('vram_percent', 75),
                           ('cpu_temp_c', 85), ('gpu_temp_c', 85), ('disk_free_bytes', 1)]:
            self.assertTrue(s.admission([], self.heavy, {**self.metrics, key: limit}), key)
        self.assertTrue(s.admission([], self.heavy, {**self.metrics, 'cpu_percent': float('nan')}))

    def test_overlap_and_sustained(self):
        light = {'weight': 'light'}
        policy = {'allow_light_overlap': True}
        self.assertTrue(s.admission([self.heavy], light, self.metrics))
        self.assertEqual([], s.admission([self.heavy], light, self.metrics, policy))
        self.assertTrue(s.admission([self.heavy], self.heavy, self.metrics, policy))
        self.assertTrue(s.admission([light, light], light, self.metrics, policy))
        self.assertTrue(s.admission([light], light, {}, policy))
        hot = {**self.metrics, 'cpu_percent': 80}
        self.assertEqual([], s.admission([], self.heavy, hot, {'sustained_samples': 2}))
        self.assertTrue(s.admission([], self.heavy, {**hot, 'history': [hot]}, {'sustained_samples': 2}))

    def test_queue_restart_pause_and_locks(self):
        s.enqueue(self.project, self.heavy)
        self.assertEqual('queued', s.read_queue(self.project)['jobs'][0]['state'])
        with self.assertRaises(ValueError):
            s.enqueue(self.project, self.heavy)
        with s.lock(s.queue_path(self.project).with_suffix('.lock')):
            with self.assertRaises(FileExistsError):
                s.update(self.project, lambda q: None)
        with patch.object(s, 'sample_metrics', return_value=self.metrics), patch.object(s, 'stage_reasons', return_value=[]):
            s.main(['pause', '--project', str(self.project)])
            self.assertIn('queue paused', s.run_next(self.project)['reasons'])
            s.main(['resume', '--project', str(self.project)])
            self.assertFalse(s.read_queue(self.project)['paused'])
        with self.assertRaises(ValueError):
            s.read_queue(Path('/'))
        (self.project / 'escape').symlink_to(self.project, target_is_directory=True)
        with self.assertRaises(ValueError):
            s.read_queue(self.project / 'escape')

    def test_gate_and_explicit_execution(self):
        s.enqueue(self.project, self.heavy)
        with patch.object(s, 'sample_metrics', return_value=self.metrics), patch.object(s, 'stage_reasons', return_value=['not approved']), patch.object(s.subprocess, 'Popen') as popen:
            self.assertFalse(s.run_next(self.project, execute=True)['started'])
            popen.assert_not_called()
        with patch.object(s, 'sample_metrics', return_value=self.metrics), patch.object(s, 'stage_reasons', return_value=[]), patch.object(s.subprocess, 'Popen') as popen:
            self.assertFalse(s.run_next(self.project)['started'])
            popen.assert_not_called()
            popen.return_value.poll.side_effect = [None, 0]
            popen.return_value.returncode = 0
            popen.return_value.pid = 123
            with patch.object(s, 'sample_metrics', side_effect=[self.metrics, {**self.metrics, 'cpu_percent': 90}]), patch.object(s.time, 'sleep'):
                self.assertTrue(s.run_next(self.project, execute=True)['started'])
            self.assertEqual('completed', s.read_queue(self.project)['jobs'][0]['state'])
            self.assertTrue(s.read_queue(self.project)['jobs'][0]['checkpoint_requested'])
            self.assertTrue(any(e['event'] == 'metrics' for e in s.read_queue(self.project)['events']))
            self.assertFalse(popen.call_args.kwargs['shell'])

    def test_cli_status_and_exit_codes(self):
        with patch.object(s, 'sample_metrics', return_value=self.metrics), patch('builtins.print') as output:
            self.assertEqual(0, s.main(['status', '--project', str(self.project)]))
            self.assertIn('"metrics"', output.call_args.args[0])
        for result in ({'started': False, 'reasons': ['blocked']}, {'started': True, 'reasons': [], 'returncode': 2}):
            with patch.object(s, 'run_next', return_value=result):
                self.assertEqual(1, s.main(['run-next', '--project', str(self.project), '--execute']))


if __name__ == '__main__':
    unittest.main()
