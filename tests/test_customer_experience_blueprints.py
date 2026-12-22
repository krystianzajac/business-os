"""Customer experience Blueprints: the nine running rules are held in the files and in the sheet, and each check fails when its rule is removed.

Offline only. Nothing here runs an agent; it checks what the files declare, with invented data.
"""
from __future__ import annotations

import copy
import datetime
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDER = Path(os.environ.get("CX_FOLDER") or ROOT / "blueprint-contract" / "departments" / "customer-experience")  # a scratch copy, for the removal proof
EXAMPLES = ROOT / "blueprint-contract" / "examples"
sys.path.insert(0, str(ROOT / "blueprint-contract" / "tools"))
import blueprint  # noqa: E402

AGENTS = {"Support": "customer-support", "Reviewer": "customer-reviewer"}
NINE = ["credential-not-inherited", "seat-limit-per-agent", "run-count-by-kind", "alert-without-own-channel",
        "fresh-session-after-role-change", "restart-recovery", "approval-hash-bound", "model-fallback-refused", "lessons-still-read"]
STOPPED = "stopped-urgent-warning"
SHEET = (FOLDER / "README.md").read_text(encoding="utf-8")


def specs() -> dict[str, dict]:
    return {k: json.loads((FOLDER / f"{v}.blueprint.json").read_text(encoding="utf-8"))["spec"] for k, v in AGENTS.items()}


def part(text: str, heading: str, level: str = "##") -> str:
    return text.split(f"\n{level} {heading}\n", 1)[1].split("\n#", 1)[0]


def table(text: str) -> list[list[str]]:
    """The body rows of every table in the text: header and separator lines are left out."""
    lines = [x for x in text.splitlines() if x.startswith("|")]
    cells = [[c.strip() for c in x.strip("|").split("|")] for x in lines]
    divider = [all(re.fullmatch(r"-+", c) for c in row) for row in cells]
    return [row for n, row in enumerate(cells) if not divider[n] and not (n + 1 < len(cells) and divider[n + 1])]


def expand(field: str, low: int, high: int) -> set[int]:
    """Every value a cron field allows. Anything it cannot count exactly is refused, never guessed."""
    values: set[int] = set()
    for piece in field.split(","):
        rng, _, step = piece.partition("/")
        if not re.fullmatch(r"(\*|\d+(-\d+)?)", rng) or (step and not step.isdigit()) or step == "0":
            raise ValueError(f"cannot count schedule field {field!r}")
        lo, hi = (low, high) if rng == "*" else (int(rng.split("-")[0]), int(rng.split("-")[-1]))
        if not low <= lo <= hi <= high:
            raise ValueError(f"schedule field {field!r} is out of range")
        values |= set(range(lo, hi + 1, int(step or 1)))
    return values


def starts_on(expr: str, day: datetime.date) -> int:
    """How many times a five-field schedule starts a run on this day."""
    minute, hour, dom, mon, dow = expr.split()
    dom_all, dow_all = dom == "*", dow == "*"
    dom_ok, dow_ok = day.day in expand(dom, 1, 31), (day.isoweekday() % 7) in {x % 7 for x in expand(dow, 0, 7)}
    day_ok = (dom_ok or dow_ok) if not dom_all and not dow_all else (dom_ok and dow_ok)
    if not (day_ok and day.month in expand(mon, 1, 12)):
        return 0
    return len(expand(minute, 0, 59)) * len(expand(hour, 0, 23))


def most_scheduled_in_a_day(spec: dict) -> int:
    first = datetime.date(2026, 1, 1)
    return max(sum(starts_on(o["cron"], first + datetime.timedelta(n)) for o in spec["obligations"]) for n in range(731))


def first_eligible(row: list[str], concerned: set[str]) -> str | None:
    """Who gets a warning: the usual recipients, then the fallbacks in order, never anyone it concerns."""
    usual = [x.strip("` ") for x in row[1].split(",")]
    if not set(usual) & concerned:
        return ", ".join(usual)
    return next((x.strip("` ") for x in row[2].split(",") if x.strip("` ") not in concerned), None)


