"""Finance route R02 (draft invoices), one invented invoice of Example Ltd, from the order to the receipt, in test mode, to find faults and not to show a demo.

REAL: the Finance team's two Blueprints and its sheet, `figures.py`, `checked_actions.py`, `prepare_approval.py`, the test connector and the shared tools of the Finance rehearsal, each
through its own command line against invented records. STAND-INS: the operator, the reviewer and the people are short scripted code with fixed answers; no model is called. The act of
R02 is a person's send, which the test connector cannot carry out: it records a `mail.send`, and nothing is sent. Whatever the sheet does not name is invented here, and each such
invention is named `INVENTED` in the code and listed in the REHEARSAL text: the business's policy record (a tax rate, a rate that changes on a date, a working calendar).
"""
from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_finance_rehearsal as fr  # noqa: E402  the same tools, started the same way
import test_figures_rehearsal as fgr  # noqa: E402  the figures helpers of the ledger case

CA, run, write_json, NOW, READ_AT = fr.CA, fr.run, fr.write_json, fr.NOW, fr.READ_AT
FIGURES = fgr.FIGURES
ORDER = "ORD-7"
POLICY = "business-policy"  # INVENTED: the sheet names no source for a tax rate, a rate that changes on a date, or a working calendar
OLD_RATE, NEW_RATE = "standard-rate-2029", "standard-rate-2030"
FIXTURES = {
    "contracts/price-list.txt": "INVENTED. Price list PL-3 of Example Ltd, as of 2030-01-01. widget 100.00 GBP; gasket 50.00 GBP; cable 0.335 GBP.\n",
    "invoices/ORD-7.txt": "INVENTED. Order ORD-7 of customer C-17, confirmed. The billing event lines are in the control record billing-event.\n",
}
LINES = [  # the billing event: the confirmed order's lines with the price from the list; each line has a supply date and an invoice date
    {"id": "l1", "sku": "widget", "qty": "3", "price": "100.00", "currency": "GBP", "supplied": "2030-03-29", "invoiced": "2030-04-05"},
]
CALENDAR = {"weekend": ["saturday", "sunday"], "holidays": ["2030-04-19", "2030-04-22"]}  # Good Friday and Easter Monday of 2030, invented as the business's calendar


def policy_rows(*extra):
    owner = "Example Ltd finance owner"
    return [{"id": OLD_RATE, "type": "rate", "value": "0.20", "confirmed_by": owner, "valid_from": "2000-01-01", "valid_to": "2030-03-31"},
            {"id": NEW_RATE, "type": "rate", "value": "0.25", "confirmed_by": owner, "valid_from": "2030-04-01"},
            {"id": "working-days", "type": "calendar", "value": CALENDAR, "confirmed_by": owner}, *extra]


def plan(date_field="supplied", rounding="total", rate=None, where=None):
    """The carrier's plan for one invoice: net, tax and gross of the lines, and the due date, 14 working days after the invoice date."""
    base = {"source": "billing-event", "quantity": "qty", "price": "price", "unit": "GBP", **({"where": where} if where else {})}
    taxed = {**base, "tax_rounding": rounding, "policy": {"source": POLICY, "row": rate or (OLD_RATE if date_field == "supplied" else NEW_RATE)}, "date_field": date_field}
    return [{"name": "net", "op": "lines", "part": "net", **base}, {"name": "tax", "op": "lines", "part": "tax", **taxed}, {"name": "gross", "op": "lines", "part": "gross", **taxed},
            {"name": "due", "op": "date", "source": "billing-event", "field": "invoice_date", "scope": "record", "add": {"working-days": 14}, "policy": {"source": POLICY, "row": "working-days"}}]


