"""Coding v6.12.0: one scratch subfolder per concurrent writer, a complete "Scratch paths written" line in review
reports, and an optional supervisor listing of root-level scratch files, in the released playbook text.

The listing example is also run against a real folder: it must list only a root-level file newer than the marker.

Run: python3 -I -m unittest discover -s tests -v   (from the repository root)
"""
from __future__ import annotations

import os
import re
import shlex
import shutil
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RELEASED = ROOT / "playbooks" / "coding"

BRIEF = "**One scratch subfolder per concurrent writer.**"
REPORT = "**Scratch paths written:**"
LISTING = "**Scratch root listing (periodic supervision check, optional):**"
REVIEWERS = ("AGENTS/independent-verifier.md", "AGENTS/combined-reviewer.md", "AGENTS/devils-advocate.md", "AGENTS/ux-reviewer.md")


def item(prefix: str, rel: str = "AGENTS/lead.md") -> str:
    text = (RELEASED / rel).read_text(encoding="utf-8")
    found = [line for line in text.splitlines() if line.startswith(prefix)]
    if len(found) != 1:
        raise AssertionError(f"expected exactly one paragraph starting {prefix!r} in {rel}, found {len(found)}")
    return found[0]


class BriefCoversEveryWriter(unittest.TestCase):
    def setUp(self) -> None:
        self.rule = item(BRIEF)

    def test_brief_line(self) -> None:
        self.assertIn(
            '"Use `<scratch>/<your-agent-name>/` for every temporary file; never write at the scratch root."', self.rule
        )

    def test_every_role_and_evidence_process_is_covered(self) -> None:
        for role in ("implementer", "independent verifier", "combined reviewer", "Devil's Advocate",
                     "including a patrol it starts itself", "UX reviewer",
                     "any coordinator, browser or test process that collects evidence for one of them"):
            self.assertIn(role, self.rule)

    def test_lead_allocates_before_start(self) -> None:
        self.assertIn("The lead allocates each concurrent writer a unique subfolder before it starts", self.rule)
        self.assertIn("writes nothing until it has one", self.rule)
        self.assertIn("writes under that role's subfolder", self.rule)

    def test_write_fences_are_kept(self) -> None:
        self.assertIn("The subfolder does not widen any write fence", self.rule)
        self.assertIn("keeps its fence", self.rule)
        self.assertIn("its trusted coordinator writes on its behalf", self.rule)


class ReportIsCompleteAndUnambiguous(unittest.TestCase):
    def setUp(self) -> None:
        self.rule = item(REPORT, "AGENTS/independent-verifier.md")

    def test_complete_not_sampled(self) -> None:
        self.assertIn("**Scratch paths written:**", self.rule)
        self.assertIn("listing every file the agent wrote in scratch, complete, not a sample", self.rule)
        self.assertNotRegex(self.rule, r"listing (a|some) sample")

    def test_paths_from_shared_root_including_children(self) -> None:
        self.assertIn("Each path is given from the shared scratch root", self.rule)
        self.assertIn("never a bare `result.log`", self.rule)
        self.assertIn("includes outputs of child processes the agent started", self.rule)

    def test_writes_outside_are_reported_where_they_are(self) -> None:
        self.assertIn("Any write outside the assigned subfolder is reported with its actual location, and is a finding.",
                      self.rule)

    def test_all_review_roles_report_the_same_line(self) -> None:
        for rel in REVIEWERS:
            self.assertEqual(item(REPORT, rel), self.rule, rel)


class ListingIsRootOnlyAndNewerThanMarker(unittest.TestCase):
    CMD = "find <scratch> -maxdepth 1 -type f -newer <scratch>/.session-start"

    def setUp(self) -> None:
        self.rule = item(LISTING)

    def test_wording(self) -> None:
        self.assertIn("optional", self.rule)
        self.assertIn(f"`{self.CMD}`", self.rule)
        self.assertIn("Both the depth limit and the time filter are needed", self.rule)
        self.assertIn("cannot name the writer and cannot see a file already removed", self.rule)
        self.assertIn("as unattributed, for investigation", self.rule)
        self.assertIn("It is a listing, not a guard", self.rule)

    def test_example_selects_only_newer_root_files(self) -> None:
        find = shutil.which("find")
        self.assertIsNotNone(find, "find is part of every supported system; its absence is a failure, not a skip")
        cmd = re.search(r"`(find <scratch> [^`]+)`", self.rule)
        self.assertIsNotNone(cmd, "the listing example command is missing")
        with tempfile.TemporaryDirectory() as tmp:
            scratch = Path(tmp)
            old_root = scratch / "old-root.txt"
            marker = scratch / ".session-start"
            sub = scratch / "agent-a"
            sub.mkdir()
            new_sub = sub / "new-in-subfolder.txt"
            new_root = scratch / "new-root.txt"
            for p in (old_root, marker, new_sub, new_root):
                p.write_text("x", encoding="utf-8")
            now = time.time()
            os.utime(old_root, (now - 300, now - 300))
            os.utime(marker, (now - 200, now - 200))
            os.utime(new_sub, (now - 100, now - 100))
            os.utime(new_root, (now - 100, now - 100))
            argv = [a.replace("<scratch>", str(scratch)) for a in shlex.split(cmd.group(1))]
            argv[0] = find
            out = subprocess.run(argv, capture_output=True, text=True, check=True).stdout.split()
        self.assertEqual([Path(p).name for p in out], ["new-root.txt"])


class BriefLineInTheTaskCard(unittest.TestCase):
    def test_task_card_carries_the_brief_line(self) -> None:
        text = (RELEASED / "FORMS" / "TASK_CARD.md").read_text(encoding="utf-8")
        self.assertIn('"Use `<scratch>/<your-agent-name>/` for every temporary file; never write at the scratch root."', text)


class TargetsExist(unittest.TestCase):
    def test_released_files_targeted_exist(self) -> None:
        for rel in ("FORMS/TASK_CARD.md", "AGENTS/independent-verifier.md", "AGENTS/combined-reviewer.md",
                    "AGENTS/devils-advocate.md", "AGENTS/ux-reviewer.md", "AGENTS/lead.md",
                    "CONTROL/REVIEWER_WRITE_FENCE.md"):
            self.assertTrue((RELEASED / rel).is_file(), rel)


if __name__ == "__main__":
    unittest.main()
