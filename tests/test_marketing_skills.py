"""The marketing recipes that take one job from start to finish, each with its open skill.
Each rule reads a copy of the repository and lists what is wrong; it passes on the real files and fails on a copy with
the text taken out. This proves wording is present, not that an agent follows it.

Run: python3 -I -m unittest discover -s tests -p test_marketing_skills.py
"""
import json
import re
import shutil
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IDS = (
    "ideal-customer-profile",  # recipe
    "customer-journey-map",  # recipe
    "offer-and-landing-page",  # recipe
    "search-ads-that-bring-buyers",  # recipe
    "email-from-sign-up-to-sale",  # recipe
    "content-that-gets-found",  # recipe
)
FOUNDATION = ("ideal-customer-profile", "customer-journey-map")
PROOF = "offer-and-landing-page"
PROOF_POINTERS = ("customer-journey-map", "email-from-sign-up-to-sale")
# How a young business gets proof and shows it.
PROOF_MARKS = ("## Early proof", "Own use and demonstration", "Friends and family", "First users", "Own score, 0 to 5",
               "Public reviews", "Named cases", "How happy are you with it, 0 to 5?", "What nearly stopped you?")
# The short check a page gets before paid visitors: its seven looks and the only three things that stop spending.
CHECK_MARKS = ("## Check before paid traffic", "10 to 15 minutes, writing the list of fixes included", "where they first heard of you", "Same promise.",
               "390 x 844", "Easy to scan.", "without zooming", "Then ask the owner what else there is", "a page never fails for its proof",
               "whether a card is needed", "One full run", "tracking parameter", "the email that arrives", "the owner's list",
               "the one that loses most buyers first", "only three findings stop the spending:", "a link or form that does not work",
               "a sign-up that does not arrive", "a promise in the ad or on the page that the next step does not keep",
               "the page each main button leads to", "write your guess and mark it", "With no ad yet",
               "before closing any cookie or pop-up box", "1280 x 800 and 1440 x 900", "First list the proof already on the site",
               "Press the main button.", "price, stock and who can buy", "still there after the page loads",
               "Without permission to submit", "at most seven fixes", "change one thing and look again")
# The owner's own yes: the agent fills in the sheet and asks once.
OWN_WORDS = "When the owner has said yes in their own words, fill in the [start sheet]"
# Time is work in each skill, not only a slogan: the line that makes it so.
FIRST_PRINCIPLE = "Time kills deals!"
PACE = {"ideal-customer-profile": "Approach the first ten the same day", "customer-journey-map": "Our longest wait is always among the leaks examined.",
        "offer-and-landing-page": "at night too", "search-ads-that-bring-buyers": "answered within the hour in working time",
        "email-from-sign-up-to-sale": "Answer replies before sending anything new.", "content-that-gets-found": "just before they buy"}
OWNER_DECIDES = "The business owner decides which proof to use and how to present it."
LECTURES = ("invented", "breaks the core rules", "the law", "not allowed", "ico.org.uk", "asa.org.uk", "ftc.gov", "gov.uk")
SHARED = ("## Inputs", "## Steps", "## What you hand over", "## The one number", "## Worked example")
CONTRACT = ("## Outcome", "## When to use, and not", "## Human touchpoints", "## Authority and limits", "## Chain",
            "## Private configuration", "## Acceptance evidence", "## Evidence level")
APPROVAL = "A person approves money beyond the agreed budget, prices, claims without proof and contacting people in a new way."
LIMITS = {"RECIPE.md": 900, "SKILL.md": 780}  # each skill carries the sentence on the owner's own yes
JOURNEY = "customer-journey-map"
# Two carry more: the journey, and the page with its check before paid traffic.
LONGER = {JOURNEY: {"RECIPE.md": 1100}, PROOF: {"RECIPE.md": 1100, "SKILL.md": 1450}}
# The journey starts before the website, runs in the buyer's own words and validates each stage truthfully.
JOURNEY_MARKS = ("life before us", "Where did you first hear of us", "How do I feel?", "satisfying, weak or none",
                 "Robert Cialdini", "reciprocity", "commitment and consistency", "social proof", "authority", "liking",
                 "scarcity", "unity", "told by a friend, caught by a post or advert, searching")


