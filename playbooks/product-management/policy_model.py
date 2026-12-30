"""Offline reference for three Product decisions: the numbers of a two-arm bet, the idea score and the gate decision.

Run with python3 -I policy_model.py. All inputs are fictional aggregate counts.
Each result is a recommendation. Nothing here reads a live record, proves an identity or grants authority.
It checks invented examples only.

Run with python3 -I -B policy_model.py --package to check the files of this folder against its checksum lists.
"""

from dataclasses import dataclass
import hashlib
import math
from pathlib import Path
import re
import sys
import unicodedata
import unittest


@dataclass(frozen=True)
class Arm:
    assigned: int
    observed: int
    successes: int


def numbers(planned_per_arm, minimum_lift_points, control, candidate):
    """Arithmetic only: "numbers met", "numbers not met" or "cannot be calculated".

    The stop date, the harm limit and whether the plan changed are checked on the form (FORMS/SMALL_BET.md), never here.
    The owner decides.
    """
    if (type(planned_per_arm) is not int or planned_per_arm < 1 or type(minimum_lift_points) is not int
            or not 1 <= minimum_lift_points <= 100):
        return "cannot be calculated"
    for arm in (control, candidate):
        counts = (arm.assigned, arm.observed, arm.successes)
        if any(type(v) is not int for v in counts) or not 0 <= arm.successes <= arm.observed <= arm.assigned <= planned_per_arm:
            return "cannot be calculated"
        if arm.observed != planned_per_arm:
            return "cannot be calculated"
    if (candidate.successes - control.successes) * 100 >= minimum_lift_points * planned_per_arm:
        return "numbers met"
    return "numbers not met"


def priority(reach, gain, confidence, effort_days):
    """Idea score (FORMS/IDEA_LIST.md). None means no score: an Unknown input is never zero.

    The score is reach * gain * confidence / effort_days. It is refused when an input is not a finite number in range,
    and also when the calculation itself does not give a finite number (finite inputs can overflow, or divide by a
    tiny effort, to infinity), because an infinite score would outrank every real one.
    """
    values = (reach, gain, confidence, effort_days)
    try:
        if any(type(v) not in (int, float) or not math.isfinite(v) for v in values):
            return None
        if reach < 0 or gain < 0 or not 0 <= confidence <= 1 or not effort_days > 0:
            return None
        score = reach * gain * confidence / effort_days
        return score if math.isfinite(score) else None
    except OverflowError:  # an integer too large to treat as a float
        return None


# Letters, marks and symbols that show nothing: Hangul fillers, the braille blank, joiners and variation selectors.
UNSEEN = set("\u115f\u1160\u3164\uffa0\u2800\u034f\u17b4\u17b5") | {chr(c) for r in ((0x180B, 0x1810), (0xFE00, 0xFE10), (0xE0100, 0xE01F0)) for c in range(*r)}


def blank(x):
    """True unless a reader can see at least one letter or digit in the text."""
    return not isinstance(x, str) or not any(unicodedata.category(c)[0] in "LN" and c not in UNSEEN for c in x)


def unnamed(x):
    """True unless x can stand as a name (a person, a revision, a row): a visible letter or digit, nothing a reader
    cannot see, no space at either end. Two names that look the same must be the same."""
    return blank(x) or x != x.strip() or x != unicodedata.normalize("NFKC", x) or any(
        c in UNSEEN or not (c == " " or unicodedata.category(c)[0] in "LMNPS") for c in x)


