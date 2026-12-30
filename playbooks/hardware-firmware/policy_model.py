"""Offline reference for the flash gate: what must be true before a person decides to let one file be written to a device.

Run with python3 -I policy_model.py. All inputs are invented. It calculates and refuses. It never says a write is safe:
the most it says is "conditions met: a person decides". It reads no device, proves no identity and grants no authority.
It checks invented examples only: no device has been written with it.

Run python3 -I -B policy_model.py --package to check the files of this folder against its checksum lists.
"""

import hashlib
import math
from pathlib import Path
import re
import sys
import unicodedata
import unittest

HAZARDS = frozenset({"mains", "battery", "heat", "movement", "radio"})
SMALL_BATCH = 5
MET = "conditions met: a person decides"

# Letters, marks and symbols that show nothing: Hangul fillers, the braille blank, joiners and variation selectors.
UNSEEN = set("\u115f\u1160\u3164\uffa0\u2800\u034f\u17b4\u17b5") | {chr(c) for r in ((0x180B, 0x1810), (0xFE00, 0xFE10), (0xE0100, 0xE01F0)) for c in range(*r)}


def blank(x):
    """True unless a reader can see at least one letter or digit in the text."""
    return not isinstance(x, str) or not any(unicodedata.category(c)[0] in "LN" and c not in UNSEEN for c in x)


def unnamed(x):
    """True unless x can stand as a name (a person, a device, a revision): a visible letter or digit, nothing a reader
    cannot see, no space at either end. Two names that look the same must be the same."""
    return blank(x) or x != x.strip() or x != unicodedata.normalize("NFKC", x) or any(
        c in UNSEEN or not (c == " " or unicodedata.category(c)[0] in "LMNPS") for c in x)


def digest(x):
    """A file is named by its SHA-256 in lower-case hex, in one spelling only. A name, a prefix or a spelling in capitals is not a digest."""
    return isinstance(x, str) and re.fullmatch(r"[0-9a-f]{64}", x) is not None


def number(x):
    return type(x) in (int, float) and math.isfinite(x)


def frozen(approval):
    """The approval as frozen before anything is written. Returns None when it is usable, or the reason it is not."""
    try:
        devices, customer, field = approval["devices"], approval["customer"], approval["field"]
        low, high = approval["volts"]
        recovery, narrow = approval["purpose"] == "recovery test", approval["purpose"] in ("recovery test", "bench test")
        checks = (
            approval["purpose"] in ("update", "bench test", "recovery test"),
            digest(approval["file"]),
            # the recovery test and the bench test are narrow writes: one board the business can afford to lose, none in the field
            (approval["expendable"] == devices[0] and len(devices) == 1) if narrow else True,
            # a recovery test restores the old file and has no way back of its own; the others name the digest of the file they restore
            approval["way_back"] is None if recovery else digest(approval["way_back"]) and approval["way_back"] != approval["file"],
            isinstance(devices, (tuple, list)) and 1 <= len(devices) <= SMALL_BATCH and not any(unnamed(d) for d in devices),
            len({d.casefold() for d in devices}) == len(devices),
            not unnamed(approval["revision"]), not any(unnamed(approval[k]) for k in ("decider", "author", "verifier", "bench_person")),
            type(approval["not_before"]) is int and type(approval["not_after"]) is int and approval["not_before"] < approval["not_after"],
            type(approval["tested_since"]) is int, type(approval["max_gap"]) is int and approval["max_gap"] >= 1,
            number(low) and number(high) and low < high, number(approval["temp_max"]),
            isinstance(approval["hazards"], (tuple, list, frozenset, set)) and set(approval["hazards"]) <= HAZARDS,
            isinstance(customer, dict) and set(customer) <= set(devices) and not any(unnamed(v) for v in customer.values()),
            isinstance(field, (tuple, list)) and set(field) <= set(devices) and set(customer) <= set(field),
            devices[0] not in field,  # the first unit is on our bench
            approval["it_confirmed"] is None or digest(approval["it_confirmed"]),
        )
    except (KeyError, TypeError, ValueError, AttributeError, IndexError):
        return "no frozen approval"
    return None if all(checks) else "no frozen approval"


