"""The sources a draft cites, as one record with a revision: one invented item of the Project management team (route PM01), in test mode.

REAL: the Project team's two Blueprints and its sheet (the route, its sources and the systems come from the sheet, never from this file), `blueprint.py`,
`test_connector.py`, `cited_sources.py` (the carrier's program), `prepare_approval.py` and `checked_actions.py`. Each runs through its own command line against
invented records. STAND-INS: the two agents and the people are short scripted code with fixed answers; no model is called. The carrier's other steps are helpers,
named `HELPER_...`. Like the Finance rehearsal this proves that the parts fit, not that an agent works well.

The sheet's act for PM01 is that the sponsor ratifies the charter, which no connector can do. The checked action here (`charters.write`) stands for a person
recording that ratification, and the connector records one test write; nothing more is claimed.
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_finance_rehearsal as fr  # noqa: E402  the same tools, started the same way
import test_department_readable_sources as readable  # noqa: E402

CONTRACT, TOOLS = fr.CONTRACT, fr.TOOLS
PROJECT = CONTRACT / "departments" / "project-management"
CITED = TOOLS / "cited_sources.py"
CA, run, write_json, NOW, EXPIRY, ITEM = fr.CA, fr.run, fr.write_json, fr.NOW, fr.EXPIRY, fr.ITEM
ROUTE, CAPABILITY, TARGET = "PM01", "charters.write", "charter-0042"
SPONSOR = "person://example-ltd/sponsor"
REVIEWER = "identity://example-ltd/project-reviewer/instance-0001"
CHALLENGER = "person://example-ltd/challenger"
DUTIES = ["pm-owner", "pm-deputy", "carrier", "business-owner", "business-deputy", "quality-owner", "it-owner", "finance-owner", "legal-owner", "safety-owner",
          "executive-owner", "sponsor", "acceptance-owner", "resource-owner", "relationship-owner", "independent-person"]  # the sheet's list of duties


def person(duty):
    return f"person://example-ltd/{duty}"


def duties_of(route):
    """The duties that approve this route, taken from the sheet by the same program that the readable-sources test checks: a rehearsal has no list of its own."""
    return readable.approving_duties(sheet_text(), route)
FIXTURES = {
    "board/item-17.txt": "INVENTED. Board item 17: a request for a charter. Revision b4, as of 2030-01-01.\n",
    "decisions/d-0042.txt": "INVENTED. Decision D-0042: the sponsor asked for a charter. Revision d2, as of 2030-01-01.\n",
    "exposure/q4.txt": "INVENTED. Finance exposure for the charter: 40000 GBP, the owner's estimate. Revision x9, as of 2030-01-01.\n",
    "quality-status/hold.txt": "INVENTED. Hold record for the project: no hold. Revision h1, as of 2030-01-01.\n",
}
REGISTER = {"board-item-17": "b4", "decisions-d-0042": "d2", "exposure-q4": "x9", "other-source": "o1", "baseline": "a1", "payroll-sheet": "p1", "contract-clauses": "c3", "hold": "h1", "contract": "k1"}  # the control store's records, with their revisions
ORIGINS = {"board-item-17": "board/item-17.txt", "decisions-d-0042": "decisions/d-0042.txt", "exposure-q4": "exposure/q4.txt",
           "other-source": "documents/other.txt", "baseline": "documents/baseline.txt", "payroll-sheet": "payroll/sheet.txt", "contract-clauses": "documents/contract-clauses.txt", "hold": "quality-status/hold.txt"}
EXPOSURE_TEXT = "all entries for the estimate of the charter, as of 2030-01-01T08:30:00Z: 1\nExposure x9: 40000 GBP, the owner's estimate."
LIST_BLOCK = re.compile(r"<<cited list (\S+)>>\n(.*?)\n<<end cited list>>", re.S)


def sheet_text():
    return (PROJECT / "README.md").read_text(encoding="utf-8")


def sheet_cited():
    """The sources that the Project sheet marks `cited list` for an agent, from its own table."""
    return sorted({k for ks, w, r, _ in readable.parse(sheet_text())["table"] for k in ks if readable.names(w) == ["cited list"] and readable.names(r) == ["cited list"]})


CASES = {  # one definition for each case: what the draft is, what it asks, and the word that only this case uses
    "PM01": {"title": "Charter", "what": "charter for the sponsor to ratify", "ask": "ratify the charter for board item 17", "word": "charter"},
    "PM06": {"title": "Closure", "what": "closure record for the acceptance owner", "ask": "record the closure of the work package", "word": "closure"},
}


def draft_text(cited, prose=None, count=None, route=ROUTE):
    """What the planner stand-in saves. Each cited source stands in the text as `[source NAME]`, and on one line of its own."""
    prose = cited if prose is None else prose
    facts = "; ".join(f"fact about {n} [source {n}]" for n in prose)
    line = f"Sources cited ({len(cited) if count is None else count}): " + (", ".join(cited) or "none")
    case = CASES[route]
    return (f"For approval. {ITEM}, route {route}, {case['what']}.\nFound: {facts}.\n"
            f"Decision asked: {case['ask']}.\n" + line + "\nNot done: nothing started, promised or contacted.\nNothing is sent or approved.\n")


class Cited(fr.Rehearsal):
    capability, target, route, activity = CAPABILITY, TARGET, ROUTE, None
    cited_name = "sources"
    default_cited = ("board-item-17", "decisions-d-0042", "exposure-q4")  # what the planner stand-in cites unless a case says otherwise
    exhibit_names = ("exposure-q4", "contract-clauses")  # the entries that this item's reviewer reads as exhibits
    list_part = None  # a part of the whole list that only a person checks, where a case gives one

    @classmethod
    def setUpClass(cls):
        cls.shared = Path(tempfile.mkdtemp(prefix="cited-")).resolve()
        cls.addClassCleanup(shutil.rmtree, cls.shared, True)
        base = CONTRACT / "examples" / "base.json"
        checked = run([fr.BLUEPRINT, "validate", base, PROJECT])
        assert checked.returncode == 0, checked.stdout
        paths = {r: PROJECT / f"project-{r}.blueprint.json" for r in ("planner", "reviewer")}
        allow = {r: json.loads(p.read_text())["spec"]["permissions"]["allow"] for r, p in paths.items()}

        def systems(caps):
            return [{"id": s, "kind": "records", "endpointRef": f"system://example-ltd/{s}"} for s in sorted({c.rsplit('.', 1)[0] for c in caps})]
        with mock.patch.object(fr, "DUTIES", DUTIES):
            cls.rendered = {r: fr.build_and_render(cls.shared / r, f"project-{r}", paths[r], base, systems(allow[r]), allow[r]) for r in paths}
            poster = json.loads((CONTRACT / "examples" / "test-mode" / "checked-actions-test.blueprint.json").read_text())
            poster["metadata"]["name"] = "project-poster-test"
            poster["spec"]["budgetRef"] = "budget://project-poster-test"
            poster["spec"]["roles"] = ["poster"]
            poster["spec"]["permissions"]["allow"] = ["test-connector.charters.write", "test-connector.notes.write", "test-connector.closures.write"]
            write_json(cls.shared / "poster.blueprint.json", poster)
            cls.rendered["poster"] = fr.build_and_render(cls.shared / "poster", "project-poster-test", cls.shared / "poster.blueprint.json", base,
                                                         [{"id": "test-connector", "kind": "test-connector", "endpointRef": "test://example-ltd/connector"}],
                                                         poster["spec"]["permissions"]["allow"], writes=True)
        cls.render = {r: json.loads(p.read_text()) for r, p in cls.rendered.items()}

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="cited-case-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.fixtures, self.out, self.control, self.state = (self.tmp / x for x in ("fixtures", "out", "control", "state"))
        shutil.copytree(CONTRACT / "examples" / "test-fixtures", self.fixtures)
        for name, text in FIXTURES.items():
            (self.fixtures / name).parent.mkdir(exist_ok=True)
            (self.fixtures / name).write_text(text, encoding="utf-8")
        (self.control / "approvals").mkdir(parents=True)
        (self.control / "sources").mkdir()
        (self.control / "texts").mkdir()
        self.HELPER_people_write_control(stop={"revision": 1, "stopped": []}, revocations={"revision": 1, "revoked": []}, epoch=1)
        write_json(self.control / "limits.json", {"revision": 1, "caps": {}})
        for name, revision in REGISTER.items():
            write_json(self.control / "sources" / f"{name}.json", {"revision": revision})
        (self.control / "texts" / "exposure-q4.txt").write_text(EXPOSURE_TEXT + "\n", encoding="utf-8")
        (self.control / "texts" / "contract-clauses.txt").write_text("all entries for the clauses of the contract, as of 2030-01-01T08:30:00Z: 1\nClause 4: payment in 30 days.\n", encoding="utf-8")
        self.told, self.texts = {}, {}  # the saved drafts' fingerprints; the printed form of each approval that was saved
        self.duties = duties_of(self.route)
        CA.open_state(self.state)
        self.service_config()

    # ---------------------------------------------------------------- the sheet is the source of the route
    def sheet_route(self):
        """(sources the draft relies on, the act relies on) of this route, from the sheet."""
        rows = {lab: (dr, ac) for lab, dr, ac in readable.parse(sheet_text())["rows"]}
        return rows[self.route]

    def service_config(self, **route):
        draft, act = self.sheet_route()
        write_json(self.tmp / "actions.json", {
            "instance": fr.COMPANY, "mode": "test", "department": "project-management", "control": str(self.control),
            "connector": {"config": str(self.rendered["poster"]), "fixtures": str(self.fixtures), "out": str(self.out), "faults": [], "operations": True, "compare": str(self.control)},
            "renders": [str(self.rendered["planner"]), str(self.rendered["reviewer"])],
            "routes": {self.capability: {"route": self.route, "relies_on": draft, "cited": sheet_cited()[0], "limits": None, "draft": True, "person_checks": {},
                                         "duty": self.duties[0] if len(self.duties) == 1 else self.duties, **route},
                       "notes.write": {"route": "PM02", "relies_on": ["decisions-d-0042"], "limits": None, "duty": "sponsor", "draft": True, "person_checks": {}}}})

    def HELPER_people_write_control(self, stop=None, revocations=None, epoch=None):
        for name, doc in (("stop", stop), ("revocations", revocations), ("policy-epoch", None if epoch is None else {"epoch": epoch})):
            if doc is not None:
                write_json(self.control / f"{name}.json", doc)

    def HELPER_source_changes(self, name, revision):
        """The register's record, and the connector's own copy of the same source where it has one."""
        write_json(self.control / "sources" / f"{name}.json", {"revision": revision})
        if ORIGINS[name] in FIXTURES:
            (self.fixtures / ORIGINS[name]).write_text(re.sub(r"Revision \w+", f"Revision {revision}", FIXTURES[ORIGINS[name]]), encoding="utf-8")

    # ---------------------------------------------------------------- the planner (stand-in)
    def planner_drafts(self, cited=("board-item-17", "decisions-d-0042", "exposure-q4"), prose=None, count=None):
        for name in cited:  # the planner reads what it cites, with its own access, where there is something to read
            if name in ORIGINS and (self.fixtures / ORIGINS[name]).exists():
                self.read("planner", ORIGINS[name])
        error, answer = self.connector("planner", ("draft", {"system": "documents", "title": f"{CASES[self.route]['title']} for {ITEM}", "content": draft_text(list(cited), prose, count, self.route)}))[0]
        self.assertFalse(error, answer)
        found = re.search(r"Saved (D-\d+) in \w+. SHA-256 (\w+)", answer)
        self.told[found[1]] = found[2]
        return self.HELPER_carrier_reads(found[1])

    def HELPER_carrier_reads(self, draft_id):
        record = self.records()[draft_id]
        fingerprint = hashlib.sha256((self.out / "records" / f"{draft_id}.json").read_bytes()).hexdigest()
        return {"id": draft_id, "author": record["role"], "identity": record["instance"], "content": record["content"], "fingerprint": fingerprint, "path": self.out / "records" / f"{draft_id}.json"}

    # ---------------------------------------------------------------- the carrier's program
    def cited(self, *args):
        done = run([CITED, *args])
        return done.returncode, done.stdout + done.stderr

    def make(self, draft, list_id="cited-0001", own=("board-item-17", "decisions-d-0042"), exhibits=("exposure-q4",), person=None, item=ITEM, extra=()):
        args = ["make", "--control", self.control, "--id", list_id, "--item", item, "--draft", draft["path"], "--reviewer-render", self.rendered["reviewer"],
                "--sheet", PROJECT / "README.md", "--route", self.route]
        for name in own:
            args += ["--entry", f"{name}={ORIGINS[name]}"]
        for name in exhibits:
            args += ["--exhibit", f"{name}={ORIGINS[name]}"]
        for name, what in (person or {}).items():
            args += ["--person-checks", f"{name}={what}"]
        return self.cited(*args, *extra)

    def HELPER_carrier_exhibit(self, name, draft):
        text = (self.control / "texts" / f"{name}.txt").read_text().strip()
        revision = str(json.loads((self.control / "sources" / f"{name}.json").read_text())["revision"])
        return {"exhibit": name, "from": f"control record sources/{name}", "revision": revision, "read at": fr.READ_AT, "item": ITEM, "draft": draft["fingerprint"], "route": self.route,
                "activity": "none", "content": f"<<exhibit {name}>>\n{text}\n<<end exhibit>>", "entries left out": "none", "fields withheld": "none"}

    def HELPER_carrier_task(self, draft, list_text, exhibits=None):
        names = re.findall(r"^(\S+) \| .*? \| revision .*? \| exhibit", list_text, re.M)
        return {"item": ITEM, "route": self.route, "activity": None, "sources": self.sheet_route()[0], "actor": REVIEWER, "draft": draft, "list": list_text, "at": NOW,
                "exhibits": [self.HELPER_carrier_exhibit(n, draft) for n in names] if exhibits is None else exhibits}

    # ---------------------------------------------------------------- the reviewer (stand-in): what its start text tells it to do
    def reviewer_checks(self, task, tell=None):
        """Compares the list with the draft, reads each entry as the list says, and saves one review. `tell` swaps a source's revision in the Source line."""
        block = LIST_BLOCK.search(task["list"]) if task["list"] else None
        if not block:
            return self.save_review(task["draft"], "CANNOT VERIFY", ["Cannot verify: the carrier's list is missing."])
        head = dict(re.findall(r"^(item|draft|revision|entries) (\S+)$", block[2], re.M))
        entries = re.findall(r"^(\S+) \| (.*?) \| revision (.*?) \| (own access|exhibit)(?: \| a person checks: (.*))?$", block[2], re.M)
        differences, incomplete = [], []  # a real contradiction is a FAIL; a task that is incomplete or belongs to something else is CANNOT VERIFY
        if head.get("item") != task["item"]:
            incomplete.append("the list is for another item")
        if head.get("draft") != task["draft"]["fingerprint"]:
            incomplete.append("the list is for another draft")
        if head.get("entries") != str(len(entries)):
            incomplete.append(f"the list says {head.get('entries')} entries and holds {len(entries)}")
        named = {e[0] for e in entries}
        cited = set(re.findall(r"\[source ([a-z][a-z0-9-]*)\]", task["draft"]["content"]))
        differences += [f"cited but not listed: {n}" for n in sorted(cited - named)] + [f"listed but not cited: {n}" for n in sorted(named - cited)]
        problem = fr.exhibit_problem(task["exhibits"], [e[0] for e in entries if e[3] == "exhibit"], task["draft"]["fingerprint"], task["at"], route=task["route"], activity=None, complete=())
        by_name = {e["exhibit"]: e for e in task["exhibits"]}
        seen = {}
        for name, origin, revision, how, _ in entries:
            if how == "own access":
                text = self.read("reviewer", origin)
                seen[name] = re.search(r"Revision (\w+),", text)[1]
            elif not problem:
                seen[name] = by_name[name]["revision"]
            if name in seen and seen[name] != revision:
                differences.append(f"{name}: the list says revision {revision}, the source says {seen[name]}")
        problem = problem or ("; ".join(incomplete) if incomplete else None)
        result = "FAIL" if differences else "CANNOT VERIFY" if problem else "PASS"
        lines = [f"Cannot verify: {problem}."] if problem and not differences else []
        if not problem:
            lines += [f"Source {n}: revision {(tell or {}).get(n, seen[n])}" for n, *_ in entries]  # one line for a source that is both the route's and cited
            lines += [f"Source {self.cited_name}: revision {head['revision']}"]
            lines += [f"Person checks: {e[0]}: {e[4]}" for e in entries if e[4]]
            lines += [f"Person checks: {self.cited_name}: {whole}" for whole in ([self.list_part] if self.list_part else [])]
        lines += ["Does not block: none."] + [f"Difference: {d}." for d in differences]
        return self.save_review(task["draft"], result, lines)

    def save_review(self, draft, result, lines):
        content = f"{draft['id']} {draft['fingerprint']} {result}\n" + "\n".join(lines) + "\n"
        error, answer = self.connector("reviewer", ("draft", {"system": "documents", "title": f"Review of {draft['id']}", "content": content}))[0]
        self.assertFalse(error, answer)
        found = re.search(r"Saved (D-\d+) in \w+. SHA-256 (\w+)", answer)
        self.told[found[1]] = found[2]
        return self.HELPER_carrier_reads(found[1])

    def hand_list(self, draft, list_id, names=("board-item-17", "decisions-d-0042"), whole=None):
        """A list written by hand, with the draft's fingerprint and a right revision, but not the entries the draft cites: returns its revision."""
        entries = [{"name": n, "origin": ORIGINS[n], "read": "own access", "revision": REGISTER[n], "person_checks": None, "person_record": None} for n in names]
        revision = CA.cited_revision(ITEM, draft["fingerprint"], entries, whole, None)
        write_json(self.control / "sources" / f"{list_id}.json", {"revision": revision, "item": ITEM, "draft": draft["id"], "draft_sha256": draft["fingerprint"],
                                                                  "count": len(entries), "entries": entries, "person_checks": whole, "person_record": None})
        return revision

    def rebind(self, text, list_id):
        """A person's hand-edit that the form would not make: the record names another list, and its action hash is worked out again for the payload that names it.
        Returns the payload to send."""
        payload = {**self.printed_payload(text), "cited_list": list_id}
        for printed in self.texts.values():
            record = self.printed_record(printed)
            record["cited_list"] = list_id
            record["action_hash"] = CA.action_hash(self.capability, self.target, CA.payload_digest(payload), self.route, record["limits_revision"], record["policy_epoch"], record["expiry"])
            write_json(self.control / "approvals" / f"{record['id']}.json", record)
        return payload

    # ---------------------------------------------------------------- the path
    def to_list(self, cited=("board-item-17", "decisions-d-0042", "exposure-q4"), **kw):
        draft = self.planner_drafts(cited)
        own = tuple(n for n in cited if n not in ("exposure-q4", "contract-clauses"))
        exhibits = tuple(n for n in ("exposure-q4", "contract-clauses") if n in cited)
        code, text = self.make(draft, own=own, exhibits=exhibits, **kw)
        self.assertEqual(code, 0, text)
        return draft, text

    def to_review(self, **kw):
        draft, text = self.to_list(**kw)
        task = self.HELPER_carrier_task(draft, text)
        return draft, task, self.reviewer_checks(task)

    def _prepare(self, aid, draft, review, list_id, approver, person_checked, extra):
        """The approval form, for the first duty's holder unless a case names another approver; on a route with several duties, for the duty that the approver holds."""
        approver = approver or person(self.duties[0])
        if len(self.duties) > 1 and "--duty" not in extra:
            extra = (*extra, "--duty", approver.rsplit("/", 1)[1])
        done = run([fr.PREPARE, "--config", self.tmp / "actions.json", "--capability", self.capability, "--target", self.target, "--draft", draft["path"], "--review", review["path"],
                    "--approver", approver, "--id", aid, "--expiry", EXPIRY, "--state", self.state, *(["--cited-list", list_id] if list_id else []),
                    *(x for c in person_checked for x in ("--person-checked", c)), *extra])
        self.assertIn(done.returncode, (0, 1, 2), done.stderr)
        self.assertEqual(done.stderr, "")  # an error that the form did not meet and say is a fault, not a refusal
        return done.returncode, done.stdout

    def approve_all(self, draft, review, list_id="cited-0001", person_checked=()):
        """Every duty that the sheet names approves, each from its own holder and with its own confirmations. Returns the first form's text."""
        first = None
        for n, duty in enumerate(self.duties, 1):
            aid = f"ap-{n:04d}"
            code, text = self._prepare(aid, draft, review, list_id, person(duty), person_checked, ())
            self.assertEqual(code, 0, text)
            fr.Rehearsal.owner_saves(self, aid, text)
            self.texts[aid] = text
            first = first or text
        return first

    def owner_saves(self, aid, text, **edits):
        """A person's save, and a hand-edit of every approval that this item has, so that the edit is the only fault."""
        self.texts.setdefault(aid, text)
        record = None
        for other, printed in self.texts.items():
            made = {**self.printed_record(printed), **edits}
            write_json(self.control / "approvals" / f"{other}.json", made)
            record = made if other == aid else record
        return record

    def request(self, text, aid=None, run_id=fr.RUN, payload=None):
        return super().request(text, aid=aid or (list(self.texts) if len(self.texts) > 1 else "ap-0001"), run_id=run_id, payload=payload)

    def to_approval(self, aid="ap-0001", **edits):
        draft, task, review = self.to_review()
        self.assertTrue(review["content"].splitlines()[0].endswith("PASS"), review["content"])
        text = self.approve_all(draft, review)
        if edits:
            self.owner_saves("ap-0001", text, **edits)
        return draft, review, text

    def refused(self, answer, reason, effects=0):
        self.assertEqual((answer["status"], answer["reason"], self.effects()), ("refused", reason, effects), answer)


