"""House style (CONTRIBUTING.md, "Writing"): no en or em dash in any text of this repository, file names included. Code that must name one writes the escape.

Run: python3 -I -m unittest discover -s tests -p test_no_long_dashes.py
"""
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LONG = {"\u2012": "figure dash", "\u2013": "en dash", "\u2014": "em dash", "\u2015": "horizontal bar"}
# A quoted or licence text that must stay as it is: its path and why. Empty on purpose; add one only with its reason.
KEPT_AS_WRITTEN = {}


def long_dashes(name: str, text: str) -> list:
    """`FILE:LINE: which dash` for every one in the name or the text."""
    found = [f"{name}: {LONG[c]} in the file name" for c in name if c in LONG]
    return found + [f"{name}:{n}: {LONG[c]}" for n, line in enumerate(text.split("\n"), 1) for c in line if c in LONG]


class NoLongDashes(unittest.TestCase):
    def test_no_text_in_the_repository_has_one(self):
        names = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z"], capture_output=True, check=True).stdout.decode("utf-8").split("\0")
        found, read = [], 0
        for name in filter(None, names):
            path = ROOT / name
            if name in KEPT_AS_WRITTEN or not path.is_file() or path.is_symlink():
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue  # an image or another binary file
            read += 1
            found += long_dashes(name, text)
        self.assertGreater(read, 1000)
        self.assertEqual(found, [], "use a full stop, a comma, a colon, brackets or `to` instead")

    def test_each_one_is_found_with_its_place(self):
        for char, kind in LONG.items():
            self.assertEqual(long_dashes("a.md", f"one\ntwo {char} three"), [f"a.md:2: {kind}"])
        self.assertEqual(long_dashes("a\u2013b.md", "fine"), ["a\u2013b.md: en dash in the file name"])

    def test_hyphens_minus_signs_and_escapes_are_fine(self):
        self.assertEqual(long_dashes("well-known.md", "a well-known 9-day rule, \u22125, and the escape \\u2014"), [])

    def test_a_text_kept_as_written_exists_and_has_a_reason(self):
        for name, reason in KEPT_AS_WRITTEN.items():
            self.assertTrue((ROOT / name).is_file() and reason.strip(), name)


if __name__ == "__main__":
    unittest.main()
