"""The coding-brief skill leads to a recipe whose Coding question names the old TEMPLATES/ records.

Coding 8.0.0 renamed that folder to FORMS/. The recipe is shared and pinned by hash elsewhere, so the way through is the skill's
own list and the COOKBOOK note. This opens all three destinations in the built plugin and in the built ZIP.

Run: python3 -I -B -m unittest discover -s tests -p test_coding_brief_destinations.py   (from the repository root)
"""
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DESTINATIONS = ("FORMS/TASK_CARD.md", "FORMS/PRODUCT_BRIEF.md", "FORMS/FEATURE_SPEC.md")


def missing(names, where=""):
    return [d for d in DESTINATIONS if where + d not in names]


class Destinations(unittest.TestCase):
    def test_the_helper_notices_a_missing_destination(self):
        have = {where for where in DESTINATIONS}
        self.assertEqual(missing(have), [])
        for gone in DESTINATIONS:
            self.assertEqual(missing(have - {gone}), [gone])

    def skill(self):
        data = json.loads((ROOT / "plugins/skills.json").read_text(encoding="utf-8"))
        return next(s for s in data["coding"]["skills"] if s["name"] == "coding-brief")

    def test_the_skill_lists_all_three_records_and_none_under_the_old_folder(self):
        pages = [r[0] for r in self.skill()["read"]]
        self.assertEqual(missing(set(pages)), [])
        self.assertEqual([p for p in pages if p.startswith("TEMPLATES/")], [])
        self.assertIn("recipes/brief-and-scope/RECIPE.md", pages)

    def test_the_built_plugin_has_the_three_records_and_the_skill_names_them(self):
        base = ROOT / "plugins/coding-8"
        present = {p.relative_to(base / "playbook").as_posix() for p in (base / "playbook/FORMS").rglob("*.md")}
        self.assertEqual(missing(present), [])
        text = (base / "skills/coding-brief/SKILL.md").read_text(encoding="utf-8")
        for d in DESTINATIONS:
            self.assertIn(d, text)

    def test_the_cookbook_tells_a_reader_of_the_plain_copy_the_same(self):
        text = (ROOT / "playbooks/coding/COOKBOOK.md").read_text(encoding="utf-8")
        for d in DESTINATIONS:
            self.assertIn(d, text)
        self.assertIn("TEMPLATES/", text)

    def test_the_built_zip_has_the_three_records_and_the_cookbook_note(self):
        with tempfile.TemporaryDirectory() as out:
            r = subprocess.run([sys.executable, "-I", "-B", "scripts/package_release.py", "coding", "--dry-run", "--out", out,
                                "--commit", subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()], cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout[-600:] + r.stderr[-300:])
            zips = list(Path(out).glob("*.zip"))
            self.assertEqual(len(zips), 1)
            with zipfile.ZipFile(zips[0]) as zf:
                names = set(zf.namelist())
                root = sorted({n.split("/")[0] for n in names})
                self.assertEqual(len(root), 1)
                self.assertEqual(missing(names, root[0] + "/"), [])
                cook = zf.read(root[0] + "/COOKBOOK.md").decode("utf-8")
            for d in DESTINATIONS:
                self.assertIn(d, cook)


if __name__ == "__main__":
    unittest.main()