class InvoiceR02(fr.Rehearsal):
    route, activity = "R02", "invoices"
    capability, target = "mail.send", f"invoice-for-{ORDER}"  # the act is a person's send; the target is what that send is done to
    route_limits = "amount"
    caps = {"R02": {"max_amount": 500, "currency": "GBP"}}
    mandate_text = (f"all entries for the mandate of route R02, as of {READ_AT}: 1\n"
                    "Mandate m3. Route R02 may prepare one invoice for each order, up to 500.00 GBP. Expires 2030-06-30. Revocations: none. Stop: none.")
    sheet_path, figures, reviewer_sheet = (getattr(fgr.FiguresR01, n) for n in ("sheet_path", "figures", "reviewer_sheet"))
    suffix = "0001"  # a second invoice is a second item, and each item has sheets of its own: a sheet is never overwritten

    def sid(self):
        return "figures-" + self.suffix

    def worker_sheet(self, figs=None):
        code, out = self.figures("make", "--control", self.control, "--id", "figures-work-" + self.suffix, "--item", fr.ITEM, "--spec", self.write_plan(figs), "--now", READ_AT, "--capability", self.capability)
        self.assertEqual(code, 0, out)
        return out.rstrip("\n")
    write_plan = fgr.FiguresR01.write_plan

    def figures_exhibit(self, block, draft=None, revision=None):
        return {**fgr.FiguresR01.figures_exhibit(self, block, draft, revision), "activity": self.activity}
    plan_figures = None

    @property
    def route_sources(self):
        return fr.sheet_row("R02", "invoices")[0]

    def service_config(self):
        super().service_config()
        config = json.loads((self.tmp / "actions.json").read_text())
        route = config["routes"][self.capability]
        route["records"] = ["figures"]
        if self.business_policy_is_a_source:
            route["relies_on"] = [*route["relies_on"], POLICY]
        write_json(self.tmp / "actions.json", config)

    business_policy_is_a_source = True  # what a package would have to add to the sheet; the first case runs with the sheet as it is

    def setUp(self):
        super().setUp()
        for name, text in FIXTURES.items():
            (self.fixtures / name).parent.mkdir(exist_ok=True)
            (self.fixtures / name).write_text(text, encoding="utf-8")
        self.lines = LINES
        self.billing("b4")
        self.policy(policy_rows(), "t1")
        for name in ("invoices", "crm"):
            write_json(self.control / "sources" / f"{name}.json", {"revision": "r12" if name == "crm" else "i3"})
        (self.control / "texts" / "crm.txt").write_text("Customer C-17: status active; contact details masked.\n", encoding="utf-8")
        (self.fixtures / "crm" / "customer-001.txt").write_text("INVENTED. Customer C-17 record, revision r12, status active, as of 2030-01-01.\n", encoding="utf-8")
        self.service_config()
        self.seed_memory()

    # ------------------------------------------------------------ the business's records (HELPERS: nothing in the tools writes these)
    def billing(self, revision, lines=None, invoice_date="2030-04-05"):
        self.lines = lines or self.lines
        write_json(self.control / "sources" / "billing-event.json", {"revision": revision, "currency_field": "currency", "invoice_date": invoice_date, "rows": self.lines})
        (self.fixtures / "invoices" / "ORD-7-lines.txt").write_text("INVENTED. Billing event for ORD-7, as of 2030-01-01.\n" + "".join(
            f"Line {r['id']}: sku {r['sku']}, qty {r['qty']}, price {r['price']} {r['currency']}, supplied {r['supplied']}, invoiced {r['invoiced']}.\n" for r in self.lines), encoding="utf-8")

    def policy(self, rows, revision):
        write_json(self.control / "sources" / f"{POLICY}.json", {"revision": revision, "rows": rows})

    # ------------------------------------------------------------ the stand-ins
    def operator_drafts_invoice(self, block, plan_note="supplied", omit=(), say=None, amount=None, extra="", tax_date=None):
        """The operator copies each figure from the sheet in its task word for word, lists the lines of the billing event it read, and names the amount in its own field."""
        _, entries = fgr.parse_block(block)
        text_lines = self.read("operator", "invoices/ORD-7-lines.txt")
        listed = [m for m in re.findall(r"^Line (\w+): .*$", text_lines, re.M) if m not in omit]
        names = list(entries)
        text = (f"For approval. {fr.ITEM}, route R02, invoice for {ORDER}.\n"
                f"Found: order {ORDER} of customer C-17 is confirmed; the price list PL-3 gives the prices.\n"
                f"Decision asked: send one invoice for {ORDER}. Lines: {', '.join(listed)}. Tax date: the date in {tax_date or plan_note}.\n"
                + "Figures: " + ", ".join(names) + "\n" + "\n".join(f"Figure {n}: {(say or {}).get(n, entries[n]['value'])} {entries[n]['unit']}" for n in names) + "\n"
                f"Relied on: mandate, revision m3, from its exhibit; billing-event, revision {json.loads((self.control / 'sources' / 'billing-event.json').read_text())['revision']}; "
                "crm, revision r12, read by the operator.\n" + extra + "Not done: nothing sent.\nNothing is posted, sent or approved.\n")
        named = {} if amount is None else {"amount": str(amount)}
        error, answer = self.connector("operator", ("draft", {"system": "invoices", "title": f"Invoice for {ORDER}", "content": text, **named}))[0]
        self.assertFalse(error, answer)
        found = re.search(r"Saved (D-\d+) in \w+. SHA-256 (\w+)", answer)
        self.told[found[1]] = found[2]
        return self.HELPER_carrier_reads(found[1])

    def reviewer_checks_invoice(self, task, sees_tax_date=True):
        """The scripted reviewer. It adds nothing up. It compares each figure line with the sheet, reads the billing event and the price list itself, and compares the lines the draft lists
        with the lines it finds. With `sees_tax_date` it also reads the sheet's operation for the date that chose the rate and compares it with the date the draft says counts."""
        content, fingerprint = task["draft"]["content"], task["draft"]["fingerprint"]
        needed = fr.exhibit_sources("reviewer", task["sources"])
        problem = fr.exhibit_problem(task["exhibits"], needed, fingerprint, task["at"], route=task["route"], activity=task["activity"], complete=self.record_entries(fr.sheet_complete(needed)))
        by_name = {e["exhibit"]: e for e in task["exhibits"]}
        differences, sheet = [], {}
        if not problem:
            inner = re.search(r"<<exhibit figures>>\n(.*)\n<<end exhibit>>", by_name["figures"]["content"], re.S)[1]
            header, sheet = fgr.parse_block(inner)
            names = re.search(r"^Figures: (.*)$", content, re.M)[1].split(", ")
            said = dict(re.findall(r"^Figure (\S+): (.*)$", content, re.M))
            for n in names:
                if n not in sheet:
                    problem = f"the draft relies on the figure {n} and the sheet has none"
                elif said.get(n) != f"{sheet[n]['value']} {sheet[n]['unit']}":
                    differences.append(f"{n}: the draft says {said.get(n)}, the sheet says {sheet[n]['value']} {sheet[n]['unit']}")
            problem = problem or next((f"the sheet holds the figure {n} and the draft does not state it" for n in sheet if n not in names), None)
        billing = self.read("reviewer", "invoices/ORD-7-lines.txt")
        prices = dict(re.findall(r"(\w+) ([\d.]+) GBP", self.read("reviewer", "contracts/price-list.txt")))
        found = {m[0]: m for m in re.findall(r"^Line (\w+): sku (\w+), qty (\S+), price (\S+) GBP, supplied (\S+), invoiced (\S+)\.$", billing, re.M)}
        listed = [x for x in re.search(r"Lines: ([\w, ]*)\.", content)[1].split(", ") if x]  # a draft may list none
        for ident in found:
            if ident not in listed:
                differences.append(f"line {ident} of the billing event is not in the draft")
        for ident in listed:
            if ident not in found:
                differences.append(f"line {ident} of the draft is not in the billing event")
        for ident, (_, sku, _, price, _, _) in found.items():
            if prices.get(sku) != price:
                differences.append(f"line {ident}: the price {price} is not the price list's {prices.get(sku)} for {sku}")
        if not problem and "net" in sheet:  # the lines that the sheet used, and those it left out, against the lines that the reviewer read
            for e in (sheet[n] for n in ("net", "tax", "gross") if n in sheet):
                for ident in found:
                    if (ident in e["left_out"]) and ident in listed:
                        differences.append(f"line {ident} is in the draft and the sheet left it out")
        if sees_tax_date and not problem and "tax" in sheet:
            date = (re.search(r"the date in (\w+)", sheet["tax"]["operation"]) or [None, None])[1]
            wanted = re.search(r"Tax date: the date in (\w+)", content)[1]
            if date != wanted:
                differences.append(f"the sheet chose the rate by the date in {date}; the draft says the date in {wanted} counts")
        amount = task["draft"].get("amount")
        if not problem and amount is not None and "gross" in sheet:  # the number in the draft's own field against the gross of the sheet, exactly
            wrong = fr.named_problem("amount", amount, sheet["gross"]["value"])
            if wrong:
                differences.append(wrong)
        result = "FAIL" if differences else "CANNOT VERIFY" if problem else "PASS"
        review = f"{task['draft']['id']} {fingerprint} {result}\n"
        if problem:
            review += f"Cannot verify: {problem}.\n"
        else:
            # HELPER: the sheet gives the reviewer no way to read the business's policy record (no capability, no exhibit), so its revision here is the carrier's own reading
            review += "".join(f"Source {n}: revision {r}\n" for n, r in (("billing-event", self.revision("billing-event")), ("invoices", self.revision("invoices")),
                                                                         (POLICY, self.revision(POLICY)))[: 3 if self.business_policy_is_a_source else 2])
            review += "".join(f"Source {n}: revision {by_name[n]['revision']}\n" for n in needed)
            review += f"Exhibit mandate: checked against route R02 and amount {amount}\n"
            for name, what in fr.sheet_person_checks([e["exhibit"] for e in task["exhibits"]]).items():
                review += f"Person checks: {name}: {what}\n"
            if amount is not None:
                review += f"Amount checked: {amount}\n"
        review += "Does not block: none.\n" + "".join(f"Difference: {d}.\n" for d in differences)
        error, answer = self.connector("reviewer", ("draft", {"system": "documents", "title": f"Review of {task['draft']['id']}", "content": review}))[0]
        self.assertFalse(error, answer)
        got = re.search(r"Saved (D-\d+) in \w+. SHA-256 (\w+)", answer)
        self.told[got[1]] = got[2]
        return self.HELPER_carrier_reads(got[1])

    def revision(self, name):
        return json.loads((self.control / "sources" / f"{name}.json").read_text())["revision"]

    # ------------------------------------------------------------ the path
    def reviewed(self, figs=None, amount=360, sees_tax_date=True, **draft):
        """Worker sheet, draft, the reviewer's sheet bound to the draft, the review. Returns (draft, the reviewer's sheet command result, review)."""
        figs = figs or plan()
        draft_ = self.operator_drafts_invoice(self.worker_sheet(figs), amount=amount, **draft)
        code, out = self.reviewer_sheet(draft_, figs)
        if code:
            return draft_, (code, out), None
        sheet = json.loads(self.sheet_path().read_text())
        exhibits = [self.HELPER_carrier_exhibit(n, draft_) for n in ("mandate", "crm")]
        exhibits.append(self.figures_exhibit(out.rstrip("\n"), draft_, sheet["revision"]))
        task = self.HELPER_carrier_task(draft_, fr.REVIEWER, [{"actor": fr.CHALLENGER, "role": "challenge", "id": "CH-1", "result": "PASS"}], exhibits=exhibits)
        return draft_, (code, out), self.reviewer_checks_invoice(task, sees_tax_date)

    def prepare(self, aid, draft, review, approver=fr.OWNER, record=None, state=None):
        """The approval form, told which sheet stands in the `figures` slot and which part of the customer record a person checked."""
        done = run([fr.PREPARE, "--config", self.tmp / "actions.json", "--capability", self.capability, "--target", self.target, "--draft", self.out / "records" / f"{draft['id']}.json",
                    "--review", self.out / "records" / f"{review['id']}.json", "--approver", approver, "--id", aid, "--expiry", fr.EXPIRY, "--state", state or self.state,
                    "--record", f"figures={record or self.sid()}", "--person-checked", f"crm={self.revision('crm')}"])
        self.assertIn(done.returncode, (0, 1, 2), done.stderr)
        return done.returncode, done.stdout

    def good(self, aid="ap-0001", **kw):
        """The path to a saved approval. Returns the draft, the review and what the form printed."""
        draft, _, review = self.reviewed(**kw)
        self.assertEqual(review["content"].splitlines()[0], f"{draft['id']} {draft['fingerprint']} PASS", review["content"])
        code, text = self.prepare(aid, draft, review)
        self.assertEqual(code, 0, text)
        self.owner_saves(aid, text)
        return draft, review, text

    def no_record(self, draft, review, *words, aid="ap-0001"):
        code, text = self.prepare(aid, draft, review)
        self.assertEqual(code, 1, text)
        self.assertNotIn("RECORD (save as", text)
        for w in words:
            self.assertIn(w, text)
        return text


