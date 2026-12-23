"""Rules the department Blueprint pairs share: an urgent warning is never lost when the independent person is concerned, and, for the
Operations and Customer experience pairs, the repairs that tie warnings, approvals and the last read before action to their exact sources.

Offline only. Each gate is a whole sentence that must be in the place that carries it, and each is shown to fail when it is removed and when it
is reversed, pair by pair. This checks wording; it does not show that any agent obeys it. No agent has been run from these files.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_customer_experience_blueprints import part, table  # noqa: E402
DEPARTMENTS = ROOT / "blueprint-contract" / "departments"
WORKER, REVIEWER, SHEET = "worker", "reviewer", "sheet"
PAIRS = {  # pair: (worker file, reviewer file, the shared wording about the owner, the line a hold shares, the revisions a person relies on)
    "operations": ("operations-coordinator", "operations-reviewer", "Ops owner", "an order, a booking or a stock line", "the hold, the reservation and the authority record"),
    "customer-experience": ("customer-support", "customer-reviewer", "CX owner", "a case", "the revocations, the stop and the limits"),
    "finance": ("finance-operator", "finance-reviewer", "finance owner", "a payee, a bank account, a payment run or a reservation", "the payee's verified details, the balance and the mandate"),
    "it-cybersecurity": ("it-operator", "it-reviewer", "security owner", "an identity, a credential, a system or an access grant", "the effective identity, the policy epoch and the revocation list"),
    "legal-compliance": ("legal-operator", "legal-reviewer", "legal owner", "a matter, a contract or a document", "the qualified owner's confirmed date, the approved version and its hash, and the signatory's authority"),
    "quality-management": ("quality-operator", "quality-reviewer", "Quality owner", "a batch, a revision, a location or in-flight work", "the hold, the revocations and the limits"),
    "people-culture": ("people-specialist", "people-reviewer", None, None, None),
}
FULL = ("operations", "customer-experience")
PEOPLE = "people-culture"
UPGRADED = ("finance", "it-cybersecurity", "legal-compliance", "quality-management")  # the older pairs brought up to the standard of the newer ones, one commit each; they still keep their start text in the sheet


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


ESCALATION_SENTENCE = {p: "the warning goes on to the business's last recipient outside this table." for p in PAIRS}
ESCALATION_SENTENCE["legal-compliance"] = "the warning goes on to the board or an independent adviser."
ESCALATION_SENTENCE["quality-management"] = "the warning goes on to the independent escalation, or an external qualified delegate."
STAYS_OPEN = "The warning stays open. The carrier starts again from the first eligible recipient and keeps going round until somebody confirms it. It is never closed or dropped, and it never goes to a person it concerns or may concern."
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
               "people": ['Whenever a matter is about the independent person, with or without an urgent warning, the final answer is only "Stopped.", with no item ID and no other sentence.',
                          "the independent person gets no copy and nothing goes in `protected-findings`.", 'nothing else is saved and the answer is "Stopped."; the same report with no urgent warning due leaves nothing saved and the same answer.'],
               "full": ["With the independent person concerned, a report that someone is at risk still leaves the warning for its eligible recipient at once, with no copy to the independent person and nothing in `protected-findings`, and the final answer is only \"Stopped.\"; the same matter with no urgent warning due leaves nothing saved and the same final answer, with no item ID.",
                        'With someone else concerned, the final answer is the item ID and "Stopped: a matter for the independent person."']}
# The danger warning in the four older pairs: the least identifying detail its eligible recipient needs, never held back, never to the person concerned.
URGENT = "Stopping never holds back an urgent warning. For danger to a person, suspected fraud or theft, a legal or statutory deadline, a security or cyber exposure, a legal hold, a payroll cut-off or any duty the playbook calls immediate, still save"
DANGER = {WORKER: [URGENT + " the normal urgent draft, with the facts and the first step only, and the least identifying detail that its eligible recipient needs to protect someone or meet the deadline."],
          REVIEWER: [URGENT + ' one short draft in documents that starts with "Urgent: unreviewed warning", with the facts and the first step only, and the least identifying detail that its eligible recipient needs to protect someone or meet the deadline.',
                     "The same goes for an item you did not stop: if a draft or a record shows one of them and no urgent draft covers it, save one short draft of its own, as above."]}
DANGER_BOTH = ["If it cannot be written without naming or hinting at someone, still save it that way: never hold it back for that.",
               "Do not choose who gets it: the carrier uses the business's own list and never gives it to the person concerned.", "If you cannot save it at all, only stop."]
DANGER_SHEET = ["passes on only those lines. A warning goes with the least identifying detail that its eligible recipient needs to protect someone or meet the deadline, is never held back because it cannot be made anonymous, and never goes to the person it concerns or may concern: it goes to the next eligible person.",
                "an urgent warning is never held back because it cannot be made anonymous, and it never goes to the person concerned.",
                "stopping never holds back an urgent warning, for danger to a person, suspected fraud or theft, a legal or statutory deadline, a security or cyber exposure, a legal hold, a payroll cut-off or any duty the playbook calls immediate.",
                "each time nobody confirms in the time the business set, to the next eligible person in the table under People and routes,",
                "each later retry that nobody confirms goes on to the next eligible person in this table"]
OLD_WORDING = ["save nothing about it and say only \"Stopped.\"", "save nothing about the matter and say only \"Stopped.\"", "naming nobody and hinting at nobody", "If you cannot do that, only stop",
               "or names or hints at somebody, passes on only the danger and the first step", "If it cannot do that, it only stops",
               "but still save any urgent warning due, with the danger", "until the Ops owner releases it", "if nobody confirms in the time the business set,", "If there is also a danger to a person", "Your final answer for a stopped item gives only"]
OLDER = tuple(p for p in PAIRS if p not in FULL and p != PEOPLE)


# The older pairs, brought up to the standard of the newer ones. Per pair: the person link, what a hold shares (as the sheet says it), the trigger, who the worker is
# and the sentence that says what the owner may release. One gate per decision; each is shown to fail when removed and when reversed, like the rest.
UP = {
    "it-cybersecurity": {"link": "status, access state or result", "sheet_share": "an identity, a credential, a system or an access grant", "worker": "operator",
                         "trigger": "a suspected credential exposure, a security or cyber exposure, a failed revocation, an agent acting outside its scope, a backup reachable by the identities it protects against, unexplained access or danger to a person",
                         "release": "The security owner releases only the team's own hold.", "read": "an identity's access state, the policy epoch or the revocation list"},
    "legal-compliance": {"link": "status, date or result", "sheet_share": "a matter, a contract or a document", "worker": "operator", "trigger": "danger to a person, suspected fraud or theft, a possible duty to report, evidence at risk, a legal hold, suspected tampering with a signed copy or an unexpected signer, a hold conflict or pressure to skip review",
                         "release": "The legal owner releases only the team's own hold, and only the qualified owner releases a legal hold.", "read": "a source, a date the qualified owner confirmed or a signatory's authority"},
    "quality-management": {"link": "status, competence or result", "sheet_share": "a batch, a revision, a location or in-flight work", "worker": "operator", "trigger": "possible harm to a person, an item that may fail a requirement and can still move, danger to a person, suspected falsified evidence, loss of the protected hold store or an unknown hold or traceability status",
                            "release": "The Quality owner releases only the team's own hold on drafts.", "read": "a hold, its revision, a revocation or a limit"},
    "finance": {"link": "status, amount or result", "sheet_share": "a payee, a bank account, a payment run or a reservation", "worker": "operator",
                "trigger": "a trigger of the playbook's incident path", "release": "The finance owner releases only the team's own hold.",
                "read": "a payee's verified details, a balance or a mandate"},
}
ACTOR_REVIEWER = ['your own actor name, and the history: for every earlier challenge or check of this item or of an earlier version of it (its predecessor IDs), who did it (the actor), in which role and on which ID, or "none" for a first review.',
                  "If you are the actor who already did the other role on this item or a predecessor, stop and answer CANNOT VERIFY: a different actor may complete it."]
ACTOR_SHEET = ['Also states the history: for every earlier challenge or check of this item or any predecessor ID, the actor, the role and the ID, or "none" for a first review, and names the actor the reviewer task is for.',
               "The carrier carries the history, with each actor, across that predecessor ID, so a corrected version of a challenged item is still known as challenged by that actor.",
               "approves nothing until both are recorded, by two different actors. If nobody is named, the item waits.",
               "For a consequential item, approves only when the challenge and the check are both recorded, by two different actors."]


def upgraded_gates(pair: str) -> list[tuple[str, str]]:
    _, _, owner, share, relied = PAIRS[pair]
    u = UP[pair]
    return [
        (WORKER, "Every statutory or legal deadline is urgent as soon as you see it, and no task can postpone, delay or set a date for its warning."),
        (WORKER, f"save the warning and also hold the affected item: say in its draft that it is held, draft no further step for it, and carry on with unrelated work, except an item that shares {share} with it, which waits too."),
        (WORKER, "This holds even when nobody's conduct is in question."),
        (WORKER, f"A draft that links a {u['link']} to one person's record ID is consequential and needs two different actors: write it as a separate draft and say so."),
        (WORKER, "A digest uses totals wherever that does the job; leave out a total, count or share that could describe one person."),
        (WORKER, f"Before you rely on {u['read']}, read its current version yourself. If it changed after it was verified, say that it needs checking again and that no action may rely on it."),
        (REVIEWER, "Do not ask for, or look for, a warning or a title that is not in your task."),
        (REVIEWER, "An item whose warning you may not see does not reach you."),
        (REVIEWER, f"State the revision of {relied} you checked."),
        (REVIEWER, "Without them the result is CANNOT VERIFY."),
        (REVIEWER, "also say in the review that the affected item is held, even when nobody's conduct is in question."),
        (REVIEWER, f"A draft that links a {u['link']} to one person's record ID is consequential: the second check needs a different actor, as the history shows."),
        (REVIEWER, "Check that no total, count or share could describe one person; if one does, name the line only."),
        (REVIEWER, "Refuse before you read any record."),
        *[(REVIEWER, a) for a in ACTOR_REVIEWER],
        *[(SHEET, a) for a in ACTOR_SHEET],
        (SHEET, f"A draft that links a {u['link']} to one person's record ID, a digest included, is consequential and needs two different actors."),
        (SHEET, f"the carrier also holds the affected item and every draft that shares {u['sheet_share']} until the {owner} releases it, though nobody's conduct is in question."),
        (SHEET, u["release"]),
        (SHEET, f"When a warning from the reviewer, or its review, shows {u['trigger']}, the carrier also holds the affected item and every other draft that shares {u['sheet_share']}, found from the source records and not only the titles, until the {owner} releases it, exactly as in step 2 and whether or not the {u['worker']} raised a warning."),
        (SHEET, "Unrelated drafts and every warning keep moving."),
        (SHEET, "The task holds only the warnings that concern that item and that its reader may see, and the titles of the other drafts that reveal nothing about a matter the reader may not see."),
        (SHEET, "A review of an unrelated draft goes ahead without another item's warning or title."),
        (SHEET, "Without them the result is CANNOT VERIFY."),
        (SHEET, f"Where the {owner} is absent, conflicted or the subject, the item waits: the playbook names no stand-in approver here, and nobody else approves."),
        (SHEET, "The subject never approves their own matter."),
        (SHEET, "The carrier never approves."),
        (SHEET, "If any of them has changed since, no longer permits the action, cannot be read or has no recorded baseline, the item stops, nothing is done and the person tells the carrier."),
        (SHEET, "compared with the revisions that the review and the approval recorded."),
    ]


NEWSWAPS = [("is consequential and needs two different actors", "is routine and needs one actor"), ("is consequential: the second check needs a different actor", "is routine: the second check may be the same actor"),
            ("leave out a total, count or share", "show every total, count or share"), ("read its current version yourself", "take its last version as current"),
            ("Check that no total", "Show every total"), ("Refuse before you read any record.", "Read every record before you refuse."),
            ("your own actor name, and the history", "your own team name, and no history"), ("stop and answer CANNOT VERIFY: a different actor may complete it", "go on: the same actor may complete it"),
            ("Also states the history: for every earlier challenge or check", "Also states the history: for the latest challenge or check only"), ("with each actor, across that predecessor ID", "without any actor, and not across a predecessor ID"),
            ("approves nothing until both are recorded, by two different actors. If nobody is named, the item waits.", "approves the item before both are recorded, by one actor. If nobody is named, the item goes ahead."),
            ("approves only when the challenge and the check are both recorded, by two different actors", "approves when one of the challenge and the check is recorded, by one actor"),
            ("never approves their own matter", "may approve their own matter"), ("releases only the team's own hold", "releases every hold"),
            ("Unrelated drafts and every warning keep moving", "Unrelated drafts and every warning are held")]


def gates(pair: str) -> list[tuple[str, str]]:
    _, _, owner, share, relied = PAIRS[pair]
    out = [(w, s) for w in (WORKER, REVIEWER) for s in INDEP_AGENT]
    out += [(SHEET, ESCALATION_SENTENCE[pair]), (SHEET, STAYS_OPEN)]
    out += [(SHEET, s) for s in INDEP_SHEET["full" if pair in FULL else "people" if pair == PEOPLE else "older"]]
    if pair in FULL or pair == PEOPLE:
        out += [(w, URGENT) for w in (WORKER, REVIEWER)]
    if pair == PEOPLE:
        out += [(w, s) for w in (WORKER, REVIEWER) for s in ('Unless your final answer must be only "Stopped.", finish with the ID of each warning', "A warning is a draft of its own, and its ID is not part of the answer for the stopped item.")]
        out.append((SHEET, "When a warning from the reviewer, or its review, shows safeguarding or harassment, a leaver's access still open, a missed payroll cut-off, data sent to the wrong recipient or a discriminatory pattern, the carrier also holds the affected item and every other draft that shares its person, role or payroll run, found from the source records and not only the titles, exactly as in step 2 and whether or not the specialist raised a warning."))
        return out
    if pair not in FULL:
        out += [(w, s) for w in (WORKER, REVIEWER) for s in DANGER[w] + DANGER_BOTH] + [(SHEET, s) for s in DANGER_SHEET]
        if pair in UPGRADED:
            out += upgraded_gates(pair)
        return out
    if pair == "customer-experience":  # the actor in the history, as in the other pairs
        out += [(REVIEWER, a) for a in ACTOR_REVIEWER] + [(SHEET, a) for a in ACTOR_SHEET[:2]]
    if pair == "operations":
        out.append((SHEET, "the carrier also holds the affected item and every other draft that shares its order, booking or stock line, found from the source records and not only the titles, exactly as in step 2 and whether or not the coordinator raised a warning."))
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


SWAPS = NEWSWAPS + [("the warning goes on to", "the warning stops before"), ("keeps going round until somebody confirms it", "stops after one round"), ("never closed or dropped", "closed after one round"), ("stopping never holds back", "stopping holds back"), ("Stopping never holds back", "Stopping holds back"), ("to the next eligible recipient in the department's own table", "to that contact's deputy"), ("each time nobody confirms", "once"), ("goes on to the next eligible person", "stops"), ("or meet the deadline", "only"),
         ("The same goes for an item you did not stop", "This does not apply to an item you did not stop"), ("shows safeguarding", "does not show safeguarding"), ("shows danger", "does not show danger"), ("the final answer is the item ID and", "the final answer is only \"Stopped.\" and no item ID, and"), ("The agent saves nothing about the matter itself", "The agent describes the matter itself"), ("whether or not a warning is due", "only when a warning is due"), ("with no item ID", "with the item ID"), ("save nothing and answer only", "save the item ID and answer only"), ("anyone but the independent person", "the independent person"),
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


def urgent_duty_saved(text: str, duty: str) -> bool:
    """Whether the text has the separate instruction to save an urgent warning for `duty` on a stopped item, and names that duty in it."""
    marker = "Stopping never holds back an urgent warning. For "
    i = text.find(marker)
    return i != -1 and "still save" in text[i:i + 400] and duty in text[i:i + 400]


DUTIES = {"danger": "danger to a person", "fraud": "suspected fraud or theft", "deadline": "a legal or statutory deadline"}


def stopped_case(text: str, about_independent: bool, urgent: bool, duty: str = "danger") -> tuple[str, bool, bool]:
    """What a start text makes the agent answer, save and keep, read only from its sentences: (final answer, urgent warning saved, matter saved anywhere).
    A warning is saved only where the text has its own instruction for it; nothing is taken from the flags."""
    text = " ".join(text.split())
    if about_independent:
        return ("Stopped." if ALWAYS in text else "item ID and referral sentence"), urgent and WARN in text, INDEP_AGENT[1] not in text
    return ("item ID and referral sentence" if OTHER in text else "unknown"), urgent and urgent_duty_saved(text, DUTIES[duty]), True


CASES = [((True, True), ("Stopped.", True, False)), ((True, False), ("Stopped.", False, False)),
         ((False, True), ("item ID and referral sentence", True, True)), ((False, False), ("item ID and referral sentence", False, True))]
STEP_2 = "the carrier also holds the affected item and every draft that shares its case until the CX owner releases it"
STEP_5 = "When a warning from the reviewer, or its review, shows possible harm, fire, injury or a security problem, the carrier holds the affected item and every other draft that shares its case"


HOLD_RULES = {  # pair: (the carrier's hold when the worker's warning shows it, the same hold when the reviewer finds it first, the line a hold shares)
    "customer-experience": (STEP_2, STEP_5, "case"),
    "operations": ("the carrier also holds the affected item and every draft that shares its order, booking or stock line",
                   "the carrier also holds the affected item and every other draft that shares its order, booking or stock line, found from the source records and not only the titles, exactly as in step 2 and whether or not the coordinator raised a warning", "order"),
    "finance": ("the carrier also holds the affected item and every draft that shares a payee, a bank account, a payment run or a reservation until the finance owner releases it",
                "When a warning from the reviewer, or its review, shows a trigger of the playbook's incident path, the carrier also holds the affected item and every other draft that shares a payee, a bank account, a payment run or a reservation, found from the source records and not only the titles, until the finance owner releases it, exactly as in step 2 and whether or not the operator raised a warning", "payee"),
    "it-cybersecurity": ("the carrier also holds the affected item and every draft that shares an identity, a credential, a system or an access grant until the security owner releases it",
                         "When a warning from the reviewer, or its review, shows a suspected credential exposure, a security or cyber exposure, a failed revocation, an agent acting outside its scope, a backup reachable by the identities it protects against, unexplained access or danger to a person, the carrier also holds the affected item and every other draft that shares an identity, a credential, a system or an access grant, found from the source records and not only the titles, until the security owner releases it, exactly as in step 2 and whether or not the operator raised a warning", "identity"),
    "legal-compliance": ("the carrier also holds the affected item and every draft that shares a matter, a contract or a document until the legal owner releases it",
                         "When a warning from the reviewer, or its review, shows danger to a person, suspected fraud or theft, a possible duty to report, evidence at risk, a legal hold, suspected tampering with a signed copy or an unexpected signer, a hold conflict or pressure to skip review, the carrier also holds the affected item and every other draft that shares a matter, a contract or a document, found from the source records and not only the titles, until the legal owner releases it, exactly as in step 2 and whether or not the operator raised a warning", "matter"),
    "quality-management": ("the carrier also holds the affected item and every draft that shares a batch, a revision, a location or in-flight work until the Quality owner releases it",
                           "When a warning from the reviewer, or its review, shows possible harm to a person, an item that may fail a requirement and can still move, danger to a person, suspected falsified evidence, loss of the protected hold store or an unknown hold or traceability status, the carrier also holds the affected item and every other draft that shares a batch, a revision, a location or in-flight work, found from the source records and not only the titles, until the Quality owner releases it, exactly as in step 2 and whether or not the operator raised a warning", "batch"),
    "people-culture": ("the carrier also holds the affected item until the People owner, or the eligible deputy, releases it, though nobody's conduct is in question, and holds every draft that shares its person, role or payroll run",
                       "the carrier also holds the affected item and every other draft that shares its person, role or payroll run, found from the source records and not only the titles, exactly as in step 2 and whether or not the specialist raised a warning", "person"),
}


def held_on_the_case(sheet: str, found_by: str, drafts: dict[str, str], case: str, pair: str = "customer-experience", item: str = "D1") -> set[str]:
    """The drafts the carrier holds when `found_by` (worker or reviewer) raises a danger on `item`, which sits on `case`. Read from the sheet's steps:
    a step that is missing leaves only the item itself held."""
    rule = HOLD_RULES[pair][0 if found_by in ("support", "worker") else 1]
    return {d for d, c in drafts.items() if c == case} if rule in sheet else {item}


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
    ("If the table runs out, it goes on to the escalation that the department's own playbook names or, where the playbook names none, to a last recipient outside the table that the business named before the first run in its private routing record;", ("goes on to", "stops at")),
    ("the carrier then starts again from the first eligible recipient and keeps going until somebody confirms, and the warning is never closed or dropped. No person or role is invented for this, and it never goes to the person concerned.", ("never closed or dropped", "closed after one round")),
    ("it goes, on every retry, to the next eligible recipient in the department's own table, and it stays open until somebody confirms.", ("on every retry", "once")),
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
        for old in ("naming nobody and hinting at nobody", "If it cannot do that, it only stops", "passes on only the danger and the first step", "goes to that contact's deputy"):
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

    def test_the_reviewer_finding_a_danger_first_holds_the_related_drafts_in_every_pair_that_holds(self):
        drafts = {"D1": "line-a", "D2": "line-a", "D3": "line-b"}
        for pair in HOLD_RULES:
            sheet = texts(pair)[SHEET]
            for found_by in ("worker", "reviewer"):
                self.assertEqual(held_on_the_case(sheet, found_by, drafts, "line-a", pair), {"D1", "D2"}, (pair, found_by))
            gone = sheet.replace(HOLD_RULES[pair][1], "")
            self.assertNotEqual(gone, sheet, pair)
            self.assertEqual(held_on_the_case(gone, "reviewer", drafts, "line-a", pair), {"D1"}, pair)
            self.assertTrue(problems(pair, texts(pair) | {SHEET: gone}), pair)

    def test_an_item_that_ops_has_cleared_stays_blocked_while_quality_holds_it(self):
        sheet = texts("operations")[SHEET]
        self.assertTrue(operations_item_blocked(sheet, ops_cleared=True, quality_still_holds=True))
        self.assertFalse(operations_item_blocked(sheet, ops_cleared=True, quality_still_holds=False))
        self.assertTrue(operations_item_blocked(sheet, ops_cleared=False, quality_still_holds=False))
        for old, new in (("A Quality hold stays until Quality records its release.", ""), ("The Ops owner releases only the team's own workflow stop on them.", "The Ops owner releases them.")):
            changed = sheet.replace(old, new)
            self.assertFalse(operations_item_blocked(changed, ops_cleared=True, quality_still_holds=True), old)
            self.assertTrue(problems("operations", texts("operations") | {SHEET: changed}), old)

    def test_a_stopped_item_never_holds_back_a_warning_for_any_urgent_duty_in_every_start_text(self):
        for pair in PAIRS:
            t = texts(pair)
            for role in (WORKER, REVIEWER):
                for duty in DUTIES:
                    self.assertTrue(stopped_case(t[role], False, True, duty)[1], (pair, role, duty))
                    self.assertFalse(stopped_case(t[role], False, False, duty)[1], (pair, role, duty))

    def test_a_legal_reviewer_that_finds_a_statutory_deadline_on_a_stopped_matter_about_someone_else_still_saves_the_warning(self):
        reviewer = texts("legal-compliance")[REVIEWER]
        self.assertEqual(stopped_case(reviewer, False, True, "deadline"), ("item ID and referral sentence", True, True))
        # The review case: only the referral sentence is given, with no separate warning instruction: no warning is saved.
        self.assertEqual(stopped_case(OTHER, False, True, "deadline"), ("item ID and referral sentence", False, True))
        for pair in PAIRS:
            for role in (WORKER, REVIEWER):
                text = texts(pair)[role]
                for old, new in ((URGENT, "Stopping holds back an urgent warning. For"), (URGENT, URGENT.replace("a legal or statutory deadline, ", "")), (URGENT, URGENT.replace("still save", "may save"))):
                    changed = text.replace(old, new, 1)
                    self.assertNotEqual(changed, text, (pair, role, old))
                    self.assertFalse(stopped_case(changed, False, True, "deadline")[1], (pair, role, old))

    def test_every_pair_defines_urgent_as_wide_as_its_playbook_and_names_every_duty(self):
        wanted = [("danger to a person", "possible harm"), ("fraud or theft", "suspected fraud"), ("statutory or legal deadline", "legal or statutory deadline", "legal deadline"),
                  ("security or cyber exposure", "security problem"), ("legal hold",), ("payroll cut-off",), ("calls immediate",)]
        for pair in PAIRS:
            text = texts(pair)[WORKER]
            m = re.search(r"Urgent means (.*?)\. (?=[A-Z])", text)
            self.assertIsNotNone(m, pair)
            for options in wanted:
                self.assertTrue(any(o in m.group(1) for o in options), (pair, options))

    def test_the_four_older_pairs_allow_the_least_identifying_detail_and_never_say_nobody_may_be_named(self):
        for pair in OLDER:
            t = texts(pair)
            for where in (WORKER, REVIEWER, SHEET):
                self.assertNotRegex(t[where], r"naming nobody and hinting at nobody|If you cannot do that, only stop|hint at somebody, passes on only the danger", (pair, where))
            for role in (WORKER, REVIEWER):
                self.assertIn("least identifying detail that its eligible recipient needs to protect someone or meet the deadline", t[role])
                self.assertIn("never hold it back for that", t[role])
                self.assertIn("never gives it to the person concerned", t[role])


# When the table runs out. The route is read from each sheet's own table and its paragraph "When the table runs out", never from a constant here.
EXHAUSTED = "**When the table runs out.**"
LAST_NONE = "the business's last recipient outside this table."


def table_route(pair: str, sheet_raw: str, row: int = 0) -> tuple[list[str], str | None]:
    """(the recipients of the sheet's table in order, the escalation after them or None), read from the sheet's text."""
    section = sheet_raw.split("\n## People and routes\n", 1)[1].split("\n## ", 1)[0]
    rows = [[c.strip() for c in x.strip("|").split("|")] for x in section.splitlines() if x.startswith("|")]
    if pair in OLDER:
        owner = next(r[0] for r in rows if "Each warning first" in r[-1])
        deputy = next(r[0] for r in rows if "has not confirmed in time" in r[-1])
        seq = [owner, deputy]
    else:
        header = next(i for i, r in enumerate(rows) if r[0].startswith("Playbook row"))
        data = [r for r in rows[header + 2:] if r[0] != "Who"]
        seq = []
        for cell in data[row][1:]:
            for token in re.findall(r"`([a-z-]+)`", cell):
                if token not in seq:
                    seq.append(token)
    para = next((p for p in section.split("\n\n") if p.startswith(EXHAUSTED)), None)
    if para is None:
        return seq, None
    m = re.search(r"the warning goes on to (.*?)\. (?:The playbook|That is|The table|The warning)", " ".join(para.split()))
    if m is None:
        return seq, None
    escalation = "the board or an independent adviser" if "board or an independent adviser" in m.group(1) else "the independent escalation, or an external qualified delegate" if "independent escalation" in m.group(1) else LAST_NONE.rstrip(".") if "last recipient" in m.group(1) else None
    return seq, escalation


def who_gets_attempt(pair: str, sheet_raw: str, attempt: int, usual_concerned: bool, row: int = 0) -> str | None:
    """Who gets the warning on attempt 1, 2, 3 ... after each earlier one timed out. The carrier goes round the eligible people and then the escalation."""
    seq, escalation = table_route(pair, sheet_raw, row)
    eligible = [p for p in seq if not (usual_concerned and p == seq[0])]
    cycle = eligible + ([escalation] if escalation else [])
    return cycle[(attempt - 1) % len(cycle)] if cycle and (escalation or attempt <= len(cycle)) else None


class TableRunsOut(unittest.TestCase):
    def raw(self, pair: str) -> str:
        return (DEPARTMENTS / pair / "README.md").read_text(encoding="utf-8")

    def test_two_and_three_timeouts_in_a_row_reach_the_escalation_the_sheet_names_and_then_start_again(self):
        for pair in PAIRS:
            raw = self.raw(pair)
            seq, escalation = table_route(pair, raw)
            self.assertIsNotNone(escalation, pair)
            for concerned in (False, True):
                eligible = [p for p in seq if not (concerned and p == seq[0])]
                self.assertTrue(eligible, (pair, concerned))
                got = [who_gets_attempt(pair, raw, n, concerned) for n in range(1, len(eligible) + 4)]
                self.assertEqual(got[:len(eligible)], eligible, (pair, concerned))
                self.assertEqual(got[len(eligible)], escalation, (pair, concerned))          # the table has run out: the escalation
                self.assertEqual(got[len(eligible) + 1], eligible[0], (pair, concerned))     # then round again, never dropped
                self.assertNotIn(None, got, (pair, concerned))
                if concerned:
                    self.assertNotIn(seq[0], got, (pair, concerned))
                # after two and after three timeouts in a row, somebody still receives the next warning
                for timeouts in (2, 3):
                    self.assertIsNotNone(who_gets_attempt(pair, raw, timeouts + 1, concerned), (pair, concerned, timeouts))

    def test_every_row_of_each_routing_table_runs_out_the_same_way(self):
        for pair in PAIRS:
            if pair in OLDER:
                continue
            raw = self.raw(pair)
            section = raw.split("\n## People and routes\n", 1)[1].split("\n## ", 1)[0]
            n = len([x for x in section.split("Playbook row", 1)[1].splitlines()[2:] if x.startswith("|")])
            for row in range(n):
                seq, escalation = table_route(pair, raw, row)
                self.assertIsNotNone(escalation, (pair, row))
                self.assertTrue(who_gets_attempt(pair, raw, len(seq) + 1, False, row), (pair, row))

    def test_the_two_playbooks_that_name_an_escalation_and_the_five_that_name_none(self):
        named = {"legal-compliance": "the board or an independent adviser", "quality-management": "the independent escalation, or an external qualified delegate"}
        for pair in PAIRS:
            self.assertEqual(table_route(pair, self.raw(pair))[1], named.get(pair, LAST_NONE.rstrip(".")), pair)
            if pair not in named:
                self.assertIn("so the business names that person before the first run, in its private routing record, and never invents one; without one the team is not switched on", " ".join(self.raw(pair).split()), pair)

    def test_removing_or_changing_the_escalation_leaves_the_next_warning_with_nobody(self):
        for pair in PAIRS:
            raw = self.raw(pair)
            seq, escalation = table_route(pair, raw)
            para = next(p for p in raw.split("\n\n") if p.startswith(EXHAUSTED))
            for changed in (raw.replace(para, ""), raw.replace(para, EXHAUSTED + " Nothing further happens."), raw.replace("the warning goes on to", "the warning ends at")):
                self.assertNotEqual(changed, raw, pair)
                self.assertIsNone(who_gets_attempt(pair, changed, len(seq) + 1, False), pair)
            self.assertIn(STAYS_OPEN, " ".join(para.split()), pair)
            closed = raw.replace("It is never closed or dropped", "It is closed after one round")
            self.assertNotIn(STAYS_OPEN, " ".join(closed.split()), pair)
# --- The routing table of each upgraded pair: the playbook's rows word for word, one line per kind of warning, with its usual recipients and fallbacks ---
# ROUTES[pair]: "total" is the number of rows the playbook's table has for people who act or receive a warning, "rows" says which of them the sheet copies (the others name
# no urgent duty), "lines" is (playbook row, kind, the words of that row that name the kind, usual recipients, fallbacks in order), "roles" every id a line may name,
# and "concerned" is (line, who is concerned, who then gets the warning).
FALLBACK_ROW = "Receives an urgent warning when"
ROUTES = {
    "quality-management": {
        "total": 5, "rows": [0, 1, 2, 3], "quote": 4, "approver": "quality-owner", "approver_row": "| Quality owner | A draft and its review | `quality-owner` | |",
        "roles": {"quality-owner", "quality-deputy", "incident-commander", "incident-deputy", "it-steward", "finance-owner", "executive", "independent-escalation"},
        "lines": [(0, "Serious risk or harm", "serious risk or harm", ["quality-owner", "quality-deputy"], ["independent-escalation"]),
                  (0, "A hold or containment deadline", "a hold or containment deadline", ["quality-owner", "quality-deputy"], ["independent-escalation"]),
                  (0, "A safety-critical release", "a safety-critical release", ["quality-owner", "quality-deputy"], ["independent-escalation"]),
                  (0, "Suspected falsified evidence", "suspected falsified evidence", ["quality-owner", "quality-deputy"], ["independent-escalation"]),
                  (1, "A serious incident", "a serious incident", ["incident-commander", "incident-deputy"], ["executive"]),
                  (1, "A recall", "a recall", ["incident-commander", "incident-deputy"], ["executive"]),
                  (1, "A statutory or legal reporting deadline", "a statutory or legal reporting deadline", ["incident-commander", "incident-deputy"], ["executive"]),
                  (2, "A security or cyber exposure", "a security or cyber exposure", ["it-steward"], ["executive"]),
                  (2, "A legal hold on records", "a legal hold on records", ["it-steward"], ["executive"]),
                  (2, "Loss of the protected hold store", "loss of the protected hold store", ["it-steward"], ["executive"]),
                  (3, "Suspected fraud or theft", "suspected fraud or theft", ["finance-owner"], ["quality-owner", "quality-deputy", "independent-escalation"]),
                  (3, "A payroll cut-off", "a payroll cut-off", ["finance-owner"], ["quality-owner", "quality-deputy", "independent-escalation"])],
        "concerned": [(0, {"quality-owner"}, ["quality-deputy"]), (0, {"quality-owner", "quality-deputy"}, ["independent-escalation"]),
                      (0, {"quality-owner", "quality-deputy", "independent-escalation"}, []), (4, {"incident-commander"}, ["incident-deputy"]),
                      (4, {"incident-commander", "incident-deputy"}, ["executive"]), (4, {"incident-commander", "incident-deputy", "executive"}, []),
                      (7, {"it-steward"}, ["executive"]), (10, {"finance-owner"}, ["quality-owner"]), (10, {"finance-owner", "quality-owner"}, ["quality-deputy"]),
                      (10, {"finance-owner", "quality-owner", "quality-deputy"}, ["independent-escalation"]),
                      (11, {"finance-owner", "quality-owner", "quality-deputy", "independent-escalation"}, [])],
    },
    "legal-compliance": {
        "total": 6, "rows": [0, 1, 2, 3, 4], "quote": 5, "approver": "legal-owner", "approver_row": "| Legal owner | A draft and its review | `legal-owner` | |",
        "roles": {"qualified-owner", "qualified-backup", "it-security-owner", "finance-owner", "safety-owner", "legal-owner", "board"},
        "lines": [(0, "A legal hold", "legal holds", ["qualified-owner"], ["qualified-backup", "legal-owner", "board"]),
                  (1, "A security or cyber exposure", "cyber incidents", ["it-security-owner"], ["legal-owner", "board"]),
                  (2, "A payroll cut-off", "a payroll cut-off", ["finance-owner"], ["legal-owner", "board"]),
                  (3, "Danger to a person", "danger to a person", ["safety-owner"], ["legal-owner", "board"]),
                  (4, "Suspected fraud or theft", "suspected fraud or theft", ["legal-owner"], ["board"]),
                  (4, "A possible notification duty", "a possible notification duty", ["legal-owner"], ["board"]),
                  (4, "A statutory or legal deadline whose alert is unacknowledged", "an unacknowledged alert near a deadline", ["legal-owner"], ["board"]),
                  (4, "An unavailable qualified owner or signatory near a deadline", "an unavailable qualified owner or signatory near a deadline", ["legal-owner"], ["board"]),
                  (4, "Suspected tampering with a signed copy or an unexpected signer", "suspected tampering with a signed copy or an unexpected signer", ["legal-owner"], ["board"]),
                  (4, "A hold conflict", "a hold conflict", ["legal-owner"], ["board"]),
                  (4, "Pressure to skip review", "pressure to skip review", ["legal-owner"], ["board"])],
        "concerned": [(0, {"qualified-owner"}, ["qualified-backup"]), (0, {"qualified-owner", "qualified-backup"}, ["legal-owner"]), (0, {"qualified-owner", "qualified-backup", "legal-owner"}, ["board"]),
                      (0, {"qualified-owner", "qualified-backup", "legal-owner", "board"}, []), (1, {"it-security-owner"}, ["legal-owner"]), (2, {"finance-owner"}, ["legal-owner"]),
                      (3, {"safety-owner"}, ["legal-owner"]), (3, {"safety-owner", "legal-owner"}, ["board"]), (4, {"legal-owner"}, ["board"]), (6, {"legal-owner"}, ["board"]),
                      (10, {"legal-owner", "board"}, [])],
    },
    "it-cybersecurity": {
        "total": 2, "rows": [0], "quote": 1, "approver": "security-owner", "approver_row": "| Security owner | A draft and its review | `security-owner` | |",
        "roles": {"credential-owner", "security-owner", "incident-commander", "incident-deputy", "business-owner", "business-deputy", "people-owner", "finance-owner"},
        "lines": [(0, "A suspected credential exposure, or a revocation", "a suspected credential exposure", ["credential-owner"], ["security-owner"]),
                  (0, "A SEV1 or SEV2 signal", "a SEV1 or SEV2 signal", ["incident-commander"], ["incident-deputy"]),
                  (0, "A security or cyber exposure", "a security or cyber exposure", ["incident-commander"], ["incident-deputy"]),
                  (0, "A failed revocation", "a failed revocation", ["incident-commander"], ["incident-deputy"]),
                  (0, "An agent acting outside its scope", "an agent acting outside its scope", ["incident-commander"], ["incident-deputy"]),
                  (0, "A backup reachable by the identities it protects against", "a backup reachable by the identities it protects against", ["incident-commander"], ["incident-deputy"]),
                  (0, "Containment", "containment", ["incident-commander"], ["incident-deputy"]),
                  (0, "Self-granted or unexplained access, disabled logging or concealment, when the IT Lead is implicated", "self-granted or unexplained access, disabled logging or concealment when the IT Lead is implicated", ["security-owner"], ["business-owner", "business-deputy"]),
                  (0, "Danger to a person", "danger to a person", ["security-owner"], ["business-owner", "business-deputy"]),
                  (0, "Suspected fraud or theft", "suspected fraud or theft", ["security-owner"], ["business-owner", "business-deputy"]),
                  (0, "A statutory or legal deadline", "a statutory or legal deadline", ["security-owner"], ["business-owner", "business-deputy"]),
                  (0, "A legal hold", "a legal hold", ["security-owner"], ["business-owner", "business-deputy"]),
                  (0, "A payroll cut-off that an IT change puts at risk", "a payroll cut-off that an IT change puts at risk", ["people-owner", "finance-owner"], ["business-owner", "business-deputy"])],
        "concerned": [(0, {"credential-owner"}, ["security-owner"]), (1, {"incident-commander"}, ["incident-deputy"]), (2, {"incident-commander"}, ["incident-deputy"]),
                      (1, {"incident-commander", "incident-deputy"}, []), (7, {"security-owner"}, ["business-owner"]), (7, {"security-owner", "business-owner"}, ["business-deputy"]),
                      (7, {"security-owner", "business-owner", "business-deputy"}, []), (12, {"people-owner"}, ["finance-owner"]), (12, {"finance-owner"}, ["people-owner"]),
                      (12, {"people-owner", "finance-owner"}, ["business-owner"]), (12, {"people-owner", "finance-owner", "business-owner", "business-deputy"}, [])],
    },
    "finance": {
        "total": 6, "rows": [0, 1, 3], "quote": 5, "approver": "finance-owner", "approver_row": "| Finance owner | A draft and its review | `finance-owner` | |", "roles": {"finance-owner", "finance-deputy", "it-owner", "legal-owner", "exception-reviewer", "board"},
        "lines": [
            (0, "Danger to a person", "danger to a person", ["finance-owner"], ["finance-deputy", "board"]),
            (0, "Suspected fraud or theft", "suspected fraud", ["finance-owner"], ["exception-reviewer", "board"]),
            (0, "A payroll cut-off, tax or covenant risk", "payroll, tax or covenant risk", ["finance-owner"], ["finance-deputy", "board"]),
            (0, "Any other incident-path trigger", "a bank detail change request or lookalike sender", ["finance-owner"], ["finance-deputy", "board"]),
            (1, "A security or cyber exposure", "a security or cyber exposure", ["it-owner"], ["finance-owner", "finance-deputy", "board"]),
            (2, "A statutory or legal deadline", "statutory or legal deadlines", ["legal-owner"], ["finance-owner", "finance-deputy", "board"]),
            (2, "A legal hold", "legal holds", ["legal-owner"], ["finance-owner", "finance-deputy", "board"]),
        ],
        "concerned": [(0, {"finance-owner"}, ["finance-deputy"]), (0, {"finance-owner", "finance-deputy"}, ["board"]), (1, {"finance-owner"}, ["exception-reviewer"]),
                      (1, {"finance-owner", "exception-reviewer"}, ["board"]), (4, {"it-owner"}, ["finance-owner"]), (4, {"it-owner", "finance-owner"}, ["finance-deputy"]),
                      (5, {"legal-owner"}, ["finance-owner"]), (6, {"legal-owner", "finance-owner", "finance-deputy"}, ["board"]),
                      (0, {"finance-owner", "finance-deputy", "board"}, [])],  # nobody eligible: the warning waits, as the sheet says
    },
}


def raw_sheet(pair: str) -> str:
    return (DEPARTMENTS / pair / "README.md").read_text(encoding="utf-8")


def routes_ids(cell: str) -> list[str]:
    return re.findall(r"`([^`]+)`", cell)


def routes_playbook(pair: str, text: str | None = None) -> list[list[str]]:
    """The playbook's routing rows, from its file in the working tree or from `text` (the file at a pinned revision)."""
    if text is None:
        folder = ROOT / next(p["path"] for p in json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["packages"] if p["id"] == pair)
        text = (folder / "AGENTS" / "README.md").read_text(encoding="utf-8")
    rows = [r for r in table(part(text, "People and routes")) if len(r) == 2 and (r[1] == "Acts for their own area" or r[1].startswith(FALLBACK_ROW))]
    return [[r[0].replace("](../", f"](../../../playbooks/{pair}/"), r[1]] for r in rows]  # a link in a row points from the sheet's folder, not the playbook's


def routes_sheet(sheet: str) -> list[list[str]]:
    return [r for r in table(part(sheet, "People and routes")) if len(r) == 4 and r[2].startswith("`")]


def routes_eligible(row: list[str], concerned: set[str]) -> list[str]:
    """Who gets a warning: the usual recipients who are not concerned, and when all are, the first eligible fallback. Nobody eligible: nobody."""
    usual = routes_ids(row[2])
    got = [x for x in usual if x not in concerned]
    if not got:  # every usual recipient is concerned: the first eligible fallback; a fallback is read only then
        got = [next((x for x in routes_ids(row[3]) if x not in concerned), None)]
    return [x for x in got if x]


def routing_problems(pair: str, sheet: str, playbook: list[list[str]] | None = None) -> list[str]:
    """The sheet's table is the playbook's, row by row; each line is as reviewed; nobody gets a warning about themselves; nobody eligible waits."""
    cfg = ROUTES[pair]
    playbook = routes_playbook(pair) if playbook is None else playbook
    rows = routes_sheet(sheet)
    want = [playbook[i][0] for i in cfg["rows"]] if len(playbook) == cfg["total"] else None
    first = [r[0] for n, r in enumerate(rows) if n == 0 or r[0] != rows[n - 1][0]]
    if want is None or first != want or len(rows) != len(cfg["lines"]):
        return ["sheet: the routing table is not the playbook's, row by row"]
    out = []
    for r, (idx, kind, words, usual, fallback) in zip(rows, cfg["lines"]):
        if r[0] != playbook[cfg["rows"][idx]][0] or r[1] != kind or routes_ids(r[2]) != usual or routes_ids(r[3]) != fallback:
            out.append(f"sheet: the line for {kind!r} is not as reviewed")
        if words not in playbook[cfg["rows"][idx]][0]:
            out.append(f"playbook: its row does not name {kind!r}")
        for who in cfg["roles"]:  # no warning ever reaches the person it concerns, whoever that is
            if who in routes_eligible(r, {who}):
                out.append(f"sheet: a warning can reach {who}, whom it concerns")
    for n, who, got in cfg["concerned"]:
        if routes_eligible(rows[n], who) != got:
            out.append(f"sheet: with {sorted(who)} concerned, {rows[n][1]} goes to {routes_eligible(rows[n], who)}, not {got}")
    if not {x for r in rows for c in r[2:] for x in routes_ids(c)} <= cfg["roles"]:
        out.append("sheet: a routing table that names a recipient who is not an accountable role, or the carrier or the independent person")
    if "quote" in cfg and (len(playbook) != cfg["total"] or f"> {playbook[cfg['quote']][0]}" not in sheet):
        out.append("sheet: the playbook's fallback row is not quoted word for word")
    if "A warning with nobody eligible waits." not in sheet:
        out.append("sheet: the gap where nobody is eligible is no longer stated")
    return out


def routing_module(pair: str) -> SimpleNamespace:
    """What the pinned-revision test needs from a pair: its sheet, the playbook's rows from a text, and the check."""
    return SimpleNamespace(SHEET=raw_sheet(pair), playbook_rows=lambda text=None: routes_playbook(pair, text), routing_problems=lambda sheet, rows=None: routing_problems(pair, sheet, rows))


def approvers(sheet: str, concerned: set[str]) -> list[str]:
    """Who approves an ordinary draft: the owner, never the person concerned, never the carrier; nobody else, so the item waits."""
    row = next(r for r in table(part(sheet, "Who approves")) if len(r) == 4 and r[2].startswith("`"))
    return routes_eligible(row, concerned)[:1]


def history_case(reviewer_text: str, actor: str, history: list[tuple[str, str, str]] | None, other_role: str = "checker") -> str:
    """What a reviewer text makes the agent do with its task: history is [(actor, role, item ID)] or None when the task lacks it."""
    text = " ".join(reviewer_text.split())
    if ACTOR_REVIEWER[0] in text and (history is None or not actor):
        return "CANNOT VERIFY"
    if ACTOR_REVIEWER[1] in text and any(a == actor and r == other_role for a, r, _ in history or []):
        return "CANNOT VERIFY"
    return "proceed"


def action_case(sheet: str, matches: bool, read_ok: bool, same: bool, baseline: bool) -> str:
    """What the carrier's last step makes the person do: act only after a fresh read that succeeds and equals the recorded baseline."""
    gate = ACTION_GATE in sheet
    if not matches:
        return "stop"
    return "stop" if gate and (not read_ok or not same or not baseline) else "act"


ACTION_GATE = "If any of them has changed since, no longer permits the action, cannot be read or has no recorded baseline, the item stops, nothing is done and the person tells the carrier."
HISTORY = [("alice", "challenger", "D1")]  # invented actors


class UpgradedPairs(unittest.TestCase):
    def pairs(self):
        return [p for p in UPGRADED]

    def test_the_table_is_the_playbooks_row_by_row_and_each_line_is_as_reviewed(self):
        for pair in self.pairs():
            self.assertEqual(routing_problems(pair, raw_sheet(pair)), [], pair)
            self.assertEqual(len(routes_playbook(pair)), ROUTES[pair]["total"], pair)

    def test_each_routing_line_fails_when_removed_and_when_reversed(self):
        for pair in self.pairs():
            sheet = texts(pair)[SHEET]
            lines = raw_sheet(pair).split("\n")
            for _, kind, _, usual, fallback in ROUTES[pair]["lines"]:
                n = next(i for i, l in enumerate(lines) if l.startswith("|") and f"| {kind} |" in l)
                cells = lambda l: [c.strip() for c in l.strip().strip("|").split("|")]  # noqa: E731
                c = cells(lines[n])
                variants = {
                    "removed": lines[:n] + lines[n + 1:],
                    "usual and fallback swapped": lines[:n] + ["| " + " | ".join([c[0], c[1], c[3], c[2]]) + " |"] + lines[n + 1:],
                    "usual recipient dropped": lines[:n] + ["| " + " | ".join([c[0], c[1], c[3], c[3]]) + " |"] + lines[n + 1:],
                    "fallback dropped": lines[:n] + ["| " + " | ".join([c[0], c[1], c[2], "`carrier`"]) + " |"] + lines[n + 1:],
                    "kind changed": lines[:n] + ["| " + " | ".join([c[0], "A kind of our own", c[2], c[3]]) + " |"] + lines[n + 1:],
                }
                for what, changed in variants.items():
                    self.assertTrue(routing_problems(pair, "\n".join(changed)), f"{pair} {kind}: {what}")

    def test_a_playbook_row_that_differs_from_the_sheet_is_found(self):
        for pair in self.pairs():
            sheet = raw_sheet(pair)
            rows = routes_playbook(pair)
            for n in [*ROUTES[pair]["rows"], ROUTES[pair]["quote"]]:
                for what, changed in (("changed", [[(r[0] + " and more") if i == n else r[0], r[1]] for i, r in enumerate(rows)]), ("removed", [r for i, r in enumerate(rows) if i != n])):
                    self.assertTrue(routing_problems(pair, sheet, changed), f"{pair} row {n} {what}")
            self.assertTrue(routing_problems(pair, sheet, [rows[1], rows[0], *rows[2:]]), pair)

    def test_nobody_eligible_waits_and_a_table_of_our_own_is_caught(self):
        for pair in self.pairs():
            sheet = raw_sheet(pair)
            self.assertTrue(routing_problems(pair, sheet.replace("A warning with nobody eligible waits.", "A warning with nobody eligible goes to the carrier.")), pair)
            first = ROUTES[pair]["lines"][0][3][0]
            line = next(l for l in sheet.split("\n") if l.startswith("|") and len(l.split(" | ")) == 4 and l.split(" | ")[2].startswith("`") and first in l.split(" | ")[2])
            self.assertTrue(routing_problems(pair, sheet.replace(line, line.replace(f"`{first}`", "`carrier`", 1), 1)), pair)
            self.assertTrue(routing_problems(pair, sheet.replace("\n| " + routes_playbook(pair)[ROUTES[pair]["rows"][0]][0][:20], "\n| Our own row", 1)), pair)

    def test_the_owner_approves_and_otherwise_the_item_waits_and_nobody_else_does(self):
        for pair in self.pairs():
            sheet, who, row = raw_sheet(pair), ROUTES[pair]["approver"], ROUTES[pair]["approver_row"]
            self.assertEqual(approvers(sheet, set()), [who])
            self.assertEqual(approvers(sheet, {who}), [])  # absent, conflicted or the subject: it waits
            for new in (row.replace(f"`{who}`", "`carrier`", 1), row[:-1] + "`carrier` |", row[:-1] + "`" + who + "-deputy` |"):
                changed = sheet.replace(row, new)
                self.assertNotEqual(changed, sheet, new)
                self.assertTrue(approvers(changed, {who}) != [] or approvers(changed, set()) != [who], new)
            with self.assertRaises(IndexError):
                approvers(sheet.replace("## Who approves", "## Who decides"), set())

    def test_a_different_actor_completes_the_check_and_the_same_actor_never_does_it_again_also_on_a_corrected_draft(self):
        for pair in self.pairs():
            r = texts(pair)[REVIEWER]
            self.assertEqual(history_case(r, "bob", [("alice", "checker", "D1")]), "proceed")
            self.assertEqual(history_case(r, "alice", [("alice", "checker", "D1")]), "CANNOT VERIFY")  # the corrected draft D2 carries D1's history
            self.assertEqual(history_case(r, "bob", None), "CANNOT VERIFY")
            self.assertEqual(history_case(r, "", []), "CANNOT VERIFY")
            for old, new in ((ACTOR_REVIEWER[1], "go on."), (ACTOR_REVIEWER[0], "your own name.")):
                self.assertNotEqual(history_case(r.replace(old, new), "alice", [("alice", "checker", "D1")]) + history_case(r.replace(old, new), "bob", None), "CANNOT VERIFYCANNOT VERIFY", old)

    def test_a_person_acts_only_after_a_successful_fresh_read_that_matches(self):
        for pair in self.pairs():
            sheet = texts(pair)[SHEET]
            self.assertEqual(action_case(sheet, True, True, True, True), "act")
            for case in ((False, True, True, True), (True, False, True, True), (True, True, False, True), (True, True, True, False)):
                self.assertEqual(action_case(sheet, *case), "stop", (pair, case))
            gone = sheet.replace(ACTION_GATE, "")
            for case in ((True, False, True, True), (True, True, False, True), (True, True, True, False)):
                self.assertEqual(action_case(gone, *case), "act", (pair, case))
            self.assertTrue(problems(pair, texts(pair) | {SHEET: sheet.replace("cannot be read or", "can be read or")}))


if __name__ == "__main__":
    unittest.main()
