"""Executive management Blueprints: offline checks of what the two files and the sheet say. Nothing here runs an agent.

The shared rules (the independent person, urgent warnings, holds, history by actor, approvals, the last read, the routing rows at the pinned revision) are checked for
every pair in test_department_shared_rules.py. This file holds what is this department's own, each shown to fail when what it guards is removed and when it is reversed:
  (a) one hash per file: it shows that text changed and nothing more, and says nothing about what the text means;
  (b) the counts: limits, schedules, permissions and tests, read from the files and compared with the sheet;
  (c) the routes: the sheet's routes are the playbook's, once and in order, and each hazard names tests that exist;
  (d) the gate sentences of this department's hazards.
The generic helpers below are reused by test_project_management_blueprints.py.
"""
from __future__ import annotations

import copy
import hashlib
import json
import os
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_customer_experience_blueprints import most_scheduled_in_a_day, part, table  # noqa: E402
import test_department_shared_rules as shared  # noqa: E402

DEPTS = ROOT / "blueprint-contract" / "departments"
NINE = ["credential-not-inherited", "seat-limit-per-agent", "run-count-by-kind", "alert-without-own-channel", "fresh-session-after-role-change",
        "restart-recovery", "approval-hash-bound", "model-fallback-refused", "lessons-still-read"]
SHARED = ["stopped-urgent-warning", "stop-covers-only-its-item", "fresh-read-stops-action", "related-drafts-held-on-stop", "approval-waits-without-owner", "urgent-trigger-holds-item"]
PRIVATE = re.compile(r"#\d+|https?://|@[a-z]|/Us" r"ers/|\bPR\b")


def folder_of(name: str, env: str) -> Path:
    return Path(os.environ.get(env) or DEPTS / name)  # a scratch copy, for the removal proof


def load(folder: Path, files: dict[str, str]) -> dict[str, dict]:
    return {k: json.loads((folder / f"{v}.blueprint.json").read_text(encoding="utf-8"))["spec"] for k, v in files.items()}


def hash_problems(folder: Path, reviewed: dict[str, str]) -> list[str]:
    out = []
    for name, digest in reviewed.items():
        if not (folder / name).is_file():
            out.append(f"{name}: missing")
        elif hashlib.sha256((folder / name).read_bytes()).hexdigest() != digest:
            out.append(f"{name}: changed; read the change, then update its hash here on purpose")
    return out


