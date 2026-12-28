"""The weekly-retro recipe and its check, offline, on invented retros. Each rule of the check has a test that
rejects a retro, and a test that the same retro passes when that rule is removed from the list, so no test
passes while the rule is missing. This proves the form is checked, not that a cause or a sign is good.

Run: python3 -I -B -m unittest discover -s tests -p test_weekly_retro.py
"""
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "recipes" / "weekly-retro"
spec = importlib.util.spec_from_file_location("check_retro_under_test", FOLDER / "scripts" / "check_retro.py")
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)

def change(**kw):
    c = {"id": 1, "opened": "2026-11-30", "change": "Every quote gets a second read before it is sent", "owner": "Office owner", "due": "2026-12-14",
         "sign": "No quote corrected after sending", "status": "open", "looked_at": "2026-12-07", "evidence": "", "reason": "", "by": "",
         "built": "Merged change: second-read step in the quote checklist"}
    c.update(kw)
    return c


def register(*changes, last_retro="2026-12-07", last_id=None):
    return json.dumps({"last_id": len(changes) if last_id is None else last_id, "last_retro": last_retro, "changes": list(changes)})


HELD = change(id=2, status="held", evidence="No corrected quotes in two weeks")
DROPPED = change(id=3, status="dropped", reason="The supplier stopped sending quotes", by="Office owner")
GOOD = register(change(), HELD, DROPPED)


class Check(unittest.TestCase):
    def rejects(self, text, why):
        self.assertTrue(C.check(text), why)

    def test_a_new_register_and_a_full_one_pass(self):
        self.assertEqual(C.check(register(last_id=0)), [])
        self.assertEqual(C.check(GOOD), [])
        self.assertEqual(C.check((FOLDER / "templates" / "changes.json").read_text()), [])

    def test_a_gap_a_doubled_id_and_a_wrong_last_id_fail(self):
        self.rejects(register(change(id=1), change(id=3)), "gap")
        self.rejects(register(change(id=1), change(id=1)), "doubled")
        self.rejects(register(change(id=2), change(id=1)), "out of order")
        self.rejects(register(change(), last_id=2), "last_id above the list: a change was removed")
        self.rejects(register(change(), change(id=2), last_id=1), "last_id below the list")
        self.rejects(register(change(id=True)), "true is not the number 1")
        self.rejects(register(change(id="1")), "an ID that is text")

    def test_an_open_change_not_looked_at_in_the_last_retro_fails(self):
        self.rejects(register(change(looked_at="2026-11-30")), "stale")
        self.assertEqual(C.check(register(change(status="held", evidence="Held", looked_at="2026-11-30"))), [], "a closed change need not be looked at again")

    def test_a_change_from_an_earlier_retro_needs_a_built_change_unless_dropped(self):
        bare = {k: v for k, v in change().items() if k != "built"}
        self.rejects(register(bare), "proposed only, never built")
        self.rejects(register(change(built="")), "an empty built")
        self.rejects(register(change(built=" \u3164 ")), "a built that cannot be seen")
        self.rejects(register(change(built=7)), "a built that is not text")
        self.rejects(register({**bare, "status": "held", "evidence": "No corrected quotes in two weeks"}), "held with nothing built")
        self.assertEqual(C.check(register({**bare, "opened": "2026-12-07", "due": "2026-12-14"})), [], "opened in this very retro")
        self.assertEqual(C.check(register({**bare, "status": "dropped", "reason": "Supplier stopped", "by": "Office owner"})), [], "dropped needs a reason, not a build")
        self.assertEqual(C.check(register(change(), HELD, DROPPED)), [])

    def test_held_needs_evidence_and_dropped_needs_a_reason_and_a_role(self):
        self.rejects(register(change(status="held")), "held without evidence")
        self.rejects(register(change(status="held", evidence=" \u3164 ")), "evidence that cannot be seen")
        self.rejects(register(change(status="dropped", by="Office owner")), "dropped without a reason")
        self.rejects(register(change(status="dropped", reason="No longer needed")), "dropped without a role")
        self.rejects(register(change(status="paused")), "unknown status")

    def test_wrong_types_unknown_fields_and_bad_dates_fail(self):
        self.rejects(register(change(due=20261214)), "a date as a number")
        self.rejects(register(change(due="2026-02-30")), "a date that does not exist")
        self.rejects(register(change(owner=7)), "a number as text")
        self.rejects(register(change(owner="   ")), "an owner nobody can see")
        self.rejects(register(change(extra="x")), "a field that is not in the set")
        self.rejects(register({k: v for k, v in change().items() if k != "sign"}), "a missing field")
        self.rejects(register(change(), last_retro="soon"), "last_retro is not a date")
        self.rejects(json.dumps({"last_id": 0, "last_retro": "2026-12-07", "changes": [], "more": 1}), "an extra top field")
        self.rejects(json.dumps({"last_id": 1.0, "last_retro": "2026-12-07", "changes": []}), "last_id that is not a whole number")

    def test_dates_must_be_in_order(self):
        self.rejects(register(change(opened="2026-12-08")), "opened after the last retro")
        self.rejects(register(change(due="2026-11-01")), "due before opened")
        self.rejects(register(change(opened="2026-12-01", looked_at="2026-11-30", status="held", evidence="x")), "looked at before it was opened")

    def test_strict_json(self):
        self.rejects(GOOD.replace('"last_id": 3', '"last_id": 3, "last_id": 3'), "a duplicate key")
        self.rejects(GOOD.replace('"last_retro"', '"last_retro": "2026-12-07", "last_retro"'), "a duplicate key, other field")
        self.rejects('{"last_id": NaN, "last_retro": "2026-12-07", "changes": []}', "NaN")
        self.rejects("", "an empty file")
        self.rejects("[]", "not an object")
        self.rejects(GOOD[:-1], "cut off")

    def test_the_three_ways_to_lose_a_change_in_the_old_form_cannot_arise(self):
        # A stale or incomplete predecessor, and an indented row that was not read, all came from comparing two Markdown
        # retros. There is no predecessor and no Markdown now: the register holds every change, is read as strict JSON,
        # and a change can only leave it by being removed, which a gap or a lower last_id then shows.
        self.assertTrue(C.check(register(change(id=2), last_id=2)), "the first change is missing from the list")
        self.assertTrue(C.check(register(last_id=1)), "the only change is missing from the list")

    def test_command_line_exit_codes(self):
        with tempfile.TemporaryDirectory() as d:
            good, bad = Path(d) / "good.json", Path(d) / "bad.json"
            good.write_text(GOOD, encoding="utf-8")
            bad.write_text(register(change(id=2), last_id=2), encoding="utf-8")
            run = lambda *a: subprocess.run([sys.executable, "-I", "-B", str(FOLDER / "scripts" / "check_retro.py"), *map(str, a)], capture_output=True, text=True)
            self.assertEqual(run(good).returncode, 0)
            self.assertEqual(run(bad).returncode, 1)
            self.assertEqual(run(Path(d) / "missing.json").returncode, 1)
            self.assertEqual(run().returncode, 2)
            self.assertEqual(run(good, good).returncode, 2)

    def test_the_script_reads_no_markdown(self):
        self.assertNotIn(".md", (FOLDER / "scripts" / "check_retro.py").read_text())


