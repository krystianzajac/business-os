import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "pretool_guard.py"


def hook(tool_name, tool_input):
    return subprocess.run(
        [sys.executable, str(SCRIPT)],
        input=json.dumps({"tool_name": tool_name, "tool_input": tool_input}),
        capture_output=True, text=True,
    )


class GuardTests(unittest.TestCase):
    def test_normal_git_inspection_allowed(self):
        self.assertEqual(hook("Bash", {"command": "git diff --stat"}).returncode, 0)

    def test_build_allowed(self):
        self.assertEqual(hook("Bash", {"command": "npm test"}).returncode, 0)

    def test_read_private_key_blocked(self):
        self.assertEqual(hook("Read", {"file_path": "/Users/person/.ssh/id_rsa"}).returncode, 2)

    def test_env_access_blocked(self):
        self.assertEqual(hook("Read", {"file_path": "/app/.env"}).returncode, 2)

    def test_shell_env_access_blocked(self):
        self.assertEqual(hook("Bash", {"command": "cat .env"}).returncode, 2)

    def test_reset_hard_blocked(self):
        self.assertEqual(hook("Bash", {"command": "git reset --hard HEAD"}).returncode, 2)

    def test_force_push_blocked(self):
        self.assertEqual(hook("Bash", {"command": "git push origin main --force"}).returncode, 2)

    def test_public_env_template_allowed(self):
        self.assertEqual(hook("Read", {"file_path": "/app/.env.example"}).returncode, 0)

    def test_search_for_onepassword_word_allowed(self):
        self.assertEqual(hook("Bash", {"command": "rg 1password docs"}).returncode, 0)

    def test_malformed_event_fails_closed(self):
        p = subprocess.run([sys.executable, str(SCRIPT)], input="bad json", capture_output=True, text=True)
        self.assertEqual(p.returncode, 2)

    def test_tool_other_than_defined_does_not_get_false_denial(self):
        self.assertEqual(hook("Grep", {"pattern": "test"}).returncode, 0)

    def test_missing_command_or_file_path_fail_closed(self):
        self.assertEqual(hook("Bash", {}).returncode, 2)
        self.assertEqual(hook("Read", {}).returncode, 2)
        self.assertEqual(hook("Edit", {"file_path": 1}).returncode, 2)

    def test_private_search_root_denied(self):
        self.assertEqual(hook("Grep", {"pattern": "secret", "path": "/Users/owner/.ssh"}).returncode, 2)
        self.assertEqual(hook("Glob", {"pattern": "*", "path": "/app/.env"}).returncode, 2)


class ShellCommandTests(unittest.TestCase):
    """Text samples only: nothing here is ever run."""
    STOP = (
        "git reset --hard", "git reset -q --hard HEAD~1", "git -C . reset --hard", "git -c a=b reset --hard", "git --no-pager --git-dir .git reset --hard",
        "git push --force", "git push -f", "git push -uf origin main", "git -c a=b push --force", "git -C app push origin main -f",
        "git push --force-with-lease=main origin main", "git push origin +main", "git push origin +HEAD:main", "/usr/bin/git -C . reset --hard",
        "rm -rf /x", "rm -r -f /x", "rm --recursive --force /x", "rm -v --force ~/x", "rm -R /x", "rm -rf build /x", "rm /x -rf", "/bin/rm -r -f /x", 'rm -r -f "/a b"',
        "op read x", "op --account a item get x", "security find-generic-password -w", "security -p a find-internet-password",
    )
    AROUND = ("%s", "cd app && %s", "true; %s", "yes | %s", "true\n%s", "true & %s", "(%s)", "sudo %s", "sudo -u app %s", "A=1 B=2 %s", "env A=1 %s",
              "if true; then %s; fi", "bash -c '%s'", "sudo sh -c 'cd app && %s'", "%s && ls", "%s > log.txt", "grep x a#b; %s", "git commit -m ok && %s")
    PASS = (
        "rm ./-rf.txt", "rm -- -rf.txt", "rm -- -f /x", "rm notes/old.txt", "rm -rf build", "rm -r -f node_modules", "rm -rf build && ls /", "rm -f build/out.log 2>/dev/null",
        "git commit -m 'never run git reset --hard'", 'git add -A && git commit -m "stop git push --force; rm -rf /x"', "git commit -m 'a\ngit reset --hard'",
        "grep -rn 'git reset --hard' docs", "rg 'git push --force' docs && ls", "cat docs/reset--hard.md",
        "git push", "git push origin main", "git push -u origin feature", "git -C app push origin fix-f", "git push --follow-tags", "git reset --soft HEAD~1",
        "git -c a=b status", "git log --grep=--hard", "git checkout -f main", "op --version", "security list-keychains", "ls # it's fine",
    )
    STILL_STOPPED = (
        "grep 'git reset --hard' run.txt | sh", "git commit -m 'git reset --hard' > run.sh", 'git commit -m "$(git reset --hard)"', "grep `git reset --hard` x",
        "grep x\ngit reset --hard", "echo 'git reset --hard'", 'rg --pre "git push --force" x', 'rg --pre="git -C . reset --hard" x',
        'rg x --hostname-bin "git push --force"', "git reset --hard # it's", "git commit -m 'it is' && git push --force 'x", "git \\\n reset --hard",
    )

    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("pretool_guard_text", SCRIPT)
        cls.guard = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.guard)

    def decide(self, command):
        return self.guard.decide({"tool_name": "Bash", "tool_input": {"command": command}})

    def test_each_command_stops_in_every_form_and_place(self):
        for command in self.STOP:
            for around in self.AROUND:
                with self.subTest(command=around % command):
                    self.assertIn("destructive/privileged", self.decide(around % command) or "allowed")

    def test_harmless_lookalikes_pass(self):
        for command in self.PASS:
            with self.subTest(command=command):
                self.assertIsNone(self.decide(command))

    def test_text_that_could_be_run_or_not_parsed_is_not_let_off(self):
        for command in self.STILL_STOPPED:
            with self.subTest(command=command):
                self.assertIn("destructive/privileged", self.decide(command) or "allowed")