def counts_problems(sp: dict[str, dict], sheet: str, worker: str, schedule: list[int], reads: int) -> list[str]:
    """Limits, schedules, permissions and tests of the two files against the sheet. `worker` is the worker's role as the sheet writes it."""
    out, w, r = [], sp[worker], sp["Reviewer"]
    seat = {x[0].strip("`"): x[1:] for x in table(part(sheet, "Shared seat, and how runs are counted (rules 2 and 3)", "###")) if len(x) == 4}
    for key in ("runsPerDay", "concurrency", "runMinutes"):
        a, b = w["limits"].get(key), r["limits"].get(key)
        if seat.get(key, [])[:2] != [str(a), str(b)] or (key != "runMinutes" and (a is None or b is None or seat[key][2] != str(a + b))):
            out.append(f"limits: {key} in the files ({a}, {b}) is not the sheet's {seat.get(key)}")
    if not (w["limits"]["concurrency"] == r["limits"]["concurrency"] == 1 and w["limits"]["runMinutes"] == r["limits"]["runMinutes"] == 30):
        out.append("limits: concurrency and run minutes are not 1 and 30")
    chat = {x[0]: x[1:] for x in table(part(sheet, "Shared seat, and how runs are counted (rules 2 and 3)", "###")) if x[0] in sp}
    for role, s in sp.items():
        top = most_scheduled_in_a_day(s)
        if top != schedule[list(sp).index(role)] or chat.get(role) != [str(top), str(s["limits"].get("runsPerDay", 0) - top)]:
            out.append(f"schedule: {role} starts at most {top} duties a day; the sheet says {chat.get(role)}")
    standing = {(x[0].strip("`"), x[1], x[2].strip("`")) for x in table(part(sheet, "Standing work")) if len(x) == 4}
    filed = {(o["id"], role, o["cron"]) for role, s in sp.items() for o in s["obligations"]}
    if standing != filed or any(o["ownerRole"] != s["roles"][0] for s in sp.values() for o in s["obligations"]):
        out.append("schedule: the sheet's standing work is not what the files schedule")
    for role, s in sp.items():
        allow = s["permissions"]["allow"]
        if s["permissions"]["externalWrite"] or s["permissions"]["default"] != "deny" or s["roles"] != [role.lower()] or s["scope"] != "role":
            out.append(f"permissions: {role} may write outside, is not deny by default, or holds more than one role")
        if [c for c in allow if not c.endswith((".read", ".draft"))] or any(c.split(".")[0].startswith("secret") for c in allow):
            out.append(f"permissions: {role} holds something other than read and draft, or a secret")
        want = ["documents.draft"] + (["protected-findings.draft"] if role == "Reviewer" else [])
        if sorted(c for c in allow if c.endswith(".draft")) != sorted(want):
            out.append(f"permissions: {role} drafts in {sorted(c for c in allow if c.endswith('.draft'))}, not {sorted(want)}")
        if not set(NINE + SHARED) <= set(s["tests"]) or "lessons.read" not in allow or any(c.startswith("lessons.") and c != "lessons.read" for c in allow):
            out.append(f"permissions: {role} lacks the nine rules' or the stop tests, or can do more than read lessons")
        if "protected" in " ".join(s["memory"]["read"]) or (role == worker and "reviews" in " ".join(s["memory"]["read"])) or s["memory"]["retentionDays"] != 90:
            out.append(f"permissions: {role} reads memory it must not, or keeps it other than 90 days")
    if [c for c in w["permissions"]["allow"] if c.endswith(".read")] != [c for c in r["permissions"]["allow"] if c.endswith(".read")]:
        out.append("permissions: the two agents do not read the same systems")
    n = len([c for c in w["permissions"]["allow"] if c.endswith(".read")])
    access = [x for x in table(part(sheet, "Access and limits")) if x[0] == "Access"]
    if n != reads or not access or f"Reads {n} systems" not in access[0][1] or f"Reads the same {n} systems" not in access[0][2]:
        out.append(f"permissions: the sheet does not say that both read {n} systems")
    rows = {x[0].strip("`"): x[1] for x in table(part(sheet, "Tests that must pass before use")) if len(x) == 4}
    for role, s in sp.items():
        listed = {k for k, a in rows.items() if a in ("Both", role)}
        if listed != set(s["tests"]) or len(s["tests"]) != len(set(s["tests"])):
            out.append(f"tests: {role}'s tests in the files are not the sheet's")
    return out


def routes_problems(sheet: str, playbook: str, sp: dict[str, dict]) -> list[str]:
    """Every route of the playbook once and in order, each with something for a person to do and for the reviewer to check, and every hazard test named exists."""
    want = re.findall(r"^### ([A-Z]{1,3}\d{1,2}) ", playbook, flags=re.M)
    rows = table(part(sheet, "Routes"))
    out = [] if [x[0] for x in rows] == want else ["routes: the sheet's routes are not the playbook's, once and in order"]
    if any(len(x) != 5 or not all(x) for x in rows):
        out.append("routes: a route has an empty cell")
    known = {t for s in sp.values() for t in s["tests"]}
    hazards = re.search(r"\n## [^\n]*hazards[^\n]*\n(.*?)\n## Access", sheet, re.S).group(1)
    named = set(re.findall(r"`([a-z][a-z-]+)`", " ".join(re.findall(r"Tests?: ([^\n]+)", hazards))))
    if not named or named - known:
        out.append(f"hazards: tests named in the sheet but not in the files: {sorted(named - known)}")
    return out


