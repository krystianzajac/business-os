"""replay_rule.py: lists every changed verdict, masks secrets, runs no input, and fails on a change nobody explained."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "CONTROL" / "scripts" / "replay_rule.py"
GUARD = ROOT / "CONTROL" / "scripts" / "pretool_guard.py"

ALLOW = "def decide(value):\n    return None\n"
REFUSE_RM = "def decide(value):\n    return 'no rm' if 'rm ' in str(value) else None\n"
REFUSE_RM_OTHER = "def decide(value):\n    return 'rm is refused here' if 'rm ' in str(value) else None\n"


def fake(prefix, unit="A1b2C3d4", times=5):
    """A secret-shaped value, assembled at run time so that this file holds no secret-shaped text."""
    return prefix + unit * times


TOKEN = fake("gh" + "p_")
PASSWORD = fake("pw", "x9", 4)
ASSIGNED = "export " + "API" + "_KEY" + "=" + fake("v", "k7", 6)
URL_PART = fake("u", "r5", 4)
URL = "git clone https://" + "user" + ":" + URL_PART + "@example.invalid/r.git"


class Replay(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def write(self, name, text):
        path = self.dir / name
        path.write_text(text, encoding="utf-8")
        return str(path)

    def lines(self, *values):
        return self.write("inputs.jsonl", "".join(json.dumps(v) + "\n" for v in values))

    def run_tool(self, *args):
        p = subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), *args], capture_output=True, text=True)
        return p.returncode, p.stdout + p.stderr

    def test_the_same_rule_twice_changes_nothing(self):
        rule = self.write("a.py", REFUSE_RM)
        code, out = self.run_tool(rule, rule, self.lines("ls", "rm x"))
        self.assertEqual(code, 0, out)
        self.assertIn("0 changed verdict(s)", out)

    def test_a_new_refusal_of_a_harmless_input_is_listed_and_fails_until_explained(self):
        old, new = self.write("old.py", ALLOW), self.write("new.py", REFUSE_RM)
        inputs = self.lines("ls", "rm scratch/own-folder")
        code, out = self.run_tool(old, new, inputs)
        self.assertEqual(code, 1, out)
        self.assertIn("[new refusal]", out)
        self.assertIn("rm scratch/own-folder", out)
        self.assertNotIn("] ls", out)
        ident = out.split("\n")[1].split()[0]
        explained = self.write("why.json", json.dumps({ident: "a delete of a worker's own folder is refused on purpose"}))
        code, out = self.run_tool(old, new, inputs, "--explained", explained)
        self.assertEqual(code, 0, out)
        self.assertIn("0 without an explanation", out)

    def test_an_empty_explanation_does_not_count(self):
        old, new = self.write("old.py", ALLOW), self.write("new.py", REFUSE_RM)
        inputs = self.lines("rm x")
        ident = self.run_tool(old, new, inputs)[1].split("\n")[1].split()[0]
        code, out = self.run_tool(old, new, inputs, "--explained", self.write("why.json", json.dumps({ident: "  "})))
        self.assertEqual(code, 1, out)

    def test_an_input_that_is_no_longer_refused_and_a_changed_reason_are_listed(self):
        a, b, c = self.write("a.py", REFUSE_RM), self.write("b.py", ALLOW), self.write("c.py", REFUSE_RM_OTHER)
        code, out = self.run_tool(a, b, self.lines("rm x"))
        self.assertEqual(code, 1)
        self.assertIn("[no longer refused]", out)
        code, out = self.run_tool(a, c, self.lines("rm x"))
        self.assertEqual(code, 1)
        self.assertIn("[other reason]", out)

    def test_a_rule_that_raises_refuses(self):
        boom = self.write("boom.py", "def decide(value):\n    raise KeyError('x')\n")
        code, out = self.run_tool(self.write("old.py", ALLOW), boom, self.lines("ls"))
        self.assertEqual(code, 1)
        self.assertIn("error: KeyError", out)

    def test_a_secret_is_masked_in_the_input_and_in_a_reason_that_repeats_it(self):
        echo = self.write("echo.py", "def decide(value):\n    return 'refused: ' + str(value)\n")
        inputs = self.lines("curl -H 'Authorization: token %s' https://example.invalid" % TOKEN, ASSIGNED, URL)
        code, out = self.run_tool(self.write("old.py", ALLOW), echo, inputs)
        self.assertEqual(code, 1)
        for leaked in (TOKEN, ASSIGNED.split("=")[1], URL_PART):
            self.assertNotIn(leaked, out)
        self.assertGreaterEqual(out.count("[MASKED]"), 3)

    def test_no_input_is_executed(self):
        marker = self.dir / "made-by-the-input"
        inputs = self.lines("touch %s" % marker, {"tool_name": "Bash", "tool_input": {"command": "touch %s" % marker}})
        code, out = self.run_tool(self.write("old.py", ALLOW), self.write("new.py", REFUSE_RM), inputs, "--bash")
        self.assertEqual(code, 0, out)
        self.assertFalse(marker.exists())

    def test_the_real_guard_replays_as_bash_events(self):
        mutant = self.write("new.py", "import importlib.util\nspec = importlib.util.spec_from_file_location('g', %r)\ng = importlib.util.module_from_spec(spec)\n"
                            "spec.loader.exec_module(g)\n\ndef decide(event):\n    cmd = event['tool_input']['command']\n"
                            "    return 'status is refused' if cmd == 'git status' else g.decide(event)\n" % str(GUARD))
        code, out = self.run_tool(str(GUARD), mutant, self.lines("git status", "git diff", "git reset --hard HEAD"), "--bash")
        self.assertEqual(code, 1, out)
        self.assertEqual(out.count("[new refusal]"), 1)
        self.assertIn("git status", out)
        self.assertIn("1 changed verdict(s)", out)

    def test_errors_are_exit_2_and_say_nothing_of_the_input(self):
        good = self.write("a.py", ALLOW)
        self.assertEqual(self.run_tool(good, good, str(self.dir / "missing.jsonl"))[0], 2)
        self.assertEqual(self.run_tool(good, self.write("none.py", "x = 1\n"), self.lines("ls"))[0], 2)
        code, out = self.run_tool(good, good, self.write("bad.jsonl", TOKEN + "\n"))
        self.assertEqual(code, 2)
        self.assertNotIn(TOKEN, out)
        self.assertEqual(self.run_tool(good, good, self.lines("ls"), "--explained", self.write("e.json", "[]"))[0], 2)


if __name__ == "__main__":
    unittest.main()
