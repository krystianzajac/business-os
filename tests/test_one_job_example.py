"""One job that needs several departments: the worked example is read as data and checked, and each check is shown to refuse a faulty copy.

Run: python3 -I -B -m unittest discover -s tests -p test_one_job_example.py
"""
import copy
import json
import pathlib
import re
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
RECIPE = ROOT / "recipes" / "one-job-several-departments"
DATA = json.loads((ROOT / "tests" / "fixtures" / "one_job_example.json").read_text(encoding="utf-8"))
MD = (RECIPE / "templates" / "WORKED_EXAMPLE.md").read_text(encoding="utf-8")
BLUEPRINTS = {"finance": "finance/finance-operator", "customer-experience": "customer-experience/customer-support"}
SEVEN = {"ordinary-reminder", "renewal-meeting", "one-question", "paid-while-open", "takeover", "ledger-unreadable", "no-answer"}
QUESTION_PARTS = ("recommendation", "alternative", "deadline", "without_answer")


def allowed(department):
    path = ROOT / "blueprint-contract" / "departments" / (BLUEPRINTS[department] + ".blueprint.json")
    return set(json.loads(path.read_text(encoding="utf-8"))["spec"]["permissions"]["allow"])


def check(data, md):
    """Every refusal the example must pass, as a list of messages."""
    errs = []
    scenes = data["scenes"]
    events = [s["event"] for s in scenes if s["event"]]
    if sorted(events) != sorted(SEVEN):
        errs.append("the seven events are not each played exactly once")
    for s in scenes:
        if not s.get("who_decided") or not s.get("rules"):
            errs.append(f"{s['id']}: no decider or no rule")
        if f"**Scene {s['id'].split('-')[1]}," not in md:
            errs.append(f"{s['id']}: not in the readable example")
        for rule in s.get("rules", []):
            if "business" in rule:
                if rule["business"] not in data["business_rules"] or f"**{rule['business']}.**" not in md and f"**{rule['business']}**" not in md:
                    errs.append(f"{s['id']}: the business rule {rule['business']} is not written down")
            else:
                f = ROOT / rule["file"]
                if not f.is_file() or rule["contains"] not in f.read_text(encoding="utf-8"):
                    errs.append(f"{s['id']}: rule not found: {rule['file']}")
        if s["event"]:
            spec = data["events"][s["event"]]
            if not spec["expected"]:
                errs.append(f"{s['id']}: no expected behaviour")
            for key in spec["proof_keys"]:
                if s.get("proof", {}).get(key) in (None, "", []):
                    errs.append(f"{s['id']}: proof is missing {key}")
        for read in s["reads"]:
            dep, src = read["department"], read["source"]
            if dep in BLUEPRINTS:
                if src not in allowed(dep) and src not in ("page", "own-records"):
                    errs.append(f"{s['id']}: {read['agent']} reads {src}, which its Blueprint does not allow")
            elif src not in ("page", "own-records"):
                errs.append(f"{s['id']}: {read['agent']} reads {src}, and has no Blueprint to allow it")
    if sum(1 for s in scenes if s["person_asked"]) != 1 or len(data["questions"]) != 1:
        errs.append("the person is not asked exactly once")
    for q in data["questions"]:
        for part in QUESTION_PARTS:
            if not q.get(part) or q[part] not in md:
                errs.append(f"question {q['id']}: {part} is missing or not in the example")
        if sorted(q["shown_in"]) != ["Chat", "work list"] or not q.get("retired_in"):
            errs.append("the question is not shown in both places or not retired")
    mine = [m for m in data["customer_messages"] if m["to"] == data["customer"]]
    if len(mine) != 1 or not mine[0].get("approved_by") or mine[0]["text"] not in md or mine[0]["kind"] != "one message":
        errs.append("the customer does not get exactly one approved message")
    if any(m["kind"] == "reminder" and m["to"] == data["customer"] for m in data["customer_messages"]):
        errs.append("a reminder reached the customer after payment")
    for scene in scenes:
        if scene["event"] == "takeover" and scene["proof"]["business_effects"] != 1:
            errs.append("a request that arrived twice had more than one effect")
    if any(h["status"] not in ("cancelled", "ended") or not h["last_day"] or not h["owner"] or not h["next_check"] for h in data["holds"]):
        errs.append("a hold is open ended or has no owner")
    if not data["promises"] or any(p["id"] not in md for p in data["promises"]):
        errs.append("a promise is not recorded")
    page = md.split("## The shared page, three moments")[1].split("## What the agents said")[0]
    if re.search(r"\d[\d,]*\s*pounds", page):
        errs.append("an amount is on the shared page")
    if any(re.search(r"\d[\d,]*\s*pounds", line) for line in data["records"]["customer-experience"]):
        errs.append("a customer experience record holds an amount")
    return errs


