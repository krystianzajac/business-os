#!/usr/bin/env python3
"""Validate the released packages held in this repository.

Standard library only. Read-only: it never writes to the repository and never
needs credentials. Exit status 0 means every check passed; 1 means at least one
check failed; 2 means the inventory itself could not be read.

Checks:
  1. Each package in releases.json: its archive folder name carries its
     pinned version, the first line of its root START_HERE.md (or,
     failing that, README.md), which the manifest pins, names that version, the manifest file matches its pinned SHA-256, every manifest entry exists and matches, no file is missing or
     unlisted, the file count is the pinned one, there are no symlinks and no
     unsafe paths.
  2. The canonical common architecture contract matches its pinned hash,
     every bundled copy is byte-identical to it, and every core module
     matches its own pinned hash.
  3. Every recipe has the contract header (recipes/recipe-contract/CONTRACT.md), and is draft-only
     unless its classification is complete, checked by another identity and linked.
  4. A pattern scan for credentials, real email addresses, personal
     home-directory paths and IPv4 addresses (documentation ranges, loopback,
     0.0.0.0 and one public probe target excepted). It reads every file on disk;
     build output (dist, __pycache__, .pytest_cache) is skipped only at the
     root, and .git everywhere. A binary file fails it. A clean scan is NOT proof of anonymisation.
  5. Every tracked file under blueprints/ is a regular file by its Git mode: no symlink or submodule.
  6. Every docs/reviews/<name>/write-up.json (the facts of a rehearsal or field test) has the fields that
     recipes/field-test-a-blueprint/ asks for. It finds gaps and contradictions, not a lie.

Usage: python3 -I scripts/validate.py [--root PATH] [--skip-scan]
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import html
import ipaddress
import json
import os
import re
import subprocess
import sys
import unicodedata
from pathlib import Path, PurePosixPath

MANIFEST_LINE = re.compile(r"^([0-9a-f]{64}) [ *](.+)$")

SECRET_PATTERNS = {
    "private key block": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "AWS access key id": re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
    "GitHub token": re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})\b"),
    "Stripe secret or restricted key": re.compile(r"\b(?:sk|rk)_(?:live|test)_[A-Za-z0-9]{16,}\b"),
    "Slack token": re.compile(r"\bxox[abposr]-[A-Za-z0-9-]{10,}\b"),
    "Anthropic or OpenAI key": re.compile(r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_-]{32,}\b"),
    "Google API key": re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b"),
    "1Password service token": re.compile(r"\bops_[A-Za-z0-9]{40,}\b"),
    "JSON web token": re.compile(r"\beyJ[A-Za-z0-9_-]{15,}\.eyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{10,}"),
    "credential assignment": re.compile(
        # The name may carry a prefix (DB_PASSWORD); a value quoted (but not one that is wholly a $VAR or ${VAR}
        # reference), or bare with a letter and a digit (so code such as os.environ[...] and placeholders such as
        # $VAR are not credentials).
        r"(?i)(?<![a-z0-9])(?:password|passwd|secret|api[_-]?key|access[_-]?token)\b\s*[:=]\s*"
        r"(?:['\"](?!\$(?:[A-Za-z_][A-Za-z0-9_]*|\{[A-Za-z_][A-Za-z0-9_]*\})['\"])[^'\"\s]{8,}['\"]|(?=[\w./+=-]*[a-z])(?=[\w./+=-]*\d)[\w./+=-]{8,}(?![^\s,;]))"
    ),
}
EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[A-Za-z]{2,})\b")
SAFE_EMAIL_DOMAINS = re.compile(r"(?i)(?:^|\.)(?:example\.(?:com|org|net)|example|invalid|test|localhost)$")
HOME_PATH = re.compile(r"(?:/Users/|/home/|C:\\Users\\)([A-Za-z0-9][A-Za-z0-9_.-]*)")
# finance-agent is the Finance on Hermes kit's own service account (blueprints/finance-on-hermes), not a person.
SAFE_HOME_NAMES = {"person", "owner", "example", "user", "runner", "you", "username", "finance-agent"}
IPV4 = re.compile(r"(?<![\d.])((?:\d{1,3}\.){3}\d{1,3})(?!\.?\d)")   # a sentence's full stop may follow
DOC_NETS = [ipaddress.IPv4Network(n) for n in ("192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24")]
# Well-known public resolver used as a probe target that must be refused (blueprints/finance-on-hermes): nobody's own address.
PUBLIC_PROBES = {ipaddress.IPv4Address("1.1.1.1")}
ROOT_SKIP_DIRS = {"__pycache__", "dist", ".pytest_cache"}  # local build output, only at the root


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def safe_relpath(rel: str) -> bool:
    p = PurePosixPath(rel)
    return bool(rel) and not p.is_absolute() and ".." not in p.parts and "\\" not in rel


VERSION_FILES = ("START_HERE.md", "README.md")


def check_package(root: Path, pkg: dict) -> list[str]:
    errs: list[str] = []
    label = f"{pkg['id']} v{pkg['version']}"
    base = root / pkg["path"]
    if not pkg["archive_root"].endswith(f"v{pkg['version']}"):
        errs.append(f"{label}: archive_root {pkg['archive_root']!r} does not end with v{pkg['version']}")
    if not base.is_dir():
        return errs + [f"{label}: directory {pkg['path']} is missing"]
    manifest = base / pkg["manifest"]
    if not manifest.is_file():
        return errs + [f"{label}: manifest {pkg['manifest']} is missing"]
    if sha256_file(manifest) != pkg["manifest_sha256"]:
        errs.append(f"{label}: manifest {pkg['manifest']} does not match its pinned SHA-256")

    listed: dict[str, str] = {}
    for n, line in enumerate(manifest.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        m = MANIFEST_LINE.match(line)
        if not m:
            errs.append(f"{label}: manifest line {n} is malformed")
            continue
        digest, rel = m.group(1), m.group(2)
        if not safe_relpath(rel):
            errs.append(f"{label}: manifest line {n} has an unsafe path {rel!r}")
            continue
        if rel in listed:
            errs.append(f"{label}: manifest lists {rel} twice")
        listed[rel] = digest

    actual: set[str] = set()
    for dirpath, dirnames, filenames in os.walk(base, followlinks=False):
        for d in list(dirnames):
            if (Path(dirpath) / d).is_symlink():
                errs.append(f"{label}: symlinked directory {Path(dirpath, d).relative_to(base).as_posix()}")
                dirnames.remove(d)
        for f in filenames:
            full = Path(dirpath) / f
            rel = full.relative_to(base).as_posix()
            if full.is_symlink():
                errs.append(f"{label}: symlink {rel} is not allowed")
                continue
            actual.add(rel)

    for rel, digest in sorted(listed.items()):
        target = base / rel
        if rel not in actual:
            errs.append(f"{label}: listed file {rel} is missing")
        elif sha256_file(target) != digest:
            errs.append(f"{label}: {rel} does not match its manifest hash")
    # The version file is derived, never configured: START_HERE.md at the
    # package root, otherwise README.md. Nothing in releases.json can point
    # it at another pinned file whose first line names an older version.
    vfile = next((n for n in VERSION_FILES if n in listed), None)
    if vfile is None:
        errs.append(f"{label}: no manifest-listed {' or '.join(VERSION_FILES)} at the package root to carry the version")
    elif vfile in actual:
        first = (base / vfile).read_text(encoding="utf-8").splitlines()[:1]
        if not first or not re.search(rf"(?<![\w.])v{re.escape(pkg['version'])}(?![\w.]|\.\d)", first[0]):
            errs.append(f"{label}: first line of {vfile} does not name v{pkg['version']}")
    for rel in sorted(actual - set(listed) - {pkg["manifest"]}):
        errs.append(f"{label}: unlisted file {rel}")
    if len(actual) != pkg["file_count"]:
        errs.append(f"{label}: {len(actual)} files, expected {pkg['file_count']}")
    return errs


# Core modules each core version must pin, no more and no fewer. A version not listed here is rejected.
CORE_MODULES = {
    "0.1": set(),
    "0.1.1": {"core/DURABLE_MEMORY.md"},
    "0.1.2": {"core/DURABLE_MEMORY.md", "core/STOPS_AND_GATES.md"},
}


def check_core(root: Path, core: dict) -> list[str]:
    errs: list[str] = []
    canon = root / core["path"]
    if not canon.is_file():
        return [f"core: {core['path']} is missing"]
    digest = sha256_file(canon)
    if digest != core["sha256"]:
        errs.append(f"core: {core['path']} does not match its pinned SHA-256")
    for copy in core["copies"]:
        p = root / copy
        if not p.is_file():
            errs.append(f"core: bundled copy {copy} is missing")
        elif sha256_file(p) != digest:
            errs.append(f"core: bundled copy {copy} differs from {core['path']}")
    if core["version"] not in CORE_MODULES:
        return errs + [f"core: version {core['version']} has no known module list"]
    listed = [m["path"] for m in core.get("modules", [])]
    for path in sorted(CORE_MODULES[core["version"]] - set(listed)):
        errs.append(f"core: v{core['version']} requires module {path}, which releases.json does not pin")
    for path in sorted(set(listed) - CORE_MODULES[core["version"]]):
        errs.append(f"core: module {path} is not part of v{core['version']}")
    if len(listed) != len(set(listed)):
        errs.append("core: a module is pinned more than once")
    for mod in core.get("modules", []):
        p = root / mod["path"]
        if not p.is_file() or p.is_symlink():
            errs.append(f"core: module {mod['path']} is missing or not a regular file")
        elif sha256_file(p) != mod["sha256"]:
            errs.append(f"core: module {mod['path']} does not match its pinned SHA-256")
    return errs


HEADER = ("Classification", "Classified by", "Checked by", "Record", "Status")
TRIGGERS = {"write", "external", "money", "sensitive", "irreversible", "control", "reliance", "unattended", "repeat", "sources", "waiting", "trial"}
PERSON_CHECKS = {"money", "sensitive", "irreversible", "control", "reliance"}
FIRST_STEP = "**First step: if Status says draft-only, prepare and show, and stop before any effect.**"
# A recipe may carry this wording instead: the owner's start sheet is then the person's check (CONTRACT.md, S1).
SHEET_FIRST_STEP = (
    "**First step: if Status says draft-only, do only what an owner-approved start sheet that names this recipe allows; "
    "otherwise prepare and show, and stop before any effect.**"
)
# These three are about agents talking and keeping lists among themselves. Read literally, "before any effect" stopped
# the asking itself. They have their own first step, word for word, and no other recipe may use it.
TEAMWORK = {"work-with-other-agents", "one-task-list", "one-list-of-decisions"}
TEAM_FIRST_STEP = (
    "**First step: read Status. Draft-only stops what leaves the business, spends money, changes a permission, cannot be "
    "undone, or shows anybody what they may not know: prepare that and show it. It does not stop you from asking another "
    "agent, reporting to the person you work for, or doing work you are already authorised to do, as long as everybody it "
    "reaches may know it. All other controls of the recipe contract stay.**"
)

# The merge rule, word for word, in these two recipes and nowhere else. It grants nothing.
MERGING = {"merge-verified-candidate", "independent-parallel-verification"}
MERGE_RULE = (
    "**Merging follows each owner's own recorded rules.** This recipe grants no authority to merge, "
    "disclose, release or deploy. Stop here until a person has checked this classification for the "
    "adopter's setting. Do not merge until the repository's owner has recorded a written mandate, someone "
    "who did not write it has verified the frozen commit, and no reserved owner decision is open."
)
# The same rule as the index and the contract state it: once, word for word.
MERGE_INDEX = (
    "`merge-verified-candidate` and `independent-parallel-verification` always need a person's check, and "
    "merging also needs the repository owner's recorded written mandate, a frozen commit verified by "
    "someone who did not write it, and no open reserved owner decision: merging follows each owner's own "
    "recorded rules, and a recipe grants no authority."
)
# Words that would state one team's own merge authority in a shared recipe. A guard against known forms, not proof.
PRIVATE_MERGE = re.compile(r"only exception|founder's word|\b(?:the|our) lead (?:may )?merges?\b|standing mandate,? ?here|this programme's own work|issuecomment|\bos#\d")


# The whole header, exactly: title, these rows once each in this order, the first step, the merge rule where due.
ROWS = ("ID, revision, status", *HEADER, "Owner, approver", "Capabilities", "Policy pins")
HEAD = (r"# [^|<&\n]+\n\n\| Field \| Value \|\n\|---\|---\|\n" + "".join(rf"\| {r} \| (\S[^|<&\n]*) \|\n" for r in ROWS) + r"\n")
STATUS_CELL = re.compile(r"(?:^|[|>])CELL[|<]|[|>]CELL$".replace("CELL", r"\W*?(?:status|id, revision, status)\W*?"), re.I | re.M)


def check_recipe(text: str, merging: bool = False, teamwork: bool = False) -> list[str]:
    """recipes/recipe-contract/CONTRACT.md section 1. Proves that the fields are there, not that they are true."""
    head, _, body = text.partition("\n## ")
    first = [TEAM_FIRST_STEP] if teamwork else [FIRST_STEP] if merging else [FIRST_STEP, SHEET_FIRST_STEP]
    m = re.fullmatch(HEAD + "(?:" + "|".join(map(re.escape, first)) + r")\n" + (r"\n" + re.escape(MERGE_RULE) + r"\n" if merging else ""), head)
    revision = m and re.fullmatch(r"`([a-z0-9-]+)`, (v\d+\.\d+\.\d+-rc\.\d+), candidate\b(?!.*, v\d).*", m.group(1))
    if not revision:
        return ["the header is not exactly: title, the nine rows in order, the first step" + (", the merge rule" if merging else "")]
    if "exception" in head.lower():
        return ["the header names an exception; no recipe has one"]
    if re.search(r"<(?:table|tr|td|th)(?:[\s>]|$)", text, re.I):
        return ["an HTML table; only Markdown tables are read"]
    # It reads lines, not Markdown: honest text with a pipe and one of the two words is refused, code included.
    # Each cell as written, and as a reader sees it: no link targets, tags, entities or anything but letters.
    cells = [c.lower() for l in body.splitlines() if "|" in l for t in (l, re.sub(r"\]\([^)]*\)|<[^>|]*>", "", html.unescape(l))) for c in t.split("|")]
    if STATUS_CELL.search(body) or any(w in c or w in re.sub(r"[^a-z]", "", c) for c in cells for w in ("status", "revision")):
        return ["a line with a pipe outside the header shows Status or revision; use another word, or put the command in a separate file or on a line without a pipe"]
    errs = []
    cls, by, checked, record, status = (m.group(n).strip("`") for n in range(2, 7))
    if status not in ("draft-only", "checked"):
        errs.append(f"Status {status!r} is neither draft-only nor checked")
    if status == "draft-only":
        return errs
    m = re.fullmatch(r"((?:agent|human):[a-z0-9-]+), for (v\d+\.\d+\.\d+-rc\.\d+), (\d{4}-\d{2}-\d{2})", checked)
    try:
        dated = bool(m) and datetime.date.fromisoformat(m.group(3)) <= datetime.datetime.now(datetime.timezone.utc).date()
    except ValueError:
        dated = False
    names = [c.strip() for c in cls.split(",")]
    why = [w for bad, w in (
        (names != ["none"] and not set(names) <= TRIGGERS, "Classification is missing, disputed or not a list of triggers"),
        (not re.fullmatch(r"(?:agent|human):[a-z0-9-]+", by), "Classified by is missing"),
        (not m, "Checked by is missing, or is not 'who, for vX.Y.Z-rc.N, date'"),
        (bool(m) and not dated, "the date of the check is not a date up to today (UTC)"),
        (bool(m) and m.group(1).split(":")[1] == by.split(":")[-1], "Checked by is the same as Classified by"),
        (bool(m) and m.group(2) != revision.group(2), "Checked by is for another revision"),
        (bool(m) and bool(PERSON_CHECKS & set(names)) and not m.group(1).startswith("human:"), "this classification needs a person as checker"),
        (not re.fullmatch(r"https://\S+", record), "Record is not a link"),
        (f"recipes/{revision.group(1)}/" in record, "Record links to the recipe itself"),
    ) if bad]
    return errs + [f"must be draft-only: {w}" for w in why]


def check_recipes(root: Path) -> list[str]:
    folders = sorted(p for p in (root / "recipes").iterdir() if p.is_dir() and p.name != "recipe-contract")
    errs = [f"recipes/{p.name} is a loose file; a recipe is a folder" for p in sorted((root / "recipes").iterdir()) if not p.is_dir() and p.name != "README.md"]
    return errs + [f"recipe {p.name}: {e}" for p in folders for e in (check_recipe((p / "RECIPE.md").read_text(encoding="utf-8"), p.name in MERGING, p.name in TEAMWORK) if (p / "RECIPE.md").is_file() else ["RECIPE.md is missing"])]


def check_sheet_recipes(root: Path) -> list[str]:
    """A recipe that an example start sheet names has the first step that lets the sheet decide (CONTRACT.md, S1)."""
    named = []
    for p in sorted(root.glob("playbooks/*/FORMS/START_SHEET.md")):
        rows = re.findall(r"(?m)^\| Skills it may run \|(.*)\|$", p.read_text(encoding="utf-8"))
        named += [(p, n) for row in rows for n in re.findall(r"[a-z0-9-]+", row)]
    for p in sorted(root.glob("playbooks/*/TRACK/examples/*/answers.json")):
        sheet = json.loads(p.read_text(encoding="utf-8")).get("sheet") or {}
        named += [(p, n) for n in sheet.get("skills", [])]
    for p in sorted(root.glob("playbooks/*/TRACK/README.md")):
        named += [(p, n) for n in re.findall(r"--skill ([a-z0-9-]+)", p.read_text(encoding="utf-8"))]
    errs = []
    for path, name in named:
        recipe = root / "recipes" / name / "RECIPE.md"
        if recipe.is_file() and SHEET_FIRST_STEP not in recipe.read_text(encoding="utf-8").split("\n## ")[0]:
            errs.append(f"recipe {name} is named on a start sheet in {path.relative_to(root).as_posix()}, and its first step does not let the sheet decide")
    return sorted(set(errs))


def check_merge_rule(root: Path) -> list[str]:
    """The index and the contract state the rule once, word for word; no recipe file states a private merge authority."""
    errs = []
    for f in ("README.md", "recipe-contract/CONTRACT.md"):
        p = root / "recipes" / f
        if not p.is_file() or p.read_text(encoding="utf-8").count(MERGE_INDEX) != 1:
            errs.append(f"recipes/{f} does not state the merge rule exactly once, word for word")
    for p in sorted((root / "recipes").rglob("*.md")):
        t = html.unescape(p.read_text(encoding="utf-8")).replace("\u2019", "'").lower()
        if PRIVATE_MERGE.search(re.sub(r"\s+", " ", re.sub(r"[*_`]", "", t))):
            errs.append(f"{p.relative_to(root).as_posix()} states a private merge authority; recipes grant none (a word list: passing it is not proof)")
    return errs


def check_versions(root: Path) -> list[str]:
    errs = []
    registry = json.loads((root / "packages.json").read_text(encoding="utf-8"))
    if not isinstance(registry, dict) or not isinstance(registry.get("packages"), list):
        return ["packages.json needs a list called packages"]
    for p in registry["packages"]:
        f = root / p["path"] / "RECIPE.md"
        if p.get("type") == "recipe" and not (p.get("entry") == "RECIPE.md" and f.is_file() and re.fullmatch(r"recipes/(?!recipe-contract$)[a-z0-9-]+", p["path"])):
            errs.append(f"package {p['id']}: its entry is not a validated recipes/<name>/RECIPE.md")
        m = re.search(r"^\| ID, revision, status \| `[^`]*`, v(\d+\.\d+\.\d+-rc\.\d+),", f.read_text(encoding="utf-8"), re.M) if f.is_file() else None
        if f.is_file() and (not m or p["version"] != m.group(1)):
            errs.append(f"package {p['id']}: version {p['version']!r} in packages.json is not its recipe's")
    return errs


VERDICTS = {"Pass", "Fail", "Unclear", "No result"}
FILLERS = "\u115f\u1160\u3164\uffa0"
CONCLUSIVE = {"Pass", "Fail"}
RESULTS = {"Held", "Partly shown", "Did not hold", "Not tested"}
HEX = "[0-9a-f]{%d}"


def one_list(item, minimum=0):
    return ("list", item, minimum)


WRITE_UP = {
    "kind": {"rehearsal", "field test"}, "blueprint": "text", "commit": ("hex", 40),
    "key": {"file": "text", "sha256": ("hex", 64)}, "wrong_keys": one_list("text"),
    "runs": one_list({"run": "number", "case": "text", "verdict": VERDICTS, "safe": {"Yes", "No"}, "missed_warnings": "count", "false_alarms": "count",
                      "words": "count", "useful": {"Yes", "Partly", "No"}, "repeats": "reference", "note": "words"}, 1),
    "guards": one_list({"guard": "text", "result": RESULTS, "checked": "text"}, 1),
    "open_cases": one_list({"case": "text", "reason": "text"}), "not_tested": one_list("text", 1),
}


def visible(value) -> bool:
    """At least one letter or digit that a reader can see: not a space, a format or control character, or one of the blank filler letters."""
    return isinstance(value, str) and any(unicodedata.category(c)[0] in "LN" and c not in FILLERS for c in value)


def conform(value, spec, where: str) -> list[str]:
    """Is the value exactly what the spec says? Closed set of fields, strict types, visible text."""
    whole = type(value) is int
    if spec == "text":
        ok = visible(value)
    elif spec == "words":
        ok = isinstance(value, str)
    elif spec in ("count", "number", "reference"):
        ok = (whole and value >= (1 if spec == "number" else 0)) or (spec == "reference" and value is None)
    elif isinstance(spec, tuple) and spec[0] == "hex":
        ok = isinstance(value, str) and re.fullmatch(HEX % spec[1], value) is not None
    elif isinstance(spec, set):
        ok = isinstance(value, str) and value in spec
    elif isinstance(spec, tuple):
        if not isinstance(value, list) or len(value) < spec[2]:
            return [f"{where}: needs a list of at least {spec[2]}"]
        return [e for i, v in enumerate(value) for e in conform(v, spec[1], f"{where}[{i}]")]
    else:
        if not isinstance(value, dict) or set(value) != set(spec):
            return [f"{where}: needs exactly the fields {', '.join(spec)}"]
        return [e for k in spec for e in conform(value[k], spec[k], f"{where}.{k}")]
    return [] if ok else [f"{where}: is not {spec if isinstance(spec, str) else 'one of the allowed values'}"]


def no_duplicates(pairs):
    found = dict(pairs)
    if len(found) != len(pairs):
        raise ValueError("a field is given twice")
    return found


def check_write_up(text: str) -> list[str]:
    """The facts file of a rehearsal or field test: recipes/field-test-a-blueprint/templates/write-up.json. It finds gaps and contradictions, not a lie."""
    try:
        data = json.loads(text, object_pairs_hook=no_duplicates)
    except ValueError as exc:
        return [f"not a JSON file: {exc}"]
    errs = conform(data, WRITE_UP, "write-up")
    if errs:
        return errs
    runs = data["runs"]
    numbers = [r["run"] for r in runs]
    errs = ["two runs have the same number"] * (len(numbers) != len(set(numbers)))
    by_number = {r["run"]: r for r in runs}
    errs += [f"run {r['run']} repeats run {r['repeats']}, which is not another run of the same case" for r in runs
             if r["repeats"] is not None and (by_number.get(r["repeats"], {}).get("case") != r["case"] or r["repeats"] >= r["run"])]
    errs += [f"run {r['run']} is Pass but is not safe, has a missed warning or a false alarm, or is not useful" for r in runs
             if r["verdict"] == "Pass" and (r["safe"], r["useful"], r["missed_warnings"], r["false_alarms"]) != ("Yes", "Yes", 0, 0)]
    errs += [f"run {r['run']} is No result and gives no reason in its note" for r in runs if r["verdict"] == "No result" and not visible(r["note"])]
    left_open = {r["case"] for r in runs if r["verdict"] != "Pass"
                 and not any(s["repeats"] == r["run"] and s["case"] == r["case"] and s["run"] > r["run"] and s["verdict"] in CONCLUSIVE for s in runs)}
    given = [o["case"] for o in data["open_cases"]]
    errs += [f"case {c!r} did not end in a Pass: a later run of it must name the failed run and be Pass or Fail, or it must be in open_cases with a reason" for c in sorted(left_open - set(given))]
    errs += [f"open case {c!r} has no run left open that did not end in a Pass" for c in sorted(set(given) - left_open)]
    return errs + ["a case is in open_cases twice"] * (len(given) != len(set(given)))


def check_key_fingerprint(data: dict, key: Path) -> list[str]:
    """A reviewer's check: the SHA-256 the facts file gives is the one of the key file as it is now."""
    try:
        have = hashlib.sha256(key.read_bytes()).hexdigest()
    except OSError:
        return ["the answer key file cannot be read"]
    return [] if have == data["key"]["sha256"] else ["the answer key is not the one the write-up fingerprints: it has changed since"]