class HiddenCommandTests(unittest.TestCase):
    """Business OS issue 135: text that bash reads differently from the guard's lexer.

    Every sample is only fed to the guard as hook JSON on stdin; none is ever run. LINE is a command the guard refuses
    on its own: a force-push to main, and an options-first reset (which the plain text pattern does not catch).
    """
    LINES = ("git push --force origin main", "git -C . reset --hard")
    FORMS = {
        "comment, quote, line break": (
            "grep x #'\n{L}\n#'", 'grep x #"\n{L}\n#"', "grep x #'\r\n{L}\r\n#'", "grep x ; #'\n{L}\n#'",
            "grep x # note \\\n{L}", "rg x f #'\n{L}\n#'", "git commit -m x #'\n{L}\n#'"),
        "ANSI-C quote": (
            "grep $'\\'' x f\n{L}\ngrep x f \\'", "grep $'\\'' x f; {L}; grep x f \\'",
            "git commit -m $'it\\'s'\n{L}\ngit commit -m x \\'", "rg $'\\'' x\n{L}\nrg x \\'"),
        "escaped backslash before a line break": (
            "grep x f \\\\\n{L}", "git commit -m x\\\\\n{L}", "rg x f \\\\\n{L}", "grep x f \\\\\r\n{L}"),
        "backslash and line break in double quotes": (
            'grep "x\\\\\n" f; {L}; grep \'a"\' "b\'"', 'rg "x\\\\\n" f; {L}; rg \'a"\' "b\'"',
            'git commit -m "x\\\\\n"; {L}; git commit -m \'a"\' "b\'"'),
        "quote in a heredoc body": (
            "cat <<EOF\nit's\nEOF\n{L}\necho \\'", "cat <<'EOF'\nit's\nEOF\n{L}\necho \\'",
            "cat <<-EOF\n\tit's\n\tEOF\n{L}\necho \\'", "cat <<-'EOF'\n\tit's\n\tEOF\n{L}\necho \\'",
            'cat <<EOF\nit"s\nEOF\n{L}\necho \\"', "grep x <<EOF\nit's\nEOF\n{L}\necho \\'"),
        "known gap: options-first command inside a substitution in double quotes": (
            'echo "$({L})"', 'echo "`{L}`"', 'grep x "$({L})"', "git commit -m \"$({L})\""),
    }
    PASS = (
        'grep "git push --force" notes.md', "git commit -m \"explain force push\"", "rg 'git reset --hard' docs",
        "git commit -m 'explain\n\nmore text, then a second paragraph'", "git commit -m 'a\ngit reset --hard'",
        "grep x # it's a note", "grep -n 'a#b' f && ls", "cat <<<'a string'", "echo $((1 << 2))",
    )

    def refused(self, command):
        p = hook("Bash", {"command": command})
        self.assertIn("destructive/privileged", p.stderr, repr(command))
        self.assertEqual(p.returncode, 2, repr(command))

    def test_each_form_hides_nothing(self):
        for name, templates in self.FORMS.items():
            for template in templates:
                for line in self.LINES:
                    with self.subTest(form=name, command=template.format(L=line)):
                        self.refused(template.format(L=line))

    def test_ordinary_mention_only_uses_still_pass(self):
        for command in self.PASS:
            with self.subTest(command=command):
                p = hook("Bash", {"command": command})
                self.assertEqual((p.returncode, p.stderr), (0, ""), repr(command))


