"""The carrier's program for figures: sums, counts, dates, ages, scores and colours that a decision depends on are worked out by a program from saved records.

Every expected value below was worked out outside the program (by hand, with the rule written next to it), never by running the program or by repeating its arithmetic.
The tool under test is `blueprint-contract/tools/figures.py`; the environment variable FIGURES_TOOL names another copy of it, which is how the safeguard test shows that
removing a check fails a named test here.
"""
from __future__ import annotations

import datetime
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from fractions import Fraction
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
TOOL = Path(os.environ.get("FIGURES_TOOL") or ROOT / "blueprint-contract" / "tools" / "figures.py")
NOW = "2030-01-01T09:00:00Z"
LEDGER = [
    {"id": "l1", "amount": "100.00", "currency": "GBP", "status": "posted", "batch": "b1"},
    {"id": "l2", "amount": "-30.50", "currency": "GBP", "status": "posted", "batch": "b1"},
    {"id": "l3", "amount": "0.25", "currency": "GBP", "status": "open", "batch": "b2"},
]


def run(*args, cwd=None):
    done = subprocess.run([sys.executable, "-I", "-B", str(TOOL), *map(str, args)], capture_output=True, text=True, timeout=120, cwd=cwd)
    return done.returncode, done.stdout + done.stderr


def utc(text):
    """The same instant as text of the one form that the sheet's time takes: a local time is read in London."""
    when = datetime.datetime.fromisoformat(text.replace("Z", "+00:00").replace(" ", "T"))
    return when.replace(tzinfo=when.tzinfo or ZoneInfo("Europe/London")).astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def figure(name, op, **more):
    return {"name": name, "op": op, **more}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="figures-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.control = self.tmp / "control"
        (self.control / "sources").mkdir(parents=True)
        self.source("ledger", LEDGER)
        self.policy_rows, self.policy_more = [], {}  # what the keeper of the record also states at its top, such as its zone

    def rule(self, kind, value, confirmed_by="the finance owner", row=None, unit=None, valid_from=None, valid_to=None, date_field=None, rounding=None):
        """A row of the business's own record `policy`, as its keeper writes it: a type, a value and who confirmed it. Returns what a plan says to name it."""
        ident = row or f"row-{len(self.policy_rows) + 1}"
        self.policy_rows = [r for r in self.policy_rows if r["id"] != ident] + [{"id": ident, "type": kind, "value": value, "confirmed_by": confirmed_by, **({"unit": unit} if unit else {}),
                                                                                     **({"valid_from": valid_from or ("2000-01-01" if kind == "rate" else None)} if valid_from or kind == "rate" else {}), **({"valid_to": valid_to} if valid_to else {}),
                                                                                     **({"date_field": date_field or "taxed", "rounding": rounding or "total"} if kind == "rate" else {})}]
        self.source("policy", self.policy_rows, money=False, revision="p1", **self.policy_more)
        return {"source": "policy", "row": ident}

    def source(self, name, rows, revision="r1", money=None, **more):
        """A source record. A money source (the default where a row has a `currency`) states its currency column; each row states its currency, as its keeper has to."""
        money = any(isinstance(r, dict) and "currency" in r for r in rows) if money is None else money
        rows = [{"currency": "GBP", **r} if money and isinstance(r, dict) else r for r in rows]
        stated = {"currency_field": "currency"} if money else {}
        (self.control / "sources" / f"{name}.json").write_text(json.dumps({"revision": revision, "rows": rows, **stated, **more}), encoding="utf-8")

    def draft(self, content, name="D-1.json"):
        """A saved draft as the connector writes it: its own sha256 is the SHA-256 of its text."""
        record = {"id": "D-1", "instance": "identity://example-ltd/finance-operator/instance-0001", "role": "operator", "system": "ledger", "action": "draft",
                  "content": content, "sha256": hashlib.sha256(content.encode("utf-8")).hexdigest()}
        path = self.tmp / name
        path.write_text(json.dumps(record), encoding="utf-8")
        return path

    def make(self, figures, zone="Europe/London", now=NOW, id="figures", item="ITEM-0001", draft=None, extra=(), capability="ledger.write"):
        spec = self.tmp / "spec.json"
        spec.write_text(json.dumps({"zone": zone, "figures": figures}), encoding="utf-8")
        args = ["make", "--control", self.control, "--id", id, "--item", item, "--spec", spec, "--now", now, "--capability", capability, *extra]
        if draft:
            args += ["--draft", draft]
        return run(*args)

    def sheet(self, id="figures"):
        return json.loads((self.control / "sources" / f"{id}.json").read_text(encoding="utf-8"))

    def value(self, figures, **kw):
        """Make one sheet and return the value and unit of its last figure; the test fails if the program refused."""
        code, out = self.make(figures, **kw)
        self.assertEqual(code, 0, out)
        last = self.sheet()["figures"][-1]
        return last["value"], last["unit"]

    def refused(self, figures, *words, code=1, **kw):
        """The program refuses, names every word, and writes no sheet."""
        got, out = self.make(figures, **kw)
        self.assertNotIn("Traceback", out)  # a refusal says why; it is never a crash
        self.assertEqual(got, code, out)
        for w in words:
            self.assertIn(w, out)
        self.assertFalse((self.control / "sources" / f"{kw.get('id', 'figures')}.json").exists(), "a refused run must leave no sheet")


def total(rows, field="amount", places=None, **more):
    return figure("t", "sum", source="x", field=field, unit="GBP", **({} if places is None else {"places": places}), **more)


class Arithmetic(Base):
    """Decimal arithmetic with a stated rounding. Rule for the values: the exact decimal sum, then one rounding at the end, the half going away from zero."""

    def one_row(self, amount, places, field="amount"):
        self.source("x", [{"id": "a", field: amount}], money=True)
        return self.value([total([], field, places)])[0]

    def test_point_one_plus_point_two_is_exactly_point_three(self):
        # 0.1 + 0.2 = 0.3 in decimal; in binary floating point it is 0.30000000000000004
        self.source("x", [{"id": "a", "amount": "0.1"}, {"id": "b", "amount": "0.2"}], money=True)
        self.assertEqual(self.value([total([], places=17)])[0], "0.30000000000000000")
        (self.control / "sources" / "figures.json").unlink()
        self.assertEqual(self.value([total([], places=1)])[0], "0.3")
        (self.control / "sources" / "figures.json").unlink()
        self.assertEqual(self.value([total([])])[0], "0.30")

    def test_a_json_number_is_as_exact_as_a_text_number(self):
        (self.control / "sources" / "x.json").write_text('{"revision": "r1", "currency_field": "currency", "rows": [{"id": "a", "amount": 0.1, "currency": "GBP"}, {"id": "b", "amount": 0.2, "currency": "GBP"}]}', encoding="utf-8")
        self.assertEqual(self.value([total([], places=17)])[0], "0.30000000000000000")

    def test_the_half_goes_away_from_zero_not_to_the_even_neighbour(self):
        # worked out by hand: 0.125 -> 0.13 and 2.675 -> 2.68 (half-up; half-even gives 0.12, binary floats give 2.67); 2.5 -> 3 and -2.5 -> -3
        for amount, places, want in (("0.125", 2, "0.13"), ("2.675", 2, "2.68"), ("1.005", 2, "1.01"), ("0.5", 0, "1"), ("1.5", 0, "2"), ("2.5", 0, "3"),
                                     ("-0.125", 2, "-0.13"), ("-2.5", 0, "-3"), ("-0.5", 0, "-1")):
            with self.subTest(amount=amount, places=places):
                (self.control / "sources" / "figures.json").unlink(missing_ok=True)
                self.assertEqual(self.one_row(amount, places), want)

    def test_just_below_the_half_rounds_down_and_a_tiny_negative_is_not_negative_zero(self):
        for amount, places, want in (("0.1249999999", 2, "0.12"), ("-0.004", 2, "0.00"), ("0.004", 2, "0.00")):
            with self.subTest(amount=amount):
                (self.control / "sources" / "figures.json").unlink(missing_ok=True)
                self.assertEqual(self.one_row(amount, places), want)

    def test_negative_rows_count_and_a_net_zero_is_zero(self):
        # 100.00 - 30.50 - 0.25 = 69.25 ; 5.00 - 5.00 = 0.00
        self.source("x", [{"id": "a", "amount": "100.00"}, {"id": "b", "amount": "-30.50"}, {"id": "c", "amount": "-0.25"}], money=True)
        self.assertEqual(self.value([total([])]), ("69.25", "GBP"))
        (self.control / "sources" / "figures.json").unlink()
        self.source("x", [{"id": "a", "amount": "5.00"}, {"id": "b", "amount": "-5.00"}], money=True)
        self.assertEqual(self.value([total([])])[0], "0.00")

    def test_a_long_sum_has_no_drift(self):
        # one thousand rows of 0.01 add up to exactly 10.00 (binary floats give 9.99999999999999...)
        self.source("x", [{"id": f"r{i}", "amount": "0.01"} for i in range(1000)], money=True)
        self.assertEqual(self.value([total([])])[0], "10.00")

    def test_difference_share_min_and_max_with_values_worked_out_by_hand(self):
        self.source("x", [{"id": "a", "amount": "7.25"}, {"id": "b", "amount": "-2"}, {"id": "c", "amount": "3.5"}], money=True)
        figs = [figure("hi", "max", source="x", field="amount", unit="GBP"), figure("lo", "min", source="x", field="amount", unit="GBP"),
                figure("gap", "difference", of=["hi", "lo"]), figure("part", "sum", source="x", field="amount", unit="GBP", where=[{"field": "id", "equals": "a"}]),
                figure("whole", "sum", source="x", field="amount", unit="GBP"), figure("pct", "share", of=["part", "whole"])]
        code, out = self.make(figs)
        self.assertEqual(code, 0, out)
        got = {f["name"]: (f["value"], f["unit"]) for f in self.sheet()["figures"]}
        # max 7.25, min -2.00, difference 9.25 ; part 7.25, whole 8.75, share 7.25 / 8.75 * 100 = 82.857142... -> 82.86
        self.assertEqual(got, {"hi": ("7.25", "GBP"), "lo": ("-2.00", "GBP"), "gap": ("9.25", "GBP"), "part": ("7.25", "GBP"), "whole": ("8.75", "GBP"), "pct": ("82.86", "percent")})

    def test_share_of_thirds_and_a_share_of_nothing(self):
        for part, whole, places, want in (("1", "3", None, "33.33"), ("2", "3", None, "66.67"), ("1", "8", None, "12.50"), ("1", "200", 1, "0.5"), ("0", "5", None, "0.00")):
            with self.subTest(part=part, whole=whole):
                (self.control / "sources" / "figures.json").unlink(missing_ok=True)
                self.source("x", [{"id": "a", "amount": part}, {"id": "b", "amount": str(int(whole) - int(part))}], money=False)
                figs = [figure("p", "sum", source="x", field="amount", unit="rows", where=[{"field": "id", "equals": "a"}]), figure("w", "sum", source="x", field="amount", unit="rows"),
                        figure("s", "share", of=["p", "w"], **({} if places is None else {"places": places}))]
                self.assertEqual(self.value(figs)[0], want)
        (self.control / "sources" / "figures.json").unlink()
        self.source("x", [{"id": "a", "amount": "0"}], money=False)
        self.refused([figure("p", "sum", source="x", field="amount", unit="rows"), figure("w", "sum", source="x", field="amount", unit="rows"), figure("s", "share", of=["p", "w"])],
                     "s", "zero")

    def test_the_help_names_for_each_operation_exactly_the_keys_that_a_plan_may_have(self):
        """The list of operations at the top of the program is what a person reads before writing a plan: a key that is missing there or refused by the program misleads."""
        import importlib.util
        spec = importlib.util.spec_from_file_location("figures_help", TOOL)
        module = importlib.util.module_from_spec(spec)
        sys.path.insert(0, str(TOOL.parent))
        spec.loader.exec_module(module)
        listed = module.__doc__.split("The operations:\n", 1)[1].split("\nA record is ", 1)[0]
        entries = {}
        for line in listed.split("\n"):
            if line.startswith("  ") and line[2] != " ":
                names, text = line[2:].split("  ", 1)
                current = [n.strip() for n in names.split(",")]
                entries.update({n: text for n in current})
            else:
                entries.update({n: entries[n] + line for n in current})
        self.assertEqual(set(entries), set(module.OPS))
        keys = {k for needed, optional in module.OPS.values() for k in needed | optional} | {"currency_field", "unit_field", "person", "record_unit"}
        for op, (needed, optional) in module.OPS.items():
            with self.subTest(op=op):
                self.assertEqual(set(__import__("re").findall(r"`(\w+)`", entries[op])) & keys, needed | optional)

    def test_the_exact_sum_and_the_sum_in_whole_numbers_of_the_smallest_unit_must_agree_or_the_program_stops(self):
        import importlib.util
        from fractions import Fraction
        sys.path.insert(0, str(TOOL.parent))
        spec = importlib.util.spec_from_file_location("figures_under_test", TOOL)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.assertEqual(module.agree(Fraction(1, 2), [5], 1, "x"), Fraction(1, 2))
        with self.assertRaises(module.Unreadable):
            module.agree(Fraction(1, 2), [6], 1, "x")  # 0.6 against 0.5: the program must not choose
        self.assertEqual(module.total([Fraction(1, 10), Fraction(1, 5)], "x"), Fraction(3, 10))
        ints, k = module.scaled_products([(Fraction(3), Fraction(999, 100)), (Fraction(2), Fraction(67, 200))])
        self.assertEqual(Fraction(sum(ints), 10 ** k), Fraction(3064, 100))  # 3 x 9.99 + 2 x 0.335 = 29.97 + 0.67

    def test_a_difference_of_two_figures_in_different_units_is_refused(self):
        self.source("x", [{"id": "a", "amount": "1"}], money=False)
        self.refused([figure("p", "sum", source="x", field="amount", unit="units"), figure("q", "sum", source="x", field="amount", unit="items"), figure("d", "difference", of=["p", "q"])],
                     "d", "unit")

    def test_the_operands_of_a_derived_figure_must_come_before_it(self):
        self.source("x", [{"id": "a", "amount": "1"}], money=True)
        self.refused([figure("d", "difference", of=["p", "q"])], "d", "p")


class Counting(Base):
    def test_count_with_and_without_a_filter_and_the_empty_set(self):
        self.assertEqual(self.value([figure("n", "count", source="ledger")]), ("3", "rows"))
        (self.control / "sources" / "figures.json").unlink()
        self.assertEqual(self.value([figure("n", "count", source="ledger", where=[{"field": "status", "equals": "posted"}], unit="entries")]), ("2", "entries"))
        (self.control / "sources" / "figures.json").unlink()
        self.assertEqual(self.value([figure("n", "count", source="ledger", where=[{"field": "status", "equals": "void"}])])[0], "0")

    def test_a_sum_over_no_rows_is_zero_and_says_that_it_used_none(self):
        none = [{"field": "status", "equals": "void"}]
        self.assertEqual(self.value([figure("t", "sum", source="ledger", field="amount", unit="GBP", where=none)])[0], "0.00")
        entry = self.sheet()["figures"][0]
        self.assertEqual((entry["rows_used"], entry["rows_left_out"], entry["left_out"]), (0, 3, ["l1", "l2", "l3"]))

    def test_rows_used_and_rows_left_out_are_both_in_the_sheet_with_the_ids_left_out(self):
        self.assertEqual(self.value([figure("t", "sum", source="ledger", field="amount", unit="GBP", where=[{"field": "status", "equals": "posted"}])]), ("69.50", "GBP"))
        entry = self.sheet()["figures"][0]  # 100.00 - 30.50 = 69.50 over the two posted rows; the open row l3 is left out
        self.assertEqual((entry["rows_used"], entry["rows_left_out"], entry["left_out"]), (2, 1, ["l3"]))

    def test_two_filters_both_apply(self):
        both = [{"field": "status", "equals": "posted"}, {"field": "batch", "equals": "b1"}]
        self.assertEqual(self.value([figure("n", "count", source="ledger", where=both)])[0], "2")

    def test_min_max_score_age_and_deadline_refuse_an_empty_set(self):
        none = [{"field": "id", "equals": "zzz"}]
        cases = [figure("a", "min", source="ledger", field="amount", unit="GBP", where=none), figure("a", "max", source="ledger", field="amount", unit="GBP", where=none),
                 figure("a", "score", source="ledger", policy=self.rule("weights", {"amount": "1"}), where=none), figure("a", "age", source="ledger", field="amount", **{"in": "hours"}, where=none),
                 figure("a", "deadline", source="ledger", field="amount", policy=self.rule("instant", "2030-01-01T00:00:00Z"), where=none)]
        for fig in cases:
            with self.subTest(op=fig["op"]):
                self.refused([fig], "a", "no row")


