"""The recipe for answering a regulator states its rules, and its invented example keeps them.

Run: python3 -I -B -m unittest discover -s tests -p test_answer_a_regulators_challenge.py
"""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "recipes" / "answer-a-regulators-challenge"
TEXT = (FOLDER / "RECIPE.md").read_text(encoding="utf-8")
EXAMPLE = (FOLDER / "templates" / "EXAMPLE_NOTE.md").read_text(encoding="utf-8")


def section(page, title):
    found = re.search(r"^## %s\n(.*?)(?=^## |\Z)" % re.escape(title), page, re.M | re.S)
    return found.group(1).strip() if found else ""


def problems(page):
    """What is wrong with the example note; empty when it keeps every rule."""
    found = []
    if not re.search(r"^\*\*Reply due \d{4}-\d\d-\d\d\..*holding reply", page, re.M):
        found.append("deadline and holding reply not first")
    asked = re.search(r"^The request: (.+)$", page, re.M)
    rows = [[c.strip() for c in line.strip("|").split("|")] for line in section(page, "Who was involved").splitlines()[2:]]
    if not asked or all(row[0].lower() in asked.group(1).lower() for row in rows):
        found.append("nobody found beyond the request")
    if not rows or any(not re.match(r"(read$|not read: )", row[2]) for row in rows):
        found.append("a party is not marked read or not read")
    sources = re.findall(r"[A-Z]\d", " ".join(re.findall(r"^- ([A-Z0-9, ]+):", section(page, "Sources"), re.M)))
    cited = set(re.findall(r"\[([A-Z]\d)\]", page))
    if not cited <= set(sources):
        found.append("a quotation without a source")
    readings = section(page, "Two readings")
    if "| For the company | For the regulator |" not in readings or "cuts the other way" not in readings:
        found.append("two readings or the example that cuts the other way are missing")
    for line in section(page, "Who was involved").splitlines():
        letter = re.search(r"From a lawyer's letter: \"(.+?)\"", line)
        if letter and any(s.strip() in section(page, "Holding reply, for the director to send now") for s in letter.group(1).split(".") if s.strip()):
            found.append("a lawyer's words are in the reply")
    if "a lawyer's letter" not in page or "until the lawyer agrees" not in page:
        found.append("the protected part is not marked")
    if "We accept" not in section(page, "Concessions in the draft reply") or "We accept" in section(page, "Holding reply, for the director to send now"):
        found.append("the concession is not flagged, or is still in the reply")
    due = re.search(r"Reply due (\d{4}-\d\d-\d\d)", page)
    if not due or "agrees in writing, %s stands" % due.group(1) not in page or "confirm the new date in writing" not in section(page, "Holding reply, for the director to send now"):
        found.append("the first deadline does not stand until a new one is confirmed")
    if "waits for the tax adviser's written confirmation" not in section(page, "Reply with the position"):
        found.append("the position does not wait for the adviser")
    issued = re.search(r"shares issued on (\d{4}-\d\d-\d\d)", section(page, "The question"))
    issued = issued.group(1) if issued else "no date of issue"
    if not re.search(r"^- A1: .*edition in force on %s\b" % issued, section(page, "Sources"), re.M):
        found.append("the edition is not the one of the day of issue")
    if not re.search(r"worth [\d,]+ crowns .*\[F1\]", readings) or not re.search(r"^- F1: valuation by .+, signed \d{4}-\d\d-\d\d, of the assets as at %s\b" % issued, page, re.M):
        found.append("the valuation has no source, no date or is of another day")
    if not re.search(r"^> .*Relief may be withdrawn .*\[A1\]$", section(page, "The test"), re.M):
        found.append("the provision on withdrawal is not quoted")
    for title in ("Timing", "Sign-off", "Not checked", "Now and in reserve"):
        if not section(page, title):
            found.append("missing: " + title)
    return found


