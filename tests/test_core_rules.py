"""Shared core rules stay in the core text (standard library only)."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def text(rel):
    return " ".join((ROOT / rel).read_text(encoding="utf-8").split())


class DurableMemory(unittest.TestCase):
    def test_corrections_are_classed_one_off_or_durable_with_supersession(self):
        t = text("core/DURABLE_MEMORY.md")
        self.assertIn("Each correction or lesson is classed one-off (it stays on its own item) or durable", t)
        self.assertIn("recorded with its scope, effective date and what it supersedes", t)

    def test_lesson_template_carries_the_three_fields(self):
        t = text("recipes/durable-memory-and-resume/templates/LESSON_ENTRY.md")
        for field in ("**Type:** [one-off (this item only) or durable (standing rule)]", "**Scope and effective date:**", "**Supersedes:**"):
            self.assertIn(field, t)



class StopsAndGates(unittest.TestCase):
    def setUp(self):
        self.t = text("core/STOPS_AND_GATES.md")

    def test_blocked_path_is_a_reported_stop(self):
        self.assertIn("stop the affected action and record the block. Never reach the same effect by a quieter route", self.t)
        self.assertIn("The only ways forward are official access, an approved alternative or a human doing it.", self.t)

    def test_approval_gates_are_separate(self):
        self.assertIn("Wording and risk review, publishing, and sending or spending are separate gates.", self.t)
        self.assertIn("Each approval request names exactly one gate, and a yes on one gate never carries over to another", self.t)


if __name__ == "__main__":
    unittest.main()
