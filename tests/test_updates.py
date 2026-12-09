"""Negative controls for scripts/check_updates.py and the Blueprint checks in scripts/validate.py.

Each test builds a small Git repository in a temporary directory: a base commit, then one change.
"""
from __future__ import annotations

import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import check_updates  # noqa: E402
import validate  # noqa: E402

ENV = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
HEAD = "# Blueprint updates\n\nFree text.\n"


def entry(n: int, tree: str, status: str = "Ready to run", version: str = "1", bp: str = "demo") -> str:
    return (f"\n## UPD-{n:04d}\n\n- **Date:** 2026-12-05\n- **Blueprint:** `blueprints/{bp}`\n- **Version:** {version}\n"
            f"- **Status:** {status}\n- **Changed:** Something.\n- **Do:** Something.\n- **Tree:** `{tree}`\n")


class Repo(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="updates-"))
        self.git("init", "-q", "-b", "main")
        (self.tmp / "blueprints/demo").mkdir(parents=True)
        (self.tmp / "blueprints/demo/START-HERE.md").write_text("v1\n")
        self.t1 = self.tree()
        self.feed(entry(1, self.t1))
        self.base = self.commit()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def git(self, *args: str) -> str:
        return subprocess.run(["git", "-C", str(self.tmp), "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args],
                              check=True, capture_output=True, text=True, env=ENV).stdout.strip()

    def tree(self) -> str:
        self.git("add", "-A")
        return self.git("write-tree", "--prefix=blueprints/demo/")

    def feed(self, *entries: str):
        (self.tmp / "blueprints/UPDATES.md").write_text(HEAD + "".join(entries))

    def commit(self) -> str:
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", "x")
        return self.git("rev-parse", "HEAD")

    def check(self, base: str | None = "base") -> tuple[int, str]:
        self.commit()
        out = io.StringIO()
        with redirect_stdout(out):
            argv = ["--root", str(self.tmp)] + (["--base", self.base] if base is not None else [])
            code = check_updates.main(argv)
        return code, out.getvalue()

    def assertFails(self, needle: str):
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertIn(needle, out)

    def change_tree(self) -> str:
        (self.tmp / "blueprints/demo/START-HERE.md").write_text("v2\n")
        return self.tree()


class Feed(Repo):
    def test_baseline_passes(self):
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_new_entry_for_a_tree_change_passes(self):
        t2 = self.change_tree()
        self.feed(entry(2, t2, version="1.0.0"), entry(1, self.t1))
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_tree_change_without_an_entry_fails(self):
        self.change_tree()
        self.assertFails("no new entry names")

    def test_in_place_edit_fails(self):
        t2 = self.change_tree()
        self.feed(entry(1, t2))
        self.assertFails("already on the base was edited")

    def test_edit_of_status_in_place_fails(self):
        self.feed(entry(1, self.t1, status="Not ready"))
        self.assertFails("already on the base was edited")

    def test_same_version_status_change_as_a_new_entry_passes(self):
        self.feed(entry(2, self.t1, status="Not ready", version="1.0.0"), entry(1, self.t1))
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_withdrawal_by_removing_an_entry_fails(self):
        self.feed()
        self.assertFails("already on the base was edited, moved or removed")

    def test_new_entry_below_an_old_one_fails(self):
        t2 = self.change_tree()
        self.feed(entry(1, self.t1), entry(2, t2))
        self.assertFails("already on the base")

    def test_reused_id_fails(self):
        self.feed(entry(1, self.t1, status="Not ready"), entry(1, self.t1))
        self.assertFails("strictly decreasing")

    def test_duplicated_tree_field_fails(self):
        self.feed(entry(2, self.t1).replace("- **Do:** Something.\n", f"- **Do:** Something.\n- **Tree:** `{self.t1}`\n"), entry(1, self.t1))
        self.assertFails("fields must be exactly")

    def test_ambiguous_tree_fails(self):
        self.feed(entry(2, self.t1).replace("- **Do:** Something.", f"- **Do:** Take {'a' * 40} or the other."), entry(1, self.t1))
        self.assertFails("exactly one 40-character ID")

    def test_short_tree_fails(self):
        self.feed(entry(2, self.t1[:12]), entry(1, self.t1))
        self.assertFails("Tree")

    # Codex review 2026-12-09, item 4: a new entry's Version is MAJOR.MINOR.PATCH (core/VERSIONING.md);
    # only entries already on the base keep a pre-rule build number.
    def test_a_new_entry_needs_a_full_version(self):
        for v in ("14", "2", "1.0", ".".join("1000"), "01.0.0", "1.0.0-rc.0", "1.0.0-beta"):
            with self.subTest(v=v):
                self.feed(entry(2, self.t1, status="Not ready", version=v), entry(1, self.t1))
                code, out = self.check()
                self.assertEqual(code, 1, out)
                self.assertIn("Version", out)
        for v in ("1.0.0", "0.13.1", "1.0.0-rc.2"):
            with self.subTest(v=v):
                self.feed(entry(2, self.t1, status="Not ready", version=v), entry(1, self.t1))
                code, out = self.check()
                self.assertEqual(code, 0, out)

    def test_a_pre_rule_build_number_on_the_base_is_kept(self):
        # The base fixture's entry says "1", like the real feed's "13": it stays valid while unchanged.
        self.assertIn("- **Version:** 1\n", (self.tmp / "blueprints/UPDATES.md").read_text())
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_unknown_status_fails(self):
        self.feed(entry(2, self.t1, status="Ready"), entry(1, self.t1))
        self.assertFails("Status 'Ready' is not valid")

    def test_newest_entry_must_name_the_current_tree_without_a_base(self):
        self.change_tree()
        code, out = self.check(base=None)
        self.assertEqual(code, 1, out)
        self.assertIn("the newest entry for it does not name its tree", out)


    def test_removed_folder_with_ready_newest_entry_fails(self):
        shutil.rmtree(self.tmp / "blueprints/demo")
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertIn("the folder was removed but no new 'Not ready' entry withdraws it", out)
        self.assertIn("the folder is gone but its newest entry UPD-0001 is not 'Not ready'", out)

    def test_removed_folder_withdrawn_by_a_new_not_ready_entry_passes(self):
        shutil.rmtree(self.tmp / "blueprints/demo")
        self.feed(entry(2, self.t1, status="Not ready", version="1.0.0"), entry(1, self.t1))
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_unreadable_base_fails(self):
        for bad in ("0" * 40, "f" * 40, "no-such-ref", ""):
            self.base = bad
            code, out = self.check()
            self.assertEqual(code, 1, (bad, out))
            self.assertIn("never taken as first publication", out)

    def test_readable_base_without_the_feed_is_first_publication(self):
        (self.tmp / "blueprints/UPDATES.md").unlink()
        shutil.rmtree(self.tmp / "blueprints/demo")
        self.base = self.commit()
        (self.tmp / "blueprints/demo").mkdir()
        (self.tmp / "blueprints/demo/START-HERE.md").write_text("v1\n")
        self.feed(entry(1, self.tree(), version="1.0.0"))
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_crlf_rewrite_of_an_old_entry_fails(self):
        (self.tmp / "blueprints/UPDATES.md").write_bytes((HEAD + entry(1, self.t1)).replace("\n", "\r\n").encode())
        self.assertFails("already on the base was edited")


class BlueprintFiles(Repo):
    def validate_bp(self) -> list[str]:
        self.commit()
        return validate.check_blueprint_files(self.tmp)

    def test_regular_files_pass(self):
        self.assertEqual(self.validate_bp(), [])

    def test_symlink_fails(self):
        os.symlink("START-HERE.md", self.tmp / "blueprints/demo/link.md")
        self.assertTrue(any("120000" in e for e in self.validate_bp()))

    def test_submodule_fails(self):
        self.git("update-index", "--add", "--cacheinfo", f"160000,{self.base},blueprints/demo/sub")
        self.git("commit", "-q", "-m", "sub")
        self.assertTrue(any("160000" in e for e in validate.check_blueprint_files(self.tmp)))

    def test_named_output_folders_are_scanned(self):
        for name in ("dist", "__pycache__"):
            (self.tmp / "blueprints/demo" / name).mkdir()
            (self.tmp / "blueprints/demo" / name / "x.txt").write_text("see /Users/" + "alexsmith/notes.txt\n")
        errs = validate.scan(self.tmp)
        self.assertEqual(len([e for e in errs if "home-directory" in e]), 2, errs)


if __name__ == "__main__":
    unittest.main()