class GroupsBehindATotal(Base):
    """`smallest-group` protects one particular figure: it names an earlier figure (`of`) and covers exactly the rows that figure used. It has no source and no filter of its own."""

    def sales(self, rows, **more):
        self.source("sales", rows, money=False, **{"person_field": "customer", **more})

    def total(self, **more):
        return figure("total", "sum", source="sales", field="amount", unit="units", where=[{"field": "status", "equals": "posted"}], **more)

    def group(self, **more):
        return figure("g", "smallest-group", of="total", **more)

    def test_three_posted_entries_by_one_customer_are_one_person_whatever_the_open_entries_say(self):
        # the review's case: the total is over three posted entries of one customer; three open entries belong to three other customers
        self.sales([{"id": f"p{i}", "status": "posted", "amount": "100", "customer": "C-1"} for i in range(3)] + [{"id": f"o{i}", "status": "open", "amount": "5", "customer": f"C-{i + 2}"} for i in range(3)])
        self.assertEqual(self.value([self.total(), self.group()]), ("1", "people"))
        self.assertEqual(self.sheet()["figures"][1]["operation"], "smallest group of different customer (the person_field of the source sales) behind total")
        self.assertEqual((self.sheet()["figures"][1]["rows_used"], self.sheet()["figures"][1]["rows_left_out"]), (3, 3))  # the rows of the total, and the ones it left out

    def test_the_old_spelling_with_a_source_and_a_filter_of_its_own_is_refused(self):
        self.sales([{"id": "p1", "status": "posted", "amount": "1", "customer": "C-1"}])
        for old in (figure("g", "smallest-group", source="sales", group_by="status", where=[{"field": "status", "equals": "open"}]), figure("g", "smallest-group", source="sales", group_by="status"),
                    figure("g", "smallest-group", of="total", source="sales"), figure("g", "smallest-group", of="total", where=[{"field": "status", "equals": "open"}]),
                    figure("g", "smallest-group", of="total", person="id")):
            with self.subTest(old=sorted(old)):
                self.refused([self.total(), old], "g")

    def test_the_group_figure_counts_different_people_in_each_displayed_group(self):
        rows = [{"id": f"a{i}", "team": "A", "status": "posted", "amount": "1", "customer": f"p{i}"} for i in range(3)] + [{"id": f"b{i}", "team": "B", "status": "posted", "amount": "1", "customer": f"q{i % 2}"} for i in range(4)] \
            + [{"id": "c0", "team": "C", "status": "posted", "amount": "1", "customer": "u0"}]
        self.sales(rows)
        self.assertEqual(self.value([self.total(), self.group(group_by="team")]), ("1", "people"))  # team C is one person
        self.assertEqual(self.sheet()["figures"][1]["operation"], "smallest group of different customer (the person_field of the source sales) behind total, within team")
        (self.control / "sources" / "figures.json").unlink()
        self.assertEqual(self.value([self.total(), self.group()])[0], "6")  # with no groups the whole total has p0 p1 p2 q0 q1 u0
        (self.control / "sources" / "figures.json").unlink()
        self.assertEqual(self.value([figure("total", "sum", source="sales", field="amount", unit="units", where=[{"field": "team", "equals": "B"}]), self.group(group_by="team")])[0], "2")  # four entries, two people

    def test_each_entry_as_its_own_group_is_one_person(self):
        self.sales([{"id": f"e{i}", "status": "posted", "amount": "1", "customer": "C-17"} for i in range(3)])
        self.assertEqual(self.value([self.total(), self.group(group_by="id")])[0], "1")

    def test_a_figure_made_from_others_covers_the_rows_of_all_its_operands(self):
        self.sales([{"id": "p1", "status": "posted", "amount": "1", "customer": "C-1"}, {"id": "p2", "status": "posted", "amount": "1", "customer": "C-2"},
                    {"id": "o1", "status": "open", "amount": "1", "customer": "C-3"}, {"id": "o2", "status": "open", "amount": "1", "customer": "C-4"}])
        part = figure("part", "sum", source="sales", field="amount", unit="units", where=[{"field": "status", "equals": "posted"}])
        whole = figure("whole", "sum", source="sales", field="amount", unit="units")
        self.assertEqual(self.value([part, whole, figure("s", "share", of=["part", "whole"]), figure("g", "smallest-group", of="s")])[0], "4")  # the share rests on all four rows
        (self.control / "sources" / "figures.json").unlink()
        self.assertEqual(self.value([part, figure("g", "smallest-group", of="part")])[0], "2")  # the part alone rests on two

    def test_a_row_that_names_no_person_makes_the_group_unknown_and_so_suppressed(self):
        for who in ({"customer": ""}, {"customer": "  "}, {"customer": None}, {"customer": "Unknown"}, {"customer": "unknown"}, {}):
            with self.subTest(who=who):
                (self.control / "sources" / "figures.json").unlink(missing_ok=True)
                self.sales([{"id": "e0", "status": "posted", "amount": "1", "customer": "C-1"}, {"id": "e1", "status": "posted", "amount": "1", "customer": "C-2"},
                            {"id": "e2", "status": "posted", "amount": "1", "customer": "C-3"}, {"id": "e3", "status": "posted", "amount": "1", **who}])
                self.assertEqual(self.value([self.total(), self.group()]), ("unknown", "people"))

    def test_a_source_that_names_no_person_field_gives_unknown_and_says_so(self):
        for more in ({"person_field": None}, {"person_field": ""}, {"person_field": 7}, {"person_field": "a|b"}):
            with self.subTest(more=more):
                (self.control / "sources" / "figures.json").unlink(missing_ok=True)
                self.sales([{"id": "e0", "status": "posted", "amount": "1", "customer": "C-1"}], **more)
                self.assertEqual(self.value([self.total(), self.group()]), ("unknown", "people"))
                self.assertEqual(self.sheet()["figures"][1]["operation"], "smallest group of different people behind total: the source names no person field")

    def test_an_unknown_group_is_not_a_number_for_any_other_figure(self):
        self.sales([{"id": "e0", "status": "posted", "amount": "1", "customer": ""}])
        self.refused([self.total(), self.group(), figure("d", "difference", of=["g", "g"])], "d", "number")

    def test_the_figure_it_protects_must_come_before_it_and_must_rest_on_rows(self):
        self.sales([{"id": "e0", "status": "posted", "amount": "1", "customer": "C-1"}])
        self.refused([self.group(), self.total()], "g", "before")
        self.refused([figure("g", "smallest-group", of="g")], "g", "before")
        self.refused([figure("g", "smallest-group", of="nothing")], "g", "nothing")
        self.refused([figure("g", "smallest-group", of=["total"])], "g", "of")
        self.refused([figure("total", "sum", source="sales", field="amount", unit="units", where=[{"field": "status", "equals": "void"}]), self.group()], "g", "no rows")  # an empty total protects nobody

    def test_a_figure_without_rows_cannot_be_protected(self):
        self.sales([{"id": "e0", "status": "posted", "amount": "1", "customer": "C-1"}], as_of="2030-01-01T08:00:00Z")
        age = figure("age", "age", source="sales", scope="record", field="as_of", **{"in": "minutes"})
        self.refused([age, figure("g", "smallest-group", of="age")], "g", "no rows")

    def test_a_row_without_the_group_field_is_named(self):
        self.sales([{"id": "p1", "status": "posted", "amount": "1", "team": "A", "customer": "x"}, {"id": "p2", "status": "posted", "amount": "1", "customer": "y"}])
        self.refused([self.total(), self.group(group_by="team")], "p2", "team")


class DistinctCounts(Base):
    ROWS = [{"id": "l1", "order": "O-1", "device": "d1"}, {"id": "l2", "order": "O-1", "device": "d2"}, {"id": "l3", "order": "O-2", "device": "d1"}]

    def test_a_count_says_whether_it_counts_rows_or_different_things(self):
        self.source("lines", self.ROWS, money=False)
        self.assertEqual(self.value([figure("n", "count", source="lines")]), ("3", "rows"))
        self.assertEqual(self.sheet()["figures"][0]["operation"], "count of rows in lines")
        (self.control / "sources" / "figures.json").unlink()
        self.assertEqual(self.value([figure("n", "count", source="lines", distinct="order", unit="orders")]), ("2", "orders"))  # three lines, two orders
        self.assertEqual(self.sheet()["figures"][0]["operation"], "count of different order in lines")
        (self.control / "sources" / "figures.json").unlink()
        self.assertEqual(self.value([figure("n", "count", source="lines", distinct="device", unit="devices", where=[{"field": "order", "equals": "O-1"}])])[0], "2")

    def test_a_row_without_the_thing_that_is_counted_is_named(self):
        for bad in ({}, {"order": ""}, {"order": None}):
            with self.subTest(bad=bad):
                self.source("lines", [*self.ROWS, {"id": "l4", **bad}], money=False)
                (self.control / "sources" / "figures.json").unlink(missing_ok=True)
                self.refused([figure("n", "count", source="lines", distinct="order", unit="orders")], "l4", "order")

    def test_an_empty_set_has_no_different_things(self):
        self.source("lines", self.ROWS, money=False)
        self.assertEqual(self.value([figure("n", "count", source="lines", distinct="order", unit="orders", where=[{"field": "order", "equals": "O-9"}])])[0], "0")


class ExactThresholds(Base):
    """Everything is worked out and compared as an exact fraction; only the shown text is rounded. Ages in minutes are not finite decimals: 2 s is 1/30 min, 20 s is 1/3 min.
    4 s / 2 s is exactly 200 percent, although 0.07 / 0.03 (the shown minutes) would give 233.33."""

    def ages(self, *seconds, unit="minutes"):
        self.source("ev", [{"id": f"e{i}", "at": f"2030-01-01T08:{59 - s // 60:02d}:{(60 - s % 60) % 60:02d}Z"} for i, s in enumerate(seconds)], money=False)
        return [figure(f"a{i}", "age", source="ev", field="at", **{"in": unit}, where=[{"field": "id", "equals": f"e{i}"}]) for i, _ in enumerate(seconds)]

    def band_of(self, figs, of, up_to, unit="percent"):
        (self.control / "sources" / "figures.json").unlink(missing_ok=True)
        return self.value([*figs, figure("c", "colour", of=[of], policy=self.rule("bands", [{"up_to": up_to, "colour": "green"}, {"colour": "red"}], unit=unit))])[0]

    def test_exactly_equal_to_the_threshold_one_unit_below_and_one_above(self):
        figs = [*self.ages(4, 2), figure("s", "share", of=["a0", "a1"])]  # 200 percent, exactly
        self.assertEqual(self.band_of(figs, "s", "200"), "green")  # equal: the inclusive band holds it
        self.assertEqual(self.band_of(figs, "s", "199.99"), "red")  # one hundredth below the threshold
        self.assertEqual(self.band_of(figs, "s", "200.01"), "green")  # one hundredth above
        self.assertEqual(self.sheet()["figures"][2]["value"], "200.00")

    def test_a_figure_that_is_not_a_finite_decimal_is_compared_as_it_is(self):
        figs = [*self.ages(20, 40), figure("d", "difference", of=["a1", "a0"])]
        (self.control / "sources" / "figures.json").unlink(missing_ok=True)
        self.assertEqual(self.make(figs)[0], 0)
        self.assertEqual([f["value"] for f in self.sheet()["figures"]], ["0.33", "0.67", "0.33"])  # 1/3, 2/3, and 2/3 - 1/3 = 1/3 (the shown 0.67 - 0.33 would give 0.34)
        for up_to, want in (("0.33", "red"), ("0.34", "green")):  # 1/3 is above 0.33 and below 0.34
            self.assertEqual(self.band_of(figs, "d", up_to, "minutes"), want, up_to)

    def test_one_third_as_a_share_against_a_band_on_either_side(self):
        self.source("x", [{"id": "a", "n": "1"}, {"id": "b", "n": "3"}], money=False)
        one = lambda name, ident: figure(name, "sum", source="x", field="n", unit="units", where=[{"field": "id", "equals": ident}])  # noqa: E731
        figs = [one("p", "a"), one("w", "b"), figure("s", "share", of=["p", "w"])]
        self.assertEqual(self.band_of(figs, "s", "33.33"), "red")  # 33.3333... is above 33.33
        self.assertEqual(self.band_of(figs, "s", "33.34"), "green")
        self.assertEqual(self.band_of(figs, "s", "33.333333333333333333"), "red")  # even at eighteen places it is still above
        self.assertEqual(self.sheet()["figures"][2]["value"], "33.33")

    def test_an_age_in_minutes_is_exact_and_shown_rounded(self):
        self.assertEqual(self.ages(61)[0]["in"], "minutes")
        (self.control / "sources" / "figures.json").unlink(missing_ok=True)
        self.assertEqual(self.make(self.ages(61))[0], 0)
        self.assertEqual(self.sheet()["figures"][0]["value"], "1.02")  # 61 / 60 = 1.01666...

    def test_a_deadline_is_still_met_to_the_second(self):
        self.source("ev", [{"id": "e", "at": "2030-01-01T08:59:59Z"}], money=False)
        fig = figure("d", "deadline", source="ev", field="at", policy=self.rule("instant", "2030-01-01T08:59:59Z"), where=[{"field": "id", "equals": "e"}])
        self.assertEqual(self.value([fig])[0], "at")


class Dates(Base):
    """Instants carry a zone: Z, an offset, or a local time read in the sheet's zone (an hour that does not exist, or happens twice, is refused)."""

    def when(self, ts, at, unit, places=None, scope=None):
        """The age at `at`: the sheet is made at that time, since an age is always taken at the time of the sheet."""
        self.source("events", [{"id": "e1", "created": ts}], zone="Europe/London")
        fig = figure("age", "age", source="events", field="created", where=[{"field": "id", "equals": "e1"}], **{"in": unit})
        if places is not None:
            fig["places"] = places
        (self.control / "sources" / "figures.json").unlink(missing_ok=True)
        return self.value([fig], now=utc(at))[0]

    def test_leap_day(self):
        # 2028 is a leap year: 28 Feb noon to 1 March noon is two days and 48 hours; in 2027 it is one day and 24 hours
        self.assertEqual(self.when("2028-02-28T12:00:00Z", "2028-03-01T12:00:00Z", "calendar-days"), "2")
        self.assertEqual(self.when("2028-02-28T12:00:00Z", "2028-03-01T12:00:00Z", "hours"), "48.00")
        self.assertEqual(self.when("2027-02-28T12:00:00Z", "2027-03-01T12:00:00Z", "calendar-days"), "1")
        self.assertEqual(self.when("2027-02-28T12:00:00Z", "2027-03-01T12:00:00Z", "hours"), "24.00")
        self.assertEqual(self.when("2028-02-29T00:00:00Z", "2028-03-01T00:00:00Z", "calendar-days"), "1")

    def test_a_calendar_day_is_a_difference_of_dates_in_the_zone_and_not_of_elapsed_time(self):
        # 23:30 to 00:30 the next local day is one calendar day and one hour of elapsed time
        self.assertEqual(self.when("2030-06-10 23:30:00", "2030-06-11 00:30:00", "calendar-days"), "1")
        self.assertEqual(self.when("2030-06-10 23:30:00", "2030-06-11 00:30:00", "hours"), "1.00")

    def test_the_clocks_going_forward_in_london_make_a_day_of_23_hours(self):
        # 29 March 2026: clocks go from 01:00 GMT to 02:00 BST. Local midnight to local midnight is 23 hours elapsed and one calendar day.
        self.assertEqual(self.when("2026-03-29 00:00:00", "2026-03-30 00:00:00", "hours"), "23.00")
        self.assertEqual(self.when("2026-03-29 00:00:00", "2026-03-30 00:00:00", "calendar-days"), "1")
        self.assertEqual(self.when("2026-03-29 00:00:00", "2026-03-30 00:00:00", "minutes", 0), "1380")

    def test_the_clocks_going_back_in_london_make_a_day_of_25_hours(self):
        # 25 October 2026: clocks go from 02:00 BST back to 01:00 GMT
        self.assertEqual(self.when("2026-10-25 00:00:00", "2026-10-26 00:00:00", "hours"), "25.00")
        self.assertEqual(self.when("2026-10-25 00:00:00", "2026-10-26 00:00:00", "calendar-days"), "1")

    def test_an_hour_that_does_not_exist_or_happens_twice_is_refused(self):
        self.source("events", [{"id": "e1", "created": "2026-03-29 01:30:00"}], zone="Europe/London")  # 01:30 never happened in London on 29 March 2026
        fig = figure("age", "age", source="events", field="created", where=[{"field": "id", "equals": "e1"}], **{"in": "hours"})
        self.refused([fig], "e1", "does not exist")
        self.source("events", [{"id": "e1", "created": "2026-10-25 01:30:00"}], zone="Europe/London")  # 01:30 happened twice on 25 October 2026
        self.refused([fig], "e1", "twice")

    def test_an_offset_or_z_is_exact_and_a_fraction_of_a_second_or_a_date_alone_is_refused(self):
        self.assertEqual(self.when("2026-03-29T01:30:00Z", "2026-03-29T03:30:00+01:00", "hours"), "1.00")  # 03:30 BST is 02:30 UTC
        for bad in ("2026-03-29T01:30:00.5Z", "2026-03-29", "tomorrow", "2026-13-01T00:00:00Z", "2026-02-30T00:00:00Z"):
            with self.subTest(bad=bad):
                (self.control / "sources" / "figures.json").unlink(missing_ok=True)
                self.source("events", [{"id": "e1", "created": bad}], zone="Europe/London")
                fig = figure("age", "age", source="events", field="created", where=[{"field": "id", "equals": "e1"}], **{"in": "hours"})
                self.refused([fig], "e1")

    def test_an_instant_in_a_row_without_an_offset_needs_the_zone_from_the_record_and_not_from_the_plan(self):
        fig = figure("age", "age", source="events", field="created", where=[{"field": "id", "equals": "e1"}], **{"in": "hours"})
        self.source("events", [{"id": "e1", "created": "2030-01-01 06:00:00"}])
        self.refused([fig], "age", "row e1", "no offset", "states no zone")
        for given in ("2030-01-01T06:00:00Z", "2030-01-01T06:00:00+00:00"):
            with self.subTest(given=given):
                self.source("events", [{"id": "e1", "created": given}])
                self.assertEqual(self.value([fig])[0], "3.00")
                (self.control / "sources" / "figures.json").unlink()
        self.source("events", [{"id": "e1", "created": "2030-01-01 06:00:00"}], zone="Europe/London")
        self.assertEqual(self.value([fig])[0], "3.00")

    def test_age_defaults_to_the_time_of_the_sheet(self):
        self.source("events", [{"id": "e1", "created": "2030-01-01T06:00:00Z"}])
        fig = figure("age", "age", source="events", field="created", where=[{"field": "id", "equals": "e1"}], **{"in": "hours"})
        self.assertEqual(self.value([fig]), ("3.00", "hours"))  # the sheet's time is 09:00

    def test_the_age_of_a_record_reads_a_field_of_the_record_itself(self):
        self.source("events", [], as_of="2030-01-01T08:00:00Z")
        fig = figure("age", "age", source="events", scope="record", field="as_of", **{"in": "minutes"}, places=0)
        self.assertEqual(self.value([fig]), ("60", "minutes"))

    def test_a_deadline_is_met_to_the_second(self):
        self.policy_more = {"zone": "Europe/London"}  # the business states the zone of a deadline that has no offset

        def verdict(ts, deadline="2026-06-01T12:00:00Z"):
            self.source("events", [{"id": "e1", "at": ts}])
            (self.control / "sources" / "figures.json").unlink(missing_ok=True)
            return self.value([figure("d", "deadline", source="events", field="at", where=[{"field": "id", "equals": "e1"}], policy=self.rule("instant", deadline))])
        self.assertEqual(verdict("2026-06-01T11:59:59Z"), ("before", "verdict"))
        self.assertEqual(verdict("2026-06-01T12:00:00Z")[0], "at")
        self.assertEqual(verdict("2026-06-01T12:00:01Z")[0], "after")
        self.assertEqual(verdict("2026-06-01T13:00:00+01:00")[0], "at")  # the same instant in BST
        # a local deadline on the night the clocks change: 23:59:59 on 29 March 2026 in London is BST, 22:59:59 UTC
        self.assertEqual(verdict("2026-03-29T22:59:59Z", "2026-03-29 23:59:59")[0], "at")
        self.assertEqual(verdict("2026-03-29T23:00:00Z", "2026-03-29 23:59:59")[0], "after")

    def test_an_age_taken_before_the_instant_is_refused(self):
        self.source("events", [{"id": "e1", "created": "2030-01-01T09:00:01Z"}])
        self.refused([figure("age", "age", source="events", field="created", where=[{"field": "id", "equals": "e1"}], **{"in": "seconds"})], "e1", "after")

    def test_a_source_that_states_its_time_zone_must_agree_with_the_plan(self):
        fig = figure("age", "age", source="events", field="created", where=[{"field": "id", "equals": "e1"}], **{"in": "hours"})
        self.source("events", [{"id": "e1", "created": "2026-03-29 00:00:00"}], money=False, zone="Europe/Paris")
        self.refused([fig], "events", "zone")
        self.source("events", [{"id": "e1", "created": "2026-03-29 00:00:00"}], money=False, zone="Europe/London")
        self.assertEqual(self.make([fig])[0], 0)

    def test_a_zone_that_does_not_exist_is_refused(self):
        self.source("events", [{"id": "e1", "at": "2026-06-01T11:59:59Z"}])
        self.refused([figure("d", "deadline", source="events", field="at", where=[{"field": "id", "equals": "e1"}], policy=self.rule("instant", "2026-06-01T12:00:00Z"))], "zone", zone="Mars/Olympus")

    def test_two_rows_where_one_is_expected_are_refused(self):
        self.source("events", [{"id": "e1", "at": "2026-06-01T11:59:59Z"}, {"id": "e2", "at": "2026-06-01T11:59:59Z"}])
        self.refused([figure("d", "deadline", source="events", field="at", policy=self.rule("instant", "2026-06-01T12:00:00Z"))], "d", "2 rows")