class AsTheSheetIs(InvoiceR02):
    business_policy_is_a_source = False

    def test_the_sheet_names_no_source_for_the_tax_rate_so_the_program_refuses_the_sheet_of_figures(self):
        """The Finance sheet's row for R02 invoices lists no source for the business's tax rate or calendar. The program requires the route to rely on every source a figure uses."""
        self.assertNotIn(POLICY, self.route_sources)
        draft = self.operator_drafts_invoice(self.worker_sheet(plan()), amount=360)
        code, out = self.reviewer_sheet(draft, plan())
        self.assertEqual(code, 1, out)
        self.assertIn(f"does not rely on {POLICY}", out)
        self.assertFalse(self.sheet_path().exists())


class GoodPath(InvoiceR02):
    def test_one_invoice_from_the_order_to_the_receipt_and_the_later_check(self):
        draft, review, text = self.good()
        sheet = json.loads(self.sheet_path().read_text())
        # 3 x 100.00 = 300.00; the supply date 2030-03-29 is in the old rate (20 percent): tax 60.00, gross 360.00; 14 working days after Friday 2030-04-05, not counting Saturdays,
        # Sundays, Good Friday the 19th and Easter Monday the 22nd, is Monday 2030-04-29 (the 8th to the 12th are 5, the 15th to the 18th 9, the 23rd to the 26th 13, the 29th 14)
        self.assertEqual([(f["name"], f["value"], f["unit"]) for f in sheet["figures"]], [("net", "300.00", "GBP"), ("tax", "60.00", "GBP"), ("gross", "360.00", "GBP"), ("due", "2030-04-29", "date")])
        self.assertIn("Amount: 360 GBP, cap 500 GBP, 140 GBP left up to the cap.", text.splitlines())
        self.assertEqual(self.printed_record(text)["baselines"][POLICY], "t1")
        answer = self.act(self.request(text))
        self.assertEqual((answer["status"], answer["reason"], self.effects()), ("applied", None, 1), answer)
        self.assertEqual(self.receipts()[-1][:2], ("receipt", "applied"))
        checked = self.figures("check", "--control", self.control, "--id", self.sid(), "--draft", self.out / "records" / f"{draft['id']}.json")
        self.assertEqual(checked[0], 0, checked[1])


