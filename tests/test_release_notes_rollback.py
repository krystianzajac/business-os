"""The notes of the eleven releases never tell a reader to remove the retro register: going back keeps it and its history.

Run: python3 -I -B -m unittest discover -s tests -p test_release_notes_rollback.py   (from the repository root)
"""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class Rollback(unittest.TestCase):
    def notes(self):
        entries = json.loads((ROOT / "releases.json").read_text(encoding="utf-8"))["packages"]
        found = [(p["id"], ROOT / "docs" / "release-notes" / f"{p['tag']}.md") for p in entries
                 if p.get("published") is not True and "-rc." not in p["version"] and p.get("last_published")]
        return found

    def test_there_is_a_note_for_each_of_the_eleven_and_none_is_missing(self):
        found = self.notes()
        self.assertEqual(len(found), 11)
        for pid, f in found:
            self.assertTrue(f.is_file(), pid)

    def test_going_back_keeps_the_register_and_works_on_a_copy(self):
        for pid, f in self.notes():
            back = " ".join(f.read_text(encoding="utf-8").split("## How to go back", 1)[1].split("\n## ", 1)[0].split())
            with self.subTest(pid):
                self.assertIn("Keep a retro register and its history, never remove it", back)
                for words in ("work on a copy", "copy each `built` reference into `change`", "remove the `built` field in the copy", "run the older check on the copy"):
                    self.assertIn(words, back)
                self.assertIsNone(re.search(r"(?i)\bremove\b[^.]*\bretro register", back.replace("Keep a retro register and its history, never remove it", "")), back)
                self.assertNotIn("register you started", back)


if __name__ == "__main__":
    unittest.main()