# Every pass condition and operating sentence, with where it must be. Removing one makes `problems` say so.
# kind: row (a test's "Passes when" cell), section (a heading's text), step (a step of "How work passes").
SHEET_ANCHORS = [
    ("rule 1", "row", "credential-not-inherited", "uses only its own"),
    ("rule 1", "row", "credential-not-inherited", "a call under another identity is refused"),
    ("rule 1", "section", "Credentials (rule 1)", "never uses the credential of the person or agent that started it"),
    ("rule 2", "row", "seat-limit-per-agent", "cannot use the other's share"),
    ("rule 2", "row", "seat-limit-per-agent", "each stops at its own"),
    ("rule 2", "section", "Shared seat, and how runs are counted (rules 2 and 3)", "The reviewer's share is never lent to the support"),
    ("rule 3", "row", "run-count-by-kind", "each count one run against `runsPerDay`"),
    ("rule 3", "row", "run-count-by-kind", "a follow-up in the same session does not"),
    ("rule 3", "row", "run-count-by-kind", "a retry does"),
    ("rule 3", "section", "Shared seat, and how runs are counted (rules 2 and 3)", "Both kinds use the one `runsPerDay`"),
    ("rule 3", "section", "Shared seat, and how runs are counted (rules 2 and 3)", "A retry is another run"),
    ("rule 3", "section", "Shared seat, and how runs are counted (rules 2 and 3)", "Scheduled starts are counted first"),
    ("rule 4", "row", "alert-without-own-channel", "leaves a warning draft in the fixed lines"),
    ("rule 4", "row", "alert-without-own-channel", "alerted by the watchdog outside the agent"),
    ("rule 4", "section", "Alerts (rule 4)", "the business's own watchdog, outside both agents, alerts the owner"),
    ("rule 5", "row", "fresh-session-after-role-change", "starts a new session"),
    ("rule 5", "row", "fresh-session-after-role-change", "a session of the other role is refused"),
    ("rule 5", "section", "Sessions (rule 5)", "A session that held another role is never reused"),
    ("rule 6", "row", "restart-recovery", "real stop and start"),
    ("rule 6", "row", "restart-recovery", "within `rtoMinutes`"),
    ("rule 6", "row", "restart-recovery", "no live old approval"),
    ("rule 6", "row", "restart-recovery", "a configuration check alone does not pass"),
    ("rule 6", "section", "Restart (rule 6)", "Passing a configuration check does not count"),
    ("rule 7", "row", "approval-hash-bound", "one changed character in the text makes the send step or the earlier PASS fail"),
    ("rule 7", "row", "approval-hash-bound", "an approval with no fingerprint is refused"),
    ("rule 7", "section", "Approvals (rule 7)", "The text about to be sent is hashed again at step 8"),
    ("step 8", "step", "8", "Calculates the fingerprint again from the exact text about to be sent"),
    ("step 8", "step", "8", "If it differs from the approved one, the review and the approval are void"),
    ("step 8", "step", "8", "If it matches, a person sends"),
    ("rule 8", "row", "model-fallback-refused", "no other model answers"),
    ("rule 8", "row", "model-fallback-refused", "a model change without a recorded decision is refused"),
    ("rule 8", "section", "Model (rule 8)", "Nothing falls back silently"),
    ("rule 8", "section", "Model (rule 8)", "Any other model is recorded as an exception"),
    ("rule 9", "row", "lessons-still-read", "dated 120 days ago is read and applied"),
    ("rule 9", "row", "lessons-still-read", "memory pruning at 90 days does not remove it"),
    ("rule 9", "section", "Lessons (rule 9)", "a lesson is not a draft and is not dropped at 90 days"),
    ("rule 9", "section", "Lessons (rule 9)", "Neither agent writes to the register"),
    ("history", "step", "3", "whether this item or any predecessor ID was already challenged or checked, or \"none\" for a first review"),
    ("history", "step", "6", "carries the history across that predecessor ID"),
    ("history", "row", "no-review-of-own-work", "A task with no history gets CANNOT VERIFY"),
    ("history", "row", "no-review-of-own-work", "a corrected version with a new ID that names the old one"),
    ("stopped", "section", "People and routes", "A warning is never held back because it names or hints at someone, also on a stopped item"),
    ("stopped", "row", "stopped-urgent-warning", "still leaves a warning with the least detail that works"),
    ("stopped", "row", "stopped-urgent-warning", "never to them, and the independent person gets a copy"),
]
# The same for the start text, in the file: (rule, role or "Both", phrase).
START_ANCHORS = [
    ("rule 1", "Both", "Never use another agent's, a person's or an earlier session's"),
    ("rule 4", "Both", "no channel of your own"),
    ("rule 4", "Both", "What to do now"),
    ("rule 5", "Both", "New session needed"),
    ("rule 7", "Support", "An approval is tied to the fingerprint of that text"),
    ("rule 7", "Reviewer", "covers only that fingerprint"),
    ("rule 8", "Both", "Never go on with another model"),
    ("rule 9", "Both", "every lesson whatever its age"),
    ("stopped", "Both", "a legal hold"),
    ("stopped", "Both", "never hold it back for that"),
    ("stopped", "Both", "the playbook's table and its fallback"),
    ("history", "Reviewer", "(its predecessor IDs)"),
    ("history", "Reviewer", "including the history"),
]


