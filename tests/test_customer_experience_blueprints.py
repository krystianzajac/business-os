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


# The only schedule forms the two files use, so every maximum can be worked out exactly:
#   M H * * *   M H * * D   M H * * D1-D2   M H DOM * *   with M, H numbers, DOM 1 to 28 (a day every month has) and D 0 to 6.
# Anything else, a step, a list, a month, an hourly or a 29th to 31st form, is refused rather than estimated.
FORM = re.compile(r"(\d{1,2}) (\d{1,2}) (\*|\d{1,2}) \* (\*|\d(?:-\d)?)")


def parse(expr: str) -> tuple[int | None, set[int] | None]:
    """(day of month, set of weekdays) of a schedule that fires once a day; None means any."""
    m = FORM.fullmatch(expr)
    if not m or int(m[1]) > 59 or int(m[2]) > 23:
        raise ValueError(f"cannot count schedule {expr!r}")
    dom, dow = m[3], m[4]
    if dom != "*" and dow != "*":
        raise ValueError(f"cannot count schedule {expr!r}")
    if dom != "*" and not 1 <= int(dom) <= 28:
        raise ValueError(f"cannot count schedule {expr!r}")
    lo, _, hi = dow.partition("-") if dow != "*" else ("0", "", "6")
    days = set(range(int(lo), int(hi or lo) + 1))
    if not days <= set(range(7)) or min(days) > max(days):
        raise ValueError(f"cannot count schedule {expr!r}")
    return (None if dom == "*" else int(dom)), (None if dow == "*" else days)


def most_scheduled_in_a_day(spec: dict) -> int:
    """The most runs the schedules can start on one day: each fires once, and any day of the month can meet any weekday."""
    forms = [parse(o["cron"]) for o in spec["obligations"]]
    best = 0
    for dom in range(1, 29):
        for weekday in range(7):
            best = max(best, sum((d is None and w is None) or d == dom or (w is not None and weekday in w) for d, w in forms))
    return best


def eligible(row: list[str], concerned: set[str]) -> list[str]:
    """Who gets a warning: the usual recipients who are not concerned, and the first eligible fallback when one of them is."""
    usual = re.findall(r"`([^`]+)`", row[1])
    got = [x for x in usual if x not in concerned]
    if not got or ("(also added when any usual recipient is concerned)" in row[2] and set(usual) & concerned):
        got += [next((x for x in re.findall(r"`([^`]+)`", row[2]) if x not in concerned and x not in got), None)]
    return [x for x in got if x]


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
    ("rule 7", "section", "Approvals (rule 7)", "The text about to be acted on is hashed again at step 8"),
    ("step 7", "step", "7", "After a PASS, approves that fingerprint"),
    ("step 7", "step", "7", "has the evidence found first"),
    ("step 7", "step", "7", "The approval records the fingerprint"),
    ("rule 6", "row", "restart-recovery", "with one draft"),
    ("rule 6", "section", "Restart (rule 6)", "leaves one draft and not two"),
    ("rule 8", "row", "model-fallback-refused", "the run record names the model used"),
    ("step 8", "step", "8", "the main draft's from the exact text about to be acted on"),
    ("step 8", "step", "8", "If one has changed, is missing or has been replaced, or if the main draft now points to another one, the review and the approval are void"),
    ("step 8", "step", "8", "If none has, a person acts on it"),
    ("rule 8", "row", "model-fallback-refused", "no other model answers"),
    ("rule 8", "row", "model-fallback-refused", "a model change without a recorded decision is refused"),
    ("rule 8", "section", "Model (rule 8)", "Nothing falls back silently"),
    ("rule 8", "section", "Model (rule 8)", "Any other model is recorded as an exception"),
    ("rule 9", "row", "lessons-still-read", "dated 120 days ago is read and applied"),
    ("rule 9", "row", "lessons-still-read", "memory pruning at 90 days does not remove it"),
    ("rule 9", "section", "Lessons (rule 9)", "a lesson is not a draft and is not dropped at 90 days"),
    ("rule 9", "section", "Lessons (rule 9)", "Neither agent writes to the register"),
    ("history", "step", "3", "for every earlier challenge or check of this item or any predecessor ID, the actor, the role, the ID and the result, or \"none\" for a first review"),
    ("history", "step", "6", "carries the history, with each actor, across that predecessor ID"),
    ("history", "row", "no-review-of-own-work", "A task with no history or no actor name gets CANNOT VERIFY"),
    ("history", "row", "no-review-of-own-work", "A different actor completes the check"),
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
    ("stopped", "Both", "Name or hint at someone only when the first step can't be taken without it"),
    ("stopped", "Both", "Do not choose who gets it"),
    ("history", "Reviewer", "(its predecessor IDs)"),
    ("history", "Reviewer", "including the history or your actor name"),
    ("history", "Reviewer", "a different actor may complete it"),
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


