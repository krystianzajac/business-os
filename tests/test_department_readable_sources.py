"""Each role of each department team can read what its team sheet requires it to read: by a capability, or as a declared exhibit."""
from __future__ import annotations

import copy
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEPARTMENTS = ROOT / "blueprint-contract" / "departments"
sys.path.insert(0, str(ROOT / "blueprint-contract" / "tools"))
import blueprint  # noqa: E402

SECTION = "How each source is read"
EXHIBIT_FIELDS = ("exhibit", "from", "revision", "read at", "item", "draft", "route", "activity", "content", "entries left out", "fields withheld")


def folders() -> list[Path]:
    return sorted(p for p in DEPARTMENTS.iterdir() if p.is_dir())


def specs_of(folder: Path) -> dict[str, dict]:
    docs = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(folder.glob("*.json"))]
    return {d["metadata"]["name"]: d["spec"] for d in docs}


def section(text: str, heading: str) -> str:
    return text.split(f"\n## {heading}\n", 1)[1].split("\n## ", 1)[0]


def rows(text: str) -> list[list[str]]:
    lines = [x for x in text.splitlines() if x.startswith("|")][2:]
    return [[c.strip() for c in x.strip("|").split("|")] for x in lines]


def names(cell: str) -> list[str]:
    return re.findall(r"`([^`]+)`", cell)


def reads(spec: dict) -> set[str]:
    return {c for c in spec["permissions"]["allow"] if blueprint.EFFECTS[c.rsplit(".", 1)[1]] == "read"}


BASE = ROOT / "blueprint-contract" / "examples" / "base.json"
DUTIES = ["finance-owner", "carrier", "it-owner", "legal-owner", "exception-reviewer", "board", "independent-person"]


def rendered(blueprint_path: Path, tmp: Path) -> dict:
    """The effective configuration of one department Blueprint, rendered by the contract's own tool from the example Base and an invented overlay and binding."""
    folder = tmp / blueprint_path.stem
    folder.mkdir()
    shutil.copy(BASE, folder / "base.json")
    shutil.copy(blueprint_path, folder / "blueprint.json")
    doc = json.loads(blueprint_path.read_text(encoding="utf-8"))
    name, allow = doc["metadata"]["name"], doc["spec"]["permissions"]["allow"]
    tool = ROOT / "blueprint-contract" / "tools" / "blueprint.py"

    def run(*args):
        done = subprocess.run([sys.executable, "-I", "-B", str(tool), *map(str, args)], capture_output=True, text=True, timeout=120)
        assert done.returncode == 0, done.stdout + done.stderr
        return done.stdout

    digest = next(d["digest"] for d in json.loads(run("manifest", folder / "base.json", folder / "blueprint.json", "--root", folder))["documents"] if d["name"] == name)
    (folder / "overlay.json").write_text(json.dumps({
        "apiVersion": "blueprint/v0alpha1", "kind": "CompanyOverlay", "metadata": {"name": "example-ltd-test", "description": "INVENTED test set-up."},
        "spec": {"blueprintRef": f"{name}@0.1.0", "entity": {"legalName": "Example Ltd"}, "jurisdiction": "GB",
                 "accountable": [{"duty": d, "personRef": f"person://example-ltd/{d}"} for d in DUTIES],
                 "systems": [{"id": s, "kind": "records", "endpointRef": f"system://example-ltd/{s}"} for s in sorted({c.rsplit('.', 1)[0] for c in allow})],
                 "permissions": {"allow": allow, "externalWrite": False}, "credentialRefs": [],
                 "budgets": [{"ref": doc["spec"]["budgetRef"], "cap": 10, "currency": "GBP", "period": "month"}]}}), encoding="utf-8")
    (folder / "binding.json").write_text(json.dumps({
        "apiVersion": "blueprint/v0alpha1", "kind": "InstanceBinding", "metadata": {"name": f"example-ltd-test-{name}", "description": "INVENTED."},
        "spec": {"blueprintRef": f"{name}@{digest}", "company": "example-ltd-test", "identityRef": f"identity://example-ltd/{name}/instance-0001",
                 "secretRefs": [], "mode": "test"}}), encoding="utf-8")
    run("render", folder, "--out", folder / "rendered.json")
    return json.loads((folder / "rendered.json").read_text(encoding="utf-8"))