def gate(plan, evidence, decider, author, stop_signal, choice):
    """Gate decision (FORMS/GATES_AND_LAUNCH.md). plan = (revision, required rows, named decider), frozen at admission.
    evidence maps a row to (state, revision, reason). The submission is compared with the plan, never trusted alone."""
    try:
        revision, rows, named = plan
        rows = set(rows)
    except (TypeError, ValueError):
        return "hold: no frozen plan"
    if unnamed(revision) or unnamed(named) or not rows or any(unnamed(r) for r in rows):
        return "hold: no frozen plan"
    if unnamed(decider) or unnamed(author) or decider != named or decider.casefold() == author.casefold():
        return "hold: no eligible decider"
    if stop_signal is not False:
        return "stop or change" if stop_signal is True else "hold: stop condition unknown"
    if not isinstance(evidence, dict) or set(evidence) - rows:
        return "hold: evidence missing"  # a row the plan does not list
    for row in rows:
        entry = evidence.get(row)
        if not isinstance(entry, tuple) or len(entry) != 3:
            return "hold: evidence missing"
        state, seen, reason = entry
        if unnamed(seen) or seen != revision:
            return "hold: evidence missing"
        if state == "met" or (state == "not applicable with reason" and not blank(reason)):
            continue
        return "hold: evidence missing"
    return choice if choice in ("continue", "change", "stop") else "hold: no decision"


class PriorityTests(unittest.TestCase):
    def test_worked_examples(self):
        self.assertEqual(priority(200, 2, 0.5, 8), 25)
        self.assertEqual(priority(60, 1, 0.4, 4), 6)
        self.assertAlmostEqual(priority(120, 0.1, 0.5, 4), 1.5)  # FORMS/IDEA_LIST.md

    def test_an_unknown_or_impossible_input_gets_no_score(self):
        for args in [(None, 2, 0.5, 8), (200, "Unknown", 0.5, 8), (200, 2, 1.5, 8), (200, 2, 0.5, 0), (-1, 2, 0.5, 8), (True, 2, 0.5, 8), (200, 2, 0.5, float("nan")), (float("nan"), 2, 0.5, 8), (200, float("nan"), 0.5, 8), (200, 2, float("nan"), 8), (float("inf"), 2, 0.5, 8), (200, float("inf"), 0.5, 8), (200, 2, 0.5, float("inf"))]:
            with self.subTest(args=args):
                self.assertIsNone(priority(*args))

    def test_finite_inputs_that_give_a_result_that_is_not_finite_get_no_score(self):
        for args in [(1e308, 10, 1, 1),              # the product overflows to infinity
                     (1e200, 1e200, 1, 1),
                     (1, 1, 1, 5e-324),              # dividing by the smallest effort overflows
                     (1e308, 1e308, 0.5, 1e-10),
                     (10 ** 400, 1, 1, 1),           # an integer too large to be a float
                     (1, 1, 0.5, 10 ** 400),
                     (200, 2, 0.5, 10 ** 400)]:
            with self.subTest(args=args):
                self.assertIsNone(priority(*args))

    def test_a_large_but_finite_score_is_kept(self):
        score = priority(1e300, 1, 1, 1)
        self.assertTrue(math.isfinite(score))
        self.assertEqual(score, 1e300)

    def test_an_unscored_item_never_outranks_a_scored_one(self):
        ranked = sorted([("A", priority(200, 2, 0.5, 8)), ("B", priority(1e308, 10, 1, 1)), ("C", priority(60, 1, 0.4, 4))],
                        key=lambda item: (item[1] is None, -(item[1] or 0)))
        self.assertEqual([name for name, _ in ranked], ["A", "C", "B"])


