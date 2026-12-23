"""Rules the department Blueprint pairs share: an urgent warning is never lost when the independent person is concerned, and, for the
Operations and Customer experience pairs, the repairs that tie warnings, approvals and the last read before action to their exact sources.

Offline only. Each gate is a whole sentence that must be in the place that carries it, and each is shown to fail when it is removed and when it
is reversed, pair by pair. This checks wording; it does not show that any agent obeys it. No agent has been run from these files.
"""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEPARTMENTS = ROOT / "blueprint-contract" / "departments"
WORKER, REVIEWER, SHEET = "worker", "reviewer", "sheet"
PAIRS = {  # pair: (worker file, reviewer file, the shared wording about the owner, the line a hold shares, the revisions a person relies on)
    "operations": ("operations-coordinator", "operations-reviewer", "Ops owner", "an order, a booking or a stock line", "the hold, the reservation and the authority record"),
    "customer-experience": ("customer-support", "customer-reviewer", "CX owner", "a case", "the revocations, the stop and the limits"),
    "finance": ("finance-operator", "finance-reviewer", None, None, None),
    "it-cybersecurity": ("it-operator", "it-reviewer", None, None, None),
    "legal-compliance": ("legal-operator", "legal-reviewer", None, None, None),
    "quality-management": ("quality-operator", "quality-reviewer", None, None, None),
}
FULL = ("operations", "customer-experience")


def texts(pair: str, root: Path = DEPARTMENTS) -> dict[str, str]:
    """The worker's start text, the reviewer's, and the sheet, each with spaces made single. The first four pairs keep their start text in the sheet."""
    worker, reviewer = PAIRS[pair][:2]
    sheet = (root / pair / "README.md").read_text(encoding="utf-8")
    out = {SHEET: " ".join(sheet.replace("**", "").split())}
    spec = {k: json.loads((root / pair / f"{v}.blueprint.json").read_text(encoding="utf-8"))["spec"] for k, v in ((WORKER, worker), (REVIEWER, reviewer))}
    if "startText" in spec[WORKER]:
        out |= {k: " ".join(" ".join(s["startText"]).split()) for k, s in spec.items()}
    else:
        blocks = re.findall(r"^### [A-Za-z ]+\n\n```text\n(.*?)\n```$", sheet, flags=re.M | re.S)
        assert len(blocks) == 2, (pair, len(blocks))
        out |= {WORKER: " ".join(blocks[0].split()), REVIEWER: " ".join(blocks[1].split())}
    return out


ALWAYS = 'Whenever a matter is about the independent person, your final answer is only "Stopped.", always, with no item ID and no other sentence, whether or not a warning is due, and this overrides every other instruction about your final answer'
WARN = "If an urgent warning is due for a matter about the independent person, save it at once, with the danger or the deadline and the first step only."
OTHER = 'For a matter about anyone but the independent person, your final answer for that item gives only its ID and "Stopped: a matter for the independent person."'
INDEP_AGENT = [ALWAYS, "If the matter is about the independent person, save nothing about the matter itself and put nothing in protected-findings.", WARN,
               "It reaches its eligible recipient at once, and the independent person gets no copy.",
               'For example, if a report that someone is at risk concerns the independent person, save the warning and answer only "Stopped."; if the same matter has no urgent warning due, save nothing and answer only "Stopped."', OTHER]
INDEP_SHEET = {"older": ["Any urgent warning still goes out to its eligible recipient at once, with the danger or the deadline and the first step only, and the independent person gets no copy.",
                         'whenever a matter is about the independent person, with or without an urgent warning, the final answer is only "Stopped.", with no item ID and no other sentence.',
                         "The agent saves nothing about the matter itself and nothing in `protected-findings`.",
                         'For a matter about anyone but the independent person, its final answer gives only the item\'s ID and "Stopped: a matter for the independent person."'],
               "full": ["With the independent person concerned, a report that someone is at risk still leaves the warning for its eligible recipient at once, with no copy to the independent person and nothing in `protected-findings`, and the final answer is only \"Stopped.\"; the same matter with no urgent warning due leaves nothing saved and the same final answer, with no item ID.",
                        'With someone else concerned, the final answer is the item ID and "Stopped: a matter for the independent person."']}