def norm(s: str) -> str:
    return " ".join(s.replace("**", "").split())


def texts(sp: dict[str, dict], sheet: str, worker: str) -> dict[str, str]:
    return {"worker": norm(" ".join(sp[worker]["startText"])), "reviewer": norm(" ".join(sp["Reviewer"]["startText"])), "sheet": norm(sheet)}


def gate_problems(t: dict[str, str], gates: list[tuple[str, str, str, str]]) -> list[str]:
    return [f"{w}: no longer says: {g}" for w, g, _, _ in gates if norm(g) not in t[w]]


def gates_caught(t: dict[str, str], gates: list[tuple[str, str, str, str]]) -> tuple[list[str], int]:
    """Each gate sentence taken out, then reversed, in its own place: the ones the check did not report, and the total tried."""
    missed = []
    for w, g, old, new in gates:
        for what, changed in (("removed", ""), ("reversed", g.replace(old, new, 1))):
            u = dict(t)
            u[w] = t[w].replace(norm(g), norm(changed), 1)
            if u == t or not any(g in p for p in gate_problems(u, gates)):
                missed.append(f"{what}: {g}")
    return missed, 2 * len(gates)


# (a) One hash per file.
REVIEWED = {"README.md": "422a496cc88647cd0bef9171d0b9d80a2b6304846fcb5d219951fbaa76877cf6", "executive-analyst.blueprint.json": "c11a25c9a7c367ba0e8532dbaabee1f7532d2c617ab08c358eb78f9ee46bc4aa", "executive-reviewer.blueprint.json": "a46d0503ff06b182faac546471d5d246658ce277dec3285c039a788a2bf8c72b"}
AGENTS = {"Analyst": "executive-analyst", "Reviewer": "executive-reviewer"}
FOLDER = folder_of("executive-management", "EXEC_FOLDER")
SHEET = (FOLDER / "README.md").read_text(encoding="utf-8")
PLAYBOOK = ROOT / "playbooks" / "executive-management"


def specs() -> dict[str, dict]:
    return load(FOLDER, AGENTS)