class Scores(Base):
    ROW = [{"id": "i1", "reach": "8", "impact": "6", "confidence": "10"}]
    WEIGHTS = {"reach": "0.2", "impact": "0.5", "confidence": "0.3"}

    def test_a_weighted_score(self):
        self.source("ideas", self.ROW)
        # 0.2 * 8 + 0.5 * 6 + 0.3 * 10 = 1.6 + 3.0 + 3.0 = 7.6
        self.assertEqual(self.value([figure("s", "score", source="ideas", policy=self.rule("weights", self.WEIGHTS), where=[{"field": "id", "equals": "i1"}])]), ("7.60", "points"))

    def test_an_unknown_input_gives_no_score_and_is_not_zero(self):
        for bad in (None, "Unknown", "", "n/a"):
            with self.subTest(bad=bad):
                self.source("ideas", [{**self.ROW[0], "impact": bad}])
                self.refused([figure("s", "score", source="ideas", policy=self.rule("weights", self.WEIGHTS), where=[{"field": "id", "equals": "i1"}])], "i1", "impact")
        self.source("ideas", [{k: v for k, v in self.ROW[0].items() if k != "impact"}])
        self.refused([figure("s", "score", source="ideas", policy=self.rule("weights", self.WEIGHTS), where=[{"field": "id", "equals": "i1"}])], "i1", "impact")

    def test_a_colour_by_fixed_bands_with_the_boundary_in_the_better_band_and_the_worst_input_winning(self):
        bands = [{"up_to": "5", "colour": "green"}, {"up_to": "10", "colour": "amber"}, {"colour": "red"}]
        self.source("late", [{"id": "d", "days": "5"}, {"id": "e", "days": "5.01"}, {"id": "f", "days": "10"}, {"id": "g", "days": "10.01"}])

        def days(name, ident):
            return figure(name, "sum", source="late", field="days", unit="days", where=[{"field": "id", "equals": ident}])
        for ident, want in (("d", "green"), ("e", "amber"), ("f", "amber"), ("g", "red")):
            with self.subTest(days=ident):
                (self.control / "sources" / "figures.json").unlink(missing_ok=True)
                self.assertEqual(self.value([days("x", ident), figure("c", "colour", of=["x"], policy=self.rule("bands", bands, unit="days"))]), (want, "colour"))
        (self.control / "sources" / "figures.json").unlink()
        self.assertEqual(self.value([days("x", "d"), days("y", "g"), figure("c", "colour", of=["x", "y"], policy=self.rule("bands", bands, unit="days"))])[0], "red")  # the worst of green and red

    def test_bands_must_rise_and_end_with_one_that_has_no_limit(self):
        self.source("late", [{"id": "d", "days": "5"}])
        base = [figure("x", "sum", source="late", field="days", unit="days")]
        for bands in ([{"up_to": "10", "colour": "green"}, {"up_to": "5", "colour": "red"}, {"colour": "red"}], [{"up_to": "5", "colour": "green"}],
                      [{"colour": "green"}, {"up_to": "5", "colour": "red"}], [{"up_to": "5", "colour": "green"}, {"up_to": "5", "colour": "red"}, {"colour": "red"}]):
            with self.subTest(bands=bands):
                self.refused(base + [figure("c", "colour", of=["x"], policy=self.rule("bands", bands, unit="days"))], "c", "bands")


class RowsAreCheckedNeverSkipped(Base):
    def sum_of(self, rows, **more):
        self.source("x", rows, money=False, currency_field="currency")  # the record says which column holds the currency; a row may lack it, and the test says which
        return [figure("t", "sum", source="x", field="amount", unit="GBP", **more)]

    def test_a_doubled_row_is_an_error_naming_it(self):
        self.refused(self.sum_of([{"id": "a", "amount": "1"}, {"id": "b", "amount": "2"}, {"id": "a", "amount": "1"}]), "a", "twice")

    def test_a_row_without_an_id_is_an_error_naming_its_place(self):
        self.refused(self.sum_of([{"id": "a", "amount": "1"}, {"amount": "2"}]), "row 2", "no id")

    def test_a_row_that_leaves_out_the_field_is_an_error_naming_it(self):
        self.refused(self.sum_of([{"id": "a", "amount": "1"}, {"id": "b"}]), "b", "amount")

    def test_a_value_that_is_not_a_plain_decimal_is_an_error_naming_the_row(self):
        for bad in ("abc", "12,50", "1e3", "", " 5", "5 ", "+5", "1+2", "NaN", "Infinity", "٣", "1_000", "0x10", ".5", "5.", True, None, [], {}):
            with self.subTest(bad=bad):
                self.refused(self.sum_of([{"id": "a", "amount": "1"}, {"id": "bad", "amount": bad}]), "bad", "amount")

    def test_a_row_that_is_not_in_the_filter_is_not_checked_for_the_field_but_is_listed_as_left_out(self):
        self.source("x", [{"id": "a", "amount": "1", "status": "posted"}, {"id": "b", "amount": "oops", "status": "void"}], money=True)
        code, out = self.make([figure("t", "sum", source="x", field="amount", unit="GBP", where=[{"field": "status", "equals": "posted"}])])
        self.assertEqual(code, 0, out)
        self.assertEqual(self.sheet()["figures"][0]["left_out"], ["b"])

    def test_a_row_without_the_field_of_the_filter_cannot_be_decided_and_is_named(self):
        self.refused(self.sum_of([{"id": "a", "amount": "1", "status": "posted"}, {"id": "b", "amount": "2"}], where=[{"field": "status", "equals": "posted"}]), "b", "status")

    def test_mixed_currency_is_an_error_naming_the_row(self):
        rows = [{"id": "a", "amount": "1", "currency": "GBP"}, {"id": "b", "amount": "2", "currency": "EUR"}]
        self.refused(self.sum_of(rows), "b", "EUR", "GBP")

    def test_a_row_with_no_currency_is_an_error_naming_the_row(self):
        self.refused(self.sum_of([{"id": "a", "amount": "1", "currency": "GBP"}, {"id": "b", "amount": "2"}]), "b", "currency")

    def test_one_currency_throughout_is_fine_and_the_other_rows_are_not_asked(self):
        rows = [{"id": "a", "amount": "1", "currency": "GBP", "status": "posted"}, {"id": "b", "amount": "2", "currency": "EUR", "status": "void"}]
        code, out = self.make(self.sum_of(rows, where=[{"field": "status", "equals": "posted"}]))
        self.assertEqual(code, 0, out)

    def test_a_row_that_must_be_there_and_is_not_is_an_error_naming_it(self):
        self.refused(self.sum_of([{"id": "a", "amount": "1"}], must_include=["a", "b"]), "b", "missing")

    def test_a_source_with_no_revision_or_no_rows_cannot_be_used(self):
        (self.control / "sources" / "x.json").write_text(json.dumps({"rows": [{"id": "a", "amount": "1"}]}), encoding="utf-8")
        self.refused([figure("t", "sum", source="x", field="amount", unit="GBP")], "x", code=2)
        (self.control / "sources" / "x.json").write_text(json.dumps({"revision": "r1"}), encoding="utf-8")
        self.refused([figure("t", "sum", source="x", field="amount", unit="GBP")], "x", code=2)
        self.refused([figure("t", "sum", source="nothing", field="amount", unit="GBP")], "nothing", code=2)

    def test_a_source_with_a_key_twice_or_a_bare_nan_is_unreadable(self):
        for text in ('{"revision": "r1", "revision": "r2", "rows": []}', '{"revision": "r1", "rows": [{"id": "a", "amount": NaN}]}'):
            with self.subTest(text=text):
                (self.control / "sources" / "x.json").write_text(text, encoding="utf-8")
                self.refused([figure("t", "sum", source="x", field="amount", unit="GBP")], "x", code=2)


class NothingIsEvaluated(Base):
    def test_a_text_that_looks_like_code_or_a_formula_is_only_ever_text(self):
        marker = self.tmp / "ran"
        evil = f"__import__('os').system('touch {marker}')"
        self.source("x", [{"id": "a", "amount": evil}, {"id": "b", "amount": "1+2"}])
        self.refused([figure("t", "sum", source="x", field="amount", unit="GBP")], "a")
        # as a filter value it is plain text again: compared, printed, and never run; as a unit it is not on the list and is refused
        self.assertEqual(self.value([figure("t", "count", source="x", where=[{"field": "amount", "equals": evil}])]), ("1", "rows"))
        self.assertEqual(self.sheet()["figures"][0]["operation"], f"count of rows in x where amount = {evil}")
        (self.control / "sources" / "figures.json").unlink()
        self.refused([figure("t", "count", source="x", unit=evil)], "t", "unit")
        self.assertFalse(marker.exists())

    def test_the_operations_are_a_closed_list(self):
        self.source("x", [{"id": "a", "amount": "1"}])
        for op in ("eval", "exec", "avg", "median", "sum ", "SUM", "__import__('os')", "", None, 7):
            with self.subTest(op=op):
                self.refused([{"name": "t", "op": op, "source": "x", "field": "amount", "unit": "GBP"}], "op")

    def test_a_key_that_the_operation_does_not_know_is_refused_and_not_ignored(self):
        self.source("x", [{"id": "a", "amount": "1"}])
        self.refused([figure("t", "sum", source="x", field="amount", unit="GBP", expression="amount * 2")], "expression")
        self.refused([figure("t", "count", source="x", field="amount", unit="rows")], "field")  # a count has no field to add up

    def test_a_filter_compares_text_and_never_a_pattern(self):
        self.source("x", [{"id": "a", "status": "posted"}, {"id": "b", "status": "posted-late"}, {"id": "c", "status": ".*"}])
        self.assertEqual(self.value([figure("n", "count", source="x", where=[{"field": "status", "equals": ".*"}])])[0], "1")

    def test_names_and_places_are_checked(self):
        self.source("x", [{"id": "a", "amount": "1"}])
        for bad in ({"name": "Total"}, {"name": "t t"}, {"name": ""}, {"name": "t", "places": -1}, {"name": "t", "places": 21}, {"name": "t", "places": "2"}, {"name": "t", "places": True}):
            with self.subTest(bad=bad):
                self.refused([{"op": "sum", "source": "x", "field": "amount", "unit": "GBP", **bad}], "t" if bad.get("name") else "name")
        self.refused([total([]), total([])], "twice")


