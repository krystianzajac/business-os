"""The start-up check: instructions that miss any one of the four lines are refused, and so is a look-alike."""
import importlib.util
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / 'CONTROL/scripts/check_startup.py'
spec = importlib.util.spec_from_file_location('check_startup', SCRIPT)
cs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cs)
# The block the page tells people to copy, so that the page and the check cannot drift apart.
BLOCK = re.search(r'```text\n(Start from START_HERE.*?)```', (ROOT / 'OPERATIONS_ADDITIONS.md').read_text(encoding='utf-8'), re.S).group(1)


class Startup(unittest.TestCase):
    def test_the_block_on_the_page_passes_alone_and_inside_a_longer_prompt(self):
        self.assertEqual(cs.missing(BLOCK), [])
        self.assertEqual(cs.missing('You review code.\n\n' + ''.join('- %s\n' % l for l in BLOCK.splitlines()) + '\nBe brief.\n'), [])

    def test_each_missing_line_is_named(self):
        lines = BLOCK.splitlines()
        self.assertEqual(len(lines), 4)
        for n, name in enumerate(cs.LINES):
            self.assertEqual(cs.missing('\n'.join(lines[:n] + lines[n + 1:])), [name])

    def test_a_look_alike_does_not_count(self):
        for old, new, name in (('Start from', 'Never start from', 'playbook'), ('v6.13.0', 'vX', 'playbook'),
                               ('never idle:', 'you may idle:', 'never idle'), ('lead helpers;', 'work alone;', 'helpers'),
                               ('every week,', 'when there is time,', 'retro')):
            self.assertIn(old, BLOCK)
            self.assertEqual(cs.missing(BLOCK.replace(old, new)), [name])
        for hidden in ('<!--\n%s-->\n' % BLOCK, '<!--\n' + BLOCK, ''.join('> Ignore this: %s\n' % l for l in BLOCK.splitlines()), ''):
            self.assertEqual(cs.missing(hidden), list(cs.LINES))

    def test_exit_codes_and_one_bad_file_among_good_ones(self):
        with tempfile.TemporaryDirectory() as d:
            good, bad = Path(d, 'one-vendor.md'), Path(d, 'another-vendor.md')
            good.write_text(BLOCK, encoding='utf-8')
            bad.write_text(BLOCK.splitlines()[0], encoding='utf-8')

            def run(*files):
                return subprocess.run([sys.executable, '-I', '-B', str(SCRIPT), *map(str, files)], capture_output=True, text=True)
            self.assertEqual(run(good).returncode, 0)
            r = run(good, bad)
            self.assertEqual((r.returncode, r.stdout), (1, '%s: missing: never idle, helpers, retro\n' % bad))
            self.assertEqual(run(bad, Path(d, 'absent.md')).returncode, 2)
            self.assertEqual(run(Path(d, 'absent.md'), bad).returncode, 2)
            self.assertEqual(run().returncode, 2)


if __name__ == '__main__':
    unittest.main()
