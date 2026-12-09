"""Runs the Coding v6.12 candidate's guard-hook settings self-test tests with the repository tests, and checks that the
candidate page keeps its four proposed changes and its quoted harness facts.

Run: python3 -I -m unittest discover -s tests -v   (from the repository root)
"""
from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

CANDIDATE = Path(__file__).resolve().parent.parent / "playbooks" / "coding-candidate-6.12"
TESTS = CANDIDATE / "CONTROL" / "tests"
PAGE = CANDIDATE / "GUARD_HOOKS.md"


class PageKeepsItsChanges(unittest.TestCase):
    def setUp(self) -> None:
        self.text = PAGE.read_text(encoding="utf-8")

    def test_four_changes(self) -> None:
        for heading in ("## 1. Guards fail closed, with a timeout", "## 2. The settings self-test",
                        "## 3. Lock-out recovery",
                        "## 4. Reviewers read the settings file, and the supervisor's prose is verified like code"):
            self.assertIn(heading, self.text)

    def test_harness_facts(self) -> None:
        self.assertIn('set `"onFailure": "block"` on a `command`, `http`, or `mcp_tool` hook. Requires Claude Code '
                      'v2.1.295 or later.', self.text)
        self.assertIn("`onFailure` does not catch a hook that exits 0.", self.text)
        self.assertIn("https://code.claude.com/docs/en/hooks", self.text)

    def test_recovery_is_a_person_at_a_shell(self) -> None:
        self.assertIn("a person with a shell on the machine that runs the session", self.text)
        self.assertIn("`claude --settings '{\"disableAllHooks\": true}'`", self.text)
        self.assertIn("Never write `disableAllHooks` into a settings file to recover", self.text)

    def test_candidate_grants_nothing(self) -> None:
        self.assertIn("**Candidate: not released, not certified.**", self.text)
        self.assertIn("They grant no authority.", self.text)


def load_tests(loader: unittest.TestLoader, standard: unittest.TestSuite, pattern: str | None) -> unittest.TestSuite:
    suite = unittest.TestSuite()
    suite.addTests(loader.loadTestsFromTestCase(PageKeepsItsChanges))
    spec = importlib.util.spec_from_file_location("coding_candidate_hook_selftest", TESTS / "test_hook_settings_selftest.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    suite.addTests(loader.loadTestsFromModule(module))
    if suite.countTestCases() < 30:
        raise ImportError("the candidate's hook self-test tests were not found in %s" % TESTS)
    return suite