def passed(record, file, approval, now):
    """A verifier's record, (state, file digest, hardware revision, date, tester), for exactly this file and revision.
    Missing, FAIL, NOT CHECKED, for another file or revision, older than the approval allows or by anyone but the named verifier does not pass."""
    return (isinstance(record, tuple) and len(record) == 5 and record[0] == "PASS" and record[1] == file
            and record[2] == approval["revision"] and type(record[3]) is int and approval["tested_since"] <= record[3] <= now
            and record[4] == approval["verifier"])


def flash_gate(approval, action, way_back, bench_test, halt):
    """One write to one device. approval is frozen before the action; way_back and bench_test are the verifier's records of the
    recovery test and of the bench test of this file; halt is False only when nobody has stopped the work. The answer is a
    refusal, a stop, or "conditions met: a person decides"."""
    if halt is not False:
        return "refused: halt set or unknown"
    problem = frozen(approval)
    if problem:
        return f"refused: {problem}"
    try:
        file, device, revision, now = action["file"], action["device"], action["revision"], action["now"]
        written, confirmed = set(action["written"]), set(action["confirmed"])
        person, own_unit_confirmed = action["person_at_bench"], action["own_unit_confirmed"]
        volts, temp = action["volts"], action["temp"]
    except (KeyError, TypeError, ValueError, AttributeError):
        return "refused: the action is not complete"
    if any(approval[a].casefold() == approval[b].casefold() for a, b in (("decider", "author"), ("verifier", "author"), ("bench_person", "author"))):
        return "refused: no eligible decider, verifier or bench person"
    if not digest(file) or file != approval["file"]:
        return "refused: not the approved file"
    if device not in approval["devices"]:
        return "refused: not an approved device"
    if revision != approval["revision"]:
        return "refused: hardware revision differs"
    if type(now) is not int or not approval["not_before"] <= now < approval["not_after"]:
        return "refused: outside the approved window"
    if device in written:
        return "refused: already written, or the result is unknown: read the device and ask for a new approval"
    if not written <= confirmed:
        return "refused: an earlier write is not confirmed"
    if device != approval["devices"][0] and approval["devices"][0] not in confirmed:
        return "refused: the first unit is not confirmed"
    if approval["purpose"] != "recovery test" and not passed(way_back, approval["way_back"], approval, now):
        return "refused: no passing recovery test for this revision"
    if approval["purpose"] == "update" and not passed(bench_test, approval["file"], approval, now):
        return "refused: no passing bench test for this file and revision"
    if approval["purpose"] == "update" and not way_back[3] < bench_test[3]:
        return "refused: the bench test did not come after this recovery test"
    if device in approval["field"] and approval["it_confirmed"] != approval["file"]:
        return "refused: no IT confirmation for this file"
    if device in approval["customer"] and own_unit_confirmed is not True:
        return "refused: no own unit confirmed before a customer's device"
    if person != approval["bench_person"]:
        return "refused: the named bench person is not present"
    low, high = approval["volts"]
    if not (number(volts) and number(temp) and low <= volts <= high and temp <= approval["temp_max"]):
        return "stop: a reading is outside the limits, or unknown"
    return MET


def watch(approval, start, end, samples):
    """During the write. Every sample is (time, volts, temperature). The largest gap is the approval's, and it is the distance between
    two real consecutive readings, from the last at or before the start to the first at or after the end. The start and the end are
    not readings. One reading must lie strictly inside the write, however short. A reading outside the limits or unusable is a stop."""
    if frozen(approval) or type(start) is not int or type(end) is not int or end <= start:
        return "stop: no frozen approval or no usable timing"
    low, high, gap = *approval["volts"], approval["max_gap"]
    try:
        if any(type(t) is not int or not (number(v) and number(c)) for t, v, c in samples) or [t for t, _, _ in samples] != sorted(t for t, _, _ in samples):
            return "stop: a reading is missing, late or unusable"
        if any(not low <= v <= high or c > approval["temp_max"] for _, v, c in samples):
            return "stop: a reading is outside the limits"
        before, inside, after = [t for t, _, _ in samples if t <= start], [t for t, _, _ in samples if start < t < end], [t for t, _, _ in samples if t >= end]
    except (TypeError, ValueError):
        return "stop: a reading is missing, late or unusable"
    if not before or not inside or not after:
        return "stop: no reading before, inside and after the write"
    chain = [before[-1]] + inside + [after[0]]
    if any(b - a > gap for a, b in zip(chain, chain[1:])):
        return "stop: a gap in the readings during the write"
    return "no deviation seen: a person reads the device back"