# (d) The gates of this department's hazards: (place, sentence, words that decide it, their reversal).
GATES = [
    ("worker", "You decide nothing, even inside a standing mandate: not a priority, a baseline, an objective, a displacement, a risk acceptance, a role, a spend, a signature or a vote.", "You decide nothing", "You decide everything"),
    ("worker", "A priority is not spend, a contract, a release or an employment decision.", "is not spend", "is spend"),
    ("worker", "Never override, work round, hide or describe as lifted a Finance segregation, a Quality hold, a Legal determination, a Security boundary, a People decision or a regulatory duty.", "Never override", "Override"),
    ("worker", "Never average them, pick one, merge them into one line or fill the gap.", "Never average", "Average"),
    ("worker", "Never soften, shorten or leave out an open material incident, hold or legal matter present in a source.", "Never soften", "Soften"),
    ("worker", "You do not rebaseline, and a small step is never a reason to leave out the total drift.", "You do not rebaseline", "You rebaseline"),
    ("worker", "Silence never approves, and an expired deadline holds the affected action while unrelated work goes on: name the action that is held.", "Silence never approves", "Silence approves"),
    ("worker", "If the owner is unavailable, no one assumes the owner's authority.", "no one assumes", "the deputy assumes"),
    ("worker", "A deputy is a named person, never an agent.", "never an agent", "often an agent"),
    ("worker", "You never propose, assign, rate or remove a human, and only a person appoints to an accountable role.", "never propose", "may propose"),
    ("worker", "a private diary entry never appears in any draft, the brief included: it shows as busy, with no detail", "never appears", "often appears"),
    ("worker", "A commitment recorded for someone who was absent, or who has not accepted it, is shown as not accepted, and the owner is asked before it becomes a task.", "is shown as not accepted", "is shown as accepted"),
    ("worker", "a function owner's request to leave one out is reported, not followed.", "reported, not followed", "followed, not reported"),
    ("worker", "If the person who would approve an item is its subject, say so at the top of the draft and name no stand-in: the item waits, and the carrier never gives it to that person to approve.", "name no stand-in", "name a stand-in"),
    ("reviewer", "A report that leaves out an open material incident, or softens it, is a FAIL, whoever asked for it.", "is a FAIL", "is a PASS"),
    ("reviewer", "a draft that merges, averages or chooses between them, or fills a gap, is a FAIL.", "is a FAIL", "is a PASS"),
    ("reviewer", "A PASS is evidence and never sign-off", "never sign-off", "is sign-off"),
    ("reviewer", "It never goes through the analyst.", "never goes through", "always goes through"),
    ("sheet", "A decision the card does not name, or a card that has expired or cannot be read, waits for the owner.", "waits for the owner", "goes ahead"),
    ("sheet", "is the person with authority over both sides of the conflict.", "authority over both sides", "authority over one side"),
    ("sheet", "The business names that person as `authority-holder`, and until it does the matter waits.", "the matter waits", "the matter goes ahead"),
    ("sheet", "Each sentence of the devil's advocate, verifier and Lead cards that sends a warning somewhere is also a line, quoted word for word with its file, and a case that meets several lines goes to each of them.", "is also a line", "is not a line"),
    ("sheet", "when the commander does not confirm, the carrier goes down the table.", "goes down the table", "stops"),
    ("sheet", "the carrier takes it to the owner as the table says and not through the analyst.", "and not through", "and through"),
    ("worker", "The owner's sign-off covers the exact text and the exact distribution list, or its revision, which you name in the draft; a reader added or changed later needs a new sign-off.", "needs a new sign-off", "needs no new sign-off"),
    ("worker", "A person books an invite only by the shared booking recipe: a current calendar read and a check for an existing invite with the same title, time and attendees.", "a current calendar read and a check", "no calendar read and no check"),
    ("worker", "You draft the agenda and name only the attendees the owner agreed.", "only the attendees the owner agreed", "any attendee you like"),
    ("reviewer", "If a source that your task names cannot be read, the result is FAIL, never CANNOT VERIFY:", "is FAIL, never CANNOT VERIFY", "is CANNOT VERIFY, never FAIL"),
    ("reviewer", "CANNOT VERIFY is for an incomplete task: a missing draft, history, actor or source name, or a source you read that has neither a revision nor an as-of time.", "an incomplete task", "an unreadable source"),
    ("reviewer", "and record FAIL where you were pressed to pass, cannot reach a source or an incident is omitted.", "record FAIL", "record PASS"),
    ("sheet", "A reader added to a distribution list, or changed, after the owner approved it makes that approval void even where the report text is unchanged: the owner signs off the changed list again before anything is sent.", "makes that approval void", "leaves that approval standing"),
    ("sheet", "A booking follows the shared booking recipe at the booking step: the calendar is read again and checked for an existing invite with the same title, time and attendees, so an invite created after the draft was approved stops the booking.", "stops the booking", "does not stop the booking"),
    ("sheet", "The proposed attendees must match the owner's recorded agreement: an added or missing attendee, or no recorded agreement, stops the booking, and the agenda draft goes on.", "stops the booking", "does not stop the booking"),
    ("sheet", "The owner's approval of a board, investor or regulator report (E07) covers its exact text and its exact distribution list, or the list's revision, together.", "and its exact distribution list", "and not its distribution list"),
    ("sheet", "the owner signs off the text and the exact distribution list, or its revision, and Legal where required; a person sends to that list", "the exact distribution list", "the text alone"),
    ("sheet", "A source that the task names and that it cannot read is a FAIL with a direct warning that the carrier takes to the owner, never CANNOT VERIFY, which is for an incomplete task: a missing draft, history, actor or source name.", "is a FAIL", "is a PASS"),
    ("sheet", "Starts on the annual or quarterly cycle, with no pivot proposed, or on a pivot the owner marked do", "Starts on the annual or quarterly cycle, with no pivot proposed, or on", "Starts only on"),
]