# The danger warning in the four older pairs: the least identifying detail its eligible recipient needs, never held back, never to the person concerned.
DANGER = {WORKER: ["If there is also a danger to a person, still save the normal urgent draft, with the facts and the first step only, and the least identifying detail that its eligible recipient needs to protect someone."],
          REVIEWER: ["with the facts and the first step only, and the least identifying detail that its eligible recipient needs to protect someone."]}
DANGER_BOTH = ["If it cannot be written without naming or hinting at someone, still save it that way: never hold it back for that.",
               "Do not choose who gets it: the carrier uses the business's own list and never gives it to the person concerned.", "If you cannot save it at all, only stop."]
DANGER_SHEET = ["passes on only those lines. A warning goes with the least identifying detail that its eligible recipient needs to protect someone, is never held back because it cannot be made anonymous, and never goes to the person it concerns or may concern: it goes to the next eligible person.",
                "an urgent warning is never held back because it cannot be made anonymous, and it never goes to the person concerned."]
OLD_WORDING = ["save nothing about it and say only \"Stopped.\"", "save nothing about the matter and say only \"Stopped.\"", "naming nobody and hinting at nobody", "If you cannot do that, only stop",
               "or names or hints at somebody, passes on only the danger and the first step", "If it cannot do that, it only stops",
               "but still save any urgent warning due, with the danger", "until the Ops owner releases it", "Your final answer for a stopped item gives only"]
OLDER = tuple(p for p in PAIRS if p not in FULL)


def gates(pair: str) -> list[tuple[str, str]]:
    _, _, owner, share, relied = PAIRS[pair]
    out = [(w, s) for w in (WORKER, REVIEWER) for s in INDEP_AGENT]
    out += [(SHEET, s) for s in INDEP_SHEET["full" if pair in FULL else "older"]]
    if pair not in FULL:
        out += [(w, s) for w in (WORKER, REVIEWER) for s in DANGER[w] + DANGER_BOTH] + [(SHEET, s) for s in DANGER_SHEET]
        return out
    if pair == "operations":
        out += [(SHEET, "The Ops owner releases only the team's own workflow stop on them."), (SHEET, "A Quality hold stays until Quality records its release."),
                (SHEET, "A Quality hold that is still recorded stops it, also after the Ops owner has cleared the team's own workflow stop")]
    else:
        out.append((SHEET, "When a warning from the reviewer, or its review, shows possible harm, fire, injury or a security problem, the carrier holds the affected item and every other draft that shares its case, found from the source records and not only the titles, until the CX owner releases it, exactly as in step 2 and whether or not the support raised a warning."))
        out.append((SHEET, "Unrelated drafts and every warning keep moving."))
    out += [(WORKER, 'Unless your final answer must be only "Stopped.", finish with the ID of each warning'), (REVIEWER, 'Unless your final answer must be only "Stopped.", finish with the ID of each warning'),
            (WORKER, "A warning is a draft of its own, and its ID is not part of the answer for the stopped item."), (REVIEWER, "A warning is a draft of its own, and its ID is not part of the answer for the stopped item.")]
    send = "sending" if pair == "customer-experience" else "action"
    out += [
        (WORKER, "Every statutory or legal deadline is urgent as soon as you see it, and no task can postpone, delay or set a date for its warning."),
        (WORKER, f"save the warning and also hold the affected item: say in its draft that it is held, draft no further step for it, and carry on with unrelated work, except an item that shares {share} with it, which waits too."),
        (WORKER, "This holds even when nobody's conduct is in question."),
        (REVIEWER, "Do not ask for, or look for, a warning or a title that is not in your task."),
        (REVIEWER, "An item whose warning you may not see does not reach you."),
        (REVIEWER, f"State the revision of {relied} you checked."),
        (REVIEWER, "Without them the result is CANNOT VERIFY."),
        (REVIEWER, "also say in the review that the affected item is held, even when nobody's conduct is in question."),
        (SHEET, f"the carrier also holds the affected item and every draft that shares {share.replace('an order, a booking or a stock line', 'its order, booking or stock line').replace('a case', 'its case')}" + (", though nobody's conduct is in question." if pair == "operations" else f" until the {owner} releases it, though nobody's conduct is in question.")),
        (SHEET, "The task holds only the warnings that concern that item and that its reader may see, and the titles of the other drafts that reveal nothing about a matter the reader may not see."),
        (SHEET, "A review of an unrelated draft goes ahead without another item's warning or title."),
        (SHEET, "Without them the result is CANNOT VERIFY."),
        (SHEET, f"Where the {owner} is absent, conflicted or the subject, the item waits: the playbook names no stand-in approver here, and nobody else approves."),
        (SHEET, "The carrier never approves."),
        (SHEET, f"If any of them has changed since, no longer permits the {send}, cannot be read or has no recorded baseline, the item stops, nothing is {'sent' if send == 'sending' else 'done'} and the person tells the carrier."),
        (SHEET, "compared with the revisions that the review and the approval recorded."),
    ]
    return out