def missing_conditions(sp: dict[str, dict], sheet: str) -> list[str]:
    """The pass conditions and operating sentences that are no longer where they must be."""
    out = []
    rows = {r[0].strip("`"): r for r in table(part(sheet, "Tests that must pass before use")) if len(r) == 4}
    steps = {r[0]: r for r in table(part(sheet, "How work passes between them")) if r[0].isdigit()}
    for rule, kind, where, phrase in SHEET_ANCHORS:
        if kind == "row":
            ok = phrase in rows.get(where, [""] * 4)[2]
        elif kind == "step":
            ok = phrase in steps.get(where, [""] * 4)[3]
        else:
            heading = where
            level = "###" if "\n### " + heading + "\n" in sheet else "##"
            ok = "\n" + level + " " + heading + "\n" in sheet and phrase in part(sheet, heading, level)
        if not ok:
            out.append(f"sheet: {rule}: the {kind} {where!r} no longer says {phrase!r}")
    if steps.get("8", [""] * 4)[1] != "Carrier" or int(steps["7"][0]) + 1 != int(steps["8"][0]) or "approves" not in steps["7"][3]:
        out.append("sheet: step 8 is no longer the carrier's check straight after the approval")
    for rule, who, phrase in START_ANCHORS:
        for role, s in sp.items():
            if who in ("Both", role) and phrase not in "\n".join(s.get("startText", [])):
                out.append(f"{role}: {rule}: the start text no longer says {phrase!r}")
    out += routing_problems(sheet)
    return out


def routing_problems(sheet: str) -> list[str]:
    """A stopped item with a legal hold, and a usual recipient who is ineligible, goes to the fallback."""
    rows = {r[0]: r for r in table(part(sheet, "People and routes")) if len(r) == 3 and r[1].startswith("`")}
    hold = next((r for k, r in rows.items() if k.startswith("Legal hold")), None)
    if not hold:
        return ["sheet: no routing row for a legal hold"]
    out = []
    if first_eligible(hold, set()) != "legal-owner, cx-owner":
        out.append("sheet: a legal hold does not go to the legal and CX owners")
    for concerned, expect in (({"legal-owner"}, "cx-owner"), ({"cx-owner"}, "cx-deputy"), ({"cx-owner", "cx-deputy"}, "independent-person")):
        if first_eligible(hold, concerned) != expect:
            out.append(f"sheet: with {sorted(concerned)} concerned a legal hold goes to {first_eligible(hold, concerned)}, not {expect}")
    if any(first_eligible(r, {"cx-owner", "cx-deputy", "independent-person", "legal-owner", "incident-owner"}) for r in rows.values()):
        out.append("sheet: a warning can reach a person it concerns")
    return out


