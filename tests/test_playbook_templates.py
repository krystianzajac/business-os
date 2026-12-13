"""Negative controls for scripts/check_playbook_templates.py.

Each test builds a small Git repository with the real templates and one playbook filled in from them, then breaks one thing.
"""
from __future__ import annotations

import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import check_playbook_templates as c  # noqa: E402

ENV = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}


def fill(text: str) -> str:
    return c.FIELD.sub("filled in", re.sub(r"(?m)^> Instruction:.*\n", "", text)).replace("\n\n\n", "\n\n")


class Templates(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="playbook-templates-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        shutil.copytree(ROOT / c.HOME, self.tmp / c.HOME)
        self.book = self.tmp / "candidates/finance"
        for name, text in c.read_templates(ROOT).items():
            out = self.book / ("AGENTS/lead.md" if name == c.AGENT else name)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(fill(text), encoding="utf-8")
        self.packages({"candidates/finance": "finance"})
        self.waiting()
        self.git("init", "-q", "-b", "main")
        self.base = self.commit()

    def git(self, *args: str) -> str:
        return subprocess.run(["git", "-C", str(self.tmp), "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args],
                              check=True, capture_output=True, text=True, env=ENV).stdout.strip()

    def commit(self) -> str:
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", "x")
        return self.git("rev-parse", "HEAD")

    def packages(self, books: dict[str, str]):
        (self.tmp / "packages.json").write_text(json.dumps(
            {"packages": [{"id": i, "path": p, "type": "playbook"} for p, i in books.items()]}))

    def waiting(self, *names: str):
        (self.tmp / c.WAITING).write_text(json.dumps(names))

    def edit(self, name: str, old: str, new: str, home: Path | None = None):
        path = (home or self.book) / name
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1), encoding="utf-8")

    def add(self, name: str, text: str):
        path = self.book / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text((path.read_text(encoding="utf-8") if path.exists() else "") + text, encoding="utf-8")

    def check(self, base: str | None = None) -> tuple[int, str]:
        out = io.StringIO()
        with redirect_stdout(out):
            code = c.main(["--root", str(self.tmp), "--base", base or self.base])
        return code, out.getvalue()

    def passes(self):
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def fails(self, *needles: str):
        code, out = self.check()
        self.assertEqual(code, 1, out)
        for needle in needles:
            self.assertIn(needle, out)

    def test_this_repository_passes(self):
        out = io.StringIO()
        with redirect_stdout(out):
            code = c.main(["--root", str(ROOT)])
        self.assertEqual(code, 0, out.getvalue())

    def test_every_template_section_says_what_belongs_there(self):
        for name, text in c.read_templates(ROOT).items():
            for head, lines in c.sections(text)[1:]:
                told = any(l.startswith("> Instruction:") for l in lines)
                self.assertTrue(told or (lines and not any(c.FIELD.search(l) for l in lines)), f"{name} {head}")

    def test_the_setup_of_goals_loops_and_graphs_is_mandatory(self):
        for part in ("## GOALS, LOOPS and GRAPHS", "### The sequence", "### GOALS", "### LOOPS", "### GRAPHS", "### First-week setup"):
            with self.subTest(part):
                self.setUp()
                self.edit("MASTER_PLAYBOOK.md", part + "\n", "")
                self.fails(f"MASTER_PLAYBOOK.md: has no section '{part}'")
        self.setUp()
        self.edit("MASTER_PLAYBOOK.md", "4. **Dry run.**", "4. **Later.**")
        self.fails("'### First-week setup' has nothing for '4. **Dry run.**")

    def test_a_playbook_made_from_the_templates_passes(self):
        self.passes()

    def test_own_text_and_headings_may_be_added(self):
        self.edit("MASTER_PLAYBOOK.md", "## Roles\n", "## Our own part\n\nText.\n\n## Roles\n\nMore text.\n")
        self.passes()

    def test_a_missing_document_fails(self):
        for name in ("KNOWN_LIMITS.md", "REVIEW.md", "AGENTS/devils-advocate.md"):
            (self.book / name).unlink()
        self.fails("KNOWN_LIMITS.md is missing", "REVIEW.md is missing", "AGENTS/devils-advocate.md is missing")

    def test_no_agent_file_fails(self):
        (self.book / "AGENTS/lead.md").unlink()
        self.fails("AGENTS/ has no agent role file")

    def test_sections_out_of_order_or_twice_fail(self):
        self.add("REVIEW.md", "\n## Findings\n\nAgain.\n")
        self.fails("REVIEW.md: has its template sections twice or in another order")

    def test_a_heading_in_code_or_a_comment_does_not_count(self):
        for new in ("```\n## Findings\n```\n", "<!--\n## Findings\n-->\n"):
            with self.subTest(new):
                self.setUp()
                self.edit("REVIEW.md", "## Findings\n", new)
                self.fails("REVIEW.md: has no section '## Findings'")

    def test_an_empty_field_fails_even_beside_fixed_text(self):
        self.edit("REVIEW.md", "## Open points\n\nfilled in\n", "## Open points\n")
        self.edit("MASTER_PLAYBOOK.md", "next action. Steps live on the existing board.\n\nfilled in\n", "next action. Steps live on the existing board.\n")
        self.fails("'## Open points' has nothing for", "'### GRAPHS' has nothing for")

    def test_a_leftover_field_or_instruction_fails(self):
        for text in ("\n[FILL: more]\n", "\n> Instruction: do this.\n"):
            with self.subTest(text):
                self.setUp()
                self.add("DEPLOYMENT.md", text)
                self.fails("DEPLOYMENT.md: still has a template field or instruction")

    def test_a_missing_or_wrong_version_line_fails(self):
        self.edit("ROUTES.md", "Template: ROUTES v1\n", "")
        self.edit("REVIEW.md", "Template: REVIEW v1", "Template: ROUTES v1")
        self.edit("VALIDATION.md", "Template: VALIDATION v1", "Template: VALIDATION v2")
        self.fails("ROUTES.md: needs exactly one line", "REVIEW.md: needs exactly one line", "VALIDATION.md: follows template v2")

    def test_an_agent_without_its_header_fails(self):
        self.edit("AGENTS/lead.md", "tools: filled in\n", "")
        self.fails("AGENTS/lead.md: the part above the first section has nothing for 'tools:")

    def test_the_devils_advocate_cannot_be_narrowed(self):
        name = "AGENTS/devils-advocate.md"
        for old, new in (
            ("No task, route, role or topic is out of scope", "Only finance routes are in scope"),
            ("## When to challenge\n", "It looks at material plans only.\n\n## When to challenge\n"),
            ("Never invent a reason to disagree", "Always find a reason to disagree"),
            ("These are examples, not a list of permitted topics.", "Challenge these:"),
            ("Challenges anything this team does, where", "Challenges spending, where"),
        ):
            with self.subTest(new):
                self.setUp()
                self.edit(name, old, new)
                self.fails(name)
        self.setUp()
        self.add(name, "\n## Limits\n\nOnly spending.\n")
        self.add("AGENTS/spend-advocate.md", "# Spend advocate\n")
        self.fails(f"{name}: adds the section '## Limits'", "AGENTS/spend-advocate.md: needs exactly one line 'Template: AGENTS/devils-advocate v1'")
        self.setUp()
        self.edit("MASTER_PLAYBOOK.md", "| Challenges anything the team does, where", "| Challenges spending, where")
        self.fails("MASTER_PLAYBOOK.md: '## Roles' has nothing for")

    def test_the_people_and_routes_are_the_same_everywhere(self):
        for old, new in (("Never the team's owner or the owner's deputy |\n| Exception", "|\n| Exception"),
                         ("| Exception reviewer |", "| Reviewer |"),
                         ("goes to the owner's deputy.", "goes to the Lead."),
                         ("If it may concern both of them, it goes to the business owner.", ""),
                         ("| Independent person |", "| Adviser |"),
                         ("goes to the independent person.", "waits."),
                         ("goes to the business owner, or", "goes to the owner, or")):
            with self.subTest(old):
                self.setUp()
                self.edit("AGENTS/README.md", old, new)
                self.fails("AGENTS/README.md: '## People and routes' has nothing for")

    def test_the_setup_asks_for_the_people_by_name(self):
        self.edit("BOOTSTRAP/FIRST_HOUR.md", ", the independent person included", "")
        self.fails("BOOTSTRAP/FIRST_HOUR.md: '## Owner questions, with safe defaults' has nothing for")

    def test_another_playbook_with_a_version_fails(self):
        for text in ("Coding v6.10 protected release", "GTM v1.2 remains intact", "GTM 1.3 remains intact", "the Coding playbook 6.12.0", "Quality playbook v1.0",
                     "**GTM** v1.3", "Operations version 1.0"):
            with self.subTest(text):
                self.setUp()
                self.add("templates/NOTE.md", text + "\n")
                self.fails("templates/NOTE.md: names another playbook with a version")

    def test_versions_that_are_allowed(self):
        self.add("CHANGELOG.md", "\nChecked with Coding v6.10.\n")
        self.add("COMMON/COMMON_ARCHITECTURE.md", "Coding v6.10\n")
        self.add("ROUTES.md", "\nFinance playbook v1.0. The Coding playbook owns release. SOP-OPS-002 v1.1. Finance 1.5 days.\n")
        self.passes()

    def test_a_bare_file_name_in_start_here_fails(self):
        self.add("START_HERE.md", "\nSee ROUTES.md and `AGENTS/lead.md`.\n")
        self.fails("START_HERE.md: names ROUTES.md without a link", "START_HERE.md: names AGENTS/lead.md without a link")

    def test_links_and_commands_in_start_here(self):
        self.add("START_HERE.md", "\n[`ROUTES.md`](ROUTES.md#routes), `shasum -c REVIEW.md`, https://example.com/a\n")
        self.passes()
        self.add("START_HERE.md", "\n[gone](GONE.md)\n")
        self.fails("START_HERE.md: links to GONE.md, which is not there")

    def test_a_waiting_playbook_is_reported_and_leaves_the_list_when_it_passes(self):
        self.waiting("finance")
        self.base = self.commit()
        self.fails("finance follows the templates; remove it")
        (self.book / "REVIEW.md").unlink()
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertIn("NOT REFRESHED finance: 1 difference", out)

    def test_the_waiting_list_only_shrinks(self):
        (self.book / "REVIEW.md").unlink()
        self.waiting("finance")
        self.fails("finance was added; names can only be removed")

    def test_a_changed_template_needs_a_higher_version_and_then_fails_every_old_document(self):
        home = self.tmp / c.HOME
        self.edit("REVIEW.md", "what is still open", "everything still open", home)
        self.fails("templates/playbook/REVIEW.md changed, so its version must go up")
        self.edit("REVIEW.md", "Template: REVIEW v1", "Template: REVIEW v2", home)
        self.fails("candidates/finance/REVIEW.md: follows template v1, and the current one is v2")
        self.edit("REVIEW.md", "Template: REVIEW v1", "Template: REVIEW v2")
        self.passes()

    def test_a_folder_outside_the_package_list_fails(self):
        (self.tmp / "candidates/new-one").mkdir()
        (self.tmp / "candidates/new-one/START_HERE.md").write_text("x")
        self.fails("candidates/new-one: is not listed as a playbook")

    def test_a_base_that_cannot_be_read_is_an_error(self):
        self.assertEqual(self.check("no-such-revision")[0], 2)

    def test_the_first_publication_has_no_history(self):
        shutil.move(str(self.tmp / c.HOME), str(self.tmp / "away"))
        before = self.commit()
        shutil.move(str(self.tmp / "away"), str(self.tmp / c.HOME))
        self.assertEqual(self.check(before)[0], 0)


if __name__ == "__main__":
    unittest.main()