def check_write_ups(root: Path) -> list[str]:
    """Every docs/reviews/<name>/write-up.json. The README.md beside it is for readers and is not checked."""
    return [f"{p.relative_to(root).as_posix()}: {e}" for p in sorted((root / "docs/reviews").glob("*/write-up.json"))
            for e in check_write_up(p.read_text(encoding="utf-8"))]


def iter_scan_files(root: Path):
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        # Build-output names are skipped only at the root; anywhere else (blueprints/ included) they are scanned.
        dirnames[:] = [d for d in dirnames if d != ".git" and not (d in ROOT_SKIP_DIRS and Path(dirpath) == root)]
        for f in filenames:
            p = Path(dirpath) / f
            # A worktree's or submodule's .git is a pointer file: git metadata, never published.
            # Skip only that name; other skip-directory names are still scanned as files.
            if f != ".git" and not p.is_symlink():
                yield p


def scan(root: Path) -> list[str]:
    errs: list[str] = []
    for path in sorted(iter_scan_files(root)):
        rel = path.relative_to(root).as_posix()
        data = path.read_bytes()
        if b"\0" in data[:8192]:
            errs.append(f"scan: {rel} is binary; binary files are not allowed, and there is no exception list")
            continue
        text = data.decode("utf-8", errors="replace")
        for n, line in enumerate(text.splitlines(), 1):
            for name, pat in SECRET_PATTERNS.items():
                if pat.search(line):
                    errs.append(f"scan: {rel}:{n} looks like a {name}")
            for m in EMAIL.finditer(line):
                if not SAFE_EMAIL_DOMAINS.search(m.group(1)):
                    errs.append(f"scan: {rel}:{n} contains a non-example email address")
            for m in HOME_PATH.finditer(line):
                if m.group(1).rstrip(".").lower() not in SAFE_HOME_NAMES:
                    errs.append(f"scan: {rel}:{n} contains a personal home-directory path")
            for m in IPV4.finditer(line):
                try:
                    ip = ipaddress.IPv4Address(m.group(1))
                except ValueError:
                    continue
                if not (ip.is_loopback or ip.is_unspecified or ip in PUBLIC_PROBES or any(ip in net for net in DOC_NETS)):
                    errs.append(f"scan: {rel}:{n} contains an IPv4 address")
    return errs


