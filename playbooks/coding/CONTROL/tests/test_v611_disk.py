"""v6.11: copies end, and the numbers agree with each other. Wording only, not enforcement."""
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]


def read(name):
    return (ROOT / name).read_text(encoding='utf-8')


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'CONTROL/scripts' / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class DiskContractTests(unittest.TestCase):
    def test_every_place_that_orders_a_copy_names_its_end(self):
        for name in ('CORE_RULES.md', 'MASTER_PLAYBOOK.md', 'AGENTS/lead.md', 'AGENTS/independent-verifier.md', 'AGENTS/combined-reviewer.md', 'BOOTSTRAP/FIRST_HOUR.md',
                     'BOOTSTRAP/MOBILE_DELIVERY.md', 'BOOTSTRAP/AGENT_HOST_AND_CI.md', 'FORMS/CLAUDE.md', 'FORMS/FLUTTER_APP_PROFILE.md', 'SECURITY/SETUP_RECIPES.md'):
            self.assertIn('OPERATIONS/DISK.md', read(name), name)
        for name, words in (('AGENTS/implementer.md', 'remove it at task close'), ('AGENTS/independent-verifier.md', 'remove it at'), ('ROUTES/NEW_SOFT.md', 'removed when its task closes'),
                            ('ROUTES/EXISTING_SOFT.md', 'Whoever made it discards it'), ('MASTER_PLAYBOOK.md', 'remove their copies'), ('AGENTS/lead.md', 'same at session end')):
            self.assertIn(words, read(name), name)

    def test_the_end_rules(self):
        text = read('OPERATIONS/DISK.md')
        for words in ('git worktree remove', 'heavy_run.py --accept', 'never removed by a program', 'never installed once per copy', 'never copied into it', 'Copy only the files under test', 'on success and on failure', 'UNKNOWN', 'Last run only', 'temp space budget',
                      'DerivedData', 'Gradle', 'Simulators', 'Trivy', 'Not enforced', 'One per verifier'):
            self.assertIn(words, text)
        self.assertNotIn('rm -rf', text)

    def test_the_alert_comes_before_the_stop(self):
        probe, runner = load('watchdog_probe').DISK_DEFAULTS, load('heavy_run')
        example = json.loads(read('CONTROL/examples/watchdog_inventory.json'))['disk']
        self.assertGreater(probe['min_free_gb'], runner.LIMITS['floor_gb'])
        self.assertGreater(probe['min_free_share'], runner.LIMITS['floor_share'])
        self.assertGreater(example['min_free_gb'], runner.LIMITS['floor_gb'])
        self.assertNotIn('min_free_mb', example)

    def test_example_is_a_valid_policy(self):
        example = json.loads(read('CONTROL/examples/watchdog_inventory.json'))['disk']
        probe = load('watchdog_probe')
        probe.disk_alerts(dict(example, state_file=None), 0)

    def test_a_pause_is_hold_and_stop(self):
        for name in ('OPERATIONS/DISK.md', 'OPERATIONS/AGENT_TEAM_CONVENTIONS.md'):
            self.assertIn('--hold', read(name))
            self.assertIn('--stop', read(name))
        self.assertIn('needs a lane of the administrator', read('CONTROL/README.md'))
        self.assertIn('adversary of the same account', read('CONTROL/README.md'))
        self.assertIn('`MASTER_PLAYBOOK.md` section 9', read('OPERATIONS/DISK.md'))

    def test_what_escapes_is_said(self):
        for name in ('CONTROL/README.md', 'OPERATIONS/DISK.md'):
            self.assertIn('outside `TMPDIR` escapes', read(name))
        # heavy_run.py never removes what a run left; `--clean` exists only on copies_report.py (clean, pushed worktrees)
        self.assertNotIn('--clean', read('CONTROL/scripts/heavy_run.py'))
        for p in ROOT.rglob('*.md'):
            text = p.read_text(encoding='utf-8')
            if '--clean' in text:
                self.assertIn('copies_report.py', text, str(p))
        self.assertIn('can write past the ceiling', read('CONTROL/README.md'))
        self.assertIn('sees the bytes but not the process', read('CONTROL/README.md'))

    def test_setup_record_asks_for_the_budget(self):
        record = json.loads(read('FORMS/PROJECT_SETUP_RECORD.json'))
        self.assertIn('temp_space_budget_gb', record)
        self.assertIn('disk_budget', record['controls'])

    def test_the_guard_was_not_loosened(self):
        guard = load('pretool_guard')
        self.assertTrue(guard.decide({'tool_name': 'Bash', 'tool_input': {'command': 'rm -rf /tmp/copy'}}))
        for command in ('git worktree remove /tmp/copy', 'python3 -I CONTROL/scripts/heavy_run.py --accept run-0123456789abcdef --who lead'):
            self.assertFalse(guard.decide({'tool_name': 'Bash', 'tool_input': {'command': command}}), command)


if __name__ == '__main__':
    unittest.main()
