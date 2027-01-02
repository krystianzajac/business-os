"""The notes of the eleven releases never tell a reader to remove the retro register: going back keeps it and its history.

Run: python3 -I -B -m unittest discover -s tests -p test_release_notes_rollback.py   (from the repository root)
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# one change decided in an earlier retro, with the reference to what was built
REGISTER = {"last_id": 1, "last_retro": "2026-12-07", "changes": [
    {"id": 1, "opened": "2026-11-30", "change": "Every quote gets a second read before it is sent", "owner": "Office owner", "due": "2026-12-14", "sign": "No quote corrected after sending",
     "status": "open", "looked_at": "2026-12-07", "evidence": "", "reason": "", "by": "", "built": "Merged change: second-read step in the quote checklist"}]}

# the eleven releases and the one before each, to which its notes describe the way back
RELEASES = {"coding": ("8.1.0", "8.0.1"), "gtm": ("4.1.0", "4.0.1"), **{d: ("1.2.0", "1.1.1") for d in (
    "customer-experience", "executive-management", "finance", "it-cybersecurity", "legal-compliance", "operations", "people-culture", "project-management", "quality-management")}}

# the later sets, oldest first: each names all eleven, or is declared in SMALLER, and follows the one before it, and its notes say what is new. A set is added in the line before the marker.
# The earlier release already has the retro recipe, so the notes keep the register and name the file to take back.
LATER = []
LATER.append(({"coding": ("8.2.0", "8.1.0"), "gtm": ("4.2.0", "4.1.0"), "customer-experience": ("1.3.0", "1.2.0"), "executive-management": ("1.3.0", "1.2.0"), "finance": ("1.3.0", "1.2.0"), "it-cybersecurity": ("1.3.0", "1.2.0"), "legal-compliance": ("1.3.0", "1.2.0"), "operations": ("1.3.0", "1.2.0"), "people-culture": ("1.3.0", "1.2.0"), "project-management": ("1.3.0", "1.2.0"), "quality-management": ("1.3.0", "1.2.0")}, ("A person's decision is final", "one-list-of-decisions")))
LATER.append(({"coding": ("8.3.0", "8.2.0"), "gtm": ("4.3.0", "4.2.0"), "customer-experience": ("1.4.0", "1.3.0"), "executive-management": ("1.4.0", "1.3.0"), "finance": ("1.4.0", "1.3.0"), "it-cybersecurity": ("1.4.0", "1.3.0"), "legal-compliance": ("1.4.0", "1.3.0"), "operations": ("1.4.0", "1.3.0"), "people-culture": ("1.4.0", "1.3.0"), "project-management": ("1.4.0", "1.3.0"), "quality-management": ("1.4.0", "1.3.0")}, ("Talk to the other agents yourself", "work-with-other-agents")))
LATER.append(({"coding": ("8.4.0", "8.3.0"), "gtm": ("4.4.0", "4.3.0"), "customer-experience": ("1.5.0", "1.4.0"), "executive-management": ("1.5.0", "1.4.0"), "finance": ("1.5.0", "1.4.0"), "it-cybersecurity": ("1.5.0", "1.4.0"), "legal-compliance": ("1.5.0", "1.4.0"), "operations": ("1.5.0", "1.4.0"), "people-culture": ("1.5.0", "1.4.0"), "project-management": ("1.5.0", "1.4.0"), "quality-management": ("1.5.0", "1.4.0")}, ("Test together with care", "work-with-other-agents")))
LATER.append(({"coding": ("8.5.0", "8.4.0"), "gtm": ("4.5.0", "4.4.0"), "customer-experience": ("1.6.0", "1.5.0"), "executive-management": ("1.6.0", "1.5.0"), "finance": ("1.6.0", "1.5.0"), "it-cybersecurity": ("1.6.0", "1.5.0"), "legal-compliance": ("1.6.0", "1.5.0"), "operations": ("1.6.0", "1.5.0"), "people-culture": ("1.6.0", "1.5.0"), "project-management": ("1.6.0", "1.5.0"), "quality-management": ("1.6.0", "1.5.0")}, ("One list for the work, one worker for each task", "one-task-list")))
LATER.append(({"coding": ("8.6.0", "8.5.0"), "gtm": ("4.6.0", "4.5.0"), "customer-experience": ("1.7.0", "1.6.0"), "executive-management": ("1.7.0", "1.6.0"), "finance": ("1.7.0", "1.6.0"), "it-cybersecurity": ("1.7.0", "1.6.0"), "legal-compliance": ("1.7.0", "1.6.0"), "operations": ("1.7.0", "1.6.0"), "people-culture": ("1.7.0", "1.6.0"), "project-management": ("1.7.0", "1.6.0"), "quality-management": ("1.7.0", "1.6.0")}, ("Start with FOR YOU", "does not stop an agent from asking")))
LATER.append(({"coding": ("8.7.0", "8.6.0"), "gtm": ("4.7.0", "4.6.0"), "customer-experience": ("1.7.1", "1.7.0"), "executive-management": ("1.7.1", "1.7.0"), "finance": ("1.7.1", "1.7.0"), "it-cybersecurity": ("1.7.1", "1.7.0"), "legal-compliance": ("1.7.1", "1.7.0"), "operations": ("1.7.1", "1.7.0"), "people-culture": ("1.7.1", "1.7.0"), "project-management": ("1.7.1", "1.7.0"), "quality-management": ("1.7.1", "1.7.0")}, ("In use today", "\"Not run\"")))
LATER.append(({"coding": ("8.8.0", "8.7.0")}, ("no permission prompts", "neither brings the other")))
LATER.append(({"coding": ("9.0.0", "8.8.0")}, ("read before it is used", "allow-list", "coding-9")))
LATER.append(({"gtm": ("5.0.0", "4.7.0")}, ("Confident copy, nothing left to remove", "never on the page")))
LATER.append(({"coding": ("10.0.0", "9.0.0")}, ("reported from the result", "real place where it exists", "no plugin")))
LATER.append(({"customer-experience": ("1.8.0", "1.7.1"), "executive-management": ("1.8.0", "1.7.1"), "finance": ("1.8.0", "1.7.1"), "it-cybersecurity": ("1.8.0", "1.7.1"), "legal-compliance": ("1.8.0", "1.7.1"), "operations": ("1.8.0", "1.7.1"), "people-culture": ("1.8.0", "1.7.1"), "project-management": ("1.8.0", "1.7.1"), "quality-management": ("1.8.0", "1.7.1")}, ("Reply where the person chose", "what it does not change")))
LATER.append(({"coding": ("11.0.0", "10.0.0")}, ("as fast as possible", "no plugin")))
LATER.append(({"gtm": ("6.0.0", "5.0.0")}, ("front door", "one approval")))
LATER.append(({"customer-experience": ("1.9.0", "1.8.0"), "quality-management": ("1.9.0", "1.8.0")}, ("start sheet", "never covers merging")))
LATER.append(({"gtm": ("6.1.0", "6.0.0")}, ("funding round", "who to contact next")))
LATER.append(({"gtm": ("6.2.0", "6.1.0")}, ("no longer stops your day", "nothing to confirm")))
LATER.append(({"coding": ("12.0.0", "11.0.0")}, ("whole way in", "return address", "setting names", "no plugin")))
LATER.append(({"gtm": ("6.3.0", "6.2.0")}, ("nobody had looked at it", "asks again only when")))
LATER.append(({"gtm": ("6.4.0", "6.3.0")}, ("before you pay for visitors", "one question")))
LATER.append(({"gtm": ("6.4.1", "6.4.0")}, ("however it was written", "closest names")))
# end of the later sets
SMALLER = ({"coding": "8.8.0"}, {"coding": "9.0.0"}, {"gtm": "5.0.0"}, {"coding": "10.0.0"}, {"coding": "11.0.0"}, {"gtm": "6.0.0"}, {p: "1.8.0" for p in RELEASES if p not in ("coding", "gtm")}, {"customer-experience": "1.9.0", "quality-management": "1.9.0"}, {"gtm": "6.1.0"}, {"gtm": "6.2.0"}, {"coding": "12.0.0"}, {"gtm": "6.3.0"}, {"gtm": "6.4.0"}, {"gtm": "6.4.1"})   # the sets that release only some of the eleven, each declared here in full
NEW_IN = tuple(LATER)
NEWEST_RELEASES = {pid: pair for releases, _ in LATER for pid, pair in releases.items()}   # each package's newest


class Rollback(unittest.TestCase):
    def notes(self):
        return [(pid, ROOT / "docs" / "release-notes" / f"{pid}-v{version}.md") for pid, (version, _) in RELEASES.items()]

    def test_there_is_a_note_for_each_of_the_eleven_and_none_is_missing(self):
        found = self.notes()
        self.assertEqual(len(found), 11)
        for pid, f in found:
            self.assertTrue(f.is_file(), pid)
            self.assertIn(f"{pid}-v{RELEASES[pid][1]}", f.read_text(encoding="utf-8"), pid)

    def test_going_back_keeps_the_register_and_works_on_a_copy(self):
        for pid, f in self.notes():
            back = " ".join(f.read_text(encoding="utf-8").split("## How to go back", 1)[1].split("\n## ", 1)[0].split())
            with self.subTest(pid):
                self.assertIn("Keep a retro register and its history, never remove it", back)
                for words in ("work on a copy", "copy each `built` reference into `change`", "remove the `built` field in the copy", "run that older check on the copy",
                              "The earlier release has no retro recipe and no check for the register", "copy the folder `RECIPES/weekly-retro` of this version to a place of its own before you replace the playbook",
                              "Only if you use an older version of that recipe that you installed separately"):
                    self.assertIn(words, back)
                self.assertIsNone(re.search(r"(?i)\bremove\b[^.]*\bretro register", back.replace("Keep a retro register and its history, never remove it", "")), back)
                self.assertNotIn("register you started", back)


    def test_the_earlier_releases_really_have_no_retro_recipe(self):
        for pid, (_, earlier) in RELEASES.items():
            tag = f"{pid}-v{earlier}"
            shown = subprocess.run(["git", "-C", str(ROOT), "show", f"{tag}:packages.json"], capture_output=True, text=True)
            self.assertEqual(shown.returncode, 0, f"{tag}: fetch every tag ({shown.stderr.strip()})")
            package, = [p for p in json.loads(shown.stdout)["packages"] if p["id"] == pid]
            with self.subTest(tag):
                self.assertNotIn("weekly-retro", package.get("recipes", []))
                files = subprocess.run(["git", "-C", str(ROOT), "ls-tree", "-r", "--name-only", tag, package["path"]], capture_output=True, text=True, check=True).stdout
                self.assertTrue(files); self.assertNotIn("check_retro", files)

    def test_this_versions_retro_recipe_works_alone_with_the_register_as_it_is(self):
        with tempfile.TemporaryDirectory() as d:
            alone = Path(d) / "weekly-retro"
            shutil.copytree(ROOT / "recipes" / "weekly-retro", alone)
            register = Path(d) / "changes.json"
            register.write_text(json.dumps(REGISTER), encoding="utf-8")
            good = subprocess.run([sys.executable, "-I", "-B", str(alone / "scripts" / "check_retro.py"), str(register)], cwd=d, capture_output=True, text=True)
            self.assertEqual(good.returncode, 0, good.stdout + good.stderr)
            register.write_text("{", encoding="utf-8")                               # the check really reads the register
            bad = subprocess.run([sys.executable, "-I", "-B", str(alone / "scripts" / "check_retro.py"), str(register)], cwd=d, capture_output=True, text=True)
            self.assertNotEqual(bad.returncode, 0)


class RollbackOfTheLaterEleven(unittest.TestCase):
    """The same eleven packages one release later: each note says what is new and gives the way back to the release it follows, with that release's ZIP and SHA-256 from releases.json."""

    def entries(self):
        return {e["id"]: e for e in json.loads((ROOT / "releases.json").read_text(encoding="utf-8"))["packages"]}

    def release_before(self, entry, tag):
        """The facts of the release before: the registry holds them until the new one is published; afterwards they are in the registry at the new one's own tag."""
        if entry.get("published") is True:
            shown = subprocess.run(["git", "-C", str(ROOT), "show", f"{tag}:releases.json"], capture_output=True, text=True)
            self.assertEqual(shown.returncode, 0, f"{tag}: fetch every tag ({shown.stderr.strip()})")
            entry, = [e for e in json.loads(shown.stdout)["packages"] if e["id"] == entry["id"]]
        return entry["last_published"]

    def test_a_note_for_each_of_the_eleven_with_the_way_back_to_the_release_before(self):
        for releases, _ in NEW_IN:
            self.way_back(releases)

    def whole(self, releases):
        """A set names all eleven, or it is declared in SMALLER exactly as it is."""
        if {pid: version for pid, (version, _) in releases.items()} not in SMALLER:
            self.assertEqual(set(releases), set(RELEASES))

    def test_a_package_missing_from_any_set_is_noticed(self):
        for releases, _ in LATER:
            for pid in releases:
                with self.subTest(pid=pid, version=releases[pid][0]), self.assertRaises(AssertionError):
                    self.whole({k: v for k, v in releases.items() if k != pid})

    def way_back(self, releases):
        entries = self.entries()
        self.whole(releases)
        for pid, (version, earlier) in releases.items():
            with self.subTest(pid):
                text = (ROOT / "docs" / "release-notes" / f"{pid}-v{version}.md").read_text(encoding="utf-8")
                self.assertIn(version, text.splitlines()[0])
                self.assertEqual(re.findall(r"(?m)^## (.+)$", text), ["What is new", "What changed in scripts and example files", "How to go back"])
                back = text.split("## How to go back\n", 1)[1]
                if NEWEST_RELEASES[pid] == (version, earlier):
                    last = self.release_before(entries[pid], f"{pid}-v{version}")
                    self.assertEqual(last["version"], earlier)
                    needles = (last["asset"]["name"], last["asset"]["sha256"], last["release_url"], f"Go back to {earlier}")
                else:                                             # an older note: the same facts in the form the note gives them
                    self.assertRegex(back, r"download `[^`]+\.zip` from https://github\.com/[^ ]+/releases/tag/%s-v%s, check it against SHA-256 `[0-9a-f]{64}`" % (re.escape(pid), re.escape(earlier)))
                    needles = (f"Go back to {earlier}",)
                for needle in needles:
                    self.assertIn(needle, back)
                self.assertIn("never remove them", back)
                self.assertIsNone(re.search(r"(?i)\bremove\b[^.]*\bretro register", back.replace("never remove them", "")), back)

    def test_each_set_is_the_next_step_of_the_same_eleven(self):
        before = RELEASES
        for releases, _ in LATER:
            self.whole(releases)
            for pid in releases:
                self.assertEqual(before[pid][0], releases[pid][1])
            before = {**before, **releases}

    def test_each_new_note_says_the_rule_and_lists_its_changed_files_with_the_checksum_of_each(self):
        import hashlib
        for releases, phrases in NEW_IN:
            for pid, (version, earlier) in releases.items():
                text = (ROOT / "docs" / "release-notes" / f"{pid}-v{version}.md").read_text(encoding="utf-8")
                with self.subTest(pid=pid, version=version):
                    for phrase in phrases:
                        self.assertIn(phrase, text)
                    rows = re.findall(r"(?m)^\| `([^`]+)` \| `([0-9a-f]{64})` \|", text)
                    said = re.search(r"Scripts and example files that changed: (\d+)", text)
                    self.assertEqual(int(said.group(1)), len(rows))
                    if NEWEST_RELEASES[pid] == (version, earlier):   # the files are in the state of the newest release only
                        for path, digest in rows:
                            self.assertEqual(hashlib.sha256((ROOT / "recipes" / path[8:] if path.startswith("RECIPES/") else ROOT / "playbooks" / pid / path).read_bytes()).hexdigest(), digest, path)


if __name__ == "__main__":
    unittest.main()
