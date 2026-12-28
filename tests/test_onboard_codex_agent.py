"""The onboard-codex-agent recipe: the runner wakes Codex only when the watch reports new activity, and never on a failed or unreadable watch. The watch and codex are
stubs in a temporary home on invented data; nothing real is started. The recipe text is read for the header and the files it names.

Run: python3 -I -B -m unittest discover -s tests -p test_onboard_codex_agent.py
"""
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "recipes" / "onboard-codex-agent"
RUN = FOLDER / "bin" / "codex-run"


def run(watch_output: str, watch_rc: int = 0, principal="agent-one"):
    """(result, whether codex was started, the prompt it got) with a stub watch that prints watch_output and exits watch_rc."""
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp)
        (home / "work").mkdir()
        (home / "bin").mkdir()
        watch = home / "bin" / "app-watch"
        watch.write_text(f"#!/bin/sh\n[ \"$1\" = --peek ] || exit 9\nprintf '%s\\n' '{watch_output}'\nexit {watch_rc}\n")
        codex = home / "bin" / "codex"
        codex.write_text(f"#!/bin/sh\necho \"$@\" > '{home}/codex.args'\n")
        for p in (watch, codex):
            p.chmod(0o755)
        env = {"PATH": f"{home / 'bin'}:/usr/bin:/bin", "HOME": str(home), "APPGH_PRINCIPAL": principal, "APPGH_WATCH": str(watch)}
        r = subprocess.run(["bash", str(RUN)], env=env, capture_output=True, text=True, timeout=60)
        args = home / "codex.args"
        return r, args.exists(), args.read_text() if args.exists() else ""


class Runner(unittest.TestCase):
    def test_no_new_activity_starts_nothing(self):
        r, started, _ = run("NO_NEW_ACTIVITY since 2027-01-01T00:00:00Z kinds=issue")
        self.assertEqual((r.returncode, started), (0, False), r.stderr)
        self.assertIn("idle", r.stdout)

    def test_new_activity_starts_codex_with_the_agent_named(self):
        r, started, prompt = run("NEW_ACTIVITY count=1 since 2027-01-01T00:00:00Z kinds=issue")
        self.assertEqual((r.returncode, started), (0, True), r.stderr)
        self.assertIn("agent-one", prompt)
        self.assertIn("exec --sandbox workspace-write", prompt)

    def test_a_failed_watch_never_wakes_codex(self):
        r, started, _ = run("NEW_ACTIVITY count=1", watch_rc=1)
        self.assertEqual((r.returncode, started), (1, False))

    def test_unreadable_watch_output_never_wakes_codex(self):
        r, started, _ = run("something else")
        self.assertEqual((r.returncode, started), (3, False))

    def test_the_agent_name_is_required(self):
        r, started, _ = run("NEW_ACTIVITY count=1", principal="")
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse(started)


class Files(unittest.TestCase):
    def test_the_files_the_recipe_names_exist_and_no_other_repository_is_needed(self):
        text = (FOLDER / "RECIPE.md").read_text(encoding="utf-8")
        for name in ("AGENTS.template.md", "bin/codex-run"):
            self.assertTrue((FOLDER / name).is_file(), name)
        for p in FOLDER.rglob("*"):
            if p.is_file():
                self.assertNotRegex(p.read_text(encoding="utf-8").lower(), r"business-os-connect|connect-schema|inbox-github", p.name)
        self.assertTrue((ROOT / "recipes" / "agent-github-app-auth" / "RECIPE.md").is_file())
        self.assertTrue(re.search(r"\| ID, revision, status \| `onboard-codex-agent`,", text))


if __name__ == "__main__":
    unittest.main()
