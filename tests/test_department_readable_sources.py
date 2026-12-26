"""Each role of each department team can read what its team sheet requires it to read: by a capability, or as a declared exhibit."""
from __future__ import annotations

import copy
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEPARTMENTS = ROOT / "blueprint-contract" / "departments"
sys.path.insert(0, str(ROOT / "blueprint-contract" / "tools"))
import blueprint  # noqa: E402

SECTION = "How each source is read"
EXHIBIT_FIELDS = ("exhibit", "from", "revision", "read at", "item", "draft", "route", "activity", "content", "left out")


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


def parse(sheet: str) -> dict:
    """What the sheet says, as data: the routes' systems, what each route relies on, and how each source is read."""
    routes = [(r[0], [x.strip() for x in r[-1].split(",")]) for r in rows(section(sheet, "Routes"))]
    relies = rows(section(sheet, "What each route relies on"))
    draft = {n for r in relies for n in names(r[1])}
    every = draft | {n for r in relies for n in names(r[2])}
    table = [(names(r[0]), r[1], r[2], r[3]) for r in rows(section(sheet, SECTION))]
    return {"routes": routes, "draft": draft, "act_only": every - draft, "table": table}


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
        elif cell.strip() == "route data" and kind == "source":
            return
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
        if "`exhibit`" in (w.strip(), r.strip()) and (len(holds[k].split()) < 3 or holds[k].strip() == "-"):
            found.append(f"{k}: an exhibit is marked, and the row does not say what it contains")
    for k, h in sorted(holds.items()):
        if "a person checks" in h:
            if not re.search(r"a person checks:\s*\S", h):
                found.append(f"{k}: `a person checks` says nothing about what")
            if by_key[k][1].strip() != "`exhibit`":
                found.append(f"{k}: `a person checks` stands on a row that is not an exhibit for the reviewer")
    for d in sorted(domains):
        if f"{d}.read" not in held["worker"]:
            found.append(f"{d}: a route lists it and the worker cannot read it: no {d}.read")
        if f"{d}.read" in held["reviewer"]:
            continue
        if d not in by_key:
            found.append(f"{d}: a route lists it, and the reviewer has neither {d}.read nor a row")
        else:
            check(d, "reviewer", by_key[d][1], "domain")
            if by_key[d][1].strip() != "`exhibit`":
                found.append(f"{d}: the reviewer does not hold {d}.read, so its cell must be `exhibit`")
    return found


def person_checks(sheet: str) -> dict[str, str]:
    """The parts that the sheet withholds from the reviewer, as {source: what}: the words after `a person checks:` in the table's last column."""
    found = {}
    for ks, _, _, holds in parse(sheet)["table"]:
        marked = re.search(r"a person checks:\s*(\S.*)$", holds)
        if marked:
            found.update({k: marked[1].strip() for k in ks})
    return found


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

    def test_every_reviewer_start_text_says_how_a_withheld_part_is_named(self):
        for f in folders():
            sheet, _ = load(f)
            if "\n## What each agent is told at the start\n" not in sheet:
                continue
            reviewer = re.search(r"^### Reviewer\n\n```text\n(.*?)\n```$", sheet, flags=re.M | re.S)[1]
            self.assertIn("`Person checks: SOURCE: what`", reviewer, f.name)
            self.assertIn("never claim to have checked it", reviewer, f.name)
            self.assertNotIn("for a person to check", reviewer, f.name)  # the earlier wording, which made such an item CANNOT VERIFY for good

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
