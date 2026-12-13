"""Coding v6.13 candidate additions to the heavy-job runner: a free-memory floor. Every job here is a harmless shell loop in a temporary store.

Loaded by tests/test_coding_candidate_heavy_run.py, which puts this file beside the released runner tests and the
candidate's heavy_run.py, so that the released tests run against the candidate too.
"""
import importlib.util
import unittest
from pathlib import Path
from unittest import mock

spec = importlib.util.spec_from_file_location('heavy_run_memory_base', Path(__file__).resolve().parent / 'test_heavy_run.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
hr = base.hr


class MemoryFloor(base.Base):
    def test_under_the_floor_nothing_starts(self):
        r = self.sh('touch %s' % (self.top / 'ran'), patch="m.free_memory=lambda:0.04")
        self.assertEqual(r.returncode, 75, r.stderr)
        self.assertIn('under the memory floor: 4% free, 10% needed', r.stderr)
        self.assertFalse((self.top / 'ran').exists())

    def test_above_the_floor_it_starts(self):
        r = self.sh('touch %s' % (self.top / 'ran'), patch="m.free_memory=lambda:0.5")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue((self.top / 'ran').exists())

    def test_an_unreadable_reading_refuses(self):
        r = self.sh('touch %s' % (self.top / 'ran'), patch="m.free_memory=lambda:None")
        self.assertEqual(r.returncode, 76, r.stderr)
        self.assertIn('free memory is unreadable', r.stderr)
        self.assertFalse((self.top / 'ran').exists())

    def test_the_floor_is_settable(self):
        self.store().write('limits.json', {'memory_share': 0.6})
        r = self.sh('true', patch="m.free_memory=lambda:0.5")
        self.assertEqual(r.returncode, 75, r.stderr)
        self.assertIn('50% free, 60% needed', r.stderr)

    def test_it_reads_the_hosts_own_figure(self):
        with mock.patch.object(hr.sys, 'platform', 'darwin'):
            for said, want in (('The system has 17179869184\nSystem-wide memory free percentage: 62%\n', 0.62),
                               ('System-wide memory free percentage: 130%\n', None), ('something else\n', None), ('', None)):
                with mock.patch.object(hr, 'output', lambda *a, **k: said):
                    self.assertEqual(hr.free_memory(), want, said)
        with mock.patch.object(hr.sys, 'platform', 'linux'):
            for said, want in (('MemTotal: 1000 kB\nMemFree: 10 kB\nMemAvailable: 250 kB\n', 0.25),
                               ('MemTotal: 1000 kB\nMemFree: 10 kB\n', None), ('MemTotal: 0 kB\nMemAvailable: 0 kB\n', None)):
                with mock.patch('builtins.open', mock.mock_open(read_data=said)):
                    self.assertEqual(hr.free_memory(), want, said)
            with mock.patch('builtins.open', side_effect=OSError):
                self.assertIsNone(hr.free_memory())


if __name__ == '__main__':
    unittest.main()
