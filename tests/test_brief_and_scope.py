"""The brief-and-scope recipe (RM-PB-019): it meets the recipe contract, its templates and worked examples carry every
required section, its question banks stay short, and every link it makes resolves. Read-only; nothing is written.

Run: python3 -I -m unittest discover -s tests -v   (from the repository root)
"""
from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import validate  # noqa: E402

HERE = ROOT / "recipes" / "brief-and-scope"
BRIEF_SECTIONS = ("Outcome", "Why", "Done when", "Scope in", "Scope out", "Constraints", "Stakeholders", "Deadline",
                  "Next action", "Assumptions and unknowns", "Spec needed?", "Answer log", "Confirmation")
SPEC_SECTIONS = ("Users and situations", "Requirements and acceptance", "Quality requirements", "Data and interfaces",
                 "Out of scope", "Open questions and assumptions", "Trace")
BANKS = {"CORE.md": 8, "CODING.md": 5, "PROJECT.md": 5, "PRODUCT_DESIGN.md": 6, "OTHER_DEPARTMENTS.md": 2}
CANDIDATES = ("customer-experience", "executive-management", "finance", "it-cybersecurity", "legal-compliance", "operations",
              "people-culture", "project-management", "quality-management")
BUNDLED = re.compile(r",? and (?:who|what|when|whose|how|is|are|from|why)\b", re.I)
QUESTION = re.compile(r"^- \*\*([A-Z]\d+)\*\* \(", re.M)


def headings(text: str) -> list[str]:
    return [h.strip() for h in re.findall(r"^#{2,4} (.+)$", text, re.M)]


def read(rel: str) -> str:
    return (HERE / rel).read_text(encoding="utf-8")


class Contract(unittest.TestCase):
    def test_the_recipe_validates_against_the_recipe_contract(self):
        self.assertEqual(validate.check_recipe(read("RECIPE.md")), [])
        self.assertEqual([e for e in validate.check_recipes(ROOT) if "brief-and-scope" in e], [])

    def test_the_core_fields_of_the_contract_are_present(self):
        h = headings(read("RECIPE.md"))
        for field in ("Outcome", "When to use, and not", "Steps", "Human touchpoints", "Authority and limits", "Chain",
                      "Private configuration", "Acceptance evidence", "Evidence level"):
            self.assertIn(field, h)

    def test_every_listed_trigger_has_its_fields(self):
        """Contract section 3: A for the listed triggers, B for sensitive and reliance, and each trigger's own field."""
        t = read("RECIPE.md")
        cls = re.search(r"^\| Classification \| (.+) \|$", t, re.M).group(1).split(", ")
        self.assertLessEqual(set(cls), validate.TRIGGERS)
        h = headings(t)
        for field in ("Inputs and provenance", "Preflight", "Timeout and stop", "Idempotency and reconciliation", "Fallback"):
            self.assertIn(field, h)
        if validate.PERSON_CHECKS & set(cls):
            self.assertIn("Person checks", h)
        self.assertIn("**Authority, here:** none from this recipe.", t)

    def test_registered_once_at_the_recipes_version_and_indexed(self):
        pk = [p for p in json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["packages"] if p["id"] == "brief-and-scope"]
        self.assertEqual(len(pk), 1)
        self.assertEqual((pk[0]["type"], pk[0]["path"], pk[0]["entry"], pk[0]["version"]),
                         ("recipe", "recipes/brief-and-scope", "RECIPE.md", "0.2.0-rc.1"))
        self.assertIn("recipe-contract", pk[0]["requires"])
        self.assertIn("(brief-and-scope/RECIPE.md)", (ROOT / "recipes/README.md").read_text(encoding="utf-8"))