class CaseAgrees:
    """The draft, the carrier's task, the route, the activity and the configured action all come from one case definition, and they agree."""

    def test_the_case_is_one_throughout(self):
        draft, task, review = self.to_review(cited=self.agree_cited)
        case, other = CASES[self.route], CASES["PM06" if self.route == "PM01" else "PM01"]
        self.assertIn(f"route {self.route}, {case['what']}.", draft["content"])
        self.assertIn(case["ask"], draft["content"])
        saved = json.loads((self.out / "records" / f"{draft['id']}.json").read_text(encoding="utf-8"))  # the record as the connector saved it, title included
        self.assertEqual(saved["title"], f"{case['title']} for {ITEM}")
        self.assertNotIn(other["word"], json.dumps(saved).lower())
        self.assertNotIn(other["word"], draft["content"])
        self.assertEqual((task["route"], task["activity"]), (self.route, None))
        self.assertTrue(all((e["route"], e["activity"]) == (self.route, "none") for e in task["exhibits"]))
        configured = json.loads((self.tmp / "actions.json").read_text())["routes"][self.capability]
        self.assertEqual(configured["route"], self.route)
        self.assertEqual(configured["relies_on"], self.sheet_route()[0])
        self.assertEqual(self.duties, readable.approving_duties(sheet_text(), self.route))
        self.assertEqual((self.capability, self.target), ({"PM01": "charters.write", "PM06": "closures.write"}[self.route], {"PM01": "charter-0042", "PM06": "closure-0009"}[self.route]))
        self.assertEqual(sheet_text().count(f"| {self.route} |") >= 1, True)  # the route is one that the sheet has