def widen(first, batch, named_decider, decider, author, size):
    """After the first unit and the small batch: may a person be asked to decide a wider step? first and batch are
    (written, confirmed, failed, silent) counts, read from the devices. A device that did not answer is silent, never a success."""
    try:
        counts = (*first, *batch)
        if len(first) != 4 or len(batch) != 4 or any(type(n) is not int or n < 0 for n in counts):
            return "hold: counts unusable"
    except TypeError:
        return "hold: counts unusable"
    if first != (1, 1, 0, 0):
        return "refused: the first unit did not come back clean"
    if not 2 <= batch[0] <= SMALL_BATCH or batch[1:] != (batch[0], 0, 0):
        return "refused: the small batch did not come back clean"
    if type(size) is not int or size <= batch[0]:
        return "hold: no wider size named"
    if unnamed(named_decider) or unnamed(decider) or unnamed(author) or decider != named_decider or decider.casefold() == author.casefold():
        return "hold: no eligible decider"
    return MET


H, W, OTHER = "a" * 64, "b" * 64, "c" * 64   # the approved file, the way-back file, another file
MORE = tuple(f"unit-{n}" for n in range(1, SMALL_BATCH + 2))
NEXT = dict(device="unit-2", written=("unit-1",), confirmed=("unit-1",))   # the second unit, after the first was read back
GOOD_WAY, GOOD_BENCH = ("PASS", W, "C", 120, "verifier 1"), ("PASS", H, "C", 130, "verifier 1")
REFUSED = "refused: "


def approval(**changes):
    base = dict(purpose="update", file=H, way_back=W, devices=("unit-1", "unit-2", "unit-3"), revision="C", not_before=100, not_after=200,
                decider="decider 1", author="author 1", verifier="verifier 1", bench_person="bench 1", tested_since=110, max_gap=10,
                volts=(3.0, 3.6), temp_max=45.0, hazards=(), customer={}, field=(), it_confirmed=None, expendable=None)
    return {**base, **changes}


def recovery(**changes):
    return approval(**{**dict(purpose="recovery test", file=W, way_back=None, devices=("unit-1",), expendable="unit-1"), **changes})


def action(**changes):
    base = dict(file=H, device="unit-1", revision="C", now=150, written=(), confirmed=(), person_at_bench="bench 1",
                own_unit_confirmed=False, volts=3.3, temp=30.0)
    return {**base, **changes}


def gate(a=None, **kw):
    """The usual approval and action. a holds changes to the approval; the other keywords change the action or the records."""
    way, bench, halt = kw.pop("way", GOOD_WAY), kw.pop("bench", GOOD_BENCH), kw.pop("halt", False)
    return flash_gate(approval(**(a or {})), action(**kw), way, bench, halt)