def delivered(folder: Path, blueprint_path: Path, tmp: Path) -> str:
    """The text that a role really receives: the rendered start text, or, where the Blueprint has none, the sheet's own block for that role."""
    config = rendered(blueprint_path, tmp)
    if config.get("startText"):
        return "\n".join(config["startText"])
    role = config["roles"][0].capitalize()
    found = re.findall(rf"^### {role}\n\n```text\n(.*?)\n```$", (folder / "README.md").read_text(encoding="utf-8"), flags=re.M | re.S)
    if len(found) != 1:
        raise AssertionError(f"{folder.name}: {len(found)} start texts for {role}")
    return found[0]


def exhibit_rule_missing(text: str, reviewer: bool) -> list[str]:
    """What the delivered text of a role must say about exhibits, as departments/README.md has it."""
    must = ['marks `exhibit`', "named exhibit", "word for word", "only its name and revision go there", "no act may rely" if not reviewer else "CANNOT VERIFY"]
    if reviewer:
        must += ["`complete:`", "all entries for SCOPE", "`Person checks: NAME: what`", "revision R", "voids the review", "never PASS"]
    else:
        must += ['"Not done"']
    return [m for m in must if m not in text]


def approving_duties(sheet: str, route: str) -> list[str]:
    """The duties whose holders approve a draft of this route, from the sheet's table "Who approves": the rows for "A draft and its review" and every row whose kind
    names the route in its closing brackets, in the table's order, each duty once. A rehearsal takes its approvers from here, never from its own list."""
    found: list[str] = []
    for r in rows(section(sheet, "Who approves")):
        bracket = re.search(r"\(([^)]*)\)[^()]*$", r[1])
        if r[1] == "A draft and its review" or (bracket and route in [x.strip() for x in bracket[1].split(",")]):
            found += [d for d in names(r[2]) if d not in found]
    return found


def cited_rule_missing(text: str, reviewer: bool) -> list[str]:
    """What the delivered text of a role must say about the list of the sources a draft cites, as departments/README.md has it."""
    must = ["`cited list`"]
    if reviewer:
        must += ["`<<cited list ID>>`", "`<<end cited list>>`", "cited and not listed", "listed and not cited", "`Source LISTNAME: revision L`", "never PASS", "`a person checks: WHAT`",
                 "the result is CANNOT VERIFY", "is a FAIL (a real contradiction)", "stands for both"]
    else:
        must += ["`Sources cited (N): NAME, NAME`", "carrier makes the list", "missing from the line"]
    return [m for m in must if m not in text]


def cited_sheets() -> list[Path]:
    """The teams whose sheet marks a source `cited list`."""
    return [f for f in folders() if any(names(w) == ["cited list"] for _, w, _, _ in parse(load(f)[0])["table"])]


def number_rule_missing(text: str, reviewer: bool) -> list[str]:
    """What the delivered text of a role must say about the number a limit applies to, and (for a reviewer) about every line that the approval form demands of a review."""
    if not reviewer:
        must = ["`amount` or `count`", "a field of its own", "the number in the field is the one the text states"]
    else:
        must = ["`ID FINGERPRINT RESULT`", "`Source NAME: revision R`", "each once", "`Person checks: NAME: what`", "`Amount checked: N` or `Count checked: N`",
                "a field that differs from the text is a FAIL", "only for a number the draft names"]
    return [m for m in must if m not in text]


def parse(sheet: str) -> dict:
    """What the sheet says, as data: the routes' systems, what each route relies on, and how each source is read."""
    routes = [(r[0], [x.strip() for x in r[-1].split(",")]) for r in rows(section(sheet, "Routes"))]
    relies = rows(section(sheet, "What each route relies on"))
    draft = {n for r in relies for n in names(r[1])}
    every = draft | {n for r in relies for n in names(r[2])}
    table = [(names(r[0]), r[1], r[2], r[3]) for r in rows(section(sheet, SECTION))]
    return {"routes": routes, "draft": draft, "act_only": every - draft, "table": table,
            "rows": [(r[0], names(r[1]), names(r[2])) for r in relies]}


