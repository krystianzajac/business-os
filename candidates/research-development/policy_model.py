"""Offline reference for three rules: the concept decision, the publication check and equipment check-out.

It reasons over values it is given. It grants no authority and judges no safety or patent question.
"""
import unittest


def concept_result(planned, passed, failed, need, stop_at, rule_fixed_before, verified):
    """Success needs at least `need` passes; `stop_at` or more failures is a stop. Anything else is inconclusive."""
    counts = (planned, passed, failed, need, stop_at)
    if any(type(n) is not int or n < 0 for n in counts) or planned == 0 or passed + failed > planned:
        return "hold: counts unusable"
    if not 0 < need <= planned or not 0 < stop_at or need + stop_at <= planned:
        return "hold: rule unusable"
    if rule_fixed_before is not True:
        return "hold: rule not fixed before the test"
    if failed >= stop_at:
        return "stop"
    if passed + failed < planned:
        return "inconclusive: results missing"
    if passed < need:
        return "inconclusive"
    return "success" if verified is True else "hold: not verified"


def may_disclose(legal_decision, decision_covers, content_revision, audience_approved):
    """Only an answer from Legal for this exact content releases it. No answer means wait."""
    if legal_decision not in ("publish", "nothing to protect", "protected, may publish"):
        return False
    return bool(content_revision) and decision_covers == content_revision and audience_approved is True


def may_check_out(person, item, today):
    """item: competent (set), holder, risk_assessed, safety_due, measures, calibration_due (day numbers)."""
    if not person or person not in item.get("competent", ()):
        return "refuse: person not listed as competent"
    if item.get("holder") is not None:
        return "refuse: already checked out"
    if item.get("risk_assessed") is not True:
        return "refuse: no risk assessment"
    if type(item.get("safety_due")) is not int or item["safety_due"] < today:
        return "refuse: safety check overdue"
    if item.get("measures") is not False and (type(item.get("calibration_due")) is not int or item["calibration_due"] < today):
        return "refuse: calibration overdue"
    return "check out"


class ConceptTests(unittest.TestCase):
    def result(self, **changes):
        base = dict(planned=10, passed=9, failed=1, need=9, stop_at=3, rule_fixed_before=True, verified=True)
        return concept_result(**{**base, **changes})

    def test_success_at_the_exact_rule(self):
        self.assertEqual(self.result(), "success")

    def test_one_short_is_not_success(self):
        self.assertEqual(self.result(passed=8, failed=2), "inconclusive")

    def test_stop_even_while_results_are_missing(self):
        self.assertEqual(self.result(passed=2, failed=3), "stop")

    def test_missing_results_are_never_passes(self):
        self.assertEqual(self.result(failed=0), "inconclusive: results missing")

    def test_rule_written_later_or_no_verifier_holds(self):
        for late in (False, None):
            self.assertEqual(self.result(rule_fixed_before=late), "hold: rule not fixed before the test")
        self.assertEqual(self.result(verified=None), "hold: not verified")

    def test_rules_that_overlap_are_refused(self):
        self.assertEqual(self.result(need=7, stop_at=3), "hold: rule unusable")

    def test_bad_counts_hold(self):
        for case in (dict(planned=0), dict(passed=10, failed=1), dict(passed=-1), dict(passed=None), dict(passed=True)):
            with self.subTest(case=case):
                self.assertEqual(self.result(**case), "hold: counts unusable")


class DisclosureTests(unittest.TestCase):
    def test_exact_answer_releases(self):
        self.assertTrue(may_disclose("publish", "talk-2", "talk-2", True))

    def test_no_answer_other_content_or_audience_waits(self):
        for args in ((None, "talk-2", "talk-2", True), ("protect", "talk-2", "talk-2", True), ("keep secret", "talk-2", "talk-2", True),
                     ("publish", "talk-1", "talk-2", True), ("publish", None, None, True), ("publish", "talk-2", "talk-2", None)):
            with self.subTest(args=args):
                self.assertFalse(may_disclose(*args))


class CheckOutTests(unittest.TestCase):
    def ask(self, person="r1", **changes):
        item = dict(competent={"r1"}, holder=None, risk_assessed=True, safety_due=120, measures=True, calibration_due=110)
        item.update(changes)
        return may_check_out(person, item, 100)

    def test_allowed_including_on_the_due_day(self):
        self.assertEqual(self.ask(), "check out")
        self.assertEqual(self.ask(safety_due=100, calibration_due=100), "check out")

    def test_calibration_only_for_measuring_tools(self):
        self.assertEqual(self.ask(measures=False, calibration_due=None), "check out")
        self.assertEqual(self.ask(measures=None, calibration_due=None), "refuse: calibration overdue")

    def test_each_gap_refuses(self):
        for case in (dict(person="r2"), dict(person=None), dict(holder="r3"), dict(risk_assessed=None), dict(safety_due=99), dict(safety_due=None), dict(calibration_due=99)):
            with self.subTest(case=case):
                self.assertTrue(self.ask(**case).startswith("refuse"))


if __name__ == "__main__":
    unittest.main()
