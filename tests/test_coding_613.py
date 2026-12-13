"""Coding v6.13.0: the rules that came from adopter feedback are in the pages they belong to, in the words that matter, and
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
            "PLAYBOOK.md": ("Reviews that find the gaps",),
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
        for name, heading, letter, last in (("BOOTSTRAP/QUALITY_BASELINE.md", "Tests that meet the real thing", "T", 7),
                                            ("PLAYBOOK.md", "Reviews that find the gaps", "R", 6),
                                            ("CONTROL/RELEASE_ENFORCEMENT.md", "Releases that ship what was tested", "S", 9)):
            self.assertEqual(re.findall(r"(?m)^- \*\*%s(\d)\. " % letter, part(name, heading)), [str(n) for n in range(1, last + 1)])

    def test_no_page_still_calls_itself_a_candidate_or_names_the_old_folder(self):
        for page in PLAYBOOK.rglob("*.md"):
            self.assertNotRegex(page.read_text(encoding="utf-8"), r"(?i)-rc\.\d|candidate: not released|coding-6\.13|OPERATIONS_ADDITIONS|TESTING_AND_REVIEW|SECRET_GUARD\.md|GAPS\.md", page.name)

    def test_every_file_the_changed_pages_name_exists(self):
        seen = 0
        for page in PLAYBOOK.rglob("*.md"):
            for path in re.findall(r"`((?:AGENTS|BOOTSTRAP|CONTROL|OPERATIONS|ROUTES|SECURITY|TEMPLATES)/[\w/]+\.(?:md|py|json|yml))`", page.read_text(encoding="utf-8")):
                self.assertTrue((PLAYBOOK / path).is_file(), (page.name, path))
                seen += 1
        self.assertGreater(seen, 100)


class SecretsFromDayOne(Words):
    def test_the_first_hour_asks_for_both_checks_before_work_starts(self):
        text = (PLAYBOOK / "BOOTSTRAP/FIRST_HOUR.md").read_text(encoding="utf-8")
        day_one = text.split("## Day-one minimum")[1].split("\n## ")[0]
        self.has(day_one, "own secret guard is installed in project-level settings", "own CI secret scan is a required check",
                 "refused when the scanner was missing", "belongs to another project", "**not qualified**")
        self.assertIn("both are there on day one", text)

    def test_no_other_page_puts_the_secret_scan_off(self):
        self.assertIn("scanners other than the secret guard and the CI secret scan", (PLAYBOOK / "PLAYBOOK.md").read_text(encoding="utf-8"))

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
        self.assertEqual([int(n) for n in re.findall(r"(?m)^(\d+)\. ", text)], list(range(1, 19)))

    def test_every_reviewer_is_pointed_at_the_rules(self):
        for name in ("independent-verifier", "combined-reviewer", "devils-advocate"):
            self.has((PLAYBOOK / "AGENTS" / (name + ".md")).read_text(encoding="utf-8"), "**Reviews that find the gaps:**", "convention 17")


class WeeklyRetro(Words):
    def test_the_duty_waits_for_approval_and_never_makes_a_second_weekly_review(self):
        text = part("OPERATIONS/LESSONS_AND_IMPROVEMENT.md", "Weekly self-improvement retro")
        self.has(text, "This duty starts when they are approved", "not a second one", "hold that review as it is written", "**Failure signals:**", "**Metric:**")
        self.assertNotRegex(text, r"\]\(|[0-9a-f]{64}")


class OwnersQueue(Words):
    def test_every_ask_is_complete_and_names_a_further_approval(self):
        text = part("PLAYBOOK.md", "Owner interface and state")
        self.has(text, "**since**", "**recommend**", "**if no answer**", '"yes (then one approval)"', "check_asks.py")


class StartAndAlert(Words):
    def test_every_way_to_start_work_gets_the_same_guard_and_the_same_test(self):
        text = part("CONTROL/README.md", "Every tool that can start work")
        self.assertEqual(text.count("- [ ] "), 3)
        self.has(text, "scheduler, task board", "the same guard on the same fields", "through each tool, and each refused it")

    def test_an_owner_alert_carries_no_chosen_text(self):
        self.has(part("OPERATIONS/OBSERVABILITY_AND_RECOVERY.md", "Owner alerts use fixed wording"),
                 "only with counts, times and names from a fixed list", "never through the alert sender")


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
        block = re.search(r"```sh\n(python3 -u.*?)```", part("OPERATIONS/OBSERVABILITY_AND_RECOVERY.md", "Watchers that do not hide alerts"), re.S).group(1)
        p = subprocess.Popen(["/bin/sh", "-c", block], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        self.addCleanup(p.stdout.close)
        self.addCleanup(p.wait)
        self.addCleanup(p.stdin.close)
        p.stdin.write(b"disk low: cache\ndisk low: cache; watcher stale\n")
        p.stdin.flush()                                 # the pipe stays open: a step that buffers would say nothing yet
        self.assertTrue(select.select([p.stdout], [], [], 20)[0], "the new alert was held back")
        self.assertEqual(p.stdout.readline(), b"watcher stale\n")

    def test_the_time_limit_example_ends_a_long_command(self):
        line = re.search(r"`(perl -e 'alarm.*?') 600 command`", part("OPERATIONS/AGENT_TEAM_CONVENTIONS.md", "Small traps")).group(1)
        started = time.monotonic()
        self.assertNotEqual(subprocess.run(["/bin/sh", "-c", line + " 1 sleep 30"], stderr=subprocess.DEVNULL).returncode, 0)
        self.assertLess(time.monotonic() - started, 20)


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
