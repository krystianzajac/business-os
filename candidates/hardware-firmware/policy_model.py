"""Offline reference for the flash gate: what must be true before a person decides to let one file be written to a device.

Run with python3 -I policy_model.py. All inputs are invented. It calculates and refuses. It never says a write is safe:
the most it says is "conditions met: a person decides". It reads no device, proves no identity and grants no authority.
It checks invented examples only: no device has been written with it and no business has run it.
"""

import math
import re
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
        devices, customer = approval["devices"], approval["customer"]
        low, high = approval["volts"]
        checks = (
            digest(approval["file"]), digest(approval["way_back"]) and approval["way_back"] != approval["file"],
            isinstance(devices, (tuple, list)) and 1 <= len(devices) <= SMALL_BATCH and not any(unnamed(d) for d in devices),
            len({d.casefold() for d in devices}) == len(devices),
            not unnamed(approval["revision"]), not unnamed(approval["decider"]), not unnamed(approval["author"]),
            type(approval["not_before"]) is int and type(approval["not_after"]) is int and approval["not_before"] < approval["not_after"],
            number(low) and number(high) and low < high, number(approval["temp_max"]),
            isinstance(approval["hazards"], (tuple, list, frozenset, set)) and set(approval["hazards"]) <= HAZARDS,
            isinstance(customer, dict) and set(customer) <= set(devices) and not any(unnamed(v) for v in customer.values()),
            devices[0] not in customer,  # the first unit is one of ours
        )
    except (KeyError, TypeError, ValueError, AttributeError, IndexError):
        return "no frozen approval"
    return None if all(checks) else "no frozen approval"


def flash_gate(approval, action, way_back, halt):
    """One write to one device. approval is frozen before the action; action is what is about to happen; way_back is
    the record of the tested way back, (state, digest of the way-back file, revision); halt is False only when nobody
    has stopped the work. The answer is a refusal, a stop, or "conditions met: a person decides"."""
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
    if approval["decider"].casefold() == approval["author"].casefold():
        return "refused: no eligible decider"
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
    if not (isinstance(way_back, tuple) and len(way_back) == 3 and way_back[0] == "tested"
            and way_back[1] == approval["way_back"] and way_back[2] == approval["revision"]):
        return "refused: no tested way back for this file and revision"
    if device in approval["customer"] and own_unit_confirmed is not True:
        return "refused: no own unit confirmed before a customer's device"
    if (device == approval["devices"][0] or approval["hazards"]) and unnamed(person):
        return "refused: no person at the bench"
    low, high = approval["volts"]
    if not (number(volts) and number(temp) and low <= volts <= high and temp <= approval["temp_max"]):
        return "stop: a reading is outside the limits, or unknown"
    return MET


def watch(approval, start, end, samples, max_gap):
    """During the write. Every sample is (time, volts, temperature). A reading outside the limits, a missing one, or a gap
    longer than max_gap, at the start, in the middle or at the end, is a stop. A brown-out that also silences the logger is a gap."""
    if frozen(approval) or type(max_gap) is not int or max_gap < 1 or type(start) is not int or type(end) is not int or end <= start:
        return "stop: no frozen approval or no usable timing"
    low, high = approval["volts"]
    last = start
    try:
        for t, volts, temp in samples:
            if type(t) is not int or t < last or t - last > max_gap or not (number(volts) and number(temp)):
                return "stop: a reading is missing, late or unusable"
            if not low <= volts <= high or temp > approval["temp_max"]:
                return "stop: a reading is outside the limits"
            last = t
    except (TypeError, ValueError):
        return "stop: a reading is missing, late or unusable"
    return "stop: the record ends early" if end - last > max_gap else "no deviation seen: a person reads the device back"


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
GOOD_WAY = ("tested", W, "C")
REFUSED = "refused: "


def approval(**changes):
    base = dict(file=H, way_back=W, devices=("unit-1", "unit-2", "unit-3"), revision="C", not_before=100, not_after=200,
                decider="decider 1", author="author 1", volts=(3.0, 3.6), temp_max=45.0, hazards=(), customer={})
    return {**base, **changes}


