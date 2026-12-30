"""The Intangible Assets Register: the shared template exists with its fields, and every playbook's done step asks for an entry.

Run: python3 -I -m unittest discover -s tests -v   (from the repository root)
"""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "templates" / "intangible-assets-register" / "INTANGIBLE_ASSETS_REGISTER.md"
POINTER = "templates/intangible-assets-register/INTANGIBLE_ASSETS_REGISTER.md"
NAME = "Intangible Assets Register"

TYPES = ("Marketing asset", "Software and inventions", "Know-how and SOPs", "Brand", "Data")
FIELDS = ("ID", "Type", "Name", "What it is", "Owner or creator", "Date", "Where it lives", "Why it is valuable",
          "Protection", "Cost to rebuild", "Review date", "Approved by, date")
PROTECTION = ("Public", "Confidential", "Trade secret", "To assess")

# Where each playbook's done step lives: (file, heading or numbered step that opens it, text that ends it).
DONE_STEP = {
    "coding": ("MASTER_PLAYBOOK.md", r"^7\. \*\*Close:\*\*", r"^$"),
    "gtm": ("MASTER_PLAYBOOK.md", r"^## Definition of success and done$", r"^## "),
}
for _dept in ("customer-experience", "executive-management", "finance", "it-cybersecurity", "legal-compliance",
              "operations", "people-culture", "project-management", "quality-management", "code-health", "product-management", "hardware-firmware"):
    DONE_STEP[_dept] = ("MASTER_PLAYBOOK.md", r"^### The sequence$", r"^#{2,3} ")


def done_step(text: str, opens: str, ends: str) -> str | None:
    """The text from the line that matches `opens` up to the next line that matches `ends` (None if there is no such line)."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if re.search(opens, line):
            out = [line]
            for later in lines[i + 1:]:
                if re.search(ends, later):
                    break
                out.append(later)
            return "\n".join(out)
    return None


def mentions_register(step: str | None) -> bool:
    return step is not None and NAME in step and POINTER in step


# Candidates under candidates/ (code health) get the step when they next change version; editing one in place would break its review.
def playbook_ids() -> list[str]:
    reg = json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))
    return sorted(p["id"] for p in reg["packages"] if p["type"] == "playbook" and p["path"].startswith("playbooks/"))


class Template(unittest.TestCase):
    def setUp(self) -> None:
        self.assertTrue(TEMPLATE.is_file(), f"{TEMPLATE.relative_to(ROOT)} is missing")
        self.text = TEMPLATE.read_text(encoding="utf-8")

    def test_title_and_version(self) -> None:
        self.assertTrue(self.text.startswith(f"# {NAME}\n"))
        self.assertRegex(self.text, r"(?m)^Version \d+\.\d+\.\d+\. Owner: .+ Change log: .+")

    def test_every_type_is_listed(self) -> None:
        for t in TYPES:
            self.assertRegex(self.text, rf"(?m)^\| {re.escape(t)} \|", f"type missing: {t}")

    def test_every_field_is_in_the_entry_table_and_the_register_header(self) -> None:
        for f in FIELDS:
            self.assertRegex(self.text, rf"(?m)^\| {re.escape(f)} \|", f"field missing from the field list: {f}")
        header = next((l for l in self.text.splitlines() if l.startswith("| ID | Type |")), "")
        for f in FIELDS:
            self.assertIn(f"| {f} |" if f != "ID" else "| ID |", header + " |", f"field missing from the register header: {f}")

    def test_protection_values(self) -> None:
        for v in PROTECTION:
            self.assertIn(f"**{v}.**", self.text)
        self.assertIn("Copyright", self.text)
        self.assertIn("arises automatically", self.text)
        self.assertIn("take advice", self.text)

    def test_privacy_rule(self) -> None:
        for words in ("The register is private", "reasonable steps", "Never put the register", "public repository",
                      "Never record personal data", "Never copy a trade secret"):
            self.assertIn(words, self.text)

    def test_roles(self) -> None:
        for words in ("The agent", "The owner", "Legal", "Finance", "every quarter"):
            self.assertIn(words, self.text)

    def test_example_row_is_invented(self) -> None:
        rows = [l for l in self.text.splitlines() if l.startswith("| IA-000 |")]
        self.assertEqual(len(rows), 1, "one example row, IA-000")
        self.assertIn("Invented example", rows[0])
        self.assertEqual(rows[0].count("|"), 13, "the example row has one cell for each of the 12 fields")


class DoneSteps(unittest.TestCase):
    def test_every_registered_playbook_has_a_done_step_location(self) -> None:
        self.assertEqual(sorted(DONE_STEP), playbook_ids(), "a playbook was added or removed: say where its done step is")

    def test_every_playbook_done_step_asks_for_an_entry(self) -> None:
        for pid in playbook_ids():
            with self.subTest(playbook=pid):
                name, opens, ends = DONE_STEP[pid]
                path = ROOT / "playbooks" / pid / name
                step = done_step(path.read_text(encoding="utf-8"), opens, ends)
                self.assertIsNotNone(step, f"{path.relative_to(ROOT)}: the done step is missing")
                self.assertTrue(mentions_register(step), f"{path.relative_to(ROOT)}: the done step does not name the {NAME} and its template")

    def test_the_check_rejects_a_done_step_without_the_register(self) -> None:
        plain = "## Definition of success and done\nA published asset is complete when it is verified.\n## Next\n"
        self.assertFalse(mentions_register(done_step(plain, *DONE_STEP["gtm"][1:])))
        self.assertFalse(mentions_register(done_step(plain, r"^## Nothing$", r"^## ")))
        named_only = plain.replace("verified.", f"verified. Add it to the {NAME}.")
        self.assertFalse(mentions_register(done_step(named_only, *DONE_STEP["gtm"][1:])), "the pointer to the template is also required")
        both = named_only.replace("the " + NAME + ".", f"the {NAME} ({POINTER}).")
        self.assertTrue(mentions_register(done_step(both, *DONE_STEP["gtm"][1:])))

    def test_no_playbook_carries_register_contents(self) -> None:
        for pid in playbook_ids():
            for path in (ROOT / "playbooks" / pid).rglob("*"):
                if path.is_file() and path.suffix in (".md", ".json", ".csv"):
                    self.assertNotRegex(path.read_text(encoding="utf-8", errors="ignore"), r"\| IA-\d{3} \|", f"{path.relative_to(ROOT)} holds a register row")


if __name__ == "__main__":
    unittest.main()
