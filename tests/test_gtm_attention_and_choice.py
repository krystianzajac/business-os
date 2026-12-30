"""GTM: how much to say, how many choices, and content in exchange for an address."""
import re
import unittest
from pathlib import Path

G = Path(__file__).resolve().parents[1] / "playbooks/gtm"


def read(name):
    return (G / name).read_text(encoding="utf-8")


def section(text, number):
    return re.search(rf"(?ms)^### {number}\. .*?(?=^### )", text)[0]


class AttentionAndChoice(unittest.TestCase):
    def test_the_persona_card_asks_how_closely_the_buyer_looks_and_for_the_evidence(self):
        card = read("FORMS/BUYER_PERSONAS.md").split("### 2. Persona card", 1)[1].split("Field guidance:", 1)[0]
        head = next(l for l in card.splitlines() if l.startswith("| Field"))
        row = next(l for l in card.splitlines() if l.startswith("| How closely they look at this purchase"))
        self.assertIn("Evidence or assumption", head)
        self.assertEqual(row.count("|"), head.count("|"))

    def test_the_brief_takes_the_depth_from_the_card_and_keeps_it_an_assumption_until_tested(self):
        insight = section(read("FORMS/CAMPAIGN_BRIEF.md"), 4)
        self.assertIn("follows the persona card", insight)
        self.assertIn("It stays an assumption until a test has shown it.", insight)

    def test_the_offer_names_a_first_small_step_and_counts_the_choices(self):
        self.assertIn("count the choices the visitor sees", section(read("FORMS/CAMPAIGN_BRIEF.md"), 5))
        shop = read("ROUTES/ecommerce-cro.md")
        self.assertIn("count the options shown where the customer decides", shop)
        self.assertIn("fabricated urgency or dark pattern", shop)          # fewer options is never a reason for pressure

    def test_content_in_exchange_for_an_address_is_fair_and_never_hides_help(self):
        rule = next(l for l in read("ROUTES/newsletter-lifecycle.md").splitlines() if "Content in exchange for an address" in l)
        for words in ("says why it is not simply open", "Ask only for what the follow-up needs", "keep the follow-up to that subject",
                      "Safety information, prices and help are always open"):
            self.assertIn(words, rule)


if __name__ == "__main__":
    unittest.main()
