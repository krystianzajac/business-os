"""Offline reference for three rules: the flash gate, the hardware-in-the-loop verdict and the rollout stage.

It reasons over values it is given. It reads no device, proves no identity and grants no authority.
"""
import unittest

HIL_CHECKS = (
    "reproducible_build", "flash", "start", "change_tests", "power_cut_during_update",
    "ota_and_return_to_last_good", "below_security_floor_refused", "bad_image_recovery",
)
BOUND = ("target", "image", "hardware_revision")


def hil_verdict(image, results, revisions, rig_qualified):
    """results maps (hardware_revision, check) to (state, image). Anything absent or stale is NOT CHECKED."""
    if not image or not revisions:
        return "NOT CHECKED"
    states = []
    for revision in revisions:
        for check in HIL_CHECKS:
            state, seen = results.get((revision, check), ("NOT CHECKED", None))
            states.append(state if seen == image and state in ("PASS", "FAIL") else "NOT CHECKED")
    if "FAIL" in states:
        return "FAIL"
    if rig_qualified is not True or "NOT CHECKED" in states:
        return "NOT CHECKED"
    return "PASS"


def flash_gate(request, rig_boards, verdict, signed_image, halt, authorisation, claims, now):
    """Return (allowed, reason). A field flash claims its authorisation here, before the action."""
    if halt is not False:
        return False, "halt is set or unknown"
    if any(not request.get(key) for key in BOUND):
        return False, "target, image or revision missing"
    if request["target"] in rig_boards:
        return True, "registered rig board"
    if verdict != "PASS":
        return False, "no hardware-in-the-loop pass"
    if signed_image != request["image"]:
        return False, "image is not the signed image"
    if not authorisation or not authorisation.get("id") or authorisation.get("decided_by") not in ("owner", "written delegation"):
        return False, "no owner decision or written delegation"
    if any(authorisation.get(key) != request[key] for key in BOUND):
        return False, "authorisation is for something else"
    expires = authorisation.get("expires")
    if type(now) is not int or type(expires) is not int or now >= expires:
        return False, "authorisation expired or undated"
    if authorisation["id"] in claims:
        return False, "authorisation already claimed: read the device, do not retry"
    claims.add(authorisation["id"])
    return True, "authorised once"


def rollout_stage(targeted, confirmed, failed, stranded, waited, fail_limit_per_1000, silent_limit_per_1000, safety_report=False):
    """Decide after a stage. Devices that did not report are silent, never successful."""
    counts = (targeted, confirmed, failed, stranded, fail_limit_per_1000, silent_limit_per_1000)
    if any(type(n) is not int or n < 0 for n in counts):
        return "hold: counts unusable"
    if safety_report is not False or stranded > 0:
        return "stop"
    silent = targeted - confirmed - failed
    if targeted == 0 or silent < 0:
        return "hold: counts unusable"
    if failed * 1000 > fail_limit_per_1000 * targeted:
        return "stop"
    if waited is not True:
        return "hold: waiting time not over"
    if silent * 1000 > silent_limit_per_1000 * targeted:
        return "hold: too many silent devices"
    return "continue"


class HilTests(unittest.TestCase):
    def results(self, **changes):
        found = {(r, c): ("PASS", "img-2") for r in ("B", "C") for c in HIL_CHECKS}
        found.update(changes.pop("override", {}))
        return found

    def test_all_checks_on_all_revisions_pass(self):
        self.assertEqual(hil_verdict("img-2", self.results(), ("B", "C"), True), "PASS")

    def test_each_missing_check_is_not_checked(self):
        for check in HIL_CHECKS:
            with self.subTest(check=check):
                found = self.results()
                del found[("C", check)]
                self.assertEqual(hil_verdict("img-2", found, ("B", "C"), True), "NOT CHECKED")

    def test_result_for_another_image_does_not_count(self):
        found = self.results(override={("B", "start"): ("PASS", "img-1")})
        self.assertEqual(hil_verdict("img-2", found, ("B", "C"), True), "NOT CHECKED")

    def test_simulator_result_or_unqualified_rig_does_not_count(self):
        found = self.results(override={("B", "start"): ("PASS IN SIMULATOR", "img-2")})
        self.assertEqual(hil_verdict("img-2", found, ("B", "C"), True), "NOT CHECKED")
        for rig in (False, None):
            self.assertEqual(hil_verdict("img-2", self.results(), ("B", "C"), rig), "NOT CHECKED")

    def test_a_fail_is_a_fail_and_no_revision_is_not_a_pass(self):
        found = self.results(override={("B", "bad_image_recovery"): ("FAIL", "img-2")})
        self.assertEqual(hil_verdict("img-2", found, ("B", "C"), True), "FAIL")
        self.assertEqual(hil_verdict("img-2", self.results(), (), True), "NOT CHECKED")


