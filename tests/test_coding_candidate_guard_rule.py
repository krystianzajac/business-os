"""The Coding v6.12 candidate's guard-refusal item keeps a refusal a stop: a suspected false positive does not lift it,
and a named retry is allowed only for a form-only refusal, with the resulting action checked by the same controls first.

Run: python3 -I -m unittest discover -s tests -v   (from the repository root)
"""
from __future__ import annotations

import importlib.util
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "playbooks" / "coding-candidate-6.12" / "README.md"
GUARD = ROOT / "playbooks" / "coding" / "CONTROL" / "scripts" / "pretool_guard.py"


def guard_item() -> str:
    text = README.read_text(encoding="utf-8")
    m = re.search(r"^- `PLAYBOOK\.md` \(authority\) and `CONTROL/README\.md` \(`pretool_guard\.py`\), (.+)$", text, re.M)
    if m is None:
        raise AssertionError("the guard-refusal item is missing from the candidate README")
    return m.group(1)


class SuspectedFalsePositiveKeepsTheStop(unittest.TestCase):
    def setUp(self) -> None:
        self.rule = guard_item()

    def test_suspicion_does_not_lift_the_stop(self) -> None:
        self.assertIn("**Suspecting a false positive does not lift the stop:**", self.rule)
        self.assertIn("the refused action stays stopped until the guard's owner has fixed the guard", self.rule)
        self.assertIn("recording the suspicion is not permission to proceed", self.rule)

    def test_no_route_around_and_no_standing_exception(self) -> None:
        self.assertIn("not with another tool, other wording, in parts or by another route", self.rule)
        self.assertIn("never with a standing exception for agents", self.rule)
        self.assertIn("where they cannot, they refuse", self.rule)


class NamedRetryOnlyForFormOnlyRefusal(unittest.TestCase):
    def setUp(self) -> None:
        self.rule = guard_item()

    def test_retry_limited_to_form_only_refusal(self) -> None:
        self.assertIn("**A named retry is allowed only for a form-only refusal**", self.rule)
        self.assertIn("A refusal that names no form is not a form-only refusal", self.rule)

    def test_same_controls_check_the_resulting_action_first(self) -> None:
        self.assertIn("The same controls must then check the resulting action, and what it will do, before it runs.", self.rule)
        self.assertIn("If they cannot see what will run, or any refusal of the action's substance remains, the action stays stopped.", self.rule)

    def test_no_unqualified_compliance_wording(self) -> None:
        # Round 1 said that following a named form "is compliance" without the check; that wording must not return.
        self.assertNotIn("is compliance", self.rule)
        self.assertNotIn("The one allowed retry", self.rule)

    def test_released_guard_names_no_retry_form(self) -> None:
        # The item says the released pretool_guard.py has no form-only refusal. Pin that against its real messages.
        spec = importlib.util.spec_from_file_location("released_pretool_guard", GUARD)
        guard = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(guard)
        events = [
            {"tool_name": "Read", "tool_input": {"file_path": "/home/user/.ssh/id_ed25519"}},
            {"tool_name": "Grep", "tool_input": {"pattern": "x", "path": "/home/user/.aws"}},
            {"tool_name": "Bash", "tool_input": {"command": "cat ~/.ssh/config"}},
            {"tool_name": "Bash", "tool_input": {"command": "echo 'see ~/.ssh/ for keys' > notes.txt"}},
            {"tool_name": "Bash", "tool_input": {"command": "git reset --hard HEAD~1"}},
        ]
        for event in events:
            reason = guard.decide(event)
            self.assertIsNotNone(reason, event)
            self.assertTrue(reason.startswith("refusing "), reason)
            for words in ("instead", "then run", "separate command", "retry"):
                self.assertNotIn(words, reason.casefold())
        self.assertIn("is not a form-only refusal, and the released `pretool_guard.py` names none", self.rule)


if __name__ == "__main__":
    unittest.main()