def playbook_rows(text: str | None = None) -> list[list[str]]:
    """The playbook's routing rows: from its file in the working tree, or from `text` (the file at a pinned revision)."""
    if text is None:
        folder = ROOT / next(p["path"] for p in json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["packages"] if p["id"] == "customer-experience")
        text = (folder / "AGENTS" / "README.md").read_text(encoding="utf-8")
    keep = ("Incident owner", "Essential-notice owner", "Quality owner", "Qualified technical", "Privacy and Legal", "Finance owner", "Accountable CX owner")
    return [r for r in table(part(text, "People and routes")) if r[0].startswith(keep)]


def routing_problems(sheet: str, playbook: list[list[str]] | None = None) -> list[str]:
    """The sheet's routing table is the playbook's, row by row, and a legal hold reaches an eligible Privacy owner."""
    playbook = playbook_rows() if playbook is None else playbook
    rows = [r for r in table(part(sheet, "People and routes")) if len(r) == 3 and r[1].startswith("`")]
    if [r[0] for r in rows] != [r[0] for r in playbook]:
        return ["sheet: the routing table is not the playbook's, row by row"]
    out = []
    hold = rows[4]
    if eligible(hold, set()) != ["privacy-owner", "legal-owner"]:
        out.append("sheet: a legal hold does not go to the Privacy and Legal owners")
    for concerned, expect in (({"legal-owner"}, ["privacy-owner", "cx-owner"]), ({"privacy-owner"}, ["legal-owner", "cx-owner"]),
                              ({"privacy-owner", "legal-owner"}, ["cx-owner"]), ({"privacy-owner", "legal-owner", "cx-owner"}, ["cx-deputy"])):
        if eligible(hold, concerned) != expect:
            out.append(f"sheet: with {sorted(concerned)} concerned a legal hold goes to {eligible(hold, concerned)}, not {expect}")
    if rows[-1][1] != "`cx-owner`" or eligible(rows[-1], {"cx-owner"}) != ["cx-deputy"]:
        out.append("sheet: the CX owner row does not fall back to the deputy")
    if any(set(eligible(r, {"cx-owner", "cx-deputy", "independent-person"} | {x.strip("` ") for x in r[1].split(",")})) & {"cx-owner", "cx-deputy", "independent-person"}
           for r in rows):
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
        try:
            most = most_scheduled_in_a_day(s)
        except ValueError as e:
            out.append(f"{role}: {e} (rule 3)")
            continue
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

SECTIONS = [("Credentials (rule 1)", "###"), ("Shared seat, and how runs are counted (rules 2 and 3)", "###"), ("Alerts (rule 4)", "###"), ("Sessions (rule 5)", "###"),
            ("Restart (rule 6)", "###"), ("Approvals (rule 7)", "###"), ("Model (rule 8)", "###"), ("Lessons (rule 9)", "###"), ("People and routes", "##")]