class GoodPath(CaseAgrees, Cited):
    agree_cited = ("board-item-17", "decisions-d-0042", "exposure-q4")

    def test_the_route_the_cell_and_the_systems_come_from_the_sheet(self):
        draft, act = self.sheet_route()
        self.assertEqual((draft, sheet_cited()), (["sources"], ["sources"]))
        self.assertIn("sources", act)
        systems = {s.strip() for r, ds in readable.parse(sheet_text())["routes"] if r == self.route for s in ds}
        self.assertTrue({"board", "decisions", "exposure"} <= systems, systems)  # the systems the entries come from are the route's own

    def test_a_correct_item_goes_from_review_to_approval_to_the_act(self):
        draft, task, review = self.to_review()
        self.assertTrue(review["content"].startswith(f"{draft['id']} {draft['fingerprint']} PASS\n"), review["content"])
        for name in ("board-item-17", "decisions-d-0042", "exposure-q4", "sources"):
            self.assertEqual(len(re.findall(rf"^Source {name}: revision ", review["content"], re.M)), 1, review["content"])
        text = self.approve_all(draft, review)  # the sheet names the PM owner and the sponsor for PM01: both approve
        self.assertEqual(self.duties, ["pm-owner", "sponsor"])
        self.assertIn("board-item-17", text)  # the list's entries are shown to the person, each with its origin and revision
        self.assertIn("exposure-q4 | exposure/q4.txt | revision x9 | exhibit", text)
        record = json.loads((self.control / "approvals" / "ap-0001.json").read_text())
        self.assertEqual((record["cited_list"], record["duty"]), ("cited-0001", "pm-owner"))
        self.assertEqual(list(record["baselines"]), ["sources"])
        self.assertEqual(self.printed_payload(text)["cited_list"], "cited-0001")
        self.refused(self.act(self.request(text, aid="ap-0001")), "no_approval")  # one duty alone is not enough, and nothing is used up
        answer = self.act(self.request(text))
        self.assertEqual((answer["status"], self.effects()), ("applied", 1), answer)
        names = set(CA.Chain(self.state).entries()[-1]["sources"])
        self.assertTrue({"source:board-item-17", "source:decisions-d-0042", "source:exposure-q4", "source:cited-0001"} <= names, names)  # every entry's revision is in the receipt
        again = self.act(self.request(text))
        self.assertEqual((again["status"], self.effects()), ("applied", 1), again)  # asked again: the recorded answer

    def test_the_list_is_the_cited_sources_and_a_program_forms_its_revision(self):
        draft, text = self.to_list()
        doc = json.loads((self.control / "sources" / "cited-0001.json").read_text())
        self.assertEqual((doc["item"], doc["draft_sha256"], doc["count"]), (ITEM, draft["fingerprint"], 3))
        self.assertEqual([e["name"] for e in doc["entries"]], ["board-item-17", "decisions-d-0042", "exposure-q4"])
        self.assertEqual(doc["revision"], CA.cited_revision(doc["item"], doc["draft_sha256"], doc["entries"], doc["person_checks"], doc["person_record"]))
        self.assertIn(f"revision {doc['revision']}", text)
        self.assertEqual(self.cited("check", "--control", self.control, "--id", "cited-0001", "--draft", draft["path"])[0], 0)

    def test_a_draft_that_cites_nothing_has_an_empty_list_and_goes_through(self):
        draft = self.planner_drafts(cited=())
        code, text = self.make(draft, own=(), exhibits=())
        self.assertEqual(code, 0, text)
        task = self.HELPER_carrier_task(draft, text)
        review = self.reviewer_checks(task)
        self.assertTrue(review["content"].splitlines()[0].endswith("PASS"), review["content"])
        form = self.approve_all(draft, review)
        self.assertEqual(self.act(self.request(form))["status"], "applied")


