"""A pin names files that are what it says, and a row of the comparison names places that are there."""
import hashlib
import re
import shutil
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "https://github.com/krystianzajac/business-os/blob/main/"
RECONCILED = {"Code health and maintenance": "playbooks/code-health", "Product management": "playbooks/product-management",
              "Hardware and firmware": "playbooks/hardware-firmware"}
PINNED = re.compile(r"^- Pinned file: .*\(\[[^\]]*\]\(" + re.escape(REPO) + r"([^)]+)\).*\n- SHA-256: ([0-9a-f]{64})$", re.M)
CANONICAL = ["core/COMMON_ARCHITECTURE.md", "core/DURABLE_MEMORY.md", "core/STOPS_AND_GATES.md"]
PLACE = re.compile(r"([A-Za-z0-9_/.-]+\.md):([0-9]+)")


def pin_problems(root: Path, folder: str) -> list[str]:
    text = (root / folder / "COMMON_PIN.md").read_text(encoding="utf-8")
    pins = PINNED.findall(text)
    problems = [] if pins and len(pins) == text.count("Pinned file:") == text.count("SHA-256: ") else ["a pin is not a file with its digest"]
    if folder in RECONCILED.values() and sorted(n for n, _ in pins) != CANONICAL:
        problems.append(f"{folder}: the three canonical files are not each pinned exactly once")
    for name, digest in pins:
        f = root / name
        if not f.is_file() or hashlib.sha256(f.read_bytes()).hexdigest() != digest:
            problems.append(f"{folder}: {name} is not the pinned file")
    first = (root / folder / "START_HERE.md").read_text(encoding="utf-8")
    if pins and f"`{pins[0][1]}`" not in first:
        problems.append(f"{folder}: START_HERE.md states another contract")
    return problems


def table_rows(root: Path) -> list[tuple[str, str]]:
    """(playbook folder, the "Where" cell) of every row of the tables of the reconciled playbooks."""
    rows, folder = [], None
    for line in (root / "COMPATIBILITY_MATRIX.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            folder = next((f for n, f in RECONCILED.items() if line.startswith(f"### {n}: ")), None)
        elif folder and line.startswith("|") and not line.startswith(("| Rule |", "|---")):
            rows.append((folder, line.split("|")[2].strip()))
    return rows


def row_problems(root: Path) -> list[str]:
    rows, problems = table_rows(root), []
    problems += [f"no row for {f}" for f in RECONCILED.values() if f not in {r[0] for r in rows}]
    for folder, cell in rows:
        for place in cell.split(", "):
            m = PLACE.fullmatch(place)
            if not m:
                problems.append(f"{folder}: '{place}' is not FILE:LINE")
                continue
            f = root / folder / m[1]
            lines = f.read_text(encoding="utf-8").splitlines() if f.is_file() else []
            if not 0 < int(m[2]) <= len(lines) or not lines[int(m[2]) - 1].strip():
                problems.append(f"{folder}: {place} is not there")
    return problems


class Pins(unittest.TestCase):
    def test_every_pin_is_the_file_it_names(self):
        folders = sorted(p.parent.relative_to(ROOT).as_posix() for p in ROOT.glob("*/*/COMMON_PIN.md"))
        self.assertLessEqual(set(RECONCILED.values()), set(folders))
        for folder in folders:
            with self.subTest(folder=folder):
                self.assertEqual(pin_problems(ROOT, folder), [])

    def test_every_row_names_places_that_are_there(self):
        self.assertEqual(row_problems(ROOT), [])


class Refused(unittest.TestCase):
    FOLDER = "playbooks/code-health"

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="pins-"))
        self.addCleanup(shutil.rmtree, self.tmp)
        for folder in RECONCILED.values():
            shutil.copytree(ROOT / folder, self.tmp / folder)
        shutil.copytree(ROOT / "core", self.tmp / "core")
        shutil.copy2(ROOT / "COMPATIBILITY_MATRIX.md", self.tmp)

    def change(self, name, old, new):
        f = self.tmp / name
        text = f.read_text(encoding="utf-8")
        self.assertIn(old, text)
        f.write_text(text.replace(old, new, 1), encoding="utf-8")

    def test_the_copy_starts_clean(self):
        self.assertEqual(pin_problems(self.tmp, self.FOLDER) + row_problems(self.tmp), [])

    def test_a_changed_contract_or_module_is_refused(self):
        for name in ("core/COMMON_ARCHITECTURE.md", "core/DURABLE_MEMORY.md", "core/STOPS_AND_GATES.md"):
            with self.subTest(name=name):
                before = (self.tmp / name).read_bytes()
                (self.tmp / name).write_bytes(before + b"\n")
                self.assertTrue(pin_problems(self.tmp, self.FOLDER))
                (self.tmp / name).write_bytes(before)

    def test_a_pinned_file_that_is_missing_is_refused(self):
        (self.tmp / "core/STOPS_AND_GATES.md").unlink()
        self.assertTrue(pin_problems(self.tmp, self.FOLDER))

    def test_a_digest_without_its_file_line_is_refused(self):
        self.change(f"{self.FOLDER}/COMMON_PIN.md", "- Pinned file: the stops", "- The stops")
        self.assertTrue(pin_problems(self.tmp, self.FOLDER))

    def test_a_whole_declaration_taken_out_or_given_twice_is_refused(self):
        pin = self.tmp / self.FOLDER / "COMMON_PIN.md"
        before = pin.read_text(encoding="utf-8")
        found = [m.group(0) + "\n" for m in PINNED.finditer(before)]
        self.assertEqual(len(found), len(CANONICAL))
        for name, block in zip(CANONICAL, found):
            for what, text in (("removed", before.replace(block, "")), ("twice", before.replace(block, block + block))):
                with self.subTest(name=name, what=what):
                    pin.write_text(text, encoding="utf-8")
                    self.assertTrue(pin_problems(self.tmp, self.FOLDER))

    def test_a_row_naming_a_line_or_file_that_is_not_there_is_refused(self):
        for new in ("CORE_RULES.md:9999", "NO_SUCH_FILE.md:1", "CORE_RULES.md:2", "CORE_RULES.md"):
            with self.subTest(place=new):
                before = (self.tmp / "COMPATIBILITY_MATRIX.md").read_bytes()
                self.change("COMPATIBILITY_MATRIX.md", f"| {table_rows(self.tmp)[0][1]} |", f"| {new} |")
                self.assertTrue(row_problems(self.tmp))
                (self.tmp / "COMPATIBILITY_MATRIX.md").write_bytes(before)

    def test_a_missing_table_is_refused(self):
        self.change("COMPATIBILITY_MATRIX.md", "### Code health and maintenance: released contract", "### Other")
        self.change("COMPATIBILITY_MATRIX.md", "### Code health and maintenance: rules from", "### Other rules from")
        self.assertTrue(row_problems(self.tmp))


if __name__ == "__main__":
    unittest.main()