def problems(sheet: str, specs: dict[str, dict]) -> list[str]:
    """Every source or system that an agent is required to read and has no way to: neither a capability it holds nor an exhibit."""
    found: list[str] = []
    data = parse(sheet)
    reviewer = next(n for n, s in specs.items() if s["roles"] == ["reviewer"])
    worker = next(n for n in specs if n != reviewer)
    held = {"worker": reads(specs[worker]), "reviewer": reads(specs[reviewer])}
    domains = {d for _, ds in data["routes"] for d in ds}
    keys = [k for ks, *_ in data["table"] for k in ks]
    for k in sorted({k for k in keys if keys.count(k) > 1}):
        found.append(f"{k} has more than one row")
    for k in sorted(set(keys) - data["draft"] - data["act_only"] - domains):
        found.append(f"{k} is in the table but not a source or a system of any route")
    by_key = {k: (w, r) for ks, w, r, _ in data["table"] for k in ks}
    holds = {k: h for ks, _, _, h in data["table"] for k in ks}

    def check(key: str, who: str, cell: str, kind: str) -> None:
        words = names(cell)
        if kind == "act only":
            if cell.strip() != "act only":
                found.append(f"{key}: only the act relies on it, so {who} reads it by `act only`, not {cell!r}")
            return
        if cell.strip() == "act only" or not cell.strip():
            found.append(f"{key}: {who} has no way to read it")
        elif words == ["exhibit"]:
            return
        elif words == ["cited list"] and kind in ("source", "domain"):
            return
        elif cell.strip() == "route data":
            found.append(f"{key}: `route data` stands for no record: the sources a draft cites are a `cited list`")
        elif not words:
            found.append(f"{key}: {who} has an unreadable cell {cell!r}")
        else:
            for c in words:
                if c == "exhibit" or "." not in c:
                    found.append(f"{key}: {who} cell {cell!r} mixes an exhibit or a word with capabilities")
                elif blueprint.EFFECTS.get(c.rsplit(".", 1)[1]) != "read":
                    found.append(f"{key}: {who} is given {c}, which is not a read")
                elif c not in held[who]:
                    found.append(f"{key}: {who} has no capability {c}")

    for key in sorted(data["draft"]):
        if key not in by_key:
            found.append(f"{key}: a draft relies on it, and the table has no row")
            continue
        for who, cell in zip(("worker", "reviewer"), by_key[key]):
            check(key, who, cell, "source")
    for key in sorted(data["act_only"]):
        if key not in by_key:
            found.append(f"{key}: the act relies on it, and the table has no row")
            continue
        for who, cell in zip(("worker", "reviewer"), by_key[key]):
            check(key, who, cell, "act only")
    for k, (w, r) in sorted(by_key.items()):
        if "`cited list`" in (w.strip(), r.strip()) and w.strip() != r.strip():
            found.append(f"{k}: a `cited list` is the same for both agents")
        if "`cited list`" in (w.strip(), r.strip()) and not re.search(r"the reviewer reads each entry: (?:own access or exhibit|exhibit); entries come from: [^;]+; an exhibit holds: \S", holds[k]):
            found.append(f"{k}: a `cited list` row does not say what its entries are")
    for k, (w, r) in sorted(by_key.items()):
        if "`exhibit`" in (w.strip(), r.strip()) and (len(holds[k].split()) < 3 or holds[k].strip() == "-"):
            found.append(f"{k}: an exhibit is marked, and the row does not say what it contains")
    for k, h in sorted(holds.items()):
        if "a person checks" in h:
            if not re.search(r"a person checks:\s*\S", h):
                found.append(f"{k}: `a person checks` says nothing about what")
            if by_key[k][1].strip() not in ("`exhibit`", "`cited list`"):
                found.append(f"{k}: `a person checks` stands on a row that is not an exhibit or a cited list for the reviewer")
    for k, h in sorted(holds.items()):  # a list is given as its entries: whoever checks membership needs them, so a revision alone does not stand for it
        if re.search(r"\bor (?:its|the list's|the) revision\b", h):
            found.append(f"{k}: an exhibit may not give a revision in place of the entries")
    checks = person_checks(sheet)
    seen_records = person_records(sheet)
    for source in sorted(checks):  # a person's part names the record that the person looks at: its revision is what the approver confirms
        if source not in seen_records:
            found.append(f"{source}: `a person checks` does not name the record that the person looks at (\"the person looks at the record `NAME`\")")
    for source in sorted(set(seen_records) - set(checks)):
        found.append(f"{source}: names a record that the person looks at, and no part that a person checks")
    complete = completeness(sheet)
    for source in sorted(complete):
        if not re.match(r"complete: all \S", holds[source]):
            found.append(f"{source}: `complete:` must say 'all' of what, as the departments README does")
    for label, draft_names, act_names in data["rows"]:
        route = label.split(",")[0].strip()
        listed = {d for r, ds in data["routes"] if r == route for d in ds}
        for source in sorted(checks):
            if (source in listed or source in draft_names or source in act_names) and source not in draft_names:
                found.append(f"{label}: {source} is a person's check on this route and is not in 'The draft relies on'")
            if source in draft_names and source not in act_names:
                found.append(f"{label}: {source} is a person's check, and the act does not rely on it")
    for d in sorted(domains):
        if f"{d}.read" not in held["worker"]:
            found.append(f"{d}: a route lists it and the worker cannot read it: no {d}.read")
        if f"{d}.read" in held["reviewer"]:
            continue
        if d not in by_key:
            found.append(f"{d}: a route lists it, and the reviewer has neither {d}.read nor a row")
        else:
            check(d, "reviewer", by_key[d][1], "domain")
            if by_key[d][1].strip() not in ("`exhibit`", "`cited list`"):
                found.append(f"{d}: the reviewer does not hold {d}.read, so its cell must be `exhibit` or a `cited list` of exhibits")
    return found


