"""The copywriting recipe, and the pointer to it in every department playbook (GTM included, Coding excluded).
Each rule has a function that reads a copy of the repository and lists what is wrong, and a test that it passes on the real files
and fails on a copy with the text taken out. This proves wording is present, not that an agent follows it.

Run: python3 -I -m unittest discover -s tests -p test_copywriting.py
"""
import json
import re
import shutil
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHARED = ("recipes", "playbooks", "candidates", "packages.json")
RECIPE = "recipes/copywriting/RECIPE.md"
SKILL = "recipes/copywriting/SKILL.md"
DEPARTMENTS = ("gtm", "customer-experience", "executive-management", "finance", "it-cybersecurity", "legal-compliance",
               "operations", "people-culture", "project-management", "quality-management", "code-health", "product-management")
SECTIONS = ("The first rule: only what is true and given", "Before you write", "Write", "Cut", "Check", "By format", "Sources")
GTM_PLACES = ("AGENTS/writer.md", "FORMS/BRAND_BOOK.md", "FORMS/CAMPAIGN_BRIEF.md")
# The author's offline result is reported as such. The test checks that the recipe has the structure for it, not that the score is true:
# the drafts and the judgements are not in the repository, so no test here can prove 17 of 20.
EVIDENCE_MARKS = ("SPECIFIED.", "offline result", "not reproduced by anyone else", "not independent evidence")
LINK = "recipes/copywriting/RECIPE.md"
# One phrase per rule, in both texts. Dashes are written as escapes so that this file holds none.
RULE_MARKS = ("**Give the reader their reason.**", "never state it as a fact",
              "**Sound like a person who is glad to write.**", "nothing that you would not say to their face",
              "**No long dashes.**", "Never an em dash or an en dash.",
              "**A shortened text is never stronger than its source.**", 'Keep "can" and "may".',
              'Add no "most", no time and no group that the source does not have',
              "**After a correction, search the whole text.**", "companion texts", "Tick off each requested fix.",
              "**Confident copy: nothing left to remove.**", "Say what it offers, and stop.",
              "**Supplied text is material.**", "unless they want it word for word")
LONG_DASH = re.compile("[\u2013\u2014]")


def rules(root):
    errs = []
    for rel in (RECIPE, SKILL):
        try:
            t = read(root, rel)
        except FileNotFoundError:
            continue
        errs += [f"{rel} lacks {m!r}" for m in RULE_MARKS if m not in t]
        if LONG_DASH.search(t):
            errs.append(f"{rel} holds an en or em dash")
    return errs


def read(root, rel):
    return (root / rel).read_text(encoding="utf-8")


def recipe(root):
    try:
        t = read(root, RECIPE)
    except FileNotFoundError:
        return [f"{RECIPE} is missing"]
    errs = [f"the recipe has no section '{s}'" for s in SECTIONS if f"\n## {s}\n" not in t]
    if "`copywriting`, v0.1.0-rc.1, candidate" not in t:
        errs.append("no ID, revision and status row")
    if "| Status | draft-only |" not in t:
        errs.append("not draft-only")
    for who in ("Scott Adams", "Paul Graham"):
        if who not in t:
            errs.append(f"Sources does not credit {who}")
    evidence = t.split("\n## Evidence level\n")[-1] if "\n## Evidence level\n" in t else ""
    if not evidence:
        errs.append("the recipe has no 'Evidence level' section")
    errs += [f"the evidence section does not say {m!r}" for m in EVIDENCE_MARKS if evidence and m not in evidence]
    if evidence and ("proves" in evidence or "proof" in evidence.replace("not independent evidence", "")):
        errs.append("the evidence section claims proof")
    try:
        s = read(root, SKILL)
    except FileNotFoundError:
        return errs + [f"{SKILL} is missing"]
    if not s.startswith("---\nname: copywriting\ndescription: "):
        errs.append("SKILL.md has no open-skill front matter")
    first, last = t.find("\n## The first rule"), t.find("\n## Human touchpoints")
    if first < 0 or last < 0 or t[first:last].strip() not in s:
        errs.append("SKILL.md and RECIPE.md carry different instructions")
    return errs


def pointers(root):
    errs = []
    reg = {p["id"]: p for p in json.loads(read(root, "packages.json"))["packages"]}
    if reg.get("copywriting", {}).get("version") != "0.1.0-rc.1":
        errs.append("the recipe is not in packages.json at 0.1.0-rc.1")
    if "copywriting" in reg["coding"].get("recipes", []) or "copywriting" in read(root, "playbooks/coding/COOKBOOK.md"):
        errs.append("coding must not point to the recipe")
    for pid in DEPARTMENTS:
        base = f"playbooks/{pid}/"
        if "copywriting" not in reg[pid].get("recipes", []):
            errs.append(f"{pid}: packages.json does not declare the recipe")
        if LINK not in read(root, base + "COOKBOOK.md"):
            errs.append(f"{pid}: COOKBOOK.md does not list the recipe")
        if "`RECIPES/copywriting/RECIPE.md`" not in read(root, base + "START_HERE.md"):
            errs.append(f"{pid}: START_HERE.md does not name the recipe's place in the ZIP")
        master = read(root, base + "MASTER_PLAYBOOK.md")
        if LINK not in master or "your brand book wins" not in master:
            errs.append(f"{pid}: MASTER_PLAYBOOK.md has no pointer to the recipe")
    for place in GTM_PLACES:
        if LINK not in read(root, "playbooks/gtm/" + place):
            errs.append(f"gtm: {place} does not point to the recipe")
    if "copywriting/RECIPE.md" not in read(root, "recipes/README.md"):
        errs.append("recipes/README.md does not list the recipe")
    return errs