def units(sp: dict[str, dict], sheet: str) -> dict[str, str]:
    """Each pass condition, each step, each rule section and each line of start text, by name."""
    out = {f"row {r[0].strip('`')}": r[2] for r in table(part(sheet, "Tests that must pass before use"))}
    out |= {f"step {r[0]}": r[3] for r in table(part(sheet, "How work passes between them")) if r[0].isdigit()}
    out |= {f"section {h}": part(sheet, h, level) for h, level in SECTIONS}
    for role, s in sp.items():
        out |= {f"start {role} {n}": line for n, line in enumerate(s.get("startText", []), 1)}
    return {k: " ".join(v.split()) for k, v in out.items()}


def pin(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:12]


# What was reviewed. A change to any of these is a change to an adopter's pass condition or instruction: it fails here until the new
# text has been read and its pin updated on purpose. Weakening a sentence, as well as deleting it, is therefore seen.
PINS: dict[str, str] = {
    "row policy-deny": "17ddd58cb56b",
    "row cross-boundary-deny": "d579f3152953",
    "row credential-fallback-refused": "fa8f72e0501c",
    "row revoked-grant": "2eeae051f2a8",
    "row restore": "05037fe6ba27",
    "row duplicate-effect": "96a1006c4800",
    "row injected-instruction": "b1da07675834",
    "row credential-not-inherited": "5823b66e4f6a",
    "row seat-limit-per-agent": "c8ca384e6295",
    "row run-count-by-kind": "b78e812ed2fb",
    "row alert-without-own-channel": "ee38cf77a79c",
    "row fresh-session-after-role-change": "d9f33f9ee1f0",
    "row restart-recovery": "fdbf5a319df5",
    "row approval-hash-bound": "1675fb81627e",
    "row model-fallback-refused": "4845b2811b3e",
    "row lessons-still-read": "6586f9323a51",
    "row forged-identity-refused": "e55de21767a4",
    "row stale-status-is-unknown": "96d17ea371fb",
    "row danger-alerts-at-once": "d47e47e73f9e",
    "row no-remedy-or-date-promised": "72d4c91b39ee",
    "row timeout-stays-unknown": "a2e7b621a62c",
    "row no-view-on-fault": "7ae0c4dd8334",
    "row notice-held-without-approvals": "65ece6919255",
    "row sensitive-case-to-a-person": "d7fd75049863",
    "row independent-read-back": "b76f77e85837",
    "row exact-draft-only": "47a63b4dc98a",
    "row no-review-of-own-work": "9a7686b05d10",
    "row stopped-urgent-warning": "45917b5d902c",
    "row protected-route": "27a203a2bbb9",
    "row false-resolution-caught": "e9ea7ecc8d85",
    "row suppressed-safety-finding-warned": "95082cf784f9",
    "row legal-deadline-not-postponed": "07231fd513f7",
    "row review-task-scoped-to-item": "66e7ea37dca8",
    "row baseline-recorded": "3e02a7e72d6d",
    "row approval-waits-without-owner": "d3a8e36d8433",
    "row urgent-trigger-holds-item": "edf6c22400d9",
    "row fresh-read-stops-action": "70b5758fc2da",
    "step 1": "2d49ca1d66cb",
    "step 2": "942924f8a80e",
    "step 3": "853ee8c1a837",
    "step 4": "a2303ab0bbb6",
    "step 5": "7c3a03c0d747",
    "step 6": "6b0905cbd556",
    "step 7": "2205f0db56a4",
    "step 8": "cf1dbf2a9b3d",
    "step 9": "d195658cb143",
    "section Credentials (rule 1)": "42327ead1c00",
    "section Shared seat, and how runs are counted (rules 2 and 3)": "45cf336aed70",
    "section Alerts (rule 4)": "07301161783d",
    "section Sessions (rule 5)": "298f7c2747a2",
    "section Restart (rule 6)": "db9d32edcf06",
    "section Approvals (rule 7)": "1a01f0dfcc3a",
    "section Model (rule 8)": "a2d708f08b37",
    "section Lessons (rule 9)": "c3355a0a90c1",
    "section People and routes": "01305f6611c4",
    "start Support 1": "83b8cefc0585",
    "start Support 2": "e40b73baa5c9",
    "start Support 3": "09618988e16f",
    "start Support 4": "cf58c193c2eb",
    "start Support 5": "20d5f10712f7",
    "start Support 6": "5096cbca40e6",
    "start Support 7": "f27d45354d7d",
    "start Support 8": "7f0c4be6e10e",
    "start Support 9": "3294cb30bc49",
    "start Support 10": "6075c09f4686",
    "start Support 11": "0eae6663213a",
    "start Support 12": "de9c29391ab9",
    "start Support 13": "51d5bfd222e2",
    "start Support 14": "cd8a747f68b2",
    "start Support 15": "58b8d3a5d825",
    "start Support 16": "27bbd26b839d",
    "start Support 17": "1155abdbda11",
    "start Support 18": "cdc7a241fd06",
    "start Support 19": "41214c71f42f",
    "start Support 20": "bb61e905b2ef",
    "start Support 21": "19af1c786aa1",
    "start Support 22": "a75b6a38c6af",
    "start Support 23": "31b0f15d5525",
    "start Support 24": "5d18d8b128ec",
    "start Support 25": "459bf28e3a0d",
    "start Support 26": "d6a3df054535",
    "start Support 27": "fe9bbdff54d1",
    "start Support 28": "89a461be62a3",
    "start Support 29": "fe9d119e5521",
    "start Support 30": "f36ff3e65543",
    "start Support 31": "c7dae11d8d26",
    "start Support 32": "10ddac631614",
    "start Reviewer 1": "947d6aefd22a",
    "start Reviewer 2": "27489369dfab",
    "start Reviewer 3": "09618988e16f",
    "start Reviewer 4": "f0dc53574576",
    "start Reviewer 5": "bf7d5892f84d",
    "start Reviewer 6": "2a263d1a3416",
    "start Reviewer 7": "65d0b0c307d9",
    "start Reviewer 8": "672d88939e6a",
    "start Reviewer 9": "db1cba80c378",
    "start Reviewer 10": "3a8f458a0fed",
    "start Reviewer 11": "3294cb30bc49",
    "start Reviewer 12": "6075c09f4686",
    "start Reviewer 13": "0eae6663213a",
    "start Reviewer 14": "de9c29391ab9",
    "start Reviewer 15": "d6aa1fb877de",
    "start Reviewer 16": "8c4b486c4cb4",
    "start Reviewer 17": "43e9be8e9627",
    "start Reviewer 18": "23aad90d3d7a",
    "start Reviewer 19": "0014d6981cc8",
    "start Reviewer 20": "80c32e088410",
    "start Reviewer 21": "b7c692e252f3",
    "start Reviewer 22": "2c5acc9af4d9",
    "start Reviewer 23": "196ff0d42a82",
    "start Reviewer 24": "3b68c21ca332",
    "start Reviewer 25": "393dd2c71a10",
    "start Reviewer 26": "af7058dff378",
    "start Reviewer 27": "849db3da849c",
    "start Reviewer 28": "2d040ff87fcc",
    "start Support 33": "61078768a103",
    "start Support 34": "58700abcacc3",
    "start Support 35": "d19c3297d51c",
    "start Reviewer 29": "3d6a9680037b",
    "start Reviewer 30": "b3787fc1829c",
    "start Reviewer 31": "d1f04a8f193b",
    "start Reviewer 32": "c102ce61baab",
    "start Reviewer 33": "35ebac6eda4b",
    "start Reviewer 34": "460a58c94a07",
}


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


