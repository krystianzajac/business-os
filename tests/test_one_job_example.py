"""One job that needs several departments: the worked example is read as data and checked, and each check is shown to refuse a faulty copy.

Run: python3 -I -B -m unittest discover -s tests -p test_one_job_example.py
"""
import copy
import datetime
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
WRITE = {"mail.send"}
AMOUNT = re.compile(r"\d[\d,]*\s*pounds")
MONTHS = {"03": "March"}
ISO = re.compile(r"\d{4}-\d{2}-\d{2}")
DEPARTMENTS = {"finance", "customer-experience", "gtm", "chair", "dispatch", "person"}


def blueprint(department):
    return json.loads((ROOT / "blueprint-contract" / "departments" / (BLUEPRINTS[department] + ".blueprint.json")).read_text(encoding="utf-8"))["spec"]["permissions"]


def human(day):
    """2027-03-12 as it is written in the readable example: 12 March."""
    return f"{int(day[8:])} {MONTHS[day[5:7]]}"
SEVEN = {"ordinary-reminder", "renewal-meeting", "one-question", "paid-while-open", "takeover", "ledger-unreadable", "no-answer"}
QUESTION_PARTS = ("recommendation", "alternative", "deadline", "without_answer")


def allowed(department):
    return set(blueprint(department)["allow"])


def renders(value):
    """How a recorded fact is written in the readable example: dates as 12 March, a date with a time as 8 March 18:00 (the time alone also counts)."""
    if not isinstance(value, str):
        return [str(value)]
    full = re.sub(r"(\d{4}-\d{2}-\d{2}) (\d\d:\d\d)", lambda m: f"{human(m.group(1))} {m.group(2)}", value)
    day = ISO.sub(lambda m: human(m.group(0)), full)
    return [day, day.split(" ", 2)[-1]] if re.fullmatch(r"\d+ \w+ \d\d:\d\d", day) else [day]


