"""Coding v7.0.0: the new rules are in the pages they belong to, in the words that matter, and
the examples in those pages work. The new scripts' own tests are in playbooks/coding/CONTROL/tests.

Run: python3 -I -m unittest discover -s tests -v   (from the repository root)
"""
from __future__ import annotations

import json
import os
import re
import select
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLAYBOOK = ROOT / "playbooks" / "coding"
GUARDS = PLAYBOOK / "CONTROL" / "scripts"


def part(name: str, heading: str) -> str:
    """One section of a page, whatever the heading's level."""
    text = (PLAYBOOK / name).read_text(encoding="utf-8")
    found = re.findall(r"(?ms)^#{2,3} (?:\d+\. )?%s\n(.*?)(?=^#{2,3} |\Z)" % re.escape(heading), text)
    if len(found) != 1:
        raise AssertionError("%s: %d sections named %r" % (name, len(found), heading))
    return found[0]


class Words(unittest.TestCase):
    def has(self, text, *words):
        for w in words:
            self.assertIn(w, text)


class EverySectionIsThere(Words):
    def test_each_accepted_section_is_in_the_page_it_names(self):
        for name, headings in {
            "BOOTSTRAP/QUALITY_BASELINE.md": ("Tests that meet the real thing", "Manual and exploratory testing", "Performance and scale", "Browsers, devices and languages"),
            "MASTER_PLAYBOOK.md": ("Reviews that find the gaps",),
            "CONTROL/RELEASE_ENFORCEMENT.md": ("Releases that ship what was tested",),
            "CONTROL/WATCHDOG_SETUP.md": ("Housekeeping probe",),
            "CONTROL/README.md": ("Guards on a shared machine", "Every tool that can start work"),
            "OPERATIONS/DISK.md": ("Where a job's temporary folder is", "Shared hosts"),
            "BOOTSTRAP/FIRST_HOUR.md": ("Every agent starts from the playbook",),
            "AGENTS/lead.md": ("A lead that keeps moving",),
            "OPERATIONS/OBSERVABILITY_AND_RECOVERY.md": ("Owner alerts use fixed wording", "Watchers that do not hide alerts", "Databases", "On call"),
            "BOOTSTRAP/AGENT_HOST_AND_CI.md": ("Containers",),
            "BOOTSTRAP/TECHNOLOGY_DEFAULTS.md": ("Choosing a technology",),
            "OPERATIONS/LESSONS_AND_IMPROVEMENT.md": ("Debt has a share", "Weekly self-improvement retro"),
            "OPERATIONS/ELEVATED_MODE.md": ("Elevated mode: mechanisms that exist",),
            "OPERATIONS/AGENT_TEAM_CONVENTIONS.md": ("Small traps",),
            "SECURITY/CONTINUOUS_SECURITY.md": ("Every project keeps its own secret guard", "What both checks must do", "Prove it with a realistic fake",
                                                "If the session cannot be guarded", "Limits of the two checks"),
        }.items():
            for heading in headings:
                body = part(name, heading)
                self.assertGreater(len(body.split()), 25, (name, heading))
                self.assertNotRegex(body, r"(?m)^Joins |^These join|^This joins")

    def test_the_numbered_rules_are_whole(self):
        for name, heading, letter, last in (("BOOTSTRAP/QUALITY_BASELINE.md", "Tests that meet the real thing", "T", 24),
                                            ("MASTER_PLAYBOOK.md", "Reviews that find the gaps", "R", 12),
                                            ("CONTROL/RELEASE_ENFORCEMENT.md", "Releases that ship what was tested", "S", 12)):
            self.assertEqual(re.findall(r"(?m)^- \*\*%s(\d+)\. " % letter, part(name, heading)), [str(n) for n in range(1, last + 1)])

    STALE = r"(?i)-rc\.\d|candidate: not released|coding-6\.13|OPERATIONS_ADDITIONS|TESTING_AND_REVIEW|SECRET_GUARD\.md|GAPS\.md"
    HISTORY = ("CHANGELOG.md", "VALIDATION.md")      # the pages that say what an earlier candidate was

    @staticmethod
    def current_candidate():
        """The playbook's own candidate number, from the registry."""
        entry = next(p for p in json.loads((ROOT / "releases.json").read_text(encoding="utf-8"))["packages"] if p["id"] == "coding")
        return entry["version"]

    @staticmethod
    def rc_number(current: str):
        m = re.fullmatch(r"8\.1\.0-rc\.([1-9]\d*)", current)
        return int(m.group(1)) if m else None

    def stale_in(self, name: str, text: str, current: str) -> bool:
        """True when a page still names a candidate number it should not: any number but the registry's, and the one before it
        only on the pages that keep history."""
        text = re.sub(r"(?m)^\| \[[a-z-]+\]\(\.\./\.\./recipes/.*$", "", text)       # the recipe table states each recipe's own version
        number = self.rc_number(current)       # the earlier candidates stay on the pages that keep history; after the release, all of them
        earlier = {"8.1.0-rc.%d" % k for k in range(1, (number if number is not None else 1000))}
        keep = {current} | (earlier if name in self.HISTORY else set())
        # Whole tokens only: rc.20 is not rc.2 and rc.10 is not rc.1.
        text = re.sub(r"(?<![0-9.])8\.1\.0-rc\.\d+(?![\w]|\.\d)", lambda m: "8.1.0" if m.group(0) in keep else m.group(0), text)
        return re.search(self.STALE, text) is not None

    def test_no_page_still_calls_itself_a_candidate_or_names_the_old_folder(self):
        current = self.current_candidate()
        self.assertRegex(current, r"^(8\.(1\.0(-rc\.\d+)?|[2345678]\.0)|9\.0\.0|1[012]\.0\.0)$")
        for page in PLAYBOOK.rglob("*.md"):
            self.assertFalse(self.stale_in(page.name, page.read_text(encoding="utf-8"), current), page.name)

    def test_an_unknown_candidate_number_is_found_on_any_page_and_the_earlier_one_only_where_history_is_kept(self):
        current = self.current_candidate()
        n = self.rc_number(current) or 1000
        earlier = "8.1.0-rc.%d" % (n - 1)
        self.assertTrue(self.stale_in("START_HERE.md", "Candidate 8.1.0-rc.999: open for field testing", current))
        # Under a candidate number any other candidate number is stale on every page; once the release stands, every candidate number is history, which the change log keeps.
        self.assertEqual(self.stale_in("CHANGELOG.md", "Version v8.1.0-rc.999, 26 December 2026", current), self.rc_number(current) is not None)
        if n > 1:
            self.assertTrue(self.stale_in("START_HERE.md", "Candidate %s: open for field testing" % earlier, current))
            self.assertFalse(self.stale_in("CHANGELOG.md", "Version v%s, 25 December 2026" % earlier, current))
            self.assertFalse(self.stale_in("CHANGELOG.md", "Version v8.1.0-rc.1, 25 December 2026", current))
        self.assertFalse(self.stale_in("START_HERE.md", "Candidate %s: open for field testing" % current, current))

    def test_a_longer_number_with_the_same_start_is_not_the_candidate(self):
        current = self.current_candidate()
        n = self.rc_number(current) or 1000
        self.assertTrue(self.stale_in("START_HERE.md", "Candidate 8.1.0-rc.%d0: open for field testing" % n, current))
        self.assertTrue(self.stale_in("START_HERE.md", "Candidate 8.1.0-rc.%d.1: open for field testing" % n, current))
        self.assertTrue(self.stale_in("CHANGELOG.md", "Version v8.1.0-rc.%d0, 25 December 2026" % n, current))
        self.assertTrue(self.stale_in("VALIDATION.md", "carried from 8.1.0-rc.%d0" % n, current))
        if n > 1:
            self.assertFalse(self.stale_in("CHANGELOG.md", "Version v8.1.0-rc.1, then v%s." % current, current))

    def test_every_file_the_changed_pages_name_exists(self):
        seen = 0
        for page in (p for p in PLAYBOOK.rglob("*.md") if p.name != "CHANGELOG.md"):    # the change log keeps old names as history
            for path in re.findall(r"`((?:AGENTS|BOOTSTRAP|CONTROL|OPERATIONS|ROUTES|SECURITY|TEMPLATES)/[\w/]+\.(?:md|py|json|yml))`", page.read_text(encoding="utf-8")):
                self.assertTrue((PLAYBOOK / path).is_file(), (page.name, path))
                seen += 1
        self.assertGreater(seen, 100)


class SecretsFromDayOne(Words):
    def test_the_first_hour_asks_for_both_checks_before_work_starts(self):
        text = (PLAYBOOK / "BOOTSTRAP/FIRST_HOUR.md").read_text(encoding="utf-8")
        day_one = text.split("## First-hour checklist")[1].split("\n## ")[0]
        self.has(day_one, "own secret guard is installed in project-level settings", "own CI secret scan is a required check",
                 "refused when the scanner was missing", "belongs to another project", "**not qualified**")
        self.assertIn("both are there on day one", text)

    def test_no_other_page_puts_the_secret_scan_off(self):
        self.assertIn("scanners other than the secret guard and the CI secret scan", (PLAYBOOK / "MASTER_PLAYBOOK.md").read_text(encoding="utf-8"))

    def test_the_checks_fail_closed_and_an_unguarded_session_is_restricted(self):
        self.has(part("SECURITY/CONTINUOUS_SECURITY.md", "What both checks must do"), "**Fail closed.**", "**Never show the match.**", "**Use exact allowances only.**", "T1 change")
        self.has(part("SECURITY/CONTINUOUS_SECURITY.md", "If the session cannot be guarded"), "**not qualified**", "no access to real credentials", "a person checks any text")
        self.has(part("SECURITY/CONTINUOUS_SECURITY.md", "Prove it with a realistic fake"), "without pushing a key-shaped text", "that refusal stands")


