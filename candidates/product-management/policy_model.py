"""Offline reference for three Product decisions: the two-arm experiment screen, the idea score and the gate decision.

Run with python3 -I policy_model.py. All inputs are fictional aggregate counts.
Each result is a recommendation. Nothing here reads a live record, proves an identity or grants authority.
It checks invented examples only: no business has run it.
"""

from dataclasses import dataclass, replace
import math
import unittest


@dataclass(frozen=True)
class Protocol:
    revision: str
    planned_per_arm: int
    minimum_lift_points: int


@dataclass(frozen=True)
class Arm:
    assigned: int
    observed: int
    successes: int


@dataclass(frozen=True)
class Readout:
    protocol_revision: str
    control: Arm
    candidate: Arm
    disclosures: int


def assess(protocol, result):
    """Classify a completed readout against the original protocol."""
    if type(result.disclosures) is not int or result.disclosures < 0:
        return "hold for harm reconciliation"
    if result.disclosures:
        return "stop and refer to Quality, IT/Security and Legal/privacy"
    if (not isinstance(protocol.revision, str) or not protocol.revision.strip()
            or result.protocol_revision != protocol.revision):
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
        return "advance to readiness review"
    return "park hypothesis"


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


def gate(revision, evidence, decider, author, stop_signal, choice):
    """Lifecycle gate (templates/LIFECYCLE_GATES.md). evidence maps a row to (state, revision)."""
    if not revision or not decider or not author or decider == author:
        return "hold: no eligible decider"
    if stop_signal is not False:
        return "stop or change" if stop_signal is True else "hold: stop condition unknown"
    if not evidence:
        return "hold: evidence missing"
    for state, seen in evidence.values():
        if state == "not applicable with reason":
            continue
        if state != "met" or seen != revision:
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
    def decide(self, **kw):
        base = dict(revision="C", evidence={"battery": ("met", "C"), "app": ("met", "C")}, decider="quality", author="practitioner", stop_signal=False, choice="continue")
        return gate(**{**base, **kw})

    def test_complete_evidence_lets_the_decider_choose(self):
        for choice in ("continue", "change", "stop"):
            self.assertEqual(self.decide(choice=choice), choice)

    def test_evidence_for_another_revision_is_missing(self):
        self.assertEqual(self.decide(evidence={"battery": ("met", "B")}), "hold: evidence missing")

    def test_missing_or_no_evidence_holds(self):
        for evidence in ({}, {"battery": ("missing", "C")}, {"battery": ("not applicable", "C")}):
            self.assertEqual(self.decide(evidence=evidence), "hold: evidence missing")

    def test_the_author_cannot_decide_the_gate(self):
        self.assertEqual(self.decide(decider="practitioner"), "hold: no eligible decider")
        self.assertEqual(self.decide(decider=None), "hold: no eligible decider")

    def test_the_gates_form_example_holds_on_one_missing_row(self):
        evidence = {"paper test": ("met", "1"), "order read back": ("met", "1"), "refund wording": ("missing", "1")}
        self.assertEqual(gate("1", evidence, "accountant", "owner", False, "continue"), "hold: evidence missing")

    def test_stop_signal_wins_and_unknown_holds(self):
        self.assertEqual(self.decide(stop_signal=True), "stop or change")
        self.assertEqual(self.decide(stop_signal=None), "hold: stop condition unknown")

    def test_no_recorded_choice_holds(self):
        self.assertEqual(self.decide(choice=None), "hold: no decision")