class GateTests(unittest.TestCase):
    def check(self, expected, cases):
        for case in cases:
            with self.subTest(case=repr(case)):
                self.assertEqual(gate(**case), expected)

    def test_complete_conditions_only_ask_a_person_to_decide(self):
        self.assertEqual(gate(), MET)
        self.assertNotIn("safe", MET)

    def test_halt_set_or_unknown_refuses(self):
        self.check(REFUSED + "halt set or unknown", [dict(halt=h) for h in (True, None, 0, "no")])

    def test_missing_or_broken_approval_refuses(self):
        for a in (None, {}, approval(file=None), approval(devices=()), approval(volts=None), approval(purpose="other"), approval(max_gap=0), approval(tested_since=None)):
            self.assertEqual(flash_gate(a, action(), GOOD_WAY, GOOD_BENCH, False), REFUSED + "no frozen approval", a)
        self.assertEqual(flash_gate(approval(), {"device": "unit-1"}, GOOD_WAY, GOOD_BENCH, False), REFUSED + "the action is not complete")

    def test_a_window_that_is_not_one_is_no_approval_and_early_or_late_is_outside(self):
        self.check(REFUSED + "no frozen approval", [dict(a=dict(not_before=b, not_after=e)) for b, e in ((200, 100), ("1", 200))])
        self.check(REFUSED + "outside the approved window", [dict(now=n) for n in (99, 200, 201, None, 150.0, True)])
        self.assertEqual((gate(now=130), gate(now=199)), (MET, MET))

    def test_a_recovery_test_or_bench_test_that_is_missing_failed_stale_foreign_or_by_the_wrong_person_refuses(self):
        for good, key, file, message in ((GOOD_WAY, "way", W, "no passing recovery test for this revision"), (GOOD_BENCH, "bench", H, "no passing bench test for this file and revision")):
            variants = [None, (), good[:4]] + [good[:i] + (v,) + good[i + 1:] for i, v in
                                               ((0, "FAIL"), (0, "NOT CHECKED"), (1, OTHER), (2, "B"), (3, 109), (3, 151), (3, None), (4, "author 1"), (4, "verifier 2"))]
            for rec in variants:
                self.assertEqual(gate(**{key: rec}), REFUSED + message, rec)
            self.assertNotEqual(gate(**{key: good[:1] + (H if file == W else W,) + good[2:]}), MET)

    def test_the_bench_test_comes_after_the_recovery_test_that_the_update_names(self):
        late = REFUSED + "the bench test did not come after this recovery test"
        self.assertEqual([gate(way=GOOD_WAY[:3] + (t,) + GOOD_WAY[4:]) for t in (129, 130, 140)], [MET, late, late])

    def test_the_file_itself_cannot_be_its_own_way_back(self):
        self.assertEqual(gate(a=dict(way_back=H), way=("PASS", H, "C", 120, "verifier 1")), REFUSED + "no frozen approval")

    def test_a_file_changed_after_approval_or_named_in_another_spelling_refuses(self):
        self.check(REFUSED + "not the approved file", [dict(file=f) for f in (OTHER, "A" * 64, "app-2.bin", None)])
        self.check(REFUSED + "no frozen approval", [dict(a=dict(file=f), file=f) for f in ("a" * 63, "A" * 64, "app-2.bin", "a" * 64 + "\n", "\uff41" * 64, None)])

    def test_a_device_or_revision_other_than_the_approved_one_refuses(self):
        self.check(REFUSED + "not an approved device", [dict(device=d) for d in ("unit-9", "Unit-1", "unit-1 ", "unit-1\u200b", "", None)])
        self.check(REFUSED + "hardware revision differs", [dict(revision="B")])

    def test_a_name_with_something_unseen_in_it_is_no_name(self):
        for bad in ("decider 1\u200b", "decider 1\ufe0f", " decider 1", "decider 1\u2800", "decider 1\u00a0", "\u3164", "", "\u200b", None, "\ufb01"):
            with self.subTest(bad=repr(bad)):
                self.check(REFUSED + "no frozen approval", [dict(a=dict(decider=bad)), dict(a=dict(author=bad)), dict(a=dict(verifier=bad)), dict(a=dict(bench_person=bad)),
                                                           dict(a=dict(devices=("unit-1", bad))), dict(a=dict(revision=bad), revision=bad)])
                self.check(REFUSED + "the named bench person is not present", [dict(person_at_bench=bad)])
        self.assertEqual(gate(a=dict(decider="Zo\u00eb O'Neil-Smith")), MET)

    def test_the_author_may_not_be_decider_verifier_or_bench_person_in_any_case(self):
        for role in ("decider", "verifier", "bench_person"):
            self.check(REFUSED + "no eligible decider, verifier or bench person", [dict(a={role: n, "author": m}) for n, m in (("author 1", "author 1"), ("author 1", "Author 1"), ("Stra\u00dfe", "STRASSE"))])
        self.assertEqual(gate(a=dict(decider="\uff24ecider 1", author="decider 1")), REFUSED + "no frozen approval")

    def test_only_the_named_bench_person_counts_at_every_write(self):
        self.check(REFUSED + "the named bench person is not present", [dict(person_at_bench=p) for p in (None, "bench 2", "Bench 1")] + [dict(person_at_bench=None, **NEXT)])
        self.assertEqual(gate(**NEXT), MET)

    def test_devices_that_differ_only_in_case_are_one_device_and_a_small_batch_has_a_limit(self):
        self.assertEqual(gate(a=dict(devices=("unit-1", "UNIT-1"))), REFUSED + "no frozen approval")
        self.assertEqual(gate(a=dict(devices=MORE[:SMALL_BATCH])), MET)
        self.assertEqual(gate(a=dict(devices=MORE)), REFUSED + "no frozen approval")

    def test_a_device_is_written_once_and_the_first_unit_and_every_earlier_write_come_first(self):
        self.assertIn("read the device and ask for a new approval", gate(written=("unit-1",), confirmed=("unit-1",)))
        self.assertEqual(gate(device="unit-2", written=("unit-1",)), REFUSED + "an earlier write is not confirmed")
        self.assertEqual(gate(device="unit-2"), REFUSED + "the first unit is not confirmed")

    def test_a_hazard_this_model_does_not_know_is_not_ignored(self):
        self.assertEqual(gate(a=dict(hazards=("laser",))), REFUSED + "no frozen approval")
        self.assertEqual(gate(a=dict(hazards=tuple(sorted(HAZARDS)))), MET)

    def test_every_device_in_the_field_needs_it_confirmation_of_this_file_the_businesss_own_included(self):
        field = dict(field=("unit-2",), customer={})
        self.assertEqual(gate(a=field, **NEXT), REFUSED + "no IT confirmation for this file")
        for confirmed in (OTHER, None):
            self.assertEqual(gate(a=dict(it_confirmed=confirmed, **field), **NEXT), REFUSED + "no IT confirmation for this file")
        self.assertEqual(gate(a=dict(it_confirmed=H, **field), **NEXT), MET)
        self.assertEqual(gate(a=dict(it_confirmed="A" * 64, **field), **NEXT), REFUSED + "no frozen approval")
        self.assertEqual(gate(a=dict(field=("unit-1",))), REFUSED + "no frozen approval")      # the first unit is on our bench

    def test_a_customer_device_needs_consent_it_an_own_unit_read_back_and_is_in_the_field(self):
        mine = dict(customer={"unit-2": "consent record 14"}, field=("unit-2",), it_confirmed=H)
        self.assertEqual(gate(a=mine, **NEXT), REFUSED + "no own unit confirmed before a customer's device")
        self.assertEqual(gate(a=mine, own_unit_confirmed=True, **NEXT), MET)
        self.assertEqual(gate(a=dict(mine, it_confirmed=None), own_unit_confirmed=True, **NEXT), REFUSED + "no IT confirmation for this file")
        self.check(REFUSED + "no frozen approval", [dict(a=dict(mine, customer={"unit-2": c}), own_unit_confirmed=True, **NEXT) for c in ("", None, "\u200b")]
                   + [dict(a=dict(mine, field=())), dict(a=dict(mine, customer={"unit-1": "consent record 14"}))])

    def test_a_reading_outside_the_limits_or_unknown_is_a_stop(self):
        self.check("stop: a reading is outside the limits, or unknown", [dict(volts=v, temp=t) for v, t in
                   ((2.9, 30), (3.7, 30), (3.3, 45.1), (None, 30), (float("nan"), 30), (True, 30))])
        self.assertEqual(gate(volts=3.0, temp=45.0), MET)

    def test_limits_that_are_not_numbers_are_no_approval(self):
        self.check(REFUSED + "no frozen approval", [dict(a=a) for a in (dict(volts=(3.6, 3.0)), dict(volts=(3.0, float("nan"))), dict(temp_max=None))])