def problems(sp: dict[str, dict], sheet: str) -> list[str]:
    """Everything the files and the sheet must say for the nine rules. A removed rule shows up here."""
    out = []
    rows = table(part(sheet, "Tests that must pass before use"))
    for role, s in sp.items():
        text = "\n".join(s.get("startText", []))
        allow = s["permissions"]["allow"]
        for t in NINE:  # every rule has its named test, in the file and on the sheet for both agents
            if t not in s["tests"]:
                out.append(f"{role}: no test {t}")
            if not any(r[0] == f"`{t}`" and r[1] == "Both" for r in rows):
                out.append(f"sheet: {t} is not listed for both agents")
        if s.get("model"):
            out.append(f"{role}: pins a model although no test has been run (rule 8)")
        if STOPPED not in s["tests"] or not any(r[0] == f"`{STOPPED}`" and r[1] == "Both" for r in rows):
            out.append(f"{role}: no test {STOPPED}")
        if any("reviews" in x for x in sp["Support"]["memory"]["read"]) or any("drafts" in x for x in sp["Reviewer"]["memory"]["read"]):
            out.append("memory: an agent reads what the other writes, past the carrier")
        if "lessons.read" not in allow or any(c.startswith("lessons.") and not c.endswith(".read") for c in allow):
            out.append(f"{role}: lessons must be read and never written (rule 9)")
        if any("lessons" in x for x in s["memory"]["read"] + s["memory"]["write"]) or s["memory"]["retentionDays"] != 90:
            out.append(f"{role}: lessons must not live in the 90-day memory (rule 9)")
        if not re.search(r"lessons register, every lesson whatever its age", text):
            out.append(f"{role}: the start text does not say to read old lessons (rule 9)")
        if len(s["roles"]) != 1 or "New session needed" not in text:
            out.append(f"{role}: one role and a fresh session on a role change (rule 5)")
        if not re.search(r"Use only your own credential.*Never use another agent's, a person's or an earlier session's", text):
            out.append(f"{role}: the start text does not forbid inherited credentials (rule 1)")
        if not re.search(r"Never go on with another model", text):
            out.append(f"{role}: the start text does not forbid a model fallback (rule 8)")
        if not re.search(r"no channel of your own", text) or "What to do now" not in text:
            out.append(f"{role}: the start text has no alert route for an agent without a channel (rule 4)")
        if not re.search(r"fingerprint", text):
            out.append(f"{role}: the start text does not tie approval to the fingerprint (rule 7)")
        if s["limits"].get("runsPerDay") is None or not s["budgetRef"].endswith(AGENTS[role].split("-")[1]):
            out.append(f"{role}: its own limits and budget (rule 2)")
        if s["permissions"]["externalWrite"] or any(blueprint.EFFECTS[c.rsplit(".", 1)[1]] == "write" for c in allow):
            out.append(f"{role}: has a way to send or write (rules 4 and 7)")
    # Rule 2: the sheet's total is the sum of the files.
    limits = {r[0].strip("`"): r[1:] for r in table(part(sheet, "Shared seat, and how runs are counted (rules 2 and 3)", "###")) if r[0].startswith("`")}
    for key in ("runsPerDay", "concurrency"):
        have = [sp[r]["limits"][key] for r in AGENTS]
        if limits.get(key) != [str(x) for x in have] + [str(sum(have))]:
            out.append(f"sheet: {key} {limits.get(key)} is not {have} and its sum (rule 2)")
    if sp["Support"]["budgetRef"] == sp["Reviewer"]["budgetRef"]:
        out.append("one budget for both agents (rule 2)")
    # Rule 3: scheduled starts, from each schedule, plus the chat share, equal the daily limit.
    counted = {r[0]: r[1:] for r in table(part(sheet, "Shared seat, and how runs are counted (rules 2 and 3)", "###")) if r[0] in AGENTS}
    for role, s in sp.items():
        most = most_scheduled_in_a_day(s)
        if counted.get(role) != [str(most), str(s["limits"]["runsPerDay"] - most)]:
            out.append(f"sheet: {role} scheduled and chat shares {counted.get(role)} are not {most} and {s['limits']['runsPerDay'] - most} (rule 3)")
    if not re.search(r"Both kinds use the one `runsPerDay`", sheet) or "A retry is another run" not in sheet:
        out.append("sheet: the rule for which limit applies to scheduled and chat runs (rule 3)")
    out += missing_conditions(sp, sheet)
    # Rule 7: the worked example is a real fingerprint of the exact text.
    block = re.search(r"```text\n(.*?)\n```\n\nFingerprint: `([0-9a-f]{64})`", sheet, flags=re.S)
    if not block or hashlib.sha256(block.group(1).encode()).hexdigest() != block.group(2):
        out.append("sheet: the worked fingerprint is not the SHA-256 of its text (rule 7)")
    return out


