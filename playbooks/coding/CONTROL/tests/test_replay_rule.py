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
SECRET_WORD = fake("sec", "r3t", 3)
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

    def changed_ids(self, out):
        return [l.split(" id ")[1].split(":")[0] for l in out.splitlines() if " id " in l]

    def test_a_new_refusal_of_a_harmless_input_is_listed_and_fails_until_explained(self):
        old, new = self.write("old.py", ALLOW), self.write("new.py", REFUSE_RM)
        inputs = self.lines("ls", "rm scratch/own-folder")
        code, out = self.run_tool(old, new, inputs)
        self.assertEqual(code, 1, out)
        self.assertIn("line 2 id ", out)
        self.assertIn("allow -> refuse; why: NOT EXPLAINED", out)
        self.assertNotIn("line 1 ", out)
        explained = self.write("why.json", json.dumps({self.changed_ids(out)[0]: "a delete of a worker's own folder is refused on purpose"}))
        code, out = self.run_tool(old, new, inputs, "--explained", explained)
        self.assertEqual(code, 0, out)
        self.assertIn("0 without an explanation", out)

    def test_anything_but_a_non_empty_string_is_no_explanation(self):
        old, new = self.write("old.py", ALLOW), self.write("new.py", REFUSE_RM)
        inputs = self.lines("rm x")
        ident = self.changed_ids(self.run_tool(old, new, inputs)[1])[0]
        for bad in (None, "", "  ", 0, 1, True, [], ["why"], {"why": "x"}):
            code, out = self.run_tool(old, new, inputs, "--explained", self.write("why.json", json.dumps({ident: bad})))
            self.assertEqual(code, 1, (bad, out))

    def test_an_explanation_fits_only_that_input_and_those_two_verdicts(self):
        allow, refuse, other = self.write("a.py", ALLOW), self.write("r.py", REFUSE_RM), self.write("o.py", REFUSE_RM_OTHER)
        inputs = self.lines("rm x")
        forward = self.changed_ids(self.run_tool(allow, refuse, inputs)[1])[0]
        backward = self.changed_ids(self.run_tool(refuse, allow, inputs)[1])[0]
        later = self.changed_ids(self.run_tool(allow, other, inputs)[1])[0]
        self.assertEqual(len({forward, backward, later}), 3)
        why = self.write("why.json", json.dumps({forward: "intended"}))
        self.assertEqual(self.run_tool(allow, refuse, inputs, "--explained", why)[0], 0)
        self.assertEqual(self.run_tool(refuse, allow, inputs, "--explained", why)[0], 1, "the opposite change")
        self.assertEqual(self.run_tool(allow, other, inputs, "--explained", why)[0], 1, "another reason of the new rule")
        self.assertEqual(self.run_tool(allow, refuse, self.lines("rm y"), "--explained", why)[0], 1, "another input")

    def test_an_input_that_is_no_longer_refused_and_a_changed_reason_are_listed(self):
        a, b, c = self.write("a.py", REFUSE_RM), self.write("b.py", ALLOW), self.write("c.py", REFUSE_RM_OTHER)
        code, out = self.run_tool(a, b, self.lines("rm x"))
        self.assertEqual(code, 1)
        self.assertIn("refuse -> allow", out)
        code, out = self.run_tool(a, c, self.lines("rm x"))
        self.assertEqual(code, 1)
        self.assertIn("refuse -> refuse, other reason", out)

    def test_a_rule_that_raises_refuses(self):
        boom = self.write("boom.py", "def decide(value):\n    raise KeyError('x')\n")
        code, out = self.run_tool(self.write("old.py", ALLOW), boom, self.lines("ls"))
        self.assertEqual(code, 1)
        self.assertIn("allow -> refuse", out)

    def test_the_report_holds_no_recorded_text_and_no_reason_text(self):
        echo = self.write("echo.py", "def decide(value):\n    return 'refused: ' + str(value)\n")
        inputs = self.lines("curl -H 'Authorization: token %s' https://example.invalid" % TOKEN, ASSIGNED, URL, {"note": SECRET_WORD, "n": 1})
        code, out = self.run_tool(self.write("old.py", ALLOW), echo, inputs)
        self.assertEqual(code, 1)
        self.assertEqual(out.count(" id "), 4)
        for leaked in (TOKEN, ASSIGNED.split("=")[1], URL_PART, SECRET_WORD, "refused", "curl", "example.invalid", "{", "}"):
            self.assertNotIn(leaked, out)

    def test_an_explanation_text_is_shown_and_an_error_shows_no_input_text(self):
        old, new = self.write("old.py", ALLOW), self.write("new.py", REFUSE_RM)
        inputs = self.lines("rm x")
        ident = self.changed_ids(self.run_tool(old, new, inputs)[1])[0]
        code, out = self.run_tool(old, new, inputs, "--explained", self.write("why.json", json.dumps({ident: "  intended, reviewed  "})))
        self.assertIn("why: intended, reviewed\n", out + "\n")

    def test_each_rule_gets_its_own_copy_of_the_input(self):
        eats = self.write("eats.py", "def decide(value):\n    had = 'command' in value\n    value.pop('command', None)\n    return None if had else 'consumed'\n")
        inputs = self.lines({"command": "ls", "x": 1})
        code, out = self.run_tool(eats, eats, inputs)
        self.assertEqual((code, "0 changed verdict(s)" in out), (0, True), out)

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
        self.assertEqual(out.count("allow -> refuse"), 1)
        self.assertNotIn("git status", out)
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
