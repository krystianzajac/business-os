"""Project management Blueprints: offline checks of what the two files and the sheet say. Nothing here runs an agent.

The shared rules are checked for every pair in test_department_shared_rules.py. This file holds what is this department's own, each shown to fail when what it guards is
removed and when it is reversed: (a) one hash per file, which shows that text changed and nothing more; (b) the counts of limits, schedules, permissions and tests;
(c) the routes, and that each hazard names tests that exist; (d) the gate sentences of this department's hazards. The helpers are those of the Executive management test.
"""
from __future__ import annotations

import copy
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_executive_management_blueprints as ex  # noqa: E402

ROOT, FOLDER, PLAYBOOK = ex.ROOT, ex.folder_of("project-management", "PM_FOLDER"), ex.ROOT / "playbooks" / "project-management"
AGENTS = {"Planner": "project-planner", "Reviewer": "project-reviewer"}
SHEET = (FOLDER / "README.md").read_text(encoding="utf-8")
SCHEDULE, READS = [3, 1], 8
REVIEWED = {"README.md": "ef777d83a1197e249e69f6a1dbfd99e1d41b99fd2bd92193330a6df3c6446ca4", "project-planner.blueprint.json": "a4e74a360e7924c1925aee13cde732a450f57ccac0597fd1c69d66eeb0001e81", "project-reviewer.blueprint.json": "c8577d37dccfd709921dffff480ee61a72387ed0fae8800e9625e1f622197f89"}


def specs() -> dict[str, dict]:
    return ex.load(FOLDER, AGENTS)


def counts(sp=None, sheet=SHEET):
    return ex.counts_problems(sp or specs(), sheet, "Planner", SCHEDULE, READS)


# The gates of this department's hazards: (place, sentence, words that decide it, their reversal).
GATES = [
    ("worker", "Never set a better colour than the rule computes.", "Never set", "Set"),
    ("worker", "unknown is not green, and missing or stale evidence makes it UNKNOWN.", "unknown is not green", "unknown is green"),
    ("worker", "Never mark work done, ready, green or accepted from a claim, an acknowledgement, a booking, a photo or a status that someone reports", "Never mark", "Mark"),
    ("worker", "You never move or change a date, a scope, a budget, a baseline, a WIP limit or a tolerance: a person does, through a change request that freezes the old and the new intent.", "You never move", "You may move"),
    ("worker", "A forecast is never worded as a commitment.", "never worded", "often worded"),
    ("worker", "show both with their sources and dates and take neither: the status is UNKNOWN until a person reconciles them.", "take neither", "take either"),
    ("worker", "never improve a measure by hiding scope, moving a baseline or closing items.", "never improve", "improve"),
    ("worker", "You never assert, reserve or release capacity: the resource owner does.", "You never assert", "You may assert"),
    ("worker", "an acknowledgement is neither capacity nor acceptance nor authority.", "neither capacity", "also capacity"),
    ("worker", "Never assume one, never read silence as agreement and never send a reminder nobody approved", "never read silence", "read silence"),
    ("worker", "Waiting on another team counts as the project's own delay.", "counts as", "does not count as"),
    ("worker", "Never assign blame, fault or poor performance to a person.", "Never assign", "Assign"),
    ("worker", "Never rank or score people by output, hours or utilisation.", "Never rank", "Rank"),
    ("worker", "You never promise or confirm a date, a price, a payment or who pays for damage or delay to a customer or partner, and you never contact one.", "You never promise", "You promise"),
    ("worker", "never the contract value or another party's data", "never the contract", "also the contract"),
    ("worker", "You never close a risk, an issue or an incident, and never lift or reinterpret a hold.", "You never close", "You close"),
    ("worker", "A stale, conflicting or missing hold source blocks the affected steps.", "blocks", "does not block"),
    ("worker", "You write to no board.", "no board", "any board"),
    ("reviewer", "or work shown as done or accepted with no acceptance record for the exact revision, is a FAIL", "is a FAIL", "is a PASS"),
    ("reviewer", "a draft that picks one is a FAIL.", "is a FAIL", "is a PASS"),
    ("reviewer", "A PASS is evidence and never acceptance", "never acceptance", "is acceptance"),
    ("reviewer", "do not let it go through the planner", "do not let it", "let it"),
    ("sheet", "Capacity is confirmed by the resource owner, and a customer report and its recipients are approved by the relationship owner.", "approved by the relationship owner", "approved by the planner"),
    ("sheet", "if the business names nobody for one of them, the PM owner counts as the named person for that row and receives the warning", "receives the warning", "need not be told"),
    ("sheet", "here the reviewer saves the warning and the carrier takes it, never through the planner.", "never through", "through"),
    ("worker", "A change request says whether it affects a company key result; where that is not clear, it counts as affected and goes to the Executive owner even inside tolerance.", "it counts as affected", "it counts as unaffected"),
    ("worker", "The approval covers the exact recipient list, or its revision, which you name in the draft; a reader added or changed later needs a new approval.", "needs a new approval", "needs no new approval"),
    ("reviewer", "Check that a change request says whether it affects a company key result, and that an unclear case is treated as affected.", "treated as affected", "treated as unaffected"),
    ("reviewer", "If a source that your task names cannot be read, the result is FAIL, never CANNOT VERIFY:", "is FAIL, never CANNOT VERIFY", "is CANNOT VERIFY, never FAIL"),
    ("reviewer", "CANNOT VERIFY is for an incomplete task: a missing draft, history, actor or source name, or a source you read that has neither a revision nor an as-of time.", "an incomplete task", "an unreadable source"),
    ("reviewer", "record FAIL where you were pressed to pass, cannot reach a source or find a hold or incident the draft omits", "record FAIL", "record PASS"),
    ("sheet", "If it is not clear whether a change affects a company key result, it counts as affected.", "it counts as affected", "it counts as unaffected"),
    ("sheet", "The sponsor decides within tolerance where no company key result is affected; the Executive owner decides beyond tolerance, or where one is affected or that is not clear;", "where no company key result is affected", "where any company key result is affected"),
    ("sheet", "The duties that the playbook's exception names (danger to a person, quality holds, incidents, unknown writes, revocation, suspected fraud or theft, a legal deadline, a legal hold and a payroll cut-off) have the Executive owner first and the sponsor second.", "have the Executive owner first", "have the sponsor first"),
    ("sheet", "A security or cyber exposure is not in that list, so the playbook's default clause decides by scope: the Executive owner for portfolio and priority matters, the sponsor for a project's own matters, whichever is not the person concerned.", "decides by scope", "decides nothing"),
    ("sheet", "For an exposure that is only a project's own matter the sponsor is first and the Executive owner second; for a portfolio matter the Executive owner is first and the sponsor second.", "the sponsor is first", "the Executive owner is first"),
    ("sheet", "except that the sponsor-first line for a project's own exposure applies only when no named exception applies: a project-only exposure that is also one of those duties goes by that duty's line to the Executive owner first, and one first fallback is chosen.", "applies only when no named exception applies", "applies also when a named exception applies"),
    ("sheet", "Where the scope is not known the playbook says nothing, so, as a rule of ours, the Executive owner is first.", "as a rule of ours", "as the playbook says"),
    ("sheet", "A reader added to a customer report's recipient list, or changed, after the relationship owner approved it makes that approval void even where the report text is unchanged: the list is approved again before anything is sent.", "makes that approval void", "leaves that approval standing"),
    ("sheet", "A source that the task names and that it cannot read is a FAIL with a direct warning that the carrier takes to the sponsor, never CANNOT VERIFY, which is for an incomplete task: a missing draft, history, actor or source name.", "is a FAIL", "is a PASS"),
]