class ConnectorTests(unittest.TestCase):
    """A connector tool runs only when the project lists its full name."""
    READ, QUERY = "mcp__mail__search_messages", "mcp__plugin_data_db__run-query"

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.list = Path(folder.name) / "connector_tools.json"
        self.list.write_text(json.dumps({"allowed": [self.READ, self.QUERY]}), encoding="utf-8")

    def call(self, tool, tool_input, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *(args or ("--connectors", str(self.list)))],
                              input=json.dumps({"tool_name": tool, "tool_input": tool_input}), capture_output=True, text=True)

    def denied(self, words, tool, tool_input, *args):
        result = self.call(tool, tool_input, *args)
        self.assertEqual(result.returncode, 2, (tool, tool_input, result.stderr))
        self.assertIn(words, result.stderr)

    def test_a_listed_tool_runs(self):
        for tool, value in ((self.READ, {"query": "update on the set menu, then drop the table booking"}),
                            (self.READ, {"query": "Please update me once the set is ready: https://example.com/?day=1"}),
                            (self.READ, {"query": "Can you grant us a meeting on Monday?"}),
                            (self.QUERY, {"sql": "select id, updated_at from orders -- newest first\n/* all */ where paid = true"})):
            result = self.call(tool, value)
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_an_unlisted_send_tool_is_denied(self):
        self.denied("not on this project's list", "mcp__mail__send_message", {"to": "a@example.com", "body": "Hello"})

    def test_a_tool_whose_name_changed_is_denied(self):
        for tool in (self.READ + "_v2", self.READ[:-1], self.READ.upper().replace("MCP__", "mcp__"),
                     "mcp__plugin_office_mail__search_messages", "mcp__mail2__search_messages", "mcp__mail"):
            self.denied("not on this project's list", tool, {"query": "invoice"})

    def test_a_query_tool_that_would_change_data_is_denied(self):
        for sql in ("DELETE FROM orders", "select 1; drop table orders", "with x as (update orders set paid = true returning id) select * from x",
                    "insert\n  into orders values (1)", "delete/* tidy */from orders", "-- tidy\ntruncate table orders",
                    "create or replace function f() returns int", "grant select, insert on orders to app", "merge into orders using x on true"):
            self.denied("obvious database change", self.QUERY, {"sql": sql})
            self.denied("obvious database change", self.QUERY, {"batch": [{"statement": sql}]})

    def test_a_comment_or_a_quoted_comment_mark_hides_no_change(self):
        for sql in ("select '--'; delete from orders", "/*! delete from orders */", "select '--'; delete/**/from orders",
                    "select '/*'; drop -- x\n table orders; select '*/'", "update orders/* a */set/* b */paid/* c */= true"):
            self.denied("obvious database change", self.QUERY, {"sql": sql})

    def test_an_update_is_denied_with_an_alias_only_or_quoted_names(self):
        for sql in ("update orders as o set paid = true", "update orders o set paid = true", "update only orders set paid = true",
                    'update "my orders" set "paid on" = now()', "update orders set (paid, sent) = (true, true)", "update orders set paid=true"):
            self.denied("obvious database change", self.QUERY, {"sql": sql})

    def test_a_quoted_statement_is_denied_too(self):
        self.denied("obvious database change", self.READ, {"query": "Who wrote 'delete from orders' in the report?"})
        self.denied("obvious database change", self.QUERY, {"sql": "select id from orders -- delete from orders"})

    def test_long_input_is_read_in_time(self):
        for text in ("update " * 20000, "delete " + "/**/" * 20000, "delete " + "/*" * 20000, "grant select " * 10000, "update a set " + '"' * 20000):
            self.assertEqual(self.call(self.READ, {"query": text}).returncode, 0)

    def test_input_that_cannot_be_read_is_denied(self):
        for value in (None, "select 1", ["select 1"]):
            self.denied("could not parse event", self.QUERY, value)
        bad = subprocess.run([sys.executable, str(SCRIPT), "--connectors", str(self.list)], input='{"tool_name": "mcp__', capture_output=True, text=True)
        self.assertEqual(bad.returncode, 2)

    def test_without_a_usable_list_every_connector_tool_is_denied(self):
        unset = hook(self.READ, {"query": "x"})
        self.assertEqual(unset.returncode, 2)
        self.assertIn("no list of allowed", unset.stderr)
        self.denied("cannot use the list", self.READ, {}, "--connectors", str(self.list) + ".gone")
        for text in ("", "[]", "{}", '{"allowed": "%s"}' % self.READ, '{"allowed": ["mcp__mail__*", "%s"]}' % self.READ,
                     '{"allowed": ["mcp__.*"]}', '{"allowed": [1]}'):
            self.list.write_text(text, encoding="utf-8")
            self.denied("cannot use the list", self.READ, {"query": "x"})
        self.denied("could not parse event", self.READ, {}, "--connector", str(self.list))

    def test_the_example_hook_sends_every_connector_call_here_with_an_empty_list(self):
        examples = SCRIPT.parents[1] / "examples"
        hooks = json.loads((examples / "claude_hook_fragment.json").read_text(encoding="utf-8"))["hooks"]["PreToolUse"]
        found = [h for h in hooks if re.search(h["matcher"], "mcp__mail__send_message")]
        self.assertEqual(len(found), 1)
        run = found[0]["hooks"][0]
        self.assertEqual((run["onFailure"], run["args"][1]), ("block", "--connectors"))
        self.assertTrue(run["args"][2].endswith("/.playbook/connector_tools.json"))
        self.denied("not on this project's list", self.READ, {}, "--connectors", str(examples / "connector_tools.json"))


if __name__ == "__main__":
    unittest.main()
