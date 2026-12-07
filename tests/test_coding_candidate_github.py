"""Checks the Coding v6.12 candidate's "Using GitHub" page (playbooks/coding-candidate-6.12/GITHUB.md).

The section and its parts exist, there are exactly ten rules each with one YAML snippet, every snippet is valid YAML,
every job in a snippet has a timeout, every action is pinned to a full commit SHA, and the field-lessons part has
two adopters' answers plus a marked TODO for more. YAML is parsed with PyYAML when it is installed, otherwise with Ruby's standard YAML library; with
neither, the tests fail rather than skip.

Run: python3 -I -m unittest discover -s tests -v   (from the repository root)
"""
from __future__ import annotations

import json
import re
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CANDIDATE = ROOT / "playbooks" / "coding-candidate-6.12"
PAGE = CANDIDATE / "GITHUB.md"
FENCE = re.compile(r"^```yaml\n(.*?)^```$", re.M | re.S)
RULE = re.compile(r"^### Rule (\d+)\. ", re.M)
USES = re.compile(r"^\s*-?\s*uses:\s*(\S+)", re.M)
RUBY = 'require "yaml"; require "json"; puts JSON.generate(YAML.safe_load($stdin.read))'


def parse_yaml(text: str):
    """Parse one YAML document into plain data. Raises ValueError when the text is not valid YAML."""
    try:
        import yaml  # type: ignore
    except ImportError:
        yaml = None
    if yaml is not None:
        try:
            return yaml.safe_load(text)
        except yaml.YAMLError as e:
            raise ValueError(str(e)) from e
    ruby = shutil.which("ruby")
    if ruby is None:
        raise RuntimeError("no YAML parser: install PyYAML or Ruby to run these checks")
    done = subprocess.run([ruby, "-e", RUBY], input=text, capture_output=True, text=True, timeout=60)
    if done.returncode != 0:
        raise ValueError(done.stderr.strip() or "ruby could not parse the YAML")
    return json.loads(done.stdout)


def sections(text: str) -> dict[str, str]:
    """Second-level sections by heading, each with its body."""
    parts = re.split(r"^## ", text, flags=re.M)[1:]
    return {p.split("\n", 1)[0].strip(): p.split("\n", 1)[1] if "\n" in p else "" for p in parts}


def rules(text: str) -> list[tuple[int, str]]:
    """(number, body) for each '### Rule N.' heading, the body running to the next third-level heading."""
    out = []
    marks = list(RULE.finditer(text))
    for m in marks:
        rest = text[m.end():]
        nxt = re.search(r"^#{2,3} ", rest, re.M)
        out.append((int(m.group(1)), rest[: nxt.start()] if nxt else rest))
    return out


