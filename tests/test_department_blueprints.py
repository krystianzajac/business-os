"""Department Blueprints: they validate, stay read-and-draft only, and agree with their team sheet and playbook."""
from __future__ import annotations

import copy
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEPARTMENTS = ROOT / "blueprint-contract" / "departments"
BASE = ROOT / "blueprint-contract" / "examples" / "base.json"
sys.path.insert(0, str(ROOT / "blueprint-contract" / "tools"))
import blueprint  # noqa: E402

LINK = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")


def folders() -> list[Path]:
    return sorted(p for p in DEPARTMENTS.iterdir() if p.is_dir())


def playbook_folder(playbook_id: str) -> Path:
    """Where packages.json says the playbook is, because a candidate moves when it is released."""
    packages = json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["packages"]
    return ROOT / next(p["path"] for p in packages if p["id"] == playbook_id)


def load(folder: Path) -> dict[str, dict]:
    docs = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(folder.glob("*.json"))]
    return {d["metadata"]["name"]: d["spec"] for d in docs}


def section(text: str, heading: str) -> str:
    return text.split(f"\n## {heading}\n", 1)[1].split("\n## ", 1)[0]


def rows(text: str) -> list[list[str]]:
    lines = [x for x in text.splitlines() if x.startswith("|")][2:]
    return [[c.strip() for c in x.strip("|").split("|")] for x in lines]


def unsafe(specs: dict[str, dict]) -> list[str]:
    """What would break the read-and-draft, separate-reviewer design."""
    out = []
    for name, s in specs.items():
        if s["permissions"]["externalWrite"]:
            out.append(f"{name} may write outside")
        out += [f"{name} holds {c}" for c in s["permissions"]["allow"] if blueprint.EFFECTS[c.rsplit(".", 1)[1]] == "write"]
        out += [f"{name} reads secrets" for c in s["permissions"]["allow"] if c.split(".")[0].startswith("secret")]
        if len(s["roles"]) != 1 or s["scope"] != "role":
            out.append(f"{name} holds more than one role")
    reviewers = [n for n, s in specs.items() if s["roles"] == ["reviewer"]]
    if len(reviewers) != 1 or len(specs) < 2:
        return out + ["needs exactly one separate reviewer"]
    reviewer = specs[reviewers[0]]
    for name, s in specs.items():
        if name == reviewers[0]:
            continue
        if set(s["memory"]["write"]) & set(reviewer["memory"]["read"] + reviewer["memory"]["write"]):
            out.append(f"{name} writes memory the reviewer relies on")
        if any("protected" in x for x in s["memory"]["read"]):
            out.append(f"{name} reads protected findings")
    if not any("protected" in x for x in reviewer["memory"]["write"]):
        out.append("the reviewer has no protected route")
    return out


class Departments(unittest.TestCase):
    def test_there_is_at_least_one_department_and_each_has_a_team_sheet(self):
        self.assertTrue(folders())
        for f in folders():
            self.assertTrue((f / "README.md").is_file(), f.name)
            self.assertEqual({p.name for p in f.glob("*.json")}, {f"{n}.blueprint.json" for n in load(f)}, f.name)

    def test_each_department_validates_with_the_example_base(self):
        for f in folders():
            self.assertEqual(blueprint.validate_files([BASE, *sorted(f.glob("*.json"))])[1], [], f.name)

    def test_each_team_reads_and_drafts_only_with_a_separate_reviewer(self):
        for f in folders():
            self.assertEqual(unsafe(load(f)), [], f.name)

    def test_the_safety_check_catches_each_unsafe_change(self):
        for f in folders():
            clean = load(f)
            worker = next(n for n, s in clean.items() if s["roles"] != ["reviewer"])
            reviewer = next(n for n, s in clean.items() if s["roles"] == ["reviewer"])
            breaks = {
                "write": lambda d: d[worker]["permissions"]["allow"].append("identity.update"),
                "external": lambda d: d[worker]["permissions"].__setitem__("externalWrite", True),
                "secrets": lambda d: d[worker]["permissions"]["allow"].append("secrets.read"),
                "merged roles": lambda d: d[worker]["roles"].append("reviewer"),
                "no reviewer": lambda d: d.pop(reviewer),
                "shared memory": lambda d: d[worker]["memory"]["write"].append(d[reviewer]["memory"]["write"][-1]),
                "protected read": lambda d: d[worker]["memory"]["read"].append("x.protected-reviews"),
                "no protected route": lambda d: d[reviewer]["memory"].__setitem__("write", []),
            }
            for what, change in breaks.items():
                changed = copy.deepcopy(clean)
                change(changed)
                self.assertTrue(unsafe(changed), f"{f.name}: {what} was not caught")

    def test_the_sheet_covers_every_route_of_the_playbook_once(self):
        for f in folders():
            playbook = (playbook_folder(f.name) / "ROUTES.md").read_text(encoding="utf-8")
            expected = re.findall(r"^#{2,3} ([A-Z]{1,3}\d{1,2}) ", playbook, flags=re.M)
            sheet = [r[0] for r in rows(section((f / "README.md").read_text(encoding="utf-8"), "Routes"))]
            self.assertTrue(expected)
            self.assertEqual(sheet, expected, f.name)

    def test_the_data_each_route_needs_is_exactly_what_the_workers_may_read(self):
        for f in folders():
            workers = [s for s in load(f).values() if s["roles"] != ["reviewer"]]
            allowed = {c.rsplit(".", 1)[0] for s in workers for c in s["permissions"]["allow"] if c.endswith(".read")}
            table = rows(section((f / "README.md").read_text(encoding="utf-8"), "Routes"))
            self.assertEqual({x.strip() for r in table for x in r[-1].split(",")}, allowed, f.name)

    def test_the_sheet_names_exactly_the_required_tests_of_each_agent(self):
        for f in folders():
            table = rows(section((f / "README.md").read_text(encoding="utf-8"), "Tests that must pass before use"))
            for s in load(f).values():
                role = s["roles"][0].capitalize()
                listed = {r[0].strip("`") for r in table if r[1] in ("All", "Both", role)}
                self.assertEqual(listed, set(s["tests"]), f"{f.name} {role}")

    def test_the_acceptance_cases_named_exist_in_the_playbook(self):
        for f in folders():
            known = (playbook_folder(f.name) / "VALIDATION.md").read_text(encoding="utf-8")
            table = rows(section((f / "README.md").read_text(encoding="utf-8"), "Tests that must pass before use"))
            for r in table:
                for case in re.findall(r"\bA\d\d\b", r[-1]):
                    self.assertRegex(known, rf"(?m)^\| {case} \|", f"{f.name} {r[0]}")

    def test_playbooks_are_registered_and_links_resolve(self):
        ids = {p["id"] for p in json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["packages"]}
        for f in folders():
            for s in load(f).values():
                self.assertLessEqual({p["ref"] for p in s["playbooks"]}, ids)
        for p in DEPARTMENTS.rglob("*.md"):
            for target in LINK.findall(p.read_text(encoding="utf-8")):
                self.assertTrue((p.parent / target).exists(), f"{p.name} -> {target}")


if __name__ == "__main__":
    unittest.main()