class InvoiceLines(Base):
    """Quantity times price for each line, then the sum, the tax at a stated rate and a stated rounding (per line or on the total). Worked out by hand:
    3 x 9.99 = 29.97 and 2 x 0.335 = 0.67, so the net is 30.64; tax at 20 percent is 5.994 -> 5.99 and 0.134 -> 0.13, so 6.12 rounded per line, and 6.128 -> 6.13 rounded on the total."""

    ROWS = [{"id": "a", "qty": "3", "price": "9.99", "currency": "GBP", "taxed": "2030-01-01"}, {"id": "b", "qty": "2", "price": "0.335", "currency": "GBP", "taxed": "2030-01-01"}]

    def lines(self, part, rounding=None, rows=None, **more):
        self.source("inv", rows or self.ROWS)
        (self.control / "sources" / "figures.json").unlink(missing_ok=True)
        base = dict(source="inv", quantity="qty", price="price", unit="GBP")
        net = figure("n" if part == "gross" else "v", "lines", part="net", **base)
        tax = figure("t" if part == "gross" else "v", "lines", part="tax", **({"rounding_policy": self.rule("rounding", rounding)} if rounding and "policy" not in more else {}), **more, **base)
        return self.value({"net": [net], "tax": [tax], "gross": [net, tax, figure("v", "gross", of=["n", "t"])]}[part])

    def test_the_net_is_the_sum_of_quantity_times_price_for_each_line(self):
        self.assertEqual(self.lines("net"), ("30.64", "GBP"))
        self.assertEqual(self.lines("net", rows=[*self.ROWS, {"id": "c", "qty": "-1", "price": "10.00", "currency": "GBP"}])[0], "20.64")  # a credit line

    def test_the_tax_rounded_per_line_and_on_the_total_differ_by_a_penny(self):
        self.assertEqual(self.lines("tax", "per-line", policy=self.rule("rate", "0.20", rounding="per-line"))[0], "6.12")
        self.assertEqual(self.lines("tax", "total", policy=self.rule("rate", "0.20", rounding="total"))[0], "6.13")
        self.assertEqual(self.lines("gross", "per-line", policy=self.rule("rate", "0.20", rounding="per-line"))[0], "36.76")  # 30.64 + 6.12
        self.assertEqual(self.lines("gross", "total", policy=self.rule("rate", "0.20", rounding="total"))[0], "36.77")  # 30.64 + 6.13

    def invoice_plan(self, *pairs, extra=()):
        """Net, tax and the gross of the pairs: each pair is (name, filter, policy reference or rate field)."""
        base = dict(source="inv", quantity="qty", price="price", unit="GBP")
        figs, names = [], []
        for n, where, tax in pairs:
            w = {"where": where} if where else {}
            figs += [figure(f"net-{n}", "lines", part="net", **w, **base), figure(f"tax-{n}", "lines", part="tax", **w, **({"policy": tax} if isinstance(tax, dict) else {"rate_field": tax, "rounding_policy": self.rule("rounding", "total")}), **base)]
            names += [f"net-{n}", f"tax-{n}"]
        return [*figs, *extra, figure("gross", "gross", of=names)]

    def test_the_gross_is_the_sum_of_the_shown_nets_and_taxes_and_has_no_rate_or_rounding_of_its_own(self):
        rows = [{"id": "a", "qty": "3", "price": "9.99", "currency": "GBP", "taxed": "2030-01-01"}, {"id": "b", "qty": "2", "price": "0.335", "currency": "GBP", "taxed": "2030-01-01"}]
        self.source("inv", rows)
        # the net is 30.64; the tax rounded on the total is 6.13, so the gross is 36.77: a gross that rounds the tax by another rule (per line, 6.12) cannot be written
        self.assertEqual(self.value(self.invoice_plan(("all", None, self.rule("rate", "0.20", rounding="total"))))[0], "36.77")
        (self.control / "sources" / "figures.json").unlink()
        self.refused([figure("g", "lines", source="inv", quantity="qty", price="price", unit="GBP", part="gross", policy=self.rule("rate", "0.20", rounding="per-line"))], "g", "the gross is its own figure now")
        for key in ({"policy": {"source": "policy", "row": "x"}}, {"tax_rounding": "total"}, {"rounding_policy": {"source": "policy", "row": "x"}}, {"source": "inv"}, {"where": []}, {"places": 2}):
            with self.subTest(key=key):
                self.refused([figure("g", "gross", of=["a", "b"], **key)], "g")

    def test_a_gross_that_leaves_out_a_tax_or_counts_one_twice_or_pairs_different_lines_is_refused(self):
        rows = [{"id": "a", "qty": "1", "price": "100.00", "currency": "GBP", "taxed": "2030-01-01", "regime": "x", "rate": "0.20"},
                {"id": "b", "qty": "1", "price": "50.00", "currency": "GBP", "taxed": "2030-01-01", "regime": "y", "rate": "0.05"}]
        self.source("inv", rows)
        ref = self.rule("rate", "0.20", rounding="total")
        base = dict(source="inv", quantity="qty", price="price", unit="GBP")
        net_x, tax_x = figure("net-x", "lines", part="net", where=[{"field": "regime", "equals": "x"}], **base), figure("tax-x", "lines", part="tax", where=[{"field": "regime", "equals": "x"}], policy=ref, **base)
        net_y, tax_y = figure("net-y", "lines", part="net", where=[{"field": "regime", "equals": "y"}], **base), figure("tax-y", "lines", part="tax", where=[{"field": "regime", "equals": "y"}], rate_field="rate", rounding_policy=self.rule("rounding", "total"), **base)
        self.assertEqual(self.value([net_x, tax_x, net_y, tax_y, figure("gross", "gross", of=["net-x", "tax-x", "net-y", "tax-y"])])[0], "172.50")  # 100.00 + 20.00 + 50.00 + 2.50: two rates, two pairs
        for why, plan, words in (("a net with no tax", [net_x, tax_x, net_y, figure("gross", "gross", of=["net-x", "tax-x", "net-y"])], ("net-y", "exactly one tax")),
                                 ("a tax with no net", [net_x, tax_x, tax_y, figure("gross", "gross", of=["net-x", "tax-x", "tax-y"])], ("tax-y", "exactly one net")),
                                 ("two nets and no tax", [net_x, net_y, figure("gross", "gross", of=["net-x", "net-y"])], ("net-x", "exactly one tax")),
                                 ("a net and a tax over different lines", [net_x, tax_y, figure("gross", "gross", of=["net-x", "tax-y"])], ("net-x", "same lines")),
                                 ("a tax counted twice", [net_x, tax_x, {**tax_x, "name": "tax-x2"}, figure("gross", "gross", of=["net-x", "tax-x", "tax-x2"])], ("exactly one tax",)),
                                 ("a figure that is not a net or a tax", [net_x, tax_x, figure("c", "count", source="inv"), figure("gross", "gross", of=["net-x", "tax-x", "c"])], ("c is not a net or a tax"))):
            with self.subTest(why=why):
                (self.control / "sources" / "figures.json").unlink(missing_ok=True)
                self.refused(plan, "gross", *words)
        (self.control / "sources" / "figures.json").unlink(missing_ok=True)
        self.refused([net_x, tax_x, figure("gross", "gross", of=["net-x", "net-x", "tax-x"])], "gross", "each once")
        self.refused([net_x, tax_x, figure("gross", "gross", of=["net-x"])], "gross", "two or more")

    def test_a_row_in_two_pairs_is_refused_because_the_gross_would_count_it_twice(self):
        rows = [{"id": "a", "qty": "1", "price": "100.00", "currency": "GBP", "taxed": "2030-01-01", "status": "posted", "batch": "b1"},
                {"id": "b", "qty": "1", "price": "50.00", "currency": "GBP", "taxed": "2030-01-01", "status": "open", "batch": "b1"}]
        self.source("inv", rows)
        ref = self.rule("rate", "0.20", rounding="total")
        plan = self.invoice_plan(("posted", [{"field": "status", "equals": "posted"}], ref), ("batch", [{"field": "batch", "equals": "b1"}], ref))
        self.refused(plan, "gross", "row a is in two pairs")
        (self.control / "sources" / "figures.json").unlink(missing_ok=True)
        disjoint = self.invoice_plan(("posted", [{"field": "status", "equals": "posted"}], ref), ("open", [{"field": "status", "equals": "open"}], self.rule("rate", "0.05", rounding="total")))
        self.assertEqual(self.value(disjoint)[0], "172.50")  # 120.00 + 52.50: another rate, so a figure of its own

    def pair(self, n, row, unit, rate="0.20"):
        base = dict(source="inv", quantity="qty", price="price", unit=unit, where=[{"field": "id", "equals": row}])
        return [figure(f"net-{n}", "lines", part="net", **base), figure(f"tax-{n}", "lines", part="tax", policy=self.rule("rate", rate), **base)]

    def test_a_gross_over_two_currencies_is_refused_in_either_order_and_two_pairs_in_one_are_added(self):
        line = dict(self.ROWS[0], qty="1")
        both = [{**line, "id": "a", "price": "100.00", "currency": "GBP"}, {**line, "id": "b", "price": "50.00", "currency": "EUR"}]
        self.source("inv", both)
        for of in (["net-1", "tax-1", "net-2", "tax-2"], ["net-2", "tax-2", "net-1", "tax-1"], ["net-1", "net-2", "tax-2", "tax-1"]):
            with self.subTest(of=of):
                self.refused([*self.pair(1, "a", "GBP"), *self.pair(2, "b", "EUR", "0.05"), figure("gross", "gross", of=of)], "gross", "one unit", "GBP", "EUR")
        self.source("inv", [both[0], {**both[1], "currency": "GBP"}])
        self.assertEqual(self.value([*self.pair(1, "a", "GBP"), *self.pair(2, "b", "GBP", "0.05"), figure("gross", "gross", of=["net-1", "tax-1", "net-2", "tax-2"])]), ("172.50", "GBP"))

    def test_a_gross_adds_up_any_net_and_tax_that_the_program_worked_out_however_long(self):
        big = "1" + "0" * 29
        for sign, price in (("", big), ("-", "-" + big)):
            with self.subTest(sign=sign):
                (self.control / "sources" / "figures.json").unlink(missing_ok=True)
                self.source("inv", [{**self.ROWS[0], "id": "a", "qty": big, "price": price}])
                self.assertEqual(self.value([*self.pair(1, "a", "GBP"), figure("gross", "gross", of=["net-1", "tax-1"])]), (f"{sign}12{'0' * 57}.00", "GBP"))

    def test_a_row_that_is_in_no_pair_stays_visible_as_left_out_of_the_gross(self):
        rows = [{"id": "a", "qty": "1", "price": "100.00", "currency": "GBP", "taxed": "2030-01-01", "status": "posted"}, {"id": "b", "qty": "1", "price": "50.00", "currency": "GBP", "taxed": "2030-01-01", "status": "open"}]
        self.source("inv", rows)
        plan = self.invoice_plan(("posted", [{"field": "status", "equals": "posted"}], self.rule("rate", "0.20", rounding="total")))
        self.assertEqual(self.value(plan)[0], "120.00")
        entry = self.sheet()["figures"][-1]
        self.assertEqual((entry["rows_used"], entry["left_out"]), (1, ["b"]))
        self.assertEqual(entry["sources"], [{"name": "inv", "revision": "r1"}, {"name": "policy", "revision": "p1"}])

    def test_the_old_spelling_of_a_gross_as_a_part_of_lines_is_refused_with_how_it_is_done_now(self):
        self.source("inv", self.ROWS)
        self.refused([figure("g", "lines", source="inv", quantity="qty", price="price", unit="GBP", part="gross", policy=self.rule("rate", "0.20"))], "g", "op gross", "each net with exactly one tax")

    def sheet_figures(self, rows, rate, rounding, places=2):
        self.source("inv", rows, places=places)
        (self.control / "sources" / "figures.json").unlink(missing_ok=True)
        ref = self.rule("rate", rate, rounding=rounding)
        base = dict(source="inv", quantity="qty", price="price", unit="GBP")
        code, out = self.make([figure("net", "lines", part="net", **base), figure("tax", "lines", part="tax", policy=ref, **base), figure("gross", "gross", of=["net", "tax"])])
        self.assertEqual(code, 0, out)
        return {f["name"]: f["value"] for f in self.sheet()["figures"]}

    def test_an_invoice_adds_up_on_paper_each_line_rounded_and_the_net_their_sum_and_the_gross_the_net_and_the_tax(self):
        one = [{"id": "a", "qty": "1", "price": "0.335", "currency": "GBP", "taxed": "2030-01-01"}]
        for rounding in ("per-line", "total"):
            got = self.sheet_figures(one, "0.20", rounding)  # the line shows 0.34; 20 percent of it is 0.068, which shows as 0.07; so the gross shows 0.41 and not 0.40
            self.assertEqual((got["net"], got["tax"], got["gross"]), ("0.34", "0.07", "0.41"), rounding)
        base = dict(source="inv", quantity="qty", price="price", unit="GBP")
        ref = self.rule("rate", "0.20", rounding="total")
        (self.control / "sources" / "figures.json").unlink(missing_ok=True)
        self.source("inv", one)
        self.assertEqual(self.value([figure("net", "lines", part="net", **base), figure("tax", "lines", part="tax", policy=ref, **base), figure("s", "share", of=["tax", "net"])])[0], "20.59")  # 0.07 of 0.34, the figures as shown: not 0.068 of 0.34
        two = [{"id": "a", "qty": "1", "price": "1.005", "currency": "GBP", "taxed": "2030-01-01"}, {"id": "b", "qty": "1", "price": "1.005", "currency": "GBP", "taxed": "2030-01-01"}]
        self.assertEqual(self.sheet_figures(two, "0.20", "total")["net"], "2.02")  # two lines of 1.01 as shown, not 2.01 from the exact sum

    def test_random_invoices_add_up_lines_to_net_and_net_and_tax_to_gross_credit_notes_included(self):
        import random
        from decimal import ROUND_HALF_UP, Decimal
        rng = random.Random(20301)
        for case in range(60):
            places = case % 5  # every precision from whole units to four places
            shown = lambda x, unit=Decimal(1).scaleb(-places): x.quantize(unit, rounding=ROUND_HALF_UP)  # noqa: E731  half away from zero, with decimals and not the program's own integers
            rows = [{"id": f"l{n}", "qty": f"{rng.choice((-1, 1)) * rng.randint(1, 9999) / 1000:.3f}", "price": f"{rng.randint(0, 999999) / 10000:.4f}", "currency": "GBP", "taxed": "2030-01-01"}
                    for n in range(rng.randint(1, 7))]
            rate = rng.choice(("0", "0.05", "0.2", "0.175", "0.0825"))
            lines = [shown(Decimal(r["qty"]) * Decimal(r["price"])) for r in rows]
            for rounding in ("per-line", "total"):
                with self.subTest(case=case, rounding=rounding, places=places):
                    got = self.sheet_figures(rows, rate, rounding, places)
                    tax = sum(shown(x * Decimal(rate)) for x in lines) if rounding == "per-line" else shown(sum(x * Decimal(rate) for x in lines))
                    self.assertEqual(Decimal(got["net"]), sum(lines))  # the lines as shown add up to the net
                    self.assertEqual(Decimal(got["tax"]), tax)
                    self.assertEqual(Decimal(got["gross"]), Decimal(got["net"]) + Decimal(got["tax"]))  # and the net and the tax to the gross, always
                    negated = [{**r, "qty": r["qty"][1:] if r["qty"].startswith("-") else "-" + r["qty"]} for r in rows]
                    back = self.sheet_figures(negated, rate, rounding, places)  # the credit note for the same invoice is its exact opposite
                    self.assertEqual({k: Decimal(v) for k, v in back.items()}, {k: -Decimal(v) for k, v in got.items()})

    def test_random_invoices_of_several_rates_and_their_credit_notes_add_up_in_every_pair_and_in_the_gross(self):
        import random
        from decimal import ROUND_HALF_UP, Decimal
        rng = random.Random(20302)
        for case in range(30):
            places = case % 5
            shown = lambda x, unit=Decimal(1).scaleb(-places): x.quantize(unit, rounding=ROUND_HALF_UP)  # noqa: E731
            groups = {f"g{n}": (rate, rng.choice(("per-line", "total"))) for n, rate in enumerate(rng.sample(("0", "0.05", "0.2", "0.175"), rng.randint(1, 3)))}  # one group for each rate: lines at one rate stand in one tax figure  # a rate of 0 is exempt lines, stated by the business
            rows = [{"id": f"l{n}", "qty": f"{rng.choice((-1, 1)) * rng.randint(1, 9999) / 1000:.3f}", "price": f"{rng.randint(0, 99999) / 10000:.4f}", "currency": "GBP", "taxed": "2030-01-01",
                     "grp": rng.choice(list(groups))} for n in range(rng.randint(len(groups), 8))]
            rows[:len(groups)] = [{**r, "grp": g} for r, g in zip(rows, groups)]  # every group has a line
            for sign in (1, -1):  # the invoice and then its credit note
                with self.subTest(case=case, credit=sign < 0):
                    mine = [{**r, "qty": r["qty"] if sign > 0 else (r["qty"][1:] if r["qty"].startswith("-") else "-" + r["qty"])} for r in rows]
                    self.source("inv", mine, places=places)
                    (self.control / "sources" / "figures.json").unlink(missing_ok=True)
                    base = dict(source="inv", quantity="qty", price="price", unit="GBP")
                    figs, names = [], []
                    for g, (rate, rounding) in groups.items():
                        where = [{"field": "grp", "equals": g}]
                        figs += [figure(f"net-{g}", "lines", part="net", where=where, **base), figure(f"tax-{g}", "lines", part="tax", where=where, policy=self.rule("rate", rate, row=f"rate-{g}", rounding=rounding), **base)]
                        names += [f"net-{g}", f"tax-{g}"]
                    code, out = self.make([*figs, figure("gross", "gross", of=names)])
                    self.assertEqual(code, 0, out)
                    got = {f["name"]: Decimal(f["value"]) for f in self.sheet()["figures"]}
                    total_lines = Decimal(0)
                    expected = Decimal(0)
                    for g, (rate, rounding) in groups.items():
                        lines = [shown(Decimal(r["qty"]) * Decimal(r["price"])) for r in mine if r["grp"] == g]
                        tax = sum(shown(x * Decimal(rate)) for x in lines) if rounding == "per-line" else shown(sum(x * Decimal(rate) for x in lines))
                        self.assertEqual(got[f"net-{g}"], sum(lines))
                        self.assertEqual(got[f"tax-{g}"], tax)
                        total_lines += sum(lines)
                        expected += sum(lines) + tax
                    self.assertEqual(got["gross"], expected)  # the shown nets and taxes add up to the gross, whatever the rates and roundings
                    self.assertEqual(sum(got[f"net-{g}"] for g in groups), total_lines)  # and no line is lost or counted twice
                    self.assertEqual(got["gross"], sum(got[n] for n in names))
            (self.control / "sources" / "figures.json").unlink(missing_ok=True)

    def test_one_precision_for_an_invoice_the_source_states_the_places_and_a_plan_cannot(self):
        five = [{"id": f"l{n}", "qty": "1", "price": "0.335", "currency": "GBP", "taxed": "2030-01-01"} for n in range(5)]
        ref = self.rule("rate", "0.20", rounding="total")
        base = dict(source="inv", quantity="qty", price="price", unit="GBP")
        for places, want in ((2, ("1.70", "0.34", "2.04")), (3, ("1.675", "0.335", "2.010")), (0, ("0", "0", "0"))):
            with self.subTest(places=places):
                self.source("inv", five, places=places)
                (self.control / "sources" / "figures.json").unlink(missing_ok=True)
                self.assertEqual(self.make([figure("net", "lines", part="net", **base), figure("tax", "lines", part="tax", policy=ref, **base), figure("gross", "gross", of=["net", "tax"])])[0], 0)
                got = {f["name"]: f["value"] for f in self.sheet()["figures"]}
                self.assertEqual((got["net"], got["tax"], got["gross"]), want)
                self.assertTrue(all(f"to {places} places" in f["operation"] for f in self.sheet()["figures"]))
        (self.control / "sources" / "figures.json").unlink(missing_ok=True)
        self.refused([figure("tax", "lines", part="tax", policy=ref, places=3, **base)], "tax", "places of an invoice are stated by its source")  # a figure of its own with another precision
        for bad in (13, -1, True, "2", None, 2.5, [2]):
            with self.subTest(bad=bad):
                self.source("inv", five, places=bad)
                self.refused([figure("net", "lines", part="net", **base)], "net", "inv", "places is a whole number from 0 to 12")

    def test_each_line_is_worked_out_a_second_way_and_a_disagreement_stops_the_program(self):
        import importlib.util
        from fractions import Fraction
        spec = importlib.util.spec_from_file_location("figures_under_test_5", TOOL)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        for q, price, places, want in (("3", "9.99", 2, "29.97"), ("1", "0.335", 2, "0.34"), ("-1", "0.335", 2, "-0.34"), ("1", "0.5", 0, "1"), ("-1", "0.5", 0, "-1"), ("0.001", "1234.5678", 4, "1.2346")):
            self.assertEqual(module.rounded_whole(Fraction(q), Fraction(price), places), Fraction(want), (q, price, places))
        self.source("inv", [{"id": "a", "qty": "1", "price": "0.335", "currency": "GBP", "taxed": "2030-01-01"}])
        plan = {"zone": "Europe/London", "figures": [figure("net", "lines", source="inv", quantity="qty", price="price", unit="GBP", part="net")]}
        self.assertEqual(module.compute(plan, self.control, NOW)[0]["value"], "0.34")
        real = module.rounded
        module.rounded = lambda x, places: real(x, places) + Fraction(1, 100) if x == Fraction(335, 1000) else real(x, places)  # one way goes wrong on purpose
        try:
            with self.assertRaises(module.Unreadable) as stopped:
                module.compute(plan, self.control, NOW)
            self.assertIn("two ways of working out the lines", str(stopped.exception))
        finally:
            module.rounded = real

    def test_the_rounding_of_a_rate_in_each_row_is_a_confirmed_row_of_the_business_and_not_the_plan(self):
        rows = [{**r, "rate": "0.20"} for r in self.ROWS]  # the same lines as above: 6.12 rounded per line, 6.13 on the total
        self.assertEqual(self.lines("tax", "per-line", rows=rows, rate_field="rate")[0], "6.12")
        self.assertEqual(self.lines("tax", "total", rows=rows, rate_field="rate")[0], "6.13")
        self.assertEqual(self.lines("gross", "per-line", rows=rows, rate_field="rate")[0], "36.76")
        self.assertEqual(self.lines("gross", "total", rows=rows, rate_field="rate")[0], "36.77")
        sources = [s["name"] for s in self.sheet()["figures"][1]["sources"]]
        self.assertEqual(sources, ["inv", "policy"])  # the sheet rests on the business's row, so the route must rely on its record too
        self.source("inv", rows)
        (self.control / "sources" / "figures.json").unlink(missing_ok=True)
        base = dict(source="inv", quantity="qty", price="price", unit="GBP", part="tax", rate_field="rate")
        self.refused([figure("v", "lines", **base, tax_rounding="total")], "v", "tax_rounding", "name a row of type rounding")  # the old form says what to write instead
        self.refused([figure("v", "lines", **base)], "v", "needs rounding_policy")
        self.refused([figure("v", "lines", **base, rounding_policy={"source": "policy", "row": "nothing"})], "v", "no row 'nothing'")
        self.refused([figure("v", "lines", **base, rounding_policy=self.rule("rate", "0.20"))], "v", "needs a row of type rounding")
        self.refused([figure("v", "lines", **base, rounding_policy=self.rule("rounding", "sometimes"))], "v", "not a valid rounding")
        self.refused([figure("v", "lines", **base, rounding_policy=self.rule("rounding", "total", confirmed_by=""))], "v", "who confirmed it")
        self.refused([figure("v", "lines", **base, rounding_policy=self.rule("rounding", "total", valid_to="2029-12-31"))], "v", "the sheet is made on 2030-01-01")
        self.refused([figure("v", "lines", **base, rounding_policy=self.rule("rounding", "total", valid_from="2030-01-02"))], "v", "the sheet is made on 2030-01-01")
        self.refused([{**figure("v", "lines", **{k: x for k, x in base.items() if k != "rate_field"}, policy=self.rule("rate", "0.20")), "rounding_policy": self.rule("rounding", "total")}], "v", "one place only")
        self.refused([figure("v", "lines", **{**base, "part": "net"}, rounding_policy=self.rule("rounding", "total"))], "v", "tax only")

    def split(self, rows, groups, rounding="total", how="field", rows_rounding=None):
        """Net and tax pairs over the lines `groups` (lists of row IDs), then one gross over all of them. `how` is the rate field, or a rate row of the business."""
        self.source("inv", rows)
        figs, names = [], []
        for n, ids in enumerate(groups):
            w = {"where": [{"field": "id", "equals": ids[0]}]} if ids else {}  # no id: every line
            kw = dict(source="inv", quantity="qty", price="price", unit="GBP", **w)
            r = (rows_rounding or [rounding] * len(groups))[n]
            rate = {"rate_field": "rate", "rounding_policy": self.rule("rounding", r, row=f"round-{n}")} if how == "field" else {"policy": self.rule("rate", "0.20" if how == "same-text" or n == 0 else "0.2", rounding=r, row=f"rate-{n if how == 'two-rows' else 0}")}
            figs += [figure(f"net-{n}", "lines", part="net", **kw), figure(f"tax-{n}", "lines", part="tax", **rate, **kw)]
            names += [f"net-{n}", f"tax-{n}"]
        return [*figs, figure("gross", "gross", of=names)]

    TINY = [{"id": i, "qty": "1", "price": "0.03", "currency": "GBP", "taxed": "2030-01-01", "rate": "0.20", "kind": i} for i in "ab"]

    def fresh(self):
        (self.control / "sources" / "figures.json").unlink(missing_ok=True)

    def test_lines_of_several_rates_give_one_tax_however_the_plan_groups_them(self):
        def shown(plan):
            self.fresh()
            return self.value(plan)[0]

        def both(rows, grouped):  # every line in one tax figure, then one tax figure for each rate: the gross and the sum of the taxes
            plans = [(groups, self.split(rows, groups)) for groups in ([[]], grouped)]
            return [(shown(plan), sum(Fraction(shown(plan[:2 * n + 2])) for n in range(len(groups)))) for groups, plan in plans]
        rows = [{**self.TINY[0]}, {**self.TINY[1], "rate": "0.19"}]  # 0.006 and 0.0057: each rate rounds to 0.01, the pooled 0.0117 to 0.01
        self.assertEqual(both(rows, [["a"], ["b"]]), [("0.08", Fraction("0.02"))] * 2)
        credit = [{**r, "price": "-0.03"} for r in rows]
        self.assertEqual(both(credit, [["a"], ["b"]]), [("-0.08", Fraction("-0.02"))] * 2)
        same = [{**self.TINY[0]}, {**self.TINY[1], "rate": "0.2"}]  # 0.20 and 0.2 are one rate: 0.012 is rounded once
        self.assertEqual(shown(self.split(same, [[]])), "0.07")
        long = "0.99999999999999999999999999999"  # the message names the exact rate, not a rounded one
        self.fresh(); self.refused(self.split([{**r, "rate": long} for r in self.TINY], [["a"], ["b"]]), "tax-0", "tax-1", f"at the rate {long} and")

    def test_lines_at_one_rate_rounded_on_the_total_stand_in_one_tax_figure_of_a_gross(self):
        self.assertEqual(self.value(self.split(self.TINY, [[]])), ("0.07", "GBP"))  # tax 0.012 -> 0.01
        self.fresh()
        for how in ("field", "same-row", "two-rows"):
            with self.subTest(how=how):
                self.refused(self.split(self.TINY, [["a"], ["b"]], how=how), "tax-0", "tax-1", "the rate 0.2", "put those lines in one figure")
        # a rate of 0.20 and one of 0.2 are the same rate, in the lines themselves
        rows = [{**self.TINY[0]}, {**self.TINY[1], "rate": "0.2"}]
        self.refused(self.split(rows, [["a"], ["b"]]), "tax-0", "tax-1", "put those lines in one figure")

    def test_what_stays_allowed_when_lines_are_split(self):
        rows = [*self.TINY, {"id": "c", "qty": "1", "price": "0.03", "currency": "GBP", "taxed": "2030-01-01", "rate": "0.05", "kind": "c"}]
        self.assertEqual(self.value(self.split(rows, [["a"], ["c"]]))[1], "GBP")  # two rates, each in a figure of its own, rounded on the total
        self.fresh()
        for groups in ([[]], [["a"], ["b"]]):  # per-line: the same however the lines are split
            self.assertEqual(self.value(self.split(self.TINY, groups, rounding="per-line"))[0], "0.08")
            self.fresh()
        # the tax figures of two invoices are two grosses: each has its own
        plan = self.split(self.TINY, [["a"], ["b"]])
        plan = [*plan[:-1][:2], figure("gross", "gross", of=["net-0", "tax-0"]), *plan[2:-1], figure("gross-2", "gross", of=["net-1", "tax-1"])]
        self.assertEqual(self.make(plan)[0], 0)

    def test_a_split_that_mixes_rates_or_roundings_for_one_rate_is_refused(self):
        rows = [{**self.TINY[0], "rate": "0.05", "kind": "mix"}, {**self.TINY[1], "rate": "0.20", "kind": "mix"}, {"id": "c", "qty": "1", "price": "0.03", "currency": "GBP", "taxed": "2030-01-01", "rate": "0.05", "kind": "solo"}]
        self.source("inv", rows)
        base = dict(source="inv", quantity="qty", price="price", unit="GBP")
        row = self.rule("rounding", "total")

        def pair(n, kind, **rate):
            where = [{"field": "kind", "equals": kind}]
            return [figure(f"net-{n}", "lines", part="net", where=where, **base), figure(f"tax-{n}", "lines", part="tax", where=where, **rate, **base)]
        # a figure over lines at 0.05 and 0.20 (a and b) next to one over a line at 0.05 (c): the 0.05 is split
        self.refused([*pair("m", "mix", rate_field="rate", rounding_policy=row), *pair("c", "solo", rate_field="rate", rounding_policy=row), figure("gross", "gross", of=["net-m", "tax-m", "net-c", "tax-c"])],
                     "tax-m", "tax-c", "the rate 0.05")
        # one rate rounded on the total in one figure and per line in the other: one rounding for the lines of one gross
        per = self.rule("rounding", "per-line", row="per")
        self.refused([*pair("m", "mix", rate_field="rate", rounding_policy=row), *pair("c", "solo", rate_field="rate", rounding_policy=per), figure("gross", "gross", of=["net-m", "tax-m", "net-c", "tax-c"])], "tax-m", "tax-c", "one rounding")

    def test_a_finished_sheet_is_refused_when_its_rounding_row_changes_into_a_split(self):
        plan = self.split(self.TINY, [["a"], ["b"]], rounding="per-line")  # allowed while the business says per-line
        self.assertEqual(self.make(plan)[0], 0)
        for n in (0, 1):
            self.rule("rounding", "total", row=f"round-{n}")  # the business then changes its rounding
        code, out = run("check", "--control", self.control, "--id", "figures")
        self.assertEqual(code, 1, out)
        self.assertIn("put those lines in one figure", out)

    def test_a_rate_in_each_row_is_read_from_the_row(self):
        rows = [{"id": "a", "qty": "1", "price": "10.00", "currency": "GBP", "rate": "0.20"}, {"id": "b", "qty": "1", "price": "20.00", "currency": "GBP", "rate": "0.05"}]
        self.assertEqual(self.lines("tax", "total", rows=rows, rate_field="rate")[0], "3.00")  # 2.00 + 1.00
        self.assertEqual(self.lines("gross", "total", rows=rows, rate_field="rate")[0], "33.00")

    def test_the_plan_states_the_part_the_rounding_and_one_rate(self):
        self.source("inv", self.ROWS)
        base = dict(source="inv", quantity="qty", price="price", unit="GBP")
        self.refused([figure("v", "lines", **base, part="net", tax_rounding="total")], "v", "tax_rounding")
        self.refused([figure("v", "lines", **base, part="tax", tax_rounding="total", policy=self.rule("rate", "0.20"))], "v", "tax_rounding", "the business decides")
        self.refused([figure("v", "lines", **base, part="tax", rate_field="rate")], "v", "needs rounding_policy")
        self.refused([figure("v", "lines", **base, part="tax", tax_rounding="total")], "v", "rate")
        self.refused([figure("v", "lines", **base, part="tax", policy=self.rule("rate", "0.2"), rate_field="rate")], "v", "exactly one of policy")
        self.refused([figure("v", "lines", **base, part="vat", tax_rounding="total", policy=self.rule("rate", "0.2"))], "v", "part")
        self.refused([figure("v", "lines", **base, part="net", policy=self.rule("rate", "0.2"))], "v", "rate")
        self.refused([figure("v", "lines", **base, part="tax", tax_rounding="sometimes", policy=self.rule("rate", "0.2"))], "v", "tax_rounding")

    def test_a_line_that_is_not_a_number_or_in_another_currency_is_named(self):
        self.refused(self.lines_fig([{"id": "a", "qty": "3", "price": "9.99", "currency": "GBP"}, {"id": "b", "qty": "two", "price": "1", "currency": "GBP"}]), "b", "qty")
        self.refused(self.lines_fig([{"id": "a", "qty": "3", "price": "9.99", "currency": "GBP"}, {"id": "b", "qty": "2", "price": "1", "currency": "EUR"}]), "b", "EUR")
        self.refused(self.lines_fig([{"id": "a", "qty": "3", "price": "9.99", "currency": "GBP"}, {"id": "b", "qty": "2", "currency": "GBP"}]), "b", "price")

    def lines_fig(self, rows):
        self.source("inv", rows)
        return [figure("v", "lines", source="inv", quantity="qty", price="price", unit="GBP", part="net")]

    def test_an_empty_invoice_is_zero(self):
        self.source("inv", [{"id": "a", "qty": "1", "price": "1", "currency": "GBP", "status": "open"}])
        fig = figure("v", "lines", source="inv", quantity="qty", price="price", unit="GBP", part="net", where=[{"field": "status", "equals": "void"}])
        self.assertEqual(self.value([fig])[0], "0.00")