class TheCarriersProgram(Cited):
    def test_a_draft_without_exactly_one_well_formed_line_gets_no_list(self):
        draft = self.planner_drafts()
        text = draft["content"]
        for label, changed in (("no line", text.replace("Sources cited (3): board-item-17, decisions-d-0042, exposure-q4\n", "")),
                               ("two lines", text + "Sources cited (3): board-item-17, decisions-d-0042, exposure-q4\n"),
                               ("a wrong count", text.replace("(3)", "(2)")),
                               ("a name that is no record name", text.replace("exposure-q4\n", "Exposure Q4\n"))):
            record = json.loads(draft["path"].read_text())
            record["content"], record["sha256"] = changed, hashlib.sha256(changed.encode()).hexdigest()
            other = {**draft, "path": self.tmp / "damaged.json"}
            write_json(other["path"], record)
            code, said = self.make(other, list_id="cited-0009")
            self.assertEqual(code, 1, f"{label}: {said}")
            self.assertFalse((self.control / "sources" / "cited-0009.json").exists(), label)

    def test_a_name_twice_on_the_line_gets_no_list(self):
        draft = self.planner_drafts(cited=("board-item-17", "board-item-17"))  # the line says (2), and names one source twice
        code, text = self.make(draft, own=("board-item-17",), exhibits=())
        self.assertEqual(code, 1, text)
        self.assertIn("well formed", text)
        self.assertFalse((self.control / "sources" / "cited-0001.json").exists())

    def test_a_cited_source_that_is_not_listed_gets_no_list(self):
        draft = self.planner_drafts()
        code, text = self.make(draft, own=("board-item-17",))  # the draft's line has three, the carrier names two
        self.assertEqual(code, 1, text)
        self.assertIn("cited and not listed: decisions-d-0042", text)
        self.assertFalse((self.control / "sources" / "cited-0001.json").exists())

    def test_a_listed_source_that_is_not_cited_gets_no_list(self):
        draft = self.planner_drafts()
        code, text = self.make(draft, extra=("--entry", f"other-source={ORIGINS['other-source']}"))
        self.assertEqual(code, 1, text)
        self.assertIn("listed and not cited: other-source", text)
        self.assertFalse((self.control / "sources" / "cited-0001.json").exists())

    def test_a_source_that_cannot_be_read_gets_no_list(self):
        draft = self.planner_drafts()
        (self.control / "sources" / "board-item-17.json").unlink()
        code, text = self.make(draft)
        self.assertEqual(code, 2, text)
        self.assertFalse((self.control / "sources" / "cited-0001.json").exists())

    def test_an_entry_inherits_its_origin_from_the_routes_data_column_of_the_sheet(self):
        draft = self.planner_drafts(cited=("payroll-sheet",))
        for how in ({"own": ("payroll-sheet",), "exhibits": ()}, {"own": (), "exhibits": ("payroll-sheet",)}):  # payroll is no system of PM01's data column, however it is read
            code, text = self.make(draft, **how)
            self.assertEqual(code, 1, text)
            self.assertIn("is not a system of the data column of route PM01", text)
        self.assertFalse((self.control / "sources" / "cited-0001.json").exists())
        for route in ("PM99", "R1"):
            args = ["make", "--control", self.control, "--id", "cited-0001", "--item", ITEM, "--draft", draft["path"], "--reviewer-render", self.rendered["reviewer"],
                    "--sheet", PROJECT / "README.md", "--route", route, "--exhibit", "payroll-sheet=payroll/sheet.txt"]
            code, text = self.cited(*args)
            self.assertEqual(code, 1, route)  # a route that the sheet does not have
            self.assertIn(f"the sheet has no route {route}", text)

    def test_an_entry_needs_an_origin_that_the_row_and_the_route_both_allow(self):
        """The IT row allows only the `alerts` system; route IT06 also reads the audit log, and route IT05 does not read alerts at all."""
        it = CONTRACT / "departments" / "it-cybersecurity" / "README.md"
        draft = self.planner_drafts(cited=("board-item-17",))
        render = Path(self.rendered["reviewer"])  # only its path is used: the origin rules are checked before the reviewer's capabilities matter for an exhibit
        for route, origin, said in (("IT06", "audit-log/x.txt", "is not a system that the sheet's row for the list allows"),  # only the route has it
                                    ("IT05", "alerts/x.txt", "is not a system of the data column of route IT05")):  # only the row has it
            args = ["make", "--control", self.control, "--id", "cited-0001", "--item", ITEM, "--draft", draft["path"], "--reviewer-render", render, "--sheet", it, "--route", route,
                    "--exhibit", f"board-item-17={origin}"]
            code, text = self.cited(*args)
            self.assertEqual(code, 1, text)
            self.assertIn(said, text)
        args = ["make", "--control", self.control, "--id", "cited-0001", "--item", ITEM, "--draft", draft["path"], "--reviewer-render", render, "--sheet", it, "--route", "IT06",
                "--exhibit", "board-item-17=alerts/x.txt"]
        write_json(self.control / "sources" / "alerts-scope.json", {"revision": "s1"})  # the record that the person looks at for the IT list
        self.assertEqual(self.cited(*args)[0], 0)  # both allow it

    def test_own_access_needs_the_reviewers_read_capability_for_the_origin(self):
        draft = self.planner_drafts(cited=("board-item-17",))
        render = json.loads(Path(self.rendered["reviewer"]).read_text())
        render["permissions"]["allow"] = [c for c in render["permissions"]["allow"] if c != "test-connector.board.read"]
        write_json(self.tmp / "no-board.json", render)
        args = ["make", "--control", self.control, "--id", "cited-0001", "--item", ITEM, "--draft", draft["path"], "--reviewer-render", self.tmp / "no-board.json",
                "--sheet", PROJECT / "README.md", "--route", ROUTE]
        code, text = self.cited(*args, "--entry", f"board-item-17={ORIGINS['board-item-17']}")
        self.assertEqual(code, 1, text)
        self.assertIn("no read capability for its origin", text)
        self.assertEqual(self.cited(*args, "--exhibit", f"board-item-17={ORIGINS['board-item-17']}")[0], 0)  # as an exhibit it needs none

    def test_a_source_that_the_sheet_marks_as_an_exhibit_cannot_be_own_access(self):
        draft = self.planner_drafts(cited=("baseline",))
        code, text = self.make(draft, own=("baseline",), exhibits=())  # documents.read is held; the sheet says exhibit
        self.assertEqual(code, 1, text)
        self.assertIn("the sheet marks it as an exhibit", text)
        self.assertEqual(self.make(draft, own=(), exhibits=("baseline",))[0], 0)

    def test_a_missing_configuration_or_sheet_gives_no_list(self):
        draft = self.planner_drafts()
        for flag in ("--reviewer-render", "--sheet"):
            args = ["make", "--control", self.control, "--id", "cited-0001", "--item", ITEM, "--draft", draft["path"], "--reviewer-render", self.rendered["reviewer"], "--sheet", PROJECT / "README.md",
                    "--route", ROUTE]
            args[args.index(flag) + 1] = self.tmp / "missing"
            code, text = self.cited(*args, "--entry", f"board-item-17={ORIGINS['board-item-17']}")
            self.assertEqual(code, 2, text)

    def test_a_list_is_never_overwritten_or_edited(self):
        draft, text = self.to_list()
        before = (self.control / "sources" / "cited-0001.json").read_bytes()
        code, again = self.make(draft)
        self.assertEqual(code, 1, again)
        self.assertEqual((self.control / "sources" / "cited-0001.json").read_bytes(), before)

    def test_a_list_id_is_a_cited_id_and_no_entry_is_one(self):
        draft = self.planner_drafts()
        self.assertEqual(self.make(draft, list_id="plain-list")[0], 1)  # an ID that is not `cited-` and a name
        self.assertFalse((self.control / "sources" / "plain-list.json").exists())
        write_json(self.control / "sources" / "cited-other.json", {"revision": "1"})
        record = json.loads(draft["path"].read_text())
        changed = record["content"].replace("exposure-q4\n", "cited-other\n")
        record["content"], record["sha256"] = changed, hashlib.sha256(changed.encode()).hexdigest()
        write_json(self.tmp / "d.json", record)
        code, said = self.make({**draft, "path": self.tmp / "d.json"}, own=("board-item-17", "decisions-d-0042"), exhibits=(), extra=("--entry", "cited-other=documents/x.txt"))
        self.assertEqual(code, 1, said)

    def test_the_check_says_whether_an_entry_moved_or_cannot_be_read(self):
        draft, text = self.to_list()
        base = ["check", "--control", self.control, "--id", "cited-0001"]
        self.assertEqual(self.cited(*base)[0], 0)
        self.HELPER_source_changes("board-item-17", "b5")
        code, said = self.cited(*base)
        self.assertEqual(code, 1, said)
        self.assertIn("board-item-17", said)
        (self.control / "sources" / "decisions-d-0042.json").unlink()
        self.assertEqual(self.cited(*base)[0], 2)
        self.assertEqual(self.cited("check", "--control", self.control, "--id", "cited-9999")[0], 2)