class Behaviour(unittest.TestCase):
    """The rules the founder asked for are written in the steps, not only implied."""

    def setUp(self):
        self.t = read("RECIPE.md")

    def test_interview_rules(self):
        for words in ("one question per message", "Plain words", "Drop every question whose answer is already known",
                      "would not change the outcome", "verbatim", "Hard cap: 10 questions", "Stop as soon as the brief is complete"):
            self.assertIn(words, self.t)

    def test_assumptions_are_marked_and_confirmation_is_one_tap(self):
        for words in ("`ASSUMPTION`", "`UNKNOWN`", "Confirm in one tap", "A dictated or ambiguous reply is asked back"):
            self.assertIn(words, self.t)

    def test_spec_rule_is_stated(self):
        rule = self.t.split("## When a functional spec is needed")[1].split("\n## ")[0]
        for reason in ("Many hands", "Many behaviours", "Someone else accepts", "It went wrong before"):
            self.assertIn(reason, rule)
        self.assertIn("Size, cost or risk alone do not call for a spec", rule)

    def test_captured_ideas_wait_for_their_owner(self):
        self.assertIn("Not for a captured idea", self.t)

    def test_sending_is_irreversible_and_covered_by_a_named_mandate(self):
        """Review of 8c1813d, finding 1: every send is classified, covered, and the reminder lives in a numbered step."""
        cls = re.search(r"^\| Classification \| (.+) \|$", self.t, re.M).group(1).split(", ")
        self.assertIn("irreversible", cls)
        self.assertIn("draft-only", re.search(r"^\| Status \| (.+) \|$", self.t, re.M).group(1))
        mandate = self.t.split("## Approval before the effect, or standing mandate")[1].split("\n## ")[0]
        for words in ("standing intake mandate", "records before first use", "requester named on the commissioned item",
                      "one reminder per question", "a person sends it", "outside the mandate"):
            self.assertIn(words, mandate)
        steps = self.t.split("## Steps")[1].split("\n## ")[0]
        step4 = re.search(r"^4\. .+$", steps, re.M).group(0)
        for words in ("one reminder", "counts as a send", "stop asking", "Never a second reminder"):
            self.assertIn(words, step4)
        self.assertNotIn("one reminder", self.t.split("## Timeout and stop")[1].split("\n## ")[0].replace("Step 4 sets the one reminder", ""))


class Templates(unittest.TestCase):
    def test_the_brief_template_has_every_required_section(self):
        h = headings(read("templates/BRIEF.md"))
        for s in BRIEF_SECTIONS:
            self.assertIn(s, h, s)

    def test_the_spec_template_has_every_required_section(self):
        h = headings(read("templates/FUNCTIONAL_SPEC.md"))
        for s in SPEC_SECTIONS:
            self.assertIn(s, h, s)

    def test_a_template_missing_a_section_is_noticed(self):
        """Negative control: the check above fails if a section is removed."""
        t = read("templates/BRIEF.md").replace("## Done when", "## Finished")
        self.assertNotIn("Done when", headings(t))


class QuestionBanks(unittest.TestCase):
    def test_four_variants_and_a_core_each_short(self):
        for name, cap in BANKS.items():
            t = read(f"questions/{name}")
            ids = QUESTION.findall(t)
            self.assertTrue(ids, name)
            self.assertLessEqual(len(ids), cap, name)
            self.assertEqual(len(ids), len(set(ids)), name)
            for section in ("Produces", "Questions"):
                self.assertIn(section, headings(t), (name, section))
            if name != "CORE.md":
                self.assertIn("Adds to the brief", headings(t), name)

    def test_each_question_is_one_question(self):
        """Review of 8c1813d, finding 2: no default bundles two questions; department questions included."""
        for name in BANKS:
            t = read(f"questions/{name}")
            for line in re.findall(r"^- \*\*[A-Z]\d+\*\* \(.+$", t, re.M):
                self.assertLessEqual(line.count("?"), 1, (name, line))
                self.assertNotRegex(line.split("?")[0], BUNDLED, (name, line))
        rows = [l.split(" | ")[1] for l in read("questions/OTHER_DEPARTMENTS.md").splitlines() if l.startswith("| ") and "](" in l]
        self.assertEqual(len(rows), 9)
        for q in rows:
            self.assertEqual(q.count("?"), 1, q)
            self.assertNotRegex(q.split("?")[0], BUNDLED, q)

    def test_done_when_needs_evidence_and_asks_only_what_is_missing(self):
        c3 = re.search(r"^- \*\*C3\*\* .+$", read("questions/CORE.md"), re.M).group(0)
        self.assertNotIn("Never skip", c3)
        for words in ("Skip if: the request or a linked source already gives checks", "cite it as the evidence", "ask only for the missing part"):
            self.assertIn(words, c3)
        self.assertIn("a follow-up is a new question and counts against the cap", read("RECIPE.md"))

    def test_the_core_covers_every_field_it_asks_about(self):
        t = read("questions/CORE.md")
        for field in ("Outcome", "Why", "Done when", "Scope out", "Constraints", "Stakeholders", "Deadline", "Next action"):
            self.assertIn(f"({field})", t)

    def test_variants_produce_what_was_asked(self):
        for name, words in (("CODING.md", ("acceptance criteria", "given, when, then", "FEATURE_SPEC.md")),
                            ("PROJECT.md", ("PROJECT_CHARTER.md", "do nothing")),
                            ("PRODUCT_DESIGN.md", ("problem statement", "jobs", "success metrics", "assumptions to test")),
                            ("OTHER_DEPARTMENTS.md", ("task brief", "initiative brief"))):
            t = read(f"questions/{name}").lower()
            for w in words:
                self.assertIn(w.lower(), t, (name, w))