def agree(data, md):
    """Every recorded fact of a scene is the one the readable example gives: the time, the decider, the proof, the records, the holds, the question and the message."""
    errs, cast = [], data["cast"]
    paras = {m.group(1): m.group(0) for m in re.finditer(r"\*\*Scene (\d+), .*?(?=\n\n\*\*Scene |\n\n## )", md, re.S)}
    for s in data["scenes"]:
        n = s["id"].split("-")[1]
        text = paras.get(n, "")
        if not text.startswith(f"**Scene {n}, {s['time']}."):
            errs.append(f"{s['id']}: its time {s['time']} is not the time of the scene in the example")
        if s["who_decided"] not in cast or s["who_decided"] not in text:
            errs.append(f"{s['id']}: the decider {s['who_decided']} is not a member of the cast or not named in the scene")
        for r in s["reads"]:
            if cast.get(r["agent"]) != r["department"] or r["department"] not in DEPARTMENTS:
                errs.append(f"{s['id']}: {r['agent']} is not an agent of {r['department']}")
        for key, value in s.get("proof", {}).items():
            if isinstance(value, bool) or isinstance(value, int):
                continue
            for item in value if isinstance(value, list) else [value]:
                if not any(c.lower() in text.lower() for c in renders(item)[:1]) and not any(c.lower() in text.lower() for c in renders(item)):
                    errs.append(f"{s['id']}: the proof {key} ({item}) is not written in the scene")
        for r in s.get("runs", []):
            if f"At {r['time']}" not in text or r["agent"] not in cast or r["due_items"] != 1:
                errs.append(f"{s['id']}: the run at {r['time']} is not the one in the scene")
    by = {s["id"]: s for s in data["scenes"]}
    if any(s.get("proof", {}).get("other_work_continues") is not True for s in data["scenes"] if s["event"] == "ledger-unreadable"):
        errs.append("the ledger scene does not let other work continue")
    for q in data["questions"]:
        scene = by.get(q["scene"], {})
        proof = scene.get("proof", {})
        if not scene.get("person_asked") or (proof.get("decision_id"), proof.get("version"), proof.get("authorised_responder")) != (q["id"], q["version"], q["asked_of"]) or q["asked_of"] not in cast:
            errs.append(f"question {q['id']}: its scene does not record the same decision, version and responder")
        if q["retired_at"] != by[q["retired_in"]]["time"] or by[q["retired_in"]]["event"] != "paid-while-open":
            errs.append(f"question {q['id']}: it is not retired when the payment is matched")
    if f"{human(data['day'])} {data['day'][:4]}" not in md or any(v not in DEPARTMENTS for v in cast.values()):
        errs.append("the day of the example or a member of the cast is not the one in the example")
    for h in data["holds"]:
        if not (h["id"] in md and h["owner"] in cast and h["customer"] in md):
            errs.append(f"hold {h['id']}: not in the example, or an owner who is not in the cast")
        if not h["set_on"] <= h["next_check"] <= h["last_day"] or human(h["next_check"]) not in md:
            errs.append(f"hold {h['id']}: its next check is outside the hold or not in the example")
        if h["status"] == "ended" and h["ended_on"] != data["day"] or h["status"] == "cancelled" and h["ended_on"] != data["payment"]["day"]:
            errs.append(f"hold {h['id']} did not end on the day it ended in the example")
        if (datetime.date.fromisoformat(h["last_day"]) - datetime.date.fromisoformat(h["set_on"])).days > 3:
            errs.append(f"hold {h['id']} is longer than the 3 days rule H1 allows")
    proven = next((s["proof"] for s in data["scenes"] if s["event"] == "renewal-meeting"), {})
    held = next((h for h in data["holds"] if h["id"] == "H-7"), {})
    if (proven.get("owner"), proven.get("last_day"), proven.get("next_check")) != (held.get("owner"), held.get("last_day"), held.get("next_check")):
        errs.append("the hold record and the proof of the meeting scene give another owner, last day or next check")
    paid = next((s for s in data["scenes"] if s["event"] == "paid-while-open"), {})
    gone = next((h for h in data["holds"] if h["id"] == "H-7"), {})
    if data["payment"]["time"] != paid.get("time") or paid.get("proof", {}).get("cancelled_action") != f"reminder {gone.get('id')}" or gone.get("status") != "cancelled" \
            or data["payment"]["customer"] not in data["customer"]:
        errs.append("the payment, the cancelled reminder and the hold do not agree")
    last = next((s for s in data["scenes"] if s["event"] == "no-answer"), {})
    ended = next((h for h in data["holds"] if h["id"] == "H-5"), {})
    if last.get("proof", {}).get("hold_status") != ended.get("status") or ended.get("ended_on") != "2027-03-09":
        errs.append("the hold that ends with no answer is not recorded as ended today")
    first = next((s for s in data["scenes"] if s["event"] == "ordinary-reminder"), {})
    for m in data["customer_messages"]:
        if m["kind"] not in ("reminder", "one message"):
            errs.append(f"the message to {m['to']} is of a kind the example does not know")
        if m["kind"] == "reminder" and (m["time"] != first.get("time") or m["sent_by"] != f"{first.get('sender')} under the standing mandate"):
            errs.append("the reminder was not sent at the time of its scene by the sender named there")
        if m["to"] not in md or m["time"] not in md or (m["kind"] == "one message" and (m["sent_by"] not in cast or m.get("approved_by") != m["sent_by"] or cast[m["sent_by"]] != "person")):
            errs.append(f"the message to {m['to']}: its time, recipient or approver is not the one in the example")
    one = next((m for m in data["customer_messages"] if m["kind"] == "one message"), {})
    for p in data["promises"]:
        if p["message_time"] != one.get("time") or p["what"] not in one.get("text", "") or f"by Friday {human(p['due'])}" not in one.get("text", ""):
            errs.append(f"promise {p['id']}: its due day or the time of the message is not the one in the example")
    records = md.split("## What each department wrote in its own records")[1]
    for dept, items in data["records"].items():
        for item in items:
            if item not in records:
                errs.append(f"{dept}: the record '{item}' is not in the example")
    if data["senders"][0]["own_blueprint"] != "needed, not yet written":
        errs.append("the sender's Blueprint is not stated as needed")
    return errs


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
            elif src not in ("page", "own-records") and src not in next((x.get("reads", []) for x in data["senders"] if x["agent"] == read["agent"]), []):
                errs.append(f"{s['id']}: {read['agent']} reads {src}, and has no Blueprint to allow it")
    # whoever sends has its own identity and write capability; an agent that only drafts never sends
    senders = {x["agent"]: x for x in data["senders"]}
    drafts = blueprint("finance")
    if drafts["externalWrite"] is not False or WRITE & set(drafts["allow"]) or "mail.draft" not in drafts["allow"]:
        errs.append("the Finance operator Blueprint is no longer draft only")
    for x in senders.values():
        if data["cast"].get(x["agent"]) != "dispatch":   # an agent of a department only drafts
            errs.append(f"the sender {x['agent']} is not the routine sender but an agent of {data['cast'].get(x['agent'])}, which only drafts")
        if not x["own_identity"] or x["capability"] not in WRITE or not x["own_blueprint"] or x["agent"] not in md or "own Blueprint" not in md:
            errs.append(f"the sender {x['agent']} has no own identity, no write capability or no word that it needs its own Blueprint")
    for m in data["customer_messages"]:
        if m["kind"] == "reminder" and not any(m["sent_by"].startswith(a) for a in senders):
            errs.append(f"the reminder to {m['to']} was not sent by a sender with its own identity")
    for s in scenes:
        if s.get("sender") and s["sender"] not in senders:
            errs.append(f"{s['id']}: {s['sender']} is not a declared sender")
    # from the minute the page opens, nothing but an essential notice goes to the customer until the one message
    opened = [s["time"] for s in scenes if s.get("opens_page")]
    last = max((m["time"] for m in data["customer_messages"] if m["to"] == data["customer"]), default="")
    runs = [r for s in scenes for r in s.get("runs", [])]
    if len(opened) != 1 or not any(opened[0] < r["time"] < last for r in runs if opened):
        errs.append("no scheduled run between the opening of the page and the one message")
    for r in runs:
        if opened and opened[0] <= r["time"] < last and (r["sent"] != 0 or r["essential_notice"]):
            errs.append(f"the run at {r['time']} sent something to the customer while the page was open")
    for x in senders.values():
        for source in x.get("reads", []):
            if not any(r["agent"] == x["agent"] and r["source"] == source for s in scenes for r in s["reads"]):
                errs.append(f"the sender {x['agent']} may read {source} and never does")
    # who sends checks the contact policy when it sends; who drafts never evaluates what only the case shows
    for s in scenes:
        if s.get("sender") and not any(r["agent"] == s["sender"] and r["source"] == "contact-policy" for r in s["reads"]):
            errs.append(f"{s['id']}: the sender did not check the contact policy")
        if any(r["source"] == "contact-policy" and r["agent"] not in senders for r in s["reads"]):
            errs.append(f"{s['id']}: the contact policy is checked by an agent that does not send")
        if any("business" in r and r["business"] == "H2" for r in s["rules"]):
            c = s.get("complaint_rule", {})
            if c.get("rule") != "H2" or not any(r["agent"] == c.get("asked_by") and r["source"] == "case-status.read" for r in s["reads"]):
                errs.append(f"{s['id']}: the question about the complaint is not asked by the agent that saw its status, or names another rule")
            if not any(r["agent"] == c.get("judged_by") and r["source"] == "cases.read" for r in s["reads"]) or c.get("passed_on") not in ("yes", "no") or f"{c.get('judged_by')} answers {c.get('passed_on')}, and nothing more" not in md:
                errs.append(f"{s['id']}: what the complaint is about is not judged by the agent that may read the case, or more than yes or no is passed on")
    # the chair has read the page and nothing else: every number in the question stands there
    page = md.split("## The shared page, three moments")[1].split("## What the agents said")[0]
    for q in data["questions"]:
        for number in re.findall(r"\d[\d,.]*\d|\d", q["text"]):
            if number not in page and not data["handoffs"]:
                errs.append(f"question {q['id']} says {number}, which is not on the page the chair has read")
    # the exact text to the customer is approved by whoever holds both roles, or by each of the two
    for m in data["customer_messages"]:
        if m["kind"] == "one message" and (set(m.get("approved_as", [])) != {"relationship-owner", "cx-owner"} or any(data["roles"].get(r) != m["approved_by"] for r in m["approved_as"])):
            errs.append("the exact text of the reply is not approved by the CX owner")
    # the question holds no amount unless a private handoff to the chair for this question is recorded
    for q in data["questions"]:
        if AMOUNT.search(q["text"]) and not any(h["question"] == q["id"] and h["to"] == "Agent Chair" and h["purpose"] == "this question only" for h in data["handoffs"]):
            errs.append(f"question {q['id']} holds an amount and no private handoff to the chair is recorded")
        if q["text"] not in md:
            errs.append(f"question {q['id']}: its text is not in the example")
        # an answer after the question was retired is refused, and the record agrees
        late = [a for a in q["late_answers"] if a["time"] > q["retired_at"]]
        if any(a["outcome"] != "refused" for a in late):
            errs.append(f"question {q['id']}: an answer after it was retired was not refused")
        if next(s for s in scenes if s["id"] == q["retired_in"])["proof"]["stale_answer_refused"] is not (all(a["outcome"] == "refused" for a in late) and bool(late)):
            errs.append(f"question {q['id']}: the proof of the refused stale answer differs from the answers")
    # a hold ends on its last day, or before it when it is cancelled, and the example says the same day
    proofs = {s["proof"]["last_day"] for s in scenes if s.get("proof", {}).get("last_day")}
    for h in data["holds"]:
        if h["status"] == "ended" and h["ended_on"] != h["last_day"]:
            errs.append(f"hold {h['id']} ended on {h['ended_on']}, not on its last day {h['last_day']}")
        if h["status"] == "cancelled" and h["ended_on"] > h["last_day"]:
            errs.append(f"hold {h['id']} was cancelled after its last day")
        if human(h["last_day"]) not in md or h["next_check"] > h["last_day"]:
            errs.append(f"hold {h['id']}: its last day is not the one the example gives, or its next check is after it")
    for day in proofs:
        if not any(h["last_day"] == day for h in data["holds"]):
            errs.append(f"a scene gives the last day {day}, which no hold has")
    errs += agree(data, md)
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

    def test_a_department_agent_as_sender_is_refused_also_when_every_place_agrees(self):
        def change(d):
            d["senders"][0]["agent"] = "Agent Accounts"
            for s in d["scenes"]:
                if s.get("sender"):
                    s["sender"] = "Agent Accounts"
            for m in d["customer_messages"]:
                m["sent_by"] = m["sent_by"].replace("Agent Dispatch", "Agent Accounts")
        self.refused(change, "is not the routine sender", MD.replace("Agent Dispatch", "Agent Accounts"))

    def test_the_drafter_judging_the_complaint_or_the_contact_policy_is_refused(self):
        four = lambda d: next(s for s in d["scenes"] if s["id"] == "scene-4")
        self.refused(lambda d: four(d)["complaint_rule"].update(judged_by="Agent Accounts"), "judged by the agent that may read the case")
        self.refused(lambda d: four(d)["complaint_rule"].update(passed_on="it is about a late delivery"), "more than yes or no")
        one = lambda d: next(s for s in d["scenes"] if s["id"] == "scene-1")
        self.refused(lambda d: one(d)["reads"].remove({"agent": "Agent Dispatch", "department": "dispatch", "source": "contact-policy"}), "did not check the contact policy")
        self.refused(lambda d: one(d)["reads"].append({"agent": "Agent Accounts", "department": "finance", "source": "contact-policy"}), "by an agent that does not send")

    def test_a_question_with_a_fact_the_chair_has_not_read_is_refused(self):
        for text in ("Brightside's invoice 1042 is overdue. Do you want", "Brightside has an invoice that is 18 days overdue. Do you want"):
            old = "Brightside has an invoice that is long overdue. Do you want"
            self.refused(lambda d: d["questions"][0].update(text=d["questions"][0]["text"].replace(old, text)), "which is not on the page", MD.replace(old, text))

    def test_a_reply_without_the_cx_owners_approval_is_refused(self):
        self.refused(lambda d: next(m for m in d["customer_messages"] if m["kind"] == "one message").update(approved_as=["relationship-owner"]), "not approved by the CX owner")
        self.refused(lambda d: d["roles"].update({"cx-owner": "Mr Lind"}), "not approved by the CX owner")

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

    def test_a_stale_answer_that_is_not_refused_is_an_error(self):
        self.refused(lambda d: d["scenes"][6]["proof"].update(stale_answer_refused=False), "stale answer")
        self.refused(lambda d: d["questions"][0]["late_answers"][0].update(outcome="counted"), "was not refused")

    def test_a_hold_that_ends_on_another_day_than_its_last_day_is_an_error(self):
        self.refused(lambda d: d["holds"][1].update(last_day="2027-03-07"), "last day")
        self.refused(lambda d: d["holds"][1].update(ended_on="2027-03-10"), "ended on")
        self.refused(lambda d: d["holds"][0].update(last_day="2027-03-07"), "last day")

    def test_a_scheduled_run_while_the_page_is_open_sends_nothing(self):
        self.refused(lambda d: d["scenes"][3]["runs"][0].update(sent=1), "while the page was open")
        self.refused(lambda d: d["scenes"][3].pop("runs"), "no scheduled run")
        self.refused(lambda d: d["scenes"][3]["runs"][0].update(time="10:00"), "no scheduled run")

    def test_the_sender_has_its_own_identity_and_a_write_capability_and_the_drafter_has_none(self):
        self.refused(lambda d: d["senders"][0].update(capability="mail.draft"), "no own identity, no write capability")
        self.refused(lambda d: d["senders"][0].update(own_identity=False), "no own identity")
        self.refused(lambda d: d["customer_messages"][0].update(sent_by="Agent Accounts"), "not sent by a sender")
        self.refused(lambda d: d["senders"].clear() or d["senders"].append({"agent": "Agent Accounts", "capability": "mail.send", "own_identity": True, "own_blueprint": "x"}), "sender")
        self.assertIn("mail.draft", blueprint("finance")["allow"])
        self.assertIs(blueprint("finance")["externalWrite"], False)
        self.assertFalse(WRITE & set(blueprint("finance")["allow"]))

    def test_an_amount_in_the_question_needs_a_recorded_private_handoff(self):
        self.refused(lambda d: d["questions"][0].update(text="The invoice of 4,800 pounds is 18 days overdue."), "holds an amount")

    def test_changing_any_one_fact_of_the_data_is_noticed_unless_it_is_free_text(self):
        """Each fact in the data is changed once. What no check notices is only text that describes and decides nothing."""
        free = {("business_rules",), ("events", "*", "expected"), ("scenes", "*", "runs", "*", "what")}
        def leaves(o, path=()):
            if isinstance(o, dict):
                for k, v in o.items():
                    yield from leaves(v, path + (k,))
            elif isinstance(o, list):
                for i, v in enumerate(o):
                    yield from leaves(v, path + (i,))
            else:
                yield path, o
        def is_free(path):
            return any(len(f) <= len(path) and all(a == "*" and isinstance(b, (str, int)) or a == b for a, b in zip(f, path)) for f in free)
        unnoticed = []
        for path, value in leaves(DATA):
            if isinstance(value, bool):
                new = not value
            elif isinstance(value, int):
                new = value + 1
            elif value is None:
                new = "x"
            elif re.fullmatch(r"\d{4}-\d\d-\d\d", value):
                new = value[:9] + ("1" if value[9] != "1" else "2")
            elif re.fullmatch(r"\d\d:\d\d", value):
                new = ("0" if value[0] != "0" else "1") + value[1:]
            else:
                new = value + " X"
            data = copy.deepcopy(DATA)
            node = data
            for key in path[:-1]:
                node = node[key]
            node[path[-1]] = new
            try:
                noticed = bool(check(data, MD))
            except (KeyError, TypeError, ValueError, StopIteration):  # a fact that breaks the check is noticed too
                noticed = True
            if not noticed and not is_free(path):
                unnoticed.append("/".join(map(str, path)))
        self.assertEqual(unnoticed, [])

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