class GateTests(unittest.TestCase):
    PLAN = ("C", ("battery", "app"), "quality")
    MET = {"battery": ("met", "C", ""), "app": ("met", "C", "")}

    def decide(self, **kw):
        base = dict(plan=self.PLAN, evidence=self.MET, decider="quality", author="practitioner", stop_signal=False, choice="continue")
        return gate(**{**base, **kw})

    def test_complete_evidence_lets_the_decider_choose(self):
        for choice in ("continue", "change", "stop"):
            self.assertEqual(self.decide(choice=choice), choice)

    def test_a_row_deleted_or_added_holds(self):
        self.assertEqual(self.decide(evidence={"battery": ("met", "C", "")}), "hold: evidence missing")
        self.assertEqual(self.decide(evidence={**self.MET, "extra": ("met", "C", "")}), "hold: evidence missing")

    def test_an_exemption_for_an_old_revision_or_with_no_reason_holds(self):
        for revision, reason, expected in (("B", "no app", "hold: evidence missing"), ("C", "", "hold: evidence missing"), ("C", None, "hold: evidence missing"),
                                           ("C", "\u200b", "hold: evidence missing"), ("C", "no app in this wave", "continue")):
            with self.subTest(revision=revision, reason=reason):
                self.assertEqual(self.decide(evidence={**self.MET, "app": ("not applicable with reason", revision, reason)}), expected)

    def test_a_decider_other_than_the_named_one_holds(self):
        self.assertEqual(self.decide(decider="owner"), "hold: no eligible decider")
        self.assertEqual(self.decide(decider="practitioner"), "hold: no eligible decider")

    def test_evidence_for_another_revision_or_missing_holds(self):
        for evidence in ({"battery": ("met", "B", ""), "app": ("met", "C", "")}, {}, None, {"battery": ("missing", "C", ""), "app": ("met", "C", "")}):
            self.assertEqual(self.decide(evidence=evidence), "hold: evidence missing")

    def test_a_blank_decider_revision_or_row_holds_on_each_side_and_when_both_match(self):
        for bad in ("", "   ", "\t\n", "\u200b", " \u200b\u00a0 ", "\ufe0f", "\u2800", "\u3164", "\u034f", "-", None):
            with self.subTest(bad=repr(bad)):
                self.assertEqual(self.decide(plan=("C", ("battery", "app"), bad), decider=bad), "hold: no frozen plan")   # both equally blank
                self.assertEqual(self.decide(decider=bad), "hold: no eligible decider")                               # submission side
                self.assertEqual(self.decide(plan=("C", ("battery", "app"), bad)), "hold: no frozen plan")            # plan side
                self.assertEqual(self.decide(author=bad), "hold: no eligible decider")
                self.assertEqual(self.decide(plan=(bad, ("battery", "app"), "quality"), evidence={r: ("met", bad, "") for r in ("battery", "app")}), "hold: no frozen plan")
                self.assertEqual(self.decide(evidence={"battery": ("met", bad, ""), "app": ("met", "C", "")}), "hold: evidence missing")   # submission revision
                self.assertEqual(self.decide(plan=("C", (bad, "app"), "quality"), evidence={bad: ("met", "C", ""), "app": ("met", "C", "")}), "hold: no frozen plan")  # row name, both sides

    def test_a_name_with_something_unseen_in_it_holds_and_ordinary_names_pass(self):
        for bad in ("quality\u200b", "quality\ufe0f", " quality", "quality\u2800", "quality\u00a0"):
            with self.subTest(bad=repr(bad)):
                self.assertEqual(self.decide(author=bad), "hold: no eligible decider")   # the decider under a second spelling
                self.assertEqual(self.decide(plan=("C", ("battery", "app"), bad), decider=bad), "hold: no frozen plan")
        self.assertEqual(self.decide(author="Quality"), "hold: no eligible decider")
        for good in ("Zo\u00eb O'Neil-Smith", "\u0141ukasz", "\u0905\u0928\u093f\u0924\u093e", "owner 2"):
            with self.subTest(good=good):
                self.assertEqual(self.decide(plan=("C", ("battery", "app"), good), decider=good), "continue")

    def test_no_frozen_plan_holds(self):
        for plan in (None, ("C", (), "quality")):
            self.assertEqual(self.decide(plan=plan), "hold: no frozen plan")

    def test_the_gates_form_example_holds_on_one_missing_row(self):
        plan = ("1", ("paper test", "order read back", "refund wording"), "accountant")
        evidence = {"paper test": ("met", "1", ""), "order read back": ("met", "1", ""), "refund wording": ("missing", "1", "")}
        self.assertEqual(gate(plan, evidence, "accountant", "owner", False, "continue"), "hold: evidence missing")
        del evidence["refund wording"]
        self.assertEqual(gate(plan, evidence, "accountant", "owner", False, "continue"), "hold: evidence missing")

    def test_stop_signal_wins_and_unknown_holds(self):
        self.assertEqual(self.decide(stop_signal=True), "stop or change")
        self.assertEqual(self.decide(stop_signal=None), "hold: stop condition unknown")

    def test_no_recorded_choice_holds(self):
        self.assertEqual(self.decide(choice=None), "hold: no decision")