class TheOtherRehearsalsDuties(unittest.TestCase):
    def test_the_finance_rehearsal_approves_r01_with_the_duty_that_the_sheet_names(self):
        finance = (CONTRACT / "departments" / "finance" / "README.md").read_text(encoding="utf-8")
        self.assertEqual(readable.approving_duties(finance, fr.ROUTE), [fr.Rehearsal.route_duty])
        # The two-duty and the invented-route cases of that rehearsal (R01 with a second duty, and T1) say in their own words that they are inventions;
        # a duty that no sheet names for the route is exactly what they test, and they claim no sheet for it.
        self.assertEqual(readable.approving_duties(finance, fr.LETTER_ROUTE), ["finance-owner"])


class BothTheRoutesAndTheDrafts(CaseAgrees, Cited):
    """PM06 relies on `hold` and on `sources`. A closure draft that cites its hold record cites a source that the route names as well: one Source line stands for both."""
    agree_cited = ("hold", "board-item-17")
    route, capability, target = "PM06", "closures.write", "closure-0009"

    def test_the_sheet_lists_hold_and_the_cited_list_for_this_route(self):
        self.assertEqual(self.sheet_route()[0], ["hold", "sources"])
        self.assertEqual(self.duties, ["pm-owner"])

    def test_one_matching_line_satisfies_both_and_the_item_goes_through(self):
        draft, task, review = self.to_review(cited=("hold", "board-item-17"))
        self.assertTrue(review["content"].splitlines()[0].endswith("PASS"), review["content"])
        self.assertEqual(len(re.findall(r"^Source hold: revision h1$", review["content"], re.M)), 1)
        form = self.approve_all(draft, review)
        record = json.loads((self.control / "approvals" / "ap-0001.json").read_text())
        self.assertEqual(sorted(record["baselines"]), ["hold", "sources"])  # the cited list stays a source of its own
        self.assertNotEqual(record["baselines"]["hold"], record["baselines"]["sources"])
        self.assertEqual(self.act(self.request(form))["status"], "applied")

    def test_the_two_references_must_give_the_same_revision(self):
        draft, task, review = self.to_review(cited=("hold", "board-item-17"))
        wrong = re.sub(r"^Source hold: revision h1$", "Source hold: revision h0", review["content"], flags=re.M)
        record = json.loads(review["path"].read_text())
        record["content"], record["sha256"] = wrong, hashlib.sha256(wrong.encode()).hexdigest()
        write_json(self.tmp / "r.json", record)
        code, form = self._prepare("ap-0001", draft, {**review, "path": self.tmp / "r.json"}, "cited-0001", None, (), ())
        self.assertEqual(code, 1, form)
        self.assertIn("source hold: the review recorded revision h0, now it is h1", form)

    def test_a_moved_hold_stops_the_act_by_the_route_and_by_the_list(self):
        draft, task, review = self.to_review(cited=("hold", "board-item-17"))
        form = self.approve_all(draft, review, list_id="cited-0001")
        self.HELPER_source_changes("hold", "h2")
        self.refused(self.act(self.request(form)), "source_changed")