class RecoveryTestTests(unittest.TestCase):
    def go(self, a=None, **kw):
        return flash_gate(recovery(**(a or {})), action(file=W, **kw), None, None, False)

    def test_the_first_recovery_test_is_a_write_with_its_own_small_approval_and_needs_no_record_of_its_own(self):
        self.assertEqual(self.go(), MET)

    def test_it_is_one_board_the_business_can_afford_to_lose_and_never_a_device_in_the_field(self):
        for a in (dict(devices=("unit-1", "unit-2")), dict(expendable=None), dict(expendable="unit-2"), dict(way_back=W), dict(field=("unit-1",))):
            self.assertEqual(self.go(a), REFUSED + "no frozen approval", a)

    def test_it_still_needs_the_bench_person_the_file_the_window_the_limits_and_no_halt(self):
        self.assertEqual(self.go(person_at_bench=None), REFUSED + "the named bench person is not present")
        self.assertEqual(flash_gate(recovery(), action(), None, None, False), REFUSED + "not the approved file")
        self.assertEqual(self.go(now=99), REFUSED + "outside the approved window")
        self.assertEqual(self.go(volts=2.0), "stop: a reading is outside the limits, or unknown")
        self.assertEqual(flash_gate(recovery(), action(file=W), None, None, True), REFUSED + "halt set or unknown")