class ExactOperands(Base):
    """A derived figure works from the unrounded operands; only what is shown is rounded. Worked out by hand:
    0.004 of 0.010 is 40 percent (the shown 0.00 and 0.01 would give 0), 0.014 - 0.006 is 0.008 (the shown 0.01 - 0.01 would give 0.00), and 5.004 is above a band that ends at 5."""

    def two(self, a, b):
        self.source("x", [{"id": "a", "n": a}, {"id": "b", "n": b}])
        one = lambda name, ident: figure(name, "sum", source="x", field="n", unit="units", where=[{"field": "id", "equals": ident}])  # noqa: E731
        return [one("p", "a"), one("w", "b")]

    def test_a_share_is_worked_out_from_the_unrounded_operands(self):
        self.assertEqual(self.value([*self.two("0.004", "0.010"), figure("s", "share", of=["p", "w"])]), ("40.00", "percent"))

    def test_a_difference_is_worked_out_from_the_unrounded_operands(self):
        self.assertEqual(self.value([*self.two("0.014", "0.006"), figure("d", "difference", of=["p", "w"])])[0], "0.01")

    def test_a_colour_compares_the_unrounded_value_with_the_band(self):
        bands = [{"up_to": "5", "colour": "green"}, {"colour": "amber"}]
        self.assertEqual(self.value([*self.two("5.004", "1"), figure("c", "colour", of=["p"], policy=self.rule("bands", bands, unit="units"))])[0], "amber")  # shown as 5.00, which is not above 5

    def test_a_figure_made_from_a_derived_figure_keeps_the_exact_value(self):
        # 0.014 - 0.010 = 0.004 (shown as 0.00), and 0.004 of 0.010 is 40 percent
        self.assertEqual(self.value([*self.two("0.014", "0.010"), figure("d", "difference", of=["p", "w"]), figure("s", "share", of=["d", "w"])])[0], "40.00")


class UnitsAreChecked(Base):
    """Which column is a currency and which another unit is stated by the SOURCE (`currency_field`, `unit_field`, each optional, never one column for both). The plan cannot name them."""

    PLAIN = ("rows", "entries", "people", "items", "points", "percent", "days", "hours", "minutes", "seconds", "units", "orders", "devices", "cases")

    def test_a_plain_unit_from_the_short_list_needs_no_evidence_from_a_source_that_states_nothing(self):
        self.source("m", [{"id": "a", "amount": "1"}], money=False)
        for unit in self.PLAIN:
            with self.subTest(unit=unit):
                (self.control / "sources" / "figures.json").unlink(missing_ok=True)
                self.assertEqual(self.value([figure("t", "sum", source="m", field="amount", unit=unit)])[1], unit)

    def test_a_unit_that_is_not_plain_from_a_source_that_states_neither_column_is_refused(self):
        self.source("m", [{"id": "a", "amount": "1.00", "currency": "GBP", "uom": "kg"}], money=False)
        for unit in ("GBP", "kg", "blorps", "£", "pounds sterling", "gbp"):
            with self.subTest(unit=unit):
                for op in ("sum", "min", "max"):
                    self.refused([figure("t", op, source="m", field="amount", unit=unit)], "t", "states")
                self.refused([figure("t", "lines", source="m", quantity="amount", price="amount", unit=unit, part="net")], "t", "states")

    def test_a_source_that_states_its_currency_column_makes_every_amount_figure_a_three_letter_code_checked_on_every_row(self):
        self.source("m", [{"id": "a", "amount": "1.00"}, {"id": "b", "amount": "2.00"}], money=True)  # states currency_field, each row GBP
        self.assertEqual(self.value([figure("t", "sum", source="m", field="amount", unit="GBP")]), ("3.00", "GBP"))
        for unit in ("£", "gbp", "pounds sterling", "kg", "items", "points", "GB", "GBPS"):
            with self.subTest(unit=unit):
                (self.control / "sources" / "figures.json").unlink(missing_ok=True)
                self.refused([figure("t", "sum", source="m", field="amount", unit=unit)], "t", "three-letter code")
        self.refused([figure("t", "sum", source="m", field="amount", unit="EUR")], "a", "GBP", "EUR")  # every row used must have the unit that the figure says

    def test_a_euro_row_in_a_pound_figure_is_refused_by_name(self):
        self.source("m", [{"id": "a", "amount": "1.00", "currency": "GBP"}, {"id": "b", "amount": "2.00", "currency": "EUR"}])
        self.refused([figure("t", "sum", source="m", field="amount", unit="GBP")], "b", "EUR")
        self.refused([figure("t", "lines", source="m", quantity="amount", price="amount", unit="GBP", part="net")], "b", "EUR")
        self.assertEqual(self.value([figure("t", "sum", source="m", field="amount", unit="GBP", where=[{"field": "id", "equals": "a"}])])[0], "1.00")  # the euro row is left out

    def test_a_row_that_lacks_the_currency_column_is_named(self):
        self.source("m", [{"id": "a", "amount": "1.00", "currency": "GBP"}, {"id": "b", "amount": "2.00"}], money=False, currency_field="currency")
        self.refused([figure("t", "sum", source="m", field="amount", unit="GBP")], "b", "currency")

    def test_another_unit_that_the_source_states_is_checked_on_every_row(self):
        self.source("w", [{"id": "a", "weight": "1.5", "uom": "kg"}, {"id": "b", "weight": "1500", "uom": "g"}], money=False, unit_field="uom")
        self.refused([figure("t", "sum", source="w", field="weight", unit="kg")], "b", "g", "kg")
        self.assertEqual(self.value([figure("t", "sum", source="w", field="weight", unit="kg", where=[{"field": "id", "equals": "a"}])])[0], "1.50")

    def test_a_source_that_states_both_columns_uses_the_right_one_for_a_code_and_the_other_for_the_rest(self):
        self.source("m", [{"id": "a", "amount": "1.00", "weight": "2", "currency": "GBP", "uom": "kg"}], money=False, currency_field="currency", unit_field="uom")
        self.assertEqual(self.value([figure("t", "sum", source="m", field="amount", unit="GBP")])[0], "1.00")
        (self.control / "sources" / "figures.json").unlink()
        self.assertEqual(self.value([figure("t", "sum", source="m", field="weight", unit="kg")])[0], "2.00")
        (self.control / "sources" / "figures.json").unlink()
        self.refused([figure("t", "sum", source="m", field="weight", unit="g")], "a", "uom")  # the row says kg

    def test_one_column_cannot_be_both_the_currency_and_the_unit(self):
        self.source("m", [{"id": "a", "amount": "1", "ccy": "INR"}, {"id": "b", "amount": "2", "ccy": "INR"}], money=False, currency_field="ccy", unit_field="ccy")
        self.refused([figure("t", "sum", source="m", field="amount", unit="INR")], "m", "ccy")
        self.refused([figure("t", "sum", source="m", field="amount", unit="rupees")], "m", "ccy")

    def test_the_plan_cannot_name_the_currency_or_the_unit_column(self):
        self.source("m", [{"id": "a", "amount": "1.00"}])
        for key in ("currency_field", "unit_field", "record_unit"):
            with self.subTest(key=key):
                self.refused([figure("t", "sum", source="m", field="amount", unit="GBP", **{key: "currency"})], "t", key)

    def test_the_same_column_in_two_roles_of_one_plan_cannot_be_written(self):
        # the review's case: one column as the currency in one figure and as another unit in a second. The source states each role once, so the plan cannot say either.
        self.source("m", [{"id": "a", "amount": "1", "ccy": "INR"}, {"id": "b", "amount": "2", "ccy": "rupees"}], money=False, currency_field="ccy")
        both = [figure("one", "sum", source="m", field="amount", unit="INR", where=[{"field": "id", "equals": "a"}]),
                figure("two", "sum", source="m", field="amount", unit="rupees", where=[{"field": "id", "equals": "b"}])]
        self.refused(both, "two", "three-letter code")
        self.refused(list(reversed(both)), "two", "three-letter code")

    def test_a_count_or_a_score_has_a_plain_unit_whatever_the_source_states(self):
        self.source("m", [{"id": "a", "amount": "1"}])
        for op in (figure("n", "count", source="m", unit="GBP"), figure("n", "count", source="m", unit="kg"), figure("n", "score", source="m", policy=self.rule("weights", {"amount": "1"}), unit="GBP")):
            with self.subTest(op=op["op"], unit=op["unit"]):
                self.refused([op], "n", "unit")

    def test_a_column_name_that_the_source_states_must_be_a_plain_field_name(self):
        for bad in ("", "a|b", "a\nb", 7, ["currency"]):
            with self.subTest(bad=bad):
                self.source("m", [{"id": "a", "amount": "1"}], money=False, currency_field=bad)
                self.refused([figure("t", "sum", source="m", field="amount", unit="GBP")], "m", "currency_field")

    def test_a_unit_that_is_plain_over_a_money_source_is_refused(self):
        self.source("m", [{"id": "a", "amount": "1.00"}], money=True)
        self.refused([figure("t", "sum", source="m", field="amount", unit="points")], "t", "three-letter code")


class RowsBehindDerivedFigures(Base):
    """The rows behind a derived figure are the union of the rows of all its operands; what is left out is the rest of each source, and a row that one operand uses is never left out."""

    def test_a_row_that_one_operand_uses_is_not_left_out_of_the_difference(self):
        # the review's case: three rows; the first figure uses the first row, the second the second; the third row is the only one left out
        self.source("sales", [{"id": f"r{i}", "amount": "1", "customer": f"C-{i}"} for i in range(3)], money=False, person_field="customer")
        one = lambda name, ident: figure(name, "sum", source="sales", field="amount", unit="units", where=[{"field": "id", "equals": ident}])  # noqa: E731
        self.assertEqual(self.value([one("a", "r0"), one("b", "r1"), figure("d", "difference", of=["a", "b"]), figure("g", "smallest-group", of="d")]), ("2", "people"))
        entry = self.sheet()["figures"][-1]
        self.assertEqual((entry["rows_used"], entry["rows_left_out"], entry["left_out"]), (2, 1, ["r2"]))

    def test_the_union_of_overlapping_operands_counts_each_row_once(self):
        self.source("sales", [{"id": f"r{i}", "k": "x" if i < 2 else "y", "amount": "1", "customer": f"C-{i}"} for i in range(4)], money=False, person_field="customer")
        every = figure("all", "sum", source="sales", field="amount", unit="units")
        some = figure("some", "sum", source="sales", field="amount", unit="units", where=[{"field": "k", "equals": "x"}])
        self.value([every, some, figure("s", "share", of=["some", "all"]), figure("g", "smallest-group", of="s")])
        entry = self.sheet()["figures"][-1]
        self.assertEqual((entry["value"], entry["rows_used"], entry["rows_left_out"], entry["left_out"]), ("4", 4, 0, []))

    def test_a_group_figure_that_is_an_operand_keeps_the_rows_behind_it(self):
        self.source("east", [{"id": "e1", "who": "Ann"}], person_field="who")
        self.source("west", [{"id": "w1", "who": "Ben"}], person_field="who")
        self.assertEqual(self.make([figure("n", "count", source="east"), figure("g", "smallest-group", of="n"), figure("w", "count", source="west", distinct="who", unit="people"),
                                    figure("d", "difference", of=["g", "w"], places=0), figure("behind", "smallest-group", of="d")])[0], 0)
        found = {f["name"]: f for f in self.sheet()["figures"]}
        self.assertEqual((found["d"]["value"], found["behind"]["value"]), ("0", "2"))
        self.assertEqual([s["name"] for s in found["behind"]["sources"]], ["east", "west"])

    def test_a_source_of_which_no_row_was_selected_stays_with_its_revision_and_its_rows_left_out(self):
        self.source("east", [{"id": "e1", "who": "Ann", "state": "open"}], person_field="who")
        self.source("west", [{"id": "w1", "who": "Ben", "state": "shut"}], revision="r7")  # it names no person field, and no row of it counts
        self.assertEqual(self.make([figure(n, "count", source=s, where=[{"field": "state", "equals": "open"}]) for n, s in (("a", "east"), ("b", "west"))]
                                   + [figure("d", "difference", of=["a", "b"]), figure("g", "smallest-group", of="d")])[0], 0)
        g = self.sheet()["figures"][-1]
        self.assertEqual((g["value"], g["rows_used"], g["rows_left_out"], g["left_out"]), ("1", 1, 1, ["west:w1"]))
        self.assertEqual(g["sources"], [{"name": "east", "revision": "r1"}, {"name": "west", "revision": "r7"}])

    def test_for_random_chains_of_figures_each_group_covers_all_rows_and_sources_behind_it(self):
        """The rows behind a figure are worked out a second time here, for any chain of counts, differences and groups, with filters that may select nothing."""
        import random
        rnd = random.Random(20261228)
        nested = empty = 0
        for turn in range(60):
            rows = {}
            for s in ("east", "west", "north"):
                rows[s] = [{"id": f"r{i}", "who": rnd.choice(["Ann", "Ben", "Cid", "Dee"]), "state": rnd.choice(["open", "shut", "held"])} for i in range(rnd.randint(1, 4))]
                (self.control / "sources" / f"{s}.json").unlink(missing_ok=True)
                self.source(s, rows[s], person_field="who")
            plan, behind, groups = [], {}, set()
            for i in range(9):
                name, op = f"f{i}", rnd.choice(["count", "count", "difference", "smallest-group"]) if i > 1 else "count"
                if op == "count":
                    s, state = rnd.choice(sorted(rows)), rnd.choice(["open", "shut", "held"])
                    plan.append(figure(name, "count", source=s, unit="people", where=[{"field": "state", "equals": state}]))
                    behind[name] = ({s}, {(s, r["id"]) for r in rows[s] if r["state"] == state})
                    empty += not behind[name][1]
                    continue
                of = rnd.sample(sorted(behind), 2) if op == "difference" else [rnd.choice(sorted(behind))]
                sources, used = set().union(*(behind[n][0] for n in of)), set().union(*(behind[n][1] for n in of))
                if op == "smallest-group":
                    if not used:
                        continue  # nobody to protect: refused, and tested by itself
                    groups.add(name)
                nested += bool(groups & set(of))
                plan.append(figure(name, op, of=of if op == "difference" else of[0], **({"places": 0} if op == "difference" else {})))
                behind[name] = (sources, used)
            code, out = self.make(plan, id=f"figures-t{turn}")
            self.assertEqual(code, 0, out)
            for f in self.sheet(f"figures-t{turn}")["figures"]:
                sources, used = behind[f["name"]]
                self.assertEqual({s["name"] for s in f["sources"]}, sources, (turn, f["name"]))
                if f["name"] in groups:
                    who = {r["who"] for s in sources for r in rows[s] if (s, r["id"]) in used}
                    every = {(s, r["id"]) for s in sources for r in rows[s]}
                    left = {tuple(i.split(":")) if ":" in i else (min(sources), i) for i in f["left_out"]}
                    self.assertEqual((f["value"], f["rows_used"], f["rows_left_out"], left), (str(len(who)), len(used), len(every - used), every - used), (turn, f["name"]))
        self.assertGreater(min(nested, empty), 20)  # both cases really occur

    def test_for_random_small_plans_the_rows_used_and_left_out_fit_each_other_and_the_operands(self):
        import random
        rnd = random.Random(20261227)
        for trial in range(40):
            rows = [{"id": f"r{i}", "k": rnd.choice("abc"), "amount": str(rnd.randint(1, 9)), "customer": f"C-{rnd.randint(1, 4)}"} for i in range(rnd.randint(1, 7))]
            self.source("sales", rows, money=False, person_field="customer")
            (self.control / "sources" / "figures.json").unlink(missing_ok=True)
            figs, uses = [], {}
            for j in range(rnd.randint(2, 4)):  # sums over a random filter
                ks = rnd.choice([None, "a", "b", "c"])
                figs.append(figure(f"s{j}", "sum", source="sales", field="amount", unit="units", **({"where": [{"field": "k", "equals": ks}]} if ks else {})))
                uses[f"s{j}"] = {r["id"] for r in rows if ks is None or r["k"] == ks}
            a, b = rnd.sample(range(len(figs)), 2) if len(figs) > 1 else (0, 0)
            figs.append(figure("d", "difference", of=[f"s{a}", f"s{b}"]))
            uses["d"] = uses[f"s{a}"] | uses[f"s{b}"]
            figs.append(figure("g", "smallest-group", of="d"))
            code, out = self.make(figs)
            if code != 0:  # a plan that rests on no row at all is refused, as it should be
                self.assertIn("no rows", out, (trial, out))
                continue
            for entry in self.sheet()["figures"]:
                if entry["name"] in ("g",):
                    expected = uses["d"]
                    self.assertEqual(entry["rows_used"], len(expected), (trial, entry))
                    self.assertEqual(sorted(entry["left_out"]), sorted(r["id"] for r in rows if r["id"] not in expected), (trial, entry))
                if entry["name"].startswith("s"):
                    expected = uses[entry["name"]]
                    self.assertEqual((entry["rows_used"], entry["rows_left_out"]), (len(expected), len(rows) - len(expected)), (trial, entry))
                    self.assertFalse(expected & set(entry["left_out"]), (trial, entry))
                if entry["rows_used"] or entry["rows_left_out"]:
                    self.assertEqual(entry["rows_used"] + entry["rows_left_out"], len(rows), (trial, entry))  # every row is used or left out, once


