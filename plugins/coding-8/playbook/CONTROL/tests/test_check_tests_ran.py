import importlib.util
import io
import os
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
s = importlib.util.spec_from_file_location('ctr', ROOT / 'scripts/check_tests_ran.py')
ctr = importlib.util.module_from_spec(s); s.loader.exec_module(ctr)
NAMES = ['tests/test_a.py', 'tests/test_b.py', 'tests/test_c.py', 'web/cart.test.ts']


class TestsRanTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name) / 'repo'; self.repo.mkdir()
        env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1')
        for n in NAMES + ['README.md']:
            (self.repo / n).parent.mkdir(exist_ok=True); (self.repo / n).write_text('x')
        subprocess.run(['git', 'init', '-q', str(self.repo)], check=True, env=env)
        subprocess.run(['git', '-C', str(self.repo), 'add', '-A'], check=True, env=env)

    def run_check(self, ran, *extra, end=''):
        listing = Path(self.temp.name) / 'ran.txt'; listing.write_bytes(('\n'.join(ran) + end).encode())
        out = io.StringIO()
        with redirect_stdout(out): code = ctr.main(['--ran', str(listing), '--root', str(self.repo), *extra])
        return code, out.getvalue()

    def test_every_file_ran(self):
        self.assertEqual(self.run_check(['./' + NAMES[0]] + NAMES[1:])[0], 0)

    def test_a_file_left_out_while_the_rest_is_green_is_named(self):
        code, out = self.run_check([n for n in NAMES if n != 'tests/test_b.py'])
        self.assertEqual(code, 1); self.assertIn("NOT RUN: 'tests/test_b.py'", out); self.assertEqual(out.count('NOT RUN'), 1)

    def test_a_file_that_ran_but_is_not_tracked_is_named(self):
        code, out = self.run_check(NAMES + ['tests/test_ghost.py'])
        self.assertEqual(code, 1); self.assertIn("RAN BUT NOT IN VERSION CONTROL: 'tests/test_ghost.py'", out)

    def test_a_listed_exception_is_not_a_difference_and_the_rest_still_is(self):
        self.assertEqual(self.run_check(NAMES[:3], '--except', 'web/cart.test.ts')[0], 0)
        self.assertEqual(self.run_check(NAMES[:2], '--except', 'web/cart.test.ts')[0], 1)

    def test_nothing_run_or_nothing_found_is_not_checked_never_a_pass(self):
        self.assertEqual(self.run_check([])[0], 2)
        self.assertEqual(self.run_check(NAMES, '--pattern', 'nomatch_*')[0], 2)
        self.assertEqual(self.run_check(NAMES, '--root', self.temp.name + '/missing')[0], 2)

    def track(self, *names):
        env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1')
        for n in names:
            (self.repo / n).write_text('x')
        subprocess.run(['git', '-C', str(self.repo), 'add', '-A'], check=True, env=env)

    def test_names_differing_by_a_trailing_space_are_two_files(self):
        self.track('tests/test_d.py', 'tests/test_d.py ')
        code, out = self.run_check(NAMES + ['tests/test_d.py '])
        self.assertEqual(code, 1); self.assertIn("NOT RUN: 'tests/test_d.py'", out)
        self.assertEqual(self.run_check(NAMES + ['tests/test_d.py ', 'tests/test_d.py'], '--pattern', 'test_*.py*', '--pattern', '*.test.*', end='\n')[0], 0)
        code, out = self.run_check(NAMES + ['tests/test_d.py '], end='\n')
        self.assertEqual(code, 1); self.assertIn("NOT RUN: 'tests/test_d.py'", out)

    def test_a_tracked_name_with_a_line_break_is_refused(self):
        self.track('tests/test_e\n.py')
        code, out = self.run_check(NAMES)
        self.assertEqual(code, 2); self.assertIn('line break', out)

    def test_an_empty_line_and_a_duplicate_are_failures(self):
        self.assertEqual(self.run_check(NAMES[:1] + [''] + NAMES[1:])[0], 2)
        code, out = self.run_check(NAMES + [NAMES[0]])
        self.assertEqual(code, 1); self.assertIn('RAN TWICE', out)


if __name__ == '__main__':
    unittest.main()