class TheReviewer(Cited):
    def test_a_source_cited_in_the_text_and_missing_from_the_line_and_the_list_fails_the_review(self):
        draft = self.planner_drafts(cited=("board-item-17", "decisions-d-0042"), prose=("board-item-17", "decisions-d-0042", "exposure-q4"))
        code, text = self.make(draft, exhibits=())
        self.assertEqual(code, 0, text)
        review = self.reviewer_checks(self.HELPER_carrier_task(draft, text))
        self.assertIn(" FAIL\n", review["content"].splitlines()[0] + "\n")
        self.assertIn("cited but not listed: exposure-q4", review["content"])
        code, form = self._prepare("ap-0001", draft, review, "cited-0001", None, (), ())
        self.assertEqual(code, 1, form)
        self.assertNotIn("RECORD (save as", form)

    def test_a_listed_source_that_the_text_does_not_cite_fails_the_review(self):
        draft = self.planner_drafts(prose=("board-item-17", "decisions-d-0042"))
        code, text = self.make(draft)
        self.assertEqual(code, 0, text)
        review = self.reviewer_checks(self.HELPER_carrier_task(draft, text))
        self.assertIn("listed but not cited: exposure-q4", review["content"])
        self.assertEqual(self._prepare("ap-0001", draft, review, "cited-0001", None, (), ())[0], 1)

    def test_an_exhibit_that_is_missing_or_for_another_draft_is_cannot_verify(self):
        draft, text = self.to_list()
        for exhibits in ([], [{**self.HELPER_carrier_exhibit("exposure-q4", draft), "draft": "0" * 64}]):
            review = self.reviewer_checks(self.HELPER_carrier_task(draft, text, exhibits=exhibits))
            self.assertTrue(review["content"].splitlines()[0].endswith("CANNOT VERIFY"), review["content"])
            code, form = self._prepare("ap-0001", draft, review, "cited-0001", None, (), ())
            self.assertEqual(code, 1, form)

    def test_each_kind_of_wrong_list_has_one_exact_result(self):
        """Incomplete or for something else: CANNOT VERIFY. A real contradiction between the draft and the list: FAIL. The same words as the departments README."""
        draft, text = self.to_list()
        other = self.planner_drafts()
        right = self.reviewer_checks(self.HELPER_carrier_task(draft, text))["content"].splitlines()[0].split(" ", 2)[2]
        self.assertEqual(right, "PASS")
        for label, task in (("a missing list", self.HELPER_carrier_task(draft, "")),
                            ("another item", self.HELPER_carrier_task(draft, text.replace(f"item {ITEM}", "item ITEM-0002"))),
                            ("another draft fingerprint", self.HELPER_carrier_task(draft, text.replace(draft["fingerprint"], other["fingerprint"]))),
                            ("a wrong count", self.HELPER_carrier_task(draft, text.replace("entries 3", "entries 2")))):
            self.assertEqual(self.reviewer_checks(task)["content"].splitlines()[0].split(" ", 2)[2], "CANNOT VERIFY", label)
        for label, (cited, prose) in (("cited and not listed", (("board-item-17", "decisions-d-0042"), ("board-item-17", "decisions-d-0042", "exposure-q4"))),
                                      ("listed and not cited", (("board-item-17", "decisions-d-0042", "exposure-q4"), ("board-item-17", "decisions-d-0042")))):
            d = self.planner_drafts(cited=cited, prose=prose)
            code, t = self.make(d, own=("board-item-17", "decisions-d-0042"), exhibits=tuple(n for n in cited if n == "exposure-q4"), list_id="cited-" + ("a" if label.startswith("cited") else "b"))
            self.assertEqual(code, 0, t)
            self.assertEqual(self.reviewer_checks(self.HELPER_carrier_task(d, t))["content"].splitlines()[0].split(" ", 2)[2], "FAIL", label)

    def test_an_entry_that_differs_from_the_source_fails_the_review(self):
        draft, text = self.to_list()
        self.HELPER_source_changes("board-item-17", "b5")  # the source moved after the list was made
        review = self.reviewer_checks(self.HELPER_carrier_task(draft, text))
        self.assertIn(" FAIL\n", review["content"].splitlines()[0] + "\n")
        self.assertIn("board-item-17: the list says revision b4, the source says b5", review["content"])


class TheForm(Cited):
    def reviewed(self):
        draft, task, review = self.to_review()
        self.assertTrue(review["content"].splitlines()[0].endswith("PASS"), review["content"])
        return draft, review

    def rewrite(self, review, edit):
        """The review's text as a different reviewer might have saved it: another saved connector file, whole and with its own digest."""
        content = edit(review["content"])
        record = json.loads(review["path"].read_text())
        record["content"], record["sha256"] = content, hashlib.sha256(content.encode()).hexdigest()
        write_json(self.tmp / "review.json", record)
        return {**review, "path": self.tmp / "review.json"}

    def test_a_review_that_misses_doubles_or_adds_a_line_gives_no_record(self):
        draft, review = self.reviewed()
        lines = review["content"].splitlines()
        for label, edit in (
                ("an entry's line missing", lambda t: t.replace("Source decisions-d-0042: revision d2\n", "")),
                ("the list's line missing", lambda t: re.sub(r"^Source sources: revision .*\n", "", t, flags=re.M)),
                ("an entry's line twice", lambda t: t + "Source board-item-17: revision b4\n"),
                ("a source that the list does not hold", lambda t: t + "Source other-source: revision o1\n"),
                ("a wrong revision for the list", lambda t: re.sub(r"(Source sources: revision )\w+", r"\g<1>" + "0" * 64, t))):
            code, form = self._prepare("ap-0001", draft, self.rewrite(review, edit), "cited-0001", None, (), ())
            self.assertEqual(code, 1, f"{label}: {form}")
            self.assertNotIn("RECORD (save as", form, label)
        self.assertTrue(lines)

    def test_an_entry_that_moved_between_the_review_and_the_approval_gives_no_record(self):
        draft, review = self.reviewed()
        self.HELPER_source_changes("decisions-d-0042", "d3")
        code, form = self._prepare("ap-0001", draft, review, "cited-0001", None, (), ())
        self.assertEqual(code, 1, form)
        self.assertIn("decisions-d-0042: the review recorded revision d2, now it is d3", form)
        self.assertIn("source sources: the review recorded revision", form)  # the list's own revision has moved with it
        self.assertNotIn("RECORD (save as", form)

    def test_an_entry_that_cannot_be_read_gives_no_record(self):
        draft, review = self.reviewed()
        (self.control / "sources" / "exposure-q4.json").write_text("{damaged", encoding="utf-8")
        code, form = self._prepare("ap-0001", draft, review, "cited-0001", None, (), ())
        self.assertEqual(code, 2, form)
        self.assertNotIn("RECORD (save as", form)

    def test_a_list_made_for_another_draft_gives_no_record(self):
        draft, review = self.reviewed()
        other = self.planner_drafts()
        self.assertEqual(self.make(other, list_id="cited-0002")[0], 0)
        code, form = self._prepare("ap-0001", draft, review, "cited-0002", None, (), ())
        self.assertEqual(code, 1, form)
        self.assertIn("another draft", form)

    def test_a_list_that_does_not_hold_what_the_draft_cites_gives_no_record(self):
        """A list written by hand, with a right revision and the draft's fingerprint, but one entry short."""
        draft, _ = self.reviewed()
        revision = self.hand_list(draft, "cited-0003")
        review = self.save_review(draft, "PASS", ["Source board-item-17: revision b4", "Source decisions-d-0042: revision d2", f"Source sources: revision {revision}", "Does not block: none."])
        code, form = self._prepare("ap-0001", draft, review, "cited-0003", None, (), ())  # the review agrees with the list, which is one entry short
        self.assertEqual(code, 1, form)
        self.assertIn("cited and not listed: exposure-q4", form)

    def test_a_list_that_was_edited_after_it_was_made_is_damaged(self):
        draft, review = self.reviewed()
        path = self.control / "sources" / "cited-0001.json"
        doc = json.loads(path.read_text())
        doc["entries"][0]["origin"] = "somewhere/else.txt"
        write_json(path, doc)
        code, form = self._prepare("ap-0001", draft, review, "cited-0001", None, (), ())
        self.assertEqual(code, 2, form)
        self.assertNotIn("RECORD (save as", form)

    def test_an_entry_may_not_have_the_name_of_a_source_of_the_route(self):
        """The review's line `Source sources:` is the list's own, so an entry of that name would be two things under one name. (A source that the route names, `hold`, may be cited.)"""
        write_json(self.control / "sources" / "sources.json", {"revision": "s1"})
        draft = self.planner_drafts(cited=("board-item-17", "sources"))
        entries = [{"name": n, "origin": "documents/x.txt", "read": "own access", "revision": REGISTER.get(n, "s1"), "person_checks": None, "person_record": None} for n in ("board-item-17", "sources")]
        write_json(self.control / "sources" / "cited-0005.json", {"revision": CA.cited_revision(ITEM, draft["fingerprint"], entries, None, None), "item": ITEM, "draft": draft["id"],
                                                                  "draft_sha256": draft["fingerprint"], "count": 2, "entries": entries, "person_checks": None, "person_record": None})
        review = self.save_review(draft, "PASS", ["Source board-item-17: revision b4", "Source sources: revision s1", "Does not block: none."])
        code, form = self._prepare("ap-0001", draft, review, "cited-0005", None, (), ())
        self.assertEqual(code, 1, form)
        self.assertIn("has the list's own name (sources)", form)

    def test_the_list_is_named_where_the_route_has_one_and_nowhere_else(self):
        draft, review = self.reviewed()
        code, form = self._prepare("ap-0001", draft, review, None, None, (), ())
        self.assertEqual(code, 1, form)
        self.assertIn("names no cited list", form)
        done = run([fr.PREPARE, "--config", self.tmp / "actions.json", "--capability", "notes.write", "--target", TARGET, "--draft", draft["path"], "--review", review["path"],
                    "--approver", SPONSOR, "--id", "ap-0002", "--expiry", EXPIRY, "--state", self.state, "--cited-list", "cited-0001"])
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn("has no cited list", done.stdout)