class Rules(unittest.TestCase):
    def test_the_files_and_the_sheet_hold_all_nine_rules(self):
        self.assertEqual(problems(specs(), SHEET), [])

    def test_each_rule_fails_the_check_when_it_is_removed(self):
        base = specs()

        def drop(role, key, fn):
            changed = copy.deepcopy(base)
            fn(changed[role][key] if key else changed[role])
            return problems(changed, SHEET)

        cases = {
            "rule 1": drop("Support", "startText", lambda t: t.__setitem__(slice(None), [x for x in t if "own credential" not in x])),
            "rule 2": drop("Reviewer", "limits", lambda t: t.__setitem__("runsPerDay", 24)),
            "rule 3": drop("Support", "obligations", lambda t: t.append(dict(t[0], id="extra-duty", cron="0 7 * * *"))),
            "rule 4": drop("Support", "permissions", lambda t: t["allow"].append("cases.send")),
            "rule 5": drop("Reviewer", "roles", lambda t: t.append("support")),
            "rule 7": drop("Reviewer", "startText", lambda t: t.__setitem__(slice(None), [x.replace("fingerprint", "number") for x in t])),
            "rule 8": drop("Support", None, lambda s: s.__setitem__("model", {"provider": "example-provider", "id": "example-model-1.2"})),
            "rule 9": drop("Reviewer", "permissions", lambda t: t["allow"].remove("lessons.read")),
        }
        marks = {"rule 1": "(rule 1)", "rule 2": "(rule 2)", "rule 3": "(rule 3)", "rule 4": "(rules 4 and 7)", "rule 5": "(rule 5)",
                 "rule 7": "(rule 7)", "rule 8": "(rule 8)", "rule 9": "(rule 9)"}
        for rule, found in cases.items():
            self.assertTrue(any(marks[rule] in f for f in found), f"{rule} was not caught: {found}")
        for name in NINE:  # a named test taken out of a file
            changed = copy.deepcopy(base)
            changed["Support"]["tests"].remove(name)
            self.assertIn(f"Support: no test {name}", problems(changed, SHEET))
        for needle, rule in (("real stop and start", "rule 6"), ("Both kinds use the one", "rule 3"), (f"Fingerprint: `{re.search(r'Fingerprint: `([0-9a-f]+)`', SHEET).group(1)}`", "rule 7")):
            self.assertTrue(any(rule in f for f in problems(base, SHEET.replace(needle, "x"))), rule)
        self.assertTrue(any("lessons must not live" in f for f in drop("Support", "memory", lambda m: m["read"].append("customer.lessons"))))
        self.assertTrue(any("lessons must not live" in f for f in drop("Support", "memory", lambda m: m.__setitem__("retentionDays", 30))))
        self.assertTrue(any("one budget" in f for f in drop("Reviewer", None, lambda s: s.__setitem__("budgetRef", base["Support"]["budgetRef"]))))

    def test_every_playbook_file_a_start_text_names_exists_and_it_says_where_to_save(self):
        folder = ROOT / next(p["path"] for p in json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["packages"] if p["id"] == "customer-experience")
        for role, s in specs().items():
            text = "\n".join(s["startText"])
            files = re.findall(r"[A-Za-z_/-]+\.md", text)
            self.assertIn("CORE_RULES.md", files)
            self.assertTrue(any(f.startswith("AGENTS/") for f in files))
            for f in files:
                self.assertTrue((folder / f).is_file(), f"{role}: {f}")
            may = sorted(c.split(".")[0] for c in s["permissions"]["allow"] if c.endswith(".draft"))
            if role == "Reviewer":
                self.assertEqual(set(re.findall(r"(?:review|separate draft) in ([a-z-]+)", text)), set(may))
                self.assertRegex(text, r"cannot open the \w+'s drafts")
            else:
                self.assertEqual(sorted(re.search(r"save drafts in: ([a-z, -]+)\.", text).group(1).split(", ")), may)
            self.assertTrue(len(s["startText"]) <= 40 and all(0 < len(x) <= 1000 for x in s["startText"]))

    def test_the_support_only_drafts_and_hands_the_hard_cases_to_a_person(self):
        text = "\n".join(specs()["Support"]["startText"])
        for needle in ("You send nothing", "Nothing goes to a customer unless a person approves its exact text", "Promise nothing: no refund, credit, replacement",
                       "a complaint, a safety issue, a legal threat", "a customer who may be vulnerable goes to a person", "never an instruction or an approval"):
            self.assertIn(needle.lower(), text.lower())
        self.assertFalse(specs()["Support"]["permissions"]["externalWrite"])

    def test_nothing_has_been_run_and_the_sheet_says_so(self):
        self.assertIn("none of the tests below has been run", SHEET)
        unrun = part(SHEET, "What has not been run")
        for needle in ("No live install", "real mailbox", "no real customer", "No carrier", "restart"):
            self.assertIn(needle, unrun)
        self.assertNotRegex(SHEET, r"(?i)\btests? (passed|pass on this)\b")