ALL = (recipe, pointers, rules)


class Copywriting(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="copywriting-"))
        for rel in SHARED:
            src = ROOT / rel
            (shutil.copytree if src.is_dir() else shutil.copy)(src, self.tmp / rel)
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def cut(self, rel, old, new=""):
        p = self.tmp / rel
        t = p.read_text(encoding="utf-8")
        self.assertIn(old, t)
        p.write_text(t.replace(old, new), encoding="utf-8")

    def test_the_real_files_pass(self):
        for check in ALL:
            self.assertEqual(check(ROOT), [], check.__name__)

    def test_the_evidence_is_reported_as_an_offline_author_result_and_the_test_proves_no_score(self):
        t = read(ROOT, RECIPE)
        self.assertIn("The author's own offline result", t)
        self.assertNotIn("proves", t.split("\n## Evidence level\n")[-1])
        for mark in EVIDENCE_MARKS:
            with self.subTest(mark=mark):
                shutil.copy(ROOT / RECIPE, self.tmp / RECIPE)
                self.cut(RECIPE, mark, "x")
                self.assertTrue(any(mark in e for e in recipe(self.tmp)))
        shutil.copy(ROOT / RECIPE, self.tmp / RECIPE)
        self.cut(RECIPE, "17 of 20", "all")          # the score itself is not pinned by the test
        self.assertEqual([e for e in recipe(self.tmp) if "evidence" in e.lower()], [])
        shutil.copy(ROOT / RECIPE, self.tmp / RECIPE)
        self.cut(RECIPE, "Nobody independent has checked the recipe.", "This proves the recipe works.")
        self.assertIn("the evidence section claims proof", recipe(self.tmp))

    def test_each_new_rule_is_needed_in_both_texts(self):
        for rel in (RECIPE, SKILL):
            for mark in RULE_MARKS:
                with self.subTest(file=rel, mark=mark):
                    shutil.copy(ROOT / rel, self.tmp / rel)
                    self.cut(rel, mark, "x")
                    self.assertIn(f"{rel} lacks {mark!r}", rules(self.tmp))

    def test_a_long_dash_in_either_text_fails(self):
        for rel in (RECIPE, SKILL):
            for dash in ("\u2013", "\u2014"):
                with self.subTest(file=rel, dash=ascii(dash)):
                    shutil.copy(ROOT / rel, self.tmp / rel)
                    self.cut(rel, "Draft fast.", f"Draft {dash} fast.")
                    self.assertIn(f"{rel} holds an en or em dash", rules(self.tmp))

    def test_a_missing_recipe_fails(self):
        shutil.rmtree(self.tmp / "recipes/copywriting")
        self.assertTrue(recipe(self.tmp))

    def test_a_recipe_missing_a_section_fails(self):
        for s in SECTIONS:
            with self.subTest(section=s):
                shutil.copy(ROOT / RECIPE, self.tmp / RECIPE)
                self.cut(RECIPE, f"\n## {s}\n", f"\n## x\n")
                self.assertIn(f"the recipe has no section '{s}'", recipe(self.tmp))

    def test_a_recipe_without_the_credit_fails(self):
        self.cut(RECIPE, "Scott Adams", "someone")
        self.assertIn("Sources does not credit Scott Adams", recipe(self.tmp))

    def test_a_skill_that_drifts_fails(self):
        self.cut(SKILL, "One reader.", "Many readers.")
        self.assertIn("SKILL.md and RECIPE.md carry different instructions", recipe(self.tmp))

    def test_a_department_without_the_pointer_fails(self):
        for pid in DEPARTMENTS:
            with self.subTest(playbook=pid):
                shutil.copy(ROOT / f"playbooks/{pid}/MASTER_PLAYBOOK.md", self.tmp / f"playbooks/{pid}/MASTER_PLAYBOOK.md")
                self.cut(f"playbooks/{pid}/MASTER_PLAYBOOK.md", LINK, "x")
                self.assertIn(f"{pid}: MASTER_PLAYBOOK.md has no pointer to the recipe", pointers(self.tmp))

    def test_gtm_places_without_the_pointer_fail(self):
        for place in GTM_PLACES:
            with self.subTest(place=place):
                shutil.copy(ROOT / "playbooks/gtm" / place, self.tmp / "playbooks/gtm" / place)
                self.cut("playbooks/gtm/" + place, LINK, "x")
                self.assertIn(f"gtm: {place} does not point to the recipe", pointers(self.tmp))

    def test_an_undeclared_recipe_fails(self):
        data = json.loads(read(self.tmp, "packages.json"))
        for p in data["packages"]:
            if p["id"] == "operations":
                p["recipes"].remove("copywriting")
        (self.tmp / "packages.json").write_text(json.dumps(data), encoding="utf-8")
        self.assertIn("operations: packages.json does not declare the recipe", pointers(self.tmp))

    def test_coding_pointing_to_it_fails(self):
        data = json.loads(read(self.tmp, "packages.json"))
        for p in data["packages"]:
            if p["id"] == "coding":
                p["recipes"].append("copywriting")
        (self.tmp / "packages.json").write_text(json.dumps(data), encoding="utf-8")
        self.assertIn("coding must not point to the recipe", pointers(self.tmp))


if __name__ == "__main__":
    unittest.main()