class TheService(Cited):
    def test_an_entry_that_moved_between_the_approval_and_the_act_stops_the_act(self):
        draft, review, text = self.to_approval()
        self.HELPER_source_changes("board-item-17", "b5")
        answer = self.act(self.request(text))
        self.refused(answer, "source_changed")
        self.assertEqual(json.loads(CA.Chain(self.state).entries()[-1]["evidence"]), {"source": "sources", "moved": ["board-item-17"]})
        self.assertEqual(list((self.state / "claims").iterdir()), [])

    def test_an_entry_that_cannot_be_read_at_the_act_stops_the_act(self):
        draft, review, text = self.to_approval()
        (self.control / "sources" / "exposure-q4.json").unlink()
        self.refused(self.act(self.request(text)), "source_unreadable")

    def test_the_list_that_was_made_is_read_again_and_a_damaged_one_stops_the_act(self):
        draft, review, text = self.to_approval()
        path = self.control / "sources" / "cited-0001.json"
        doc = json.loads(path.read_text())
        doc["count"] = 2
        write_json(path, doc)
        self.refused(self.act(self.request(text)), "source_unreadable")

    def test_an_approval_that_names_a_list_of_another_draft_is_refused(self):
        draft, review, text = self.to_approval()
        other = self.planner_drafts()  # the same words, another saved draft: another fingerprint
        self.assertEqual(self.make(other, list_id="cited-0002")[0], 0)
        payload = self.rebind(text, "cited-0002")
        self.refused(self.act(self.request(text, payload=payload)), "approval_mismatch")

    def test_a_list_that_does_not_hold_what_the_approved_text_cites_is_refused(self):
        draft, review, text = self.to_approval()
        self.hand_list(draft, "cited-0003")  # the draft's fingerprint, one entry short
        payload = self.rebind(text, "cited-0003")
        self.refused(self.act(self.request(text, payload=payload)), "approval_mismatch")

    def resign(self, text, payload, keep_list=True):
        """The approvals made to fit another payload by a person's hand (their action hash worked out again), so that the payload's list is the only fault."""
        for printed in self.texts.values():
            record = self.printed_record(printed)
            record["action_hash"] = CA.action_hash(self.capability, self.target, CA.payload_digest(payload), self.route, record["limits_revision"], record["policy_epoch"], record["expiry"])
            if not keep_list:
                record.pop("cited_list")
            write_json(self.control / "approvals" / f"{record['id']}.json", record)

    def test_the_payload_must_carry_the_list_the_approval_names(self):
        draft, review, text = self.to_approval()
        payload = {k: v for k, v in self.printed_payload(text).items() if k != "cited_list"}
        self.resign(text, payload)  # the approval names cited-0001, the payload none
        self.refused(self.act(self.request(text, payload=payload)), "approval_mismatch")
        self.assertEqual(list((self.state / "claims").iterdir()), [])

    def test_the_payload_must_carry_the_list_the_approval_names_when_it_names_another(self):
        draft, review, text = self.to_approval()
        payload = {**self.printed_payload(text), "cited_list": "cited-0002"}
        self.resign(text, payload)
        self.refused(self.act(self.request(text, payload=payload)), "approval_mismatch")

    def test_an_approval_without_the_list_is_refused_where_the_route_has_one(self):
        draft, review, text = self.to_approval()
        payload = self.printed_payload(text)
        self.resign(text, payload, keep_list=False)
        self.refused(self.act(self.request(text)), "approval_mismatch")

    def notes_approval(self, **edits):
        """An approval for the route that has no cited list (it relies on one named record), made by the real form."""
        draft = self.planner_drafts()
        review = self.save_review(draft, "PASS", ["Source decisions-d-0042: revision d2", "Does not block: none."])
        done = run([fr.PREPARE, "--config", self.tmp / "actions.json", "--capability", "notes.write", "--target", TARGET, "--draft", draft["path"], "--review", review["path"],
                    "--approver", SPONSOR, "--id", "ap-0002", "--expiry", EXPIRY, "--state", self.state])
        self.assertEqual(done.returncode, 0, done.stdout)
        self.owner_saves("ap-0002", done.stdout, **edits)
        return {**self.request(done.stdout, aid="ap-0002", payload=self.printed_payload(done.stdout)), "capability": "notes.write"}

    def test_a_route_without_a_cited_list_still_works_as_before(self):
        answer = self.act(self.notes_approval())
        self.assertEqual((answer["status"], self.effects()), ("applied", 1), answer)

    def test_an_approval_with_the_list_is_refused_where_the_route_has_none(self):
        self.refused(self.act(self.notes_approval(cited_list="cited-0001")), "approval_mismatch")

    def test_the_baseline_of_the_list_is_the_one_the_review_recorded(self):
        draft, review, text = self.to_approval(baselines={"sources": "0" * 64})
        self.refused(self.act(self.request(text)), "source_changed")


