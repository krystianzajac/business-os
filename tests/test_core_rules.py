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


if __name__ == "__main__":
    unittest.main()