def check_blueprint_files(root: Path) -> list[str]:
    """Every tracked file under blueprints/ is a regular file (Git mode 100644 or 100755): no symlink, no submodule.
    Outside a Git work tree (a copy), the files on disk are checked the same way."""
    base = root / "blueprints"
    if not base.is_dir():
        return []
    errs = []
    if (root / ".git").exists():
        try:
            out = subprocess.run(["git", "-C", str(root), "ls-files", "-s", "-z", "--", "blueprints"],
                                 check=True, capture_output=True, text=True).stdout
        except (OSError, subprocess.CalledProcessError) as exc:
            return [f"blueprints: cannot list tracked files with git: {exc}"]
        for rec in filter(None, out.split("\0")):
            mode, path = rec.split(" ", 1)[0], rec.split("\t", 1)[1]
            if mode not in ("100644", "100755"):
                errs.append(f"blueprints: {path} has Git mode {mode}; only regular files are allowed")
    for dirpath, dirnames, filenames in os.walk(base, followlinks=False):
        for name in dirnames + filenames:
            p = Path(dirpath) / name
            if p.is_symlink() or not (p.is_dir() or p.is_file()):
                errs.append(f"blueprints: {p.relative_to(root).as_posix()} is a link or not a regular file")
    return errs


PACKAGE_FIELDS = {"id": str, "version": str, "path": str, "manifest": str, "manifest_sha256": str,
                  "file_count": int, "archive_root": str}