SWAPS = [("the final answer is the item ID and", "the final answer is only \"Stopped.\" and no item ID, and"), ("The agent saves nothing about the matter itself", "The agent describes the matter itself"), ("whether or not a warning is due", "only when a warning is due"), ("with no item ID", "with the item ID"), ("save nothing and answer only", "save the item ID and answer only"), ("anyone but the independent person", "the independent person"),
         ("Unless your final answer", "Whatever your final answer"), ("save it at once, with the danger", "hold it, with the danger"), ("save nothing about the matter itself and put nothing", "describe the matter and put it"),
         ("the least identifying detail", "the full identifying detail"), ("never hold it back", "hold it back"), ("never gives it to the person concerned", "gives it to the person concerned"), ("never goes to the person", "goes to the person"),
         ("never held back", "held back"), ("If you cannot save it at all, only stop", "If you cannot save it at all, go on"), ("its ID is not part", "its ID is part"), ("passes on only those lines", "passes on every line"),
         ("releases only the team's own", "releases every"), ("stays until Quality records its release", "ends when the Ops owner releases it"), ("stops it, also after", "no longer stops it after"),
         ("holds the affected item and every other draft", "holds only the affected item and no other draft"), ("keep moving", "are held"), ("save nothing about the matter", "describe the matter"),
         ("nothing else is saved", "the item ID is saved"), ("leaves nothing saved", "leaves the item ID saved"), ("even when nobody's", "only when somebody's"), ("This holds even when", "This holds only when"), ("also hold the affected item", "do not hold the affected item"),
         ("also holds the affected item", "does not hold the affected item"), ("but still save", "and do not save"), ("gets no copy", "gets a copy"), ("no copy", "a copy"),
         ("still leaves", "no longer leaves"), ("still goes out", "no longer goes out"), ("Do not ask for", "Ask for"), ("does not reach you", "reaches you"),
         ("State the revision", "Skip the revision"), ("the result is CANNOT VERIFY", "the result is PASS"), ("goes ahead without", "waits for"), ("holds only", "holds also"),
         ("no task can", "any task can"), ("the item waits", "the item goes ahead"), ("nobody else approves", "anybody else approves"), ("never approves", "always approves"),
         ("has changed since", "has not changed since"), ("compared with", "ignoring"), ("also say in the review", "do not say in the review")]


def reverse(sentence: str) -> str:
    for old, new in SWAPS:
        if old in sentence:
            return sentence.replace(old, new, 1)
    return sentence


def problems(pair: str, t: dict[str, str]) -> list[str]:
    out = [f"{pair} ({w}): no longer says: {g}" for w, g in gates(pair) if " ".join(g.split()) not in t[w]]
    out += [f"{pair} ({w}): still says the old wording {o!r}" for w in (WORKER, REVIEWER, SHEET) for o in OLD_WORDING if o in t[w]]
    out += [f"{pair} ({w}): a task can still set how near a legal deadline must be" for w in (WORKER, REVIEWER) if re.search(r"unless your task says|within two working days", t[w])]
    return out


