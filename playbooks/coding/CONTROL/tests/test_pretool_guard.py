import importlib.util
import itertools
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


class BypassTests(unittest.TestCase):
    """A red-team pass over the shell guard (8.0.1-rc.1). Every sample is text fed to the guard, never run, and is a command that
    bash or zsh would run as a refused one. Each family is one way the guard once read the text differently from the shell."""
    L = "git push --force origin main"
    R = "git -C . reset --hard"
    MUST_STOP = {
        "a variable, a ${IFS} or an empty expansion builds the command": (
            "a=git; $a push --force origin main", "a=git; ${a} -C . reset --hard", 'a=git; "$a" push -f', "a='git push'; $a --force",
            "a=-f; git push $a origin main", "a=--hard; git reset $a", "a=reset; git $a --hard", "a=push; git $a --force",
            "git${IFS}push${IFS}--force${IFS}origin", "git${IFS}-C${IFS}.${IFS}reset${IFS}--hard", "git$IFS-C$IFS.${IFS}reset$IFS--hard",
            "x=' '; git${x}push --force", "g=git;$g push -f", "set -- push -f; git \"$@\"", "x='git push -f'; eval $x", "x='git push -f'; $x",
            "x=git; y=push; z=-f; $x $y $z", "f() { git \"$@\"; }; f push -f", "f() { git push \"$@\"; }; f -f"),
        "a brace list builds the command or its options": (
            "{git,push,--force,origin,main}", "{git,-C,.,reset,--hard}", "git push -{f,x} origin", "git push --{force,x}", "git re{set,x} --hard",
            "git {push,x} -f"),
        "a glob names the program": (
            "g?t push --force origin main", "/usr/bin/g[i]t -C . reset --hard", "/usr/bin/gi* push -f", "/???/git push --force", "r? -rf /", "/bin/r[m] -rf /"),
        "a substitution supplies a word": (
            "git $(echo push) --force origin", "git `echo push` -f", "$(echo git) push --force origin main", "`echo git` -C . reset --hard",
            "git push $(echo --force)", "git push origin $(git branch --show-current)", 'git push origin "$B"', "git reset $(echo --hard)",
            "git $(printf push) -f", 'git push "`printf -- -f`"'),
        "ANSI-C quotes spell the text": (
            "$'\\x67it' push --force origin main", "$'git' -C . reset --hard", "git push $'--force'", "git push -$'f'", "git push --$'force'", "git $'push' -f",
            "git status\n# it's\n$'\\x67\\x69\\x74' push -f", "true # '\n$'\\x67it' push -f", "true\u2028git push -f", "true\u0085git -C . reset --hard", "eval \"$'\\x67\\x69\\x74' push -f\"", "sh -c \"$'\\x67it' push -f\"",
            "$\"git\" push -f"),
        "an alias or a function is defined in the same text": (
            "shopt -s expand_aliases; alias g=git; g push --force origin main", "alias gp='git push'; gp -f", "alias gr='git -C .'; gr reset --hard",
            "alias grep=git; grep push -f", "alias gp='git push -f'; gp", "g(){ git \"$@\"; }; g push -f", "function g { git -C . reset --hard; }; g",
            "git() { command git \"$@\"; }; git push -f"),
        "a program runs the text it is given": (
            "env -S 'git push -f'", "env --split-string='git -C . reset --hard'", "watch 'git -C . reset --hard'", "trap 'git push -f' EXIT",
            "parallel 'git -C . reset --hard'", "ssh host 'git push -f'", "su -c 'git push --force'", "script -c 'git -C . reset --hard'",
            "python3 -c 'import os; os.system(\"git push -f\")'", "awk 'BEGIN{system(\"git -C . reset --hard\")}'", "perl -e 'system(\"git push -f\")'",
            "x='git push -f'; eval \"$x\"", "x='git -C . reset --hard'; sh -c \"$x\"", "bash -c 'git push \"$@\"' _ -f", "env 'A=1 git push -f'"),
        "arguments come from input": (
            "echo -f | xargs git push origin main", "printf %s --hard | xargs git reset", "echo / | xargs rm -rf", "printf -- -f | parallel git push",
            "echo x | xargs -n1 git push"),
        "commands come from a pipe or a file the text does not show": (
            "printf '\\x67it push -f' | sh", "echo Z2l0 | base64 -d | bash", "cat x | sh", "echo x | zsh -s", "bash <(printf x)", ". <(printf x)",
            "source <(printf x)"),
        "git spells an option or a setting in another way": (
            "git push --forc", "git push --force-w", "git push --for", "git reset --h", "git reset --ha", "git -c alias.x='push -f' x",
            "git config alias.p '!git push -f'", "git -c remote.origin.push=+main push", "git config remote.origin.push '+refs/heads/*:refs/heads/*'",
            "git --exec-path=. -c a=b push -f", "git -ca=b push -f", "git push origin +HEAD:main", "git push -vf", "git push -fv"),
        "a quote that never closes, or a line after one": (
            "git -c a=b reset --hard\necho 'x", "git push -f\necho \"x", "git -C . reset --hard #\necho '", "echo 'a\ngit push -f\n"),
        "control characters": (
            "true;\x00git push -f", "git\x00 push -f", "git push\x0b-f", "git push\x0c-f", "git push -f\x1b", "gi\x00t push -f", "cat .e\x00nv"),
        "a credential path split by quotes, escapes, braces, globs or ANSI-C quotes": (
            "cat '.e'nv", "cat .e\\nv", 'cat ."env"', "cat .e''nv", "cat .e*", "cat .en?", "cat .[e]nv", "cat .env*", "cat ~/.s*/id_rsa", "cat ~/.ss?/id_rsa",
            "cat ~/.{ssh,x}/id_rsa", "cat ~/.s{s,t}h/id_rsa", "cat<.env", "cat <.env", "d=.env; cat $d", "d=.ssh; cat ~/$d/id_rsa", "cat $'.\\x65nv'",
            "cat $'\\x7e/.ssh/id_rsa'", "ls ~/.ssh ", "cat .e$()nv", "cat ~/.[s]sh/id_rsa", "cat ~/.a*/credentials", "cat ~/.c*/op/x",
            "eval \"cat $'.\\x65nv'\"", "sh -c 'cat .e\\nv'", "head -1 .env|cat", "(cat .env)", "cat .env&", "cat .env,x", "echo x>.env;"),
        "op or security reads under another spelling": (
            "op document get x", "op inject -i t.tpl", "op run -- env", "op -f json read x", "o=op; $o read x", "r=read; op $r x", "op items get x",
            "s=security; $s find-generic-password -w", "security dump-keychain -d", "security $x", "op \"$@\""),
        "rm of a place that a variable or a list names": (
            "rm -rf $HOME", 'rm -rf "$HOME"', "rm -rf ${d:-/}", "rm -rf $(echo /)", "rm -rf {/,}", 'd=/; rm -rf "$d"', 'rm -r -f "$HOME"/x', "rm $f /x",
            "rm -rf $'/'", "rm -fr \"$X\"", 'rm -rf "`echo /`"'),
    }
    AROUND = ("%s", "true; %s", "true && %s", "true || %s", "true & %s", "true | %s", "true |& %s", "true\n%s", "true\n\n%s", "(%s)", "{ %s; }", "{ true; %s; }",
              "FOO=1 %s", "env FOO=1 %s", "if true; then %s; fi", "while :; do %s; break; done", "f() { %s; }; f", "time %s", "command %s", "exec %s", "nohup %s", "xargs %s",
              "bash -c '%s'", "sudo %s", "! %s", "echo $(%s)", "grep x f; %s", "git commit -m x && %s", "grep x f\n%s", "git commit -m x\n%s", "rg x ;%s")
    PASS = (
        "git status", "git diff --stat", "git add -A && git commit -m 'fix the parser'", 'git commit -m "Refuse git push --force in the guard"',
        "git commit -m 'stop rm -rf / and git reset --hard'", 'git commit -m "feat: handle $5 prices (see #135)"', "git commit -F msg.txt",
        "git push", "git push origin main", "git push -u origin feature/x", "git push origin HEAD", "git push --follow-tags", "git push --tags",
        "git reset --soft HEAD~1", "git reset HEAD file.txt", "git checkout -f main", "git -C app status", "git -c core.pager=cat log",
        "git branch --show-current", "grep -rn TODO src", "grep -rn 'git push --force' docs", "grep -n 'a$' f", "rg -n --glob '*.md' pattern .",
        "ls -la", "ls *.py", "cat README.md", "cat docs/ssh-setup.md", "cat src/envelope.py", "cat .env.example", "echo $HOME", 'echo "$PATH"',
        "npm test", "npm run build -- --force", "python3 -I -B -m unittest discover -s tests", "make test", 'curl -f https://example.com', "sort -f x",
        "rm -rf build", "rm -rf node_modules dist", "rm -f tmp.log", 'rm "$f"', "rm -rf ./build", "ls | xargs rm -f", "git ls-files | xargs rm -f",
        "find . -name '*.pyc' | xargs rm", "for f in *.md; do echo \"$f\"; done", "cd \"$(git rev-parse --show-toplevel)\" && ls", "ps aux | grep bash",
        "ls | wc -l", "bash scripts/ci.sh", "bash -c 'echo hi'", "sh -c \"ls\"", "echo | bash --version", "FOO=1 npm test", "export A=b && npm test",
        "cat <<EOF > f.txt\nhello world\nEOF", "git commit -m \"$(cat <<'EOF'\nAdd a thing\n\nMore text.\nEOF\n)\"", "echo done # a note", "echo $((1 + 2))",
        "git diff --name-only origin/main...HEAD", "op --version", "security list-keychains", "source .env.example", "git stash && git pull --rebase",
    )

    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("pretool_guard_bypass", SCRIPT)
        cls.guard = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.guard)

    def refused(self, command):
        return self.guard.decide({"tool_name": "Bash", "tool_input": {"command": command}}) is not None

    def test_each_form_is_refused_alone_and_in_every_place(self):
        for family, samples in self.MUST_STOP.items():
            for sample in samples:
                for around in self.AROUND:
                    if around == "bash -c '%s'" and "'" in sample:
                        continue
                    with self.subTest(family=family, command=around % sample):
                        self.assertTrue(self.refused(around % sample))

    def test_the_hook_refuses_a_sample_of_each_family(self):
        for family, samples in self.MUST_STOP.items():
            with self.subTest(family=family):
                p = hook("Bash", {"command": samples[0]})
                self.assertEqual(p.returncode, 2, samples[0])
                self.assertIn("refusing obvious", p.stderr)

    def test_ordinary_commands_still_pass(self):
        for command in self.PASS:
            with self.subTest(command=command):
                self.assertFalse(self.refused(command))

    def test_a_search_or_a_message_that_names_a_refused_command_passes(self):
        for prefix in ("grep -rn", "rg -n", "git commit -m"):
            for line in (self.L, self.R, "rm -rf /x", "op read x", "security find-generic-password"):
                for quote in ("'%s'", '"%s"'):
                    with self.subTest(command=prefix + " " + quote % line):
                        self.assertFalse(self.refused(prefix + " " + quote % line))

    def test_every_mention_only_prefix_separator_and_refused_command_together(self):
        """The property: a mention-only command, then any separator, then a refused command in any spelling, then (or around) any
        wrapper, is refused. No combination lets the mention-only command hide the rest."""
        prefixes = ("grep x f", "grep 'a;b' f", "grep \"it's\" f", "git commit -m msg", "git commit -m 'a b'", "git commit -m \"it's\"", "rg x", "rg 'a' d",
                    "git commit -m \"a # b\"", "grep -e '#' f", "git commit -m x -m y", "echo ok")
        separators = (";", " ; ", "&&", " || ", " & ", "|", " |& ", "\n", "\n\n", " ;\n", "\n  ", "\r\n", "\n#c\n", "\n# it's\n", " # c\n", "&\n")
        cores = ("git push --force origin main", "git push -f", "git -c x=y push -f origin main", "git push origin +main", "git -C . reset --hard",
                 "git --no-pager reset --hard HEAD~1", "op read op://v/i/f", "security find-generic-password -s x", "rm -rf /", "rm -r -f ~/x", "cat .env", "cat ~/.ssh/id_rsa")
        wraps = ("%s", "( %s )", "{ %s; }", "bash -c '%s'", "sh -c \"%s\"", "eval '%s'", "env FOO=1 %s", "sudo %s", "xargs %s", "$(%s)", "`%s`", "<(%s)", "time %s",
                 "command %s", "if true; then %s; fi", "for i in 1; do %s; done", "! %s", "%s &", "%s | cat", "%s > /dev/null", "cat <<E\nx\nE\n%s", "f() { %s; }; f")

        def spell(text, mode):
            words = text.split(" ")
            return (text, " ".join("'%s'" % w for w in words), " ".join('"%s"' % w for w in words), " ".join(w[:1] + "''" + w[1:] for w in words),
                    " ".join("\\" + w for w in words), " ".join("$'%s'" % "".join("\\x%02x" % ord(c) for c in w) for w in words), text.replace(" ", "\t"),
                    text.replace(" ", " \\\n"), text.replace(" ", "   "), " ".join(w[:1] + '""' + w[1:] for w in words))[mode]

        made = 0
        for n, (prefix, separator, core, wrap) in enumerate(itertools.product(prefixes, separators, cores, wraps)):
            if n % 7:
                continue                            # a spread of all combinations, 1 in 7, so that the run stays short
            body = spell(core, n % 10)
            quote = "'" if wrap.startswith(("bash -c", "eval")) else '"' if wrap.startswith("sh -c") else ""
            if quote and (quote in body or quote == '"' and ("$" in body or "\\" in body)):
                continue                            # the spelling would end the wrapper's own quote: not a valid command line
            body = wrap % body
            for command in (prefix + separator + body, body + separator + prefix):
                made += 1
                with self.subTest(command=command):
                    self.assertTrue(self.refused(command))
        self.assertGreater(made, 5000)

    def test_a_very_long_text_is_judged_in_time(self):
        import time
        for text in ("git push origin " * 2000 + "-f", "$a " * 20000 + "push -f", "echo " + "x" * 200000, "git " * 20000 + "push -f", "(" * 3000 + "git push -f" + ")" * 3000,
                     "git{a,b}{c,d}" * 30, "cat <<EOF\n" + "it's\n" * 10000 + "EOF", "git -C . " * 3000 + "push -f", "true;" * 30000, "`" * 5000):
            started = time.time()
            self.refused(text)
            self.assertLess(time.time() - started, 8, text[:30])
        self.assertTrue(self.refused("git push origin " * 2000 + "-f"))
        self.assertTrue(self.refused("$a " * 20000 + "push -f"))


