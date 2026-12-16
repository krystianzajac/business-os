"""The buyer lens: the recipe `buyer-lens-check`, and the GTM forms that carry its gate and its voice. Each rule has a function that
reads a copy of the repository and lists what is wrong, and a test that it passes on the real files and fails on a copy with the text
taken out. This proves wording is present, not that an agent follows it.

Run: python3 -I -m unittest discover -s tests -p test_buyer_lens.py
"""
import json
import shutil
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHARED = ("recipes", "playbooks/gtm", "packages.json")


def read(root, rel):
    return (root / rel).read_text(encoding="utf-8")


def recipe(root):
    errs = []
    try:
        t = read(root, "recipes/buyer-lens-check/RECIPE.md")
    except FileNotFoundError:
        return ["recipes/buyer-lens-check/RECIPE.md is missing"]
    for need, why in (("`buyer-lens-check`, v0.1.0-rc.1, candidate", "no ID, revision and status row"),
                      ("| Status | draft-only |", "not draft-only"),
                      ("If any is missing, say which and stop", "no stop when an input file is missing"),
                      ("Every reaction must trace to steps 3 to 7", "reactions are not traced to the checks"),
                      ("Never invent a quote from a real person", "no rule against an invented quote"),
                      ("A simulated reaction is an assumption, not evidence", "a simulated reaction may pass as evidence"),
                      ("outranks a simulated one", "a real reaction does not outrank a simulated one"),
                      ("Show it and wait", "the log entry is not held for approval"),
                      ("The recipe grants no authority", "no authority statement"),
                      ("JonGardeniaTech", "no contributor credit")):
        if need not in t:
            errs.append(why)
    for cheque in ("Persona", "Trigger", "Objections", "Urgency", "Copying", "Buyer reaction", "Business effect", "Recommendation"):
        if f"| {cheque} |" not in t:
            errs.append(f"the worked example has no '{cheque}' row")
    if "your main buyer" not in t or "CFO" in t.split("## Steps")[1].split("## Worked example")[0]:
        errs.append("the steps name one kind of buyer, or the generic buyer is missing")
    notice = read(root, "recipes/buyer-lens-check/NOTICE.md")
    if "JonGardeniaTech" not in notice or "CC BY-SA 4.0" not in notice:
        errs.append("the notice does not credit the contributor under the licence")
    return errs


def forms(root):
    g = "playbooks/gtm/"
    icp, per, pri = (read(root, g + f"FORMS/{n}.md") for n in ("IDEAL_CUSTOMER_PROFILE", "BUYER_PERSONAS", "PRICING_AND_PACKAGING"))
    errs = []
    for need, why in (("the skill says so and stops", "the profile is no gate: no stop when it cannot be read"),
                      ("external-safe file", "no external-safe file"), ("internal-only file", "no internal-only file"),
                      ("never quotes the second", "external work may quote the internal file"),
                      ("middle band", "no middle band"), ("a person decides", "the middle band is not decided by a person"),
                      ("One profile per buyer type", "no profile per buyer type"), ('marked "not applicable"', "tests for another buyer are stretched to fit")):
        if need not in icp:
            errs.append(why)
    if "Voice of the main buyer" not in per or "What they ask first" not in per or "What they distrust" not in per:
        errs.append("the personas have no voice of the main buyer")
    step = next((l for l in pri.splitlines() if l.startswith("9. ")), "")
    if "buyer-lens-check" not in step or step.find("buyer-lens-check") > step.find("Devil's Advocate"):
        errs.append("the buyer lens does not run before the Devil's Advocate in pricing")
    if "## Buyer reaction" not in read(root, g + "FORMS/RECORDS.md"):
        errs.append("no private buyer reaction record")
    return errs


def registered(root):
    errs = []
    pk = json.loads(read(root, "packages.json"))["packages"]
    ids = {p["id"]: p for p in pk}
    if "buyer-lens-check" not in ids or ids["buyer-lens-check"].get("version") != "0.1.0-rc.1":
        errs.append("the recipe is not in packages.json at 0.1.0-rc.1")
    if "buyer-lens-check" not in ids["gtm"]["recipes"]:
        errs.append("GTM does not declare the recipe")
    for rel in ("START_HERE.md", "COOKBOOK.md", "ROUTES.md"):
        if "recipes/buyer-lens-check/RECIPE.md" not in read(root, "playbooks/gtm/" + rel):
            errs.append(f"{rel} does not link the recipe")
    if "recipes/buyer-lens-check/RECIPE.md" not in read(root, "recipes/README.md").replace("](buyer-lens-check/RECIPE.md", "recipes/buyer-lens-check/RECIPE.md"):
        errs.append("recipes/README.md does not list the recipe")
    if "JonGardeniaTech" not in read(root, "playbooks/gtm/CHANGELOG.md") or "JonGardeniaTech" not in read(root, "playbooks/gtm/NOTICE.md"):
        errs.append("the change log or the notice does not credit the contributor")
    return errs


