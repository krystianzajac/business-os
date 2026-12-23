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


INDEP_AGENT = ["If the matter is about the independent person, save nothing about the matter itself and put nothing in protected-findings, but still save any urgent warning due, with the danger or the deadline and the first step only.",
               "It reaches its eligible recipient at once, and the independent person gets no copy."]
INDEP_SHEET = {"older": "Any urgent warning still goes out to its eligible recipient at once, with the danger or the deadline and the first step only, and the independent person gets no copy.",
               "full": "With the independent person concerned, a report that someone is at risk still leaves the warning for its eligible recipient at once, with no copy to the independent person and nothing in `protected-findings`, and the final answer is only \"Stopped.\""}
OLD_WORDING = ["save nothing about it and say only \"Stopped.\"", "save nothing about the matter and say only \"Stopped.\""]


def gates(pair: str) -> list[tuple[str, str]]:
    _, _, owner, share, relied = PAIRS[pair]
    out = [(w, s) for w in (WORKER, REVIEWER) for s in INDEP_AGENT]
    out.append((SHEET, INDEP_SHEET["full" if pair in FULL else "older"]))
    if pair not in FULL:
        return out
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
        (SHEET, f"the carrier also holds the affected item and every draft that shares {share.replace('an order, a booking or a stock line', 'its order, booking or stock line').replace('a case', 'its case')} until the {owner} releases it, though nobody's conduct is in question."),
        (SHEET, "The task holds only the warnings that concern that item and that its reader may see, and the titles of the other drafts that reveal nothing about a matter the reader may not see."),
        (SHEET, "A review of an unrelated draft goes ahead without another item's warning or title."),
        (SHEET, "Without them the result is CANNOT VERIFY."),
        (SHEET, f"Where the {owner} is absent, conflicted or the subject, the item waits: the playbook names no stand-in approver here, and nobody else approves."),
        (SHEET, "The carrier never approves."),
        (SHEET, f"If any of them has changed since, no longer permits the {send}, cannot be read or has no recorded baseline, the item stops, nothing is {'sent' if send == 'sending' else 'done'} and the person tells the carrier."),
        (SHEET, "compared with the revisions that the review and the approval recorded."),
    ]
    return out


SWAPS = [("even when nobody's", "only when somebody's"), ("This holds even when", "This holds only when"), ("also hold the affected item", "do not hold the affected item"),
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


if __name__ == "__main__":
    unittest.main()