class NumbersTests(unittest.TestCase):
    def test_the_small_bet_form_example(self):
        self.assertEqual(numbers(20, 25, Arm(20, 20, 6), Arm(20, 20, 13)), "numbers met")  # at least 5 more out of 20
        self.assertEqual(numbers(20, 25, Arm(20, 20, 6), Arm(20, 20, 10)), "numbers not met")

    def test_exact_boundary_and_one_fewer_success(self):
        for successes, expected in [(26, "numbers met"), (25, "numbers not met")]:
            self.assertEqual(numbers(40, 20, Arm(40, 40, 18), Arm(40, 40, successes)), expected)

    def test_it_only_calculates(self):
        for successes in (0, 18, 40):
            self.assertIn(numbers(40, 20, Arm(40, 40, 18), Arm(40, 40, successes)), ("numbers met", "numbers not met"))

    def test_what_cannot_be_calculated_says_so(self):
        good = Arm(40, 40, 18)
        for args in [(40, 20, good, Arm(40, 39, 28)), (40, 20, Arm(39, 39, 28), good), (40, 20, good, Arm(41, 41, 28)), (40, 20, good, Arm(40, 40, 41)),
                     (40, 20, good, Arm(40, 40, -1)), (40, 20, good, Arm(40, 40, True)), (40, 20, good, Arm(40, 41, 20)),
                     (0, 20, good, good), (40, 0, good, good), (40, 101, good, good), (True, 20, good, good), (40, 20.0, good, good)]:
            with self.subTest(args=args):
                self.assertEqual(numbers(*args), "cannot be calculated")


# The release build adds these beside the package; they are not in its manifest.
ADDED = {"LICENSE", "LICENSING.md", "DISCLAIMER.md", "LICENSES/Apache-2.0.txt", "SOURCE.txt"}


def checksum_rows(path, pattern):
    """The "sha256  name" rows of a checksum list as {name: sha256}; a bad, repeated or climbing name is refused."""
    rows = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.fullmatch(r"([a-f0-9]{64})  (" + pattern + ")", line)
        if not m or m[2] in rows or {".", ".."} & set(m[2].split("/")):
            raise ValueError(f"bad row in {path.name}: {line}")
        rows[m[2]] = m[1]
    return rows


def package_problems(root):
    """Every file of the folder is listed with its SHA-256, and no other file is there. In a release copy (SOURCE.txt
    or a RECIPES folder present) every recipe of RECIPES.sha256 is there too, unchanged, and no other recipe file is."""
    listed = checksum_rows(root / "SHA256SUMS.txt", r"(?:[A-Za-z0-9_.-]+/)*[A-Za-z0-9_.-]+")
    pinned = checksum_rows(root / "RECIPES.sha256", r"recipes/[A-Za-z0-9_./-]+")
    found, problems = set(), []
    for path in root.rglob("*"):
        name = path.relative_to(root).as_posix()
        if path.is_symlink() or not (path.is_file() or path.is_dir()):
            problems.append(f"non-regular file {name}")
        elif path.is_file():
            found.add(name)
    release = "SOURCE.txt" in found or any(n.startswith("RECIPES/") for n in found)
    want = dict(listed)
    if release:
        want.update({"RECIPES/" + n[len("recipes/"):]: s for n, s in pinned.items()})
    for name, digest in sorted(want.items()):
        if name not in found or hashlib.sha256((root / name).read_bytes()).hexdigest() != digest:
            problems.append(f"missing or changed {name}")
    problems += [f"unexpected {n}" for n in sorted(found - set(want) - ADDED - {"SHA256SUMS.txt"})]
    return problems


if __name__ == "__main__":
    if sys.argv[1:] == ["--package"]:
        found = package_problems(Path(__file__).resolve().parent)
        print("\n".join(found) if found else "CONTENT OK: every file matches its checksum list, and no other file is there")
        sys.exit(1 if found else 0)
    unittest.main(verbosity=2)