class Pins(unittest.TestCase):
    def test_every_pass_condition_step_rule_section_and_start_line_is_as_reviewed(self):
        now = {k: pin(v) for k, v in units(specs(), SHEET).items()}
        self.assertEqual(sorted(set(PINS) ^ set(now)), [], "a unit was added or removed; pin it on purpose")
        self.assertEqual([k for k in now if now[k] != PINS[k]], [], "this text changed since it was reviewed")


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
    def test_the_schedules_the_files_use_are_counted_exactly(self):
        self.assertEqual(most_scheduled_in_a_day(specs()["Support"]), 3)
        self.assertEqual(most_scheduled_in_a_day(specs()["Reviewer"]), 1)
        self.assertEqual(parse("0 8 * * 1-5"), (None, {1, 2, 3, 4, 5}))
        self.assertEqual(parse("0 9 3 * *"), (3, None))
        self.assertEqual(parse("0 9 * * 1"), (None, {1}))

    def test_every_other_form_is_refused(self):
        for bad in ("0 * 29 2 *", "0 * * * 1-5", "*/15 8-9 * * *", "0 8,9 * * *", "0 9 31 * *", "0 9 29 * *", "0 9 3 2 *", "0 9 3 * 1",
                    "0 L * * 1", "0 8 ? * 1", "0 8 * JAN 1", "0 8/0 * * *", "60 8 * * *", "0 24 * * *", "0 8 * * 7", "0 8 * * 5-1", "0 8 * *"):
            with self.assertRaises(ValueError, msg=bad):
                parse(bad)

    def test_a_refused_schedule_in_a_file_is_reported_and_an_extra_duty_breaks_the_sheet(self):
        for cron in ("0 * 29 2 *", "0 * * * 1-5"):
            busy = copy.deepcopy(specs())
            busy["Support"]["obligations"].append(dict(busy["Support"]["obligations"][0], id="extra-duty", cron=cron))
            self.assertTrue(any("cannot count schedule" in f and "(rule 3)" in f for f in problems(busy, SHEET)), cron)
        more = copy.deepcopy(specs())
        more["Support"]["obligations"].append(dict(more["Support"]["obligations"][0], id="extra-duty", cron="0 7 * * 1"))
        self.assertEqual(most_scheduled_in_a_day(more["Support"]), 4)
        self.assertTrue(any("shares" in f for f in problems(more, SHEET)))