class ExperimentScreenTests(unittest.TestCase):
    def setUp(self):
        self.plan = Protocol("E1-r1", 40, 20)
        self.data = Readout("E1-r1", Arm(40, 40, 18), Arm(40, 40, 28), 0)

    def test_worked_example(self):
        self.assertEqual(assess(self.plan, self.data), "advance to readiness review")

    def test_the_small_bet_form_example(self):
        plan = Protocol("B1", 20, 25)  # at least 5 more successes out of 20
        data = Readout("B1", Arm(20, 20, 6), Arm(20, 20, 13), 0)
        self.assertEqual(assess(plan, data), "advance to readiness review")
        self.assertEqual(assess(plan, replace(data, candidate=Arm(20, 20, 10))), "park hypothesis")

    def test_exact_boundary_and_one_fewer_success(self):
        for successes, expected in [(26, "advance to readiness review"), (25, "park hypothesis")]:
            with self.subTest(successes=successes):
                data = replace(self.data, candidate=Arm(40, 40, successes))
                self.assertEqual(assess(self.plan, data), expected)

    def test_incomplete_arm_cannot_advance(self):
        for field in ("control", "candidate"):
            for arm in [Arm(40, 39, 28), Arm(39, 39, 28), Arm(0, 0, 0)]:
                with self.subTest(field=field, arm=arm):
                    self.assertEqual(assess(self.plan, replace(self.data, **{field: arm})),
                                     "inconclusive")

    def test_changed_revision(self):
        data = replace(self.data, protocol_revision="E1-r2")
        self.assertEqual(assess(self.plan, data), "hold for revision check")

    def test_disclosure_stops_even_on_stale_readout(self):
        data = replace(self.data, protocol_revision="E1-r2", disclosures=1)
        self.assertEqual(assess(self.plan, data), "stop and refer to Quality, IT/Security and Legal/privacy")

    def test_disclosure_with_complete_successful_readout(self):
        for count in (1, 2):
            with self.subTest(count=count):
                result = replace(self.data, disclosures=count)
                self.assertEqual(assess(self.plan, result),
                                 "stop and refer to Quality, IT/Security and Legal/privacy")

    def test_missing_or_blank_frozen_revision(self):
        for revision in (None, "", " "):
            with self.subTest(revision=revision):
                plan = replace(self.plan, revision=revision)
                result = replace(self.data, protocol_revision=revision)
                self.assertEqual(assess(plan, result), "hold for revision check")

    def test_threshold_and_denominator_follow_the_supplied_plan(self):
        result = Readout("small", Arm(10, 10, 3), Arm(10, 10, 6), 0)
        for threshold, expected in [(30, "advance to readiness review"), (31, "park hypothesis")]:
            with self.subTest(threshold=threshold):
                plan = Protocol("small", 10, threshold)
                self.assertEqual(assess(plan, result), expected)

    def test_unknown_harm_count(self):
        for count in [None, False, -1]:
            with self.subTest(count=count):
                self.assertEqual(assess(self.plan, replace(self.data, disclosures=count)),
                                 "hold for harm reconciliation")

    def test_overallocation_even_if_other_arm_incomplete(self):
        data = replace(self.data, control=Arm(39, 39, 18), candidate=Arm(41, 40, 28))
        self.assertEqual(assess(self.plan, data), "stop and reconcile exposure")

    def test_known_excess_survives_malformed_peer(self):
        data = replace(self.data, control=Arm(40, 40, -1), candidate=Arm(41, 40, 28))
        self.assertEqual(assess(self.plan, data), "stop and reconcile exposure")

    def test_malformed_counts(self):
        for arm in [Arm(40, 41, 20), Arm(40, 40, 41), Arm(40, 40, -1), Arm(40, 40, True)]:
            with self.subTest(arm=arm):
                self.assertEqual(assess(self.plan, replace(self.data, candidate=arm)),
                                 "hold for count reconciliation")

    def test_equal_or_worse_outcome_parks_hypothesis(self):
        for successes in (18, 10, 0):
            with self.subTest(successes=successes):
                data = replace(self.data, candidate=Arm(40, 40, successes))
                self.assertEqual(assess(self.plan, data), "park hypothesis")

    def test_invalid_protocol(self):
        for plan in [Protocol("E1-r1", 0, 20), Protocol("E1-r1", 40, 0),
                     Protocol("E1-r1", True, 20), Protocol("E1-r1", 40, 101),
                     Protocol("E1-r1", 40, True), Protocol("E1-r1", 40, 20.0)]:
            with self.subTest(plan=plan):
                self.assertEqual(assess(plan, self.data), "hold for protocol check")


if __name__ == "__main__":
    unittest.main(verbosity=2)