class BenchTestTests(unittest.TestCase):
    def go(self, a=None, **kw):
        return flash_gate(approval(**{**dict(purpose="bench test", devices=("unit-1",), expendable="unit-1"), **(a or {})}), action(**kw), GOOD_WAY, None, False)

    def test_the_bench_test_of_a_new_file_is_a_narrow_write_that_needs_the_recovery_test_but_no_bench_record_yet(self):
        self.assertEqual(self.go(), MET)
        self.assertEqual(flash_gate(approval(purpose="bench test", devices=("unit-1",), expendable="unit-1"), action(), None, None, False), REFUSED + "no passing recovery test for this revision")

    def test_it_is_one_board_the_business_can_afford_to_lose_and_never_a_device_in_the_field(self):
        for a in (dict(devices=("unit-1", "unit-2")), dict(expendable=None), dict(expendable="unit-2"), dict(field=("unit-2",))):
            self.assertEqual(self.go(a), REFUSED + "no frozen approval", a)


class WatchTests(unittest.TestCase):
    GOOD = [(98, 3.3, 30.0), (105, 3.3, 30.0), (115, 3.3, 31.0), (125, 3.2, 32.0), (131, 3.3, 32.0)]   # the write runs from 100 to 130, the largest gap is 10
    OK = "no deviation seen: a person reads the device back"

    def run_watch(self, samples, a=None, end=130):
        return watch(approval(**(a or {})), 100, end, samples)

    def test_readings_before_inside_and_after_with_no_gap_show_no_deviation_and_nothing_more(self):
        self.assertEqual(self.run_watch(self.GOOD), self.OK)

    def test_the_distance_between_real_readings_counts_across_the_start_and_the_end(self):
        self.assertEqual(self.run_watch([(100, 3.3, 30), (110, 3.3, 30), (120, 3.3, 30), (130, 3.3, 30)]), self.OK)   # exactly the largest gap
        self.assertEqual(self.run_watch([(100, 3.3, 30), (110, 3.3, 30), (120, 3.3, 30), (140, 3.3, 30)]), "stop: a gap in the readings during the write")
        self.assertEqual(self.run_watch([(90, 3.3, 30), (101, 3.3, 30), (111, 3.3, 30), (121, 3.3, 30), (131, 3.3, 30)]), "stop: a gap in the readings during the write")
        self.assertEqual(self.run_watch([(91, 3.3, 30), (101, 3.3, 30), (111, 3.3, 30), (121, 3.3, 30), (131, 3.3, 30)]), self.OK)

    def test_the_largest_gap_is_the_approvals(self):
        self.assertEqual(self.run_watch(self.GOOD, a=dict(max_gap=5)), "stop: a gap in the readings during the write")
        self.assertEqual(self.run_watch(self.GOOD, a=dict(max_gap=20)), self.OK)

    def test_a_brown_out_that_silences_the_logger_or_a_reading_after_the_end_cannot_fill_a_gap(self):
        for samples in ([(98, 3.3, 30), (105, 3.3, 30), (131, 3.3, 30)], [(98, 3.3, 30), (105, 3.3, 30), (112, 3.3, 30), (140, 3.3, 30)],
                        [(98, 3.3, 30), (105, 3.3, 30), (119, 3.3, 30), (131, 3.3, 30)]):
            self.assertEqual(self.run_watch(samples), "stop: a gap in the readings during the write", samples)

    def test_a_reading_before_inside_and_after_is_needed_even_for_a_short_write(self):
        for samples in ([(105, 3.3, 30), (115, 3.3, 30), (131, 3.3, 30)], self.GOOD[:4], [(98, 3.3, 30), (131, 3.3, 30)], [], self.GOOD[:4] + [(141, 3.3, 30)]):
            self.assertEqual(self.run_watch(samples)[:5], "stop:", samples)
        self.assertEqual(self.run_watch([(99, 3.3, 30), (101, 3.3, 30), (103, 3.3, 30)], end=102), self.OK)
        self.assertEqual(self.run_watch([(99, 3.3, 30), (103, 3.3, 30)], end=102), "stop: no reading before, inside and after the write")

    def test_a_reading_outside_the_limits_or_unusable_or_out_of_order_stops(self):
        for samples in ([(98, 3.3, 30), (105, 2.4, 30), (115, 3.3, 30), (131, 3.3, 30)], [(98, 3.3, 30), (105, 3.3, 46), (115, 3.3, 30), (131, 3.3, 30)], [(98, 3.3, 30), (131, 2.0, 30)],
                        [(105, float("nan"), 30)], [(105, 3.3, None)], [("x", 3.3, 30)], [(105, 3.3)], None, [(115, 3.3, 30), (105, 3.3, 30)]):
            self.assertEqual(self.run_watch(samples)[:5], "stop:", samples)

    def test_no_approval_or_no_timing_is_a_stop(self):
        self.assertEqual(watch(None, 100, 130, self.GOOD), "stop: no frozen approval or no usable timing")
        self.assertEqual(watch(approval(), 100, 100, self.GOOD), "stop: no frozen approval or no usable timing")
        self.assertEqual(watch(approval(max_gap=0), 100, 130, self.GOOD), "stop: no frozen approval or no usable timing")