class Reviews(Words):
    def test_two_rounds_and_who_may_accept_what(self):
        text = (PLAYBOOK / "OPERATIONS/AGENT_TEAM_CONVENTIONS.md").read_text(encoding="utf-8")
        rule, = re.findall(r"(?m)^17\. \*\*Two review rounds, then an exit:\*\* .+$", text)
        self.has(rule, "at most two rounds", "OPEN, CLOSED_WITH_EVIDENCE, MITIGATED or DISPROVEN", "a T1 finding or a critical finding needs the owner",
                 "the changed tree is still rechecked", "a critical DA finding still blocks its release")
        self.assertEqual([int(n) for n in re.findall(r"(?m)^(\d+)\. ", text)], list(range(1, 28)))

    def test_every_reviewer_is_pointed_at_the_rules(self):
        for name in ("independent-verifier", "combined-reviewer", "devils-advocate"):
            self.has((PLAYBOOK / "AGENTS" / (name + ".md")).read_text(encoding="utf-8"), "**Reviews that find the gaps:**", "convention 17")


class NotMoreThanNeeded(Words):
    def test_three_breaks_are_for_t1_support_is_told_where_there_is_one_and_three_of_the_leads_lines_are_duties(self):
        self.has(part("MASTER_PLAYBOOK.md", "Reviews that find the gaps"), "**R1. At least three mutations for T1.**", "For T2, the negative control")
        self.has(part("CONTROL/RELEASE_ENFORCEMENT.md", "Releases that ship what was tested"), "Only where there is a support team")
        text = part("AGENTS/lead.md", "A lead that keeps moving")
        duty, advice = text.split("Advice, not a duty")
        self.assertEqual(re.findall(r"(?m)^- \[ \] \*\*(.+?)\*\*", duty), ["Never idle on one blocker.", "Release what is ready.", "Stop a silent agent."])
        self.has(duty, "a written queue", "has started the next item")
        self.assertNotIn("- [ ]", advice)
        self.assertEqual(len(re.findall(r"(?m)^- \*\*", advice)), 4)


class WeeklyRetro(Words):
    def test_the_duty_follows_the_recipe_and_never_makes_a_second_weekly_review(self):
        text = part("OPERATIONS/LESSONS_AND_IMPROVEMENT.md", "Weekly self-improvement retro")
        self.has(text, "Hold one every week with the recipe", "`weekly-retro`", "which has its own check", "not a second one", "**Failure signals:**", "**Metric:**")
        for gone in ("WEEKLY_RETRO", "proposed separately", "are approved", "SHA-256"):
            self.assertNotIn(gone, text)
        self.assertNotRegex(text, r"[0-9a-f]{64}")


class OwnersQueue(Words):
    def test_every_ask_is_complete_and_names_a_further_approval(self):
        text = part("MASTER_PLAYBOOK.md", "Owner interface and state")
        self.has(text, "**since**", "**recommend**", "**if no answer**", '"yes (then one approval)"', "check_asks.py")


class StartAndAlert(Words):
    def test_start_up_instructions_cover_four_points_in_the_teams_own_words(self):
        text = part("BOOTSTRAP/FIRST_HOUR.md", "Every agent starts from the playbook")
        self.assertEqual(re.findall(r"(?m)^(\d)\. ", text), ["1", "2", "3", "4"])
        self.has(text, "in the team's own words", "Never idle", "Lead helpers", "retro", "a person has checked", "what does it instead",
                 "it reads the change and gives the verdict itself")

    def test_every_way_to_start_work_gets_the_same_guard_and_the_same_test(self):
        text = part("CONTROL/README.md", "Every tool that can start work")
        self.assertEqual(text.count("- [ ] "), 3)
        self.has(text, "scheduler, task board", "the same guard on the same fields", "through each tool, and each refused it")

    def test_an_owner_alert_carries_no_chosen_text(self):
        self.has(part("OPERATIONS/OBSERVABILITY_AND_RECOVERY.md", "Owner alerts use fixed wording"),
                 "only with counts, times and names from a fixed list", "never through the alert sender")


class ModelChoice(Words):
    RULE = (
        "**Model choice.** The lead chooses a model for every agent it starts, and names it when it starts the agent. "
        "Use a smaller model for bounded work that is easy to check, and a stronger one for hard judgement, design, "
        "security or anything costly to get wrong. An agent never gets the lead's model only because the lead runs on "
        "it. Use the most expensive model only for a stated reason, recorded with the task. The Devil's Advocate and "
        "the verifier run on a model at least as capable as the one that did the work they check. Use only models the "
        "business has approved for the data, follow any model or spending limit the owner has set, and change a choice "
        "on measured quality and cost. In Claude Code, an agent started without a named model normally runs on the "
        "lead's model, so always name one. If the platform cannot set a model for each agent, tell the owner. "
        "Managed settings can override the choice, so check which model an agent actually ran on before you rely on its "
        "review.")

    def test_the_lead_chooses_and_names_the_model(self):
        self.has((PLAYBOOK / "AGENTS/lead.md").read_text(encoding="utf-8"), self.RULE + "\n", "**The lead's own model:**")

    def test_no_role_file_sets_a_model(self):
        roles = sorted(p for p in (PLAYBOOK / "AGENTS").glob("*.md") if p.name != "README.md")
        self.assertEqual(len(roles), 7)
        for f in roles:
            with self.subTest(f.name):
                # templates v4: no model key in the front matter; the model line is in the body
                self.assertEqual(re.findall(r"(?mi)^\s*model\s*:", f.read_text(encoding="utf-8").split("\n---\n")[0]), [])
                self.assertEqual(len(re.findall(r"(?m)^Model: the lead names the model when it starts this agent[.;]", f.read_text(encoding="utf-8"))), 1)

    def test_the_other_pages_point_at_that_rule(self):
        for name, pattern in (("MASTER_PLAYBOOK.md", r"(?m)^3\. Tune model by.*$"), ("MASTER_PLAYBOOK.md", r"(?m)^.*Agent model selection.*$"),
                              ("CORE_RULES.md", r"(?m)^.*choose.{0,20}model.*$"), ("OPERATIONS/SCOUTING.md", r"(?m)^- \*\*Model choice\.\*\* The scout brief.*$"),
                              *((("AGENTS/%s.md" % n), r"(?m)^\*\*Model use:\*\*.*$") for n in (
                                  "combined-reviewer", "devils-advocate", "independent-verifier", "scout", "ux-reviewer"))):
            with self.subTest(name + pattern):
                found = re.findall(pattern, (PLAYBOOK / name).read_text(encoding="utf-8"))
                self.assertEqual(len(found), 1)
                self.has(found[0], "AGENTS/lead.md")

    def test_who_copied_the_role_files_is_told_to_remove_the_line_there_too(self):
        self.has(part("CHANGELOG.md", "If you are on 6.12"), "`model: inherit`", "`.claude/agents/`", "unless the lead names one at each start")


class NothingPrivate(unittest.TestCase):
    """Nothing in the package points at a record that its reader does not have, or tells a story about its makers."""
    PATTERNS = {
        "private record number": r"\b(?:ADR|RM|RR|DR|XFI|PB|INC|CC-PB\d+)-?\d+\b|\bK-\d+\b",
        "private record": r"(?i)programme[ ]evidence|field (?:observation|lesson|feedback|evidence|report|follow-up)"
                          r"|gap (?:analysis|analyses|list|map)|identified gaps|scope analysis",
        "who sent it": r"(?i)(?:adopters?'?|contributor'?s?|customers?'?) (?:feedback|suggestion|report)s?\b(?! (?:form|widget|task))",
        "one case": r"\b[Aa]dopter [A-Z]\b|\b(?:[Oo]ne|[Aa]t an) adopter\b",
        "a story about us": r"(?i)\bour own (?:lesson|experience|team|project)|\bwe used to\b|\bwe (?:found|learned|learnt|lost|saw)\b",
        "a review the reader cannot open": r"Codex (?:review|round|saw|found|check)|as Codex\b|(?i:review of [0-9a-f]{7}\b)|\bas at [0-9a-f]{7}\b",
    }

    def test_no_file_of_the_package_holds_one(self):
        files = [f for f in sorted(PLAYBOOK.rglob("*")) if f.is_file() and f.name != "MANIFEST.sha256" and "__pycache__" not in f.parts]
        self.assertGreater(len(files), 100)
        for kind, pattern in self.PATTERNS.items():
            hits = ["%s:%d" % (f.relative_to(PLAYBOOK), n) for f in files
                    for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1) if re.search(pattern, line)]
            with self.subTest(kind):
                self.assertEqual(hits, [])

    def test_the_patterns_catch_the_family_and_leave_ordinary_words_alone(self):
        def kinds(text):
            return [k for k, p in self.PATTERNS.items() if re.search(p, text)]
        for bad in ("see ADR-0012", "RM-04 applies", "RR-7", "decided as K" + "-1", "programme" + " evidence", "Field observations show", "a private gap" + " analysis",
                    "Source: adopter" + " feedback", "a contributor's suggestion", "Our own lesson: be brief", "we used to run it twice",
                    "Codex review of 1234abc", "as at 1234abc", "one adopter"):
            with self.subTest(bad):
                self.assertTrue(kinds(bad))
        for good in ("SHA-256", "UTF-8", "the team's weekly retro", "customer feedback form", "a review of the change", "specific coverage gap",
                     "Codex CLI", "field names", "R-01"):
            with self.subTest(good):
                self.assertEqual(kinds(good), [])