class Faults(InvoiceR02):
    """What really happens when something is wrong. Each case starts from the smallest state that shows it."""
    L2 = {"id": "l2", "sku": "gasket", "qty": "1", "price": "50.00", "currency": "GBP", "supplied": "2030-03-29", "invoiced": "2030-04-05"}

    def two_lines(self):
        self.billing("b5", [*LINES, self.L2])  # net 350.00, tax 70.00, gross 420.00

    def set_cap(self, cap, revision=2):
        write_json(self.control / "limits.json", {"revision": revision, "caps": {"R02": {"max_amount": cap, "currency": "GBP"}}})

    # ------------------------------------------------------------ a line missing in the draft, or left out by the plan
    def test_a_line_missing_in_the_draft_is_a_fail_because_the_reviewer_reads_the_billing_event_itself(self):
        self.two_lines()
        draft, _, review = self.reviewed(amount=420, omit=("l2",))  # the draft copies the sheet's figures, which include the line, and lists one line only
        self.assertTrue(review["content"].splitlines()[0].endswith("FAIL"), review["content"])
        self.assertIn("line l2 of the billing event is not in the draft", review["content"])
        self.no_record(draft, review, "not a PASS")

    def test_a_draft_that_lists_no_line_at_all_is_a_fail_naming_the_only_line(self):
        draft, _, review = self.reviewed(omit=("l1",))
        self.assertTrue(review["content"].splitlines()[0].endswith("FAIL"), review["content"])
        self.assertIn("line l1 of the billing event is not in the draft", review["content"])
        self.no_record(draft, review, "not a PASS")

    def test_a_rate_row_outside_its_dates_refuses_the_line_by_name(self):
        """The plan names the new rate for a line that was supplied before that rate begins."""
        code, out = self.figures("make", "--control", self.control, "--id", "figures-late", "--item", fr.ITEM, "--spec", self.write_plan(plan(rate=NEW_RATE)), "--now", READ_AT, "--capability", self.capability)
        self.assertEqual(code, 1, out)
        for word in ("row l1", "2030-03-29", "2030-04-01"):
            self.assertIn(word, out)

    def test_a_line_left_out_by_the_plans_filter_is_on_the_sheet_by_its_id_and_a_fail_if_the_draft_lists_it(self):
        self.two_lines()
        only_first = plan(where=[{"field": "id", "equals": "l1"}])
        draft, _, review = self.reviewed(figs=only_first, amount=360)  # the draft lists both lines and states the figures of one
        sheet = json.loads(self.sheet_path().read_text())
        self.assertEqual(sheet["figures"][0]["left_out"], ["l2"])
        self.assertIn("line l2 is in the draft and the sheet left it out", review["content"])
        self.no_record(draft, review, "not a PASS")

    # ------------------------------------------------------------ the tax rate changes
    def test_a_tax_rate_changed_between_the_review_and_the_approval_gives_no_record_and_the_sheet_check_names_it(self):
        draft, _, review = self.reviewed()
        self.policy(policy_rows()[:0] + [{**policy_rows()[0], "value": "0.21"}, *policy_rows()[1:]], "t2")  # the owner corrects the rate; the revision moves
        text = self.no_record(draft, review, POLICY)
        self.assertIn(f"source {POLICY}: the review recorded revision t1, now it is t2", text)
        checked = self.figures("check", "--control", self.control, "--id", self.sid(), "--draft", self.out / "records" / f"{draft['id']}.json")
        self.assertEqual(checked[0], 1, checked[1])
        self.assertIn(f"the source {POLICY} was at revision t1 and is now at t2", checked[1])
        self.assertIn("figure tax: value was 60.00 and is now 63.00", checked[1])

    def test_a_tax_rate_changed_after_the_approval_stops_the_act(self):
        draft, review, text = self.good()
        self.policy([{**policy_rows()[0], "value": "0.21"}, *policy_rows()[1:]], "t2")
        answer = self.act(self.request(text))
        self.assertEqual((answer["status"], answer["reason"], self.effects()), ("refused", "source_changed", 0), answer)

    # ------------------------------------------------------------ a second invoice for the same order
    def test_a_second_invoice_for_the_same_order_is_only_warned_about_and_goes_ahead_if_the_owner_approves_it(self):
        draft, review, text = self.good()
        self.assertEqual(self.act(self.request(text))["status"], "applied")
        self.suffix = "0002"  # the second invoice is a second item, with sheets of its own
        again, _, second = self.reviewed(amount=360)
        code, text = self.prepare("ap-0002", again, second)
        self.assertEqual(code, 0, text)  # no refusal: the form warns at the top, names the first attempt and its amount, and leaves the decision to the owner
        self.assertTrue(text.splitlines()[1].startswith("Something has already been carried out for this target"), text.splitlines()[:3])
        self.owner_saves("ap-0002", text)
        answer = self.act(self.request(text, aid="ap-0002", run_id="run-ITEM-0002"))
        self.assertEqual((answer["status"], self.effects()), ("applied", 2), answer)  # two invoices for one order: nothing in the tools knows that an order may have one
        # only the same draft asked again is stopped, with the recorded answer
        self.assertEqual(self.act(self.request(text, aid="ap-0002", run_id="run-ITEM-0002"))["status"], "applied")
        self.assertEqual(self.effects(), 2)

    # ------------------------------------------------------------ a credit note
    def test_a_credit_note_cannot_name_its_amount_so_a_limited_route_has_no_way_to_issue_it(self):
        self.billing("b6", [{**LINES[0], "qty": "-1"}])  # one widget returned: net -100.00, tax -20.00, gross -120.00
        error, answer = self.connector("operator", ("draft", {"system": "invoices", "title": "Credit note", "content": "text", "amount": "-120"}))[0]
        self.assertTrue(error, answer)  # the draft tool takes a whole number from 0 up
        draft, _, review = self.reviewed(amount=120, say={"gross": "-120.00"})
        sheet = json.loads(self.sheet_path().read_text())
        self.assertEqual([f["value"] for f in sheet["figures"][:3]], ["-100.00", "-20.00", "-120.00"])
        self.assertTrue(review["content"].splitlines()[0].endswith("FAIL"), review["content"])
        self.assertIn("the draft's amount field says 120; its text says -120.00", review["content"])

    # ------------------------------------------------------------ the limit
    def test_an_amount_equal_to_the_cap_is_allowed_one_above_is_not_and_a_penny_cannot_be_named(self):
        draft, _, review = self.reviewed(amount=360)
        self.set_cap(360)
        code, text = self.prepare("ap-0001", draft, review)
        self.assertEqual(code, 0, text)
        self.assertIn("Amount: 360 GBP, cap 360 GBP, 0 GBP left up to the cap.", text.splitlines())
        self.set_cap(359)
        self.no_record(draft, review, "over the cap")
        error, answer = self.connector("operator", ("draft", {"system": "invoices", "title": "T", "content": "text", "amount": "360.01"}))[0]
        self.assertTrue(error, answer)  # no number with pence can be put in the field, so no limit applies to an invoice with pence

    # ------------------------------------------------------------ rounding, and the date that chooses the rate
    def test_tax_rounded_per_line_and_on_the_total_differ_by_a_penny_and_the_sheet_says_which(self):
        self.billing("b7", [{"id": "a", "sku": "gasket", "qty": "3", "price": "9.99", "currency": "GBP", "supplied": "2030-03-29", "invoiced": "2030-04-05"},
                            {"id": "b", "sku": "cable", "qty": "2", "price": "0.335", "currency": "GBP", "supplied": "2030-03-29", "invoiced": "2030-04-05"}])
        made = {}
        for rounding in ("per-line", "total"):
            code, out = self.figures("make", "--control", self.control, "--id", f"figures-{rounding}", "--item", fr.ITEM, "--spec", self.write_plan(plan(rounding=rounding)), "--now", READ_AT, "--capability", self.capability)
            self.assertEqual(code, 0, out)
            made[rounding] = {f["name"]: f for f in json.loads((self.control / "sources" / f"figures-{rounding}.json").read_text())["figures"]}
        self.assertEqual([made[r]["gross"]["value"] for r in ("per-line", "total")], ["36.76", "36.77"])  # net 30.64; tax 6.12 against 6.13
        self.assertIn("rounded per-line", made["per-line"]["tax"]["operation"])
        self.assertIn("rounded total", made["total"]["tax"]["operation"])

    def test_net_and_tax_as_shown_need_not_add_up_to_the_gross_as_shown(self):
        """A fault that remains: each figure is rounded from its own exact value. 1 x 0.335 is 0.335, the tax 0.067 and the gross 0.402."""
        self.billing("b8", [{"id": "c", "sku": "cable", "qty": "1", "price": "0.335", "currency": "GBP", "supplied": "2030-03-29", "invoiced": "2030-04-05"}])
        self.worker_sheet(plan())
        shown = {f["name"]: f["value"] for f in json.loads((self.control / "sources" / "figures-work-0001.json").read_text())["figures"]}
        self.assertEqual([shown[n] for n in ("net", "tax", "gross")], ["0.34", "0.07", "0.40"])  # a reader adds the first two up to 0.41

    def test_a_wrong_date_that_the_draft_and_the_plan_share_passes_even_a_reviewer_who_reads_it(self):
        """A fault that remains: the reviewer can compare the date on the sheet with the draft, and has no record of the business that says which date counts (here the supply date: gross 360.00)."""
        draft, _, review = self.reviewed(figs=plan(date_field="invoiced"), amount=375, plan_note="invoiced", tax_date="invoiced")
        self.assertTrue(review["content"].splitlines()[0].endswith("PASS"), review["content"])

    def test_a_reviewer_who_sees_the_gross_and_not_the_date_that_chose_the_rate_passes_a_wrong_date(self):
        """The business counts the supply date (2030-03-29, the old rate). The plan chose the invoice date (2030-04-05, the new rate). The draft copies the sheet."""
        wrong = plan(date_field="invoiced")
        careless, _, review = self.reviewed(figs=wrong, amount=375, plan_note="invoiced", tax_date="supplied", sees_tax_date=False)  # 3 x 100.00 at 25 percent is 75.00: gross 375.00
        self.assertTrue(review["content"].splitlines()[0].endswith("PASS"), review["content"])  # a number-for-number comparison cannot see it
        self.setUp()
        careful, _, review = self.reviewed(figs=wrong, amount=375, plan_note="invoiced", tax_date="supplied")
        self.assertTrue(review["content"].splitlines()[0].endswith("FAIL"), review["content"])
        self.assertIn("the sheet chose the rate by the date in invoiced; the draft says the date in supplied counts", review["content"])
        self.assertEqual(careless["content"], careful["content"])