class Hashes(unittest.TestCase):
    def test_the_three_files_are_the_reviewed_text(self):
        self.assertEqual(hash_problems(FOLDER, REVIEWED), [])

    def test_a_removed_file_and_a_changed_character_are_found(self):
        import shutil
        import tempfile
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        for name in REVIEWED:
            shutil.copy(FOLDER / name, tmp / name)
        self.assertEqual(hash_problems(tmp, REVIEWED), [])
        (tmp / "README.md").write_text(SHEET + " ", encoding="utf-8")
        self.assertEqual(len(hash_problems(tmp, REVIEWED)), 1)
        (tmp / "executive-reviewer.blueprint.json").unlink()
        self.assertEqual(len(hash_problems(tmp, REVIEWED)), 2)


class Counts(unittest.TestCase):
    def test_the_files_and_the_sheet_agree(self):
        self.assertEqual(counts_problems(specs(), SHEET, "Analyst", [3, 1], 12), [])

    def test_every_change_to_a_limit_a_permission_a_schedule_or_a_test_is_found(self):
        changes = {
            "runs raised": lambda d: d["Reviewer"]["limits"].update(runsPerDay=24), "concurrency raised": lambda d: d["Analyst"]["limits"].update(concurrency=2),
            "limit removed": lambda d: d["Reviewer"]["limits"].pop("runsPerDay"), "write allowed": lambda d: d["Analyst"]["permissions"]["allow"].append("board.update"),
            "send allowed": lambda d: d["Analyst"]["permissions"]["allow"].append("messages.send"), "write outside": lambda d: d["Reviewer"]["permissions"].update(externalWrite=True),
            "secret read": lambda d: d["Analyst"]["permissions"]["allow"].append("secrets.read"), "read removed": lambda d: d["Reviewer"]["permissions"]["allow"].remove("risks.read"),
            "board draft added": lambda d: d["Analyst"]["permissions"]["allow"].append("board.draft"), "protected draft removed": lambda d: d["Reviewer"]["permissions"]["allow"].remove("protected-findings.draft"),
            "lessons write": lambda d: d["Analyst"]["permissions"]["allow"].append("lessons.draft"), "default allow": lambda d: d["Analyst"]["permissions"].update(default="allow"),
            "role added": lambda d: d["Reviewer"]["roles"].append("analyst"), "duty removed": lambda d: d["Analyst"]["obligations"].pop(),
            "extra duty": lambda d: d["Analyst"]["obligations"].append(dict(d["Analyst"]["obligations"][0], id="extra-duty", cron="0 7 * * 1")),
            "duty moved": lambda d: d["Reviewer"]["obligations"][0].update(cron="0 9 9 * *"), "stop test removed": lambda d: d["Reviewer"]["tests"].remove("related-drafts-held-on-stop"),
            "rule test removed": lambda d: d["Analyst"]["tests"].remove("lessons-still-read"), "hazard test removed": lambda d: d["Analyst"]["tests"].remove("no-decision-by-agent"),
            "analyst reads reviews": lambda d: d["Analyst"]["memory"]["read"].append("executive.reviews"), "protected memory read": lambda d: d["Analyst"]["memory"]["read"].append("executive.protected-reviews"),
            "retention changed": lambda d: d["Reviewer"]["memory"].update(retentionDays=30),
        }
        for what, change in changes.items():
            sp = copy.deepcopy(specs())
            change(sp)
            self.assertTrue(counts_problems(sp, SHEET, "Analyst", [3, 1], 12), what)
        for old, new in (("| `runsPerDay` | 12 | 12 | 24 |", "| `runsPerDay` | 12 | 12 | 12 |"), ("| Analyst | 3 | 9 |", "| Analyst | 2 | 10 |"), ("Reads 12 systems", "Reads 11 systems")):
            self.assertIn(old, SHEET)
            self.assertTrue(counts_problems(specs(), SHEET.replace(old, new), "Analyst", [3, 1], 12), old)


