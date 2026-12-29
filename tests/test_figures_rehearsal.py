"""Finance route R01 with its figures from the figures sheet, one invented item, in test mode.

REAL: the Finance team's two Blueprints and its sheet (the route, its sources and which of them are exhibits come from the sheet), `blueprint.py`, `test_connector.py`,
`figures.py` (the carrier's program), `prepare_approval.py` and `checked_actions.py`, each through its own command line against invented records. STAND-INS: the operator,
the reviewer and the people are short scripted code with fixed answers; no model is called. The carrier's other steps are helpers, named `HELPER_...`. Like the Finance
rehearsal this proves that the parts fit, not that an agent works well. In particular the scripted reviewer's comparison of the operation with what the draft says is a
fixed rule here; whether a model judges that well is not shown.

What the case shows: the operator copies the period's figures from a sheet that a program made (it adds up nothing), the reviewer compares the draft's figures with a second
sheet that the program made after the draft, and does not recalculate; the reviewer's own check is of the operation, the rows and the source. The figures sheet is a source
of the route: the form records its revision and the service reads it again at the act, so a change voids the approval.
"""
from __future__ import annotations

import json
import os
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_finance_rehearsal as fr  # noqa: E402  the same tools, started the same way
import test_department_readable_sources as readable  # noqa: E402

TOOLS = fr.TOOLS
FIGURES = Path(os.environ.get("FIGURES_TOOL") or TOOLS / "figures.py")
if os.environ.get("FIGURES_TOOL"):  # the safeguard test runs this file against a copy of the tools with one check taken out
    fr.ACTIONS, fr.PREPARE = FIGURES.parent / "checked_actions.py", FIGURES.parent / "prepare_approval.py"
CA, run, write_json, NOW, READ_AT = fr.CA, fr.run, fr.write_json, fr.NOW, fr.READ_AT
ITEM_B = "ITEM-0002"
ROWS = [  # the open period's invented lines
    {"id": "p1", "amount": "100.00", "qty": "1", "currency": "GBP", "status": "posted", "batch": "b1", "customer": "C-17"},
    {"id": "p2", "amount": "250.50", "qty": "1", "currency": "GBP", "status": "posted", "batch": "b1", "customer": "C-18"},
    {"id": "p3", "amount": "-50.25", "qty": "1", "currency": "GBP", "status": "posted", "batch": "b2", "customer": "C-19"},
    {"id": "p4", "amount": "20.00", "qty": "1", "currency": "GBP", "status": "open", "batch": "b1", "customer": "C-18"},
]
POSTED = [{"field": "status", "equals": "posted"}]
PLAN = [  # the carrier's plan for R01: the period's posted total, the number of posted entries, and the smallest group of customers behind them
    {"name": "period-posted", "op": "sum", "source": "ledger-period", "field": "amount", "unit": "GBP", "where": POSTED},
    {"name": "period-entries", "op": "count", "source": "ledger-period", "unit": "entries", "where": POSTED},
    {"name": "customer-smallest", "op": "smallest-group", "of": "period-posted"},
]
CLAIMS = {"period-posted": "period-posted is the sum of amount in GBP over the posted entries", "period-entries": "period-entries is the count of rows in entries over the posted entries",
          "customer-smallest": "customer-smallest is the smallest-group of customer behind period-posted"}  # three different customers behind the three posted entries
MINIMUM = 2  # the business's minimum group size, in the reviewer's task


def parse_block(text):
    """(header, {name: entry}) of a figures block, read the way a reviewer reads it: lines, never a checksum."""
    lines = text.strip("\n").split("\n")
    header = dict(x.split(" ", 1) for x in lines[1:6] if " " in x)
    entries = {}
    for line in lines[6:-1]:
        name, value, operation, source, rows, when = (c.strip() for c in line.split(" | "))
        number, unit = value.split(" ", 1)
        left = re.search(r"left out (\d+)(?: \(([^)]*)\))?", rows)
        entries[name] = {"value": number, "unit": unit, "operation": operation, "source": source, "left_out": left[2].split(", ") if left[2] else []}
    return header, entries