def person_checks(sheet: str) -> dict[str, str]:
    """The parts that the sheet withholds from the reviewer, as {source: what}: the words after `a person checks:` in the table's last column."""
    found = {}
    for ks, _, _, holds in parse(sheet)["table"]:
        marked = re.search(r"a person checks:\s*(\S.*)$", holds)
        if marked:
            found.update({k: marked[1].strip() for k in ks})
    return found


def person_records(sheet: str) -> dict[str, str]:
    """The record that the person looks at for each part that only a person checks, as {source: record}: the name after "the person looks at the record" in the table's last column."""
    found = {}
    for ks, _, _, holds in parse(sheet)["table"]:
        marked = re.search(r"the person looks at the record `([^`]+)`", holds)
        if marked:
            found.update({k: marked[1] for k in ks})
    return found


def completeness(sheet: str) -> dict[str, str]:
    """The exhibits that are meant to prove that nothing is missing, as {source: what}: the rows whose last column opens with `complete:`."""
    return {k: h for ks, _, _, h in parse(sheet)["table"] if h.startswith("complete:") for k in ks}


def pairs(sheet: str, specs: dict[str, dict]) -> tuple[int, int]:
    """(pairs of a source or system with an agent, how many of them are read by an exhibit)."""
    data = parse(sheet)
    domains = {d for _, ds in data["routes"] for d in ds}
    by_key = {k: (w, r) for ks, w, r, _ in data["table"] for k in ks}
    total = exhibits = 0
    for key in data["draft"] | {d for d in domains if d in by_key}:
        for cell in by_key[key]:
            total += 1
            exhibits += names(cell) == ["exhibit"]
    return total, exhibits


def load(folder: Path) -> tuple[str, dict[str, dict]]:
    return (folder / "README.md").read_text(encoding="utf-8"), specs_of(folder)


