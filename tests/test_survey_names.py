"""The Customer experience playbook uses its own names for the customer survey; a protected survey name must not come back."""
import re
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent / "playbooks/customer-experience"
OLD = re.compile(r"\bNPS\b|NPS_|net[\s-]*promoter|\b(?:promoter|detractor|passive)s?\b", re.I)


class SurveyNames(unittest.TestCase):
    def test_the_old_name_and_group_words_stay_out(self):
        files = [f for f in BASE.rglob("*") if f.is_file()]
        self.assertGreater(len(files), 40)
        for f in files:
            with self.subTest(file=f.relative_to(BASE).as_posix()):
                self.assertIsNone(OLD.search(f.name))
                self.assertIsNone(OLD.search(f.read_text(encoding="utf-8")))

    def test_the_survey_template_defines_its_own_measure(self):
        text = (BASE / "templates/CUSTOMER_SURVEY_PROGRAMME.md").read_text(encoding="utf-8")
        self.assertIn("% happy (9 to 10) minus % unhappy (0 to 6)", text)
        self.assertIn("The question and the score are our own wording", text)


if __name__ == "__main__":
    unittest.main()
