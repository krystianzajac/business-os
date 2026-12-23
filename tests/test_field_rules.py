"""Rules added to the GTM and Finance playbooks and the shared recipes: each sentence is in its page,
and the two new draft recipes are complete, registered and indexed. Removing a rule makes a test fail.

Run: python3 -I -m unittest discover -s tests -p test_field_rules.py -v   (from the repository root)
"""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NEW = ("update-local-overlay", "screen-and-enrich-contact-list")


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def recipe(name: str) -> str:
    return read("recipes/%s/RECIPE.md" % name)


def step(name: str, number: int) -> str:
    return re.search(r"^%d\. (.*?)(?=^\d+\. |^\*\*|^## )" % number, recipe(name), re.M | re.S).group(1)


class Present(unittest.TestCase):
    def has(self, path: str, *phrases: str):
        text = read(path)
        for phrase in phrases:
            self.assertIn(phrase, text, "%s: %s" % (path, phrase))

    def test_gtm_pages(self):
        g = "playbooks/gtm/"
        self.has(g + "BOOTSTRAP/FIRST_HOUR.md", "one named decision owner for each tool or service", "that owner decides")
        self.has(g + "OPERATIONS/WORK_ENGINE.md", "An ideas list, a content library or a backlog is not a commission",
                 "nothing is drafted from it, until the owner asks for that item or an approved plan or standing mandate already covers it")
        self.has(g + "OPERATIONS/REVIEW_AND_APPROVALS.md", "6. **Sweep the parent, and check the live page.**",
                 "sweep the unpublished source article and every companion", "against the live primary page, not an earlier summary")
        self.has(g + "ROUTES/market-research.md", "whose duty it describes and which buyer it applies to", "is not used")
        self.has(g + "FORMS/PRICING_AND_PACKAGING.md", "Record the shape each takes (per job, subscription, one-off or service)", "hypothesis until buyers confirm")

    def test_finance_route_r10(self):
        self.has("playbooks/finance/ROUTES.md", "Open with the tier the record shows, not the tone the owner last asked for",
                 "a live thread is answered in the thread", "a stale thread starts afresh and says when you last spoke",
                 "no pretended familiarity", "applies to verified relationships unless the owner says otherwise",
                 "list every unsent draft and queued item, not only new ones", "move later-round targets out of the current batch",
                 "read it in a primary record; if you cannot, leave it out", "recipes/screen-and-enrich-contact-list/RECIPE.md")

    def test_the_review_page_still_keeps_its_first_five_rules(self):
        text = read("playbooks/gtm/OPERATIONS/REVIEW_AND_APPROVALS.md")
        for number, words in ((1, "Claims, word for word."), (2, "One gate per request."), (3, "Look at what the audience will see."),
                              (4, "Checks first, then the challenge, then the approver."), (5, "`PASS_WITH_CONDITIONS` counts as a fail.")):
            self.assertIn("%d. **%s" % (number, words), text)

    def test_shared_recipes(self):
        self.assertIn("a past role, project, introduction or right", recipe("verify-contact-and-pipeline-history"))
        self.assertIn("read it in a primary record; if you cannot, leave it out", step("verify-contact-and-pipeline-history", 4))
        self.assertIn("list every unsent draft and queued item, not only new ones", recipe("choose-follow-up-route"))
        self.assertIn("a specialist role owns that kind of work, it owns the responsibility, not the lead", step("register-recurring-responsibility", 3))