class SeveralSources(Base):
    """The sources of a figure are data in the sheet (a list of name and revision); the display text is made from them, and every check reads the data."""

    def two(self):
        self.source("a", [{"id": "a1", "n": "5", "customer": "C-1"}, {"id": "a2", "n": "2", "customer": "C-2"}], money=False, person_field="customer", revision="ra")
        self.source("b", [{"id": "b1", "n": "3", "customer": "C-3"}], money=False, person_field="customer", revision="rb")
        return [figure("sa", "sum", source="a", field="n", unit="units"), figure("sb", "sum", source="b", field="n", unit="units"), figure("d", "difference", of=["sa", "sb"]),
                figure("g", "smallest-group", of="d")]

    def test_a_figure_from_two_sources_names_both_as_data(self):
        self.assertEqual(self.value(self.two()), ("3", "people"))
        entries = {e["name"]: e for e in self.sheet()["figures"]}
        for name in ("d", "g"):
            self.assertEqual(entries[name]["sources"], [{"name": "a", "revision": "ra"}, {"name": "b", "revision": "rb"}], name)
        self.assertEqual(entries["sa"]["sources"], [{"name": "a", "revision": "ra"}])
        self.assertEqual((entries["g"]["rows_used"], entries["g"]["rows_left_out"]), (3, 0))

    def test_the_displayed_text_is_made_from_the_data(self):
        code, out = self.make(self.two())
        self.assertIn("d | 4.00 units | difference: sa minus sb | sources a revision ra, b revision rb | rows used 0, left out 0", out)
        line = next(x for x in out.splitlines() if x.startswith("g | "))
        self.assertIn("| sources a revision ra, b revision rb | rows used 3, left out 0", line)

    def test_a_source_that_moved_is_found_for_a_derived_figure_too(self):
        self.assertEqual(self.make(self.two())[0], 0)
        self.source("b", [{"id": "b1", "n": "3", "customer": "C-3"}], money=False, person_field="customer", revision="rb2")
        code, out = run("check", "--control", self.control, "--id", "figures")
        self.assertEqual(code, 1, out)
        self.assertIn("figure d: the source b was at revision rb and is now at rb2", out)
        self.assertIn("figure g: the source b was at revision rb and is now at rb2", out)

    def test_the_route_must_rely_on_every_source_by_name(self):
        import importlib.util
        sys.path.insert(0, str(TOOL.parent))
        spec = importlib.util.spec_from_file_location("figures_under_test_3", TOOL)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.assertEqual(self.make(self.two())[0], 0)
        entries = self.sheet()["figures"]
        self.assertEqual(module.route_missing(entries, ["a", "b", "figures"]), [])
        self.assertEqual(module.route_missing(entries, ["a", "figures"]), ["b"])  # one undeclared among them, named
        self.assertEqual(module.route_missing(entries, ["a", "b"]), ["figures"])