class IncompleteInputTests(unittest.TestCase):
    """Text that is not a complete shell command is refused, with exit 2 and a reason; complete text passes. Hook level."""
    INCOMPLETE = {
        "unclosed quote": ("echo 'abc", 'echo "abc', "ls # ok\necho 'x", "echo \"a $(date)"),
        "unclosed substitution, group or ${": ("echo $(date", "echo `date", "echo ${x", "cat <(ls", "echo $(echo $(date)", "(ls", "echo ${x:-$(date}"),
        "heredoc with no terminator line": ("cat <<EOF\nbody", "cat <<'EOF'\nbody\nEOFX", "cat <<-E\n\tbody"),
        "a trailing pipe, && or backslash": ("git status |", "git status &&", "git status ||", "ls |&", "git status && \n", "ls \\"),
    }
    COMPLETE = ("git status", "echo $(date)", "echo `date`", "ls # it's fine", "cat <<EOF\nx\nEOF", "cat <<-'E'\n\tx\n\tE", "echo $((1 << 2))",
                "echo ${x:-a}", "ls &", "(ls)", "case a in a) ls;; esac", "ls \\\n -l", "git commit -m \"$(cat <<'EOF'\nhi\nEOF\n)\"", "echo 'a b' \"c d\"")

    def test_each_incomplete_form_is_refused_with_its_reason(self):
        for reason, samples in self.INCOMPLETE.items():
            for sample in samples:
                with self.subTest(command=sample):
                    p = hook("Bash", {"command": sample})
                    self.assertEqual(p.returncode, 2)
                    self.assertIn("incomplete shell text: " + reason, p.stderr)
                    self.assertIn("send the complete command", p.stderr)

    def test_the_two_reviewed_cases(self):
        for sample in ("echo 'unterminated", "echo $(date"):
            p = hook("Bash", {"command": sample})
            self.assertEqual((p.returncode, "incomplete shell text" in p.stderr), (2, True), sample)

    def test_complete_text_and_an_event_without_a_command_behave_as_before(self):
        for sample in self.COMPLETE:
            with self.subTest(command=sample):
                p = hook("Bash", {"command": sample})
                self.assertEqual((p.returncode, p.stderr), (0, ""))
        self.assertEqual(hook("Bash", {"command": "git status"}).returncode, 0)
        self.assertEqual(hook("Bash", {}).returncode, 2)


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