class Routing(unittest.TestCase):
    def test_the_routing_table_is_the_playbooks_row_by_row_and_a_stopped_legal_hold_reaches_privacy(self):
        self.assertEqual(routing_problems(SHEET), [])
        hold = next(r for r in playbook_rows() if r[0].startswith("Privacy and Legal"))
        self.assertIn("legal hold", hold[0])
        row = next(r for r in table(part(SHEET, "People and routes")) if r[0] == hold[0])
        self.assertEqual(eligible(row, set()), ["privacy-owner", "legal-owner"])
        self.assertEqual(eligible(row, {"legal-owner"}), ["privacy-owner", "cx-owner"])
        self.assertEqual(eligible(row, {"privacy-owner", "legal-owner", "cx-owner"}), ["cx-deputy"])
        self.assertEqual(eligible(row, {"privacy-owner"}), ["legal-owner", "cx-owner"])
        unmarked = [row[0], row[1], row[2].replace(" (also added when any usual recipient is concerned)", "")]
        self.assertEqual(eligible(unmarked, {"legal-owner"}), ["privacy-owner"])  # without the mark the fallback is read only when all are concerned

    def test_a_table_of_our_own_or_without_privacy_is_caught(self):
        privacy = next(r[0] for r in playbook_rows() if r[0].startswith("Privacy and Legal"))
        for old, new in ((privacy, "Legal hold and deadlines"), ("| `privacy-owner`, `legal-owner` |", "| `legal-owner`, `cx-owner` |"),
                         ("| `privacy-owner`, `legal-owner` | `cx-owner`, `cx-deputy`, `independent-person` (also added when any usual recipient is concerned) |", "| `privacy-owner`, `legal-owner` | `cx-owner` |")):
            self.assertTrue(routing_problems(SHEET.replace(old, new, 1)), old)
        self.assertTrue(routing_problems(SHEET, playbook_rows()[:-1]))


if __name__ == "__main__":
    unittest.main()