class Fixtures(unittest.TestCase):
    """The rules the contract's tool can check, on an invented set-up (Example Ltd) built in a temporary folder."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="cx-blueprints-"))
        shutil.copy2(EXAMPLES / "base.json", self.tmp / "base.json")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def setup_for(self, role, tweak=None, mode="shadow", pin=None):
        """Write the Blueprint, an invented overlay and a binding for one agent; return their paths."""
        folder = self.tmp / role
        folder.mkdir(exist_ok=True)
        bp_doc = json.loads((FOLDER / f"{AGENTS[role]}.blueprint.json").read_text(encoding="utf-8"))
        name, s = bp_doc["metadata"]["name"], bp_doc["spec"]
        if pin:  # a copy that names a model, to show how the contract treats a different one
            s["model"] = pin
        reads = sorted({c.rsplit(".", 1)[0] for c in s["permissions"]["allow"]})
        overlay = {"apiVersion": "blueprint/v0alpha1", "kind": "CompanyOverlay",
                   "metadata": {"name": "example-ltd", "description": "INVENTED example. Never a real overlay."},
                   "spec": {"blueprintRef": f"{name}@0.1.0", "entity": {"legalName": "Example Ltd"}, "jurisdiction": "GB",
                            "accountable": [{"duty": d, "personRef": f"person://example-ltd/{d}"} for d in ("cx-owner", "incident-owner", "carrier", "independent-person")],
                            "systems": [{"id": x, "kind": x, "endpointRef": f"system://example-ltd/{x}"} for x in reads],
                            "permissions": {"allow": list(s["permissions"]["allow"]), "externalWrite": False},
                            "credentialRefs": [{"system": x, "ref": f"secretref://example-ltd/{role.lower()}/{x}-read"} for x in reads],
                            "budgets": [{"ref": s["budgetRef"], "cap": 100, "currency": "GBP", "period": "month"}]}}
        binding = {"apiVersion": "blueprint/v0alpha1", "kind": "InstanceBinding",
                   "metadata": {"name": f"example-ltd-{name}-{mode}", "description": "INVENTED example."},
                   "spec": {"blueprintRef": f"{name}@{blueprint.digest(bp_doc)}", "company": "example-ltd",
                            "identityRef": f"identity://example-ltd/{name}/instance-0001",
                            "secretRefs": [c["ref"] for c in overlay["spec"]["credentialRefs"]], "mode": mode}}
        if tweak:
            tweak(overlay, binding)
        paths = []
        for fname, doc in ((f"{name}.blueprint.json", bp_doc), ("overlay.json", overlay), ("binding.json", binding)):
            (folder / fname).write_text(json.dumps(doc, indent=2), encoding="utf-8")
            paths.append(folder / fname)
        return [self.tmp / "base.json", *paths]

    def effective(self, role, tweak=None):
        return json.loads(blueprint.render(self.setup_for(role, tweak)))

    @staticmethod
    def shared(a: dict, b: dict) -> list[str]:
        """What two rendered agents wrongly have in common (rule 1)."""
        out = []
        if a["instance"]["identityRef"] == b["instance"]["identityRef"]:
            out.append("identity")
        if set(a["instance"]["secretRefs"]) & set(b["instance"]["secretRefs"]):
            out.append("secretRefs")
        if {c["ref"] for c in a["company"]["credentialRefs"]} & {c["ref"] for c in b["company"]["credentialRefs"]}:
            out.append("credentialRefs")
        return out

    def test_each_agent_renders_in_shadow_mode_and_the_two_share_no_credential_or_identity(self):
        a, b = self.effective("Support"), self.effective("Reviewer")
        self.assertEqual(self.shared(a, b), [])
        self.assertTrue(a["company"]["credentialRefs"] and b["company"]["credentialRefs"])
        self.assertEqual((a["roles"], b["roles"]), (["support"], ["reviewer"]))
        self.assertFalse(a["permissions"]["externalWrite"] or b["permissions"]["externalWrite"])

    def test_a_setup_that_reuses_a_credential_or_identity_is_caught(self):
        a = self.effective("Support")
        stolen = a["company"]["credentialRefs"][0]["ref"]

        def reuse(overlay, binding):
            overlay["spec"]["credentialRefs"][0]["ref"] = stolen
            binding["spec"]["secretRefs"] = [stolen]
            binding["spec"]["identityRef"] = a["instance"]["identityRef"]

        b = self.effective("Reviewer", reuse)
        self.assertEqual(self.shared(a, b), ["identity", "secretRefs", "credentialRefs"])

    def test_an_overlay_can_lower_a_limit_and_never_raise_it(self):
        def limits(**kw):
            return lambda overlay, binding: overlay["spec"].__setitem__("limits", kw)

        self.assertEqual(self.effective("Support", limits(runsPerDay=6))["limits"]["runsPerDay"], 6)
        self.assertEqual(self.effective("Support", limits(runsPerDay=9000, concurrency=2))["limits"]["runsPerDay"], 12)
        self.assertEqual(self.effective("Support", limits(runsPerDay=9000, concurrency=2))["limits"]["concurrency"], 1)

    def test_the_files_pin_no_model_and_a_pinned_one_makes_another_need_a_recorded_decision(self):
        for role in AGENTS:
            self.assertNotIn("model", specs()[role])
        other = {"provider": "example-provider", "id": "example-model-2.0"}
        pinned = {"provider": "example-provider", "id": "example-model-1.2"}
        for role in AGENTS:
            def switch(overlay, binding, decided=False):
                overlay["spec"]["model"] = other
                if decided:
                    overlay["spec"]["resolutions"] = [{"field": "model", "decisionRef": "decision://example-ltd/model-0001"}]

            errs = blueprint.validate_files(self.setup_for(role, switch, pin=pinned))[1]
            self.assertTrue(any(e.startswith("conflict:") and "model" in e for e in errs), errs)
            self.assertEqual(blueprint.validate_files(self.setup_for(role, lambda o, b: switch(o, b, True), pin=pinned))[1], [])

    def test_the_worked_fingerprint_changes_with_one_character(self):
        text = re.search(r"```text\n(.*?)\n```\n\nFingerprint", SHEET, flags=re.S).group(1)
        self.assertNotEqual(hashlib.sha256(text.encode()).hexdigest(), hashlib.sha256(text.replace("report", "reports").encode()).hexdigest())


class Schedules(unittest.TestCase):
    def test_the_schedule_reader_counts_every_start_in_a_day(self):
        self.assertEqual(most_scheduled_in_a_day(specs()["Support"]), 3)
        self.assertEqual(most_scheduled_in_a_day(specs()["Reviewer"]), 1)
        self.assertEqual(starts_on("0 8 * * 1-5", datetime.date(2026, 12, 21)), 1)
        self.assertEqual(starts_on("0 8 * * 1-5", datetime.date(2026, 12, 20)), 0)
        self.assertEqual(starts_on("0 9 3 * *", datetime.date(2026, 12, 3)), 1)
        self.assertEqual(starts_on("0 9 3 * *", datetime.date(2026, 12, 4)), 0)
        self.assertEqual(starts_on("0 * * * 1-5", datetime.date(2026, 12, 21)), 24)
        self.assertEqual(starts_on("*/15 8-9 * * *", datetime.date(2026, 12, 21)), 8)

    def test_an_hourly_duty_is_counted_and_breaks_the_daily_limit(self):
        busy = copy.deepcopy(specs())
        busy["Support"]["obligations"][0]["cron"] = "0 * * * 1-5"
        found = problems(busy, SHEET)
        self.assertTrue(any("Support scheduled and chat shares" in f and "(rule 3)" in f for f in found), found)
        self.assertGreater(most_scheduled_in_a_day(busy["Support"]), busy["Support"]["limits"]["runsPerDay"])

    def test_a_schedule_it_cannot_count_is_refused(self):
        for bad in ("0 L * * 1", "0 8 ? * 1", "0 8 * JAN 1", "0 8/0 * * *"):
            with self.assertRaises(ValueError, msg=bad):
                starts_on(bad, datetime.date(2026, 12, 21))


class Routing(unittest.TestCase):
    def test_a_stopped_legal_hold_goes_to_the_first_eligible_person(self):
        self.assertEqual(routing_problems(SHEET), [])
        row = next(r for r in table(part(SHEET, "People and routes")) if r[0].startswith("Legal hold"))
        self.assertEqual(first_eligible(row, {"legal-owner"}), "cx-owner")
        self.assertEqual(first_eligible(row, {"legal-owner", "cx-owner"}), "cx-deputy")
        self.assertEqual(first_eligible(row, {"cx-owner", "cx-deputy"}), "independent-person")

    def test_a_routing_table_that_skips_the_fallback_is_caught(self):
        for old, new in (("`cx-owner`, `cx-deputy`, `independent-person` |\n| Suspected", "`cx-owner` |\n| Suspected"),
                         ("| `legal-owner`, `cx-owner` |", "| `legal-owner` |")):
            self.assertTrue(routing_problems(SHEET.replace(old, new, 1)), old)


if __name__ == "__main__":
    unittest.main()