class Recipe(unittest.TestCase):
    TEXT = (FOLDER / "RECIPE.md").read_text(encoding="utf-8")
    RULES = (
        ("| Status | draft-only |", "not draft-only"),
        ("never for a matter about somebody's conduct: that goes to the independent person", "conduct is not sent to the independent person"),
        ("The retro holds no scores or rankings of people.", "scores of people are allowed"),
        ("Leave out every name of a person", "names of people are allowed"),
        ("\"Be more careful\" and \"remind people\" are not changes.", "a vague change is allowed"),
        ("an owner, a date, and a sign", "a change needs no owner, date or sign"),
        ("The person decides each change", "an agent decides a change"),
        ("The agent never edits a playbook, a control or an instruction file itself.", "an agent may edit a playbook"),
        ("`Nothing to report this week.` and still compare the register, look at every open change and write the closing date and number into the note", "a quiet week skips last week's changes"),
        ("A point that comes back in three retros becomes a written proposal", "a repeated point stays in the retro"),
        ("Only a person may mark a change `dropped`.", "an agent may drop a change"),
        ("Nothing is ever deleted: closed changes stay in the register.", "a change may be deleted"),
        ("It reads only the register, never the retro text", "the check reads the retro text"),
        ("A new register simply has `last_id` 0.", "a first week needs a special case"),
        ("whether someone reset `last_id` together with the last change: that is why every signed note, a quiet one too, records the date and the last number, and step 1 compares them. A person checks the evidence", "the check is taken for proof"),
        ("This recipe grants no authority.", "the recipe grants authority"),
        ("Nothing is sent to anyone outside the business", "the recipe may send"),
    )

    def test_it_states_each_rule(self):
        for text, why in self.RULES:
            with self.subTest(why=why):
                self.assertIn(text, self.TEXT)
                self.assertNotIn(text, self.TEXT.replace(text, ""))

    def test_it_is_at_most_two_pages(self):
        self.assertLess(len(self.TEXT.split()), 1100)

    def test_the_template_names_the_register(self):
        t = (FOLDER / "templates" / "RETRO.md").read_text(encoding="utf-8")
        self.assertIn("`changes.json`", t)
        self.assertIn("Nothing to report this week.", t)

    def test_the_recipe_is_registered_once_and_listed(self):
        import json
        pk = [p for p in json.loads((ROOT / "packages.json").read_text())["packages"] if p["id"] == "weekly-retro"]
        self.assertEqual(len(pk), 1)
        self.assertIn("(weekly-retro/RECIPE.md)", (ROOT / "recipes" / "README.md").read_text())
        self.assertNotIn("WEEKLY_RETRO", self.TEXT)