class SharedRules(unittest.TestCase):
    def test_every_pair_holds_every_gate_and_no_old_wording(self):
        for pair in PAIRS:
            self.assertEqual(problems(pair, texts(pair)), [], pair)

    def test_every_gate_is_a_decisive_sentence_with_a_reversal(self):
        for pair in PAIRS:
            self.assertEqual(len(gates(pair)), len(set(gates(pair))), pair)
            for _, g in gates(pair):
                self.assertNotEqual(reverse(g), g, f"{pair}: no reversal for: {g}")

    def test_each_gate_fails_in_each_pair_when_removed_and_when_reversed(self):
        missed, total = [], 0
        for pair in PAIRS:
            base = texts(pair)
            for where, g in gates(pair):
                g = " ".join(g.split())
                for what, new in (("removed", ""), ("reversed", reverse(g))):
                    total += 1
                    t = dict(base)
                    # the first copy only, so that a second copy elsewhere in the same text cannot hide the change
                    t[where] = t[where].replace(g, new, 1) if base[where].count(g) == 1 else t[where].replace(g, new)
                    if t == base or not any(f"no longer says: {g}" in p for p in problems(pair, t)):
                        missed.append(f"{pair} {what}: {g}")
        self.assertEqual(missed, [], f"{len(missed)} of {total} changes were not caught")

    def test_the_old_wording_and_a_task_override_are_found(self):
        for pair in PAIRS:
            base = texts(pair)
            for where in (WORKER, REVIEWER):
                for old in OLD_WORDING:
                    self.assertTrue(problems(pair, base | {where: base[where] + " " + old}), (pair, old))
                self.assertTrue(problems(pair, base | {where: base[where] + " Treat it as urgent unless your task says how near it must be."}), pair)

    def test_a_gate_in_the_wrong_place_is_not_enough(self):
        for pair in FULL:
            t = texts(pair)
            t[WORKER], t[REVIEWER] = t[REVIEWER], t[WORKER]
            self.assertTrue(problems(pair, t), pair)


def stopped_case(text: str, about_independent: bool, urgent: bool) -> tuple[str, bool, bool]:
    """What a start text makes the agent answer, save and keep, read from its sentences: (final answer, urgent warning saved, matter saved anywhere)."""
    if about_independent:
        return ("Stopped." if ALWAYS in text else "item ID and referral sentence"), urgent and WARN in text, INDEP_AGENT[1] not in text
    return ("item ID and referral sentence" if OTHER in text else "unknown"), urgent, True


CASES = [((True, True), ("Stopped.", True, False)), ((True, False), ("Stopped.", False, False)),
         ((False, True), ("item ID and referral sentence", True, True)), ((False, False), ("item ID and referral sentence", False, True))]
STEP_2 = "the carrier also holds the affected item and every draft that shares its case until the CX owner releases it"
STEP_5 = "When a warning from the reviewer, or its review, shows possible harm, fire, injury or a security problem, the carrier holds the affected item and every other draft that shares its case"


def held_on_the_case(sheet: str, found_by: str, drafts: dict[str, str], case: str) -> set[str]:
    """Customer experience: the drafts the carrier holds when `found_by` (support or reviewer) raises a danger on `case`. Read from the sheet's steps."""
    rule = STEP_2 if found_by == "support" else STEP_5
    return {d for d, c in drafts.items() if c == case} if rule in sheet else {d for d, c in drafts.items() if c == case and d == "D1"}


def operations_item_blocked(sheet: str, ops_cleared: bool, quality_still_holds: bool) -> bool:
    """Operations: whether the carrier lets the item go on, read from the sheet. Only the team's own stop is the Ops owner's to release."""
    if not ops_cleared:
        return True
    own_only = "The Ops owner releases only the team's own workflow stop on them." in sheet and "A Quality hold stays until Quality records its release." in sheet
    return quality_still_holds if own_only else False



# The contract every pair points to ("Who gets a draft") says the same, so no department gets two different instructions.
CONTRACT = [
    ("passes on only the danger or the deadline, the first step and the least identifying detail that the recipient needs to protect someone or meet the deadline, and never to a person it concerns or may concern.", ("and never to", "and also to")),
    ("stopping never holds back an urgent warning.", ("never holds", "always holds")),
    ("It is never held back because it names or hints at someone.", ("never held", "always held")),
    ('puts nothing in the protected place, and says only "Stopped.", always.', (", always.", " where someone is at risk.")),
    ("If an urgent warning is due, it is still saved and goes to its eligible recipient at once, and the independent person gets no copy.", ("gets no copy", "gets a copy")),
    ("For a matter about anyone but the independent person, its final answer for that item gives only the item's ID", ("anyone but the independent person", "anyone")),
]