class ColdEmail(unittest.TestCase):
    n = "cold-email-send-watch-and-resume"

    def test_status_throughput_hand_off_and_closing(self):
        self.assertIn("from the number of sends the tool really made in each window, not from the configured gap", step(self.n, 4))
        self.assertIn("Read the status of every campaign too, and log it: a campaign the tool paused goes to step 12", step(self.n, 7))
        self.assertIn("what the tool counts towards its own automatic pause", step(self.n, 11))
        self.assertIn("the same day the CRM holds the contact and a deal at the first stage, dated from the reply", step(self.n, 13))
        closing = step(self.n, 18)
        for words in ("record the final results", "pause every routine that only served it", "keep watching replies until the last date one is expected", "vendor key rotation"):
            self.assertIn(words, closing)
        self.assertTrue(closing.startswith("[agent, person decides]"))

    def test_the_safeguards_they_sit_beside_are_unchanged(self):
        self.assertIn("A person decides every restart, also when the tool paused by itself", step(self.n, 12))
        self.assertIn("They start again only if a person says so", step(self.n, 13))
        self.assertIn("never switch to a personal mailbox", recipe(self.n))

    def test_acceptance_evidence_checks_them(self):
        evidence = recipe(self.n).split("## Acceptance evidence")[1].split("\n## ")[0]
        for words in ("every day's log shows each campaign's status", "each positive reply has its contact and deal", "a stopped programme has its close-out record"):
            self.assertIn(words, evidence)


class NewRecipes(unittest.TestCase):
    def test_complete_registered_and_indexed(self):
        packages = {p["id"]: p for p in json.loads(read("packages.json"))["packages"]}
        index = read("recipes/README.md")
        for name in NEW:
            text = recipe(name)
            for head in ("Outcome", "When to use, and not", "Steps", "Human touchpoints", "Authority and limits", "Chain",
                         "Private configuration", "Acceptance evidence", "Evidence level"):
                self.assertIn("\n## %s\n" % head, text, (name, head))
            self.assertIn("| Status | draft-only |", text)
            self.assertIn("**Authority, here:** none from this recipe.", text)
            self.assertIn("\nSPECIFIED. Not yet tested in use.", text)
            body = text.split("## Steps")[1].split("\n## ")[0]
            tags = re.findall(r"^(\d+)\. \[(agent|agent, person decides|person)\] ", body, re.M)
            self.assertEqual([int(n) for n, _ in tags], list(range(1, len(re.findall(r"^\d+\. ", body, re.M)) + 1)), name)
            version = re.search(r"`%s`, v([\d.]+-rc\.\d+), candidate" % name, text).group(1)
            self.assertEqual(packages[name]["version"], version)
            self.assertEqual(packages[name]["status"], "candidate")
            self.assertEqual(index.count("(%s/RECIPE.md)" % name), 1)
            for link in re.findall(r"\]\(([^)#]+)\)", text):
                self.assertTrue((ROOT / "recipes" / name / link).resolve().exists(), (name, link))
            self.assertTrue((ROOT / "recipes" / name / "NOTICE.md").exists())

    def test_overlay_never_drops_a_safeguard_for_being_long_or_repeated(self):
        n = "update-local-overlay"
        self.assertIn("deletion log", step(n, 3))
        self.assertIn("is never removed because it looks long, old or repeated", step(n, 3))
        self.assertIn("if the base is weaker, it stays as a local variance", step(n, 3))
        self.assertIn("did not write the new overlay", step(n, 5))
        self.assertTrue(step(n, 6).startswith("[agent, person decides]"))
        self.assertIn("Every old rule is in the new overlay, moved elsewhere, on the owner's open list, or in the deletion log", recipe(n))
        self.assertIn("never to install", recipe(n))

    def test_screening_rules(self):
        n = "screen-and-enrich-contact-list"
        self.assertIn("A blank title, firm or thesis is never a reason to drop a warm contact", step(n, 2))
        self.assertIn("before enriching or staging", step(n, 3))
        self.assertIn("never dropped silently", step(n, 4))
        self.assertIn("Before any bulk CRM write, show the funnel", step(n, 5))
        self.assertTrue(step(n, 5).startswith("[agent, person decides]"))
        self.assertIn("two independent signals", step(n, 6))
        self.assertIn("Otherwise keep both and flag them", step(n, 6))
        self.assertIn("Send nothing", step(n, 7))

    def test_finance_declares_and_lists_the_screening_recipe(self):
        packages = {p["id"]: p for p in json.loads(read("packages.json"))["packages"]}
        self.assertIn("screen-and-enrich-contact-list", packages["finance"]["recipes"])
        for page in ("COOKBOOK.md", "START_HERE.md"):
            self.assertIn("recipes/screen-and-enrich-contact-list/RECIPE.md", read("playbooks/finance/" + page))


if __name__ == "__main__":
    unittest.main()
