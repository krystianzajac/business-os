"""waiting_for_release.py on throwaway repositories: merge commits, squash merges and rebase merges, and a board that drifts."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import importlib.util
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "waiting_for_release.py"
spec = importlib.util.spec_from_file_location("waiting_under_test", SCRIPT)
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)
ENV = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_TERMINAL_PROMPT="0", GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid",
           GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.invalid")


class Repo(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(os.path.realpath(tmp.name))
        self.git("init", "-q", "-b", "main")
        self.commit("base.txt", "base", "Start")
        self.git("branch", "prod")

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.dir, env=ENV, check=True, capture_output=True, text=True).stdout.strip()

    def commit(self, name, text, subject):
        (self.dir / name).write_text(text)
        self.git("add", name)
        self.git("commit", "-q", "-m", subject)
        return self.git("rev-parse", "HEAD")

    def run_tool(self, *extra):
        p = subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), "--repo", str(self.dir), "--integration", "main", "--production", "prod", "--json", *extra],
                           capture_output=True, text=True)
        return p.returncode, (json.loads(p.stdout) if p.returncode in (0, 1) else p.stdout)


class Flows(Repo):
    def test_merge_commits_use_ancestry_and_the_whole_change_is_one_entry(self):
        self.git("checkout", "-q", "-b", "f1")
        self.commit("a.txt", "1", "Add a")
        self.commit("a2.txt", "2", "Add a2")
        self.git("checkout", "-q", "main")
        self.git("merge", "-q", "--no-ff", "-m", "Merge pull request #1 from x/f1", "f1")
        code, r = self.run_tool()
        self.assertEqual((code, r["waiting"], r["ancestry_changes"]), (0, ["#1"], ["#1"]))

    def test_after_a_squash_promotion_only_the_change_not_in_production_waits(self):
        self.commit("a.txt", "1", "Add a (#2)")
        self.commit("b.txt", "2", "Add b (#3)")
        self.git("checkout", "-q", "prod")
        self.commit("a.txt", "1", "Release (#10)")
        self.git("checkout", "-q", "main")
        code, r = self.run_tool()
        self.assertEqual(r["ancestry_changes"], ["#3", "#2"], "ancestry alone lists both")
        self.assertEqual(r["waiting"], ["#3"])
        self.assertEqual(r["live_by_content"], ["#2"])

    def test_after_a_rebase_a_commit_with_the_same_patch_is_uncertain_when_its_file_differs_now(self):
        c1 = self.commit("a.txt", "one\n", "Add a (#4)")
        self.commit("a.txt", "one\ntwo\n", "Extend a (#5)")
        self.git("checkout", "-q", "prod")
        self.commit("other.txt", "x", "Unrelated release work")
        self.git("cherry-pick", c1)
        self.git("checkout", "-q", "main")
        code, r = self.run_tool()
        self.assertEqual((code, r["waiting"], r["live_by_content"]), (1, ["#5"], []))
        self.assertTrue(r["uncertain"][0].startswith("#4: production holds its patch"))
        self.assertIn("other.txt: production changed it", r["uncertain"][1], "a file only production changed is never silently fine")

    def test_equal_content_means_nothing_waits_whatever_ancestry_says(self):
        self.commit("a.txt", "1", "Add a (#6)")
        self.git("checkout", "-q", "prod")
        self.commit("a.txt", "1", "Release (#11)")
        self.git("checkout", "-q", "main")
        code, r = self.run_tool()
        self.assertEqual((r["waiting"], r["files_that_differ"], r["ancestry_changes"]), ([], 0, ["#6"]))

    def test_a_change_without_a_number_is_named_by_its_short_commit_id(self):
        sha = self.commit("a.txt", "1", "Plain change")
        code, r = self.run_tool()
        self.assertEqual(r["waiting"], [sha[:7]])


class Reverts(Repo):
    """Histories where production undid work: the report may never say that nothing waits."""

    def promote(self):
        self.git("checkout", "-q", "prod")

    def back(self):
        self.git("checkout", "-q", "main")

    def test_a_revert_on_production_after_the_original_is_in_its_history_is_uncertain(self):
        self.commit("feature.txt", "f", "Add feature (#1)")
        self.promote()
        self.git("merge", "-q", "--ff-only", "main")
        self.git("rm", "-q", "feature.txt")
        self.git("commit", "-q", "-m", "Revert feature (#20)")
        self.back()
        code, r = self.run_tool()
        self.assertEqual((code, r["waiting"], r["files_that_differ"]), (1, [], 1))
        self.assertEqual(len(r["uncertain"]), 1)
        self.assertIn("feature.txt: production changed it", r["uncertain"][0])

    def test_a_revert_on_production_after_a_cherry_pick_is_uncertain(self):
        c1 = self.commit("feature.txt", "f", "Add feature (#4)")
        self.promote()
        self.commit("other.txt", "o", "Unrelated release work")
        self.git("cherry-pick", c1)
        self.git("rm", "-q", "feature.txt")
        self.git("commit", "-q", "-m", "Revert feature (#21)")
        self.back()
        code, r = self.run_tool()
        self.assertEqual((code, r["waiting"]), (1, []))
        self.assertTrue(any(u.startswith("#4: production holds its patch") for u in r["uncertain"]), r["uncertain"])

    def test_a_revert_of_the_revert_leaves_nothing_to_doubt(self):
        self.commit("feature.txt", "f", "Add feature (#1)")
        self.promote()
        self.git("merge", "-q", "--ff-only", "main")
        self.git("rm", "-q", "feature.txt")
        self.git("commit", "-q", "-m", "Revert feature (#20)")
        self.git("checkout", "-q", "main", "--", "feature.txt")
        self.git("commit", "-q", "-m", "Revert the revert (#22)")
        self.back()
        code, r = self.run_tool()
        self.assertEqual((code, r["waiting"], r["uncertain"], r["files_that_differ"]), (0, [], [], 0))

    def test_a_change_reverted_in_part_is_uncertain(self):
        (self.dir / "a.txt").write_text("a")
        (self.dir / "b.txt").write_text("b")
        self.git("add", "a.txt", "b.txt")
        self.git("commit", "-q", "-m", "Add a and b (#7)")
        c = self.git("rev-parse", "HEAD")
        self.promote()
        self.commit("other.txt", "o", "Unrelated release work")
        self.git("cherry-pick", c)
        self.git("rm", "-q", "b.txt")
        self.git("commit", "-q", "-m", "Take b out again (#23)")
        self.back()
        code, r = self.run_tool()
        self.assertEqual((code, r["waiting"]), (1, []))
        self.assertTrue(any(u.startswith("#7: production holds its patch") for u in r["uncertain"]), r["uncertain"])

    def test_waiting_work_next_to_an_uncertain_revert_still_exits_1_and_names_both(self):
        self.commit("feature.txt", "f", "Add feature (#1)")
        self.promote()
        self.git("merge", "-q", "--ff-only", "main")
        self.git("rm", "-q", "feature.txt")
        self.git("commit", "-q", "-m", "Revert feature (#20)")
        self.back()
        self.commit("new.txt", "n", "Add new (#2)")
        code, r = self.run_tool()
        self.assertEqual((code, r["waiting"], len(r["uncertain"])), (1, ["#2"], 1))

    def test_a_differing_file_that_no_change_and_no_production_commit_explains_is_named(self):
        uncertain, unexplained = C.explain({"a.txt", "b.txt", "c.txt"}, {"a.txt"}, {"b.txt"})
        self.assertEqual((uncertain, unexplained), (["b.txt"], ["c.txt"]))

    def test_the_human_report_never_says_nothing_waits_while_something_is_uncertain(self):
        self.commit("feature.txt", "f", "Add feature (#1)")
        self.promote()
        self.git("merge", "-q", "--ff-only", "main")
        self.git("rm", "-q", "feature.txt")
        self.git("commit", "-q", "-m", "Revert feature (#20)")
        self.back()
        p = subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), "--repo", str(self.dir), "--integration", "main", "--production", "prod"], capture_output=True, text=True)
        self.assertEqual(p.returncode, 1)
        self.assertIn("UNCERTAIN", p.stdout)
        self.assertNotIn("nothing waits", p.stdout)
        self.assertNotIn("waiting: none\n", p.stdout)


class Board(Repo):
    def setUp(self):
        super().setUp()
        self.commit("a.txt", "1", "Add a (#7)")
        self.commit("b.txt", "2", "Add b (#8)")

    def board(self, *names):
        path = self.dir / "board.json"
        path.write_text(json.dumps(list(names)))
        return str(path)

    def test_a_board_that_agrees_passes_and_one_that_drifts_fails_in_both_directions(self):
        self.assertEqual(self.run_tool("--board", self.board("#7", "#8"))[0], 0)
        code, r = self.run_tool("--board", self.board("#7", "#9"))
        self.assertEqual((code, r["only_on_board"], r["only_in_history"]), (1, ["#9"], ["#8"]))

    def test_bad_input_is_exit_2(self):
        self.assertEqual(self.run_tool("--board", str(self.dir / "missing.json"))[0], 2)
        p = subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), "--repo", str(self.dir), "--integration", "--bad", "--production", "prod"], capture_output=True, text=True)
        self.assertEqual(p.returncode, 2)
        p = subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), "--repo", str(self.dir), "--integration", "nope", "--production", "prod"], capture_output=True, text=True)
        self.assertEqual(p.returncode, 2)


if __name__ == "__main__":
    unittest.main()
