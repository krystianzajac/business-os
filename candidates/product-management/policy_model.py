"""Offline reference for three Product decisions: the numbers of a two-arm experiment, the idea score and the gate decision.

Run with python3 -I policy_model.py. All inputs are fictional aggregate counts.
Each result is a recommendation. Nothing here reads a live record, proves an identity or grants authority.
It checks invented examples only: no business has run it.
"""

from dataclasses import dataclass, replace
import hashlib
import math
import unittest


@dataclass(frozen=True)
class Protocol:
    revision: str
    planned_per_arm: int
    minimum_lift_points: int
    stop_date: str


def fingerprint(protocol):
    """A short fingerprint of the frozen plan, written down at the start. A changed threshold changes it."""
    text = "|".join(str(x) for x in (protocol.revision, protocol.planned_per_arm, protocol.minimum_lift_points, protocol.stop_date))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


@dataclass(frozen=True)
class Arm:
    assigned: int
    observed: int
    successes: int


@dataclass(frozen=True)
class Readout:
    protocol_revision: str
    protocol_fingerprint: str
    control: Arm
    candidate: Arm
    disclosures: int


def assess(protocol, result):
    """The arithmetic of a completed readout against the frozen plan. It never says "advance": that is the owner's decision."""
    if type(result.disclosures) is not int or result.disclosures < 0:
        return "hold for harm reconciliation"
    if result.disclosures:
        return "stop and refer to Quality, IT/Security and Legal/privacy"
    if (not isinstance(protocol.revision, str) or not protocol.revision.strip()
            or result.protocol_revision != protocol.revision
            or result.protocol_fingerprint != fingerprint(protocol)):
        return "hold for revision check"
    if (type(protocol.planned_per_arm) is not int or protocol.planned_per_arm < 1
            or type(protocol.minimum_lift_points) is not int
            or not 1 <= protocol.minimum_lift_points <= 100):
        return "hold for protocol check"

    arms = (result.control, result.candidate)
    if any(type(arm.assigned) is int and arm.assigned > protocol.planned_per_arm for arm in arms):
        return "stop and reconcile exposure"

    for arm in arms:
        counts = (arm.assigned, arm.observed, arm.successes)
        if any(type(value) is not int for value in counts):
            return "hold for count reconciliation"
        if not 0 <= arm.successes <= arm.observed <= arm.assigned:
            return "hold for count reconciliation"

    if any(arm.observed != protocol.planned_per_arm for arm in arms):
        return "inconclusive"
    difference = result.candidate.successes - result.control.successes
    if difference * 100 >= protocol.minimum_lift_points * protocol.planned_per_arm:
        return "numbers met"
    return "numbers not met"


CHECKS = ("stopped_on_the_planned_date", "no_harm_limit_reached", "plan_unchanged_since_the_start")


def bet_status(numbers, answers):
    """Numbers plus three yes answers, each with its source. Anything missing is "not decided". The owner decides either way."""
    if numbers not in ("numbers met", "numbers not met") or not isinstance(answers, dict):
        return "not decided"
    for name in CHECKS:
        answer = answers.get(name)
        if (not isinstance(answer, tuple) or len(answer) != 2 or answer[0] is not True
                or not isinstance(answer[1], str) or not answer[1].strip()):
            return "not decided"
    return numbers + ", checks yes: the owner decides"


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