def action(**changes):
    base = dict(file=H, device="unit-1", revision="C", now=150, written=(), confirmed=(), person_at_bench="bench 1",
                own_unit_confirmed=False, volts=3.3, temp=30.0)
    return {**base, **changes}


def gate(a=None, **kw):
    """The usual approval and action. a holds changes to the approval; the other keywords change the action, the way back or the halt."""
    way, halt = kw.pop("way", GOOD_WAY), kw.pop("halt", False)
    return flash_gate(approval(**(a or {})), action(**kw), way, halt)


class GateTests(unittest.TestCase):
    def check(self, expected, cases, **common):
        for case in cases:
            with self.subTest(case=repr(case)):
                self.assertEqual(gate(**{**common, **case}), expected)

    def test_complete_conditions_only_ask_a_person_to_decide(self):
        self.assertEqual(gate(), MET)
        self.assertNotIn("safe", MET)

    def test_halt_set_or_unknown_refuses(self):
        self.check(REFUSED + "halt set or unknown", [dict(halt=h) for h in (True, None, 0, "no")])

    def test_missing_or_broken_approval_refuses(self):
        for a in (None, {}, approval(file=None), approval(devices=()), approval(volts=None), approval(customer=None)):
            self.assertEqual(flash_gate(a, action(), GOOD_WAY, False), REFUSED + "no frozen approval", a)
        self.assertEqual(flash_gate(approval(), {"device": "unit-1"}, GOOD_WAY, False), REFUSED + "the action is not complete")

    def test_a_window_that_is_not_one_is_no_approval_and_early_or_late_is_outside(self):
        self.check(REFUSED + "no frozen approval", [dict(a=dict(not_before=b, not_after=e)) for b, e in ((200, 100), (100, 100), ("1", 200), (100, None))])
        self.check(REFUSED + "outside the approved window", [dict(now=n) for n in (99, 200, 201, None, 150.0, True)])
        self.assertEqual((gate(now=100), gate(now=199)), (MET, MET))

    def test_a_way_back_that_is_missing_stale_foreign_or_the_file_itself_refuses(self):
        self.check(REFUSED + "no tested way back for this file and revision",
                   [dict(way=w) for w in (None, (), ("tested", W), ("planned", W, "C"), ("tested", None, "C"), ("tested", OTHER, "C"), ("tested", W, "B"))])
        self.assertEqual(gate(a=dict(way_back=H), way=("tested", H, "C")), REFUSED + "no frozen approval")

    def test_a_file_changed_after_approval_or_named_in_another_spelling_refuses(self):
        self.check(REFUSED + "not the approved file", [dict(file=f) for f in (OTHER, "A" * 64, "a" * 63, "app-2.bin", "a" * 64 + "\n", None, 12)])
        self.check(REFUSED + "no frozen approval", [dict(a=dict(file=f), file=f) for f in ("a" * 63, "A" * 64, "app-2.bin", "a" * 64 + "\n", "ａ" * 64, None)])

    def test_a_device_or_revision_other_than_the_approved_one_refuses(self):
        self.check(REFUSED + "not an approved device", [dict(device=d) for d in ("unit-9", "Unit-1", "unit-1 ", "unit-1​", "", None)])
        self.check(REFUSED + "hardware revision differs", [dict(revision="B")])

    def test_a_name_with_something_unseen_in_it_is_no_name(self):
        for bad in ("decider 1​", "decider 1️", " decider 1", "decider 1⠀", "decider 1 ", "ㅤ", "", "​", None, "ﬁ"):
            with self.subTest(bad=repr(bad)):
                self.check(REFUSED + "no frozen approval", [dict(a=dict(decider=bad)), dict(a=dict(author=bad)), dict(a=dict(devices=("unit-1", bad))), dict(a=dict(revision=bad), revision=bad)])
                self.check(REFUSED + "no person at the bench", [dict(person_at_bench=bad)])
        self.assertEqual(gate(a=dict(decider="Zoë O'Neil-Smith")), MET)

    def test_the_same_person_on_both_sides_refuses_in_any_case_and_a_second_spelling_is_no_name(self):
        self.check(REFUSED + "no eligible decider", [dict(a=dict(decider=d, author=a)) for d, a in (("decider 1", "decider 1"), ("decider 1", "Decider 1"), ("Straße", "STRASSE"))])
        self.assertEqual(gate(a=dict(decider="Ｄecider 1", author="decider 1")), REFUSED + "no frozen approval")

    def test_devices_that_differ_only_in_case_are_one_device_and_a_small_batch_has_a_limit(self):
        self.assertEqual(gate(a=dict(devices=("unit-1", "UNIT-1"))), REFUSED + "no frozen approval")
        self.assertEqual(gate(a=dict(devices=MORE[:SMALL_BATCH])), MET)
        self.assertEqual(gate(a=dict(devices=MORE)), REFUSED + "no frozen approval")

    def test_a_device_is_written_once_and_the_first_unit_and_every_earlier_write_come_first(self):
        self.assertIn("read the device and ask for a new approval", gate(written=("unit-1",), confirmed=("unit-1",)))
        self.assertEqual(gate(device="unit-2", written=("unit-1",)), REFUSED + "an earlier write is not confirmed")
        self.assertEqual(gate(device="unit-2"), REFUSED + "the first unit is not confirmed")
        self.assertEqual(gate(person_at_bench=None, **NEXT), MET)

    def test_the_first_unit_needs_a_person_and_so_does_every_unit_while_a_hazard_is_present(self):
        self.assertEqual(gate(person_at_bench=None), REFUSED + "no person at the bench")
        for hazard in sorted(HAZARDS):
            with self.subTest(hazard=hazard):
                self.assertEqual(gate(a=dict(hazards=(hazard,)), person_at_bench=None, **NEXT), REFUSED + "no person at the bench")
                self.assertEqual(gate(a=dict(hazards=(hazard,)), **NEXT), MET)
        self.assertEqual(gate(a=dict(hazards=("laser",))), REFUSED + "no frozen approval")

    def test_a_customer_device_needs_consent_an_own_unit_read_back_and_is_never_the_first_unit(self):
        customer = {"unit-2": "consent record 14"}
        self.assertEqual(gate(a=dict(customer=customer), **NEXT), REFUSED + "no own unit confirmed before a customer's device")
        self.assertEqual(gate(a=dict(customer=customer), own_unit_confirmed=True, **NEXT), MET)
        self.check(REFUSED + "no frozen approval", [dict(a=dict(customer={"unit-2": c}), own_unit_confirmed=True, **NEXT) for c in ("", None, "​")]
                   + [dict(a=dict(customer={"unit-1": "consent record 14"})), dict(a=dict(customer={"unit-9": "consent record 14"}))])

    def test_a_reading_outside_the_limits_or_unknown_is_a_stop(self):
        self.check("stop: a reading is outside the limits, or unknown", [dict(volts=v, temp=t) for v, t in
                   ((2.9, 30), (3.7, 30), (3.3, 45.1), (None, 30), (3.3, None), (float("nan"), 30), (3.3, float("inf")), (True, 30), ("3.3", 30))])
        self.assertEqual(gate(volts=3.0, temp=45.0), MET)

    def test_limits_that_are_not_numbers_are_no_approval(self):
        self.check(REFUSED + "no frozen approval", [dict(a=a) for a in (dict(volts=(3.6, 3.0)), dict(volts=(3.0, float("nan"))), dict(volts=(3.0, 3.0)), dict(temp_max=float("nan")), dict(temp_max=None))])


