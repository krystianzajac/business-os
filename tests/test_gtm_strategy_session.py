"""The GTM strategy session: nine questions in order, one question each, a one-page plan, and a skill that opens them."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
T = ROOT / "playbooks/gtm/TEMPLATES"
BUNDLED = re.compile(r",? and (?:who|what|when|whose|how|is|are|from|why)\b", re.I)


class StrategySession(unittest.TestCase):
    def questions(self, text=None):
        text = text if text is not None else (T / "GTM_STRATEGY_QUESTIONS.md").read_text(encoding="utf-8")
        return re.findall(r"^- \*\*(G\d+)\*\* \(([^)]+)\): (.+)$", text, re.M)

    def test_nine_questions_in_the_agreed_order_each_a_single_question(self):
        qs = self.questions()
        self.assertEqual([q[0] for q in qs], ["G%d" % n for n in range(1, 10)])
        for _, _, line in qs:
            self.assertEqual(line.count("?"), 1, line)
            self.assertNotRegex(line.split("?")[0], BUNDLED, line)

    def test_a_bundled_question_is_refused(self):
        bad = "- **G1** (Who): Who is your best customer, and who would you turn away?"
        (_, _, line), = self.questions(bad)
        self.assertRegex(line.split("?")[0], BUNDLED)

    def test_the_rules_are_stated(self):
        t = (T / "GTM_STRATEGY_QUESTIONS.md").read_text(encoding="utf-8")
        for words in ("One plain question per message", "recommendation", "show the outline", "Nothing is saved as the plan until the owner says yes", "stays an `ASSUMPTION`"):
            self.assertIn(words.lower(), t.lower(), words)

    def test_the_plan_has_the_nine_headings_and_hands_off(self):
        t = (T / "GTM_PLAN_ONE_PAGE.md").read_text(encoding="utf-8")
        rows = re.findall(r"^\| (\d) \| ", t, re.M)
        self.assertEqual(rows, [str(n) for n in range(1, 10)])
        for name in ("IDEAL_CUSTOMER_PROFILE", "POSITIONING_AND_MESSAGING", "CAMPAIGN_BRIEF", "PRICING_AND_PACKAGING"):
            self.assertIn(name, t)
        self.assertIn("owner decides", t)
        self.assertTrue(t.rstrip().splitlines()[-1].startswith("- [ ]"), "ends with its checklist")

    def test_row_four_holds_approved_claims_only(self):
        t = (T / "GTM_PLAN_ONE_PAGE.md").read_text(encoding="utf-8")
        row = [l for l in t.splitlines() if l.startswith("| 4 |")][0]
        self.assertIn("Approved wording only", row)
        self.assertIn("is not written here", row)
        self.assertNotIn("or `UNPROVEN`", row)

    def test_the_campaign_brief_has_a_paid_search_plan(self):
        t = (T / "CAMPAIGN_BRIEF.md").read_text(encoding="utf-8")
        for words in ("Intent tiers", "Ad groups", "Negative keywords", "Landing page per group", "Budget ceiling"):
            self.assertIn(words, t)

    def test_the_skill_has_a_name_and_a_description_and_opens_the_pages(self):
        t = (ROOT / "skills/gtm-strategy-session/SKILL.md").read_text(encoding="utf-8")
        head = t.split("---")[1]
        self.assertEqual(sorted(re.findall(r"^([a-z-]+):", head, re.M)), ["description", "name"])
        for page in re.findall(r"`((?:playbooks|recipes)/[^`]+)`", t):
            self.assertTrue((ROOT / page).is_file(), page)
        self.assertIn("never send", t.lower())

    def test_links_in_the_new_pages_resolve(self):
        for name in ("GTM_STRATEGY_QUESTIONS.md", "GTM_PLAN_ONE_PAGE.md"):
            f = T / name
            for target in re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", f.read_text(encoding="utf-8")):
                if not re.match(r"[a-z]+:", target):
                    self.assertTrue((f.parent / target).resolve().exists(), (name, target))


if __name__ == "__main__":
    unittest.main()