def gate(plan, evidence, decider, author, stop_signal, choice):
    """Gate decision (FORMS/GATES_AND_LAUNCH.md). plan = (revision, required rows, named decider), frozen at admission.
    evidence maps a row to (state, revision, reason). The submission is compared with the plan, never trusted alone."""
    try:
        revision, rows, named = plan
        rows = set(rows)
    except (TypeError, ValueError):
        return "hold: no frozen plan"
    if not revision or not rows or not named:
        return "hold: no frozen plan"
    if not decider or not author or decider != named or decider == author:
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
        if seen != revision:
            return "hold: evidence missing"
        if state == "met":
            continue
        if state == "not applicable with reason" and isinstance(reason, str) and reason.strip():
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

    def decide(self, **kw):
        base = dict(plan=self.PLAN, evidence={"battery": ("met", "C", ""), "app": ("met", "C", "")}, decider="quality", author="practitioner", stop_signal=False, choice="continue")
        return gate(**{**base, **kw})

    def test_complete_evidence_lets_the_decider_choose(self):
        for choice in ("continue", "change", "stop"):
            self.assertEqual(self.decide(choice=choice), choice)

    def test_a_row_deleted_from_the_submission_holds(self):
        self.assertEqual(self.decide(evidence={"battery": ("met", "C", "")}), "hold: evidence missing")

    def test_an_exemption_for_an_old_revision_or_with_no_reason_holds(self):
        self.assertEqual(self.decide(evidence={"battery": ("met", "C", ""), "app": ("not applicable with reason", "B", "no app")}), "hold: evidence missing")
        for reason in ("", "  ", None):
            self.assertEqual(self.decide(evidence={"battery": ("met", "C", ""), "app": ("not applicable with reason", "C", reason)}), "hold: evidence missing")
        self.assertEqual(self.decide(evidence={"battery": ("met", "C", ""), "app": ("not applicable with reason", "C", "no app in this wave")}), "continue")

    def test_a_decider_other_than_the_named_one_holds(self):
        self.assertEqual(self.decide(decider="owner"), "hold: no eligible decider")

    def test_an_extra_row_the_plan_does_not_list_holds(self):
        self.assertEqual(self.decide(evidence={"battery": ("met", "C", ""), "app": ("met", "C", ""), "extra": ("met", "C", "")}), "hold: evidence missing")

    def test_evidence_for_another_revision_is_missing(self):
        self.assertEqual(self.decide(evidence={"battery": ("met", "B", ""), "app": ("met", "C", "")}), "hold: evidence missing")

    def test_missing_or_no_evidence_holds(self):
        for evidence in ({}, {"battery": ("missing", "C", ""), "app": ("met", "C", "")}, None):
            self.assertEqual(self.decide(evidence=evidence), "hold: evidence missing")

    def test_no_frozen_plan_holds(self):
        for plan in (None, ("C", (), "quality"), ("", ("a",), "quality"), ("C", ("a",), None)):
            self.assertEqual(self.decide(plan=plan), "hold: no frozen plan")

    def test_the_author_cannot_decide_the_gate(self):
        self.assertEqual(self.decide(decider="practitioner", author="practitioner"), "hold: no eligible decider")
        self.assertEqual(self.decide(decider=None), "hold: no eligible decider")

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