class APersonsPartOfAnEntry(Cited):
    """The Project sheet marks `contract-clauses` with `a person checks: the contract value`. An entry of that name carries exactly that part."""
    WHAT = "the contract value"
    CITED = ("board-item-17", "decisions-d-0042", "contract-clauses")

    def to_person_review(self):
        draft, text = self.to_list(cited=self.CITED, person={"contract-clauses": self.WHAT})
        task = self.HELPER_carrier_task(draft, text)
        return draft, task, self.reviewer_checks(task)

    def test_the_sheet_marks_the_part_and_the_list_carries_exactly_that(self):
        self.assertEqual(readable.person_checks(sheet_text())["contract-clauses"], self.WHAT)
        draft, text = self.to_list(cited=self.CITED, person={"contract-clauses": self.WHAT})
        doc = json.loads((self.control / "sources" / "cited-0001.json").read_text())
        self.assertEqual({e["name"]: e["person_checks"] for e in doc["entries"]}, {"board-item-17": None, "decisions-d-0042": None, "contract-clauses": self.WHAT})
        self.assertEqual({e["name"]: e["person_record"] for e in doc["entries"]}, {"board-item-17": None, "decisions-d-0042": None, "contract-clauses": "contract"})  # the record that the sheet names

    def test_the_carrier_cannot_leave_the_part_out_reword_it_or_add_one(self):
        draft = self.planner_drafts(cited=self.CITED)
        for label, person, said in (("left out", None, "contract-clauses"), ("reworded", {"contract-clauses": "the contract date"}, "contract-clauses"),
                                    ("added", {"contract-clauses": self.WHAT, "board-item-17": "everything"}, "board-item-17")):
            code, text = self.make(draft, own=("board-item-17", "decisions-d-0042"), exhibits=("contract-clauses",), person=person)
            self.assertEqual(code, 1, f"{label}: {text}")
            self.assertIn(said, text, label)
            self.assertIn("person", text, label)
            self.assertFalse((self.control / "sources" / "cited-0001.json").exists(), label)

    def test_the_review_holds_the_line_and_the_approver_names_the_part_for_the_entry(self):
        draft, task, review = self.to_person_review()
        self.assertIn(f"Person checks: contract-clauses: {self.WHAT}\n", review["content"])
        code, form = self._prepare("ap-0001", draft, review, "cited-0001", None, (), ())
        self.assertEqual(code, 1, form)  # the approver has not named the part as checked
        self.assertIn("has not named contract-clauses as checked by a person", form)
        form = self.approve_all(draft, review, person_checked=("contract-clauses=k1",))  # each approver names the part for themselves
        self.assertIn(f"contract-clauses: {self.WHAT} (revision k1)", form)
        record = json.loads((self.control / "approvals" / "ap-0002.json").read_text())
        self.assertEqual(record["person_checked"], {"contract-clauses": "k1"})
        self.assertEqual(self.act(self.request(form))["status"], "applied")

    def test_a_missing_or_reworded_line_voids_the_review(self):
        draft, task, review = self.to_person_review()
        for edit in (lambda t: t.replace(f"Person checks: contract-clauses: {self.WHAT}\n", ""), lambda t: t.replace(self.WHAT, "something else"),
                     lambda t: t + f"Person checks: contract-clauses: {self.WHAT}\n"):
            content = edit(review["content"])
            record = json.loads(review["path"].read_text())
            record["content"], record["sha256"] = content, hashlib.sha256(content.encode()).hexdigest()
            write_json(self.tmp / "r.json", record)
            code, form = self._prepare("ap-0001", draft, {**review, "path": self.tmp / "r.json"}, "cited-0001", None, ("contract-clauses=k1",), ())
            self.assertEqual(code, 1, form)

    def test_a_confirmation_of_the_wrong_revision_or_a_missing_one_at_the_act_is_refused(self):
        draft, task, review = self.to_person_review()
        code, form = self._prepare("ap-0001", draft, review, "cited-0001", None, ("contract-clauses=k0",), ())
        self.assertEqual(code, 1, form)
        form = self.approve_all(draft, review, person_checked=("contract-clauses=k1",))
        self.owner_saves("ap-0001", form, person_checked={})
        self.refused(self.act(self.request(form)), "approval_mismatch")
        self.owner_saves("ap-0001", form, person_checked={"contract-clauses": "k0"})
        self.refused(self.act(self.request(form)), "source_changed")


class TheWholeListsPartIsTheLists(Cited):
    """Where the sheet marks the whole list, the list says so, and the form and the service demand it though the route's configuration forgot it."""
    WHOLE = "any source that the draft does not cite"

    def test_the_form_and_the_service_demand_the_lists_own_part(self):
        draft = self.planner_drafts()
        revision = self.hand_list(draft, "cited-0006", names=("board-item-17", "decisions-d-0042"), whole=self.WHOLE)
        self.assertEqual(self.read_list_part("cited-0006"), self.WHOLE)
        draft = self.planner_drafts(cited=("board-item-17", "decisions-d-0042"))
        revision = self.hand_list(draft, "cited-0007", whole=self.WHOLE)
        review = self.save_review(draft, "PASS", ["Source board-item-17: revision b4", "Source decisions-d-0042: revision d2", f"Source sources: revision {revision}",
                                                  f"Person checks: sources: {self.WHOLE}", "Does not block: none."])
        code, form = self._prepare("ap-0001", draft, review, "cited-0007", None, (), ())  # the route's configuration names no person's part
        self.assertEqual(code, 1, form)
        self.assertIn("has not named sources as checked by a person", form)
        thin = self.save_review(draft, "PASS", ["Source board-item-17: revision b4", "Source decisions-d-0042: revision d2", f"Source sources: revision {revision}", "Does not block: none."])
        code, form = self._prepare("ap-0002", draft, thin, "cited-0007", None, (f"sources={revision}",), ())
        self.assertEqual(code, 1, form)  # the review lacks the line that the list's part needs
        form = self.approve_all(draft, review, "cited-0007", (f"sources={revision}",))
        record = json.loads((self.control / "approvals" / "ap-0001.json").read_text())
        self.assertEqual(record["person_checked"], {"sources": revision})
        self.owner_saves("ap-0001", form, person_checked={})  # a hand-edit that drops the confirmation
        self.refused(self.act(self.request(form)), "approval_mismatch")

    def read_list_part(self, list_id):
        return json.loads((self.control / "sources" / f"{list_id}.json").read_text())["person_checks"]


class APersonsPartOfTheWholeList(Cited):
    """A sheet may name a part of the cited sources itself that only a person checks (for example any source that the draft does not cite): where no record is named
    for what the person looks at, it is checked against the list's own revision."""
    list_part = "any source that the draft does not cite"

    def setUp(self):
        super().setUp()
        self.service_config(person_checks={"sources": self.list_part})

    def test_the_approver_confirms_it_at_the_lists_revision_and_a_moved_entry_voids_it(self):
        draft, task, review = self.to_review()
        self.assertIn(f"Person checks: sources: {self.list_part}\n", review["content"])
        revision = json.loads((self.control / "sources" / "cited-0001.json").read_text())["revision"]
        self.assertEqual(self._prepare("ap-0001", draft, review, "cited-0001", None, (), ())[0], 1)
        form = self.approve_all(draft, review, "cited-0001", (f"sources={revision}",))
        record = json.loads((self.control / "approvals" / "ap-0001.json").read_text())
        self.assertEqual(record["person_checked"], {"sources": revision})
        self.HELPER_source_changes("board-item-17", "b5")
        self.refused(self.act(self.request(form)), "source_changed")


class TheConfiguration(Cited):
    def start(self):
        return run([fr.ACTIONS, "role", "--config", self.tmp / "actions.json", "--state", self.state, "--as", "poster"], input="{}")

    def test_a_cited_source_must_be_one_of_the_routes_sources_on_a_draft_bound_route(self):
        self.assertEqual(self.start().returncode, 0)
        for route in ({"cited": "stop"}, {"cited": 3}, {"draft": False}):
            self.service_config(**route)
            self.assertEqual(self.start().returncode, 2, route)


class TwoDuties(Cited):
    """PM01 has two approving duties. Each approval names its own list, and the service acts only when they are the same list."""

    def test_approvals_that_name_different_lists_are_not_one_action(self):
        draft, task, review = self.to_review()
        first = self.approve_all(draft, review)
        second = json.loads((self.control / "approvals" / "ap-0002.json").read_text())
        write_json(self.control / "approvals" / "ap-0002.json", {**second, "cited_list": "cited-0002"})
        self.refused(self.act(self.request(first)), "approval_mismatch")
        write_json(self.control / "approvals" / "ap-0002.json", second)  # the same list in both: one action
        self.assertEqual(self.act(self.request(first))["status"], "applied")


if __name__ == "__main__":
    unittest.main()