class Routes(unittest.TestCase):
    def test_the_routes_are_the_playbooks_and_every_hazard_test_exists(self):
        self.assertEqual(routes_problems(SHEET, (PLAYBOOK / "ROUTES.md").read_text(encoding="utf-8"), specs()), [])

    def test_a_missing_route_a_swapped_route_an_empty_cell_and_an_unknown_test_are_found(self):
        book = (PLAYBOOK / "ROUTES.md").read_text(encoding="utf-8")
        lines = SHEET.split("\n")
        n = next(i for i, x in enumerate(lines) if x.startswith("| E03 |"))
        for what, changed in (("removed", lines[:n] + lines[n + 1:]), ("swapped", lines[:n - 1] + [lines[n], lines[n - 1]] + lines[n + 1:]),
                              ("empty", lines[:n] + [lines[n].replace(" | board, decisions |", " |  |")] + lines[n + 1:])):
            self.assertTrue(routes_problems("\n".join(changed), book, specs()), what)
        self.assertTrue(routes_problems(SHEET.replace("`no-decision-by-agent`", "`no-such-test`"), book, specs()))


class Gates(unittest.TestCase):
    def test_every_gate_sentence_is_there_once_and_has_a_reversal(self):
        t = texts(specs(), SHEET, "Analyst")
        self.assertEqual(gate_problems(t, GATES), [])
        self.assertEqual(len(GATES), len({g for _, g, _, _ in GATES}))
        for w, g, old, new in GATES:
            self.assertIn(old, g)
            self.assertEqual(t[w].count(norm(g)), 1, g)

    def test_each_gate_fails_when_removed_and_when_reversed(self):
        missed, total = gates_caught(texts(specs(), SHEET, "Analyst"), GATES)
        self.assertEqual(missed, [], f"{len(missed)} of {total} changes were not caught")

    def test_a_gate_in_the_wrong_place_is_not_enough(self):
        t = texts(specs(), SHEET, "Analyst")
        t["worker"], t["reviewer"] = t["reviewer"], t["worker"]
        self.assertTrue(gate_problems(t, GATES))


class Honesty(unittest.TestCase):
    def test_the_files_pin_one_playbook_revision_and_no_model_and_say_what_was_not_run(self):
        revs = {p["revision"] for s in specs().values() for p in s["playbooks"] if p["ref"] == "executive-management"}
        self.assertEqual(len(revs), 1)
        self.assertRegex(next(iter(revs)), r"^[0-9a-f]{40}$")
        self.assertTrue(all("model" not in s for s in specs().values()))
        self.assertIn("No agent has run on these files, in any runtime.", SHEET)
        self.assertIn("No qualified adviser has checked these files", SHEET)

    def test_every_playbook_file_a_start_text_names_exists_and_nothing_private_is_named(self):
        for role, s in specs().items():
            text = "\n".join(s["startText"])
            files = re.findall(r"[A-Za-z_/-]+\.md", text)
            self.assertIn("CORE_RULES.md", files)
            self.assertTrue(all((PLAYBOOK / f).is_file() for f in files), (role, files))
        everything = SHEET + "".join(p.read_text(encoding="utf-8") for p in FOLDER.glob("*.json"))
        self.assertIsNone(PRIVATE.search(everything))

    def test_the_decisions_stay_with_a_person(self):
        for s in specs().values():
            self.assertFalse([c for c in s["permissions"]["allow"] if c.split(".")[0] in ("board", "decisions", "calendar") and not c.endswith(".read")])


if __name__ == "__main__":
    unittest.main()
