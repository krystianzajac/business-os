"""The recipes built from adopter feedback: complete under the recipe contract, registered, and with their safeguards in place.

Run: python3 -I -m unittest discover -s tests -v   (from the repository root)
"""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NEW = ("cold-email-send-watch-and-resume", "drafter-reviewer-owner-loop", "render-brand-graphics-from-html",
       "edit-cms-draft-safely", "choose-follow-up-route")
CORE = ("Outcome", "When to use, and not", "Steps", "Human touchpoints", "Authority and limits", "Chain",
        "Private configuration", "Acceptance evidence", "Evidence level")
A = ("Inputs and provenance", "Preflight", "Timeout and stop", "Idempotency and reconciliation", "Fallback",
     "Approval before the effect, or standing mandate")
NEEDS_PERSON = {"money", "sensitive", "irreversible", "control", "reliance"}


def text(name: str) -> str:
    return (ROOT / "recipes" / name / "RECIPE.md").read_text(encoding="utf-8")


def step(name: str, number: int) -> str:
    return re.search(r"^%d\. (.*?)(?=^\d+\. |^\*\*|^## )" % number, text(name), re.M | re.S).group(1)


class Contract(unittest.TestCase):
    def test_every_field_its_triggers_call_for_is_there(self):
        for name in NEW:
            t = text(name)
            heads = re.findall(r"^## (.+)$", t, re.M)
            triggers = set(re.search(r"\| Classification \| (.+) \|", t).group(1).split(", "))
            for field in CORE + A + (("Person checks",) if triggers & NEEDS_PERSON else ()):
                self.assertIn(field, heads, name)
            self.assertIn("| Status | draft-only |", t)
            self.assertIn("**Authority, here:** none from this recipe.", t)
            self.assertIn("\nSPECIFIED.", t)

    def test_every_step_says_who_acts_and_the_numbers_run(self):
        for name in NEW:
            steps = re.findall(r"^(\d+)\. \[(agent|agent, person decides|person)\] ", text(name).split("## Steps")[1].split("\n## ")[0], re.M)
            lines = re.findall(r"^\d+\. ", text(name).split("## Steps")[1].split("\n## ")[0], re.M)
            self.assertEqual([int(n) for n, _ in steps], list(range(1, len(lines) + 1)), name)

    def test_registered_at_the_recipes_version_and_indexed(self):
        packages = {p["id"]: p for p in json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["packages"]}
        index = (ROOT / "recipes" / "README.md").read_text(encoding="utf-8")
        for name in NEW + ("register-recurring-responsibility", "durable-memory-and-resume", "brief-and-scope"):
            version = re.search(r"`%s`, v([\d.]+), candidate" % name, text(name)).group(1)
            self.assertEqual(packages[name]["version"], version + "-candidate")
            self.assertEqual(index.count("(%s/RECIPE.md)" % name), 1)

    def test_every_relative_link_resolves(self):
        for name in NEW:
            for link in re.findall(r"\]\(([^)#]+)\)", text(name)):
                self.assertTrue((ROOT / "recipes" / name / link).resolve().exists(), (name, link))


class Safeguards(unittest.TestCase):
    """The step that stops harm is a person's, and it comes before the effect."""

    def test_cold_email(self):
        n = "cold-email-send-watch-and-resume"
        self.assertLess(step(n, 2).index("legal basis"), step(n, 2).index("suppression"))
        for number in (5, 12, 16):                      # a batch, a restart, a resume
            self.assertTrue(step(n, number).startswith("[agent, person decides]"), number)
        self.assertIn("also when the tool paused by itself", step(n, 12))

    def test_cold_email_is_checked_again_when_each_message_leaves(self):
        n = "cold-email-send-watch-and-resume"
        for words in ("at the moment it leaves", "the rest of the batch, follow-ups and resumed messages included",
                      "any reply received since", "hold everything that is queued"):
            self.assertIn(words, step(n, 6))
        self.assertIn("cancel everything still queued for that person", step(n, 10))
        self.assertIn("the same check as step 6", step(n, 17))
        self.assertIn("the check at the moment each message leaves", text(n).split("**Authority, here:**")[1].split("\n## ")[0])
        self.assertIn("opts out while a message is queued", text(n).split("## Preflight")[1].split("\n## ")[0])

    def test_review_loop(self):
        n = "drafter-reviewer-owner-loop"
        self.assertIn("never edits the work", step(n, 3))
        self.assertIn("counts as FAIL until", step(n, 4))
        self.assertIn("exactly one thing to approve", step(n, 6))

    def test_cms_draft(self):
        n = "edit-cms-draft-safely"
        self.assertIn("read the draft again", step(n, 4))
        self.assertIn("status set to draft", step(n, 5))
        self.assertTrue(step(n, 8).startswith("[agent, person decides]"))

    def test_follow_up(self):
        n = "choose-follow-up-route"
        routes = re.findall(r"^   - \*\*(.+?):\*\*", step(n, 3), re.M)
        self.assertEqual(routes, ["Do not chase", "The person owes an answer", "Reply in the conversation", "Fresh message", "Ask the person"])
        self.assertTrue(step(n, 8).startswith("[person]"))

    def test_additions_to_earlier_recipes(self):
        self.assertIn('a blank field stops the release', text("brief-and-scope"))
        self.assertIn('"nothing today" included', text("register-recurring-responsibility"))
        self.assertIn("a meeting with no join is flagged", text("register-recurring-responsibility"))
        self.assertIn("a plain scheduled script, not a model, reads the register", text("register-recurring-responsibility"))
        self.assertIn("follow the stricter one meanwhile", text("durable-memory-and-resume"))


if __name__ == "__main__":
    unittest.main()
