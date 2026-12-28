"""scripts/hand_out_candidate.py against an invented repository and a local bare remote: each case stops at its own step.

Run: python3 -I -m unittest discover -s tests -p test_hand_out_candidate.py
"""
import io
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))
import hand_out_candidate  # noqa: E402
import invented_repo as ir  # noqa: E402

TAG = "sample-v1.2.0-rc.1"


class HandOut(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="hand-out-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        patcher = mock.patch.dict(os.environ, ir.GIT_ENV)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.repo = ir.make_repo(self.tmp / "repo")
        self.first = ir.git(self.repo, "rev-parse", "HEAD")
        (self.repo / "scripts" / "note.txt").write_text("a second commit, so that a different commit exists\n")
        self.commit_all("second")
        self.bare = self.tmp / "remote.git"
        ir.git(self.tmp, "init", "-q", "--bare", "-b", "main", str(self.bare))
        ir.git(self.repo, "remote", "add", "origin", str(self.bare))
        ir.git(self.repo, "push", "-q", "origin", "main")
        self.sha = ir.git(self.repo, "rev-parse", "HEAD")
        self.approved = {str(self.bare)}            # stands in for the public repository; test_the_register_names_... uses the real rule
        self.rule = mock.patch.object(hand_out_candidate, "approved", lambda root: self.approved)
        self.rule.start()
        self.addCleanup(mock.patch.stopall)

    def commit_all(self, message, push=False):
        ir.git(self.repo, "add", "-A")
        ir.git(self.repo, "commit", "-q", "-m", message)
        if push:
            ir.git(self.repo, "push", "-q", "origin", "main")
        self.sha = ir.git(self.repo, "rev-parse", "HEAD")

    def second_package(self):
        """A second invented candidate, "other", with a last release of its own."""
        shutil.copytree(self.repo / "playbooks" / "sample", self.repo / "playbooks" / "other")
        for name in ("releases.json", "packages.json"):
            f = self.repo / name
            d = json.loads(f.read_text())
            twin = json.loads(json.dumps(next(p for p in d["packages"] if p["id"] == "sample")).replace("sample-v", "other-v").replace("playbooks/sample", "playbooks/other"))
            twin["id"] = "other"
            d["packages"].append(twin)
            f.write_text(json.dumps(d, indent=2))
        self.commit_all("a second package", push=True)
        ir.git(self.repo, "tag", "other-v1.1.1")
        return "other-v" + TAG.split("-v", 1)[1]

    def both(self, *extra):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = hand_out_candidate.main(["sample", "other", "--commit", self.sha, "--root", str(self.repo), "--out", "dist", *extra])
        return code, buf.getvalue()

    def new_tags(self, where):
        return sorted(t for t in ir.git(where, "tag", "--list").split() if "-rc." in t)

    def test_several_candidates_are_all_checked_before_the_first_tag_leaves(self):
        other = self.second_package()
        code, out = self.both()
        self.assertEqual(code, 0, out)
        self.assertEqual(self.new_tags(self.bare), sorted([TAG, other]))
        self.assertEqual(out.count("HAND-OUT PASS"), 2)
        self.assertLess(out.rindex("tag names the commit"), out.index("HAND-OUT PASS"))  # every build is done before the first push

    def test_one_run_after_another_stops_until_the_first_is_recorded(self):
        self.second_package()
        self.assertEqual(self.go()[0], 0)
        self.assertEqual(self.go(package="other")[0], 6)  # the reason for handing out several in one run

    def test_if_one_of_several_does_not_build_none_is_tagged(self):
        self.second_package()
        (self.repo / "scripts" / "package_release.py").rename(self.repo / "scripts" / "real_release.py")
        (self.repo / "scripts" / "package_release.py").write_text("import sys, runpy\nif __name__ == '__main__' and 'other' in sys.argv:\n    sys.exit(1)\n"
                                                                  "g = runpy.run_path(__file__.replace('package_release', 'real_release'), run_name=__name__)\nglobals().update(g)\n")
        self.commit_all("the second does not build", push=True)
        code, out = self.both()
        self.assertEqual(code, 9, out)
        self.assertEqual((self.new_tags(self.repo), self.new_tags(self.bare)), ([], []))

    def test_if_one_of_several_exists_already_none_is_tagged(self):
        other = self.second_package()
        ir.git(self.repo, "push", "-q", "origin", f"{self.first}:refs/tags/{other}")
        code, out = self.both()
        self.assertEqual(code, 7, out)
        self.assertEqual(self.new_tags(self.bare), [other])
        self.assertNotIn(TAG, self.new_tags(self.repo))

    def test_a_refused_push_names_what_is_out_and_keeps_no_tag_that_was_not_tried(self):
        other = self.second_package()
        self.hook("pre-receive", f"while read a b ref; do [ $ref = refs/tags/{TAG} ] && exit 1; done; exit 0")
        code, out = self.both()
        self.assertEqual(code, 11, out)
        self.assertIn("handed out before the stop: none", out)
        self.assertEqual((self.new_tags(self.repo), self.new_tags(self.bare)), ([TAG], []))
        self.hook("pre-receive", f"while read a b ref; do [ $ref = refs/tags/{other} ] && exit 1; done; exit 0")
        ir.git(self.repo, "tag", "-d", TAG)
        code, out = self.both()
        self.assertEqual(code, 11, out)
        self.assertIn(f"handed out before the stop: {TAG}", out)
        self.assertEqual(self.new_tags(self.bare), [TAG])

    def during(self, when, do):
        """Run `do` once, at the first Git call for which `when(args)` is true, before that call is made."""
        real, done = hand_out_candidate.git, []

        def spy(root, *args):
            if not done and when(args):
                done.append(True)
                got = do()
                if isinstance(got, subprocess.CompletedProcess):  # an invented answer in place of the call; otherwise the real call follows
                    return got
            return real(root, *args)
        return mock.patch.object(hand_out_candidate, "git", spy)

    def test_what_is_pushed_is_the_commit_that_was_built_whatever_the_local_tag_says_by_then(self):
        other = self.second_package()
        with self.during(lambda a: a[0] == "push", lambda: ir.git(self.repo, "update-ref", f"refs/tags/{TAG}", self.first)):
            code, out = self.both()
        self.assertEqual(code, 0, out)
        self.assertEqual(sorted(l for l in self.tags_at(self.bare).splitlines()), sorted([f"{TAG} {self.sha}", f"{other} {self.sha}"]))

    def test_a_push_that_arrived_and_lost_its_answer_is_found_on_the_remote_and_counts(self):
        other = self.second_package()

        def lost():
            ir.git(self.repo, "push", "-q", str(self.bare), f"{self.sha}:refs/tags/{TAG}")
            return subprocess.CompletedProcess([], 128, "", "the connection was closed")
        with self.during(lambda a: a[0] == "push", lost):
            code, out = self.both()
        self.assertEqual(code, 0, out)
        self.assertIn(f"HAND-OUT PASS {TAG}", out)
        self.assertEqual(self.new_tags(self.bare), sorted([TAG, other]))

    def test_a_push_whose_outcome_cannot_be_read_is_called_unknown_and_stops(self):
        self.second_package()

        def gone():
            self.bare.rename(self.tmp / "away.git")
            return subprocess.CompletedProcess([], 128, "", "the connection was closed")
        with self.during(lambda a: a[0] == "push", gone):
            code, out = self.both()
        self.assertEqual(code, 14, out)
        self.assertIn(f"UNKNOWN whether {TAG}", out)
        self.assertIn("git ls-remote", out)  # what to look at before anything is repeated
        self.assertNotIn("HAND-OUT PASS", out)

    def test_each_tag_is_named_before_it_is_pushed_so_an_interruption_leaves_it_in_the_output(self):
        self.second_package()
        buf = io.StringIO()

        def stop():
            raise KeyboardInterrupt
        with redirect_stdout(buf), self.during(lambda a: a[0] == "push", stop), self.assertRaises(KeyboardInterrupt):
            hand_out_candidate.main(["sample", "other", "--commit", self.sha, "--root", str(self.repo), "--out", "dist"])
        self.assertIn(f"PUSHING {TAG} {self.sha}", buf.getvalue().splitlines()[-1])
        self.assertEqual(self.new_tags(self.repo), [TAG])  # the one that was tried stays, the other is gone

    def test_a_tag_that_cannot_be_removed_fails_the_dry_run_and_is_named(self):
        lock = self.repo / ".git" / "refs" / "tags" / (TAG + ".lock")
        with self.during(lambda a: a[:2] == ("update-ref", "-d"), lambda: lock.write_text("")):
            code, out = self.go("--dry-run")
        self.assertEqual(code, 15, out)
        self.assertIn(f"{TAG} is still here", out)
        self.assertNotIn("DRY RUN PASS", out)

    def git_fails_from_the_removal_on(self):
        """From the first removal of a tag on, every Git call on this checkout fails, as with a broken configuration: nothing can be removed and nothing can be looked up."""
        real, broken = hand_out_candidate.git, []

        def spy(root, *args):
            if broken or args[:2] == ("update-ref", "-d"):
                broken.append(args[0])
                return subprocess.CompletedProcess([], 128, "", "fatal: bad config")
            return real(root, *args)
        return mock.patch.object(hand_out_candidate, "git", spy)

    def test_a_tag_that_can_neither_be_removed_nor_looked_up_is_never_called_gone(self):
        with self.git_fails_from_the_removal_on():
            code, out = self.go("--dry-run")
        self.assertEqual(code, 15, out)
        self.assertIn(TAG, out)
        self.assertNotIn("DRY RUN PASS", out)
        self.assertEqual(self.local_tag(), TAG)  # it is indeed still there

    def test_a_real_run_names_an_untried_tag_that_it_could_not_remove_or_look_up(self):
        other = self.second_package()
        self.hook("pre-receive", "exit 1")
        with self.git_fails_from_the_removal_on():
            code, out = self.both()
        self.assertEqual(code, 11, out)
        self.assertIn(f"NOTE {other} was never pushed", out)

    def test_a_tag_that_somebody_moved_meanwhile_is_not_removed(self):
        with self.during(lambda a: a[:2] == ("update-ref", "-d"), lambda: ir.git(self.repo, "update-ref", f"refs/tags/{TAG}", self.first)):
            code, out = self.go("--dry-run")
        self.assertEqual(code, 15, out)
        self.assertEqual(ir.git(self.repo, "rev-parse", TAG), self.first)

    def test_a_dry_run_of_several_leaves_no_tag_and_the_same_package_twice_is_refused(self):
        self.second_package()
        code, out = self.both("--dry-run")
        self.assertEqual((code, out.count("DRY RUN PASS")), (0, 2), out)
        self.assertEqual((self.new_tags(self.repo), self.new_tags(self.bare)), ([], []))
        with redirect_stdout(io.StringIO()):
            self.assertEqual(hand_out_candidate.main(["sample", "sample", "--commit", self.sha, "--root", str(self.repo)]), 2)

    def go(self, *extra, commit=None, package="sample"):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = hand_out_candidate.main([package, "--commit", commit or self.sha, "--root", str(self.repo), "--out", "dist", *extra])
        return code, buf.getvalue()

    def remote_tag(self):
        return ir.git(self.repo, "ls-remote", "origin", f"refs/tags/{TAG}")

    def local_tag(self):
        return ir.git(self.repo, "tag", "--list", TAG)

    def hook(self, name, body):
        f = self.bare / "hooks" / name
        f.write_text("#!/bin/sh\n" + body + "\n")
        f.chmod(f.stat().st_mode | stat.S_IXUSR)

    def test_success_pushes_the_tag_and_reads_it_back(self):
        code, out = self.go()
        self.assertEqual(code, 0, out)
        self.assertIn("HAND-OUT PASS", out)
        self.assertTrue(self.remote_tag().startswith(self.sha), self.remote_tag())
        self.assertEqual(self.local_tag(), TAG)
        self.assertTrue(list((self.repo / "dist").glob("*.zip")))

    def test_a_dirty_file_stops_before_anything_is_made(self):
        (self.repo / "playbooks" / "sample" / "KNOWN_LIMITS.md").write_text("changed\n")
        code, out = self.go()
        self.assertEqual(code, 3, out)
        self.assertEqual((self.local_tag(), self.remote_tag()), ("", ""))

    def test_an_untracked_file_is_dirty_too(self):
        (self.repo / "stray.txt").write_text("x")
        self.assertEqual(self.go()[0], 3)

    def test_head_must_be_the_commit_given(self):
        self.assertEqual(self.go(commit=self.first)[0], 4)
        self.assertEqual(self.local_tag(), "")

    def test_the_commit_must_be_on_origin_main(self):
        (self.repo / "scripts" / "note.txt").write_text("not pushed\n")
        self.commit_all("local only")
        code, out = self.go()
        self.assertEqual(code, 5, out)
        self.assertEqual(self.remote_tag(), "")

    def test_a_failing_check_stops_before_the_tag(self):
        (self.repo / "scripts" / "check_versions.py").write_text("import sys\nprint('FAIL invented')\nsys.exit(1)\n")
        self.commit_all("break the check", push=True)
        code, out = self.go()
        self.assertEqual(code, 6, out)
        self.assertEqual((self.local_tag(), self.remote_tag()), ("", ""))

    def test_a_failed_build_removes_only_the_tag_it_made_and_pushes_nothing(self):
        (self.repo / "scripts" / "package_release.py").write_text("import sys\nsys.exit(1)\n")
        self.commit_all("break the build", push=True)
        code, out = self.go()
        self.assertEqual(code, 9, out)
        self.assertEqual((self.local_tag(), self.remote_tag()), ("", ""))

    def test_a_tag_already_here_is_never_touched(self):
        ir.git(self.repo, "tag", TAG, self.first)
        code, out = self.go()
        self.assertEqual(code, 7, out)
        self.assertEqual(ir.git(self.repo, "rev-parse", TAG), self.first)
        self.assertEqual(self.remote_tag(), "")

    def test_a_tag_already_on_the_remote_is_never_replaced(self):
        ir.git(self.repo, "push", "-q", "origin", f"{self.first}:refs/tags/{TAG}")
        code, out = self.go()
        self.assertEqual(code, 7, out)
        self.assertTrue(self.remote_tag().startswith(self.first))

    def test_a_remote_that_cannot_be_read_is_a_stop_never_no_tag(self):
        ir.git(self.repo, "remote", "set-url", "origin", str(self.tmp / "nowhere.git"))
        self.approved.add(str(self.tmp / "nowhere.git"))
        code, out = self.go()
        self.assertEqual(code, 8, out)
        self.assertEqual(self.local_tag(), "")

    def test_a_refused_push_keeps_the_local_tag_and_says_so(self):
        self.hook("pre-receive", "exit 1")
        code, out = self.go()
        self.assertEqual(code, 11, out)
        self.assertEqual(self.local_tag(), TAG)
        self.assertEqual(self.remote_tag(), "")

    def test_a_remote_that_returns_another_commit_is_caught(self):
        self.hook("post-receive", f"git update-ref refs/tags/{TAG} {self.first}")
        code, out = self.go()
        self.assertEqual(code, 12, out)

    def tags_at(self, bare):
        return ir.git(bare, "for-each-ref", "--format=%(refname:short) %(objectname)", "refs/tags")

    def other_bare(self):
        other = self.tmp / "other.git"
        ir.git(self.tmp, "clone", "-q", "--bare", str(self.bare), str(other))
        return other

    def test_only_the_one_tag_arrives_even_when_git_is_set_to_send_others(self):
        ir.git(self.repo, "config", "push.followTags", "true")
        ir.git(self.repo, "config", "tag.gpgSign", "true")
        ir.git(self.repo, "-c", "tag.gpgSign=false", "tag", "-a", "-m", "unrelated", "unrelated", self.first)
        code, out = self.go()
        self.assertEqual(code, 0, out)
        self.assertEqual(self.tags_at(self.bare), f"{TAG} {self.sha}")

    def test_several_or_differing_addresses_stop_before_anything_is_written(self):
        other = self.other_bare()
        cases = {
            "two push addresses": [("remote.origin.pushurl", str(self.bare)), ("remote.origin.pushurl", str(other))],
            "another push address": [("remote.origin.pushurl", str(other))],
            "two addresses": [("remote.origin.url", str(other))],
            "a rule that rewrites the push": [(f"url.{other}.pushInsteadOf", str(self.bare))],
            "a rule that rewrites both": [(f"url.{other}.insteadOf", str(self.bare))],
        }
        for why, settings in cases.items():
            with self.subTest(why=why):
                before = (self.repo / ".git" / "config").read_text()
                for key, value in settings:
                    ir.git(self.repo, "config", "--add", key, value)
                code, out = self.go()
                (self.repo / ".git" / "config").write_text(before)
                self.assertEqual(code, 13, out)
                self.assertEqual((self.local_tag(), self.tags_at(self.bare), self.tags_at(other)), ("", "", ""))

    def test_a_chain_of_rewriting_rules_stops(self):
        other = self.other_bare()
        ir.git(self.repo, "config", "remote.origin.url", "short:x")
        ir.git(self.repo, "config", f"url.{self.bare}.insteadOf", "short:x")
        ir.git(self.repo, "config", f"url.{other}.insteadOf", str(self.bare))
        code, out = self.go()
        self.assertEqual(code, 13, out)
        self.assertEqual((self.local_tag(), self.tags_at(self.bare), self.tags_at(other)), ("", "", ""))

    def test_an_address_that_git_could_read_as_another_remote_stops(self):
        """The selected remote lacks the commit, the other one has it: only the selected one may ever be asked."""
        other = self.other_bare()
        ir.git(self.bare, "update-ref", "refs/heads/main", self.first)
        self.assertEqual(self.go()[0], 5)
        before = (self.repo / ".git" / "config").read_text()
        relative = os.path.relpath(self.bare, self.repo)
        for why, address, expected in (("a relative path", relative, 13), ("a URL", f"file://{self.bare}", 13),
                                       ("a complete path: Git takes no remote name that starts with a slash, so the selected one answers", str(self.bare), 5)):
            with self.subTest(why=why):
                ir.git(self.repo, "config", "remote.origin.url", address)
                ir.git(self.repo, "config", f"remote.{address}.url", str(other))
                self.approved.add(address)
                code, out = self.go()
                (self.repo / ".git" / "config").write_text(before)
                self.assertEqual(code, expected, out)
                self.assertEqual((self.local_tag(), self.tags_at(self.bare), self.tags_at(other)), ("", "", ""))

    def test_the_register_names_the_only_place_and_any_other_address_stops_before_the_first_fetch(self):
        self.rule.stop()
        named = json.loads((self.repo / "releases.json").read_text(encoding="utf-8"))["repository"]
        self.assertEqual(hand_out_candidate.approved(self.repo), {named, named + ".git"})
        real, calls = hand_out_candidate.git, []

        def watch(root, *args):                      # nothing leaves this machine: a fetch is recorded and answered with a failure
            calls.append(args[0])
            return real(root, *args) if args[0] not in ("fetch", "ls-remote", "push") else subprocess.CompletedProcess(args, 1, "", "offline")

        def go(address):
            ir.git(self.repo, "config", "remote.origin.url", address)
            calls.clear()
            with mock.patch.object(hand_out_candidate, "git", watch):
                return self.go()
        other = ["https://", "https://host", "https://example.invalid?view=/repo", "https://example.invalid/?q=example", "https://example.invalid/#/repo",
                 "https://[2001:db8::1]/repo", "ssh://git@[2001:db8::1]:2222/repo", "file://", "/", " ", "host:path", "ext::sh -c x", str(self.bare),
                 named + "/", named + ".git/", named + "-2", named + "?x", named + "#x", " " + named, named.upper(), named.replace("https://", "http://"),
                 named.replace("https://", "https://user@"), named.replace("https://", "ssh://git@"), named.rsplit("/", 1)[0]]
        for address in other:
            with self.subTest(address=address):
                code, out = go(address)
                self.assertEqual(code, 13, out)
                self.assertFalse({"fetch", "ls-remote", "push", "update-ref"} & set(calls), calls)
        for address in (named, named + ".git"):
            with self.subTest(address=address):
                code, out = go(address)
                self.assertEqual((code, calls[-1]), (8, "fetch"), out)      # accepted: it got as far as the first read

    def test_a_register_without_a_repository_stops(self):
        self.rule.stop()
        for value in (None, "", "/srv/a.git", 7):
            (self.tmp / "releases.json").write_text(json.dumps({"repository": value}))
            with self.assertRaises(hand_out_candidate.Stop) as stop:
                hand_out_candidate.approved(self.tmp)
            self.assertEqual(stop.exception.code, 13)

    def test_an_unknown_remote_stops(self):
        self.assertEqual(self.go("--remote", "nope")[0], 13)

    def test_the_dry_run_does_everything_but_the_push_and_leaves_no_tag(self):
        code, out = self.go("--dry-run")
        self.assertEqual(code, 0, out)
        self.assertIn("DRY RUN PASS", out)
        self.assertEqual((self.local_tag(), self.remote_tag()), ("", ""))
        self.assertTrue(list((self.repo / "dist").glob("*.zip")))
        self.assertEqual(self.go()[0], 0)           # the real run still works afterwards

    def test_an_unknown_package_and_a_bad_commit_are_usage_errors(self):
        self.assertEqual(self.go(package="nope")[0], 2)
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(hand_out_candidate.main(["sample", "--commit", "abc", "--root", str(self.repo)]), 2)

    def test_it_never_forces_deletes_a_remote_tag_or_publishes(self):
        text = (ROOT / "scripts" / "hand_out_candidate.py").read_text(encoding="utf-8")
        for forbidden in ("--force", "--delete", "push\", remote, f\":", "gh ", "release publish", "--mirror"):
            self.assertNotIn(forbidden, text)


if __name__ == "__main__":
    unittest.main()
