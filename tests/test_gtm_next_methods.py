"""The draft methods for GTM 1.4: complete in form, and every gap they say they close is on the gap list, once.

It proves form and bookkeeping, not that a method works. Run: python3 -I -m unittest discover -s tests -v
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# The candidate has one name on main and another once all candidates share one folder.
FOLDER = next(p for p in (ROOT / "candidates" / "gtm-1.3", ROOT / "playbooks" / "gtm-candidate-1.3") if (p / "GAPS-NEXT.md").is_file())
PAGES = ("SALES_METHODS.md", "MARKETING_METHODS.md")


def read(name: str) -> str:
    return (FOLDER / name).read_text(encoding="utf-8")


class Methods(unittest.TestCase):
    def sections(self):
        for page in PAGES:
            for part in re.split(r"^## ", read(page), flags=re.M)[1:]:
                title, body = part.split("\n", 1)
                yield page, title, body

    def closes(self, body):
        return re.search(r"^\*Closes (.+?)\. ", body, re.M).group(1).split(", ")

    def test_each_method_has_steps_a_record_and_a_check(self):
        for page, title, body in self.sections():
            numbers = [int(n) for n in re.findall(r"^(\d+)\. ", body, re.M)]
            self.assertGreaterEqual(len(numbers), 4, title)
            self.assertEqual(numbers, list(range(1, len(numbers) + 1)), title)
            for field in ("Record", "Check"):
                self.assertRegex(body, r"(?m)^\*\*%s:\*\* \S" % field, title)

    def test_the_gap_list_and_the_methods_agree(self):
        gaps = read("GAPS-NEXT.md")
        where = gaps.split("## Where the methods are")[1].split("\n## ")[0]
        listed = re.findall(r"^\| \[(\w+\.md)\]\(\1\), (.+?) \| (.+?) \|$", where, re.M)
        self.assertEqual(listed, [(page, title, ", ".join(self.closes(body))) for page, title, body in self.sections()])
        ids = [i for _, _, body in self.sections() for i in self.closes(body)]
        self.assertEqual(len(ids), len(set(ids)), "a gap is closed in two places")
        rows = {i for line in gaps.split("\n## Sales\n")[1].splitlines() if line.startswith("| ")
                for i in line.split("|")[1].strip().split(", ")}
        self.assertEqual(set(ids) - rows, set(), "a method closes a gap that is not on the list")

    def test_the_pages_grant_nothing_and_hold_owner_decisions(self):
        for page in PAGES:
            text = read(page)
            self.assertIn("It grants no authority.", text)
            self.assertIn("stays on hold until it is filled; an agent never fills it", text)
            self.assertIn("*owner decides*", text.split("\n## ", 1)[1])


if __name__ == "__main__":
    unittest.main()