class WatchTests(unittest.TestCase):
    GOOD = [(105, 3.3, 30.0), (115, 3.3, 31.0), (125, 3.2, 32.0), (130, 3.3, 32.0)]

    def run_watch(self, samples, **kw):
        return watch(**{**dict(approval=approval(), start=100, end=130, samples=samples, max_gap=10), **kw})

    def test_readings_inside_the_limits_with_no_gap_show_no_deviation_and_nothing_more(self):
        self.assertEqual(self.run_watch(self.GOOD), "no deviation seen: a person reads the device back")

    def test_a_brown_out_is_a_stop_and_so_is_one_that_silences_the_logger(self):
        self.assertEqual(self.run_watch([(105, 3.3, 30), (115, 2.4, 30), (125, 3.3, 30), (130, 3.3, 30)]), "stop: a reading is outside the limits")
        self.assertEqual(self.run_watch([(105, 3.3, 30), (130, 3.3, 30)]), "stop: a reading is missing, late or unusable")

    def test_no_readings_at_the_start_or_the_end_is_a_stop(self):
        self.assertEqual(self.run_watch([]), "stop: the record ends early")
        self.assertEqual(self.run_watch(self.GOOD[:2]), "stop: the record ends early")
        self.assertEqual(self.run_watch(self.GOOD[2:]), "stop: a reading is missing, late or unusable")

    def test_heat_unusable_or_out_of_order_readings_stop(self):
        for samples in ([(105, 3.3, 46)], [(105, float("nan"), 30)], [(105, 3.3, None)], [("x", 3.3, 30)], [(105, 3.3)], None,
                        [(109, 3.3, 30), (105, 3.3, 30), (114, 3.3, 30), (124, 3.3, 30), (130, 3.3, 30)]):
            self.assertTrue(self.run_watch(samples).startswith("stop"), samples)

    def test_no_approval_or_no_timing_is_a_stop(self):
        for kw in (dict(approval=None), dict(max_gap=0), dict(max_gap=None), dict(end=100), dict(start=None)):
            self.assertEqual(self.run_watch(self.GOOD, **kw), "stop: no frozen approval or no usable timing")


