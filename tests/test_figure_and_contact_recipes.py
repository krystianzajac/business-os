"""The label-financial-figures and verify-contact-and-pipeline-history recipes: the worked figure example passes the
recipe's own rules, the contact evidence is the same in the recipe, the index and Finance R10, and the Finance registry
entry declares both recipes. Read-only; nothing is written.

Run: python3 -I -m unittest discover -s tests -v   (from the repository root)
"""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIGURES = ROOT / "recipes" / "label-financial-figures" / "RECIPE.md"
CONTACT = ROOT / "recipes" / "verify-contact-and-pipeline-history" / "RECIPE.md"
FUNDING = ("received", "binding", "non-binding", "interest")


def section(text: str, title: str) -> str:
    return text.split(f"\n## {title}\n", 1)[1].split("\n## ", 1)[0]


def amount(cell: str) -> int:
    assert re.fullmatch(r"\d{1,3}(?:,\d{3})*", cell), cell
    return int(cell.replace(",", ""))


class FigureExample(unittest.TestCase):
    """The worked example meets step 4 and the funding rule of the recipe it sits in."""

    def setUp(self):
        self.text = FIGURES.read_text(encoding="utf-8")
        self.labels = re.findall(r"^- \*\*([a-z -]+)\*\*:", section(self.text, "Figure labels"), re.M)
        self.rule = section(self.text, "The funding rule")
        self.rows = [[c.strip() for c in line.strip("|").split("|")] for line in self.rule.splitlines()
                     if line.startswith("| ") and not line.startswith("| Line ")]

    def test_the_label_list_is_the_one_the_recipe_names(self):
        self.assertEqual(self.labels, ["read back", "estimate", "assumption", "interest", "non-binding", "binding", "received"])
        self.assertNotIn("verified", self.labels)

    def test_shared_fields_state_entity_currency_and_a_timestamp_with_timezone(self):
        m = re.search(r"Entity: ([^.]+Ltd)\. Currency: ([A-Z]{3})\. As at: (\d{4}-\d{2}-\d{2} \d{2}:\d{2} [A-Za-z_]+/[A-Za-z_]+)\. "
                      r"These three fields apply to every row below\.", self.rule)
        self.assertIsNotNone(m, "entity, currency and as-at (date, time and IANA timezone) stated once for every row")

    def test_every_row_has_one_label_a_source_and_an_amount(self):
        self.assertGreaterEqual(len(self.rows), 5)
        for line, value, label, source in self.rows:
            amount(value)
            self.assertIn(label, self.labels, line)
            self.assertTrue(source, line)

    def test_each_funding_state_has_its_own_row_and_nothing_is_totalled(self):
        labels = [r[2] for r in self.rows]
        for state in FUNDING:
            self.assertEqual(labels.count(state), 1, state)
        self.assertFalse(any("total" in r[0].lower() for r in self.rows))

    def test_the_receipt_is_already_in_cash_and_not_added_again(self):
        by = {r[2]: r for r in self.rows}
        cash, received = amount(by["read back"][1]), amount(by["received"][1])
        self.assertGreaterEqual(cash, received)
        self.assertIn("already in cash at bank, never added again", by["received"][3])
        self.assertIn(f"includes the {by['received'][1]} received", by["read back"][3])

    def test_the_wrong_total_is_the_double_count_it_names(self):
        wrong = int(re.search(r'Wrong: "Cash and funding: ([\d,]+) GBP\."', self.rule).group(1).replace(",", ""))
        self.assertEqual(wrong, sum(amount(r[1]) for r in self.rows))

    def test_amounts_are_marked_invented(self):
        self.assertIn("Fernhill Software Ltd is a fictional company and every amount is invented.", self.rule)


class ContactEvidence(unittest.TestCase):
    """Contacted rests on the sent message; replied on the party's incoming reply, everywhere it is stated."""

    def test_the_recipe_steps(self):
        t = CONTACT.read_text(encoding="utf-8")
        self.assertIn("To claim a send, read the authoritative sent folder. To claim a reply, read the received message from that party.", t)
        self.assertIn("a case with a sent message and no incoming reply cannot move to a replied stage", t)
        self.assertNotIn("sent-mail read-back before a contacted or replied", t)

    def test_index_and_finance_r10_agree(self):
        index = (ROOT / "recipes" / "README.md").read_text(encoding="utf-8")
        routes = (ROOT / "playbooks" / "finance" / "ROUTES.md").read_text(encoding="utf-8")
        self.assertIn("a contacted stage on the sent message, a replied stage on the party's incoming reply", index)
        self.assertIn("a contacted stage needs the outgoing message read back from the sent folder, and a replied stage needs the party's incoming reply", routes)
        for t in (index, routes):
            self.assertNotIn("sent-mail read-back", t)
            self.assertNotIn("reads back the sent mail before a contacted or replied", t)


class FinanceRegistry(unittest.TestCase):
    def test_finance_declares_the_recipes_its_rules_link(self):
        pk = {p["id"]: p for p in json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["packages"]}
        declared = pk["finance"].get("recipes", [])
        finance = ROOT / "playbooks" / "finance"
        linked = set(re.findall(r"\(\.\./\.\./recipes/([a-z0-9-]+)/RECIPE\.md\)",
                                (finance / "CORE_RULES.md").read_text(encoding="utf-8") + (finance / "ROUTES.md").read_text(encoding="utf-8")))
        self.assertEqual(linked, {"choose-follow-up-route", "label-financial-figures", "one-list-of-decisions", "screen-and-enrich-contact-list", "verify-contact-and-pipeline-history", "work-with-other-agents"})
        self.assertLessEqual(linked, set(declared))
        for i in declared:
            self.assertEqual(pk[i]["type"], "recipe", i)


if __name__ == "__main__":
    unittest.main()