def faults(root, rid):
    folder = root / "recipes" / rid
    texts = {}
    errs = []
    for name in ("RECIPE.md", "SKILL.md", "NOTICE.md"):
        if not (folder / name).is_file():
            return [f"{name} is missing"]
        texts[name] = (folder / name).read_text(encoding="utf-8")
    recipe, skill = texts["RECIPE.md"], texts["SKILL.md"]
    limits = dict(LIMITS, **LONGER.get(rid, {}))
    if skill.split("\n# ", 1)[-1].split("\n\n")[1:2] != [FIRST_PRINCIPLE]:
        errs.append("SKILL.md does not open with the first principle")
    errs += [f"{name} loses the pace: {PACE[rid]!r}" for name in ("RECIPE.md", "SKILL.md") if PACE[rid] not in texts[name]]
    if "\nStatus: draft-only.\n" not in skill:  # the first step refers to it
        errs.append("SKILL.md holds no Status line")
    if OWN_WORDS not in " ".join(skill.split()):
        errs.append("SKILL.md does not say how the owner's own yes starts it")
    if OWNER_DECIDES not in recipe:
        errs.append("RECIPE.md does not leave the proof to the owner")
    errs += [f"{name} lectures: {word!r}" for name in ("RECIPE.md", "SKILL.md") for word in LECTURES if word in texts[name].lower()]
    if rid == PROOF:
        errs += [f"{name} lacks {mark!r}" for name in ("RECIPE.md", "SKILL.md") for mark in PROOF_MARKS if mark not in texts[name]]
        errs += [f"SKILL.md lacks {mark!r}" for mark in CHECK_MARKS if mark not in skill]
    if rid in PROOF_POINTERS:
        errs += [f"{name} does not point to Early proof" for name in ("RECIPE.md", "SKILL.md") if "`offer-and-landing-page`, Early proof" not in texts[name]]
    if rid == JOURNEY:
        errs += [f"{name} lacks {mark!r}" for name in ("RECIPE.md", "SKILL.md") for mark in JOURNEY_MARKS if mark not in texts[name]]
    for name, most in limits.items():
        if len(texts[name].split()) > most:
            errs.append(f"{name} is over {most} words")
        if APPROVAL not in texts[name]:
            errs.append(f"{name} does not say what a person approves")
        if re.search("[\u2013\u2014]", texts[name]):
            errs.append(f"{name} holds an en or em dash")
    errs += [f"RECIPE.md has no '{s}'" for s in SHARED + CONTRACT if f"\n{s}\n" not in recipe]
    errs += [f"SKILL.md has no '{s}'" for s in SHARED if f"\n{s}\n" not in skill]
    first, last = recipe.find("\n## Inputs\n"), recipe.find("\n## Human touchpoints\n")
    shared, told = recipe[first:last], skill
    if rid == PROOF:  # the recipe points to the check, the skill holds it
        shared, told = (re.sub(r"(?s)\n## Check before paid traffic\n.*?(?=\n## )", "", t) for t in (shared, told))
        if "(SKILL.md#check-before-paid-traffic)" not in recipe:
            errs.append("RECIPE.md does not point to the check")
    if first < 0 or last < 0 or shared.strip() not in told:
        errs.append("SKILL.md and RECIPE.md carry different instructions")
    number = skill.split("\n## The one number\n")[-1].split("\n## ")[0]
    if not re.search(r"\b(Stop|stop|Change|change)\b", number):
        errs.append("the one number has no stop or change rule")
    if not skill.startswith(f"---\nname: {rid}\ndescription: "):
        errs.append("SKILL.md has no open-skill front matter")
    if rid not in FOUNDATION:
        inputs = skill.split("\n## Inputs\n")[-1].split("\n## ")[0]
        made = "".join((root / "recipes" / source / "SKILL.md").read_text(encoding="utf-8") for source in FOUNDATION)
        errs += [f"Inputs do not start from {source}" for source in FOUNDATION if f"`{source}`" not in inputs]
        errs += [f"Inputs name a field nobody hands over: {field}" for field in re.findall(r"(?<!\*)\*([^*\n]+)\*(?!\*)", inputs)
                 if not re.search(rf"(?m)(^|\| ){re.escape(field)}( \||:|$)", made)]
    registry = {p["id"]: p for p in json.loads((root / "packages.json").read_text(encoding="utf-8"))["packages"]}
    if registry.get(rid, {}).get("path") != f"recipes/{rid}":
        errs.append("not in packages.json")
    if f"]({rid}/RECIPE.md)" not in (root / "recipes/README.md").read_text(encoding="utf-8"):
        errs.append("not in recipes/README.md")
    return errs