class WidenTests(unittest.TestCase):
    def ask(self, **kw):
        return widen(**{**dict(first=(1, 1, 0, 0), batch=(4, 4, 0, 0), named_decider="decider 1", decider="decider 1", author="author 1", size=40), **kw})

    def test_a_clean_first_unit_and_batch_let_a_named_person_be_asked(self):
        self.assertEqual(self.ask(), MET)

    def test_no_first_unit_or_no_clean_batch_means_no_wider_step_and_a_silent_device_is_not_a_success(self):
        for first in ((0, 0, 0, 0), (2, 2, 0, 0), (1, 0, 0, 1), (1, 1, 1, 0), (1, 1, 0, 1)):
            self.assertEqual(self.ask(first=first), REFUSED + "the first unit did not come back clean", first)
        for batch in ((1, 1, 0, 0), (SMALL_BATCH + 1,) * 2 + (0, 0), (4, 3, 0, 1), (4, 3, 1, 0), (4, 4, 0, 1)):
            self.assertEqual(self.ask(batch=batch), REFUSED + "the small batch did not come back clean", batch)

    def test_counts_that_are_not_counts_and_sizes_that_are_not_wider_hold(self):
        for first, batch in (((1, 1, 0), (4, 4, 0, 0)), ((1, 1, 0, True), (4, 4, 0, 0)), ((1, 1, 0, 0), None), ((1, 1, 0, 0), (4, 4, 0, -1)), (None, (4, 4, 0, 0))):
            self.assertEqual(self.ask(first=first, batch=batch), "hold: counts unusable", (first, batch))
        for size in (None, 4, 3, "all", True):
            self.assertEqual(self.ask(size=size), "hold: no wider size named", size)

    def test_only_the_named_person_who_did_not_write_the_change_decides(self):
        for kw in (dict(decider="bench 1"), dict(decider="author 1", named_decider="author 1"), dict(author="DECIDER 1"),
                   dict(decider="decider 1​", named_decider="decider 1​"), dict(decider=None, named_decider=None)):
            self.assertEqual(self.ask(**kw), "hold: no eligible decider", kw)


if __name__ == "__main__":
    unittest.main(verbosity=2)