class TheBusinessDecidesItsValues(Base):
    """A tax rate, a deadline, a working calendar, colour bands and score weights are decided by the business, so a plan (written by the carrier or an agent) names a row of a source
    record that holds them and cannot state them. The sheet shows the row, who confirmed it, and the record with its revision."""

    ROWS = [{"id": "a", "qty": "3", "price": "10.00", "currency": "GBP", "taxed": "2030-01-01"}]

    def tax(self, ref, rows=None, **more):
        self.source("inv", rows or self.ROWS)
        return figure("v", "lines", source="inv", quantity="qty", price="price", unit="GBP", part="tax", policy=ref, **more)

    def test_the_old_spellings_are_refused_and_say_where_the_value_belongs(self):
        self.source("inv", self.ROWS)
        self.source("ideas", [{"id": "i1", "reach": "8"}])
        self.source("deals", [{"id": "d1", "start": "2026-12-18"}])
        where = [{"field": "id", "equals": "i1"}]
        base = dict(source="inv", quantity="qty", price="price", unit="GBP", part="tax")
        old = [(figure("v", "lines", **base, rate="0.20"), "rate", "rate"),
               (figure("v", "deadline", source="inv", field="qty", deadline="2030-01-01T00:00:00Z"), "deadline", "instant"),
               (figure("v", "date", source="deals", field="start", add={"working-days": 1}, weekend=["saturday", "sunday"], holidays=[]), "weekend", "calendar"),
               (figure("v", "date", source="deals", field="start", add={"working-days": 1}, holidays=[]), "holidays", "calendar"),
               (figure("v", "score", source="ideas", where=where, weights={"reach": "1"}), "weights", "weights"),
               (figure("v", "colour", of=["x"], bands=[{"up_to": "1", "colour": "a"}, {"colour": "b"}]), "bands", "bands")]
        for fig, key, kind in old:
            with self.subTest(key=key):
                code, out = self.make([figure("x", "count", source="inv"), fig])
                self.assertEqual(code, 1, out)
                self.assertIn(f"{key} is a value that the business decides", out)
                self.assertIn(f"type {kind}", out)
                self.assertIn("policy", out)
                self.assertFalse((self.control / "sources" / "figures.json").exists())

    def test_an_age_is_always_taken_at_the_time_of_the_sheet(self):
        self.source("events", [{"id": "e1", "created": "2030-01-01T06:00:00Z"}])
        self.refused([figure("age", "age", source="events", field="created", **{"in": "hours"}, at="2030-01-01T07:00:00Z")], "age", "time of the sheet")

    def test_a_tax_rate_from_a_row_is_used_and_the_sheet_names_the_row_who_confirmed_it_and_the_revision(self):
        ref = self.rule("rate", "0.20", confirmed_by="the finance owner", row="standard-rate")
        self.assertEqual(self.value([self.tax(ref)]), ("6.00", "GBP"))  # 3 x 10.00 = 30.00, at 20 percent 6.00
        entry = self.sheet()["figures"][0]
        self.assertEqual(entry["sources"], [{"name": "inv", "revision": "r1"}, {"name": "policy", "revision": "p1"}])
        self.assertIn("row standard-rate of policy, confirmed by the finance owner", entry["operation"])
        self.assertIn("tax at 0.20", entry["operation"])
        self.assertIn("rate validity checked against the date in taxed", entry["operation"])  # which date decided is on the sheet, so that a reviewer can check it against the business's rule

    def test_a_row_of_the_wrong_type_or_without_a_confirmation_or_with_a_value_that_is_not_that_type_is_refused(self):
        self.refused([self.tax(self.rule("instant", "2030-01-01T00:00:00Z"))], "v", "type 'instant'", "needs a row of type rate")
        self.refused([self.tax(self.rule("rate", "0.20", confirmed_by=""))], "v", "confirmed_by")
        self.refused([self.tax(self.rule("rate", "0.20", confirmed_by="a | b"))], "v", "confirmed_by")
        for bad in ("a fifth", 0.2, None, "1e-1"):
            with self.subTest(bad=bad):
                self.refused([self.tax(self.rule("rate", bad))], "v", "not a valid rate")
        self.refused([self.tax({"source": "policy", "row": "nothing"})], "v", "no row 'nothing'")

    def test_the_plan_names_a_row_and_nothing_else(self):
        for bad in ("standard-rate", {"source": "policy"}, {"source": "policy", "row": "r", "value": "0.2"}, {"source": "../policy", "row": "r"}, {"source": "policy", "row": ""}):
            with self.subTest(bad=bad):
                self.refused([self.tax(bad)], "v", "policy is {source, row}")

    def test_a_record_with_a_doubled_row_cannot_hold_the_business_values(self):
        ref = self.rule("rate", "0.20", row="standard-rate")
        self.source("policy", [*self.policy_rows, dict(self.policy_rows[0])], money=False, revision="p1")
        self.refused([self.tax(ref)], "v", "standard-rate appears twice")

    def test_a_deadline_and_a_calendar_and_weights_and_bands_come_from_rows_too(self):
        self.source("ev", [{"id": "e", "at": "2030-01-01T08:59:59Z"}], money=False)
        fig = figure("d", "deadline", source="ev", field="at", policy=self.rule("instant", "2030-01-01T09:00:00Z", row="cutoff"), where=[{"field": "id", "equals": "e"}])
        self.assertEqual(self.value([fig])[0], "before")
        self.assertIn("(Europe/London; row cutoff of policy, confirmed by the finance owner)", self.sheet()["figures"][-1]["operation"])
        (self.control / "sources" / "figures.json").unlink()
        self.refused([figure("d", "deadline", source="ev", field="at", policy=self.rule("instant", "tomorrow"), where=[{"field": "id", "equals": "e"}])], "d", "not a valid instant")

    def test_a_colour_names_its_bands_row_and_record(self):
        self.source("late", [{"id": "d", "days": "5"}])
        bands = self.rule("bands", [{"up_to": "5", "colour": "green"}, {"colour": "red"}], row="late-bands", unit="days")
        self.assertEqual(self.value([figure("x", "sum", source="late", field="days", unit="days"), figure("c", "colour", of=["x"], policy=bands)]), ("green", "colour"))
        entry = self.sheet()["figures"][-1]
        self.assertEqual(entry["sources"], [{"name": "late", "revision": "r1"}, {"name": "policy", "revision": "p1"}])
        self.assertIn("row late-bands of policy, confirmed by the finance owner", entry["operation"])

    def test_the_policy_record_is_a_source_of_the_route_like_any_other(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("figures_under_test_4", TOOL)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.assertEqual(self.make([self.tax(self.rule("rate", "0.20"))])[0], 0)
        entries = self.sheet()["figures"]
        self.assertEqual(module.route_missing(entries, ["inv", "policy", "figures"]), [])
        self.assertEqual(module.route_missing(entries, ["inv", "figures"]), ["policy"])

    def test_a_record_that_states_another_zone_than_the_plan_is_refused_for_every_value_it_holds(self):
        self.source("ev", [{"id": "e", "at": "2030-01-01T08:59:59Z"}], money=False)
        where = [{"field": "id", "equals": "e"}]
        self.policy_more = {"zone": "Europe/Paris"}
        self.refused([figure("d", "deadline", source="ev", field="at", policy=self.rule("instant", "2030-01-01T09:00:00Z"), where=where)], "d", "policy", "Europe/Paris", "Europe/London")
        self.refused([self.tax(self.rule("rate", "0.20"))], "v", "Europe/Paris")
        self.policy_more = {"zone": "Europe/London"}
        self.assertEqual(self.value([figure("d", "deadline", source="ev", field="at", policy=self.rule("instant", "2030-01-01T09:00:00Z"), where=where)])[0], "before")

    def test_a_deadline_without_an_offset_needs_the_zone_from_the_business_and_not_from_the_plan(self):
        self.source("ev", [{"id": "e", "at": "2030-01-01T08:59:59Z"}], money=False)
        where = [{"field": "id", "equals": "e"}]
        local = lambda: [figure("d", "deadline", source="ev", field="at", policy=self.rule("instant", "2030-01-01 09:00:00"), where=where)]  # noqa: E731
        self.refused(local(), "d", "no offset", "states no zone")
        for given in ("2030-01-01T09:00:00Z", "2030-01-01T10:00:00+01:00"):
            with self.subTest(given=given):
                self.assertEqual(self.value([figure("d", "deadline", source="ev", field="at", policy=self.rule("instant", given), where=where)])[0], "before")
                (self.control / "sources" / "figures.json").unlink()
        self.policy_more = {"zone": "Europe/London"}
        self.assertEqual(self.value(local())[0], "before")

    def test_bands_state_their_unit_and_it_is_the_unit_of_every_figure_they_band(self):
        self.source("late", [{"id": "d", "days": "5"}, {"id": "e", "n": "1"}], money=False)
        bands = [{"up_to": "5", "colour": "green"}, {"colour": "red"}]
        days = figure("x", "sum", source="late", field="days", unit="days", where=[{"field": "id", "equals": "d"}])
        self.refused([days, figure("c", "colour", of=["x"], policy=self.rule("bands", bands))], "c", "bands in the unit None", "days")  # no unit stated
        self.refused([days, figure("c", "colour", of=["x"], policy=self.rule("bands", bands, unit="hours"))], "c", "'hours'", "days")  # another unit
        units = figure("y", "sum", source="late", field="n", unit="units", where=[{"field": "id", "equals": "e"}])
        self.refused([days, units, figure("c", "colour", of=["x", "y"], policy=self.rule("bands", bands, unit="days"))], "c", "days", "units")  # one input in another unit
        self.assertEqual(self.value([days, figure("c", "colour", of=["x"], policy=self.rule("bands", bands, unit="days"))])[0], "green")

    def test_a_rate_is_from_zero_up_to_but_not_including_one(self):
        for bad in ("20", "1", "1.5", "-0.1"):
            with self.subTest(bad=bad):
                self.refused([self.tax(self.rule("rate", bad))], "v", "20 percent is 0.20")
        for good, want in (("0", "0.0000"), ("0.9999", "29.9970")):  # 3 x 10.00 = 30.00 at the rate
            with self.subTest(good=good):
                (self.control / "sources" / "figures.json").unlink(missing_ok=True)
                fig = self.tax(self.rule("rate", good))
                self.source("inv", self.ROWS, places=4)  # the source states the places
                self.assertEqual(self.value([fig])[0], want)

    def test_the_business_rate_is_checked_when_it_is_read_even_if_no_line_is_selected(self):
        none = [{"field": "taxed", "equals": "1999-01-01"}]
        for bad in ("20", "1", "-0.1"):
            with self.subTest(bad=bad):
                self.refused([{**self.tax(self.rule("rate", bad)), "where": none}], "v", "20 percent is 0.20")
        self.assertEqual(self.value([{**self.tax(self.rule("rate", "0.20")), "where": none}])[0], "0.00")  # nothing selected at a good rate is zero

    def test_a_row_of_the_business_with_a_field_that_its_type_does_not_use_is_refused_and_not_ignored(self):
        self.source("ev", [{"id": "e", "at": "2030-01-01T06:00:00Z"}])
        self.source("inv", self.ROWS)
        deadline = lambda policy: figure("d", "deadline", source="ev", field="at", policy=policy)
        self.refused([deadline(self.rule("instant", "2030-01-01T08:00:00Z", valid_from="2024-01-01", valid_to="2024-12-31"))], "d", "valid_from", "instant")
        self.refused([deadline(self.rule("instant", "2030-01-01T08:00:00Z", unit="days"))], "d", "unit", "instant")
        self.refused([self.tax(self.rule("rate", "0.20", unit="percent"))], "v", "unit", "rate")
        ref = self.rule("rate", "0.20")
        self.policy_rows[-1]["valid_until"] = "2029-12-31"  # misspelled: ignored, the rate would never end
        self.source("policy", self.policy_rows, money=False, revision="p1")
        self.refused([self.tax(ref)], "v", "valid_until")
        del self.policy_rows[-1]["valid_until"]
        self.policy_rows[-1]["note"] = "agreed at the yearly review"  # the one field for people
        self.source("policy", self.policy_rows, money=False, revision="p1")
        self.assertEqual(self.value([self.tax(ref)])[0], "6.00")

    def test_a_rate_states_from_when_it_is_valid_and_a_line_outside_that_is_refused_by_name_with_both_dates(self):
        self.refused([self.tax(self.rule("rate", "0.20", valid_to="2029-12-31"))], "v", "row a", "taxed 2030-01-01", "valid from 2000-01-01 to 2029-12-31")  # the line is after the last day
        self.refused([self.tax(self.rule("rate", "0.20", valid_from="2030-01-02"))], "v", "row a", "2030-01-01", "valid from 2030-01-02")  # and before the first
        self.assertEqual(self.value([self.tax(self.rule("rate", "0.20", valid_from="2030-01-01", valid_to="2030-01-01"))]), ("6.00", "GBP"))  # both ends belong to it
        entry = self.sheet()["figures"][0]
        self.assertIn("valid from 2030-01-01 to 2030-01-01", entry["operation"])  # the reviewer sees the validity beside the row

    def test_the_date_of_a_line_is_a_plain_date_and_the_rate_row_has_valid_dates(self):
        for bad in ("2030-01-01T00:00:00Z", "tomorrow", "", None):
            with self.subTest(bad=bad):
                self.refused([self.tax(self.rule("rate", "0.20"), rows=[{**self.ROWS[0], "taxed": bad}])], "v", "row a", "tax date")
        for kw in ({"valid_from": "yesterday"}, {"valid_to": "2030-13-01"}, {"valid_from": "2030-02-01", "valid_to": "2030-01-01"}):
            with self.subTest(kw=kw):
                self.refused([self.tax(self.rule("rate", "0.20", **kw))], "v", "valid")
        self.refused([self.tax(self.rule("rate", "0.20", valid_from="2030-02-01", valid_to="2030-01-01"))], "v", "ends before it begins")
        self.rule("rate", "0.20", row="no-start")
        next(r for r in self.policy_rows if r["id"] == "no-start").pop("valid_from")
        self.source("policy", self.policy_rows, money=False, revision="p1")
        self.refused([self.tax({"source": "policy", "row": "no-start"})], "v", "a rate states valid_from")

    def test_the_tax_date_field_and_the_rounding_are_in_the_rate_row_and_a_plan_cannot_state_them(self):
        self.source("inv", self.ROWS)
        base = dict(source="inv", quantity="qty", price="price", unit="GBP", part="tax")
        self.refused([figure("v", "lines", **base, policy=self.rule("rate", "0.20"), date_field="taxed")], "v", "date_field is a value that the business decides", "type rate")
        self.refused([figure("v", "lines", **base, rate_field="rate", rounding_policy=self.rule("rounding", "total"), date_field="taxed")], "v", "date_field is a value that the business decides")
        self.refused([figure("v", "lines", **base, policy=self.rule("rate", "0.20"), tax_rounding="total")], "v", "tax_rounding is a rule that the business decides")
        for bad in ({"date_field": None}, {"date_field": ""}, {"date_field": ["taxed"]}, {"rounding": "sometimes"}, {"rounding": None}, {"rounding": ["total"]}, {"rounding": "Total"}):
            with self.subTest(bad=bad):
                self.rule("rate", "0.20", row="r")
                next(r for r in self.policy_rows if r["id"] == "r").update(bad)
                self.source("policy", self.policy_rows, money=False, revision="p1")
                self.refused([figure("v", "lines", **base, policy={"source": "policy", "row": "r"})], "v", "date_field", "rounding")
        self.rule("rate", "0.20", row="r")
        next(r for r in self.policy_rows if r["id"] == "r").pop("rounding")
        self.source("policy", self.policy_rows, money=False, revision="p1")
        self.refused([figure("v", "lines", **base, policy={"source": "policy", "row": "r"})], "v", "no rounding")

    def test_an_invoice_across_a_change_of_rate_is_two_figures_with_filters_or_one_with_a_rate_per_row(self):
        rows = [{"id": "a", "qty": "1", "price": "100.00", "currency": "GBP", "taxed": "2030-03-31", "regime": "old", "rate": "0.20"},
                {"id": "b", "qty": "1", "price": "100.00", "currency": "GBP", "taxed": "2030-04-01", "regime": "new", "rate": "0.25"}]
        old = self.rule("rate", "0.20", row="old-rate", valid_to="2030-03-31")
        new = self.rule("rate", "0.25", row="new-rate", valid_from="2030-04-01")
        self.source("inv", rows)
        kw = dict(source="inv", quantity="qty", price="price", unit="GBP", part="tax")
        figs = [figure("old", "lines", **kw, policy=old, where=[{"field": "regime", "equals": "old"}]), figure("new", "lines", **kw, policy=new, where=[{"field": "regime", "equals": "new"}])]
        self.assertEqual(self.make(figs)[0], 0)
        self.assertEqual([f["value"] for f in self.sheet()["figures"]], ["20.00", "25.00"])  # 100.00 at 20 percent, and 100.00 at 25 percent
        (self.control / "sources" / "figures.json").unlink()
        self.assertEqual(self.value([figure("all", "lines", source="inv", quantity="qty", price="price", unit="GBP", part="tax", rounding_policy=self.rule("rounding", "total"), rate_field="rate")])[0], "45.00")
        (self.control / "sources" / "figures.json").unlink()
        pairs = [figure("net-old", "lines", part="net", source="inv", quantity="qty", price="price", unit="GBP", where=[{"field": "regime", "equals": "old"}]),
                 figure("net-new", "lines", part="net", source="inv", quantity="qty", price="price", unit="GBP", where=[{"field": "regime", "equals": "new"}])]
        self.assertEqual(self.make([pairs[0], figs[0], pairs[1], figs[1], figure("gross", "gross", of=["net-old", "old", "net-new", "new"])])[0], 0)
        self.assertEqual(self.sheet()["figures"][-1]["value"], "245.00")  # 100.00 + 20.00 and 100.00 + 25.00: one invoice across a change of rate, two pairs
        (self.control / "sources" / "figures.json").unlink()
        one = figure("one", "lines", **kw, policy=old)  # the wrong row for the line of April: refused, and the line is named
        self.refused([one], "one", "row b", "2030-04-01", "to 2030-03-31")

    def test_bands_and_weights_must_be_valid_on_the_day_of_the_sheet_and_a_calendar_on_every_day_it_passes_through(self):
        self.source("ideas", [{"id": "i1", "reach": "8"}], money=False)
        where = [{"field": "id", "equals": "i1"}]
        for kw, ok in (({"valid_to": "2029-12-31"}, False), ({"valid_from": "2030-01-02"}, False), ({"valid_from": "2030-01-01", "valid_to": "2030-01-01"}, True)):
            with self.subTest(kw=kw):
                (self.control / "sources" / "figures.json").unlink(missing_ok=True)
                fig = figure("s", "score", source="ideas", policy=self.rule("weights", {"reach": "1"}, **kw), where=where)
                if ok:
                    self.assertEqual(self.value([fig])[0], "8.00")
                else:
                    self.refused([fig], "s", "the sheet is made on 2030-01-01")
        (self.control / "sources" / "figures.json").unlink()
        self.source("deals", [{"id": "d1", "start": "2026-12-18"}])
        base = dict(source="deals", field="start", where=[{"field": "id", "equals": "d1"}], add={"working-days": 1})
        week = {"weekend": ["saturday", "sunday"], "holidays": []}
        self.refused([figure("due", "date", **base, policy=self.rule("calendar", week, valid_to="2026-12-18"))], "due", "2026-12-18 to 2026-12-21", "valid to 2026-12-18")  # Friday to Monday
        self.assertEqual(self.value([figure("due", "date", **base, policy=self.rule("calendar", week, valid_from="2026-12-18", valid_to="2026-12-21"))])[0], "2026-12-21")

    def test_a_rate_in_each_row_follows_the_same_bounds_as_a_rate_of_the_business(self):
        def tax(rates):
            rows = [{"id": f"l{i}", "qty": "1", "price": "100.00", "currency": "GBP", "rate": r} for i, r in enumerate(rates)]
            self.source("inv", rows)
            (self.control / "sources" / "figures.json").unlink(missing_ok=True)
            return figure("v", "lines", source="inv", quantity="qty", price="price", unit="GBP", part="tax", rounding_policy=self.rule("rounding", "total"), rate_field="rate")
        for bad, row in ((["0.20", "20"], "l1"), (["-0.1"], "l0"), (["0.05", "0.20", "1"], "l2")):
            with self.subTest(bad=bad):
                self.refused([tax(bad)], "v", f"row {row}", "from 0 up to but not including 1")
        self.assertEqual(self.value([tax(["0", "0.05", "0.20", "0.9999"])])[0], "124.99")  # four lines of 100.00: 0 + 5.00 + 20.00 + 99.99; mixed valid rates stay possible

    def test_a_changed_deadline_or_confirmer_under_the_same_revision_is_found_although_the_verdict_stays(self):
        self.source("ev", [{"id": "e", "at": "2030-01-01T13:00:00Z"}], money=False)
        fig = figure("d", "deadline", source="ev", field="at", policy=self.rule("instant", "2030-01-01T12:00:00Z", row="cutoff"), where=[{"field": "id", "equals": "e"}])
        self.assertEqual(self.make([fig])[0], 0)
        self.assertEqual(run("check", "--control", self.control, "--id", "figures")[0], 0)
        self.source("policy", [{"id": "cutoff", "type": "instant", "value": "2030-01-01T12:10:00Z", "confirmed_by": "somebody else"}], money=False, revision="p1")  # the revision is kept
        code, out = run("check", "--control", self.control, "--id", "figures")
        self.assertEqual(code, 1, out)
        self.assertIn("figure d: operation was", out)
        self.assertIn("12:10:00Z", out)
        self.assertIn("somebody else", out)

    def test_a_unit_of_the_bands_that_is_not_text_is_a_refusal_naming_the_record_and_the_row(self):
        self.source("late", [{"id": "d", "days": "5"}], money=False)
        days = figure("x", "sum", source="late", field="days", unit="days")
        for bad in (["days"], {"a": "days"}, 7, True):
            with self.subTest(bad=bad):
                self.refused([days, figure("c", "colour", of=["x"], policy=self.rule("bands", [{"up_to": "9", "colour": "g"}, {"colour": "r"}], unit=bad))], "c", "policy", "row row-1", "its unit")
                self.policy_rows = []

    def test_a_rate_that_was_changed_under_the_same_sheet_is_found(self):
        self.assertEqual(self.make([self.tax(self.rule("rate", "0.20", row="standard-rate"))])[0], 0)
        self.source("policy", [{"id": "standard-rate", "type": "rate", "value": "0.25", "confirmed_by": "the finance owner", "valid_from": "2000-01-01", "date_field": "taxed", "rounding": "total"}], money=False, revision="p2")
        code, out = run("check", "--control", self.control, "--id", "figures")
        self.assertEqual(code, 1, out)
        self.assertIn("the source policy was at revision p1 and is now at p2", out)
        self.assertIn("value was 6.00 and is now 7.50", out)


class AnyJsonTypeInAnyField(Base):
    """Every JSON type (null, true, a number, text, a list, an object) in every field of a policy row, of a source record's top and of the rows that a figure uses, and in every key of the
    plan: the program accepts it as a value or refuses it by name, and never stops with a traceback."""

    TYPES = {"null": None, "true": True, "number": 7, "text": "text", "list": ["a"], "object": {"a": 1}}
    Z = "2030-01-01T08:00:00Z"

    def scenarios(self):
        money = {"currency_field": "currency"}
        rate = {"id": "r", "type": "rate", "value": "0.20", "confirmed_by": "owner", "valid_from": "2000-01-01", "valid_to": "2099-12-31", "date_field": "taxed", "rounding": "total"}
        inv = {"revision": "r1", **money, "rows": [{"id": "a", "qty": "3", "price": "10.00", "currency": "GBP", "taxed": "2030-01-01", "rate": "0.20", "regime": "x"}]}
        late = {"revision": "r1", "rows": [{"id": "d", "days": "5", "customer": "C-1", "kind": "days", "at": self.Z}], "person_field": "customer", "unit_field": "kind", "zone": "Europe/London"}
        pol = lambda kind, value, **more: {"revision": "p1", "rows": [{"id": "r", "type": kind, "value": value, "confirmed_by": "owner", **more}]}  # noqa: E731
        where = [{"field": "id", "equals": "d"}]
        late_sum = {"name": "x", "op": "sum", "source": "late", "field": "days", "unit": "days", "where": where}
        return [
            ({"inv": inv, "policy": {"revision": "p1", "rows": [rate]}}, [{"name": "v", "op": "lines", "source": "inv", "quantity": "qty", "price": "price", "unit": "GBP", "part": "net", "where": [{"field": "regime", "equals": "x"}], "must_include": ["a"]},
                                                                          {"name": "w", "op": "lines", "source": "inv", "quantity": "qty", "price": "price", "unit": "GBP", "part": "tax", "policy": {"source": "policy", "row": "r"},
                                                                           "where": [{"field": "regime", "equals": "x"}], "must_include": ["a"]}, {"name": "g", "op": "gross", "of": ["v", "w"]}]),
            ({"inv": inv, "policy": {"revision": "p1", "rows": [{"id": "r", "type": "rounding", "value": "per-line", "confirmed_by": "owner"}]}}, [{"name": "v", "op": "lines", "source": "inv", "quantity": "qty", "price": "price", "unit": "GBP", "part": "tax", "rounding_policy": {"source": "policy", "row": "r"}, "rate_field": "rate"}]),
            ({"late": late, "policy": pol("instant", self.Z, note="agreed")}, [{"name": "d", "op": "deadline", "source": "late", "field": "at", "policy": {"source": "policy", "row": "r"}, "where": where}]),
            ({"late": late, "policy": pol("weights", {"days": "2"}, valid_to="2099-01-01")}, [{"name": "s", "op": "score", "source": "late", "policy": {"source": "policy", "row": "r"}, "where": where}]),
            ({"late": late, "policy": pol("bands", [{"up_to": "9", "colour": "green"}, {"colour": "red"}], unit="days")},
             [late_sum, {"name": "c", "op": "colour", "of": ["x"], "policy": {"source": "policy", "row": "r"}}]),
            ({"late": {**late, "rows": [{"id": "d", "start": "2030-01-01"}]}, "policy": pol("calendar", {"weekend": ["saturday", "sunday"], "holidays": ["2030-01-02"]})},
             [{"name": "due", "op": "date", "source": "late", "field": "start", "add": {"working-days": 3}, "policy": {"source": "policy", "row": "r"}, "where": where}]),
            ({"late": {**late, "rows": [{"id": "d", "start": "2030-01-31"}]}}, [{"name": "due", "op": "date", "source": "late", "field": "start", "add": {"months": 1}, "end_of_month": "clamp", "where": where}]),
            ({"late": {**late, "rows": [], "as_of": self.Z}}, [{"name": "age", "op": "age", "source": "late", "field": "as_of", "in": "hours", "scope": "record", "places": 1}]),
            ({"late": late}, [late_sum, {"name": "n", "op": "count", "source": "late", "distinct": "customer", "unit": "people"}, {"name": "g", "op": "smallest-group", "of": "x", "group_by": "kind"},
                              {"name": "m", "op": "max", "source": "late", "field": "days", "unit": "days"}, {"name": "dd", "op": "difference", "of": ["x", "m"]}, {"name": "sh", "op": "share", "of": ["x", "m"]}]),
        ]

    def run_in_process(self, files, figures):
        import contextlib
        import importlib.util
        import io
        spec = importlib.util.spec_from_file_location("figures_under_test_fuzz", TOOL)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        for name, doc in files.items():
            (self.control / "sources" / f"{name}.json").write_text(json.dumps(doc), encoding="utf-8")
        (self.control / "sources" / "figures.json").unlink(missing_ok=True)
        (self.tmp / "spec.json").write_text(json.dumps({"zone": "Europe/London", "figures": figures}), encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = module.main(["make", "--control", str(self.control), "--id", "figures", "--item", "ITEM-0001", "--spec", str(self.tmp / "spec.json"), "--now", NOW, "--capability", "ledger.write"])
        return code, out.getvalue()

    def test_no_type_in_any_field_makes_the_program_stop_with_a_traceback(self):
        import copy
        for number, (files, figures) in enumerate(self.scenarios()):
            self.assertEqual(self.run_in_process(files, figures)[0], 0, f"scenario {number} must work as it stands, or the changes below prove nothing")
            names = {f["name"] for f in figures} | set(files) | {"figure #1", "text"}
            targets = [(("file", n, k), None) for n, doc in files.items() for k in doc] + [(("row", n, i, k), None) for n, doc in files.items() for i, row in enumerate(doc["rows"]) for k in row]
            targets += [(("fig", i, k), None) for i, f in enumerate(figures) for k in f]
            for target, _ in targets:
                for kind, bad in self.TYPES.items():
                    with self.subTest(scenario=number, target=target, type=kind):
                        f2, g2 = copy.deepcopy(files), copy.deepcopy(figures)
                        if target[0] == "file":
                            f2[target[1]][target[2]] = bad
                        elif target[0] == "row":
                            f2[target[1]]["rows"][target[2]][target[3]] = bad
                        else:
                            g2[target[1]][target[2]] = bad
                        try:
                            code, out = self.run_in_process(f2, g2)
                        except Exception as exc:  # noqa: BLE001  any exception is a traceback for the person who runs the program
                            self.fail(f"{type(exc).__name__}: {exc}")
                        self.assertIn(code, (0, 1, 2))
                        if code:
                            self.assertTrue(any(n in out for n in names), out)

    def test_a_validity_that_is_null_or_not_a_date_is_a_refusal_and_not_for_ever(self):
        ref = {"source": "policy", "row": "r"}
        inv = {"revision": "r1", "currency_field": "currency", "rows": [{"id": "a", "qty": "3", "price": "10.00", "currency": "GBP", "taxed": "2030-01-01"}]}
        for bad in (None, True, 7, "", ["2000-01-01"], {"a": 1}):
            with self.subTest(bad=bad):
                code, out = self.run_in_process({"inv": inv, "policy": {"revision": "p1", "rows": [{"id": "r", "type": "rate", "value": "0.2", "confirmed_by": "o", "valid_from": bad, "date_field": "taxed", "rounding": "total"}]}},
                                                [{"name": "v", "op": "lines", "source": "inv", "quantity": "qty", "price": "price", "unit": "GBP", "part": "tax", "policy": ref}])
                self.assertEqual(code, 1, out)
                self.assertIn("valid_from", out)


class DerivedDates(Base):
    """A date derived from a start date: whole days, weeks, months, years or working days, with the end-of-month rule and the non-working days stated in the plan.
    Expected values were worked out by hand from the calendar (2026-05-31 is a Sunday, 2026-12-25 a Friday, 2026-12-30 a Wednesday, 2027-01-04 a Monday)."""

    WEEK = ["saturday", "sunday"]

    def date_of(self, start, add, rule="clamp", **more):
        self.source("deals", [{"id": "d1", "start": start}])
        (self.control / "sources" / "figures.json").unlink(missing_ok=True)
        fig = figure("due", "date", source="deals", field="start", where=[{"field": "id", "equals": "d1"}], add=add, **({"end_of_month": rule} if rule and set(add) & {"months", "years"} else {}), **more)
        return self.value([fig])

    def test_three_months_before_the_31st_of_may_is_the_end_of_february_by_the_stated_rule(self):
        self.assertEqual(self.date_of("2026-05-31", {"months": -3}), ("2026-02-28", "date"))  # February 2026 has 28 days
        self.assertEqual(self.date_of("2028-05-31", {"months": -3}), ("2028-02-29", "date"))  # and 2028 has 29
        self.assertEqual(self.date_of("2026-05-31", {"months": 1}), ("2026-06-30", "date"))
        self.assertEqual(self.date_of("2026-03-31", {"months": -1}), ("2026-02-28", "date"))

    def test_a_day_that_does_not_exist_is_refused_when_the_plan_says_refuse(self):
        self.source("deals", [{"id": "d1", "start": "2026-05-31"}])
        fig = figure("due", "date", source="deals", field="start", where=[{"field": "id", "equals": "d1"}], add={"months": -3}, end_of_month="refuse")
        self.refused([fig], "d1", "2026-02-31")
        self.assertEqual(self.date_of("2026-05-28", {"months": -3}, "refuse")[0], "2026-02-28")

    def test_the_29th_of_february_plus_a_year(self):
        self.assertEqual(self.date_of("2028-02-29", {"years": 1})[0], "2029-02-28")  # 2029 is not a leap year
        self.assertEqual(self.date_of("2028-02-29", {"years": 4})[0], "2032-02-29")  # 2032 is
        self.assertEqual(self.date_of("2028-02-29", {"years": -1})[0], "2027-02-28")
        self.assertEqual(self.date_of("2028-02-28", {"days": 1})[0], "2028-02-29")
        self.assertEqual(self.date_of("2028-02-28", {"days": 2})[0], "2028-03-01")
        self.assertEqual(self.date_of("2026-12-31", {"weeks": 2})[0], "2027-01-14")

    def test_the_change_of_year(self):
        self.assertEqual(self.date_of("2026-12-30", {"days": 2})[0], "2027-01-01")
        self.assertEqual(self.date_of("2026-12-30", {"months": 3})[0], "2027-03-30")
        self.assertEqual(self.date_of("2027-01-01", {"days": -1})[0], "2026-12-31")
        self.assertEqual(self.date_of("2026-11-30", {"months": 3})[0], "2027-02-28")

    def working(self, start, n, holidays=("2026-12-25", "2026-12-28")):
        return self.date_of(start, {"working-days": n}, None, policy=self.rule("calendar", {"weekend": self.WEEK, "holidays": list(holidays)}))[0]

    def test_working_days_across_a_weekend_and_a_listed_holiday(self):
        self.assertEqual(self.working("2026-12-18", 1), "2026-12-21")  # Friday, then the weekend, then Monday
        self.assertEqual(self.working("2026-12-24", 1), "2026-12-29")  # Thursday; Friday 25th and Monday 28th are listed, the 26th and 27th are the weekend
        self.assertEqual(self.working("2026-12-24", 2), "2026-12-30")
        self.assertEqual(self.working("2026-12-24", 1, holidays=()), "2026-12-25")  # with no holiday listed the Friday counts
        self.assertEqual(self.working("2026-12-29", -1), "2026-12-24")
        self.assertEqual(self.working("2026-12-30", 2, holidays=("2027-01-01",)), "2027-01-04")  # across the change of year: 31 Dec, then 1 Jan is listed, then the weekend, then Monday
        self.assertEqual(self.working("2027-01-04", -1, holidays=("2027-01-01",)), "2026-12-31")

    def test_working_days_need_a_calendar_of_the_business_with_the_weekend_and_the_list_of_non_working_days(self):
        self.source("deals", [{"id": "d1", "start": "2026-12-18"}])
        base = dict(source="deals", field="start", where=[{"field": "id", "equals": "d1"}], add={"working-days": 1})
        self.refused([figure("due", "date", **base)], "due", "calendar")  # no built-in assumption about public holidays or the weekend
        for bad in ({"weekend": self.WEEK}, {"holidays": []}, {"weekend": self.WEEK, "holidays": ["25 December"]}, {"weekend": ["saturday", "funday"], "holidays": []},
                    {"weekend": ["saturday", "sunday", "monday", "tuesday", "wednesday", "thursday", "friday"], "holidays": []}):
            with self.subTest(bad=bad):
                self.refused([figure("due", "date", **base, policy=self.rule("calendar", bad))], "due", "calendar")

    def test_the_rule_is_stated_where_months_and_years_are_added_and_nowhere_else(self):
        self.source("deals", [{"id": "d1", "start": "2026-05-31"}])
        base = dict(source="deals", field="start", where=[{"field": "id", "equals": "d1"}])
        self.refused([figure("due", "date", **base, add={"months": -3})], "due", "end_of_month")
        self.refused([figure("due", "date", **base, add={"days": 3}, end_of_month="clamp")], "due", "end_of_month")
        self.refused([figure("due", "date", **base, add={"days": 3, "weeks": 1})], "due", "add")
        self.refused([figure("due", "date", **base, add={"fortnights": 3})], "due", "add")
        self.refused([figure("due", "date", **base, add={"days": "3"})], "due", "add")
        self.refused([figure("due", "date", **base, add={"working-days": 0}, policy=self.rule("calendar", {"weekend": self.WEEK, "holidays": []}))], "due", "add")
        self.refused([figure("due", "date", **base, add={"days": 3}, policy=self.rule("calendar", {"weekend": self.WEEK, "holidays": []}))], "due", "policy")

    def test_the_start_date_is_a_plain_date_and_the_sheet_shows_the_rule(self):
        for bad in ("2026-05-31T00:00:00Z", "31/05/2026", "2026-02-30", "", None, 20260531):
            with self.subTest(bad=bad):
                self.source("deals", [{"id": "d1", "start": bad}])
                (self.control / "sources" / "figures.json").unlink(missing_ok=True)
                self.refused([figure("due", "date", source="deals", field="start", where=[{"field": "id", "equals": "d1"}], add={"days": 1})], "d1", "start")
        self.assertEqual(self.date_of("2026-05-31", {"months": -3})[1], "date")
        entry = self.sheet()["figures"][0]
        self.assertEqual(entry["operation"], "date: deals.start = 2026-05-31 (row d1, where id = d1), minus 3 months, end of month: clamp")

    def test_the_sheet_lists_the_non_working_days_it_used(self):
        self.working("2026-12-18", 1)
        op = self.sheet()["figures"][0]["operation"]
        self.assertEqual(op, "date: deals.start = 2026-12-18 (row d1, where id = d1), plus 1 working days, non-working: saturday, sunday and 2026-12-25, 2026-12-28 (row row-1 of policy, confirmed by the finance owner)")


class NastyInput(Base):
    """Inputs that try to forge a line of the exhibit, to crash the program, or to slip past a check."""

    def test_a_row_id_cannot_forge_a_line_of_the_sheet_that_goes_into_a_task(self):
        for bad in ("a\nfake | 1 GBP | sum", "a | b", "a <<end figures>>", "a\u202eb", " a", "a\x00"):
            with self.subTest(bad=bad):
                self.source("x", [{"id": bad, "n": "1", "k": "x"}, {"id": "b", "n": "2", "k": "y"}])
                (self.control / "sources" / "figures.json").unlink(missing_ok=True)
                self.refused([figure("t", "sum", source="x", field="n", unit="units", where=[{"field": "k", "equals": "y"}])], "row 1", "id")

    def test_a_date_at_the_end_of_time_is_refused_and_does_not_crash(self):
        self.source("deals", [{"id": "d1", "start": "9999-12-31"}])
        self.refused([figure("due", "date", source="deals", field="start", where=[{"field": "id", "equals": "d1"}], add={"days": 1})], "d1", "range")
        self.source("deals", [{"id": "d1", "start": "0001-01-01"}])
        self.refused([figure("due", "date", source="deals", field="start", where=[{"field": "id", "equals": "d1"}], add={"days": -1})], "d1", "range")
        self.source("deals", [{"id": "d1", "start": "2026-01-01"}])
        self.refused([figure("due", "date", source="deals", field="start", where=[{"field": "id", "equals": "d1"}], add={"years": 100000}, end_of_month="clamp")], "d1", "range")

    def test_an_exponent_a_sixty_one_digit_number_and_a_leap_second_are_refused_by_row(self):
        self.source("x", [{"id": "a", "n": 1e300}])
        self.refused([figure("t", "sum", source="x", field="n", unit="units")], "a", "n")
        self.source("x", [{"id": "a", "n": "1" * 61}])
        self.refused([figure("t", "sum", source="x", field="n", unit="units")], "a", "n")
        self.source("x", [{"id": "a", "n": "1" * 60}])
        self.assertEqual(self.make([figure("t", "sum", source="x", field="n", unit="units")])[0], 0)

    def test_a_figure_cannot_work_from_itself_or_from_a_later_one(self):
        self.source("x", [{"id": "a", "n": "1"}])
        bands = self.rule("bands", [{"up_to": "1", "colour": "a"}, {"colour": "b"}])
        self.refused([figure("c", "colour", of=["c"], policy=bands)], "c", "before")
        self.refused([figure("c", "colour", of=["t"], policy=bands), figure("t", "sum", source="x", field="n", unit="units")], "c", "before")

    def test_a_zone_that_is_a_path_is_refused(self):
        self.source("x", [{"id": "a", "n": "1"}])
        for zone in ("../../etc/passwd", "/etc/localtime", "", "UTC\n", "Europe/London/../UTC"):
            with self.subTest(zone=zone):
                self.refused([figure("t", "sum", source="x", field="n", unit="units")], "zone", zone=zone)

    def test_a_hundred_thousand_rows_add_up_exactly_and_quickly(self):
        self.source("x", [{"id": f"r{i}", "n": "0.01"} for i in range(100000)])
        self.assertEqual(self.value([figure("t", "sum", source="x", field="n", unit="units")])[0], "1000.00")


class TheSheet(Base):
    def test_every_figure_has_its_name_value_unit_operation_source_revision_rows_and_time(self):
        code, out = self.make([figure("t", "sum", source="ledger", field="amount", unit="GBP", where=[{"field": "status", "equals": "posted"}])])
        self.assertEqual(code, 0, out)
        doc = self.sheet()
        entry = doc["figures"][0]
        self.assertEqual(set(entry), {"name", "value", "unit", "operation", "sources", "rows_used", "rows_left_out", "left_out", "time"})
        self.assertEqual((entry["name"], entry["value"], entry["unit"], entry["sources"], entry["time"]), ("t", "69.50", "GBP", [{"name": "ledger", "revision": "r1"}], NOW))
        self.assertEqual(entry["operation"], "sum of amount in ledger where status = posted")
        self.assertEqual((doc["item"], doc["draft"], doc["draft_sha256"], doc["time"], doc["zone"], doc["rounding"]), ("ITEM-0001", "none", "none", NOW, "Europe/London", "half-up"))
        self.assertEqual(doc["capability"], "ledger.write")  # the sheet is for one route's act
        self.assertRegex(doc["revision"], r"^[0-9a-f]{64}$")

    def test_the_program_prints_the_sheet_as_the_carrier_puts_it_into_a_task(self):
        code, out = self.make([figure("t", "count", source="ledger")], id="figures-work")
        lines = out.splitlines()
        self.assertEqual(lines[0], "<<figures figures-work>>")
        self.assertEqual(lines[-1], "<<end figures>>")
        self.assertIn("item ITEM-0001", lines)
        self.assertIn("draft none", lines)
        self.assertIn(f"revision {self.sheet('figures-work')['revision']}", lines)
        self.assertTrue(any(x.startswith("t | 3 rows | count of rows in ledger | source ledger revision r1 | rows used 3, left out 0") for x in lines), out)

    def test_a_derived_figure_names_the_figures_it_comes_from_and_has_no_rows_of_its_own(self):
        self.source("x", [{"id": "a", "amount": "4"}, {"id": "b", "amount": "1"}], money=True)
        figs = [figure("p", "sum", source="x", field="amount", unit="GBP", where=[{"field": "id", "equals": "a"}]), figure("q", "sum", source="x", field="amount", unit="GBP",
                where=[{"field": "id", "equals": "b"}]), figure("d", "difference", of=["p", "q"])]
        self.assertEqual(self.make(figs)[0], 0)
        entry = self.sheet()["figures"][-1]
        self.assertEqual((entry["value"], entry["sources"], entry["operation"], entry["rows_used"], entry["rows_left_out"]), ("3.00", [{"name": "x", "revision": "r1"}], "difference: p minus q", 0, 0))

    def test_a_sheet_is_never_overwritten(self):
        self.assertEqual(self.make([figure("n", "count", source="ledger")])[0], 0)
        before = (self.control / "sources" / "figures.json").read_bytes()
        code, out = self.make([figure("n", "count", source="ledger", where=[{"field": "status", "equals": "open"}])])
        self.assertEqual(code, 1, out)
        self.assertIn("exists", out)
        self.assertEqual((self.control / "sources" / "figures.json").read_bytes(), before)

    def test_the_id_is_figures_or_figures_and_a_name(self):
        for bad in ("cited-x", "ledger", "figures_x", "Figures", "figures-", "../figures", "figures-" + "a" * 30):
            with self.subTest(id=bad):
                got, out = self.make([figure("n", "count", source="ledger")], id=bad)
                self.assertEqual(got, 1, out)

    def test_the_revision_follows_the_content_and_not_the_time(self):
        def revision(id, **kw):
            self.assertEqual(self.make([figure("n", "count", source="ledger")], id=id, **kw)[0], 0)
            return self.sheet(id)["revision"]
        a = revision("figures-a")
        self.assertEqual(revision("figures-b", now="2030-01-01T09:00:01Z"), a)  # same content a second later: the same revision
        self.assertNotEqual(revision("figures-c", item="ITEM-0002"), a)  # another item
        self.source("ledger", LEDGER, revision="r2")
        self.assertNotEqual(revision("figures-d"), a)  # a source that moved
        self.source("ledger", LEDGER[:2], revision="r1")
        self.assertNotEqual(revision("figures-e"), a)  # the same revision text but other rows: the count moved, so the sheet did
        self.assertNotEqual(self.sheet("figures-e")["figures"][0]["value"], self.sheet("figures-a")["figures"][0]["value"])

    def test_a_sheet_edited_by_hand_is_damaged(self):
        self.assertEqual(self.make([figure("n", "count", source="ledger")])[0], 0)
        path = self.control / "sources" / "figures.json"
        doc = json.loads(path.read_text())
        doc["figures"][0]["value"] = "2"
        path.write_text(json.dumps(doc), encoding="utf-8")
        code, out = run("check", "--control", self.control, "--id", "figures")
        self.assertEqual(code, 2, out)
        self.assertIn("damaged", out)


class TheSheetIsBoundToItsRoute(Base):
    def test_the_capability_is_in_the_sheet_and_in_its_revision(self):
        self.assertEqual(self.make([figure("n", "count", source="ledger")], id="figures-a")[0], 0)
        self.assertEqual(self.make([figure("n", "count", source="ledger")], id="figures-b", capability="payments.write")[0], 0)
        a, b = self.sheet("figures-a"), self.sheet("figures-b")
        self.assertEqual((a["capability"], b["capability"]), ("ledger.write", "payments.write"))
        self.assertNotEqual(a["revision"], b["revision"])

    def test_a_capability_is_required_and_is_a_capability(self):
        for bad in ("ledger", "Ledger.write", "ledger.write ", ""):
            with self.subTest(bad=bad):
                code, out = self.make([], capability=bad)
                self.assertEqual(code, 1, out)

    def test_the_one_check_that_the_form_and_the_service_use_finds_a_damaged_sheet(self):
        import importlib.util
        sys.path.insert(0, str(TOOL.parent))
        spec = importlib.util.spec_from_file_location("figures_under_test_2", TOOL)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.assertEqual(self.make([figure("n", "count", source="ledger")])[0], 0)
        good = self.sheet()
        module.check_sheet(good, "figures")  # whole: no error
        for what, edit in (("a value", lambda d: d["figures"][0].update(value="9")), ("the capability", lambda d: d.update(capability="payments.write")), ("the revision", lambda d: d.update(revision="0" * 64)),
                           ("a field", lambda d: d.pop("zone")), ("a field more", lambda d: d.update(extra=1)), ("the kind", lambda d: d.update(kind="set"))):
            with self.subTest(what=what):
                damaged = json.loads(json.dumps(good))
                edit(damaged)
                with self.assertRaises(module.Unreadable):
                    module.check_sheet(damaged, "figures")


class Checking(Base):
    def setUp(self):
        super().setUp()
        self.figs = [figure("t", "sum", source="ledger", field="amount", unit="GBP", where=[{"field": "status", "equals": "posted"}]), figure("n", "count", source="ledger")]
        self.assertEqual(self.make(self.figs)[0], 0)

    def check(self, *more):
        return run("check", "--control", self.control, "--id", "figures", *more)

    def test_nothing_moved(self):
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertIn("UNCHANGED", out)

    def test_a_row_that_changed_under_the_same_revision_is_found_by_working_the_figure_out_again(self):
        self.source("ledger", [{**LEDGER[0], "amount": "101.00"}, *LEDGER[1:]], revision="r1")
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertIn("t", out)
        self.assertIn("69.50", out)
        self.assertIn("70.50", out)

    def test_a_source_that_moved_is_named(self):
        self.source("ledger", LEDGER, revision="r2")
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertIn("ledger", out)
        self.assertIn("r2", out)

    def test_a_row_removed_is_found(self):
        self.source("ledger", LEDGER[:2], revision="r1")
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertIn("n", out)

    def test_a_source_that_cannot_be_read_any_more(self):
        (self.control / "sources" / "ledger.json").unlink()
        code, out = self.check()
        self.assertEqual(code, 2, out)

    def test_a_missing_sheet(self):
        code, out = run("check", "--control", self.control, "--id", "figures-nope")
        self.assertEqual(code, 2, out)


class TheDraft(Base):
    FIGS = [figure("t", "sum", source="ledger", field="amount", unit="GBP", where=[{"field": "status", "equals": "posted"}]), figure("n", "count", source="ledger", unit="entries")]
    GOOD = "For approval.\nFigures: t, n\nFigure t: 69.50 GBP\nFigure n: 3 entries\nNothing is posted.\n"

    def test_the_sheet_is_bound_to_the_draft_by_its_fingerprint(self):
        path = self.draft(self.GOOD)
        code, out = self.make(self.FIGS, draft=path)
        self.assertEqual(code, 0, out)
        doc = self.sheet()
        self.assertEqual((doc["draft"], doc["draft_sha256"]), ("D-1", hashlib.sha256(path.read_bytes()).hexdigest()))
        self.assertIn(f"draft {doc['draft_sha256']}", out)

    def test_the_revision_is_another_for_another_draft(self):
        self.assertEqual(self.make(self.FIGS, id="figures-a")[0], 0)
        self.assertEqual(self.make(self.FIGS, id="figures-b", draft=self.draft(self.GOOD))[0], 0)
        self.assertEqual(self.make(self.FIGS, id="figures-c", draft=self.draft(self.GOOD + "Another line.\n", name="D-2.json"))[0], 0)
        revisions = {self.sheet(x)["revision"] for x in ("figures-a", "figures-b", "figures-c")}
        self.assertEqual(len(revisions), 3)

    def test_a_figure_named_in_the_draft_and_not_in_the_plan_is_refused(self):
        self.refused(self.FIGS[:1], "n", "stated", draft=self.draft(self.GOOD))

    def test_a_figure_in_the_plan_and_not_named_in_the_draft_is_refused(self):
        self.refused(self.FIGS, "n", "not stated", draft=self.draft("Figures: t\nFigure t: 69.50 GBP\n"))

    def test_a_draft_without_the_line_or_with_two_is_refused(self):
        self.refused(self.FIGS, "Figures:", draft=self.draft("Figure t: 69.50 GBP\nFigure n: 3 entries\n"))
        self.refused(self.FIGS, "Figures:", draft=self.draft("Figures: t, n\nFigures: t, n\nFigure t: 69.50 GBP\nFigure n: 3 entries\n"))

    def test_a_named_figure_without_its_own_line_or_with_two_is_refused(self):
        self.refused(self.FIGS, "n", draft=self.draft("Figures: t, n\nFigure t: 69.50 GBP\n"))
        self.refused(self.FIGS, "t", draft=self.draft("Figures: t, n\nFigure t: 69.50 GBP\nFigure t: 69.50 GBP\nFigure n: 3 entries\n"))

    def test_a_figure_name_twice_on_the_line_is_refused(self):
        self.refused(self.FIGS, "Figures:", draft=self.draft("Figures: t, t, n\nFigure t: 69.50 GBP\nFigure n: 3 entries\n"))

    def test_a_draft_with_no_figures_says_none_and_the_plan_must_be_empty(self):
        self.refused(self.FIGS, "stated", draft=self.draft("Figures: none\n"))
        self.assertEqual(self.make([], draft=self.draft("Figures: none\n"))[0], 0)

    def test_a_damaged_draft_is_refused(self):
        path = self.draft(self.GOOD)
        record = json.loads(path.read_text())
        record["content"] += "Figure t: 1 GBP\n"
        path.write_text(json.dumps(record), encoding="utf-8")
        self.refused(self.FIGS, "damaged", draft=path)

    def test_a_draft_that_cannot_be_read(self):
        self.refused(self.FIGS, "draft", code=2, draft=self.tmp / "nothing.json")

    def test_a_wrong_figure_in_the_draft_still_gets_a_sheet_so_the_reviewer_can_say_so_and_the_check_names_it(self):
        wrong = self.draft(self.GOOD.replace("69.50", "70.50"))
        self.assertEqual(self.make(self.FIGS, draft=wrong)[0], 0)
        code, out = run("check", "--control", self.control, "--id", "figures", "--draft", wrong)
        self.assertEqual(code, 1, out)
        self.assertIn("t", out)
        self.assertIn("70.50", out)
        self.assertIn("69.50", out)

    def test_the_check_is_quiet_for_the_draft_it_was_made_for(self):
        path = self.draft(self.GOOD)
        self.assertEqual(self.make(self.FIGS, draft=path)[0], 0)
        code, out = run("check", "--control", self.control, "--id", "figures", "--draft", path)
        self.assertEqual(code, 0, out)

    def test_the_check_refuses_another_draft_and_a_wrong_unit(self):
        path = self.draft(self.GOOD)
        self.assertEqual(self.make(self.FIGS, draft=path)[0], 0)
        other = self.draft(self.GOOD + "More.\n", name="D-2.json")
        code, out = run("check", "--control", self.control, "--id", "figures", "--draft", other)
        self.assertEqual(code, 1, out)
        self.assertIn("another draft", out)
        unit = self.draft(self.GOOD.replace("69.50 GBP", "69.50 EUR"))
        self.assertEqual(self.make(self.FIGS, id="figures-u", draft=unit)[0], 0)
        code, out = run("check", "--control", self.control, "--id", "figures-u", "--draft", unit)
        self.assertEqual(code, 1, out)
        self.assertIn("EUR", out)


class TheCommandLine(Base):
    def test_a_missing_or_unknown_argument_is_a_usage_error_and_writes_nothing(self):
        code, out = run("make", "--control", self.control)
        self.assertEqual(code, 2, out)
        code, out = run("destroy")
        self.assertEqual(code, 2, out)

    def test_a_spec_that_is_not_json_or_has_a_float_or_an_unknown_key_is_refused(self):
        spec = self.tmp / "spec.json"
        for text in ("not json", '{"zone": "UTC", "figures": [{"name": "t", "op": "sum", "source": "ledger", "field": "amount", "unit": "GBP", "places": 2.0}]}',
                     '{"zone": "UTC", "figures": [], "extra": 1}', '{"figures": []}', '{"zone": "UTC"}', '[]', '{"zone": "UTC", "figures": [{"name": "t", "name": "u"}]}'):
            with self.subTest(text=text):
                spec.write_text(text, encoding="utf-8")
                code, out = run("make", "--control", self.control, "--id", "figures", "--item", "ITEM-0001", "--spec", spec, "--now", NOW, "--capability", "ledger.write")
                self.assertEqual(code, 1, out)
                self.assertFalse((self.control / "sources" / "figures.json").exists())

    def test_the_time_and_the_item_are_checked(self):
        for now in ("2030-01-01", "2030-01-01T09:00:00", "now", "2030-01-01T09:00:00+01:00"):
            with self.subTest(now=now):
                self.assertEqual(self.make([], now=now)[0], 1)
        self.assertEqual(self.make([], item="two\nlines")[0], 1)
        self.assertEqual(self.make([], item="a | b")[0], 1)

    def test_the_program_uses_no_network_and_nothing_outside_the_standard_library(self):
        source = TOOL.read_text(encoding="utf-8")
        imported = {line.split()[1].split(".")[0] for line in source.splitlines() if line.startswith(("import ", "from ")) and "__future__" not in line}
        allowed = {"argparse", "datetime", "decimal", "fractions", "hashlib", "json", "os", "re", "sys", "pathlib", "zoneinfo", "unicodedata", "contextlib", "checked_actions", "cited_sources"}
        self.assertTrue(imported <= allowed, imported - allowed)
        for word in ("socket", "urllib", "http", "requests", "subprocess", "eval(", "exec(", "__import__", "importlib", "pickle", "os.system"):
            self.assertNotIn(word, source, word)
        self.assertNotRegex(source, r"(?<![.\w])compile\(")  # re.compile is a pattern for the program's own use; the built-in compile would run text


if __name__ == "__main__":
    unittest.main()