class MarketingSkills(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="marketing-skills-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def copy(self, rid):
        shutil.rmtree(self.tmp, True)
        for folder in {rid} if rid in FOUNDATION else {rid, *FOUNDATION}:
            shutil.copytree(ROOT / "recipes" / folder, self.tmp / "recipes" / folder)
        shutil.copy(ROOT / "recipes/README.md", self.tmp / "recipes/README.md")
        shutil.copy(ROOT / "packages.json", self.tmp / "packages.json")

    def cut(self, rel, old, new):
        path = self.tmp / rel
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new), encoding="utf-8")

    def test_the_real_files_pass(self):
        for rid in IDS:
            with self.subTest(rid):
                self.assertEqual(faults(ROOT, rid), [])

    def test_each_journey_rule_is_needed(self):
        for name in ("RECIPE.md", "SKILL.md"):
            for mark in JOURNEY_MARKS:
                with self.subTest(file=name, mark=mark):
                    self.copy(JOURNEY)
                    self.cut(f"recipes/{JOURNEY}/{name}", mark, "x")
                    self.assertIn(f"{name} lacks {mark!r}", faults(self.tmp, JOURNEY))

    def test_the_early_proof_rules_and_the_pointers_to_them_are_needed(self):
        cases = [(PROOF, mark, f"{{name}} lacks {mark!r}") for mark in PROOF_MARKS]
        cases += [(rid, "`offer-and-landing-page`, Early proof", "{name} does not point to Early proof") for rid in PROOF_POINTERS]
        for rid, mark, fault in cases:
            for name in ("RECIPE.md", "SKILL.md"):
                with self.subTest(recipe=rid, file=name, mark=mark):
                    self.copy(rid)
                    self.cut(f"recipes/{rid}/{name}", mark, "x")
                    self.assertIn(fault.format(name=name), faults(self.tmp, rid))

    def test_the_check_before_paid_traffic_is_needed(self):
        for name in ("SKILL.md",):
            for mark in CHECK_MARKS:
                with self.subTest(file=name, mark=mark):
                    self.copy(PROOF)
                    self.cut(f"recipes/{PROOF}/{name}", mark, "x")
                    self.assertIn(f"{name} lacks {mark!r}", faults(self.tmp, PROOF))

    def test_the_ads_skill_and_the_paid_route_point_to_the_check(self):
        for name in ("RECIPE.md", "SKILL.md"):
            text = (ROOT / "recipes/search-ads-that-bring-buyers" / name).read_text(encoding="utf-8")
            self.assertIn("Check it before paid traffic (`offer-and-landing-page`)", text)
        route = (ROOT / "playbooks/gtm/ROUTES/paid-campaign.md").read_text(encoding="utf-8")
        self.assertIn("recipes/offer-and-landing-page/SKILL.md#check-before-paid-traffic", route)

    def test_the_owner_decides_on_proof_and_a_lecture_fails(self):
        for rid in IDS:
            with self.subTest(recipe=rid):
                self.copy(rid)
                self.cut(f"recipes/{rid}/RECIPE.md", OWNER_DECIDES, "x")
                self.assertIn("RECIPE.md does not leave the proof to the owner", faults(self.tmp, rid))
        for word in LECTURES:
            for name in ("RECIPE.md", "SKILL.md"):
                with self.subTest(file=name, word=word):
                    self.copy(PROOF)
                    self.cut(f"recipes/{PROOF}/{name}", "## Steps", "## Steps\n\n" + word)
                    self.assertIn(f"{name} lectures: {word!r}", faults(self.tmp, PROOF))

    def test_time_is_in_every_skill(self):
        for rid in IDS:
            self.copy(rid)
            self.cut(f"recipes/{rid}/SKILL.md", FIRST_PRINCIPLE, "x")
            self.assertIn("SKILL.md does not open with the first principle", faults(self.tmp, rid))
            for name in ("RECIPE.md", "SKILL.md"):
                with self.subTest(recipe=rid, file=name):
                    self.copy(rid)
                    self.cut(f"recipes/{rid}/{name}", PACE[rid], "x")
                    self.assertIn(f"{name} loses the pace: {PACE[rid]!r}", faults(self.tmp, rid))

    def test_each_part_is_needed(self):
        for rid in IDS:
            base = f"recipes/{rid}/"
            cases = [(base + "RECIPE.md", f"\n{s}\n", "\n## x\n", f"RECIPE.md has no '{s}'") for s in SHARED + CONTRACT]
            cases += [
                (base + "SKILL.md", APPROVAL, "x", "SKILL.md does not say what a person approves"),
                (base + "SKILL.md", "Status: draft-only.", "x", "SKILL.md holds no Status line"),
                (base + "SKILL.md", OWN_WORDS, "x", "SKILL.md does not say how the owner's own yes starts it"),
                (base + "SKILL.md", "\n## Worked example\n", "\n## Worked example\n" + "word " * 1100, f"SKILL.md is over {dict(LIMITS, **LONGER.get(rid, {}))['SKILL.md']} words"),
                (base + "SKILL.md", "\n## Inputs\n", "\n## Inputs\n\nx\n", "SKILL.md and RECIPE.md carry different instructions"),
                (base + "SKILL.md", "## Inputs", "## Inputs \u2014", "SKILL.md holds an en or em dash"),
                (base + "SKILL.md", f"name: {rid}", "name: x", "SKILL.md has no open-skill front matter"),
                ("recipes/README.md", f"]({rid}/RECIPE.md)", "](x)", "not in recipes/README.md"),
            ]
            if rid not in FOUNDATION:
                cases += [(base + "SKILL.md", "`customer-journey-map`", "`x`", "Inputs do not start from customer-journey-map"),
                          (base + "SKILL.md", "## Inputs\n\n", "## Inputs\n\n*Nothing*\n", "Inputs name a field nobody hands over: Nothing")]
            cases.append(("packages.json", f'"path": "recipes/{rid}"', '"path": "x"', "not in packages.json"))
            for rel, old, new, fault in cases:
                with self.subTest(recipe=rid, fault=fault):
                    self.copy(rid)
                    self.cut(rel, old, new)
                    self.assertIn(fault, faults(self.tmp, rid))


if __name__ == "__main__":
    unittest.main()