class ReadableSources(unittest.TestCase):
    def test_every_team_has_the_section_and_a_source_to_read(self):
        for f in folders():
            sheet, _ = load(f)
            self.assertIn(f"\n## {SECTION}\n", sheet, f.name)
            self.assertTrue(parse(sheet)["draft"], f.name)

    def test_each_role_can_read_every_source_its_sheet_requires(self):
        for f in folders():
            self.assertEqual(problems(*load(f)), [], f.name)

    def test_the_rule_is_written_once_and_names_every_exhibit_field(self):
        text = (DEPARTMENTS / "README.md").read_text(encoding="utf-8")
        part = text.split("\n## Reading what a route relies on\n", 1)[1]
        for field in EXHIBIT_FIELDS:
            self.assertIn(f"| `{field}` |", part)
        self.assertIn("CANNOT VERIFY", part)
        for f in folders():
            sheet, _ = load(f)
            self.assertIn("(../README.md#reading-what-a-route-relies-on)", section(sheet, SECTION), f.name)
            self.assertNotIn("`read at`", sheet, f.name)  # the mechanism is not copied into a sheet

    def test_the_check_fails_when_a_capability_is_removed(self):
        for f in folders():
            sheet, specs = load(f)
            reviewer = next(n for n, s in specs.items() if s["roles"] == ["reviewer"])
            worker = next(n for n in specs if n != reviewer)
            for who, name in (("worker", worker), ("reviewer", reviewer)):
                cells = {c for ks, w, r, _ in parse(sheet)["table"] for c in names(w if who == "worker" else r) if c.endswith(".read")}
                cells |= {f"{d}.read" for _, ds in parse(sheet)["routes"] for d in ds}
                self.assertTrue(cells, f"{f.name} {who}")
                for cap in sorted(cells & set(specs[name]["permissions"]["allow"])):
                    changed = copy.deepcopy(specs)
                    changed[name]["permissions"]["allow"].remove(cap)
                    self.assertTrue(any(cap in p for p in problems(sheet, changed)), f"{f.name} {who} {cap}")

    def test_the_check_fails_when_an_exhibit_is_removed(self):
        for f in folders():
            sheet, specs = load(f)
            lines = sheet.splitlines()
            marked = [i for i, x in enumerate(lines) if x.startswith("|") and x.count("`exhibit`") == 2]
            self.assertTrue(marked, f.name)
            for i in marked:
                changed = "\n".join(lines[:i] + lines[i + 1:])
                lost = names(lines[i].split("|")[1])
                self.assertTrue(any(k in p for k in lost for p in problems(changed, specs)), f"{f.name} {lost}")
            # an exhibit that is only a word, with nothing behind the cell, counts for nothing
            i = marked[0]
            blank = "\n".join(lines[:i] + [re.sub(r"`exhibit`", "", lines[i])] + lines[i + 1:])
            self.assertTrue(problems(blank, specs), f.name)

    def test_the_check_fails_when_an_exhibit_row_does_not_say_what_it_contains(self):
        for f in folders():
            sheet, specs = load(f)
            exhibit_rows = [x for x in section(sheet, SECTION).splitlines() if x.startswith("| `") and "`exhibit`" in x]
            self.assertTrue(exhibit_rows, f.name)
            for row in exhibit_rows:
                cells = row.split("|")
                for empty in (" - ", "  ", " everything "):
                    changed = sheet.replace(row, "|".join(cells[:4] + [empty] + cells[5:]), 1)
                    self.assertTrue(any(names(cells[1])[0] in p and "contains" in p for p in problems(changed, specs)), f"{f.name} {cells[1]} {empty!r}")

    def test_the_parts_withheld_from_the_reviewer_are_named_and_checked(self):
        found = {f.name: person_checks(load(f)[0]) for f in folders()}
        self.assertTrue(any(found.values()))
        for f in folders():
            sheet, specs = load(f)
            for source, what in person_checks(sheet).items():
                self.assertTrue(what, f.name)
                row = next(x for x in section(sheet, SECTION).splitlines() if x.startswith("| `") and names(x.split("|")[1]) == [source])
                for broken in (row.replace("a person checks:", "a person checks"), row.replace("a person checks: " + what, "")):
                    changed = sheet.replace(row, broken, 1)
                    self.assertTrue(problems(changed, specs) or person_checks(changed).get(source) != what, f"{f.name} {source}")
                cells = row.split("|")
                plain = sheet.replace(row, "|".join(cells[:3] + [" `ledger.read` "] + cells[4:]), 1)
                self.assertTrue(any("a person checks" in p for p in problems(plain, specs)), f"{f.name} {source}")

    def test_every_role_is_given_the_exhibit_rule_in_the_text_it_really_receives(self):
        with tempfile.TemporaryDirectory(prefix="delivered-") as tmp:
            roles = 0
            for f in folders():
                for path in sorted(f.glob("*.blueprint.json")):
                    spec = json.loads(path.read_text(encoding="utf-8"))["spec"]
                    reviewer = spec["roles"] == ["reviewer"]
                    text = delivered(f, path, Path(tmp))
                    self.assertEqual(exhibit_rule_missing(text, reviewer), [], f"{f.name} {spec['roles'][0]}")
                    lines = text.split("\n")
                    self.assertTrue(len(lines) <= 40 and all(0 < len(x) <= 1000 for x in lines), f"{f.name} {spec['roles'][0]}")
                    # the check is real: a text without the rule, or without one of its parts, is refused
                    self.assertTrue(exhibit_rule_missing(text.replace("exhibit", "document"), reviewer), f"{f.name} {spec['roles'][0]}")
                    for part in ("only its name and revision go there", "word for word"):
                        self.assertTrue(exhibit_rule_missing(text.replace(part, "x"), reviewer), part)
                    roles += 1
            self.assertEqual(roles, 22)

    def test_every_role_is_told_how_a_number_is_named_and_the_reviewer_every_line_the_form_demands(self):
        sys.path.insert(0, str(ROOT / "blueprint-contract" / "tools"))
        import prepare_approval as form  # the form's own patterns: the lines the instruction names must be lines it reads
        self.assertTrue(form.RECORDED.search("Source NAME: revision R") and form.PERSON.search("Person checks: NAME: what"))
        with tempfile.TemporaryDirectory(prefix="delivered-") as tmp:
            roles = 0
            for f in folders():
                for path in sorted(f.glob("*.blueprint.json")):
                    spec = json.loads(path.read_text(encoding="utf-8"))["spec"]
                    reviewer = spec["roles"] == ["reviewer"]
                    text = delivered(f, path, Path(tmp))
                    self.assertEqual(number_rule_missing(text, reviewer), [], f"{f.name} {spec['roles'][0]}")
                    lines = text.split("\n")
                    self.assertTrue(len(lines) <= 40 and all(0 < len(x) <= 1000 for x in lines), f"{f.name} {spec['roles'][0]}")
                    # the check is real: without the sentence, or without one of its parts, it refuses
                    for part in number_rule_missing("", reviewer):
                        self.assertTrue(number_rule_missing(text.replace(part, "x"), reviewer), part)
                    roles += 1
            self.assertEqual(roles, 22)

    def test_the_sources_a_draft_cites_are_a_cited_list_in_every_sheet_that_has_them(self):
        found = {f.name for f in cited_sheets()}
        self.assertEqual(found, {"executive-management", "hardware-firmware", "it-cybersecurity", "product-management", "project-management"})
        for f in folders():
            self.assertNotIn("route data", "\n".join(x for x in section(load(f)[0], SECTION).splitlines() if x.startswith("|")), f.name)  # no collective source is left without a record

    def test_the_check_fails_for_a_collective_source_with_no_record_and_for_a_list_read_two_ways(self):
        for f in cited_sheets():
            sheet, specs = load(f)
            row = next(x for x in section(sheet, SECTION).splitlines() if x.startswith("| `") and names(x.split("|")[2]) == ["cited list"])
            cells = row.split("|")
            self.assertEqual(problems(sheet, specs), [], f.name)
            old = sheet.replace(row, "|".join(cells[:2] + [" route data ", " route data "] + cells[4:]), 1)
            self.assertTrue(any("stands for no record" in p for p in problems(old, specs)), f.name)
            split = sheet.replace(row, "|".join(cells[:3] + [" `exhibit` "] + cells[4:]), 1)
            self.assertTrue(any("same for both" in p for p in problems(split, specs)), f.name)
            bare = sheet.replace(row, "|".join(cells[:4] + [" - "] + cells[5:]), 1)
            self.assertTrue(any("does not say what its entries are" in p for p in problems(bare, specs)), f.name)

    def test_every_person_check_names_the_record_the_person_looks_at(self):
        total = 0
        for f in folders():
            sheet, specs = load(f)
            for source, what in person_checks(sheet).items():
                total += 1
                self.assertIn(source, person_records(sheet), f.name)
                row = next(x for x in section(sheet, SECTION).splitlines() if x.startswith("| `") and names(x.split("|")[1]) == [source])
                changed = sheet.replace(row, re.sub(r"the person looks at the record `[^`]+`; ", "", row), 1)
                self.assertTrue(any(source in p and "does not name the record" in p for p in problems(changed, specs)), f"{f.name} {source}")
        self.assertEqual(total, 7)

    def test_the_approving_duties_come_from_the_sheet_by_a_program(self):
        project, it, finance = (load(DEPARTMENTS / t)[0] for t in ("project-management", "it-cybersecurity", "finance"))
        self.assertEqual(approving_duties(project, "PM01"), ["pm-owner", "sponsor"])  # the draft and its review, and the charter
        self.assertEqual(approving_duties(project, "PM06"), ["pm-owner"])
        self.assertEqual(approving_duties(it, "IT06"), ["security-owner"])
        self.assertEqual(approving_duties(finance, "R01"), ["finance-owner"])
        self.assertEqual(approving_duties(finance, "R02"), ["finance-owner", "legal-owner"])
        self.assertEqual(approving_duties(project, "NOPE"), ["pm-owner"])

    def test_the_rule_for_the_cited_list_is_written_once_and_each_sheet_refers_to_it(self):
        text = (DEPARTMENTS / "README.md").read_text(encoding="utf-8")
        part = text.split("\n### The sources the draft cites\n", 1)[1].split("\n## ", 1)[0].split("\n### ", 1)[0]
        for needed in ("`Sources cited (N): NAME, NAME`", "cited_sources.py", "<<cited list ID>>", "<<end cited list>>", "`source_changed`", "`source_unreadable`", "`approval_mismatch`",
                       "cited and not listed", "listed and not cited", "`--cited-list`", "`Source LISTNAME: revision L`", "a person checks"):
            self.assertIn(needed, part)
        for f in cited_sheets():
            sheet = load(f)[0]
            self.assertIn("(../README.md#the-sources-the-draft-cites)", section(sheet, SECTION), f.name)
            prose = re.sub(r"```text\n.*?\n```", "", sheet, flags=re.S)  # a sheet that holds its start texts has the rule there, as the roles are told it
            self.assertNotIn("<<cited list", prose, f.name)  # the mechanism is not copied into a sheet
            self.assertNotIn("Sources cited (", prose, f.name)

    def test_every_role_of_a_team_with_a_cited_list_is_told_how_to_cite_and_how_to_check_it(self):
        with tempfile.TemporaryDirectory(prefix="delivered-") as tmp:
            roles = 0
            for f in cited_sheets():
                for path in sorted(f.glob("*.blueprint.json")):
                    spec = json.loads(path.read_text(encoding="utf-8"))["spec"]
                    reviewer = spec["roles"] == ["reviewer"]
                    text = delivered(f, path, Path(tmp))
                    self.assertEqual(cited_rule_missing(text, reviewer), [], f"{f.name} {spec['roles'][0]}")
                    lines = text.split("\n")
                    self.assertTrue(len(lines) <= 40 and all(0 < len(x) <= 1000 for x in lines), f"{f.name} {spec['roles'][0]}")
                    for part in cited_rule_missing("", reviewer):  # the check is real: without the sentence, or one of its parts, it refuses
                        self.assertTrue(cited_rule_missing(text.replace(part, "x"), reviewer), part)
                    roles += 1
            self.assertEqual(roles, 10)

    def test_a_person_check_source_is_in_the_draft_column_of_every_row_that_lists_it(self):
        found = 0
        for f in folders():
            sheet, specs = load(f)
            for source in person_checks(sheet):
                for label, draft_names, act_names in parse(sheet)["rows"]:
                    route = label.split(",")[0].strip()
                    if source in {d for r, ds in parse(sheet)["routes"] if r == route for d in ds} or source in draft_names:
                        found += 1
                        cell = next(x for x in section(sheet, "What each route relies on").splitlines() if x.startswith(f"| {label} |"))
                        for column in (2, 3):  # take it out of the draft column, or out of the act column: either is found
                            parts = cell.split("|")
                            parts[column] = parts[column].replace(f", `{source}`", "").replace(f"`{source}`, ", "").replace(f"`{source}`", "its own evidence only")
                            changed = sheet.replace(cell, "|".join(parts), 1)
                            self.assertTrue(any(source in p for p in problems(changed, specs)), f"{f.name} {label} column {column}")
        self.assertGreaterEqual(found, 11)

    def test_a_list_is_never_given_as_its_revision_alone(self):
        for f in folders():
            sheet, specs = load(f)
            for source in completeness(sheet):
                row = next(x for x in section(sheet, SECTION).splitlines() if x.startswith("| `") and names(x.split("|")[1]) == [source])
                cells = row.split("|")
                changed = sheet.replace(row, "|".join(cells[:4] + [cells[4].rstrip() + ", or its revision "] + cells[5:]), 1)
                self.assertTrue(any(source in p and "revision" in p for p in problems(changed, specs)), f"{f.name} {source}")

    def test_a_completeness_exhibit_must_say_all_of_what(self):
        for f in folders():
            sheet, specs = load(f)
            marked = completeness(sheet)
            for source, text in marked.items():
                changed = sheet.replace("| " + text + " |", "| complete: some of it |", 1)
                self.assertTrue(any(source in p and "complete" in p for p in problems(changed, specs)), f"{f.name} {source}")
        self.assertTrue(any(completeness(load(f)[0]) for f in folders()))

    def test_the_check_fails_for_a_new_source_in_a_table(self):
        for f in folders():
            sheet, specs = load(f)
            relies = section(sheet, "What each route relies on")
            first = next(x for x in relies.splitlines() if x.startswith("| ") and "`" in x)
            cells = first.split("|")
            for column, kind in ((2, "draft"), (3, "act")):
                if kind == "act" and "`" not in cells[column]:
                    continue
                edited = "|".join(cells[:column] + [cells[column].rstrip() + ", `new-source` "] + cells[column + 1:])
                changed = sheet.replace(first, edited, 1)
                self.assertTrue(any("new-source" in p for p in problems(changed, specs)), f"{f.name} {kind}")
            self.assertFalse(any("new-source" in p for p in problems(sheet, specs)), f.name)

    def test_the_check_fails_for_a_new_system_in_a_route(self):
        for f in folders():
            sheet, specs = load(f)
            first = next(x for x in section(sheet, "Routes").splitlines() if x.startswith("| ") and not x.startswith("| Route"))
            changed = sheet.replace(first, first.rstrip().rstrip("|").rstrip() + ", new-system |", 1)
            self.assertTrue(any("new-system" in p for p in problems(changed, specs)), f.name)

    def test_the_check_fails_when_a_write_stands_in_for_a_read_or_a_draft_source_is_act_only(self):
        for f in folders():
            sheet, specs = load(f)
            row = next(x for x in section(sheet, SECTION).splitlines() if x.startswith("| `") and "act only" not in x)
            cells = row.split("|")
            changed = sheet.replace(row, "|".join(cells[:3] + [" `x.update` "] + cells[4:]), 1)
            self.assertTrue(any("x.update" in p for p in problems(changed, specs)), f.name)
            changed = sheet.replace(row, "|".join(cells[:3] + [" act only "] + cells[4:]), 1)
            self.assertTrue(any(names(cells[1])[0] in p for p in problems(changed, specs)), f.name)
            act = next(x for x in section(sheet, SECTION).splitlines() if "| act only | act only |" in x or x.endswith("act only | act only |"))
            changed = sheet.replace(act, act.replace("act only", "`exhibit`", 1), 1)
            self.assertTrue(problems(changed, specs), f.name)


if __name__ == "__main__":
    unittest.main()