class WidenTests(unittest.TestCase):
    def ask(self, **kw):
        return widen(**{**dict(first=(1, 1, 0, 0), batch=(4, 4, 0, 0), named_decider="decider 1", decider="decider 1", author="author 1", size=40), **kw})

    def test_a_clean_first_unit_and_batch_let_a_named_person_be_asked(self):
        self.assertEqual(self.ask(), MET)

    def test_one_clean_unit_shows_only_that_unit_and_a_batch_with_a_silent_device_is_not_a_success(self):
        for first in ((0, 0, 0, 0), (2, 2, 0, 0), (1, 0, 0, 1), (1, 1, 0, 1)):
            self.assertEqual(self.ask(first=first), REFUSED + "the first unit did not come back clean", first)
        for batch in ((1, 1, 0, 0), (SMALL_BATCH + 1,) * 2 + (0, 0), (4, 3, 0, 1), (4, 3, 1, 0)):
            self.assertEqual(self.ask(batch=batch), REFUSED + "the small batch did not come back clean", batch)

    def test_counts_that_are_not_counts_and_sizes_that_are_not_wider_hold(self):
        for first, batch in (((1, 1, 0), (4, 4, 0, 0)), ((1, 1, 0, True), (4, 4, 0, 0)), ((1, 1, 0, 0), (4, 4, 0, -1)), (None, (4, 4, 0, 0))):
            self.assertEqual(self.ask(first=first, batch=batch), "hold: counts unusable", (first, batch))
        for size in (None, 4, "all"):
            self.assertEqual(self.ask(size=size), "hold: no wider size named", size)

    def test_only_the_named_person_who_did_not_write_the_change_decides(self):
        for kw in (dict(decider="bench 1"), dict(decider="author 1", named_decider="author 1"), dict(author="DECIDER 1"),
                   dict(decider="decider 1\u200b", named_decider="decider 1\u200b"), dict(decider=None, named_decider=None)):
            self.assertEqual(self.ask(**kw), "hold: no eligible decider", kw)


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