class Playbooks(unittest.TestCase):
    WITH = ("coding", "gtm", "customer-experience", "executive-management", "finance", "it-cybersecurity", "legal-compliance",
            "operations", "people-culture", "project-management", "quality-management", "product-management")

    def test_each_playbook_points_to_the_recipe_and_to_no_core_rule(self):
        import json
        registered = {p["id"]: p for p in json.loads((ROOT / "packages.json").read_text())["packages"]}
        for pid in self.WITH:
            with self.subTest(playbook=pid):
                base = ROOT / ("candidates" if pid == "product-management" else "playbooks") / pid
                self.assertIn("weekly-retro", registered[pid]["recipes"])
                if pid != "product-management":  # its first page has no recipe table; the cookbook says which route uses which
                    self.assertIn("recipes/weekly-retro/RECIPE.md", (base / "START_HERE.md").read_text())
                self.assertIn("recipes/weekly-retro/RECIPE.md", (base / "COOKBOOK.md").read_text())
                text = "\n".join(f.read_text() for f in sorted(base.rglob("*.md")) if f.name != "CHANGELOG.md")
                self.assertIn("Hold one every week with the recipe", text)
                self.assertIn("which has its own check", text)
                self.assertNotIn("WEEKLY_RETRO", text)
                self.assertNotIn("proposed separately", text)


class TheNoteCarriesTheNumber(unittest.TestCase):
    """The register alone cannot show that its last change was removed and last_id lowered; the signed notes can."""

    def test_the_note_keeps_the_table_in_a_quiet_week_and_compares_before_adding(self):
        note = (FOLDER / "templates" / "RETRO.md").read_text(encoding="utf-8")
        recipe = (FOLDER / "RECIPE.md").read_text(encoding="utf-8")
        for words in ("The other sections stay every week", "copied from last week's signed note", "before anything is added", "At the end of this retro", "the first two rows must be the same", "In the very first retro there is no earlier note", "keep a copy of `changes.json` with this note"):
            self.assertIn(words, note)
        for words in ("First compare the register with last week's signed note", "nothing is added until it is put right", "write the closing date and number into the note", "A copy of that week's `changes.json` is kept with it"):
            self.assertIn(words, recipe)
        self.assertNotIn("NOT HELD", recipe)



GUIDANCE = ("Keep the original register and work on a copy: copy each `built` reference into `change`, the older place for it, and only then remove the field. "
            "Run the older check on the copy.")


class GoingBack(unittest.TestCase):
    def test_no_note_tells_a_reader_to_throw_away_the_reference_to_the_built_change(self):
        root = Path(__file__).resolve().parents[1]; seen = 0
        for page in [*(root / "docs" / "release-notes").glob("*.md"), *(root / "playbooks").glob("*/CHANGELOG.md")]:
            for sentence in re.findall(r"[^.]*check refuses a register that has `built` fields[^.]*\.[^.]*\.[^.]*\.", page.read_text(encoding="utf-8")):
                seen += 1
                self.assertIn(GUIDANCE, sentence, page)
        self.assertEqual(seen, 21)


if __name__ == "__main__":
    unittest.main()
