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
        self.assertIn("v2.1.295 or later for `command` and `http` hooks, and v2.1.328 or later for `mcp_tool` hooks",
                      self.text)
        self.assertIn("`onFailure` does not catch a hook that exits 0.", self.text)
        self.assertIn("Claude Code reads `disableAllHooks` after settings precedence", self.text)
        self.assertIn("It cannot turn off managed hooks", self.text)
        self.assertIn("for `PreToolUse` guards run as `command` hooks on macOS and Linux", self.text)
        self.assertIn("https://code.claude.com/docs/en/hooks", self.text)

    def test_gate_is_not_the_reference_test(self) -> None:
        self.assertIn("**The deployment gate (CI).** A required check runs `hook_settings_selftest.py` from the base "
                      "branch", self.text)
        self.assertIn("**The reference tests** in this candidate only show", self.text)
        self.assertIn("**Static checks first, and nothing starts if any fails.**", self.text)
        self.assertIn("**PASS needs a complete record for every pinned guard.**", self.text)

    def test_recovery_route_and_owners(self) -> None:
        self.assertIn("names one maintenance route that a person controls and agents cannot use", self.text)
        self.assertIn("**Managed policy has its own owner.**", self.text)
        self.assertIn("repair the guard or its settings by hand from the maintenance route", self.text)
        self.assertIn("`claude --settings '{\"disableAllHooks\": true}'`. Close that session", self.text)
        self.assertIn("Never write `disableAllHooks` into a settings file to recover", self.text)
        self.assertIn("In that ordinary session, check that one harmless denied call is denied and one harmless "
                      "allowed call is allowed.", self.text)
        self.assertIn("**Keep it supervised until it is observed.**", self.text)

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
    if suite.countTestCases() < 50:
        raise ImportError("the candidate's hook self-test tests were not found in %s" % TESTS)
    return suite