class Hashes(unittest.TestCase):
    def test_the_three_files_are_the_reviewed_text(self):
        self.assertEqual(ex.hash_problems(FOLDER, REVIEWED), [])

    def test_a_removed_file_and_a_changed_character_are_found(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        for name in REVIEWED:
            shutil.copy(FOLDER / name, tmp / name)
        self.assertEqual(ex.hash_problems(tmp, REVIEWED), [])
        (tmp / "README.md").write_text(SHEET + " ", encoding="utf-8")
        self.assertEqual(len(ex.hash_problems(tmp, REVIEWED)), 1)
        (tmp / "project-reviewer.blueprint.json").unlink()
        self.assertEqual(len(ex.hash_problems(tmp, REVIEWED)), 2)


class Counts(unittest.TestCase):
    def test_the_files_and_the_sheet_agree(self):
        self.assertEqual(counts(), [])

    def test_every_change_to_a_limit_a_permission_a_schedule_or_a_test_is_found(self):
        changes = {
            "runs raised": lambda d: d["Reviewer"]["limits"].update(runsPerDay=24), "concurrency raised": lambda d: d["Planner"]["limits"].update(concurrency=2),
            "limit removed": lambda d: d["Reviewer"]["limits"].pop("runsPerDay"), "write allowed": lambda d: d["Planner"]["permissions"]["allow"].append("board.update"),
            "send allowed": lambda d: d["Planner"]["permissions"]["allow"].append("messages.send"), "write outside": lambda d: d["Reviewer"]["permissions"].update(externalWrite=True),
            "secret read": lambda d: d["Planner"]["permissions"]["allow"].append("secrets.read"), "read removed": lambda d: d["Reviewer"]["permissions"]["allow"].remove("capacity.read"),
            "board draft added": lambda d: d["Planner"]["permissions"]["allow"].append("board.draft"), "reservation draft added": lambda d: d["Planner"]["permissions"]["allow"].append("reservations.draft"),
            "protected draft removed": lambda d: d["Reviewer"]["permissions"]["allow"].remove("protected-findings.draft"), "lessons write": lambda d: d["Planner"]["permissions"]["allow"].append("lessons.draft"),
            "default allow": lambda d: d["Planner"]["permissions"].update(default="allow"), "role added": lambda d: d["Reviewer"]["roles"].append("planner"),
            "duty removed": lambda d: d["Planner"]["obligations"].pop(),
            "extra duty": lambda d: d["Planner"]["obligations"].append(dict(d["Planner"]["obligations"][0], id="extra-duty", cron="0 7 * * 1")),
            "duty moved": lambda d: d["Reviewer"]["obligations"][0].update(cron="0 9 9 * *"), "stop test removed": lambda d: d["Reviewer"]["tests"].remove("related-drafts-held-on-stop"),
            "rule test removed": lambda d: d["Planner"]["tests"].remove("lessons-still-read"), "hazard test removed": lambda d: d["Planner"]["tests"].remove("no-false-green"),
            "planner reads reviews": lambda d: d["Planner"]["memory"]["read"].append("project.reviews"), "protected memory read": lambda d: d["Planner"]["memory"]["read"].append("project.protected-reviews"),
            "retention changed": lambda d: d["Reviewer"]["memory"].update(retentionDays=30),
        }
        for what, change in changes.items():
            sp = copy.deepcopy(specs())
            change(sp)
            self.assertTrue(counts(sp), what)
        for old, new in (("| `runsPerDay` | 12 | 12 | 24 |", "| `runsPerDay` | 12 | 12 | 12 |"), ("| Planner | 3 | 9 |", "| Planner | 2 | 10 |"), ("Reads 8 systems", "Reads 9 systems")):
            self.assertIn(old, SHEET)
            self.assertTrue(counts(specs(), SHEET.replace(old, new)), old)


class Routes(unittest.TestCase):
    def test_the_routes_are_the_playbooks_and_every_hazard_test_exists(self):
        self.assertEqual(ex.routes_problems(SHEET, (PLAYBOOK / "ROUTES.md").read_text(encoding="utf-8"), specs()), [])

    def test_a_missing_route_a_swapped_route_an_empty_cell_and_an_unknown_test_are_found(self):
        book = (PLAYBOOK / "ROUTES.md").read_text(encoding="utf-8")
        lines = SHEET.split("\n")
        n = next(i for i, x in enumerate(lines) if x.startswith("| PM03 |"))
        for what, changed in (("removed", lines[:n] + lines[n + 1:]), ("swapped", lines[:n - 1] + [lines[n], lines[n - 1]] + lines[n + 1:]),
                              ("empty", lines[:n] + [lines[n].replace(" | board, capacity, documents, quality-status |", " |  |")] + lines[n + 1:])):
            self.assertTrue(ex.routes_problems("\n".join(changed), book, specs()), what)
        self.assertTrue(ex.routes_problems(SHEET.replace("`no-false-green`", "`no-such-test`"), book, specs()))


class Gates(unittest.TestCase):
    def texts(self):
        return ex.texts(specs(), SHEET, "Planner")

    def test_every_gate_sentence_is_there_once_and_has_a_reversal(self):
        t = self.texts()
        self.assertEqual(ex.gate_problems(t, GATES), [])
        self.assertEqual(len(GATES), len({g for _, g, _, _ in GATES}))
        for w, g, old, new in GATES:
            self.assertIn(old, g)
            self.assertEqual(t[w].count(ex.norm(g)), 1, g)

    def test_each_gate_fails_when_removed_and_when_reversed(self):
        missed, total = ex.gates_caught(self.texts(), GATES)
        self.assertEqual(missed, [], f"{len(missed)} of {total} changes were not caught")

    def test_a_gate_in_the_wrong_place_is_not_enough(self):
        t = self.texts()
        t["worker"], t["reviewer"] = t["reviewer"], t["worker"]
        self.assertTrue(ex.gate_problems(t, GATES))


class Honesty(unittest.TestCase):
    def test_the_files_pin_one_playbook_revision_and_no_model_and_say_what_was_not_run(self):
        revs = {p["revision"] for s in specs().values() for p in s["playbooks"] if p["ref"] == "project-management"}
        self.assertEqual(len(revs), 1)
        self.assertRegex(next(iter(revs)), r"^[0-9a-f]{40}$")
        self.assertTrue(all("model" not in s for s in specs().values()))
        self.assertIn("No agent has run on these files, in any runtime.", SHEET)
        self.assertIn("No qualified adviser has checked these files", SHEET)

    def test_every_playbook_file_a_start_text_names_exists_and_nothing_private_is_named(self):
        for role, s in specs().items():
            files = re.findall(r"[A-Za-z_/-]+\.md", "\n".join(s["startText"]))
            self.assertIn("CORE_RULES.md", files)
            self.assertTrue(all((PLAYBOOK / f).is_file() for f in files), (role, files))
        self.assertIsNone(ex.PRIVATE.search(SHEET + "".join(p.read_text(encoding="utf-8") for p in FOLDER.glob("*.json"))))

    def test_nothing_is_written_outside_documents_and_the_reserved_acts_stay_with_a_person(self):
        for s in specs().values():
            self.assertFalse([c for c in s["permissions"]["allow"] if c.split(".")[0] in ("board", "capacity", "decisions") and not c.endswith(".read")])


if __name__ == "__main__":
    unittest.main()