ALL = (recipe, forms, registered)


class BuyerLens(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="buyer-lens-"))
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

    def test_a_missing_recipe_fails(self):
        shutil.rmtree(self.tmp / "recipes/buyer-lens-check")
        self.assertTrue(recipe(self.tmp))

    def test_a_recipe_missing_a_rule_fails(self):
        for old in ("Never invent a quote from a real person", "A simulated reaction is an assumption, not evidence", "If any is missing, say which and stop",
                    "Every reaction must trace to steps 3 to 7", "Show it and wait", "outranks a simulated one"):
            with self.subTest(rule=old):
                shutil.rmtree(self.tmp / "recipes/buyer-lens-check")
                shutil.copytree(ROOT / "recipes/buyer-lens-check", self.tmp / "recipes/buyer-lens-check")
                self.cut("recipes/buyer-lens-check/RECIPE.md", old, "x")
                self.assertTrue(recipe(self.tmp))

    def test_a_recipe_without_the_credit_fails(self):
        self.cut("recipes/buyer-lens-check/NOTICE.md", "JonGardeniaTech", "someone")
        self.assertTrue(recipe(self.tmp))

    def test_a_profile_without_its_gate_fails(self):
        self.cut("playbooks/gtm/FORMS/IDEAL_CUSTOMER_PROFILE.md", "the skill says so and stops", "the skill goes on")
        self.assertIn("the profile is no gate: no stop when it cannot be read", forms(self.tmp))

    def test_a_profile_without_the_split_the_band_or_the_buyer_types_fails(self):
        for old in ("external-safe file", "internal-only file", "middle band", "One profile per buyer type", 'marked "not applicable"'):
            with self.subTest(text=old):
                shutil.copy(ROOT / "playbooks/gtm/FORMS/IDEAL_CUSTOMER_PROFILE.md", self.tmp / "playbooks/gtm/FORMS/IDEAL_CUSTOMER_PROFILE.md")
                self.cut("playbooks/gtm/FORMS/IDEAL_CUSTOMER_PROFILE.md", old, "x")
                self.assertTrue(forms(self.tmp))

    def test_personas_without_a_voice_fail(self):
        self.cut("playbooks/gtm/FORMS/BUYER_PERSONAS.md", "Voice of the main buyer", "Notes")
        self.assertTrue(forms(self.tmp))

    def test_pricing_that_runs_the_lens_after_the_devils_advocate_fails(self):
        self.cut("playbooks/gtm/FORMS/PRICING_AND_PACKAGING.md", "9. **Buyer lens, then independent challenge.**", "9. **Independent challenge, then buyer lens.**")
        self.cut("playbooks/gtm/FORMS/PRICING_AND_PACKAGING.md", "First run the [buyer lens check](../../../recipes/buyer-lens-check/RECIPE.md) on the proposed price or package: would the main buyer pay for it? Its reaction is an assumption, not evidence, and a real buyer's reaction outranks it. Then the Devil's Advocate review:", "Devil's Advocate review, then the [buyer lens check](../../../recipes/buyer-lens-check/RECIPE.md) buyer lens:")
        self.assertIn("the buyer lens does not run before the Devil's Advocate in pricing", forms(self.tmp))

    def test_an_unregistered_recipe_fails(self):
        self.cut("playbooks/gtm/COOKBOOK.md", "recipes/buyer-lens-check/RECIPE.md", "recipes/versioning/RECIPE.md")
        self.assertIn("COOKBOOK.md does not link the recipe", registered(self.tmp))
        data = json.loads(read(self.tmp, "packages.json"))
        data["packages"] = [p for p in data["packages"] if p["id"] != "buyer-lens-check"]
        (self.tmp / "packages.json").write_text(json.dumps(data), encoding="utf-8")
        self.assertIn("the recipe is not in packages.json at 0.1.0-rc.1", registered(self.tmp))

    def test_a_missing_reaction_record_fails(self):
        self.cut("playbooks/gtm/FORMS/RECORDS.md", "## Buyer reaction", "## Other")
        self.assertIn("no private buyer reaction record", forms(self.tmp))


if __name__ == "__main__":
    unittest.main()
