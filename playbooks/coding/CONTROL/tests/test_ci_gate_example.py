"""The example gate job in OPERATIONS/GITHUB.md (rule 2) is run as a shell, with each input set, absent and empty.

The example is read from the page, so the page and the test cannot drift apart. Each case starts from the smallest
state: only the three inputs, and a case that leaves one out leaves it out of the environment, as the platform does for an
output nobody set. The last tests remove the gate's guard and show that the cases would then pass.
"""
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GUARD = 'test "$WEB" = false && '


def example_gate():
    page = (ROOT / 'OPERATIONS/GITHUB.md').read_text(encoding='utf-8')
    blocks = [b for b in re.findall(r'```yaml\n(.*?)```', page, re.S) if '\n  gate:\n' in b]
    assert len(blocks) == 1, 'expected exactly one example with a gate job'
    step = blocks[0].split('\n  gate:\n')[1]
    inputs = re.findall(r'^\s+([A-Z0-9_]+): \$\{\{ needs\.', step, re.M)
    run = step.split('run: |\n')[1]
    lines = [l for l in run.splitlines() if l.strip()]
    indent = len(lines[0]) - len(lines[0].lstrip())
    return inputs, '\n'.join(l[indent:] for l in lines)


def run_gate(script, **given):
    """Absent inputs are left out of the environment; empty ones are set to an empty string."""
    env = {'PATH': '/usr/bin:/bin'}
    env.update({k: v for k, v in given.items() if v is not None})
    return subprocess.run(['/bin/bash', '-e', '-c', script], env=env, capture_output=True, text=True).returncode


class GateExampleTests(unittest.TestCase):
    def setUp(self):
        self.inputs, self.script = example_gate()

    def test_the_inputs_are_the_three_the_page_describes(self):
        self.assertEqual(sorted(self.inputs), ['CHANGES', 'E2E', 'WEB'])

    def test_the_guard_is_in_the_page_exactly_once(self):
        self.assertEqual(self.script.count(GUARD), 1)

    def test_paths_changed_and_the_job_succeeded_passes(self):
        self.assertEqual(run_gate(self.script, CHANGES='success', WEB='true', E2E='success'), 0)

    def test_paths_not_changed_and_the_job_skipped_passes(self):
        self.assertEqual(run_gate(self.script, CHANGES='success', WEB='false', E2E='skipped'), 0)

    def test_an_output_nobody_set_fails(self):
        self.assertNotEqual(run_gate(self.script, CHANGES='success', E2E='skipped'), 0)

    def test_an_empty_output_fails(self):
        self.assertNotEqual(run_gate(self.script, CHANGES='success', WEB='', E2E='skipped'), 0)

    def test_the_job_that_sets_the_output_failed_so_the_output_is_absent(self):
        self.assertNotEqual(run_gate(self.script, CHANGES='failure', E2E='skipped'), 0)

    def test_paths_changed_but_the_job_was_skipped_fails(self):
        self.assertNotEqual(run_gate(self.script, CHANGES='success', WEB='true', E2E='skipped'), 0)

    def test_paths_changed_and_the_job_failed_fails(self):
        self.assertNotEqual(run_gate(self.script, CHANGES='success', WEB='true', E2E='failure'), 0)

    def test_a_gate_that_reads_absent_as_empty_would_pass_the_absent_case(self):
        mutant = self.script.replace(GUARD, '')
        self.assertNotEqual(mutant, self.script)
        self.assertEqual(run_gate(mutant, CHANGES='success', E2E='skipped'), 0)
        self.assertEqual(run_gate(mutant, CHANGES='success', WEB='', E2E='skipped'), 0)

    def test_the_inputs_are_left_out_of_the_environment_not_set_empty(self):
        probe = 'if [ "${WEB+set}" = set ]; then exit 1; fi'
        self.assertEqual(run_gate(probe, CHANGES='success'), 0)
        self.assertEqual(run_gate(probe, WEB=''), 1)


if __name__ == '__main__':
    unittest.main()
