"""The agent-github-app-auth recipe: its tools against a mock GitHub API, offline, on invented data. No credential, network or GitHub account is used; the
mock server listens on localhost. The suite is a shell script (tests/fixtures/agent-github-app-auth/run_tests.sh); this file runs it and reads its result.

It needs bash, git, curl, jq, openssl, python3 and shasum. A tool that is missing makes the first test fail and name every missing tool; nothing is skipped.
Three more tests each remove one rule of the credential helper (the host rule, the dot-segment rule, the stop line) from a COPY of the broker and expect the suite to fail (the shipped script has no switch for this).

Run: python3 -I -B -m unittest discover -s tests -p test_agent_github_app_auth.py
"""
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RECIPE = ROOT / "recipes" / "agent-github-app-auth"
SUITE_DIR = ROOT / "tests" / "fixtures" / "agent-github-app-auth"
TOOLS = ("bash", "git", "curl", "jq", "openssl", "python3", "shasum")
# The one line by which the credential helper tells git to stop asking other helpers, as the broker writes it.
HOST_RULE = '  [ "$protocol" = "https" ] && [ "$host" = "$GIT_HOST" ] || refuse\n'
DOT_RULE = '  case "${lpath#*/}" in .*|*..*) refuse ;; esac\n'
STOP_RULE = "  refuse() { [ \"$action\" = \"get\" ] && printf 'quit=1\\n'; exit 0; }\n"


def run_suite(suite_dir: Path, path: str = None, timeout: int = 900):
    with tempfile.TemporaryDirectory() as tmp:  # each run has a home and a temporary folder of its own
        env = {"PATH": path or os.environ["PATH"], "HOME": tmp, "TMPDIR": tmp}
        return subprocess.run(["bash", str(suite_dir / "run_tests.sh")], env=env, capture_output=True, text=True, timeout=timeout)


def result(out: str):
    m = re.search(r"^passed: (\d+)  failed: (\d+)$", out, re.M)
    return (int(m.group(1)), int(m.group(2))) if m else None


def run_weakened(rule: str, replacement: str):
    """Run the suite on a COPY of the broker with only this rule taken out. Returns (times the rule was found, exit of the shell's syntax check, the run)."""
    real = (RECIPE / "bin" / "app-gh").read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp)
        shutil.copytree(RECIPE, copy / "recipes" / "agent-github-app-auth")
        shutil.copytree(SUITE_DIR, copy / "tests" / "fixtures" / "agent-github-app-auth")
        weak = copy / "recipes" / "agent-github-app-auth" / "bin" / "app-gh"
        weak.write_text(real.replace(rule, replacement), encoding="utf-8")
        syntax = subprocess.run(["bash", "-n", str(weak)], capture_output=True).returncode
        return real.count(rule), syntax, run_suite(copy / "tests" / "fixtures" / "agent-github-app-auth")


# The three rules that are taken out, each with what stands in the copy instead.
WEAKENED = {HOST_RULE: '  [ "$protocol" = "https" ] || refuse\n', DOT_RULE: "  :\n", STOP_RULE: "  refuse() { exit 0; }\n"}


class Recipe(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # A run of the suite takes long and mostly waits; the runs share nothing, so the whole one and the weakened ones go side by side.
        pool = ThreadPoolExecutor(min(4, os.cpu_count() or 1))
        cls.addClassCleanup(pool.shutdown, cancel_futures=True)
        cls.whole = pool.submit(run_suite, SUITE_DIR)
        cls.runs = {rule: pool.submit(run_weakened, rule, replacement) for rule, replacement in WEAKENED.items()}

    def test_the_tools_the_recipe_needs_are_present(self):
        missing = [t for t in TOOLS if shutil.which(t) is None]
        self.assertEqual(missing, [], f"missing prerequisite(s): {' '.join(missing)}; the recipe's Prerequisites section lists them")

    def test_the_suite_passes_and_every_pass_is_a_line_it_printed(self):
        r = self.whole.result()
        self.assertEqual(r.returncode, 0, r.stdout[-3000:] + r.stderr[-1000:])
        passed, failed = result(r.stdout)
        self.assertEqual(failed, 0)
        self.assertGreater(passed, 100)
        self.assertEqual(passed, len(re.findall(r"^  ok ", r.stdout, re.M)))
        self.assertNotIn("  FAIL", r.stdout)
        self.assertNotIn("skip", r.stdout.lower())

    def test_a_missing_tool_is_named_and_nothing_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            for t in TOOLS:
                found = shutil.which(t)
                if t != "jq" and found:
                    os.symlink(found, os.path.join(tmp, t))
            r = run_suite(SUITE_DIR, path=tmp, timeout=60)
        self.assertEqual(r.returncode, 1)
        self.assertIn("missing prerequisite(s): jq", r.stderr)
        self.assertIsNone(result(r.stdout))

    def weakened(self, rule: str):
        """The run of the suite with this rule taken out of a copy; the copy must still be valid shell. Returns (exit code, passed, failed)."""
        found, syntax, r = self.runs[rule].result()
        self.assertEqual(found, 1, "the rule this test removes is no longer written the way the test expects")
        self.assertEqual(syntax, 0, "the weakened copy is not valid shell")
        counts = result(r.stdout)
        self.assertIsNotNone(counts, r.stdout[-1500:] + r.stderr[-500:])
        return r.returncode, counts[0], counts[1]

    def test_the_helper_refuses_another_host_alone_and_the_suite_notices_when_it_does_not(self):
        code, _, failed = self.weakened(HOST_RULE)
        self.assertNotEqual(code, 0)
        self.assertGreater(failed, 0)

    def test_the_helper_refuses_a_dot_segment_alone_and_the_suite_notices_when_it_does_not(self):
        code, _, failed = self.weakened(DOT_RULE)
        self.assertNotEqual(code, 0)
        self.assertGreater(failed, 0)

    def test_the_helper_tells_git_to_stop_and_the_suite_notices_when_it_does_not(self):
        code, _, failed = self.weakened(STOP_RULE)
        self.assertNotEqual(code, 0)
        self.assertGreater(failed, 0)


if __name__ == "__main__":
    unittest.main()
