"""Structure checks for the Legal and compliance candidate: routes, configuration, templates and links agree."""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent / "candidates/legal-compliance"
SECTIONS = ["Purpose", "When to use (and when not)", "Inputs and evidence", "Template", "How an agent runs it",
            "Quality checklist", "Worked example", "Common mistakes"]
NO_TEMPLATE: set[str] = {"L11", "L12"}  # People and Finance hold these records
LINK = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")


def routes() -> dict[str, str]:
    text = (BASE / "ROUTES.md").read_text(encoding="utf-8")
    parts = re.split(r"^## (L\d\d) ", text, flags=re.M)
    names = parts[1::2]
    if len(names) != len(set(names)):
        raise ValueError(f"a route heading is repeated: {names}")
    return dict(zip(names, parts[2::2]))


def templates() -> list[Path]:
    return sorted(p for p in (BASE / "templates").glob("*.md") if p.name != "README.md")


class Structure(unittest.TestCase):
    def test_every_route_is_configured_and_disabled(self):
        config = json.loads((BASE / "CONFIG.example.json").read_text(encoding="utf-8"))["routes"]
        self.assertEqual(sorted(routes()), sorted(config))
        for name, entry in config.items():
            self.assertIs(entry["enabled"], False, name)
            self.assertIsNone(entry["authority_ref"], name)

    def test_every_route_names_a_template_and_every_template_has_a_route(self):
        used = set()
        for name, text in routes().items():
            line = next((x for x in text.splitlines() if x.startswith("Templates: ")), "")
            linked = {Path(x).name for x in LINK.findall(line) if x.startswith("templates/")}
            self.assertTrue(linked or name in NO_TEMPLATE, f"{name} names no template")
            used |= linked
        self.assertEqual({p.name for p in templates()}, used)

    def test_each_new_template_is_linked_from_exactly_its_own_routes(self):
        expected = {
            "CUSTOMER_TERMS_LIFECYCLE.md": ["L01", "L03"],
            "INVENTION_AND_KNOW_HOW_RECORD.md": ["L05"],
            "REGULATOR_CORRESPONDENCE_LOG.md": ["L07", "L09"],
        }
        actual = {name: [] for name in expected}
        for route, text in sorted(routes().items()):
            line = next((x for x in text.splitlines() if x.startswith("Templates: ")), "")
            for name in {Path(x).name for x in LINK.findall(line)} & set(expected):
                actual[name].append(route)
        self.assertEqual(actual, expected)

    def test_every_template_is_in_both_readme_tables(self):
        text = (BASE / "templates/README.md").read_text(encoding="utf-8")
        tasks, index = text.split("## Index")
        for p in templates():
            self.assertIn(f"]({p.name})", tasks, p.name)
            self.assertIn(f"]({p.name})", index, p.name)

    def test_every_template_has_the_standard_sections_in_order(self):
        for p in templates():
            text = p.read_text(encoding="utf-8")
            self.assertEqual(re.findall(r"^## (.+)$", text, flags=re.M), SECTIONS, p.name)
            for needle in ("**Legal status.**", "### Draft quality", "### Adoption gates", "If prerequisites are missing",
                           "**What the agent may do alone.**", "**What the agent may not do",
                           "Open decisions and next actions"):
                self.assertIn(needle, text, p.name)

    def test_check_ids_are_unique_and_complete(self):
        expected = {
            "CUSTOMER_TERMS_LIFECYCLE.md": [f"T{i}" for i in range(1, 11)],
            "INVENTION_AND_KNOW_HOW_RECORD.md": [f"I{i}" for i in range(1, 8)] + [f"A{i}" for i in range(1, 8)],
            "REGULATOR_CORRESPONDENCE_LOG.md": [f"G{i}" for i in range(1, 10)],
        }
        for name, ids in expected.items():
            body = (BASE / "templates" / name).read_text(encoding="utf-8").split("## Worked example")[0]
            self.assertEqual(re.findall(r"^\| ([A-Z]\d{1,2}) \|", body, flags=re.M), ids, name)

    def test_a_gate_never_asks_for_proof_that_only_exists_afterwards(self):
        """Publishing, sending and filing are approved first. The proof that it worked has its own list."""
        for name, after, proof in (("CUSTOMER_TERMS_LIFECYCLE.md", "### After publication", "live version"),
                                   ("REGULATOR_CORRESPONDENCE_LOG.md", "### After sending", "receipt"),
                                   ("INVENTION_AND_KNOW_HOW_RECORD.md", "### After filing", "receipt")):
            with self.subTest(name):
                text = (BASE / "templates" / name).read_text(encoding="utf-8")
                gates, then = text.split("### Adoption gates")[1].split("\n## ")[0].split(after)
                self.assertNotIn(proof, gates)
                self.assertNotRegex(gates, r"and sent it|was sent\b|was opened and stored")
                self.assertIn(proof, then)
        steps = (BASE / "templates/CUSTOMER_TERMS_LIFECYCLE.md").read_text(encoding="utf-8").split("## How an agent runs it")[1]
        self.assertLess(steps.index("before it is published"), steps.index("After publication, read back"))

    def test_relative_links_resolve(self):
        for p in BASE.rglob("*.md"):
            for target in LINK.findall(p.read_text(encoding="utf-8")):
                if "://" not in target and not target.startswith("mailto:"):
                    self.assertTrue((p.parent / target).exists(), f"{p.relative_to(BASE)} -> {target}")


if __name__ == "__main__":
    unittest.main()