class Recipe(unittest.TestCase):
    def test_the_example_keeps_every_rule(self):
        self.assertEqual(problems(EXAMPLE), [])

    def test_a_changed_example_is_refused(self):
        for old, new, problem in (
                ("**Reply due 2027-09-30.", "Reference only.", "deadline and holding reply not first"),
                ("\"Ask our tax adviser how", "\"Ask the tax adviser, drafting lawyer, finance lead and first investor's adviser how", "nobody found beyond the request"),
                ("| not read: no correspondence held |", "| |", "a party is not marked read or not read"),
                ("- E2: drafting lawyer's letter", "- Drafting lawyer's letter", "a quotation without a source"),
                ("Example 2 looks helpful and cuts the other way", "Example 2 helps", "two readings or the example that cuts the other way are missing"),
                ("Please allow us 30 more days", "We do not advise on tax. Please allow us 30 more days", "a lawyer's words are in the reply"),
                ("Please allow us 30 more days", "We accept the priority. Please allow us 30 more days", "the concession is not flagged, or is still in the reply"),
                ("Until the Revenue Office agrees in writing, 2027-09-30 stands.", "", "the first deadline does not stand until a new one is confirmed"),
                ("it waits for the tax adviser's written confirmation", "ready", "the position does not wait for the adviser"),
                (" [F1], so", ", so", "the valuation has no source, no date or is of another day"),
                (", signed 2026-06-20, of", " of", "the valuation has no source, no date or is of another day"),
                ("as at 2026-06-01", "as at 2026-05-20", "the valuation has no source, no date or is of another day"),
                ("edition in force on 2026-06-01", "edition in force on 2027-06-01", "the edition is not the one of the day of issue"),
                ("sections 12(2) and 12(5), edition in force on 2026-06-01, unchanged to 2027-09-02, the day it was read.\n- G1:", "sections 12(2) and 12(5), edition in force on 2027-06-01.\n- G1: edition in force on 2026-06-01,", "the edition is not the one of the day of issue"),
                ("> 12(5) Relief may be withdrawn within two years after the end of those three years. [A1]", ">", "the provision on withdrawal is not quoted"),
                ("The time limit for an assessment; whether investors have already claimed the relief.", "", "missing: Not checked")):
            with self.subTest(problem=problem):
                self.assertEqual(EXAMPLE.count(old), 1, old)
                self.assertIn(problem, problems(EXAMPLE.replace(old, new)))

    def test_the_recipe_states_its_rules(self):
        for words in ("| Status | draft-only |", "Deadline first.", "an extension or a short holding reply is possible and who sends it",
                      "Quote the test in its own words, never from memory", "not with the names the person remembers", "what they disclaimed",
                      "Mark each one read or not read", "every version in force since it was introduced", "the strongest case for the company and the strongest for the regulator",
                      "an example that looks helpful can cut the other way", "can relief or approval be withdrawn after it ends",
                      "every sentence that accepts the regulator's reading before the position is settled", "what can be held back", "who must stand behind the written position",
                      "The agent contacts nobody", "only after the adviser has confirmed that position in writing", "stays the deadline until the regulator confirms a new one in writing", "the edition in force on the day that matters", "Every quotation, figure and date links to its source", "what was not checked",
                      "the qualified adviser decides", "nothing from them goes into the reply until the lawyer agrees", "Leave one party out of the request"):
            self.assertIn(words, TEXT)

    def test_registered_once_and_indexed_once(self):
        data = json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))
        found = [p for p in data["packages"] if p["id"] == FOLDER.name]
        self.assertEqual([(p["version"], p["status"], p["requires"]) for p in found], [("0.1.0-rc.1", "candidate", ["recipe-contract"])])
        self.assertEqual((ROOT / "recipes" / "README.md").read_text(encoding="utf-8").count("(%s/RECIPE.md)" % FOLDER.name), 1)


if __name__ == "__main__":
    unittest.main()