class SharedGuard(Words):
    """A guard for a whole machine protects its project's live assets from every session, and runs only reviewed code."""

    def setUp(self):
        self.text = part("CONTROL/README.md", "Guards on a shared machine")

    def test_live_assets_are_protected_from_every_session(self):
        cases = dict(re.findall(r"^  \| (.+?) \| (\w+) \|$", self.text, re.M))
        cases.pop("Call")
        self.assertEqual(sorted(cases.values()), ["act"] * 4 + ["block"] * 6 + ["ignore"] * 2)
        for words, result in (("names the live database", "block"), ("reads the project's credentials folder", "block"), ("names no target", "block"),
                              ("folder that cannot be told", "block"), ("target cannot be read from the call", "block"), ("a copy of the hook", "block"),
                              ("near namesake", "ignore"), ("another project's own file", "ignore")):
            self.assertEqual([r for c, r in cases.items() if words in c], [result], words)
        self.assertIn("only after the target has been ruled out", self.text)

    def test_a_pass_is_a_fresh_session_stopped_by_this_guard(self):
        self.has(self.text, "a new session", "names this guard", "Any other refusal", "NOT CHECKED")

    def test_the_hook_runs_an_installed_copy_and_claims_nothing_more(self):
        self.has(self.text, "an installed copy of the reviewed commit", "no agent can write to", "record it as NOT CHECKED")
        self.assertNotIn("```", self.text)


class SharedHosts(Words):
    def test_a_job_removes_only_what_is_its_own(self):
        text = part("OPERATIONS/DISK.md", "Shared hosts").split("*Clean up what you brought.*")[1].split("\n  - ")[0]
        self.has(text, "its own label", "only what carries that label", "Images are shared", "even one that this job pulled", "until its owners have released it")

    def test_the_table_of_copies_says_the_same_about_images(self):
        row, = re.findall(r"(?m)^\| Containers, volumes, networks .*$", (PLAYBOOK / "OPERATIONS/DISK.md").read_text(encoding="utf-8"))
        self.has(row, "images are shared and stay until their owners release them", "never a host-wide prune")

    def test_a_wait_for_ci_stops_on_an_error(self):
        text = part("OPERATIONS/DISK.md", "Shared hosts").split("**End what you started.**")[1].split("\n- **")[0]
        self.has(text, "Try the status command once", "an error", "is reported at once", "no run at all", "time limit")

    def test_a_pass_names_what_ran_and_a_refused_run_is_not_one(self):
        text = part("CONTROL/RELEASE_ENFORCEMENT.md", "Releases that ship what was tested").split("**S9. ")[1]
        self.has(text, "its scope and its exit code", "refused, exit 75", "never as a pass", "same commit", "not yet verified")