class ExperimentTests(unittest.TestCase):
    def setUp(self):
        self.plan = Protocol("E1-r1", 40, 20, "2026-05-15")
        self.data = Readout("E1-r1", fingerprint(self.plan), Arm(40, 40, 18), Arm(40, 40, 28), 0)

    def test_worked_example(self):
        self.assertEqual(assess(self.plan, self.data), "numbers met")

    def test_the_small_bet_form_example(self):
        plan = Protocol("B1", 20, 25, "2026-05-15")  # at least 5 more successes out of 20
        data = Readout("B1", fingerprint(plan), Arm(20, 20, 6), Arm(20, 20, 13), 0)
        self.assertEqual(assess(plan, data), "numbers met")
        self.assertEqual(assess(plan, replace(data, candidate=Arm(20, 20, 10))), "numbers not met")
        yes = {name: (True, "order list, 16 May") for name in CHECKS}
        self.assertEqual(bet_status("numbers met", yes), "numbers met, checks yes: the owner decides")

    def test_a_changed_threshold_under_the_same_revision_is_caught(self):
        changed = replace(self.plan, minimum_lift_points=25)
        self.assertEqual(assess(changed, self.data), "hold for revision check")
        self.assertEqual(assess(replace(self.plan, stop_date="2026-06-01"), self.data), "hold for revision check")

    def test_the_numbers_never_say_advance(self):
        for successes in (0, 18, 25, 26, 40):
            out = assess(self.plan, replace(self.data, candidate=Arm(40, 40, successes)))
            self.assertIn(out, ("numbers met", "numbers not met"))

    def test_each_further_check_is_needed_with_its_source(self):
        yes = {name: (True, "source") for name in CHECKS}
        self.assertEqual(bet_status("numbers met", yes), "numbers met, checks yes: the owner decides")
        self.assertEqual(bet_status("numbers not met", yes), "numbers not met, checks yes: the owner decides")
        for name in CHECKS:
            for bad in (None, (False, "source"), (True, ""), (True, " "), (None, "source"), (True,)):
                with self.subTest(name=name, bad=bad):
                    self.assertEqual(bet_status("numbers met", {**yes, name: bad}), "not decided")
            without = {k: v for k, v in yes.items() if k != name}
            self.assertEqual(bet_status("numbers met", without), "not decided")
        for numbers in ("inconclusive", "hold for revision check", None):
            self.assertEqual(bet_status(numbers, yes), "not decided")

    def test_exact_boundary_and_one_fewer_success(self):
        for successes, expected in [(26, "numbers met"), (25, "numbers not met")]:
            with self.subTest(successes=successes):
                self.assertEqual(assess(self.plan, replace(self.data, candidate=Arm(40, 40, successes))), expected)

    def test_incomplete_arm_is_inconclusive(self):
        for field in ("control", "candidate"):
            for arm in [Arm(40, 39, 28), Arm(39, 39, 28), Arm(0, 0, 0)]:
                with self.subTest(field=field, arm=arm):
                    self.assertEqual(assess(self.plan, replace(self.data, **{field: arm})), "inconclusive")

    def test_changed_revision(self):
        self.assertEqual(assess(self.plan, replace(self.data, protocol_revision="E1-r2")), "hold for revision check")

    def test_disclosure_stops_even_on_stale_readout(self):
        for count in (1, 2):
            data = replace(self.data, protocol_revision="E1-r2", disclosures=count)
            self.assertEqual(assess(self.plan, data), "stop and refer to Quality, IT/Security and Legal/privacy")

    def test_missing_or_blank_frozen_revision(self):
        for revision in (None, "", " "):
            plan = replace(self.plan, revision=revision)
            result = replace(self.data, protocol_revision=revision, protocol_fingerprint=fingerprint(plan))
            self.assertEqual(assess(plan, result), "hold for revision check")

    def test_unknown_harm_count(self):
        for count in [None, False, -1]:
            self.assertEqual(assess(self.plan, replace(self.data, disclosures=count)), "hold for harm reconciliation")

    def test_overallocation_even_if_other_arm_incomplete(self):
        data = replace(self.data, control=Arm(39, 39, 18), candidate=Arm(41, 40, 28))
        self.assertEqual(assess(self.plan, data), "stop and reconcile exposure")

    def test_malformed_counts(self):
        for arm in [Arm(40, 41, 20), Arm(40, 40, 41), Arm(40, 40, -1), Arm(40, 40, True)]:
            self.assertEqual(assess(self.plan, replace(self.data, candidate=arm)), "hold for count reconciliation")

    def test_invalid_protocol(self):
        for plan in [Protocol("E1-r1", 0, 20, "d"), Protocol("E1-r1", 40, 0, "d"), Protocol("E1-r1", True, 20, "d"),
                     Protocol("E1-r1", 40, 101, "d"), Protocol("E1-r1", 40, True, "d"), Protocol("E1-r1", 40, 20.0, "d")]:
            data = replace(self.data, protocol_fingerprint=fingerprint(plan))
            self.assertEqual(assess(plan, data), "hold for protocol check")


if __name__ == "__main__":
    unittest.main(verbosity=2)
