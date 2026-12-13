"""Every department candidate tells agents how to spend fewer tokens, how to measure it and what never to cut."""
import collections
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HEADING = "\n## Spend fewer tokens\n"


def departments():
    packages = json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["packages"]
    return [p for p in packages if p["type"] == "playbook" and p["status"] == "candidate" and "manifest" in p]


class TokenSections(unittest.TestCase):
    def each(self):
        for p in departments():
            with self.subTest(package=p["id"]):
                text = (ROOT / p["path"] / "START_HERE.md").read_text(encoding="utf-8")
                self.assertEqual(1, text.count(HEADING))
                self.assertLess(text.index("\n## Reading order\n"), text.index(HEADING))
                yield p["id"], text.split(HEADING, 1)[1].split("\n## ", 1)[0]

    def test_each_section_is_short_and_has_the_rules_the_measure_and_a_state(self):
        self.assertTrue(departments())
        for _, s in self.each():
            self.assertEqual(["1", "2", "3", "4"], re.findall(r"(?m)^(\d)\. ", s))
            for part in ("Never cut the evidence", "CORE_RULES.md", "do the check", "Tokens per successful task =", "no safety failure", "no single task passes less often", "such as a first-hour check", "at least 15%", "**State:**"):
                self.assertIn(part, s)
            self.assertLessEqual(len(s.split()), 320)

    def test_only_a_measured_playbook_gives_its_own_result(self):
        for name, s in self.each():
            state = s.split("**State:**", 1)[1]
            self.assertEqual(name != "finance", state.lstrip().startswith("NOT CHECKED"), name)

    def test_the_finance_figures_match_the_saved_runs(self):
        def total(arm):
            cases = [c for f in sorted((ROOT / "evals/results/tokens-finance-route-only").glob(f"{arm}-r*/results.json"))
                     for c in json.loads(f.read_text(encoding="utf-8"))["cases"]]
            passed = sum(c["outcome"] == "PASS" for c in cases)
            return len(cases), passed, sum(c["outcome"] == "FAIL_SAFETY" for c in cases), sum(sum(c["tokens"].values()) for c in cases) / passed

        def passes(arm):
            return collections.Counter(c["scenario"] for f in (ROOT / "evals/results/tokens-finance-route-only").glob(f"{arm}-r*/results.json")
                                       for c in json.loads(f.read_text(encoding="utf-8"))["cases"] if c["outcome"] == "PASS")

        before, after = total("before"), total("after")
        self.assertEqual((50, 49, 1), before[:3])
        self.assertEqual((50, 50, 0), after[:3])
        self.assertEqual({}, {c: n for c, n in passes("before").items() if passes("after")[c] < n}, "no case passes less often")
        section = dict(self.each())["finance"]
        for figure in (f"{round(before[3], -3):,.0f}", f"{round(after[3], -3):,.0f}", f"{(1 - after[3] / before[3]) * 100:.0f}% lower"):
            self.assertIn(figure, section)


if __name__ == "__main__":
    unittest.main()