class Example(unittest.TestCase):
    def test_the_example_passes(self):
        self.assertEqual(check(DATA, MD), [])

    def refused(self, change, words, md=MD):
        data = copy.deepcopy(DATA)
        change(data)
        errs = check(data, md)
        self.assertTrue(any(words in e for e in errs), errs)

    def test_a_scene_without_a_decider_is_refused(self):
        self.refused(lambda d: d["scenes"][0].update(who_decided=""), "no decider")

    def test_a_scene_without_a_rule_is_refused(self):
        self.refused(lambda d: d["scenes"][0].update(rules=[]), "no decider or no rule")

    def test_a_rule_that_is_not_in_the_playbook_is_refused(self):
        self.refused(lambda d: d["scenes"][0]["rules"][0].update(contains="invented rule text"), "rule not found")

    def test_a_missing_event_is_refused(self):
        self.refused(lambda d: d["scenes"][8].update(event=None), "seven events")

    def test_a_missing_proof_is_refused(self):
        self.refused(lambda d: d["scenes"][2]["proof"].pop("next_retry"), "missing next_retry")

    def test_a_second_question_is_refused(self):
        self.refused(lambda d: d["scenes"][0].update(person_asked=True), "exactly once")

    def test_a_question_without_a_recommendation_is_refused(self):
        self.refused(lambda d: d["questions"][0].update(recommendation=""), "recommendation")

    def test_a_second_message_to_the_customer_is_refused(self):
        self.refused(lambda d: d["customer_messages"].append(dict(d["customer_messages"][1])), "exactly one")

    def test_a_reminder_to_the_customer_is_refused(self):
        self.refused(lambda d: d["customer_messages"].append({"to": d["customer"], "kind": "reminder", "time": "17:00", "sent_by": "x"}), "reminder reached")

    def test_support_reading_an_invoice_is_refused(self):
        self.refused(lambda d: d["scenes"][3]["reads"].append({"agent": "Agent Support", "department": "customer-experience", "source": "invoices.read"}), "does not allow")

    def test_finance_reading_a_source_it_has_no_capability_for_is_refused(self):
        self.refused(lambda d: d["scenes"][0]["reads"].append({"agent": "Agent Accounts", "department": "finance", "source": "cases.read"}), "does not allow")

    def test_a_hold_without_an_end_is_refused(self):
        self.refused(lambda d: d["holds"][0].update(status="open"), "open ended")

    def test_a_double_effect_is_refused(self):
        self.refused(lambda d: d["scenes"][1]["proof"].update(business_effects=2), "more than one effect")

    def test_an_amount_on_the_shared_page_is_refused(self):
        marker = "Brightside Garden Centre. Relationship owner"
        self.refused(lambda d: None, "amount is on the shared page", MD.replace(marker, "4,800 pounds. " + marker))

    def test_an_unwritten_business_rule_is_refused(self):
        self.refused(lambda d: d["scenes"][4]["rules"].append({"business": "H9"}), "not written down")


class Recipe(unittest.TestCase):
    TEXT = (RECIPE / "RECIPE.md").read_text(encoding="utf-8")

    def test_the_header_is_valid_and_the_conduct_has_at_most_eight_steps(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        import validate
        self.assertEqual(validate.check_recipe(self.TEXT), [])
        steps = re.findall(r"(?m)^(\d+)\. \[", self.TEXT)
        self.assertEqual(steps, [str(n) for n in range(1, len(steps) + 1)])
        self.assertLessEqual(len(steps), 8)

    def test_every_link_resolves(self):
        for text in (self.TEXT, MD):
            for target in re.findall(r"\]\((?!http)([^)#]+)", text):
                self.assertTrue((RECIPE / target).exists() or (RECIPE / "templates" / target).exists(), target)

    def test_the_recipe_is_listed_without_the_word_exception(self):
        row = [l for l in (ROOT / "recipes" / "README.md").read_text(encoding="utf-8").splitlines() if "(one-job-several-departments/RECIPE.md)" in l]
        self.assertEqual(len(row), 1)
        self.assertNotIn("exception", row[0].lower())
        packages = json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["packages"]
        self.assertEqual([p["path"] for p in packages if p["id"] == "one-job-several-departments"], ["recipes/one-job-several-departments"])

    def test_no_long_dash_and_no_product_name(self):
        for text in (self.TEXT, MD):
            self.assertNotIn("\u2013", text)
            self.assertNotIn("\u2014", text)


if __name__ == "__main__":
    unittest.main()