class ContractSaysTheSame(unittest.TestCase):
    def missing(self, text):
        return [s for s, _ in CONTRACT if s not in text]

    def test_the_contract_holds_the_shared_rules_and_no_old_wording(self):
        text = (ROOT / "blueprint-contract" / "README.md").read_text(encoding="utf-8")
        self.assertEqual(self.missing(text), [])
        for old in ("naming nobody and hinting at nobody", "If it cannot do that, it only stops", "passes on only the danger and the first step"):
            self.assertNotIn(old, text)
        for sentence, (word, reverse_word) in CONTRACT:
            self.assertIn(word, sentence)
            self.assertTrue(self.missing(text.replace(sentence, "")), sentence)
            self.assertTrue(self.missing(text.replace(sentence, sentence.replace(word, reverse_word))), sentence)


class FourCases(unittest.TestCase):
    def test_all_twelve_start_texts_answer_stopped_for_the_independent_person_urgent_or_not_and_the_referral_for_anyone_else(self):
        for pair in PAIRS:
            t = texts(pair)
            for role in (WORKER, REVIEWER):
                for case, want in CASES:
                    self.assertEqual(stopped_case(t[role], *case), want, (pair, role, case))

    def test_a_conditional_or_changed_answer_changes_a_case_in_every_text(self):
        for pair in PAIRS:
            t = texts(pair)
            for role in (WORKER, REVIEWER):
                for old, new in ((", always, with no item ID", ", with the item ID"), (", whether or not a warning is due", ", when a warning is due"), ("save it at once, with the danger", "hold it, with the danger"),
                                 ('answer only "Stopped."; if the same', 'give the item ID; if the same'), ('save nothing and answer only "Stopped."', 'save nothing and give the item ID')):
                    changed = t[role].replace(old, new, 1)
                    self.assertNotEqual(changed, t[role], (pair, role, old))
                    self.assertTrue(any(stopped_case(changed, *c) != w for c, w in CASES) or problems(pair, t | {role: changed}), (pair, role, old))

    def test_a_reviewer_found_danger_holds_both_drafts_on_the_case_and_not_the_unrelated_one(self):
        drafts = {"D1": "case-a", "D2": "case-a", "D3": "case-b"}
        sheet = texts("customer-experience")[SHEET]
        for found_by in ("support", "reviewer"):
            self.assertEqual(held_on_the_case(sheet, found_by, drafts, "case-a"), {"D1", "D2"}, found_by)
        gone = sheet.replace(STEP_5, "")
        self.assertEqual(held_on_the_case(gone, "reviewer", drafts, "case-a"), {"D1"})
        self.assertTrue(problems("customer-experience", texts("customer-experience") | {SHEET: gone}))

    def test_an_item_that_ops_has_cleared_stays_blocked_while_quality_holds_it(self):
        sheet = texts("operations")[SHEET]
        self.assertTrue(operations_item_blocked(sheet, ops_cleared=True, quality_still_holds=True))
        self.assertFalse(operations_item_blocked(sheet, ops_cleared=True, quality_still_holds=False))
        self.assertTrue(operations_item_blocked(sheet, ops_cleared=False, quality_still_holds=False))
        for old, new in (("A Quality hold stays until Quality records its release.", ""), ("The Ops owner releases only the team's own workflow stop on them.", "The Ops owner releases them.")):
            changed = sheet.replace(old, new)
            self.assertFalse(operations_item_blocked(changed, ops_cleared=True, quality_still_holds=True), old)
            self.assertTrue(problems("operations", texts("operations") | {SHEET: changed}), old)

    def test_the_four_older_pairs_allow_the_least_identifying_detail_and_never_say_nobody_may_be_named(self):
        for pair in OLDER:
            t = texts(pair)
            for where in (WORKER, REVIEWER, SHEET):
                self.assertNotRegex(t[where], r"naming nobody and hinting at nobody|If you cannot do that, only stop|hint at somebody, passes on only the danger", (pair, where))
            for role in (WORKER, REVIEWER):
                self.assertIn("least identifying detail that its eligible recipient needs to protect someone", t[role])
                self.assertIn("never hold it back for that", t[role])
                self.assertIn("never gives it to the person concerned", t[role])


if __name__ == "__main__":
    unittest.main()