class FlashGateTests(unittest.TestCase):
    def ask(self, **changes):
        request = {"target": "field-7", "image": "img-2", "hardware_revision": "C", **changes.pop("request", {})}
        authorisation = {"id": "AU-1", "decided_by": "owner", "target": "field-7", "image": "img-2", "hardware_revision": "C", "expires": 200}
        authorisation.update(changes.pop("authorisation", {}))
        base = dict(rig_boards={"rig-1"}, verdict="PASS", signed_image="img-2", halt=False, authorisation=authorisation, claims=set(), now=100)
        return flash_gate(request, **{**base, **changes})

    def test_rig_board_needs_no_field_authorisation(self):
        self.assertTrue(self.ask(request={"target": "rig-1"}, authorisation={"id": None}, verdict="NOT CHECKED")[0])

    def test_halt_stops_every_target(self):
        for halt in (True, None):
            self.assertFalse(self.ask(halt=halt)[0])
            self.assertFalse(self.ask(halt=halt, request={"target": "rig-1"})[0])

    def test_field_device_with_an_exact_decision_is_allowed_once(self):
        claims = set()
        self.assertEqual(self.ask(claims=claims), (True, "authorised once"))
        allowed, reason = self.ask(claims=claims)
        self.assertFalse(allowed)
        self.assertIn("do not retry", reason)

    def test_each_gap_refuses_and_claims_nothing(self):
        cases = [
            dict(verdict="NOT CHECKED"), dict(verdict="FAIL"), dict(signed_image="img-1"), dict(now=200), dict(now=None),
            dict(authorisation={"decided_by": "lead"}), dict(authorisation={"target": "field-8"}), dict(authorisation={"image": "img-1"}),
            dict(authorisation={"hardware_revision": "B"}), dict(authorisation={"expires": None}), dict(authorisation={"id": None}),
            dict(request={"target": None}),
        ]
        for case in cases:
            with self.subTest(case=case):
                claims = set()
                self.assertFalse(self.ask(claims=claims, **case)[0])
                self.assertEqual(claims, set())


class RolloutTests(unittest.TestCase):
    def stage(self, **changes):
        base = dict(targeted=48, confirmed=46, failed=0, stranded=0, waited=True, fail_limit_per_1000=20, silent_limit_per_1000=50)
        return rollout_stage(**{**base, **changes})

    def test_worked_example_stops(self):
        self.assertEqual(self.stage(confirmed=46, failed=1), "stop")

    def test_continue_inside_both_limits(self):
        self.assertEqual(self.stage(), "continue")

    def test_exact_limit_is_inside(self):
        self.assertEqual(self.stage(targeted=50, confirmed=49, failed=1), "continue")

    def test_silent_devices_hold(self):
        self.assertEqual(self.stage(confirmed=45), "hold: too many silent devices")

    def test_one_stranded_device_or_safety_report_stops(self):
        self.assertEqual(self.stage(stranded=1), "stop")
        for report in (True, None):
            self.assertEqual(self.stage(safety_report=report), "stop")

    def test_waiting_time_cannot_be_skipped(self):
        for waited in (False, None):
            self.assertEqual(self.stage(confirmed=48, waited=waited), "hold: waiting time not over")

    def test_impossible_counts_hold(self):
        for case in (dict(targeted=0, confirmed=0), dict(confirmed=49), dict(confirmed=-1), dict(confirmed=True), dict(failed=None)):
            with self.subTest(case=case):
                self.assertEqual(self.stage(**case), "hold: counts unusable")


if __name__ == "__main__":
    unittest.main()
