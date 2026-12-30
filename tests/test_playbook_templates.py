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
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import check_playbook_templates as c  # noqa: E402

ENV = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}


def fill(text: str) -> str:
    text = re.sub(r"\[FILL: (links or none|link to the recipe)\]", "[filled in](CORE_RULES.md)", text)
    return c.FIELD.sub("filled in", re.sub(r"(?m)^> Instruction:.*\n", "", text)).replace("\n\n\n", "\n\n")


class Templates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """One filled-in repository for the whole class; each test changes its own copy."""
        cls.made = Path(tempfile.mkdtemp(prefix="playbook-templates-"))
        cls.addClassCleanup(shutil.rmtree, cls.made, ignore_errors=True)
        shutil.copytree(ROOT / c.HOME, cls.made / c.HOME)
        for name, text in c.read_templates(ROOT).items():
            out = cls.made / "candidates/finance" / ("AGENTS/lead.md" if name == c.AGENT else name)
            out.parent.mkdir(parents=True, exist_ok=True)
            filled = fill(text)
            if name == "CORE_RULES.md":  # one rule for each section, each with its own number in bold
                parts = filled.split("\nfilled in\n")
                filled = parts[0] + "".join(f"\n- **{n}.** filled in\n{part}" for n, part in enumerate(parts[1:], 1))
            out.write_text(filled, encoding="utf-8")
        made = cls()
        made.tmp = cls.made
        made.packages({"candidates/finance": "finance"})
        made.waiting()
        made.git("init", "-q", "-b", "main")
        cls.first = made.commit()

    def setUp(self):
        home = Path(tempfile.mkdtemp(prefix="playbook-templates-"))
        self.addCleanup(shutil.rmtree, home, ignore_errors=True)
        self.tmp, self.base = home / "repo", self.first
        self.book = self.tmp / "candidates/finance"
        shutil.copytree(self.made, self.tmp)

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
        self.fails("'### First-week setup' needs, in this order, '4. **Dry run.**")

    def test_a_playbook_made_from_the_templates_passes(self):
        self.passes()

    def test_own_text_and_headings_may_be_added(self):
        self.edit("MASTER_PLAYBOOK.md", "## Roles\n", "## Our own part\n\nText.\n\n## Roles\n")
        self.edit("MASTER_PLAYBOOK.md", "## Risk, authority and modes\n", "More text.\n\n| A | B |\n|---|---|\n| c | d |\n\n## Risk, authority and modes\n")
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
        self.fails("'## Open points' needs, in this order,", "'### GRAPHS' needs, in this order,")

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
        self.fails("AGENTS/lead.md: the part above the first section needs, in this order, 'tools:")

    def test_an_agent_cannot_inherit_the_model(self):
        for name in ("AGENTS/lead.md", "AGENTS/devils-advocate.md"):
            with self.subTest(name):
                self.setUp()
                text = (self.book / name).read_text(encoding="utf-8")
                self.assertNotRegex(text.split("\n---\n", 1)[0], r"(?m)^model:")  # the template has no model key
                (self.book / name).write_text(text.replace("\ntools:", "\nmodel: inherit\ntools:", 1), encoding="utf-8")
                self.fails(f"{name}: has 'model: inherit'")

    def test_an_agent_cannot_carry_a_model_sentence_in_its_header(self):
        for name in ("AGENTS/lead.md", "AGENTS/devils-advocate.md"):
            with self.subTest(name):
                self.setUp()
                text = (self.book / name).read_text(encoding="utf-8")
                line = "model: the lead names the model when it starts this agent"
                (self.book / name).write_text(text.replace("\ntools:", f"\n{line}\ntools:", 1), encoding="utf-8")
                self.fails(f"{name}:")

    def test_an_agent_without_its_model_line_fails(self):
        self.edit("AGENTS/lead.md", "Model: the lead names the model when it starts this agent.\n", "")
        self.fails("AGENTS/lead.md:")

    def test_long_stray_text_is_rejected_in_under_a_second(self):
        """A long run of lines that match nothing must not make the match slow. Counted in processor time of this process, so a busy computer does not fail it."""
        import time
        for name, old in (("BOOTSTRAP/FIRST_HOUR.md", "## First-hour checklist\n"), ("MASTER_PLAYBOOK.md", "| Devil's advocate |"),
                          ("ROUTES.md", "## Routes\n")):
            with self.subTest(name):
                self.setUp()
                stray = "".join(f"stray line {n} with some words, and more | and a pipe\n" for n in range(3000))
                self.edit(name, old, stray + old)
                started = time.process_time()
                code, out = self.check()
                self.assertLess(time.process_time() - started, 1.0)
                self.assertEqual(code, 1, out)
        rules = ["- [ ] [FILL: a]"] * 20
        started = time.process_time()
        self.assertTrue(c.differs(rules + ["Fixed line"], ["- [ ] x " + "y " * 50] * 5000))
        self.assertLess(time.process_time() - started, 1.0)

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
        self.fails(f"{name}: adds the section '## Limits'", "AGENTS/spend-advocate.md: needs exactly one line 'Template: AGENTS/devils-advocate v4'")
        self.setUp()
        self.edit("MASTER_PLAYBOOK.md", "| Challenges anything the team does, where", "| Challenges spending, where")
        self.fails("MASTER_PLAYBOOK.md: '## Roles' needs, in this order,")

    def test_the_people_and_routes_are_the_same_everywhere(self):
        for old, new in (("Never the team's owner or the owner's deputy |\n| Business", "|\n| Business"),
                         ("| Independent person |", "| Adviser |"),
                         ("or if that is unsure, the agent stops work", "the agent stops work"),
                         ("or hint at it ", ""),
                         (", a late task or an ordinary mistake is not enough", " is not enough"),
                         ("Only the independent person opens that place", "The owner opens that place"),
                         ("and nothing else, and holds the item", "and holds the item"),
                         ("outside the agent team.\n- **A case record", "with the agents.\n- **A case record"),
                         ("suspected fraud or theft, a statutory or legal deadline, a security or cyber exposure, a legal hold, a payroll cut-off, and any duty this playbook names as immediate", "a deadline"),
                         ("it goes instead to the confidential fallback named for that duty in the table above, never to the person concerned.", "it waits."),
                         ("it still goes out at once, with the minimum detail, to the eligible recipient: an urgent warning is never held back because it cannot be made anonymous.", "it is not sent."),
                         ("| Receives an urgent warning when the usual recipient is, or may be, the person concerned. Never that person |\n", "|\n"),
                         ("It never judges the matter, decides it or contacts anyone about it.", "It decides the matter."),
                         ("with the danger or the deadline and the first step only, for:", "with the person's name, for:"),
                         ("The independent person gets a copy of that warning", "Nobody else gets that warning"),
                         ("the agent saves nothing about the matter and says only", "the agent says"),
                         ("the rule on urgent warnings above still applies", "it waits"),
                         ("Known limits: the carrier learns", "The carrier learns")):
            with self.subTest(old):
                self.setUp()
                self.edit("AGENTS/README.md", old, new)
                self.fails("AGENTS/README.md: '## People and routes' needs, in this order,")

    def test_the_setup_asks_for_the_people_by_name(self):
        self.edit("BOOTSTRAP/FIRST_HOUR.md", ", the independent person included", "")
        self.fails("BOOTSTRAP/FIRST_HOUR.md: '## Owner questions, with safe defaults' needs, in this order,")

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
        self.add("COMPATIBILITY.md", "\nReviewed against Coding v6.10 and GTM v1.2.\n")
        self.add("UPSTREAM.md", "\nProposal 5 read Coding v6.10.\n")
        self.add("ROUTES.md", "\nFinance playbook v1.0. The Coding playbook owns release. SOP-OPS-002 v1.1. Finance 1.5 days.\n")
        self.passes()

    def test_a_rule_without_its_number_in_bold_fails(self):
        self.edit("CORE_RULES.md", "- **3.** filled in", "3. filled in")
        self.fails("CORE_RULES.md: '3. filled in' is an auto-numbered list item")

    def test_a_rule_number_used_twice_fails(self):
        self.edit("CORE_RULES.md", "- **3.** filled in", "- **2.** filled in")
        self.fails("CORE_RULES.md: rule 2 is there twice")

    def test_a_cited_rule_that_does_not_exist_fails(self):
        self.add("ROUTES.md", "\nSee rule 99 and rules 1 and 2.\n")
        self.fails("ROUTES.md: cites rule 99, which CORE_RULES.md does not have")
        self.setUp()
        self.add("DEPLOYMENT.md", "\nStop under rules 1, 2 and 40.\n")
        self.fails("DEPLOYMENT.md: cites rule 40, which CORE_RULES.md does not have")
        self.setUp()
        self.add("ROUTES.md", "\nSee rule 99.\n")
        self.add("CHANGELOG.md", "\nRule 99 was removed in an old release.\n")
        self.fails("ROUTES.md: cites rule 99")  # the history may name rules that are gone
        self.setUp()
        self.add("ROUTES.md", "\nSee rules 1 and 2.\n")
        self.passes()

    def test_a_bullet_without_a_number_in_the_rules_fails(self):
        self.edit("CORE_RULES.md", "- **3.** filled in", "- filled in")
        self.fails("CORE_RULES.md: '- filled in' is a bullet without a bold number")
        self.setUp()
        self.edit("CORE_RULES.md", "- **3.** filled in", "* filled in")
        self.fails("CORE_RULES.md: '* filled in' is a bullet without a bold number")

    def test_an_indented_heading_below_level_three_fails(self):
        self.add("AGENTS/devils-advocate.md", "\n  #### Limits\n\nOnly spending.\n")
        self.fails("AGENTS/devils-advocate.md: has a heading below level three")

    def test_a_reference_link_with_a_title_to_a_missing_section_fails(self):
        self.add("ROUTES.md", "\nSee [rules].\n\n[rules]: CORE_RULES.md#missing \"Rules\"\n")
        self.fails("ROUTES.md: links to CORE_RULES.md#missing, but CORE_RULES.md has no such section")
        self.setUp()
        self.add("ROUTES.md", "\nSee [rules].\n\n[rules]: <CORE_RULES.md#outcome-and-ownership> 'Rules'\n")
        self.passes()

    def test_a_heading_below_level_three_in_the_devils_advocate_fails(self):
        self.add("AGENTS/devils-advocate.md", "\n#### Limits\n\nOnly spending.\n")
        self.fails("AGENTS/devils-advocate.md: has a heading below level three")

    def test_a_link_to_a_section_that_is_not_there_fails(self):
        self.add("ROUTES.md", "\nSee [the rules](CORE_RULES.md#no-such-section).\n")
        self.fails("ROUTES.md: links to CORE_RULES.md#no-such-section, but CORE_RULES.md has no such section")
        self.setUp()
        self.add("ROUTES.md", "\nSee [the rules](CORE_RULES.md#outcome-and-ownership) and [here](#no-such-part).\n")
        self.fails("ROUTES.md: links to #no-such-part, but ROUTES.md has no such section")
        self.setUp()
        self.add("ROUTES.md", "\nSee [the rules](CORE_RULES.md#outcome-and-ownership) and [web](https://example.invalid/a#b).\n")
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


    # Findings of the independent review, round 1.

    def test_a_removed_template_is_seen_with_or_without_the_document(self):
        for name in c.read_templates(ROOT):
            with self.subTest(name):
                self.setUp()
                (self.tmp / c.HOME / name).unlink()
                if name != c.AGENT:
                    (self.book / name).unlink()
                code, out = self.check()
                self.assertNotEqual(code, 0, out)
                self.assertIn(name, out)

    def test_a_template_dropped_from_the_list_too_is_seen_against_the_base(self):
        (self.tmp / c.HOME / "REVIEW.md").unlink()
        (self.book / "REVIEW.md").unlink()
        with mock.patch.object(c, "REQUIRED", tuple(n for n in c.REQUIRED if n != "REVIEW.md")):
            self.fails("templates/playbook/REVIEW.md was removed")

    def test_text_outside_the_fields_fails(self):
        for name, old in (("AGENTS/devils-advocate.md", "## Purpose\n"), ("AGENTS/lead.md", "## Purpose\n"), ("REVIEW.md", "## Who reviewed what\n"),
                          ("MASTER_PLAYBOOK.md", "### The sequence\n"), ("MASTER_PLAYBOOK.md", "2. **Loops.**"), ("CONTROL_AND_INTERFACES.md", "## Who decides conflicts\n")):
            with self.subTest(f"{name} {old}"):
                self.setUp()
                self.edit(name, old, "Only finance work may be reviewed.\n\n" + old)
                self.fails(f"{name}: ")

    def test_fixed_lines_keep_their_order(self):
        text = (self.book / "MASTER_PLAYBOOK.md").read_text(encoding="utf-8")
        step = re.search(r"(?m)^5\. \*\*Review\.\*\*.*\n", text)[0]
        (self.book / "MASTER_PLAYBOOK.md").write_text(text.replace(step, "").replace("1. **Goals.**", step + "1. **Goals.**"), encoding="utf-8")
        self.fails("MASTER_PLAYBOOK.md: '### First-week setup' needs, in this order, '1. **Goals.**")

    def test_tables_and_lists_may_have_more_rows(self):
        self.edit("MASTER_PLAYBOOK.md", "| filled in | filled in | filled in |\n| Devil", "| Lead | Goals | Approve |\n| Verifier | Checks | Edit |\n| Devil")
        self.add("BOOTSTRAP/FIRST_HOUR.md", "- [ ] one more\n- [ ] and another\n")
        self.edit("BOOTSTRAP/FIRST_HOUR.md", "| 2 | filled in | filled in |\n", "| 2 | a | b |\n| 3 | c | d |\n")
        self.passes()

    def test_runtime_settings_in_an_agent_header(self):
        self.edit("AGENTS/lead.md", "tools: filled in\n", "tools: Read\nautoCompactWindow: 100\nhooks:\n  PreToolUse:\n    - matcher: Bash\n")
        self.passes()
        self.edit("AGENTS/lead.md", "tools: Read\n", "tools: Read\nscope: finance only\n")
        self.fails("AGENTS/lead.md: the part above the first section")

    def test_every_form_of_link_in_start_here(self):
        self.add("START_HERE.md", '''
[ROUTES.md](ROUTES.md "Routes"), [REVIEW.md](<REVIEW.md>), [REVIEW.md][r], [VALIDATION.md][], [CHANGELOG.md].

[r]: REVIEW.md "Review"
[VALIDATION.md]: VALIDATION.md
[changelog.md]: <CHANGELOG.md>
''')
        self.passes()
        for bad in ('[x](GONE.md "Title")', "[x](<GONE.md>)", "[x][g]\n\n[g]: GONE.md 'T'"):
            with self.subTest(bad):
                self.setUp()
                self.add("START_HERE.md", f"\n{bad}\n")
                self.fails("START_HERE.md: links to GONE.md, which is not there")
        self.setUp()
        self.add("START_HERE.md", "\n[ROUTES.md][nowhere]\n")
        self.fails("START_HERE.md: names ROUTES.md without a link")

    def test_package_ids_with_a_version_fail(self):
        self.packages({"candidates/finance": "finance", "candidates/stock": "stock-control"})
        shutil.copytree(self.book, self.tmp / "candidates/stock")
        for text in ("customer-experience v1.2", "people-culture playbook v1.0", "coding-v6.12.0", "gtm-1.4-candidate", "stock-control v2.1"):
            with self.subTest(text):
                (self.book / "NOTE.md").write_text(f"See {text}.\n")
                self.fails("candidates/finance/NOTE.md: names another playbook with a version")
        (self.book / "NOTE.md").write_text("We changed it v1.2 ago. See finance-v1.0.\n")
        self.passes()

    def test_a_role_at_the_path_of_the_template_counts(self):
        (self.book / "AGENTS/lead.md").rename(self.book / "AGENTS/agent.md")
        self.passes()
        self.edit("AGENTS/agent.md", "## Handover\n", "")
        self.fails("AGENTS/agent.md: has no section '## Handover'")


    def test_links_to_recipes_and_forms_have_a_target(self):
        for doc in ("ROUTES.md", "COOKBOOK.md"):
            with self.subTest(doc):
                self.setUp()
                self.add(doc, "\n[a recipe](../../recipes/gone/RECIPE.md)\n")
                self.fails(f"{doc}: links to ../../recipes/gone/RECIPE.md, which is not there")
                (self.tmp / "recipes/gone").mkdir(parents=True)
                (self.tmp / "recipes/gone/RECIPE.md").write_text("# Recipe\n")
                self.passes()

    def test_fill_in_records_live_in_forms(self):
        (self.book / "FORMS").mkdir()
        (self.book / "FORMS/RECORD.md").write_text("# Record\n")
        self.passes()
        for old in ("templates", "TEMPLATES"):
            with self.subTest(old):
                (self.book / "FORMS").rename(self.book / old)
                self.fails("has a templates/ folder; fill-in records live in FORMS/")
                (self.book / old).rename(self.book / "FORMS")


    # Findings of the independent review, round 2.

    def test_runtime_settings_count_only_in_the_header(self):
        for name, before in (("AGENTS/lead.md", "Template: "), ("AGENTS/devils-advocate.md", "Template: "), ("AGENTS/devils-advocate.md", "## Must not do")):
            for line in ("hooks: Review only finance.\n", "autoCompactWindow: 5\n"):
                with self.subTest(f"{name} {line}"):
                    self.setUp()
                    self.edit(name, before, line + "\n" + before)
                    self.fails(f"{name}: ")

    def test_a_link_in_angle_brackets_may_hold_spaces(self):
        (self.book / "My guide.md").write_text("# Guide\n")
        self.add("START_HERE.md", '\n[guide](<My guide.md>), [again](<My guide.md> "Title"), [third][g]\n\n[g]: <My guide.md> "Title"\n')
        self.passes()
        for bad in ("[x](<REVIEW.md missing>)", "[x][g]\n\n[g]: <REVIEW.md missing>"):
            with self.subTest(bad):
                self.setUp()
                self.add("START_HERE.md", f"\n{bad}\n")
                self.fails("START_HERE.md: links to REVIEW.md missing, which is not there")


    def test_a_named_recipe_or_form_is_a_link_or_none(self):
        (self.book / "FORMS").mkdir()
        (self.book / "FORMS/A.md").write_text("# Form\n")
        row = "| filled in | filled in | filled in | filled in | [filled in](CORE_RULES.md) | [filled in](CORE_RULES.md) |"
        self.edit("ROUTES.md", row, row + "\n| R2 | Pay | Lead | shadow | none | [A](FORMS/A.md), [B](<FORMS/A.md>) |\n| R3 | Buy | Lead | shadow | None. | none |")
        self.passes()
        for bad in ("../../recipes/gone/RECIPE.md", "`FORMS/A.md`", "[A](FORMS/A.md) and FORMS/B.md", "none yet"):
            for cells in (f"| {bad} | none |", f"| none | {bad} |"):
                with self.subTest(cells):
                    before = (self.book / "ROUTES.md").read_text(encoding="utf-8")
                    self.edit("ROUTES.md", "| R3 | Buy | Lead | shadow | None. | none |", f"| R3 | Buy | Lead | shadow {cells}")
                    self.fails("ROUTES.md: needs a link or 'none' in column")
                    (self.book / "ROUTES.md").write_text(before, encoding="utf-8")
        self.edit("COOKBOOK.md", "| [filled in](CORE_RULES.md) |", "| pay a supplier |")
        self.fails("COOKBOOK.md: needs a link or 'Not applicable:' in column 'Recipe'")
        self.edit("COOKBOOK.md", "| pay a supplier |", "| Not applicable: |")
        self.fails("COOKBOOK.md: needs a link or 'Not applicable:' in column 'Recipe'")
        self.edit("COOKBOOK.md", "| Not applicable: |", "| Not applicable: no shared job yet |")
        self.passes()
        self.edit("ROUTES.md", "| R3 | Buy | Lead | shadow | None. | none |", "| R3 | Recipes | Lead | shadow | recipes/gone/RECIPE.md | none |")
        self.fails("ROUTES.md: needs a link or 'none' in column 'Recipes', not 'recipes/gone/RECIPE.md'")
        self.edit("ROUTES.md", "| R3 | Recipes | Lead | shadow | recipes/gone/RECIPE.md | none |", "| R3 | Recipes | Lead | shadow | none | none |")
        self.passes()


if __name__ == "__main__":
    unittest.main()
