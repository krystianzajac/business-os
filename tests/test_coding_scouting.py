"""Coding v6.12.0 scouting: the page keeps its items, the template keeps every field, the Scout stays read-only, every
link resolves, the released text it links to still says what the page quotes, and the released files carry the
lines the page describes. The helper's own tests run in playbooks/coding/CONTROL/tests.

Run: python3 -I -m unittest discover -s tests -v   (from the repository root)
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RELEASED = ROOT / "playbooks" / "coding"
PAGE = RELEASED / "OPERATIONS" / "SCOUTING.md"
TEMPLATE = RELEASED / "FORMS" / "SCOUT_BRIEF.md"
SCOUT = RELEASED / "AGENTS" / "scout.md"


def anchor(heading: str) -> str:
    return re.sub(r"[^a-z0-9 -]", "", heading.strip().lower()).replace(" ", "-")


class PageKeepsItsItems(unittest.TestCase):
    def setUp(self) -> None:
        self.text = PAGE.read_text(encoding="utf-8")

    def test_items(self) -> None:
        for heading in ("## 1. The step, in the Build stage", "## 2. The template",
                        "## 3. The scout brief feeds the tier and the review", "## 4. Measure it, then keep or revert",
                        "## 5. Optional helper: list test collaborators", "## Limits"):
            self.assertIn(heading, self.text)

    def test_when_and_who(self) -> None:
        self.assertIn("**Scouting:** for a T1 or T2 change that touches more than one module or is ambiguous, the Scout, "
                      "read-only and in a fresh context, first writes the scout brief", self.text)
        self.assertIn("T3 skips it.", self.text)
        self.assertIn("The Scout is not the implementer, and it never decides the tier.", self.text)
        self.assertIn("No core rule changes.", self.text)

    def test_checks_on_the_brief(self) -> None:
        self.assertIn("**The implementer checks the scout brief.**", self.text)
        self.assertIn("the implementer works from the code, not the scout brief", self.text)
        self.assertIn("**A stale scout brief is rebuilt.**", self.text)
        self.assertIn("Whenever the implementation base SHA differs from it, the Scout rebuilds the scout brief, checked "
                      "against the actual base the implementer starts from.", self.text)
        self.assertIn("rebuilds if membership (change sites, neighbours, callers, test collaborators) or contracts "
                      "changed", self.text)
        self.assertIn("no file the brief names has changed, but a new module now calls a change site. Membership "
                      "changed, so the Scout rebuilds", self.text)
        self.assertNotIn("any file it names has changed since", self.text)
        self.assertIn("A scout brief is never patched by the implementer.", self.text)

    def test_tier_never_lowered_and_review_not_replaced(self) -> None:
        self.assertIn("it never lowers the tier set by the protected tier policy", self.text)
        self.assertIn("It does not replace it.", self.text)
        self.assertIn("never only the scout brief", self.text)

    def test_measured_trial(self) -> None:
        self.assertIn("rework rounds to an accepted change; time from ready task to accepted change; cost, counting the "
                      "Scout's run as well as the implementer's", self.text)
        self.assertIn("If it lowers review coverage or test scope, revert it whatever it saves.", self.text)
        self.assertIn("Keep scouting if rework rounds or total cost (Scout included) falls, neither rises, quality does "
                      "not fall, and the median time from ready task to accepted change rises by no more than 25%. "
                      "Otherwise revert.", self.text)
        self.assertIn("before the first scouted task", self.text)

    def test_helper_honesty_described(self) -> None:
        self.assertIn("literal import matches, syntax unchecked, and say so", self.text)
        self.assertIn("It says \"none found\" only after a complete scan with no unreadable file and no unlistable "
                      "folder.", self.text)

    def test_source_is_unnamed(self) -> None:
        self.assertIn("a contributor suggested the method", self.text)

    def test_chosen_names(self) -> None:
        self.assertIn("We call the step **scouting**. The role is **the Scout**. Its output is **the scout brief**",
                      self.text)
        for f in (PAGE, TEMPLATE, SCOUT):
            self.assertLessEqual(f.read_text(encoding="utf-8").lower().count("context brief"), 1 if f == PAGE else 0,
                                 f.name)

    def test_grants_nothing(self) -> None:
        self.assertIn("They grant no authority.", self.text)
        self.assertIn("It grants no authority", TEMPLATE.read_text(encoding="utf-8"))

    def test_released_files_carry_the_lines(self) -> None:
        lines = {
            "MASTER_PLAYBOOK.md": ("**Scouting:** for a T1 or T2 change that touches more than one module or is ambiguous",
                            "A scout brief's blast radius can raise a task's tier; it never lowers the tier set by the protected tier policy."),
            "AGENTS/implementer.md": ("**Scout brief:** where the task has a scout brief, check it against the code at its SHA before coding",),
            "AGENTS/combined-reviewer.md": ("**Scout brief coverage:**",),
            "AGENTS/independent-verifier.md": ("**Scout brief coverage:**",),
            "AGENTS/lead.md": ("start the Scout for each task that needs a scout brief",),
            "FORMS/TASK_CARD.md": ("**Scout brief:** [link and SHA / not required: T3, or one module with a clear plan]",),
        }
        for rel, needles in lines.items():
            text = (RELEASED / rel).read_text(encoding="utf-8")
            for n in needles:
                self.assertIn(n, text, rel)


class LinksInsteadOfDuplicating(unittest.TestCase):
    """The page quotes released text it links to; if that text moves or changes, this fails."""

    QUOTES = {
        "MASTER_PLAYBOOK.md": ("Request only the smallest necessary task context.",
                        "Sonnet is an eligible default for bounded coding/UX/routine coordination",
                        "small authorised changes go through scoped impact analysis"),
        "ROUTES/EXISTING_SOFT.md": ("Inspect only the affected paths, current behaviour, interfaces, tests and "
                                    "relevant downstream consumers.",),
        "AGENTS/implementer.md": ("Read only the relevant original task, charter, dependencies and affected modules.",),
        "CORE_RULES.md": ("- **3.** **Roles:**", "- **8.** **Throughput:** short always-loaded rules, on-demand detailed documents"),
    }

    def test_quoted_text_still_released(self) -> None:
        for rel, quotes in self.QUOTES.items():
            text = (RELEASED / rel).read_text(encoding="utf-8")
            for q in quotes:
                self.assertIn(q, text, rel)

    def test_every_relative_link_resolves(self) -> None:
        for page in (PAGE, TEMPLATE, SCOUT):
            for target in re.findall(r"\]\(([^)\s]+)\)", page.read_text(encoding="utf-8")):
                if target.startswith("https://"):
                    continue
                path, _, frag = target.partition("#")
                f = (page.parent / path).resolve()
                self.assertTrue(f.is_file(), f"{page.name}: {target}")
                if frag:
                    heads = [anchor(h) for h in re.findall(r"^#+ (.+)$", f.read_text(encoding="utf-8"), re.M)]
                    self.assertIn(frag, heads, f"{page.name}: {target}")

    def test_release_targets_exist(self) -> None:
        for rel in ("MASTER_PLAYBOOK.md", "FORMS/TASK_CARD.md", "AGENTS/implementer.md", "AGENTS/combined-reviewer.md",
                    "AGENTS/independent-verifier.md", "AGENTS/lead.md", "OPERATIONS/LESSONS_AND_IMPROVEMENT.md",
                    "CONTROL/REVIEWER_WRITE_FENCE.md"):
            self.assertTrue((RELEASED / rel).is_file(), rel)


class TemplateAndScout(unittest.TestCase):
    def test_template_fields(self) -> None:
        text = TEMPLATE.read_text(encoding="utf-8")
        for field in ("**Built at SHA:**", "**Change sites:**", "**Bounded context and neighbours:**", "| In because |",
                      "dependency:", "test collaborator:", "**Functional description:**", "**Invariants and contracts:**",
                      "**Blast radius:**", "**Files in scope:**", "**Files explicitly out of scope:**",
                      "**Tests to run:**", "**Open questions:**", "**Stale when:**", "**Implementer check"):
            self.assertIn(field, text)
        self.assertIn("the scout brief can raise it, never lower it", text)
        self.assertIn("**Stale when:** the implementation base SHA differs from the SHA above. Then the Scout rebuilds "
                      "the scout brief; do not patch it.", text)
        self.assertIn("A changed base can add a caller or a test without changing any file named here", text)

    def test_template_is_one_page(self) -> None:
        self.assertLessEqual(len(TEMPLATE.read_text(encoding="utf-8").split()), 500)

    def test_scout_is_read_only(self) -> None:
        text = SCOUT.read_text(encoding="utf-8")
        tools = re.search(r"^tools: (.+)$", text, re.M)
        self.assertIsNotNone(tools)
        self.assertEqual([t.strip() for t in tools.group(1).split(",")], ["Read", "Grep", "Glob"])
        self.assertIn("Write nothing in the repository.", text)
        self.assertIn("the lead decides it, and a scout brief never lowers the tier", text)

