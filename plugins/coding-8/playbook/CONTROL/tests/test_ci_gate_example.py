"""The example gates in OPERATIONS/GITHUB.md (rule 2) are run as shells, every input in every form.

The examples are read from the page, so the page and the test cannot drift apart. In an `env` line that reads an output from
a context, an output nobody set arrives as an empty string; read as a whole object, in the event file or by a script without
that line it is absent. Missing, empty and absent are three spellings of "unknown", and a gate fails on each of them, for
every one of its inputs. Each case starts from the smallest state: a full set of valid inputs with one changed. A case
that leaves an input out leaves it out of the environment (or out of the JSON object) as the platform does. The last tests
remove each gate's guard and show that the cases would then pass.
"""
import json
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GUARD = 'test "$WEB" = false && '
JQ_GUARD = '($web == "false" and'
PAGE = (ROOT / 'OPERATIONS/GITHUB.md').read_text(encoding='utf-8')


def blocks():
    return re.findall(r'```yaml\n(.*?)```', PAGE, re.S)


def run_block(step):
    run = step.split('run: |\n')[1]
    lines = [l for l in run.splitlines() if l.strip()]
    indent = len(lines[0]) - len(lines[0].lstrip())
    return '\n'.join(l[indent:] for l in lines)


def gate_steps():
    """The steps of the one example's gate job, as separate texts."""
    found = [b for b in blocks() if '\n  gate:\n' in b]
    assert len(found) == 1, 'expected exactly one example with a gate job'
    return re.split(r'(?m)^      - ', found[0].split('\n  gate:\n')[1])[1:]


def env_gate():
    steps = [s for s in gate_steps() if 'toJSON(needs)' not in s]
    assert len(steps) == 1, 'expected exactly one step that reads its inputs from env'
    return re.findall(r'^\s+([A-Z0-9_]+): \$\{\{ needs\.', steps[0], re.M), run_block(steps[0])


def json_gate():
    steps = [s for s in gate_steps() if 'toJSON(needs)' in s]
    assert len(steps) == 1, 'expected exactly one step that reads toJSON(needs)'
    return run_block(steps[0])


def run_env_gate(script, **given):
    """Absent inputs are left out of the environment; empty ones are set to an empty string."""
    env = {'PATH': '/usr/bin:/bin'}
    env.update({k: v for k, v in given.items() if v is not None})
    return subprocess.run(['/bin/bash', '-e', '-c', script], env=env, capture_output=True, text=True).returncode


def needs(changes='success', web='true', e2e='success'):
    """The needs object the way the platform builds it. A value of None leaves the key out; the job named `changes` sets the output."""
    outputs = {} if web is None else {'web': web}
    return {'changes': {'result': changes, 'outputs': outputs}, 'web-e2e': {'result': e2e, 'outputs': {}}}


def run_json_gate(script, obj):
    return subprocess.run(['/bin/bash', '-e', '-c', script], env={'PATH': '/usr/bin:/bin', 'NEEDS': json.dumps(obj)},
                          capture_output=True, text=True).returncode


GOOD = ({'CHANGES': 'success', 'WEB': 'true', 'E2E': 'success'}, {'CHANGES': 'success', 'WEB': 'false', 'E2E': 'skipped'})


