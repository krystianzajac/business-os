"""Structure checks for the Quality management candidate: routes, configuration, templates and links agree."""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent / "candidates/quality-management"
SECTIONS = ["Purpose", "When to use (and when not)", "Inputs and evidence", "Template", "How an agent runs it",
            "Quality checklist", "Worked example", "Common mistakes"]
NO_TEMPLATE: set[str] = set()
LINK = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")


def routes() -> dict[str, str]:
    text = (BASE / "ROUTES.md").read_text(encoding="utf-8")
    parts = re.split(r"^## (R\d\d) ", text, flags=re.M)
    return dict(zip(parts[1::2], parts[2::2]))


def templates() -> list[Path]:
    return sorted(p for p in (BASE / "templates").glob("*.md") if p.name != "README.md")


class Structure(unittest.TestCase):
    def test_every_route_is_configured_and_disabled(self):
        modes = json.loads((BASE / "CONFIG.template.json").read_text(encoding="utf-8"))["route_modes"]
        self.assertEqual(sorted(routes()), sorted(modes))
        self.assertEqual(set(modes.values()), {"DISABLED/SHADOW"})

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
            "FUNCTIONAL_AUDIT_PACK.md": ["R09"],
            "INFORMATION_SECURITY_MANAGEMENT_READINESS.md": ["R09"],
            "PRODUCT_COMPLIANCE_FILE.md": ["R10"],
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

    def test_every_label_in_the_template_tables_names_the_file_it_opens(self):
        tasks, index = (BASE / "templates/README.md").read_text(encoding="utf-8").split("## Index")
        titles = {p.name: p.read_text(encoding="utf-8").split("\n")[0][2:] for p in templates()}
        words = lambda s: set(re.findall(r"[a-z]+", s.lower()))
        for table, text in (("tasks", tasks), ("index", index)):
            rows = [x for x in text.splitlines() if x.startswith("|")]
            links = [(label, name) for x in rows for label, name in re.findall(r"\[([^\]]+)\]\(([A-Z0-9_]+\.md)\)", x)]
            self.assertEqual({name for _, name in links}, set(titles), table)
            for label, name in links:
                with self.subTest(table=table, label=label):
                    self.assertTrue(label == titles[name] if table == "index" else words(label) <= words(titles[name]), f"{label} opens {titles[name]}")

    def test_an_audit_action_stays_with_quality_until_it_is_accepted(self):
        def row(file, start):
            return next(x for x in (BASE / file).read_text(encoding="utf-8").splitlines() if x.startswith(start))
        for text in (row("RECORDS.md", "| Quality -> any action owner"), row("VALIDATION.md", "| A32 |"), row("templates/FUNCTIONAL_AUDIT_PACK.md", "| Not ours |")):
            self.assertRegex(text, r"(?i)until (accepted|then),? .*\bQuality\b")
            self.assertNotRegex(text, r"stays (here|with the audited function)")

    def test_every_template_has_the_standard_sections_in_order(self):
        for p in templates():
            text = p.read_text(encoding="utf-8")
            self.assertEqual(re.findall(r"^## (.+)$", text, flags=re.M), SECTIONS, p.name)
            for needle in ("### Draft quality", "### Adoption gates", "If prerequisites are missing",
                           "**What the agent may do alone.**", "**What the agent may not do alone.**",
                           "Open decisions and next actions"):
                self.assertIn(needle, text, p.name)

    def test_check_ids_are_unique_and_complete(self):
        expected = {
            "FUNCTIONAL_AUDIT_PACK.md": [f"C{i}" for i in range(1, 13)],
            "INFORMATION_SECURITY_MANAGEMENT_READINESS.md": [f"M{i}" for i in range(1, 14)],
        }
        for name, ids in expected.items():
            body = (BASE / "templates" / name).read_text(encoding="utf-8").split("## Worked example")[0]
            self.assertEqual(re.findall(r"^\| ([A-Z]\d{1,2}) \|", body, flags=re.M), ids, name)

    def test_relative_links_resolve(self):
        for p in BASE.rglob("*.md"):
            for target in LINK.findall(p.read_text(encoding="utf-8")):
                if "://" not in target and not target.startswith("mailto:"):
                    self.assertTrue((p.parent / target).exists(), f"{p.relative_to(BASE)} -> {target}")


if __name__ == "__main__":
    unittest.main()