class Examples(unittest.TestCase):
    EXAMPLES = sorted((HERE / "examples").glob("*.md"))

    def test_two_invented_examples_with_every_brief_section(self):
        self.assertEqual(len(self.EXAMPLES), 2)
        for f in self.EXAMPLES:
            t = f.read_text(encoding="utf-8")
            self.assertIn("*Fictional example.", t, f.name)
            h = headings(t)
            for s in BRIEF_SECTIONS:
                self.assertIn(s, h, (f.name, s))
            self.assertRegex(t, r"- How: (tap|typed)", f.name)

    def test_the_spec_appears_only_where_the_rule_says_so(self):
        for f in self.EXAMPLES:
            t = f.read_text(encoding="utf-8")
            needed = re.search(r"Spec needed\?\n\n(Yes|No)", t).group(1) == "Yes"
            h = headings(t)
            self.assertEqual(needed, all(s in h for s in SPEC_SECTIONS), f.name)
            self.assertTrue(needed or not any(s in h for s in SPEC_SECTIONS), f.name)

    def test_no_example_asks_more_than_the_cap(self):
        for f in self.EXAMPLES:
            log = f.read_text(encoding="utf-8").split("Answer log")[1].split("Confirmation")[0]
            rows = re.findall(r"^\| (\d+) \|", log, re.M)
            self.assertTrue(0 < len(rows) <= 10, f.name)


class CandidateLinks(unittest.TestCase):
    """Review of 8c1813d, finding 3: the candidates gain an optional reference, not a new intake requirement."""

    def test_each_candidate_links_it_as_optional_and_adds_no_gate(self):
        for p in CANDIDATES:
            t = (ROOT / "playbooks" / p / "START_HERE.md").read_text(encoding="utf-8")
            named = [l for l in t.splitlines() if "brief-and-scope" in l]
            rows = [l for l in named if l.startswith("| [brief-and-scope](../../recipes/brief-and-scope/RECIPE.md) |")]
            lines = [l for l in named if l not in rows]
            self.assertEqual((len(rows), len(lines)), (1, 1), p)
            self.assertTrue(rows[0].endswith("| Draft only: prepare and show |"), p)
            self.assertTrue(lines[0].startswith("**Briefs and scoping (optional reference):**"), p)
            self.assertIn("It adds no gate, step or requirement to this playbook", lines[0])
            for bad in ("before starting", "must", "agree a"):
                self.assertNotIn(bad, lines[0] + rows[0], (p, bad))
            self.assertIn("It is not required: no intake step or gate is added.", (ROOT / "playbooks" / p / "CHANGELOG.md").read_text(encoding="utf-8"))


class Links(unittest.TestCase):
    def test_every_relative_link_resolves(self):
        for f in sorted(HERE.rglob("*.md")):
            for target in re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", f.read_text(encoding="utf-8")):
                if not re.match(r"[a-z]+:", target):
                    # Exempt: GTM 4.0.0 and Coding 8.0.0 renamed TEMPLATES/ to FORMS/. This recipe is pinned by hash in the nine
                    # department playbooks, so exactly these links are corrected together with those pins in the departments'
                    # next patch (known limit in playbooks/gtm/KNOWN_LIMITS.md). No other link is exempt.
                    if (f.name == "OTHER_DEPARTMENTS.md" and target in (
                            "../../../playbooks/gtm/TEMPLATES/RECORDS.md", "../../../playbooks/gtm/TEMPLATES/CAMPAIGN_BRIEF.md")) or (
                            (f.name, target) == ("CODING.md", "../../../playbooks/coding/TEMPLATES/")):
                        continue
                    self.assertTrue((f.parent / target).resolve().exists(), f"{f.relative_to(ROOT)} -> {target}")


if __name__ == "__main__":
    unittest.main()