class Page(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = PAGE.read_text(encoding="utf-8")
        cls.sections = sections(cls.text)

    def test_the_page_is_the_using_github_section_and_says_it_is_a_candidate(self):
        self.assertTrue(self.text.startswith("# Using GitHub\n"))
        self.assertIn("not released, not certified, no grant of authority", self.text.split("\n## ", 1)[0])

    def test_every_required_part_exists(self):
        for heading in ("1. An Actions budget", "2. Ten rules that stop waste", "3. GitHub-hosted agents or local agents",
                        "4. Optional: the Foreman model on GitHub", "5. Adopter checklist",
                        "6. Field lessons from adopters", "Sources"):
            self.assertIn(heading, self.sections, heading)

    def test_field_lessons_has_two_filled_adopters_and_a_marked_todo_for_more(self):
        body = self.sections["6. Field lessons from adopters"]
        filled, _, pending = body.partition("### Further adopters")
        self.assertIn("### Adopter A", filled)
        self.assertIn("### Adopter B", filled)
        self.assertNotIn("TODO", filled)
        self.assertIn("**TODO: answers from further adopters will be added here", pending)
        for rule in ("Rule 1", "Rule 3", "Rule 5", "Rule 9"):
            self.assertIn(rule, filled)

    def test_the_field_lessons_rules_are_in_the_rules(self):
        rule_text = {n: body for n, body in rules(self.text)}
        self.assertIn("nearly a third of all runs", rule_text[3])
        self.assertIn("turn off the up-to-date rule", rule_text[5])
        self.assertIn("more than twice without a new hypothesis", rule_text[10])
        self.assertIn("The comparison must fail closed.", rule_text[2])
        self.assertIn("a job skipped by its `if` condition reports success", rule_text[2])
        self.assertIn("a newer pending run replaces an older pending one", rule_text[1])
        self.assertIn("**The trap: never key `push` runs on the branch ref.**", rule_text[1])
        self.assertIn("**Watchdogs must know superseded from failed.**", rule_text[1])
        self.assertIn("about 10% fewer runs", rule_text[1])
        self.assertNotIn("a third of all minutes", self.text)
        self.assertIn("records a relationship, not current permission", rule_text[10])
        self.assertIn("Adopters must check both settings rather than assume them.", self.text)
        self.assertIn("A costed estimate before CI is switched on", self.sections["1. An Actions budget"])
        self.assertIn("**Reboot checklist for a self-hosted runner**", self.text)
        self.assertIn("Never cancel a production deploy", rule_text[1])
        self.assertIn("Deploy workflows run on merge", rule_text[3])
        self.assertIn("at least one billed minute per job", rule_text[9])
        self.assertIn("**A spend signal that does not depend on the bill.**", self.sections["1. An Actions budget"])
        self.assertIn("spend visibility lost", self.sections["1. An Actions budget"])

    def test_the_candidate_readme_links_the_page(self):
        self.assertIn("[GITHUB.md](GITHUB.md)", (CANDIDATE / "README.md").read_text(encoding="utf-8"))

    def test_the_released_playbook_has_no_copy_of_the_page(self):
        self.assertFalse((ROOT / "playbooks" / "coding" / "GITHUB.md").exists())

    def test_every_source_is_cited_and_every_citation_has_a_source(self):
        listed = set(re.findall(r"^- \[(S\d+)\] .*https://", self.sections["Sources"], re.M))
        cited = set(re.findall(r"\[(S\d+)\]", self.text.split("\n## Sources", 1)[0]))
        self.assertTrue(listed)
        self.assertEqual(cited, listed)
        self.assertIn("Accessed 7 December 2026", self.sections["Sources"])

    def test_the_public_text_points_at_no_private_record(self):
        for path in (PAGE, CANDIDATE / "README.md"):
            text = path.read_text(encoding="utf-8")
            self.assertNotRegex(text, r"(?i)\bintake\b", path.name)
            self.assertNotRegex(text, r"(?<![\w&(])#\d+\b", path.name)

    def test_the_checklist_is_a_list_of_open_boxes(self):
        boxes = re.findall(r"^- \[ \] ", self.sections["5. Adopter checklist"], re.M)
        self.assertGreaterEqual(len(boxes), 10)


class Rules(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = PAGE.read_text(encoding="utf-8")
        cls.rules = rules(cls.text)
        cls.snippets = [s for s in FENCE.findall(cls.text)]

    def test_there_are_exactly_ten_rules_numbered_in_order(self):
        self.assertEqual([n for n, _ in self.rules], list(range(1, 11)))

    def test_each_rule_has_exactly_one_yaml_snippet(self):
        for n, body in self.rules:
            self.assertEqual(len(FENCE.findall(body)), 1, "rule %d" % n)

    def test_every_yaml_snippet_on_the_page_is_valid_yaml_and_a_mapping(self):
        self.assertGreaterEqual(len(self.snippets), 10)
        for i, snippet in enumerate(self.snippets, 1):
            with self.subTest(snippet=i):
                data = parse_yaml(snippet)
                self.assertIsInstance(data, dict, "snippet %d" % i)

    def test_every_job_in_a_snippet_has_a_timeout_and_a_runner(self):
        jobs_seen = 0
        for snippet in self.snippets:
            for name, job in (parse_yaml(snippet).get("jobs") or {}).items():
                jobs_seen += 1
                self.assertIsInstance(job.get("timeout-minutes"), int, name)
                self.assertIn("runs-on", job, name)
        self.assertGreaterEqual(jobs_seen, 5)

    def test_no_concurrency_group_is_keyed_on_the_branch_ref(self):
        groups = []
        for snippet in self.snippets:
            data = parse_yaml(snippet)
            blocks = [data.get("concurrency")] + [j.get("concurrency") for j in (data.get("jobs") or {}).values()]
            groups += [b["group"] for b in blocks if isinstance(b, dict)]
        self.assertGreaterEqual(len(groups), 3)
        for g in groups:
            self.assertNotIn("github.ref", g)

    def test_every_action_is_pinned_to_a_full_commit_sha(self):
        uses = [u for s in self.snippets for u in USES.findall(s)]
        self.assertTrue(uses)
        for u in uses:
            self.assertRegex(u, r"^[\w.-]+/[\w.-]+@[0-9a-f]{40}$")

    def test_the_named_cost_controls_appear_in_the_snippets(self):
        joined = "\n".join(self.snippets)
        for needle in ("cancel-in-progress", "needs.changes.outputs", "branches: [main]", "ready_for_review", "merge_group",
                       "cache:", "fail-fast",
                       "timeout-minutes", "workflow_run", "collaborators/", "--max-turns", "queue: max", "set -euo pipefail"):
            self.assertIn(needle, joined, needle)


class Rule2ChangedPaths(unittest.TestCase):
    """Runs rule 2's own diff script in a throwaway Git repository: renames, non-ASCII names, failure, other events."""

    @classmethod
    def setUpClass(cls):
        body = dict(rules(PAGE.read_text(encoding="utf-8")))[2]
        steps = parse_yaml(FENCE.findall(body)[0])["jobs"]["changes"]["steps"]
        cls.script = next(s["run"] for s in steps if s.get("id") == "diff")

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="rule2-"))
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        self.env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.tmp), "GIT_CONFIG_NOSYSTEM": "1",
                    "GIT_CONFIG_GLOBAL": os.devnull, "LC_ALL": "C", "RUNNER_TEMP": str(self.tmp)}
        self.git("init", "-q")
        self.write("apps/web/page.ts", "a\n")
        self.write("docs/guide.md", "a\n")
        self.commit()
        self.base = self.git("rev-parse", "HEAD").strip()

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def git(self, *args):
        done = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args], cwd=self.repo,
                              env=self.env, capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout

    def write(self, rel, text):
        path = self.repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "change")

    def run_script(self, event="pull_request", base=None):
        out = self.tmp / "output"
        out.write_text("", encoding="utf-8")
        env = dict(self.env, EVENT=event, PR_BASE=self.base if base is None else base, QUEUE_BASE="",
                   GITHUB_OUTPUT=str(out))
        done = subprocess.run(["bash", "-c", self.script], cwd=self.repo, env=env, capture_output=True, text=True,
                              timeout=60)
        return done.returncode, out.read_text(encoding="utf-8").strip()

    def test_a_documents_only_change_skips_the_web_tests(self):
        self.write("docs/guide.md", "b\n")
        self.commit()
        self.assertEqual(self.run_script(), (0, "web=false"))

    def test_a_change_in_the_watched_folder_runs_the_web_tests(self):
        self.write("apps/web/page.ts", "b\n")
        self.commit()
        self.assertEqual(self.run_script(), (0, "web=true"))

    def test_a_file_moved_out_of_the_watched_folder_runs_the_web_tests(self):
        (self.repo / "lib").mkdir(exist_ok=True)
        self.git("mv", "apps/web/page.ts", "lib/page.ts")
        self.commit()
        renamed = self.git("diff", "--name-only", "-M", self.base, "HEAD").split()
        self.assertEqual(renamed, ["lib/page.ts"], "control: plain rename detection hides the old path")
        self.assertEqual(self.run_script(), (0, "web=true"))

    def test_a_non_ascii_path_in_the_watched_folder_runs_the_web_tests(self):
        self.write("apps/web/zażółć.ts", "a\n")
        self.commit()
        quoted = self.git("diff", "--name-only", self.base, "HEAD").strip()
        self.assertTrue(quoted.startswith('"'), "control: Git quotes the name by default: %r" % quoted)
        self.assertEqual(self.run_script(), (0, "web=true"))

    def test_an_unreadable_comparison_fails_instead_of_skipping(self):
        code, output = self.run_script(base="0" * 40)
        self.assertNotEqual(code, 0)
        self.assertNotIn("web=false", output)

    def test_an_empty_base_fails_instead_of_skipping(self):
        code, output = self.run_script(base="")
        self.assertNotEqual(code, 0)
        self.assertEqual(output, "")

    def test_an_event_without_a_known_base_runs_everything(self):
        for event in ("push", "workflow_dispatch"):
            self.assertEqual(self.run_script(event=event), (0, "web=true"), event)


class ParserNegativeControls(unittest.TestCase):
    """The parser really rejects invalid YAML, so a passing snippet check means something."""

    def test_invalid_yaml_is_rejected(self):
        for bad in ("jobs:\n  a: [1, 2\n", "key: value\n  other: : x\n", "a:\n\tb: 1\n"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                parse_yaml(bad)

    def test_valid_yaml_round_trips_to_data(self):
        self.assertEqual(parse_yaml("a:\n  b: [1, 2]\n"), {"a": {"b": [1, 2]}})

    def test_a_snippet_without_a_timeout_would_be_caught(self):
        job = parse_yaml("jobs:\n  t:\n    runs-on: ubuntu-24.04\n    steps: []\n")["jobs"]["t"]
        self.assertNotIsInstance(job.get("timeout-minutes"), int)

    def test_a_tag_pin_would_be_caught(self):
        self.assertNotRegex("actions/checkout@v7", r"^[\w.-]+/[\w.-]+@[0-9a-f]{40}$")


if __name__ == "__main__":
    unittest.main()