class EnvGateTests(unittest.TestCase):
    def setUp(self):
        self.inputs, self.script = env_gate()

    def test_the_inputs_are_the_three_the_page_describes(self):
        self.assertEqual(sorted(self.inputs), ['CHANGES', 'E2E', 'WEB'])

    def test_the_guard_is_in_the_page_exactly_once(self):
        self.assertEqual(self.script.count(GUARD), 1)

    def test_paths_changed_and_the_job_succeeded_passes(self):
        self.assertEqual(run_env_gate(self.script, **GOOD[0]), 0)

    def test_paths_not_changed_and_the_job_skipped_passes(self):
        self.assertEqual(run_env_gate(self.script, **GOOD[1]), 0)

    def test_every_input_missing_or_empty_fails_from_either_valid_state(self):
        for good in GOOD:
            for name in self.inputs:
                for form in (None, ''):          # absent from the environment, and set to an empty string
                    with self.subTest(good=good['WEB'], input=name, form='absent' if form is None else 'empty'):
                        self.assertNotEqual(run_env_gate(self.script, **{**good, name: form}), 0)

    def test_the_job_that_sets_the_output_failed_so_the_output_is_missing(self):
        for form in (None, ''):
            self.assertNotEqual(run_env_gate(self.script, CHANGES='failure', WEB=form, E2E='skipped'), 0)

    def test_paths_changed_but_the_job_was_skipped_fails(self):
        self.assertNotEqual(run_env_gate(self.script, CHANGES='success', WEB='true', E2E='skipped'), 0)

    def test_paths_changed_and_the_job_failed_fails(self):
        self.assertNotEqual(run_env_gate(self.script, CHANGES='success', WEB='true', E2E='failure'), 0)

    def test_a_gate_that_reads_missing_as_not_changed_would_pass_it(self):
        mutant = self.script.replace(GUARD, '')
        self.assertNotEqual(mutant, self.script)
        for form in (None, ''):
            self.assertEqual(run_env_gate(mutant, CHANGES='success', WEB=form, E2E='skipped'), 0)

    def test_the_inputs_are_left_out_of_the_environment_not_set_empty(self):
        probe = 'if [ "${WEB+set}" = set ]; then exit 1; fi'
        self.assertEqual(run_env_gate(probe, CHANGES='success'), 0)
        self.assertEqual(run_env_gate(probe, WEB=''), 1)


class JsonGateTests(unittest.TestCase):
    """The same rule for a gate that reads the whole needs object: an output nobody set has no key."""

    def setUp(self):
        self.script = json_gate()

    def test_both_valid_states_pass(self):
        self.assertEqual(run_json_gate(self.script, needs('success', 'true', 'success')), 0)
        self.assertEqual(run_json_gate(self.script, needs('success', 'false', 'skipped')), 0)

    def test_the_output_absent_empty_or_null_fails_from_either_valid_state(self):
        for e2e in ('success', 'skipped'):
            for web in (None, '', 'unknown'):
                with self.subTest(e2e=e2e, web=web):
                    self.assertNotEqual(run_json_gate(self.script, needs('success', web, e2e)), 0)
            obj = needs('success', 'true', e2e)
            obj['changes']['outputs']['web'] = None
            self.assertNotEqual(run_json_gate(self.script, obj), 0)

    def test_a_job_result_missing_or_empty_fails(self):
        for good_web, good_e2e in (('true', 'success'), ('false', 'skipped')):
            for key in ('changes', 'web-e2e'):
                for form in (None, ''):
                    obj = needs('success', good_web, good_e2e)
                    if form is None:
                        del obj[key]
                    else:
                        obj[key]['result'] = form
                    with self.subTest(key=key, good_web=good_web, form=form):
                        self.assertNotEqual(run_json_gate(self.script, obj), 0)

    def test_paths_changed_but_the_job_was_skipped_or_failed_fails(self):
        for e2e in ('skipped', 'failure', 'cancelled'):
            self.assertNotEqual(run_json_gate(self.script, needs('success', 'true', e2e)), 0)

    def test_the_job_that_sets_the_output_failed_so_the_output_is_absent(self):
        self.assertNotEqual(run_json_gate(self.script, needs('failure', None, 'skipped')), 0)

    def test_the_guard_is_in_the_page_exactly_once(self):
        self.assertEqual(self.script.count(JQ_GUARD), 1)

    def test_a_gate_that_reads_absent_as_not_changed_would_pass_it(self):
        mutant = self.script.replace('($web == "false" and', '($web != "true" and')
        self.assertNotEqual(mutant, self.script)
        for web in (None, ''):
            self.assertEqual(run_json_gate(mutant, needs('success', web, 'skipped')), 0)


if __name__ == '__main__':
    unittest.main()