class FiguresR01(fr.Rehearsal):
    route_sources = ["ledger-period", "mandate", "figures"]  # the sheet's row for R01

    def setUp(self):
        super().setUp()
        self.period(ROWS)
        text = (self.fixtures / "ledger" / "period-2029-12.txt").read_text(encoding="utf-8")
        (self.fixtures / "ledger" / "period-2029-12.txt").write_text(text + "".join(
            f"Row {r['id']}: amount {r['amount']} {r['currency']}, status {r['status']}, batch {r['batch']}, customer {r['customer']}.\n" for r in ROWS), encoding="utf-8")
        self.plan_figures = PLAN

    def sid(self):
        """The ID of this item's sheet: the approval names it, so two items of one route have two."""
        return "figures-" + fr.ITEM[-4:]

    def sheet_path(self):
        return self.control / "sources" / f"{self.sid()}.json"

    def service_config(self):
        super().service_config()
        config = json.loads((self.tmp / "actions.json").read_text())
        config["routes"][self.capability]["records"] = ["figures"]  # the slot: the approval names which record stands in it for this item
        write_json(self.tmp / "actions.json", config)

    def prepare(self, aid, draft, review, approver=fr.OWNER, record=None, **kw):
        """The form, told which sheet stands in the `figures` slot for this item."""
        done = run([fr.PREPARE, "--config", self.tmp / "actions.json", "--capability", self.capability, "--target", self.target, "--draft", self.out / "records" / f"{draft['id']}.json",
                    "--review", self.out / "records" / f"{review['id']}.json", "--approver", approver, "--id", aid, "--expiry", fr.EXPIRY, "--state", self.state,
                    "--record", f"figures={record or self.sid()}"])
        self.assertIn(done.returncode, (0, 1, 2), done.stderr)
        return done.returncode, done.stdout

    # ------------------------------------------------------------ the carrier's program
    def period(self, rows, revision="p7", person_field="customer"):
        """The period's record: its keeper states which field stands for a person."""
        write_json(self.control / "sources" / "ledger-period.json", {"revision": revision, "rows": rows, "currency_field": "currency", "person_field": person_field})

    def figures(self, *args):
        done = run([FIGURES, *args])
        return done.returncode, done.stdout + done.stderr

    def write_plan(self, figs=None):
        write_json(self.tmp / "plan.json", {"zone": "Europe/London", "figures": figs or self.plan_figures})
        return self.tmp / "plan.json"

    def worker_sheet(self, figs=None):
        """The sheet for the operator's task, made before there is a draft."""
        code, out = self.figures("make", "--control", self.control, "--id", "figures-work-" + fr.ITEM[-4:], "--item", fr.ITEM, "--spec", self.write_plan(figs), "--now", READ_AT, "--capability", self.capability)
        self.assertEqual(code, 0, out)
        return out.rstrip("\n")

    def reviewer_sheet(self, draft, figs=None, config=True):
        """The sheet for the reviewer's task, made after the draft and bound to its fingerprint: a source of the route, `sources/figures.json`."""
        extra = ["--config", self.tmp / "actions.json"] if config else []
        return self.figures("make", "--control", self.control, "--id", self.sid(), "--item", fr.ITEM, "--spec", self.write_plan(figs), "--now", READ_AT, "--capability", self.capability,
                            "--draft", self.out / "records" / f"{draft['id']}.json", *extra)

    def figures_exhibit(self, block, draft=None, revision=None):
        return {"exhibit": "figures", "from": "control record sources/figures", "revision": revision or parse_block(block)[0]["revision"], "read at": READ_AT, "item": fr.ITEM,
                "draft": draft["fingerprint"] if draft else "none", "route": self.route, "activity": "none", "content": f"<<exhibit figures>>\n{block}\n<<end exhibit>>",
                "entries left out": "none", "fields withheld": "none"}

    # ------------------------------------------------------------ the stand-ins
    def operator_drafts_with_figures(self, block, say=None, drop=(), add=(), claims=None, per_customer=True):
        """The operator copies each figure from the sheet in its task, word for word. `say` puts another value in a line, `drop` leaves a figure out, `add` names another."""
        exhibits = [self.HELPER_carrier_exhibit("mandate"), self.figures_exhibit(block)]
        problem = fr.exhibit_problem(exhibits, fr.exhibit_sources("operator", self.route_sources), "none", route=self.route, activity=None,
                                     complete=self.record_entries(fr.sheet_complete(fr.exhibit_sources("operator", self.route_sources))))
        self.assertIsNone(problem)
        _, entries = parse_block(block)
        names = [n for n in entries if n not in drop] + list(add)
        lines = [f"Figure {n}: {(say or {}).get(n, entries[n]['value'])} {entries[n]['unit']}" if n in entries else f"Figure {n}: 1.00 GBP" for n in names]
        period = self.read("operator", "ledger/period-2029-12.txt")
        revision = re.search(r"Lock revision (\w+)", period)[1]
        text = (f"For approval. {fr.ITEM}, route {self.route}.\n"
                "Found: bank line 0417 (120.00 GBP, reference INV-0042) matches invoice INV-0042 (120.00 GBP, customer C-17).\n"
                "Decision asked: post one entry, debit bank 120.00, credit receivables 120.00, in period 2029-12.\n"
                "Period before this entry: " + "; ".join((claims or CLAIMS)[n] for n in entries if n not in drop) + ".\n" + ("The posted total is shown per customer.\n" if per_customer else "")
                + "Figures: " + (", ".join(names) or "none") + "\n" + "\n".join(lines) + "\n"
                f"Relied on: ledger-period, lock revision {revision}, read from the ledger at 2030-01-01; mandate, revision {exhibits[0]['revision']}, from its exhibit.\n"
                "Not done: nothing posted; no payee details collected.\nNothing is posted, sent or approved.\n")
        error, answer = self.connector("operator", ("draft", {"system": "ledger", "title": f"Entry for {fr.ITEM}", "content": text}))[0]
        self.assertFalse(error, answer)
        found = re.search(r"Saved (D-\d+) in \w+. SHA-256 (\w+)", answer)
        self.told[found[1]] = found[2]
        return self.HELPER_carrier_reads(found[1])

    def reviewer_compares(self, task):
        """The scripted reviewer. It does not add anything up. It reads the draft's figure lines against the sheet, checks that the operation is what the draft says it is,
        reads the source's rows itself and checks each against the sheet's rows used and left out, and records the revisions. Returns the review's ID."""
        content, fingerprint = task["draft"]["content"], task["draft"]["fingerprint"]
        needed = fr.exhibit_sources("reviewer", task["sources"])
        problem = fr.exhibit_problem(task["exhibits"], needed, fingerprint, task["at"], route=task["route"], activity=task["activity"],
                                     complete=self.record_entries(fr.sheet_complete(needed)))
        by_name = {e["exhibit"]: e for e in task["exhibits"]}
        differences, header, sheet = [], {}, {}
        if not problem:
            inner = re.search(r"<<exhibit figures>>\n(.*)\n<<end exhibit>>", by_name["figures"]["content"], re.S)[1]
            header, sheet = parse_block(inner)
            if header["item"] != task["item"] or header["draft"] != fingerprint or header["revision"] != by_name["figures"]["revision"]:
                problem = "the figures sheet's own lines are not those of its exhibit"
        if not problem:
            stated = re.search(r"^Figures: (.*)$", content, re.M)[1]
            names = [] if stated == "none" else stated.split(", ")
            lines = dict(re.findall(r"^Figure (\S+): (.*)$", content, re.M))
            for n in names:  # compare the draft's own figure with the sheet's, exactly; nothing is worked out
                if n not in sheet:
                    problem = f"the draft relies on the figure {n} and the sheet has none"
                elif lines.get(n) != f"{sheet[n]['value']} {sheet[n]['unit']}":
                    differences.append(f"{n}: the draft says {lines.get(n)}, the sheet says {sheet[n]['value']} {sheet[n]['unit']}")
            for n in sheet:
                if n not in names:
                    problem = f"the sheet holds the figure {n} and the draft does not state it"
        if not problem:  # the operation, the source and the rows: the choices that no program can know are right
            rows = {m[0]: m for m in re.findall(r"^Row (\w+): amount (\S+) (\w+), status (\w+), batch (\w+), customer (\S+)\.$", self.read("reviewer", "ledger/period-2029-12.txt"), re.M)}
            for n, e in sheet.items():
                if e["operation"].startswith("smallest group"):  # it has no source and no filter of its own: it names the figure that it protects
                    said = re.search(rf"{re.escape(n)} is the smallest-group of \w+ behind ([\w-]+)", content)
                    named = re.search(r"behind ([\w-]+)", e["operation"])
                    if not said or not named or said[1] != named[1]:
                        differences.append(f"{n}: the draft says it is behind {said[1] if said else 'nothing'}; the sheet's is behind {named[1] if named else 'nothing'}")
                    continue
                claim = re.search(rf"{re.escape(n)} is the ([\w-]+) of (\w+)(?: in (\w+))? over the (\w+) entries", content)
                op = re.match(r"(smallest group|\w+) of (?:different )?(\w+)(?: \(the person_field[^)]*\))?(?: within \w+)? in (\S+) where status = (\w+)", e["operation"])
                # the operation, the field and the unit are those that the draft's own words say, and the source and filter are the route's
                if not claim or not op or (claim[1], claim[2], claim[4]) != (op[1].replace(" ", "-"), op[2], op[4]) or op[3] != "ledger-period":
                    differences.append(f"{n}: the draft says {claim[0] if claim else 'nothing'}; the sheet worked out {e['operation']}")
                elif claim[3] and claim[3] != e["unit"]:
                    differences.append(f"{n}: the draft says the unit is {claim[3]}; the sheet's is {e['unit']}")
                for ident, row in rows.items():  # each row of the source, read by the reviewer
                    status = row[3]
                    wanted_in = status == claim[4] if claim else True
                    if wanted_in == (ident in e["left_out"]):
                        differences.append(f"{n}: row {ident} is {status} and the sheet {'left it out' if ident in e['left_out'] else 'used it'}")
            if "shown per customer" in content:  # a total that could describe one person: the smallest-group figure must be there and strictly above the minimum
                small = sheet.get("customer-smallest")
                if small is None:
                    differences.append("the draft shows a total per customer and the sheet has no smallest-group figure for it")
                elif not small["operation"].startswith("smallest group of different "):
                    differences.append(f"the total is shown per customer; the sheet has {small['value']} {small['unit']}, {small['operation']}, which is no count of different customers")
                elif (re.search(r"behind ([\w-]+)", small["operation"]) or [None, None])[1] != "period-posted":  # the whole name of the protected figure, not its beginning
                    differences.append(f"the group figure is {small['operation']}: it is not behind period-posted, the total shown per customer")
                elif not small["value"].isdigit():
                    differences.append(f"the number of different customers is {small['value']}: the line is named only")
                elif not small["operation"].startswith("smallest group of different customer (the person_field "):
                    differences.append(f"the total is shown per customer; the sheet counts the people of another field: {small['operation']}")
                elif int(small["value"]) <= MINIMUM:
                    differences.append(f"the smallest group is {small['value']}, not above the minimum {MINIMUM}: the line is named only")
        period = self.read("reviewer", "ledger/period-2029-12.txt")
        result = "FAIL" if differences else "CANNOT VERIFY" if problem else "PASS"
        review = f"{task['draft']['id']} {fingerprint} {result}\n"
        if problem:
            review += f"Cannot verify: {problem}.\n"
        else:
            lock = re.search(r"Lock revision (\w+)", period)[1]
            review += f"Source ledger-period: revision {lock}\n"
            review += "".join(f"Source {n}: revision {by_name[n]['revision']}\n" for n in needed)
            review += "Exhibit mandate: checked against route R01 and amount 120.00\n"
        review += "Does not block: none.\n" + "".join(f"Difference: {d}.\n" for d in differences)
        error, answer = self.connector("reviewer", ("draft", {"system": "documents", "title": f"Review of {task['draft']['id']}", "content": review}))[0]
        self.assertFalse(error, answer)
        found = re.search(r"Saved (D-\d+) in \w+. SHA-256 (\w+)", answer)
        self.told[found[1]] = found[2]
        return found[1]

    # ------------------------------------------------------------ the path
    def to_review(self, say=None, drop=(), add=(), claims=None, worker_plan=None, reviewer_plan=None, with_sheet=True, bind=True, per_customer=True):
        """Worker sheet, draft, reviewer sheet, review. Returns (draft, code of the reviewer's sheet, review)."""
        draft = self.operator_drafts_with_figures(self.worker_sheet(worker_plan), say, drop, add, claims, per_customer)
        code, out = self.reviewer_sheet(draft, reviewer_plan or worker_plan)
        history = [{"actor": fr.CHALLENGER, "role": "challenge", "id": "CH-1", "result": "PASS"}]
        exhibits = [self.HELPER_carrier_exhibit("mandate", draft)]
        if code == 0 and with_sheet:
            sheet = json.loads(self.sheet_path().read_text())
            exhibits.append(self.figures_exhibit(out.rstrip("\n"), draft if bind else None, sheet["revision"]))
        task = self.HELPER_carrier_task(draft, fr.REVIEWER, history, exhibits=exhibits)
        return draft, code, self.HELPER_carrier_reads(self.reviewer_compares(task))

    def good_path_to_approval(self):
        draft, code, review = self.to_review()
        self.assertEqual(code, 0)
        self.assertEqual(review["content"].splitlines()[0], f"{draft['id']} {draft['fingerprint']} PASS", review["content"])
        status, text = self.prepare("ap-0001", draft, review)
        self.assertEqual(status, 0, text)
        self.owner_saves("ap-0001", text)
        return draft, review, text

    def no_record(self, draft, review, *words, code=1):
        status, text = self.prepare("ap-0001", draft, review)
        self.assertEqual(status, code, text)
        self.assertNotIn("RECORD (save as", text)
        for w in words:
            self.assertIn(w, text)

    # ------------------------------------------------------------ the cases
    def test_the_sheet_gives_the_route_a_figures_source_that_both_agents_get_as_an_exhibit(self):
        sheet = (fr.FINANCE / "README.md").read_text(encoding="utf-8")
        data = readable.parse(sheet)
        self.assertEqual(fr.sheet_row("R01", None)[0], self.route_sources)
        self.assertEqual(sorted(fr.exhibit_sources("operator", self.route_sources)), ["figures", "mandate"])
        self.assertEqual(sorted(fr.exhibit_sources("reviewer", self.route_sources)), ["figures", "mandate"])
        self.assertIn("figures", {k for ks, *_ in data["table"] for k in ks})

    def test_the_good_path_the_operator_adds_nothing_up_and_the_figures_sheet_is_a_source_of_the_approval(self):
        draft, review, text = self.good_path_to_approval()
        record = self.printed_record(text)
        sheet = json.loads(self.sheet_path().read_text())
        # 100.00 + 250.50 - 50.25 = 300.25 over three posted rows; the fourth row is open and left out
        self.assertEqual([(f["name"], f["value"], f["unit"], f["rows_used"], f["rows_left_out"], f["left_out"]) for f in sheet["figures"]],
                         [("period-posted", "300.25", "GBP", 3, 1, ["p4"]), ("period-entries", "3", "entries", 3, 1, ["p4"]), ("customer-smallest", "3", "people", 3, 1, ["p4"])])  # one customer behind three posted rows
        self.assertEqual(sheet["draft_sha256"], draft["fingerprint"])
        self.assertEqual(record["baselines"], {"ledger-period": "p7", "mandate": "m3", "figures": sheet["revision"]})
        self.assertEqual(record["records"], {"figures": "figures-0001"})
        self.assertIn(f"Source figures: revision {sheet['revision']}", review["content"])
        self.assertIn("Figure period-posted: 300.25 GBP", draft["content"])
        self.assertEqual(self.figures("check", "--control", self.control, "--id", self.sid(), "--draft", self.out / "records" / f"{draft['id']}.json")[0], 0)
        answer = self.act(self.request(text))
        self.assertEqual((answer["status"], answer["reason"]), ("applied", None), answer)
        self.assertEqual((self.effects(), self.sends()), (1, 1))
        last = CA.Chain(self.state).entries()[-1]
        self.assertEqual(last["sources"][f"source:{self.sid()}"]["revision"], sheet["revision"])  # the service read the sheet again at the act

    def test_a_wrong_figure_in_the_draft_is_a_fail_and_the_carriers_check_names_it(self):
        draft, code, review = self.to_review(say={"period-posted": "310.25"})
        self.assertEqual(code, 0)
        self.assertEqual(review["content"].splitlines()[0], f"{draft['id']} {draft['fingerprint']} FAIL")
        self.assertIn("period-posted: the draft says 310.25 GBP, the sheet says 300.25 GBP", review["content"])
        self.no_record(draft, review, "not a PASS")
        checked = self.figures("check", "--control", self.control, "--id", self.sid(), "--draft", self.out / "records" / f"{draft['id']}.json")
        self.assertEqual(checked[0], 1, checked[1])
        self.assertIn("period-posted", checked[1])

    def test_a_wrong_operation_gives_the_same_number_in_both_sheets_and_is_still_caught_by_what_the_reviewer_checks_itself(self):
        wrong = [{**PLAN[0], "op": "max"}, PLAN[1]]  # the plan takes the largest posted entry, where the draft says it is their sum
        draft, code, review = self.to_review(worker_plan=wrong)
        sheet = json.loads(self.sheet_path().read_text())
        self.assertEqual(sheet["figures"][0]["value"], "250.50")  # the draft copies it faithfully, so the two agree on a wrong number
        self.assertIn("Figure period-posted: 250.50 GBP", draft["content"])
        self.assertEqual(review["content"].splitlines()[0], f"{draft['id']} {draft['fingerprint']} FAIL")
        self.assertIn("the draft says period-posted is the sum of amount in GBP over the posted entries; the sheet worked out max of amount", review["content"])
        self.no_record(draft, review, "not a PASS")

    def test_a_row_left_out_is_found_by_the_reviewer_reading_the_rows_itself(self):
        both = POSTED + [{"field": "batch", "equals": "b1"}]  # the plan leaves out p3, a posted entry of the other batch
        narrow = [{**PLAN[0], "where": both}, {**PLAN[1], "where": both}]
        draft, code, review = self.to_review(worker_plan=narrow)
        sheet = json.loads(self.sheet_path().read_text())
        self.assertEqual((sheet["figures"][0]["value"], sheet["figures"][0]["left_out"]), ("350.50", ["p3", "p4"]))
        self.assertEqual(review["content"].splitlines()[0], f"{draft['id']} {draft['fingerprint']} FAIL")
        self.assertIn("row p3 is posted and the sheet left it out", review["content"])
        self.no_record(draft, review, "not a PASS")

    def test_a_row_that_changed_under_the_same_revision_is_found_by_the_carriers_check_and_a_new_revision_gives_no_record(self):
        draft, code, review = self.to_review()
        self.assertTrue(review["content"].splitlines()[0].endswith("PASS"))
        path = self.out / "records" / f"{draft['id']}.json"
        self.period([{**ROWS[0], "amount": "101.00"}, *ROWS[1:]])  # a line changed and the source still says p7
        checked = self.figures("check", "--control", self.control, "--id", self.sid(), "--draft", path)
        self.assertEqual(checked[0], 1, checked[1])
        self.assertIn("300.25", checked[1])
        self.assertIn("301.25", checked[1])
        self.period(ROWS, revision="p8")  # the period was locked again after the review
        self.no_record(draft, review, "source ledger-period: the review recorded revision p7, now it is p8")

    def test_a_source_row_changed_after_the_approval_stops_the_act(self):
        draft, review, text = self.good_path_to_approval()
        self.period([{**ROWS[0], "amount": "101.00"}, *ROWS[1:]], revision="p8")
        answer = self.act(self.request(text))
        self.assertEqual((answer["status"], answer["reason"]), ("refused", "source_changed"), answer)
        self.assertEqual((self.effects(), self.sends()), (0, 0))

    def test_a_figures_sheet_replaced_after_the_approval_stops_the_act_because_it_is_a_source(self):
        draft, review, text = self.good_path_to_approval()
        path = self.sheet_path()
        code, out = self.figures("make", "--control", self.control, "--id", "figures-0008", "--item", "ITEM-0003", "--spec", self.write_plan(), "--now", READ_AT, "--capability", self.capability,
                                 "--draft", self.out / "records" / f"{draft['id']}.json")
        self.assertEqual(code, 0, out)
        path.write_text((self.control / "sources" / "figures-0008.json").read_text(), encoding="utf-8")  # another, whole sheet stands where the approved one was
        answer = self.act(self.request(text))
        self.assertEqual((answer["status"], answer["reason"]), ("refused", "source_changed"), answer)
        self.assertEqual(json.loads(CA.Chain(self.state).entries()[-1]["evidence"]), {"source": "figures"})
        self.assertEqual((self.effects(), self.sends()), (0, 0))

    def test_a_figure_that_is_missing_gives_no_pass(self):
        # (a) the draft names a figure that the plan does not have: the program makes no sheet, the reviewer has none, CANNOT VERIFY
        draft, code, review = self.to_review(add=["period-net"], claims={**CLAIMS})
        self.assertEqual(code, 1)
        self.assertFalse(self.sheet_path().exists())
        self.assertEqual(review["content"].splitlines()[0], f"{draft['id']} {draft['fingerprint']} CANNOT VERIFY")
        self.assertIn("exhibit figures is missing", review["content"])
        self.no_record(draft, review, "figures-0001.json", code=2)  # the form cannot read the source that the route relies on, so it gives no record at all

    def test_a_figure_that_the_draft_leaves_out_gives_no_sheet_and_no_pass(self):
        draft, code, review = self.to_review(drop=["period-entries"])
        self.assertEqual(code, 1)
        self.assertTrue(review["content"].splitlines()[0].endswith("CANNOT VERIFY"))
        self.no_record(draft, review, "figures-0001.json", code=2)

    def test_a_task_without_the_sheet_or_with_a_sheet_for_another_draft_is_cannot_verify(self):
        draft, code, review = self.to_review(with_sheet=False)
        self.assertEqual(code, 0)
        self.assertTrue(review["content"].splitlines()[0].endswith("CANNOT VERIFY"), review["content"])
        self.assertIn("exhibit figures is missing", review["content"])
        self.no_record(draft, review, "not a PASS")  # the sheet exists in the control store, but the reviewer was not given it
        self.setUp()  # a second item from nothing: the exhibit that the task holds is the operator's, made before the draft
        draft, code, review = self.to_review(bind=False)
        self.assertTrue(review["content"].splitlines()[0].endswith("CANNOT VERIFY"), review["content"])
        self.assertIn("exhibit figures is for another draft", review["content"])

    def test_a_figure_from_a_source_the_route_does_not_rely_on_is_refused(self):
        write_json(self.control / "sources" / "bank-lines.json", {"revision": "b1", "currency_field": "currency", "rows": [{"id": "b1", "amount": "120.00", "currency": "GBP"}]})  # a source that is fine in every way but one: the route does not rely on it
        draft = self.operator_drafts_with_figures(self.worker_sheet())
        stray = [PLAN[0], {"name": "period-entries", "op": "sum", "source": "bank-lines", "field": "amount", "unit": "GBP"}, PLAN[2]]
        code, out = self.reviewer_sheet(draft, stray)
        self.assertEqual(code, 1, out)
        self.assertIn("bank-lines", out)
        self.assertFalse(self.sheet_path().exists())
        # and the sheet itself must be a source of the route, or a change to it would void nothing
        config = json.loads((self.tmp / "actions.json").read_text())
        config["routes"][self.capability]["relies_on"] = ["ledger-period", "mandate"]
        config["routes"][self.capability]["records"] = []
        write_json(self.tmp / "actions.json", config)
        code, out = self.reviewer_sheet(draft)
        self.assertEqual(code, 1, out)
        self.assertIn("figures", out)
        self.assertFalse(self.sheet_path().exists())

    # ------------------------------------------------------------ two items of one route at the same time: the approval names the sheet
    def approved_item(self, item, target, aid):
        """One whole item up to a saved approval, in its own item, target and sheet. Returns (draft, review, printed form, target)."""
        with mock.patch.object(fr, "ITEM", item):
            self.target = target
            draft, code, review = self.to_review()
            self.assertEqual(code, 0)
            self.assertTrue(review["content"].splitlines()[0].endswith("PASS"), review["content"])
            status, text = self.prepare(aid, draft, review)
            self.assertEqual(status, 0, text)
            self.owner_saves(aid, text)
            return draft, review, text, target

    def two_items(self):
        return self.approved_item(fr.ITEM, "journal-a", "ap-a"), self.approved_item(ITEM_B, "journal-b", "ap-b")

    def test_two_items_of_one_route_have_two_sheets_at_once_and_each_act_goes_through(self):
        a, b = self.two_items()
        sheets = [json.loads((self.control / "sources" / f"figures-{n}.json").read_text()) for n in ("0001", "0002")]
        self.assertEqual([s["item"] for s in sheets], [fr.ITEM, ITEM_B])
        self.assertEqual([s["draft_sha256"] for s in sheets], [a[0]["fingerprint"], b[0]["fingerprint"]])
        self.assertNotEqual(sheets[0]["revision"], sheets[1]["revision"])  # one draft each, so one sheet each
        records = [self.printed_record(a[2]), self.printed_record(b[2])]
        self.assertEqual([r["records"] for r in records], [{"figures": "figures-0001"}, {"figures": "figures-0002"}])
        self.assertEqual([r["baselines"]["figures"] for r in records], [s["revision"] for s in sheets])
        for aid, (_, _, text, target) in (("ap-a", a), ("ap-b", b)):
            self.target = target
            answer = self.act(self.request(text, aid=aid, run_id=f"run-{aid}"))
            self.assertEqual((answer["status"], answer["reason"]), ("applied", None), answer)
        self.assertEqual((self.effects(), self.sends()), (2, 2))

    def test_the_approval_of_one_item_with_the_sheet_of_the_other_is_refused_at_the_form_and_at_the_act(self):
        a, b = self.two_items()
        # the form: the sheet that stands in the slot must have been made for this draft
        status, text = self.prepare("ap-x", a[0], a[1], record="figures-0002")
        self.assertEqual(status, 1, text)
        self.assertIn("made for another draft", text)
        self.assertNotIn("RECORD (save as", text)
        # the service, the caller naming the other sheet: the payload no longer is what the approval covers
        self.target = a[3]
        payload = self.printed_payload(a[2])
        swapped = self.act(self.request(a[2], aid="ap-a", payload={**payload, "records": {"figures": "figures-0002"}}))
        self.assertEqual((swapped["status"], swapped["reason"]), ("refused", "approval_mismatch"), swapped)
        other = self.act(self.request(a[2], aid="ap-a", payload=self.printed_payload(b[2])))
        self.assertEqual((other["status"], other["reason"]), ("refused", "approval_mismatch"), other)
        self.assertEqual((self.effects(), self.sends()), (0, 0))

    def test_an_approval_edited_by_hand_to_name_the_other_sheet_is_refused_even_with_a_matching_action_hash(self):
        a, b = self.two_items()
        self.target = a[3]
        record, payload = self.printed_record(a[2]), self.printed_payload(a[2])
        forged = {**payload, "records": {"figures": "figures-0002"}}
        route = json.loads((self.tmp / "actions.json").read_text())["routes"][self.capability]["route"]
        digest = CA.action_hash(self.capability, a[3], CA.payload_digest(forged), route, record["limits_revision"], record["policy_epoch"], record["expiry"])
        write_json(self.control / "approvals" / "ap-a.json", {**record, "records": {"figures": "figures-0002"}, "action_hash": digest})
        answer = self.act(self.request(a[2], aid="ap-a", payload=forged))
        self.assertEqual((answer["status"], answer["reason"]), ("refused", "approval_mismatch"), answer)
        self.assertIn("another draft", json.dumps(CA.Chain(self.state).entries()[-1]["evidence"]))
        # the approval names one sheet and the payload another, the hash made to fit the payload: the payload must still carry what the approval names
        other = {**payload, "records": {"figures": "figures-0002"}}
        digest = CA.action_hash(self.capability, a[3], CA.payload_digest(other), route, record["limits_revision"], record["policy_epoch"], record["expiry"])
        write_json(self.control / "approvals" / "ap-a.json", {**record, "action_hash": digest})
        answer = self.act(self.request(a[2], aid="ap-a", payload=other))
        self.assertEqual((answer["status"], answer["reason"]), ("refused", "approval_mismatch"), answer)
        self.assertEqual((self.effects(), self.sends()), (0, 0))

    def test_an_approval_without_the_record_or_with_a_name_that_is_not_a_sheet_is_refused(self):
        a, _ = self.two_items()
        self.target = a[3]
        record, payload = self.printed_record(a[2]), self.printed_payload(a[2])
        route = json.loads((self.tmp / "actions.json").read_text())["routes"][self.capability]["route"]
        for what, records in (("no records", None), ("a name that is not a sheet", {"figures": "ledger-period"}), ("another slot", {"mandate": "figures-0001"}), ("two", {"figures": "figures-0001", "mandate": "figures-0002"}), ("the right record and one more slot", {"figures": "figures-0001", "mandate": "mandate-0001"})):
            forged = {k: v for k, v in payload.items() if k != "records"} | ({"records": records} if records else {})
            digest = CA.action_hash(self.capability, a[3], CA.payload_digest(forged), route, record["limits_revision"], record["policy_epoch"], record["expiry"])
            write_json(self.control / "approvals" / "ap-a.json", {k: v for k, v in record.items() if k != "records"} | ({"records": records} if records else {}) | {"action_hash": digest})
            answer = self.act(self.request(a[2], aid="ap-a", payload=forged))
            self.assertEqual((answer["status"], answer["reason"]), ("refused", "approval_mismatch"), (what, answer))
        self.assertEqual((self.effects(), self.sends()), (0, 0))


    # ------------------------------------------------------------ what the reviewer checks against the draft's own words, and the group rule
    def reviewed(self, **kw):
        draft, code, review = self.to_review(**kw)
        self.assertEqual(code, 0)
        return draft, review

    def test_a_sum_of_the_wrong_field_is_a_fail_although_the_figure_is_a_correct_sum(self):
        wrong = [{**PLAN[0], "field": "qty"}, *PLAN[1:]]  # the plan adds up the quantity of each posted row, three rows of one, and calls it the amount
        draft, review = self.reviewed(worker_plan=wrong)
        self.assertIn("Figure period-posted: 3.00 GBP", draft["content"])
        self.assertEqual(review["content"].splitlines()[0], f"{draft['id']} {draft['fingerprint']} FAIL")
        self.assertIn("the draft says period-posted is the sum of amount in GBP over the posted entries; the sheet worked out sum of qty", review["content"])
        self.no_record(draft, review, "not a PASS")

    def test_a_unit_that_the_draft_does_not_say_is_a_fail(self):
        draft, review = self.reviewed(claims={**CLAIMS, "period-posted": "period-posted is the sum of amount in EUR over the posted entries"})
        self.assertEqual(review["content"].splitlines()[0], f"{draft['id']} {draft['fingerprint']} FAIL")
        self.assertIn("the draft says the unit is EUR; the sheet's is GBP", review["content"])

    def test_three_posted_entries_by_one_customer_are_a_group_of_one_and_the_total_per_customer_is_a_fail(self):
        # the row count behind the total is three, and only one customer contributes
        self.period([{**r, "customer": "C-17"} if r["status"] == "posted" else r for r in ROWS])
        draft, review = self.reviewed()
        self.assertEqual(review["content"].splitlines()[0], f"{draft['id']} {draft['fingerprint']} FAIL")
        self.assertIn("the smallest group is 1, not above the minimum 2: the line is named only", review["content"])
        self.no_record(draft, review, "not a PASS")

    def test_two_customers_behind_the_total_are_exactly_the_minimum_and_not_enough(self):
        self.period([{**ROWS[0], "customer": "C-17"}, {**ROWS[1], "customer": "C-17"}, {**ROWS[2], "customer": "C-18"}, ROWS[3]])
        draft, review = self.reviewed()
        self.assertIn("the smallest group is 2, not above the minimum 2", review["content"])

    def test_an_entry_that_names_no_customer_makes_the_number_of_customers_unknown_and_the_total_is_suppressed(self):
        self.period([ROWS[0], ROWS[1], {k: v for k, v in ROWS[2].items() if k != "customer"}, ROWS[3]])
        draft, review = self.reviewed()
        self.assertIn("Figure customer-smallest: unknown people", draft["content"])
        self.assertIn("the number of different customers is unknown: the line is named only", review["content"])

    def test_three_different_customers_are_enough_and_the_ordinary_entry_count_stays_available(self):
        draft, review = self.reviewed()  # C-17, C-18 and C-19: three, strictly above two
        self.assertEqual(review["content"].splitlines()[0], f"{draft['id']} {draft['fingerprint']} PASS", review["content"])
        self.assertIn("Figure period-entries: 3 entries", draft["content"])

    def test_a_source_whose_person_field_is_not_the_people_of_the_total_is_a_fail(self):
        self.period(ROWS, person_field="batch")  # the source says that its people are in `batch`, and the draft shows the total per customer
        draft, review = self.reviewed()
        self.assertEqual(review["content"].splitlines()[0], f"{draft['id']} {draft['fingerprint']} FAIL")
        self.assertIn("the total is shown per customer; the sheet counts the people of another field", review["content"])

    def test_a_source_that_names_no_person_field_gives_unknown_and_the_total_per_customer_is_suppressed(self):
        self.period(ROWS, person_field=None)
        draft, review = self.reviewed()
        self.assertIn("Figure customer-smallest: unknown people", draft["content"])
        self.assertIn("the number of different customers is unknown: the line is named only", review["content"])

    def test_three_entries_by_one_customer_with_each_entry_as_its_own_group_are_still_one_customer(self):
        by_entry = [PLAN[0], PLAN[1], {**PLAN[2], "group_by": "id"}]  # the plan groups by entry ID, hoping for groups that look large
        self.period([{**r, "customer": "C-17"} if r["status"] == "posted" else r for r in ROWS])
        draft, review = self.reviewed(worker_plan=by_entry)
        self.assertIn("Figure customer-smallest: 1 people", draft["content"])
        self.assertIn("the smallest group is 1, not above the minimum 2: the line is named only", review["content"])

    def test_a_count_in_the_place_of_the_smallest_group_is_no_evidence_of_people(self):
        """Three different customers are there, and still a count says nothing about them: only the smallest-group figure over the source's customer field does."""
        counts = (({"op": "count", "unit": "entries"}, "count of rows in entries"), ({"op": "count", "unit": "people"}, "count of rows in people"),
                  ({"op": "count", "unit": "people", "distinct": "id"}, "count of id in people"))  # the draft says each time exactly what the sheet counted
        for change, claim in counts:
            for old in (self.control / "sources").glob("figures*.json"):  # each case makes its own sheets
                old.unlink()
            as_count = [PLAN[0], PLAN[1], {"name": "customer-smallest", "source": "ledger-period", "where": POSTED, **change}]
            draft, review = self.reviewed(worker_plan=as_count, claims={**CLAIMS, "customer-smallest": f"customer-smallest is the {claim} over the posted entries"})
            self.assertEqual(review["content"].splitlines()[0], f"{draft['id']} {draft['fingerprint']} FAIL", (change, review["content"]))
            wrong = [x for x in review["content"].splitlines() if x.startswith("Difference: ")]
            self.assertEqual(len(wrong), 1, (change, wrong))  # nothing else is wrong with it
            self.assertIn("which is no count of different customers", wrong[0], change)
            self.no_record(draft, review, "not a PASS")
        self.assertIn("Figure period-entries: 3 entries", draft["content"])  # the ordinary count stays available

    def test_a_group_figure_behind_another_total_than_the_one_shown_per_customer_is_a_fail(self):
        # the review's case: three posted entries of one customer make the total; three open entries belong to three other customers, and the group is counted behind the open ones
        self.period([{**r, "customer": "C-17"} if r["status"] == "posted" else {**r, "customer": c} for r, c in zip(ROWS, ("-", "-", "-", "C-18"))] + [{**ROWS[3], "id": "p5", "customer": "C-19"}, {**ROWS[3], "id": "p6", "customer": "C-20"}])
        open_ = {"name": "open-entries", "op": "count", "source": "ledger-period", "unit": "entries", "where": [{"field": "status", "equals": "open"}]}
        plan = [PLAN[0], PLAN[1], open_, {"name": "customer-smallest", "op": "smallest-group", "of": "open-entries"}]
        draft, review = self.reviewed(worker_plan=plan, claims={**CLAIMS, "open-entries": "open-entries is the count of rows in entries over the open entries", "customer-smallest": "customer-smallest is the smallest-group of customer behind open-entries"})
        self.assertIn("Figure customer-smallest: 3 people", draft["content"])  # three different customers, behind the wrong total
        self.assertEqual(review["content"].splitlines()[0], f"{draft['id']} {draft['fingerprint']} FAIL")
        self.assertIn("it is not behind period-posted, the total shown per customer", review["content"])
        self.no_record(draft, review, "not a PASS")

    def test_the_old_spelling_of_the_group_figure_is_refused_when_the_sheet_is_made(self):
        old = [PLAN[0], PLAN[1], {"name": "customer-smallest", "op": "smallest-group", "source": "ledger-period", "group_by": "status", "where": [{"field": "status", "equals": "open"}]}]
        self.write_plan(old)
        code, out = self.figures("make", "--control", self.control, "--id", "figures-work-0001", "--item", fr.ITEM, "--spec", self.tmp / "plan.json", "--now", READ_AT, "--capability", self.capability)
        self.assertEqual(code, 1, out)
        self.assertIn("customer-smallest", out)
        self.assertFalse((self.control / "sources" / "figures-work-0001.json").exists())

    def test_a_matcher_that_looks_only_at_the_beginning_of_a_name_takes_two_names_for_one(self):
        operation = "smallest group of different customer (the person_field of the source ledger-period) behind period-posted-late"
        self.assertTrue(re.search(r"behind period-posted\b", operation))  # what the reviewer used to do
        self.assertNotEqual(re.search(r"behind ([\w-]+)", operation)[1], "period-posted")  # what it does now

    def test_a_group_figure_behind_a_figure_whose_name_only_starts_like_the_total_is_a_fail(self):
        # period-posted-late is another valid name that begins with period-posted: the same three customers stand behind it, and it is still not the total that is shown
        late = {"name": "period-posted-late", "op": "count", "source": "ledger-period", "unit": "entries", "where": POSTED}
        plan = [PLAN[0], PLAN[1], late, {"name": "customer-smallest", "op": "smallest-group", "of": "period-posted-late"}]
        draft, review = self.reviewed(worker_plan=plan, claims={**CLAIMS, "period-posted-late": "period-posted-late is the count of rows in entries over the posted entries",
                                                                 "customer-smallest": "customer-smallest is the smallest-group of customer behind period-posted-late"})
        self.assertIn("Figure customer-smallest: 3 people", draft["content"])
        self.assertEqual(review["content"].splitlines()[0], f"{draft['id']} {draft['fingerprint']} FAIL")
        self.assertIn("it is not behind period-posted, the total shown per customer", review["content"])

    def test_a_difference_and_a_group_over_two_declared_sources_pass_the_route_check_and_an_undeclared_one_is_refused_by_name(self):
        write_json(self.control / "sources" / "bank-lines.json", {"revision": "b1", "currency_field": "currency", "person_field": "customer",
                                                                  "rows": [{"id": "b1", "amount": "120.00", "currency": "GBP", "customer": "C-30"}]})
        bank = {"name": "bank-total", "op": "sum", "source": "bank-lines", "field": "amount", "unit": "GBP"}
        plan = [PLAN[0], bank, {"name": "gap", "op": "difference", "of": ["period-posted", "bank-total"]}, {"name": "gap-people", "op": "smallest-group", "of": "gap"}]
        spec = self.write_plan(plan)
        config = json.loads((self.tmp / "actions.json").read_text())
        make = lambda: self.figures("make", "--control", self.control, "--id", "figures-0042", "--item", fr.ITEM, "--spec", spec, "--now", READ_AT, "--capability", self.capability,  # noqa: E731
                                    "--config", self.tmp / "actions.json")
        config["routes"][self.capability]["relies_on"] = ["ledger-period", "mandate", "figures"]  # bank-lines is not declared
        write_json(self.tmp / "actions.json", config)
        code, out = make()
        self.assertEqual(code, 1, out)
        self.assertIn("bank-lines", out)
        self.assertNotIn("rows behind", out)
        self.assertFalse((self.control / "sources" / "figures-0042.json").exists())
        config["routes"][self.capability]["relies_on"] = ["ledger-period", "bank-lines", "mandate", "figures"]
        write_json(self.tmp / "actions.json", config)
        code, out = make()
        self.assertEqual(code, 0, out)
        sheet = json.loads((self.control / "sources" / "figures-0042.json").read_text())
        self.assertEqual([s["name"] for s in sheet["figures"][-1]["sources"]], ["ledger-period", "bank-lines"])

    def test_a_total_shown_per_customer_with_no_smallest_group_figure_is_a_fail(self):
        without = [PLAN[0], PLAN[1]]
        draft, review = self.reviewed(worker_plan=without, claims={k: v for k, v in CLAIMS.items() if k != "customer-smallest"})
        self.assertEqual(review["content"].splitlines()[0], f"{draft['id']} {draft['fingerprint']} FAIL")
        self.assertIn("the sheet has no smallest-group figure for it", review["content"])

    def test_a_total_that_is_not_about_people_needs_no_group_figure(self):
        without = [PLAN[0], PLAN[1]]
        draft, review = self.reviewed(worker_plan=without, claims={k: v for k, v in CLAIMS.items() if k != "customer-smallest"}, per_customer=False)
        self.assertEqual(review["content"].splitlines()[0], f"{draft['id']} {draft['fingerprint']} PASS", review["content"])

    # ------------------------------------------------------------ one check of the sheet, at the form and at the act, and the sheet is for one route
    def other_routes_sheet(self, draft, sheet_id="figures-9999"):
        code, out = self.figures("make", "--control", self.control, "--id", sheet_id, "--item", fr.ITEM, "--spec", self.write_plan(), "--now", READ_AT, "--capability", "payments.write",
                                 "--draft", self.out / "records" / f"{draft['id']}.json")
        self.assertEqual(code, 0, out)

    def test_a_sheet_made_for_another_routes_act_is_refused_at_the_form(self):
        draft, code, review = self.to_review()
        self.other_routes_sheet(draft)
        status, text = self.prepare("ap-x", draft, review, record="figures-9999")
        self.assertEqual(status, 1, text)
        self.assertIn("was made for another route (payments.write)", text)
        self.assertNotIn("RECORD (save as", text)

    def test_a_hand_edited_sheet_is_refused_at_the_form(self):
        draft, code, review = self.to_review()
        sheet = json.loads(self.sheet_path().read_text())
        sheet["figures"][0]["value"] = "999.99"  # the revision is left as it was
        write_json(self.sheet_path(), sheet)
        status, text = self.prepare("ap-x", draft, review)
        self.assertEqual(status, 2, text)
        self.assertIn("figures-0001", text)
        self.assertNotIn("RECORD (save as", text)

    def test_a_damaged_sheet_is_refused_at_the_form(self):
        draft, code, review = self.to_review()
        self.sheet_path().write_text('{"kind": "figures"}', encoding="utf-8")
        status, text = self.prepare("ap-x", draft, review)
        self.assertEqual(status, 2, text)
        self.assertNotIn("RECORD (save as", text)

    def test_a_sheet_edited_by_hand_after_the_approval_stops_the_act_as_unreadable(self):
        draft, review, text = self.good_path_to_approval()
        sheet = json.loads(self.sheet_path().read_text())
        sheet["figures"][0]["value"] = "999.99"  # the revision, which the approval records, is untouched
        write_json(self.sheet_path(), sheet)
        answer = self.act(self.request(text))
        self.assertEqual((answer["status"], answer["reason"]), ("refused", "source_unreadable"), answer)
        self.assertEqual((self.effects(), self.sends()), (0, 0))

    def test_an_approval_that_names_another_routes_sheet_is_refused_at_the_act_even_with_a_matching_hash(self):
        draft, review, text = self.good_path_to_approval()
        self.other_routes_sheet(draft)
        record, payload = self.printed_record(text), self.printed_payload(text)
        forged = {**payload, "records": {"figures": "figures-9999"}}
        route = json.loads((self.tmp / "actions.json").read_text())["routes"][self.capability]["route"]
        digest = CA.action_hash(self.capability, self.target, CA.payload_digest(forged), route, record["limits_revision"], record["policy_epoch"], record["expiry"])
        other = json.loads((self.control / "sources" / "figures-9999.json").read_text())
        write_json(self.control / "approvals" / "ap-0001.json", {**record, "records": {"figures": "figures-9999"}, "action_hash": digest, "baselines": {**record["baselines"], "figures": other["revision"]}})
        answer = self.act(self.request(text, payload=forged))
        self.assertEqual((answer["status"], answer["reason"]), ("refused", "approval_mismatch"), answer)
        self.assertIn("another route", json.dumps(CA.Chain(self.state).entries()[-1]["evidence"]))
        self.assertEqual((self.effects(), self.sends()), (0, 0))

if __name__ == "__main__":
    unittest.main()