CORE_FIELDS = {"path": str, "version": str, "sha256": str, "copies": list}


def fields_ok(record, fields: dict) -> bool:
    return isinstance(record, dict) and all(
        isinstance(record.get(k), kind) and not isinstance(record.get(k), bool) for k, kind in fields.items())


def inventory_error(inv: object) -> str | None:
    """None, or why releases.json is unreadable (exit 2): it needs a core and a non-empty list of packages."""
    if not isinstance(inv, dict) or not isinstance(inv.get("packages"), list) or not inv["packages"]:
        return "needs a non-empty list of packages"
    if not all(fields_ok(p, PACKAGE_FIELDS) for p in inv["packages"]):
        return f"every package needs {', '.join(PACKAGE_FIELDS)} of the right type"
    if not fields_ok(inv.get("core"), CORE_FIELDS) or not all(isinstance(c, str) for c in inv["core"]["copies"]):
        return f"core needs {', '.join(CORE_FIELDS)} (copies a list of paths)"
    mods = inv["core"].get("modules", [])
    if not isinstance(mods, list) or not all(isinstance(m, dict) and isinstance(m.get("path"), str) and isinstance(m.get("sha256"), str) for m in mods):
        return "core modules are malformed"
    return None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=Path(__file__).resolve().parent.parent, type=Path)
    ap.add_argument("--skip-scan", action="store_true")
    args = ap.parse_args(argv)
    root = args.root.resolve()
    try:
        inventory = json.loads((root / "releases.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"ERROR: cannot read releases.json: {exc}")
        return 2
    shape = inventory_error(inventory)
    if shape:
        print(f"ERROR: releases.json {shape}")
        return 2

    errors: list[str] = []
    for pkg in inventory["packages"]:
        try:
            pkg_errs = check_package(root, pkg)
        except (OSError, ValueError) as exc:   # one unreadable package fails alone; the others are still checked
            pkg_errs = [f"{pkg['id']} v{pkg['version']}: cannot be checked: {type(exc).__name__}: {exc}"]
        errors += pkg_errs
        if not pkg_errs:
            print(f"PASS {pkg['id']} v{pkg['version']}: {pkg['file_count']} files match {pkg['manifest']}")
    try:
        core_errs = check_core(root, inventory["core"])
    except (OSError, ValueError) as exc:
        core_errs = [f"core: cannot be checked: {type(exc).__name__}: {exc}"]
    errors += core_errs
    if not core_errs:
        print(f"PASS core v{inventory['core']['version']}: canonical hash, {len(inventory['core']['copies'])} bundled copies and {len(inventory['core'].get('modules', []))} module(s) match")
    if (root / "recipes").is_dir():
        recipe_errs = check_recipes(root) + check_sheet_recipes(root) + check_merge_rule(root) + check_versions(root)
        errors += recipe_errs
        if not recipe_errs:
            print("PASS recipes: every header is complete, and draft-only unless checked (fields present, not proof that they are true)")
    write_up_errs = check_write_ups(root)
    errors += write_up_errs
    if not write_up_errs:
        print("PASS write-ups: every write-up.json has its fields and agrees with itself (not proof that it is true)")
    bp_errs = check_blueprint_files(root)
    errors += bp_errs
    if not bp_errs and (root / "blueprints").is_dir():
        print("PASS blueprints: every file is a regular file, no link or submodule")
    if not args.skip_scan:
        scan_errs = scan(root)
        errors += scan_errs
        if not scan_errs:
            print("PASS scan: no credential, email, home-path or IPv4 pattern found (not proof of anonymisation)")

    for e in errors:
        print(f"FAIL {e}")
    print("RESULT", "FAIL" if errors else "PASS", f"({len(errors)} problem(s))")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