class Examples(unittest.TestCase):
    def test_a_new_alert_beside_a_known_one_arrives_at_once(self):
        block = self.mute_block("2999-12-31")
        p = subprocess.Popen(["/bin/sh", "-c", block], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        self.addCleanup(p.stdout.close)
        self.addCleanup(p.wait)
        self.addCleanup(p.stdin.close)
        p.stdin.write(b"disk low: cache\ndisk low: cache; watcher stale\n")
        p.stdin.flush()                                 # the pipe stays open: a step that buffers would say nothing yet
        self.assertTrue(select.select([p.stdout], [], [], 20)[0], "the new alert was held back")
        self.assertEqual(p.stdout.readline(), b"watcher stale\n")

    @staticmethod
    def mute_block(date):
        block = re.search(r"```sh\n(python3 -u.*?)```", part("OPERATIONS/OBSERVABILITY_AND_RECOVERY.md", "Watchers that do not hide alerts"), re.S).group(1)
        assert block.count("2027-03-31") == 1
        assert block.count("datetime.date.today()") == 1
        return block.replace("2027-03-31", date).replace("datetime.date.today()", "datetime.date(2030, 6, 15)")

    def test_a_mute_returns_after_its_expiry_and_others_always_pass(self):
        import datetime
        today = datetime.date(2030, 6, 15)      # one fixed day for the dates and for the example, which would otherwise read the clock itself
        feed = b"disk low: cache; watcher stale\n"
        for date, want in ((today - datetime.timedelta(days=1), b"disk low: cache\nwatcher stale\n"), (today + datetime.timedelta(days=1), b"watcher stale\n"),
                           (today, b"watcher stale\n"), ("soon", b"disk low: cache\nwatcher stale\n")):
            r = subprocess.run(["/bin/sh", "-c", self.mute_block(str(date))], input=feed, capture_output=True, timeout=20)
            self.assertEqual(r.stdout, want, date)

    def test_the_time_limit_example_ends_a_long_command(self):
        line = re.search(r"`(perl -e 'alarm.*?') 600 command`", part("OPERATIONS/AGENT_TEAM_CONVENTIONS.md", "Small traps")).group(1)
        started = time.monotonic()
        self.assertNotEqual(subprocess.run(["/bin/sh", "-c", line + " 1 sleep 30"], stderr=subprocess.DEVNULL).returncode, 0)
        self.assertLess(time.monotonic() - started, 20)


class RulesAddedToThePages(Words):
    """Each rule added to a page is in that page, in the words that matter. A test runs the check on text with a phrase
    removed, so that a check which can never fail is noticed."""

    RULES = (
        ("BOOTSTRAP/QUALITY_BASELINE.md", "own adapters to a database or service", "the real adapter runs against a fake transport"),
        ("BOOTSTRAP/QUALITY_BASELINE.md", "List the security behaviours taken from a dependency", "the test is never edited to let the update through"),
        ("BOOTSTRAP/QUALITY_BASELINE.md", "**T8. Absence is not an answer.**", "An empty, filtered or unreadable answer confirms nothing", "never the value that looks safe"),
        ("BOOTSTRAP/QUALITY_BASELINE.md", "**T9. An override must not move credentials.**", "service access record", "and only over https; both the host and the https scheme are checked before the token is read", "may use http but only with a synthetic credential, never a real one", "an unlisted https host included", "a listed remote host over plain http each give an error, no request and an unopened token file"),
        ("BOOTSTRAP/QUALITY_BASELINE.md", "**T10. Mask on the server.**", "never only in the page that shows it"),
        ("OPERATIONS/AGENT_TEAM_CONVENTIONS.md", "what the helper will leave behind", "removes exactly those"),
        ("OPERATIONS/AGENT_TEAM_CONVENTIONS.md", "A decoy passes every guard except the one under test", "the number caught must not fall"),
        ("OPERATIONS/AGENT_TEAM_CONVENTIONS.md", "27. **CI is down:**", "do not wait for or poll CI", "One ordered merge plan", "every hour", "must pass on each pull request's current revision before it merges, and again after a dependency lands", "holds that pull request and whatever depends on it", "A safety stop is not delayed by an outage", "stays held"),
        ("OPERATIONS/AGENT_TEAM_CONVENTIONS.md", "one named decision owner, recorded in the project's convention register", "fails loudly when the secret is empty", "also matches the shell that runs it", "identical to one already queued or running",
         "waits for input"),
        ("OPERATIONS/OBSERVABILITY_AND_RECOVERY.md", "Pin what the provider manages", "Never mute a whole class of alert", "with a reason and an expiry date",
         "a count for every flag type, zero included", "with its age", "retries only a 502, 503 or 504", "never overwrites its baseline", "one lock order"),
        ("BOOTSTRAP/SERVICE_ACCESS.md", "ask the owner for it once", "A dated cut-off ships with its client change", "standing daily call through the real path",
         "One token per purpose", "bulk edit of a shared system has a named owner"),
        ("CONTROL/WATCHDOG_SETUP.md", "LaunchAgent) loads only after a graphical login", "the account owner installs a LaunchDaemon that runs as the agent's user", "list the ones that already exist",
         "last run is older than the job's period plus a margin"),
        ("CONTROL/RELEASE_ENFORCEMENT.md", "is not hotfixed to production", "neither switched off nor loosened", "independent, time-limited waiver", "the record names the evidence and the authorised reviewer", "ordinary response and release gates stay in force", "its SHA equals the shipped SHA", "schema-only copies",
         "apply all, roll back all, apply again", "read the schema of every environment it reaches"),
        ("OPERATIONS/ELEVATED_MODE.md", "\"Review in 30 days\" is not \"expires in 30 days\"", "an unlabelled date is an expiry", "A passed expiry ends the approval", "A passed review date pauses elevated actions", "Missing evidence denies", "REVIEWED <new date>", "a date or label that cannot be read means DENY", "within three days raises a flag"),
        ("FORMS/ELEVATED_MODE.md", "an expiry or a review date", "unlabelled means expiry)", "unlabelled means expiry;", "a passed expiry ends this approval", "pauses it until the owner records", "elevated actions pause until the owner records"),
        ("OPERATIONS/GITHUB.md", "list its members, because the group notifies each of them"),
        ("OPERATIONS/DISK.md", "measured first on a small sample"),
        ("SECURITY/SETUP_RECIPES.md", "never a wildcard and never by turning the rule off"),
        ("MASTER_PLAYBOOK.md", "the parked ask lists the routes tried and a date to look again", "**R8. Counts behind a new refusal.**", "never as a silent refusal",
         "**R9. Every rule of the validator.**"),
        ("AGENTS/lead.md", "is not a report while an action flag is open", "lists new items (issues, pull requests) and the ones still unanswered",
         "A freeze is the owner's decision", "A safety stop is not a freeze and still applies at once", "keeps working meanwhile"),
    )

    @staticmethod
    def gaps(pages, rules):
        return [(name, w) for name, *words in rules for w in words if w not in pages[name]]

    @staticmethod
    def bare_pgrep(text):
        return [p for p in re.findall(r"pgrep -f\s+[\"']?([^\s`;|&\"']+)", text) if not re.search(r"\[[^\]]\]", p) and p != "NAME"]

    def pages(self):
        return {name: (PLAYBOOK / name).read_text(encoding="utf-8") for name, *_ in self.RULES}

    def test_every_added_rule_is_in_its_page(self):
        self.assertEqual(self.gaps(self.pages(), self.RULES), [])

    def test_a_check_that_can_fail_finds_a_removed_phrase(self):
        for name, *words in self.RULES:
            for w in words:
                pages = self.pages()
                pages[name] = pages[name].replace(w, "")
                self.assertIn((name, w), self.gaps(pages, self.RULES))

    def test_no_shipped_file_waits_on_a_bare_pgrep_pattern(self):
        seen = 0
        for path in PLAYBOOK.rglob("*"):
            if path.is_file() and path.suffix in (".md", ".py", ".sh", ".json", ".yml"):
                self.assertEqual(self.bare_pgrep(path.read_text(encoding="utf-8")), [], path.name)
                seen += 1
        self.assertGreater(seen, 100)
        self.assertEqual(self.bare_pgrep("while pgrep -f server; do sleep 1; done"), ["server"])
        self.assertEqual(self.bare_pgrep("while pgrep -f /opt/example/worker; do sleep 1; done"), ["/opt/example/worker"])
        self.assertEqual(self.bare_pgrep('while pgrep -f "$worker"; do sleep 1; done'), ["$worker"])   # refused as written, not resolved
        self.assertEqual(self.bare_pgrep("pgrep -f NAME"), [])                                          # the documented placeholder
        self.assertEqual(self.bare_pgrep('while pgrep -f "[s]erver"; do sleep 1; done'), [])
        self.assertEqual(self.bare_pgrep('while pgrep -f "/opt/example/[w]orker"; do sleep 1; done'), [])


class GateAndSilenceRules(Words):
    """The local-gate, overturned-review and silent-helper rules. Each condition is a (phrase, reverse) pair: the page must hold
    the phrase once, and a check must find the gap both when the phrase is removed and when it is replaced by its reverse."""

    CONV = "OPERATIONS/AGENT_TEAM_CONVENTIONS.md"
    RULES = (
        (CONV, (
            ("is a new, empty folder with its own index, holding a checkout of the frozen commit", "is the working folder as it stands, with its old index, holding a checkout of some commit"),
            ("with every required submodule checked out at its recorded commit, all before any install or build", "with no submodule checked out, all after any install or build"),
            ("The gate fails, and no PASS is recorded, when `HEAD` is not the frozen commit", "The gate passes, and a PASS is recorded, when `HEAD` is not the frozen commit"),
            ("when `git ls-files` and `git ls-tree -r --name-only HEAD` differ", "when `git ls-files` and `git ls-tree -r --name-only HEAD` match"),
            ("when `git status --porcelain --ignored` prints anything", "when `git status --porcelain --ignored` prints nothing"),
            ("an edited file keeps both lists equal", "an edited file makes both lists differ"),
            ("when a required submodule is not at its recorded commit", "when a required submodule is at its recorded commit"),
            ("run inside every submodule and nested ones (`git submodule foreach --recursive 'git status --porcelain --ignored'`), prints a file", "run only at the top level, prints a file"),
            ("leave an ignored file at the top or inside a submodule, or leave out a submodule, and the gate fails", "leave an ignored file at the top or inside a submodule, or leave out a submodule, and the gate passes"),
            ("each check that branch protection requires has a local step, or an entry with its reason on the list of checks that run only in CI", "no check that branch protection requires has a local step, or an entry with its reason on the list of checks that run only in CI"),
            ("which the project owner or whoever the owner names maintains", "which anyone on the team maintains"),
            ("a project test fails when a required job has neither", "a project test passes when a required job has neither"),
            ("The verdict is a separate question", "The verdict is the same question as local coverage"),
            ("every check that the target branch's effective rules require, renamed and matrix jobs included, has an explicit `success` on the reviewed revision", "every check that the target branch's old rules require, renamed and matrix jobs left out, has an explicit `success` on some earlier revision"),
            ("Skipped, neutral, cancelled, missing or pending is not success", "Skipped, neutral, cancelled, missing or pending is success"),
            ("a local run never replaces it", "a local run replaces it"),
            ("a conditional job that never ran holds the merge", "a conditional job that never ran lets the merge go"),
            ("every use of the exception or allow-list entry that cites it is suspended at once, and nobody relies on it meanwhile", "every use of the exception or allow-list entry that cites it stays in force, and everybody relies on it meanwhile"),
            ("The owner who may change that record then updates or removes it, and nobody else edits it", "Anyone then updates or removes that record, and the owner never edits it"),
            ("The overturning review names the records that cite it", "The overturning review need not name the records that cite it"),
            ("When a later review overturns an approval or acknowledgement", "When a later review confirms an approval or acknowledgement"),
        )),
        ("MASTER_PLAYBOOK.md", (
            ("**R10. Every required check is accounted for.**", "**R10. A required check may be left out.**"),
            ("matches each check the target branch requires to a local step the gate ran or to a CI-only list entry", "matches no check the target branch requires to a local step the gate ran or to a CI-only list entry"),
            ("reads an explicit `success` for it on the reviewed revision", "reads any result for it on any revision"),
            ("skipped, neutral, cancelled, missing or pending is a finding", "skipped, neutral, cancelled, missing or pending is not a finding"),
            ("a local run never replaces it", "a local run replaces it"),
        )),
        ("AGENTS/independent-verifier.md", (("apply R1 to R3, R6, R7 and R10 of", "apply R1 to R3, R6 and R7, but not R10, of"),)),
        ("AGENTS/combined-reviewer.md", (("apply R1 to R3, R6, R7 and R10 of", "apply R1 to R3, R6 and R7, but not R10, of"),)),
        ("AGENTS/lead.md", (
            ("A helper runs its checks in the foreground", "A helper runs its checks in the background"),
            ("every helper job has a hard deadline agreed in its brief", "no helper job has a hard deadline"),
            ("Three duties at every routine check;", "One duty at every routine check;"),
            ("- [ ] **Stop a silent agent.**", "- **Stop a silent agent.**"),
            ("within a period the team sets (30 minutes is a starting point)", "within a period the helper sets (30 minutes is a starting point)"),
            ("by looking for progress on the job itself", "by looking at the helper's own report of progress"),
            ("new files or output that are not only repeated retry logs", "new files or output that are only repeated retry logs"),
            ("for a completion or exit record, and for the deadline, never by its status word", "for its status word, never for a completion or exit record or the deadline"),
            ("A healthy job that is quiet until it ends is not stopped before its deadline", "A healthy job that is quiet until it ends is stopped before its deadline"),
            ("a job that only repeats retry logs is not making progress and is stopped", "a job that only repeats retry logs is making progress and is not stopped"),
            ("A helper with no live process and no completion record, or past its deadline, is stopped", "A helper with a live process or a completion record, and within its deadline, is stopped"),
            ("what it started is ended", "what it started is left running"),
            ("the task is restarted or its pushed revision goes to review, so no work is lost silently", "the task is archived, so work may be lost silently"),
        )),
        ("AGENTS/implementer.md", (("Run your checks in the foreground, never detached", "Run your checks in the background, detached"),)),
    )

    @staticmethod
    def gaps(pages, rules):
        return [(name, p) for name, pairs in rules for p, _ in pairs if p not in pages[name]]

    def pages(self):
        return {name: (PLAYBOOK / name).read_text(encoding="utf-8") for name, _ in self.RULES}

    def test_every_rule_is_in_its_page_once(self):
        pages = self.pages()
        self.assertEqual(self.gaps(pages, self.RULES), [])
        for name, pairs in self.RULES:
            for phrase, reverse in pairs:
                self.assertEqual(pages[name].count(phrase), 1, phrase)
                self.assertNotEqual(phrase, reverse)
                self.assertNotIn(reverse, pages[name])

    def test_a_check_that_can_fail_finds_each_condition_removed_or_reversed(self):
        for name, pairs in self.RULES:
            for phrase, reverse in pairs:
                for text in ("", reverse):
                    pages = self.pages()
                    pages[name] = pages[name].replace(phrase, text)
                    self.assertIn((name, phrase), self.gaps(pages, self.RULES), (phrase, text))


class DeliveryRules(GateAndSilenceRules):
    """Rules on tests, flakes, the emergency lane, parked cards, guard refusals and promises. Same check as above: each
    sentence that decides something (stop, refuse, who, what counts) is in its page once, and found missing when removed or reversed."""

    CONV = "OPERATIONS/AGENT_TEAM_CONVENTIONS.md"
    QB = "BOOTSTRAP/QUALITY_BASELINE.md"
    RULES = (
        (QB, (
            ("A listed flow with no named test is a finding at review", "A listed flow with no named test passes review"),
            ("The test asserts the decision, not only that nothing crashed", "The test asserts only that nothing crashed"),
            ("A test that uses random input prints its seed", "A test that uses random input hides its seed"),
            ("When a change to it is made in response to a failure, the person making the change first reruns the failing seed alone", "When a change to it is made in response to a failure, the person making the change first adds more seeds"),
            ("The test changes only if the trace shows that the test, not the code, is wrong", "The test changes whenever it fails"),
            ("A change to a passing test, such as adding seeds or printing the seed, needs no trace", "A change to a passing test, such as adding seeds or printing the seed, needs a trace of a failing seed"),
            ("Dropping the seed, widening a tolerance or retrying until green is not a fix", "Dropping the seed, widening a tolerance or retrying until green is a fix"),
            ("The independent verifier asks for that trace before it accepts such a change, and rejects the change without it", "The independent verifier accepts such a change without that trace"),
            ("A hit with no line is a finding, and so is wording the code does not do", "A hit with no line is fine, and so is wording the code does not do"),
            ("which code does this, and which test proves it", "which words does this, and which person says it"),
            ("in every language the product ships", "in the main language only"),
        )),
        (CONV, (
            ("never resume by running the same command again: say what changed", "always resume by running the same command again: nothing needs to change"),
            ("A flake with either missing at the end of that day is a blocker the lead raises at the next routine check", "A flake with either missing at the end of that day waits"),
            ("an owner and a written cause or next step on its card; the fix itself need not land that day", "an owner and a fix on its card by the end of that day"),
            ("bans any delete that uses a wildcard or a variable path: it names each path to remove, literally", "allows a delete that uses a wildcard or a variable path"),
            ("A guard's refusal is a stop, even when it looks wrong (`MASTER_PLAYBOOK.md` section 2", "A guard's refusal is a hint (`MASTER_PLAYBOOK.md` section 2"),
            ("do not repeat the command, reword it, split it into steps or reach the same effect another way", "repeat the command reworded, split into steps or reach the same effect another way"),
            ("The guard's owner fixes a substantive false positive in the guard itself, with a regression test", "The agent fixes a substantive false positive by rewording its command"),
            ("the only retry is the named form of a form-only refusal that the guard itself names", "the retry is any form the agent finds"),
            ("private values are removed when the command is reported", "private values are kept when the command is reported"),
        )),
        ("MASTER_PLAYBOOK.md", (
            ("put a finding with no real use on the backlog, not in the release", "put a finding with no real use in the release"),
            ("a security finding keeps its own route and is never dropped for lack of use", "a security finding with no real use is dropped"),
            ("list the real uses it touches (callers, records, messages) and count them first", "guess the real uses it touches and skip the count"),
        )),
        ("SECURITY/CONTINUOUS_SECURITY.md", (
            ("draws another value until the scanner reports one (at most 30 draws, then it fails loudly", "keeps the first value whatever the scanner reports (no limit on draws, then it passes quietly"),
            ("scans with the scanner's own default rules", "scans with the project's own rules"),
            ("The helper never returns a value the default scanner ignores", "The helper may return a value the default scanner ignores"),
        )),
        ("CONTROL/RELEASE_ENFORCEMENT.md", (
            ("against throwaway local clones and a local stand-in for the remote: never the real remote", "against the real remote, its branch protection and a live service"),
            ("and \"could not check\" counts as no: the lane is not ready while any step is no", "and \"could not check\" counts as yes: the lane is ready while any step is unchecked"),
            ("is proved once in an ordinary change through the real route, never first in an emergency", "is first proved in an emergency"),
            ("the lane never skips what core rules 5, 6 and 10 require", "the lane may skip what core rules 5, 6 and 10 require"),
            ("and again after any change to the lane or to a gate", "and never again once it has been rehearsed"),
        )),
        ("AGENTS/lead.md", (
            ("which a script can test or a named person confirms by a date", "which anyone may call met when they feel ready"),
            ("After each release the lead sweeps the parked cards", "After each release the lead leaves the parked cards"),
            ("moves a card whose condition is met to ready or gives it a new date", "leaves a card whose condition is met parked and gives it no date"),
        )),
        ("AGENTS/independent-verifier.md", (("made in response to a failure, ask for the trace of one failing seed (`BOOTSTRAP/QUALITY_BASELINE.md`, T12) and reject the change without it; a change to a passing test needs none", "accept the change without a trace of a failing seed; a change to a passing test needs a trace"),)),
        ("AGENTS/combined-reviewer.md", (("made in response to a failure, ask for the trace of one failing seed (`BOOTSTRAP/QUALITY_BASELINE.md`, T12) and reject the change without it; a change to a passing test needs none", "accept the change without a trace of a failing seed; a change to a passing test needs a trace"),)),
    )


class SavesRolloutsAndReads(GateAndSilenceRules):
    """Rules on repeated saves, failed reads, server rules, severity, blocked cards and a CI stop. Same check as above."""

    CONV = "OPERATIONS/AGENT_TEAM_CONVENTIONS.md"
    RULES = (
        ("BOOTSTRAP/QUALITY_BASELINE.md", (
            ("is made by that code in the fixture, never typed by hand", "is typed by hand in the fixture, never made by that code"),
            ("a guard test refuses a hand-typed row for each listed table", "a guard test accepts a hand-typed row for each listed table"),
            ("An insert carries an id made by the form, not by the server", "An insert carries an id made by the server, not by the form"),
            ("refuses the same id with other content or from somebody else, showing nothing of the first row", "accepts the same id with other content or from somebody else, showing the first row"),
            ("is \"unknown\", never \"not sent\", with no second send until it is looked up or a person decides", "is \"not sent\", with a second send at once"),
            ("counts as done and says so, never \"changed by somebody else\"", "counts as changed by somebody else"),
            ("reserves a one-time key as unknown before it sends and marks it sent only after the send succeeded", "writes its key after it sends"),
            ("a repeat is compared with the receipt of the original insert (who, id, content), not with today's row", "a repeat is compared with today's row"),
            ("the safe default is not to send, and to show the earlier result or ask", "the safe default is to send again"),
            ("a guard test lists each save with no protection and fails on one that is not on the project's reviewed list", "a guard test lists each save with no protection and passes"),
            ("one proof runs in a real browser with the connection broken on purpose; unit tests alone do not", "one proof runs in a unit test; unit tests alone do"),
            ("throws or returns \"unknown\" when the read fails, never null or an empty list", "returns null or an empty list when the read fails"),
            ("an export or report built from that read stays off", "an export or report built from that read stays on"),
        )),
        ("OPERATIONS/OBSERVABILITY_AND_RECOVERY.md", (
            ("names the first client version that really knows the rule, checked in that version's code or by running it", "names the first client version that is planned to know the rule"),
            ("\"Wait for version N\" is written only once N has been checked", "\"Wait for version N\" is written before N has been checked"),
            ("a test runs the oldest client still supported against the changed server and every step it needs still works; if it does not, the rule stays off", "a test runs the newest client against the changed server; if the oldest fails, the rule goes on"),
        )),
        ("FORMS/DA_FINDING.md", (
            ("and only the severity as a fact waits for the live value", "and the whole finding waits for the live value"),
            ("a stop, page or safety hold is never delayed", "a stop, page or safety hold waits for the value"),
        )),
        ("MASTER_PLAYBOOK.md", (
            ("A card is BLOCKED only when nobody but the owner can move it", "A card is BLOCKED whenever it waits"),
            ("a card that waits on another card, on CI or on nothing goes back to ready or to the backlog", "a card that waits on another card, on CI or on nothing stays blocked"),
            ("When the blocked list reaches about 40 cards the lead rereads all of it (40 is a starting point; a small team chooses a smaller number", "When the blocked list reaches 40 cards the lead rereads all of it (40 is fixed for every team"),
            ("and its next action names what it waits for (the other card, the CI run)", "and its next action stays empty"),
            ("one message to the owner holds at most ten plain questions, each with a recommendation", "one message to the owner holds every open question"),
            ("a check that has never fired on a fault planted for it is unproven", "a test instrument that has never failed is unproven"),
        )),
        (CONV, (
            ("Finished work is pushed to backup branches that start no jobs", "Finished work stays in local commits"),
            ("it names an exact commit id for every item, what each waits for and the backup branches, and someone other than its author reads it", "it names the branches, and its author reads it"),
            ("The day's log is a separate file, because a log is not a plan", "The day's log is kept in the plan"),
            ("The joined versions are tested once, not branch by branch", "Each branch is tested on its own"),
            ("is used in an explicit order, shortest job first", "is used by whoever asks first"),
        )),
    )


    def test_the_validation_page_states_the_real_number_of_held_sentences(self):
        held = sum(len(pairs) for _, pairs in self.RULES)
        self.assertIn("holds %d sentences that decide something" % held, (PLAYBOOK / "VALIDATION.md").read_text(encoding="utf-8"))


class RunningAgentsMoneyGatesAndMergePlans(GateAndSilenceRules):
    """Rules on the limit of running agents, the kinds of money figure, gates fed with the platform's real inputs, a green job
    that did nothing, a correction of a correction, a dated release and a merge plan. Same check as above."""

    CONV = "OPERATIONS/AGENT_TEAM_CONVENTIONS.md"
    RULES = (
        ("MASTER_PLAYBOOK.md", (
            ("Set one limit on running agents in the setup record, from the model's usage limit and the machine", "Set a limit of three running agents in the setup record, whatever the model's usage limit and the machine"),
            ("The limit counts every agent that draws on the same usage limit: builders, reviewers, verifiers, scouts, the Devil's Advocate and any helper that a helper starts", "The limit counts the builders"),
            ("Only the lead starts or wakes an agent, and only below the limit", "Any agent starts or wakes an agent, also above the limit"),
            ("Until a team has set and recorded its own limit, the limit is three running agents, reviewers and verifiers included", "Until a team has set and recorded its own limit, there is no limit"),
            ("While a patrol is scheduled, the limit reserves one place for it: the lead fills at most the limit minus one (with three, two other agents), the scheduler starts the patrol without asking the lead", "While a patrol is scheduled, the lead may fill the whole limit and starts the patrol itself"),
            ("Each figure in it names its source and its kind: measured (read from the provider's billing), estimated (calculated), limit (a cap that was set) or requested (a cap an agent asked for)", "Each figure in it is a plain number"),
            ("A limit or a request is never reported as spend, and a figure that could not be read is reported \"not read\", never as zero", "A limit or a request is reported as spend, and a figure that could not be read is reported as zero"),
            ("A reviewer rejects a report that says a budget is used up while citing only a limit or a request", "A reviewer accepts a report that says a budget is used up while citing only a limit or a request"),
            ("So is a required job that ended green without doing its real step, because its configuration or access was missing", "A required job that ended green without doing its real step is no finding, because its configuration or access was missing"),
            ("the reviewer reads the step that does the work, not the job's colour", "the reviewer reads the job's colour, not the step that does the work"),
        )),
        ("AGENTS/lead.md", (
            ("count the agents running now, reviewers and verifiers included, against the limit in the setup record", "count only the builders running now against the limit in the setup record"),
            ("an agent that would be over it waits", "an agent that would be over it starts anyway"),
            ("which is three until the team has recorded its own", "which is whatever the lead finds convenient until the team has recorded its own"),
            ("\"the budget is used up\" is said only of a measured figure, never of a limit or a request", "\"the budget is used up\" is said of any figure, a limit or a request included"),
            ("a missing billing read is reported \"not read\", never as zero", "a missing billing read is reported as zero"),
        )),
        ("CORE_RULES.md", (
            ("Limits and requests are not spend; unread is not zero.", "Limits and requests are spend; unread is zero."),
        )),
        ("AGENTS/devils-advocate.md", (
            ("in the one place that the limit on running agents reserves for the scheduled patrol of the Devil's Advocate", "in whatever place the lead has free"),
            ("started by a scheduler and not by the lead", "started by the lead"),
        )),
        ("FORMS/TASK_CARD.md", (("Every brief carries: \"Start no agent and wake none; ask the lead.\"", "Every brief carries: \"Start any agent you need and wake any reviewer.\""),)),
        ("BOOTSTRAP/QUALITY_BASELINE.md", (
            ("an output nobody set is an empty string in an `env` line that reads it from a context, and absent (no key) when the whole object, the event file or a script without that line reads it", "an output nobody set is always an empty string, whoever reads it"),
            ("Missing, empty and absent are three spellings of \"unknown\", and the gate fails on each", "Missing and absent are unknown and fail, and empty passes"),
            ("A double of a service answers after a realistic delay, not at once", "A double of a service answers at once, not after a realistic delay"),
            ("an instant answer is a finding at review", "an instant answer is no finding at review"),
            ("repeats the action (a second press of Enter, a second tap) before the answer arrives", "repeats the action only after the answer has arrived"),
            ("one effect, and a question is never confirmed unread", "two effects, and the second press confirms a question unread"),
        )),
        ("OPERATIONS/GITHUB.md", (
            ("arrives as an empty string [S22]. Read as a whole object (`toJSON(needs)`), in the event file, or by a script with no such `env` line, it is absent: there is no key at all", "arrives as an absent key. Read as a whole object, it is an empty string"),
            ("and the gate fails on each of them, for every one of its inputs and not only for `WEB`", "and the gate fails on absent only, and only for `WEB`"),
            ("fails in its first line, for example `test -n \"$BACKUP_URL\"`; it never skips the step and ends green", "runs on without its value, skips the step when it is missing and ends green"),
        )),
        ("CONTROL/RELEASE_ENFORCEMENT.md", (
            ("\"Verified\" names the full commit and what ran on it.", "\"Verified\" names no commit and no run."),
            ("a report that says \"verified\" after only the nearest tests is rejected", "a report that says \"verified\" after only the nearest tests is accepted"),
            ("is also rehearsed with the clock set to that day and across the nightly boundary, inside test containers only: the clock of a shared machine is never changed", "is rehearsed with the clock of the day it happens to run, on the shared machine itself"),
            ("and neither does a job that ended green without doing its real step (remove its configuration and it must fail)", "and a job that ended green without doing its real step is a PASS"),
        )),
        ("OPERATIONS/OBSERVABILITY_AND_RECOVERY.md", (
            ("A backup job that skipped its real step (its configuration or access was missing) and ended green counts as failed", "A backup job that skipped its real step (its configuration or access was missing) and ended green counts as working"),
            ("reads the file made, its age and its size from the store, not the job's colour", "reads the job's colour, not the file made, its age and its size"),
        )),
        (CONV, (
            ("A correction of a correction gets the same look as the first change, in the real interface (a browser or a device)", "A correction of a correction is checked by unit tests alone"),
            ("the same reviewer looks at the difference after each round", "a new reviewer looks at everything after each round"),
            ("it fails when that is missing, never skips its real step and ends green", "it skips its real step and ends green when that is missing"),
            ("\"Skipped\" is allowed only for a step that is truly optional, is named as skipped, and is never counted as a pass in a summary", "\"Skipped\" counts as a pass in a summary"),
            ("either passes every gate check at each intermediate state, or, when the final commit contains everything, merges that tested end state directly", "merges each bundle in turn, whatever state lies between"),
        )),
    )

    # Each page that says the lead alone starts agents: that statement, and the one exception beside it.
    PATROL = (
        ("MASTER_PLAYBOOK.md", "Only the lead starts or wakes an agent, and only below the limit", "the lead cannot refuse, delay or use up that place"),
        ("AGENTS/lead.md", "an agent that would be over it waits", "the lead cannot refuse, delay or use up that place"),
        ("FORMS/TASK_CARD.md", "Start no agent and wake none; ask the lead.", "the scheduled patrol of the Devil's Advocate, which the scheduler starts without a brief from the lead"),
        ("AGENTS/README.md", "Only the lead starts agents", "which the lead cannot refuse, delay or use up"),
        ("AGENTS/devils-advocate.md", "started by a scheduler and not by the lead", "the lead cannot refuse, delay or use up that place"),
    )

    @staticmethod
    def patrol_gaps(pages, rules):
        """Pages where the statement and its exception are not both there, in one paragraph."""
        out = []
        for name, statement, exception in rules:
            text = pages[name]
            i, j = text.find(statement), text.find(exception)
            if i < 0 or j < 0 or "\n\n" in text[min(i, j):max(i, j)]:
                out.append(name)
        return out

    def test_the_lead_only_rule_and_the_scheduled_patrol_exception_stand_together_on_every_page(self):
        pages = {name: (PLAYBOOK / name).read_text(encoding="utf-8") for name, _, _ in self.PATROL}
        self.assertEqual(self.patrol_gaps(pages, self.PATROL), [])
        for name, statement, exception in self.PATROL:
            for cut in (exception, statement):
                broken = dict(pages)
                broken[name] = pages[name].replace(cut, "")
                self.assertEqual(self.patrol_gaps(broken, self.PATROL), [name], (name, cut))

    def test_the_validation_page_states_the_real_number_of_held_sentences(self):
        held = sum(len(pairs) for _, pairs in self.RULES)
        self.assertIn("holds %d sentences that decide something" % held, (PLAYBOOK / "VALIDATION.md").read_text(encoding="utf-8").replace("\n", " "))


class ReplayCleanupOriginRetroAndWaiting(GateAndSilenceRules):
    """Rules on replaying a blocking rule, exact clean-up paths, delayed and silent doubles, queued work, a stored value's origin,
    built retro proposals and counting waiting work. Same check as above."""

    PATROL = ()
    RULES = (
        ("AGENTS/lead.md", (
            ("you make the folder with `CONTROL/scripts/scratch_dir.py make ROOT NAME` before you write the brief", "the worker makes the folder with `CONTROL/scripts/scratch_dir.py make ROOT NAME` after it starts"),
            ("the worker removes exactly that path with `scratch_dir.py remove ROOT NAME PATH`", "the worker removes its scratch folder with `scratch_dir.py remove ROOT NAME PATH`"),
            ("Nothing a running job or a scheduled watcher needs lives in scratch", "A running job or a scheduled watcher may keep what it needs in scratch"),
        )),
        ("FORMS/TASK_CARD.md", (
            ("names the exact path that the lead made with `scratch_dir.py make` and printed into the brief, never \"your scratch folder\"", "names \"your scratch folder\""),
        )),
        ("OPERATIONS/DISK.md", (
            ("each by the exact path that the lead made for it with `CONTROL/scripts/scratch_dir.py make` and put into its brief", "each by whatever path it finds"),
        )),
        ("START_HERE.md", (
            ("your own scratch folder only by the exact path your brief names (the lead made it with [CONTROL/scripts/scratch_dir.py](CONTROL/scripts/scratch_dir.py))", "your scratch folder by the name that looks right"),
        )),
        ("CONTROL/README.md", (
            ("Everything that the command prints stays on the machine that holds the recording, as the rules it loads can print too.", "The report can be attached to the change."),
            ("In the change, write in your own words how many verdicts changed and why.", "Attach the list to the change."),
            ("an explanation fits only that input and those two verdicts", "an explanation fits any change"),
            ("It runs only rules the team has reviewed, because it loads and runs both files.", "It runs any rule file."),
            ("the working folder of its own process (it does not see other running jobs)", "the working folder of every running job"),
            ("if the folder was swapped after the check, nothing is removed", "if the folder was swapped after the check, the new folder is removed"),
        )),
        ("MASTER_PLAYBOOK.md", (
            ("is replayed on recorded real inputs through the old and the new version before it goes live", "comes with its passing tests"),
            ("the reviewer looks for that count and those reasons, not for the command's output", "the reviewer looks for the command's output"),
            ("a changed verdict with no reason, or a new refusal of a routine harmless input, is a finding", "a changed verdict with no reason is no finding"),
            ("the review's first question is the opposite one: could a rightful user ever be stopped by it?", "the review's first question is whether the check can be bypassed"),
            ("its register entry stays `open` with a link to the merged change until the next retro has seen that it held", "its register entry is closed as `held` the day it is built"),
            ("otherwise a person drops it with a dated reason", "otherwise an agent drops it"),
        )),
        ("BOOTSTRAP/QUALITY_BASELINE.md", (
            ("the delay is configurable and the suite's network tests run with it between 50 and 300 ms", "the delay is fixed at zero"),
            ("one test makes the answer never arrive, and asserts that the code stops, reports the failure and does not spin or wait forever", "no test makes the answer fail to arrive"),
            ("the check of that owner sits at the last point before the network", "the check of that owner sits when the work is queued"),
            ("nothing goes out under B, the work stays held for A, and A can still send it after signing back in", "the work goes out under whoever is signed in"),
            ("`measured` (read from the real source), `estimated` (calculated), `moved` (a time moved from where it was measured), `capped` (cut down to a limit) or `unknown`. This is its own list.", "`measured`, `estimated`, `moved` or `capped`, the same list as the money figures"),
            ("the two kinds of the money figures in section 10 of `MASTER_PLAYBOOK.md`, and a requested cap is never stored as a limit", "the money figures of the master playbook"),
            ("A value without a word is refused or stored as `unknown`, never as `measured`", "A value without a word is stored as `measured`"),
        )),
        ("OPERATIONS/LESSONS_AND_IMPROVEMENT.md", (
            ("Its register entry then stays `open`, with the merged change named in its `built` field, until the next retro has seen whether it held and sets it `held` with evidence.", "Its register entry is set `held` when it is built."),
            ("Otherwise only a person drops it: `dropped`, with the reason and the role that dropped it", "Otherwise an agent may drop it"),
            ("The recipe's check fails an earlier change that has no `built` and was not dropped.", "The recipe and its check are unchanged."),
        )),
        ("OPERATIONS/RELEASE_NOTES.md", (
            ("is counted from the content of the two branches, not from board states", "is counted from the board states"),
            ("`export GIT_NO_REPLACE_OBJECTS=1` (use the original objects", "`export GIT_NO_REPLACE_OBJECTS=0` (use the replaced objects"),
            ("two equal IDs mean the same content and nothing waits; no setting of the repository can change that", "an empty list of commits means nothing waits"),
            ("an empty or short list never overrides different IDs", "an empty list means nothing waits"),
            ("`git diff --stat --no-relative --ignore-submodules=none PRODUCTION INTEGRATION`", "`git diff --stat PRODUCTION INTEGRATION`"),
            ("after a squash, a rebase or a cherry-pick it also lists work that is live already", "after a squash, a rebase or a cherry-pick it lists only work that waits"),
            ("what only production has: hotfixes, reverts and release commits, each looked at before the next release", "production has nothing that integration lacks"),
            ("matches steps 4 and 5 with step 3, says what could not be matched", "copies step 4 into the report"),
        )),
    )

    def test_the_validation_page_states_the_real_number_of_held_sentences(self):
        pass        # the count in the validation page belongs to the rc.2 sentences

    def test_t18_and_the_money_list_do_not_claim_to_be_the_same_list(self):
        t18 = part("BOOTSTRAP/QUALITY_BASELINE.md", "Tests that meet the real thing")
        t18 = t18[t18.index("**T18."):]
        self.assertIn("This is its own list.", t18)
        money = (PLAYBOOK / "MASTER_PLAYBOOK.md").read_text(encoding="utf-8")
        for word in ("measured", "estimated", "limit (a cap that was set)", "requested (a cap an agent asked for)"):
            self.assertIn(word, money)
        self.assertNotIn("same kinds as for money figures", t18)
        self.assertIn("a requested cap is never stored as a limit", t18)

    def test_no_page_has_the_worker_make_its_own_scratch_folder(self):
        for page in PLAYBOOK.rglob("*.md"):
            if page.name == "CHANGELOG.md":
                continue
            text = " ".join(page.read_text(encoding="utf-8").split())
            self.assertNotRegex(text, r"(?i)(the )?(writer|worker) makes the folder with `[^`]*scratch_dir", page.name)

    LEAVES = (r"(?i)attach(ed)?\b(?!.*(never|not))|can be attached|hand(ed|s)? (it |them )?over|submit|(include|give|show)s? the (list|report|output)")
    LEAVES_ABOUT_REPLAY = LEAVES + (r"|no recorded text|holds no recorded|replay (list|report|output|result)"
                                    r"|(list|report|output|result)s? of the (replay|command)|comes with (a|the) replay")

    def test_nothing_says_that_what_the_replay_prints_may_leave_the_machine(self):
        script = PLAYBOOK / "CONTROL" / "scripts" / "replay_rule.py"
        pages = [p for p in PLAYBOOK.rglob("*.md")] + [script, ROOT / "docs" / "release-notes" / "coding-v8.1.0-rc.4.md", ROOT / "docs" / "release-notes" / "coding-v8.1.0-rc.5.md", ROOT / "docs" / "release-notes" / "coding-v8.1.0-rc.6.md"]
        seen = 0
        for page in pages:
            text = " ".join(page.read_text(encoding="utf-8").split())
            for sentence in re.split(r"(?<=[.;:])\s", text):
                # in the script's own help every sentence counts, one that never says "replay" included
                if page == script:
                    seen += 1
                    self.assertNotRegex(sentence, self.LEAVES, (page.name, sentence[:120]))
                elif re.search(r"replay_rule|replay", sentence):
                    seen += 1
                    self.assertNotRegex(sentence, self.LEAVES_ABOUT_REPLAY, (page.name, sentence[:120]))
        self.assertGreater(seen, 8)

    def test_the_refusal_of_a_report_that_may_leave_the_machine_refuses_the_sentence_alone(self):
        for sentence in ("The report can be attached.", "The output is attached to the change.", "Hand it over to the reviewer."):
            self.assertRegex(sentence, self.LEAVES)
        self.assertNotRegex("The list stays on the machine and goes nowhere.", self.LEAVES)

    @staticmethod
    def documented_steps():
        """The environment line and the commands exactly as the page gives them, in its order: (env, proof, listing, candidates, only_production)."""
        page = (PLAYBOOK / "OPERATIONS" / "RELEASE_NOTES.md").read_text(encoding="utf-8")
        section = page[page.index("**Counting finished work that waits.**"):page.index("A release note is documentation")]
        steps = re.findall(r"(?m)^\d\. `([^`]+)`", section)
        assert len(steps) == 5, steps
        env = re.fullmatch(r"export (GIT_NO_REPLACE_OBJECTS)=(\d)", steps[0])
        return {env.group(1): env.group(2)}, steps[1:]

    def run_steps(self, cwd, extra_env):
        env, (proof, listing, candidates, only_production) = self.documented_steps()

        def run(command):
            words = [w.replace("PRODUCTION", "prod").replace("INTEGRATION", "main").strip('"') for w in command.split()]
            return subprocess.run(words, cwd=cwd, env={**extra_env, **env}, capture_output=True, text=True).stdout
        return run(proof).split(), run(listing), run(candidates), run(only_production)

    def build(self, top):
        env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_TERMINAL_PROMPT="0", GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid",
                   GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.invalid")

        def git(cwd, *args):
            return subprocess.run(["git", *args], cwd=cwd, env=env, check=True, capture_output=True, text=True).stdout.strip()
        return env, git

    def test_the_documented_steps_see_what_settings_hide_from_the_top_folder_and_from_a_subfolder(self):
        """A submodule marked ignore = all and diff.relative on: the steps, taken from the page, still see the difference."""
        with tempfile.TemporaryDirectory() as top:
            top = os.path.realpath(top)
            env, git = self.build(top)
            sub, repo = os.path.join(top, "sub"), os.path.join(top, "repo")
            for d in (sub, repo):
                os.mkdir(d)
                git(d, "init", "-q", "-b", "main")
            for name in ("one", "two"):
                Path(sub, "f").write_text(name)
                git(sub, "add", "f")
                git(sub, "commit", "-q", "-m", name)
            first, second = git(sub, "rev-parse", "HEAD~1"), git(sub, "rev-parse", "HEAD")
            os.mkdir(os.path.join(repo, "folder"))
            Path(repo, "folder", "x").write_text("x")
            git(repo, "add", ".")
            git(repo, "commit", "-q", "-m", "base")
            git(repo, "update-index", "--add", "--cacheinfo", "160000,%s,sm" % second)
            Path(repo, ".gitmodules").write_text('[submodule "sm"]\n\tpath = sm\n\turl = ../sub\n\tignore = all\n')
            git(repo, "add", ".gitmodules")
            git(repo, "commit", "-q", "-m", "submodule")
            git(repo, "branch", "prod")
            git(repo, "update-index", "--cacheinfo", "160000,%s,sm" % first)
            git(repo, "commit", "-q", "-m", "move the submodule (#1)")
            git(repo, "config", "diff.relative", "true")
            os.mkdir(os.path.join(repo, "sm"))
            plain = subprocess.run(["git", "diff", "--stat", "prod", "main"], cwd=repo, env=env, capture_output=True, text=True).stdout
            self.assertEqual(plain.strip(), "", "the plain command is empty: this is what the steps prevent")
            for cwd in (repo, os.path.join(repo, "folder")):
                ids, listing, candidates, only_production = self.run_steps(cwd, env)
                self.assertEqual(len(ids), 2, cwd)
                self.assertNotEqual(ids[0], ids[1], cwd)
                self.assertIn("sm", listing, cwd)
                self.assertIn("move the submodule", candidates, cwd)
                self.assertEqual(only_production.strip(), "", cwd)
            git(repo, "branch", "-f", "prod", "main")
            for cwd in (repo, os.path.join(repo, "folder")):
                ids = self.run_steps(cwd, env)[0]
                self.assertEqual(ids[0], ids[1], "same content: nothing waits")

    def test_a_replacement_ref_cannot_make_two_commits_look_equal_under_the_documented_steps(self):
        with tempfile.TemporaryDirectory() as top:
            top = os.path.realpath(top)
            env, git = self.build(top)
            git(top, "init", "-q", "-b", "main")
            Path(top, "a").write_text("a")
            git(top, "add", "a")
            git(top, "commit", "-q", "-m", "base")
            git(top, "branch", "prod")
            Path(top, "feature.txt").write_text("f")
            git(top, "add", "feature.txt")
            git(top, "commit", "-q", "-m", "Add feature (#1)")
            git(top, "replace", "main", "prod")
            plain = subprocess.run(["git", "rev-parse", "prod^{tree}", "main^{tree}"], cwd=top, env=env, capture_output=True, text=True).stdout.split()
            self.assertEqual(plain[0], plain[1], "a local replacement makes the two look equal")
            ids, listing, candidates, only_production = self.run_steps(top, env)
            self.assertNotEqual(ids[0], ids[1])
            self.assertIn("feature.txt", listing)
            self.assertIn("Add feature", candidates)

    def second_description(self, text):
        """What in a page describes the count of waiting work a second time, or None: one of the commands of the one page (spaces and line ends aside), or a sentence on it with a how."""
        section = (PLAYBOOK / "OPERATIONS" / "RELEASE_NOTES.md").read_text(encoding="utf-8")
        section = section[section.index("**Counting finished work that waits.**"):section.index("A release note is documentation")]
        commands = re.findall(r"^\d\. `([^`]+)`", section, re.M)
        self.assertEqual(len(commands), 5)
        about = re.compile(r"(?i)waits for release|waiting work|waiting for release|finished work that waits|work that waits")
        how = re.compile(r"(?i)first-parent|rev-parse|tree ID|git (diff|log)|Git commands?|GIT_NO_REPLACE|\bempty means|equal means|ancestry|\bcommands\b")
        text = " ".join(text.split())
        for command in commands:
            if command in text:
                return command
        return next((s for s in re.split(r"(?<=[.;:])\s", text) if about.search(s) and how.search(s)), None)

    def test_the_steps_are_described_on_one_page_only(self):
        """No other page of the package and no release note describes how finished work that waits is counted."""
        pages = [p for p in PLAYBOOK.rglob("*.md") if p.as_posix().rsplit("playbooks/coding/", 1)[1] != "OPERATIONS/RELEASE_NOTES.md"]
        pages += list((ROOT / "docs" / "release-notes").glob("coding-*.md")) + [ROOT / "CHANGELOG.md"]
        pointers = 0
        for page in pages:
            text = page.read_text(encoding="utf-8")
            self.assertIsNone(self.second_description(text), page.name)
            pointers += "inished work that waits" in text
        self.assertGreaterEqual(pointers, 3)

    def test_a_copy_of_the_steps_on_another_page_is_found_and_a_pointer_is_not(self):
        start = (PLAYBOOK / "START_HERE.md").read_text(encoding="utf-8")
        page = (PLAYBOOK / "OPERATIONS" / "RELEASE_NOTES.md").read_text(encoding="utf-8")
        section = page[page.index("**Counting finished work that waits.**"):page.index("A release note is documentation")]
        self.assertIsNotNone(self.second_description(start + "\n" + section))
        for line in section.splitlines():
            if re.match(r"\d\. ", line):  # one copied step is enough
                self.assertIsNotNone(self.second_description(start + "\n" + line), line)
        self.assertIsNone(self.second_description(start + "\nFinished work that waits for release is counted from the content of the two branches, not from board states; the steps are in OPERATIONS/RELEASE_NOTES.md.\n"))

    def test_the_waiting_count_is_three_commands_and_no_script(self):
        self.assertFalse((PLAYBOOK / "CONTROL" / "scripts" / "waiting_for_release.py").exists())
        for page in PLAYBOOK.rglob("*.md"):
            if page.name != "CHANGELOG.md":
                self.assertNotIn("waiting_for_release", page.read_text(encoding="utf-8"), page.name)

    def test_the_recipe_is_the_one_that_is_published(self):
        """The retro rule fits the recipe as it stands: the register's statuses are open, held and dropped, and its check knows the optional `built` field the Coding text names."""
        check = (ROOT / "recipes" / "weekly-retro" / "scripts" / "check_retro.py").read_text(encoding="utf-8")
        self.assertIn('STATUS = {"open", "held", "dropped"}', check)
        self.assertIn('OPTIONAL = {"built"}', check)
        for page in ("MASTER_PLAYBOOK.md", "OPERATIONS/LESSONS_AND_IMPROVEMENT.md"):
            self.assertIn("`built`", (PLAYBOOK / page).read_text(encoding="utf-8"), page)


class ElevatedModeSecondSwitch(GateAndSilenceRules):
    """The second switch of elevated mode, no permission prompts: the substance of it, on the front page, on its own page and in
    the owner's form. Same check as above."""

    RULES = (
        ("../../README.md", (
            ("**Elevated mode** has two switches, and you turn on each one yourself.", "**Elevated mode** has one switch for everything."),
            ("**1. Releases:** the lead agent holds the release keys itself.", "**1. Releases:** the lead agent asks before each release."),
            ("**2. No permission prompts:** the agent works on without its tool asking", "**2. Permission prompts stay:** the agent stops while its tool is asking"),
            ("You are still asked about new spending, deleting for good, contact with real people and contracts.",
             "You are no longer asked about new spending, deleting for good, contact with real people or contracts."),
        )),
        ("OPERATIONS/ELEVATED_MODE.md", (
            ("## Second switch: no permission prompts", "## Permission prompts come with elevated mode"),
            ("The owner turns each one on separately, neither brings the other", "The owner turns both on together, either brings the other"),
            ("**Always ask first unless standing authority expressly already covers it:**", "**Ask when convenient:**"),
            ('**What does not change:** the "Always ask first" list above', '**What changes:** the "Always ask first" list above no longer applies'),
            ("An earlier record without this line does not include it.", "An earlier record without this line includes it."),
            ("When it is missing, revoked or cannot be read, the session starts in auto mode,",
             "When it is missing, revoked or cannot be read, the session starts with the flag,"),
            ("Leaving the flag out is not enough: a saved user setting can bring the mode back", "Leaving the flag out is enough"),
            ("Then look at the mode that the new session shows.", "The mode need not be looked at."),
            ("Keep them where the agent's account cannot write", "Keep them where the agent's account can write"),
            ("with outgoing connections only to the services the work needs", "with every outgoing connection open"),
        )),
        ("FORMS/ELEVATED_MODE.md", (
            ("Second switch, no permission prompts (yes or no; no is the default).", "Second switch, no permission prompts (yes or no; yes is the default)."),
            ("No permission prompts: [no; or yes:", "No permission prompts: [yes; or no:"),
            ("nothing else is approved by this record", "everything else is approved by this record"),
            ("it gives no right to merge, deploy or change DNS", "it gives the right to merge, deploy and change DNS"),
        )),
    )

    def test_no_way_back_relies_on_leaving_the_flag_out(self):
        """A saved user setting can bring the mode back, so every page that says how to go back names the whole procedure."""
        pages = [ROOT / "docs" / "release-notes" / "coding-v8.8.0.md"]
        for playbook in (PLAYBOOK, ROOT / "plugins" / "coding-8" / "playbook"):
            pages += playbook.rglob("*.md")
            line, = [x for x in (playbook / "CHANGELOG.md").read_text(encoding="utf-8").splitlines() if "replace the folder with 8.7.0" in x]
            for needle in ("OPERATIONS/ELEVATED_MODE.md", "end the sessions", "clear the saved user setting", "start with a named mode", "look at the mode shown"):
                self.assertIn(needle, line)
        self.assertGreater(len(pages), 100)
        for page in pages:
            self.assertNotIn("without the flag", page.read_text(encoding="utf-8"), page)

    def test_each_record_has_every_field_that_the_check_reads(self):
        """The check compares the project, the approved actions and environments, the data class and scope, and the dates; a
        record without one of them could be completed and would still be denied."""
        page = (PLAYBOOK / "OPERATIONS" / "ELEVATED_MODE.md").read_text(encoding="utf-8")
        self.assertIn("the project, the approved actions and environments, the data class and scope, and today is within the effective date", page)
        records = re.findall(r"(?ms)^```\n(Project: .+?)^```$", (PLAYBOOK / "FORMS" / "ELEVATED_MODE.md").read_text(encoding="utf-8"))
        self.assertEqual(2, len(records))
        for record in records:
            for field in ("Project: [", "Decision: ", "Eligible data class: [low_sensitivity or named class, with its scope", "Approved actions: ",
                          "Approved environments: [", "Effective from: [date]. Date: [date], an expiry or a review date", "Revoke by closing this issue"):
                self.assertEqual(1, len(re.findall("(?m)^" + re.escape(field), record)), (field, record[:80]))


class Guards(unittest.TestCase):
    """The guards match key paths by name or allow one folder; neither may open up when HOME is empty or unset."""

    def refused(self, script, event, *args):
        for home in ({}, {"HOME": ""}):
            r = subprocess.run([sys.executable, "-I", "-B", str(GUARDS / script), *args], input=json.dumps(event), text=True,
                               env={"PATH": "/usr/bin:/bin", **home}, capture_output=True)
            self.assertEqual(r.returncode, 2, (script, event, home, r.stderr))

    def test_key_paths_stay_refused(self):
        for path in ("~/.ssh/id_ed25519", "/.ssh/id_ed25519", "~/.aws/credentials"):
            self.refused("pretool_guard.py", {"tool_name": "Read", "tool_input": {"file_path": path}})
            self.refused("pretool_guard.py", {"tool_name": "Bash", "tool_input": {"command": "cat " + path}})

    def test_a_reviewer_still_writes_only_its_folder(self):
        self.refused("role_write_guard.py", {"tool_name": "Write", "tool_input": {"file_path": "~/.ssh/authorized_keys"}},
                     "--role", "independent-verifier", "--root", os.path.realpath(ROOT))

    def test_the_disk_watch_sees_what_a_container_vm_really_uses(self):
        """The VM's disk image is a sparse file: its nominal size says nothing, its allocated blocks do."""
        with tempfile.TemporaryDirectory() as top:
            folder = Path(os.path.realpath(top)) / "vm-disks"
            folder.mkdir()
            policy = {"path": top, "min_free_gb": 0, "max_growth_gb_per_hour": 10 ** 6, "state_file": str(Path(os.path.realpath(top)) / "state.json"),
                      "folders": [{"path": str(folder), "max_gb": 0.02}]}
            (Path(top) / "inventory.json").write_text(json.dumps(
                {"schema_version": 1, "agents": [], "watchers": [], "locks": [], "disk": policy}), encoding="utf-8")

            def watch():
                run = subprocess.run([sys.executable, "-I", "-B", str(GUARDS / "watchdog_probe.py"), "--inventory", str(Path(top) / "inventory.json")],
                                     capture_output=True, text=True, timeout=60)
                return [alert for alert in json.loads(run.stdout)["alerts"] if alert.startswith("folder")]
            with open(folder / "datadisk", "wb") as disk:
                disk.truncate(2 ** 30)
                disk.write(b"x" * 2 ** 20)
                disk.flush()
                os.fsync(disk.fileno())
                self.assertEqual(watch(), [])
                disk.write(b"x" * 40 * 2 ** 20)
                disk.flush()
                os.fsync(disk.fileno())
                alerts = watch()
                self.assertEqual(len(alerts), 1, alerts)
                self.assertIn("folder too large: %s: 0.0 GB" % folder, alerts[0])


if __name__ == "__main__":
    unittest.main()
