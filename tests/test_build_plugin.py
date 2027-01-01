"""The plugin builder, on a small invented repository in a temporary folder: no network and no real package.

Run: python3 -I -B -m unittest discover -s tests -p test_build_plugin.py   (from the repository root)
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build_plugin  # noqa: E402  (after the path is set)
RECIPE = "# Recipe: %s (v0.1.0-rc.1)\n\n| Field | Value |\n|---|---|\n| ID, revision, status | `%s`, v0.1.0-rc.1, candidate |\n| Checked by | missing |\n| Status | %s |\n\nSee the [contract](../recipe-contract/CONTRACT.md).%s\n"


def sha(data):
    return hashlib.sha256(data).hexdigest()


class Builder(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(os.path.realpath(temp.name)) / "repo"
        shutil.copytree(ROOT / "scripts", self.repo / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
        for n in ("LICENSE", "LICENSING.md", "DISCLAIMER.md", "LICENSES/Apache-2.0.txt"):
            self.put(n, "Licence text: %s\n" % n)
        self.put("recipes/plan-work/RECIPE.md", RECIPE % ("plan", "plan-work", "draft-only", " Then `hand-over`."))
        self.put("recipes/plan-work/templates/CARD.md", "# Card\n")
        self.put("recipes/hand-over/RECIPE.md", RECIPE % ("hand over", "hand-over", "draft-only", ""))
        self.put("recipes/unused/RECIPE.md", RECIPE % ("unused", "unused", "draft-only", ""))
        self.put("recipes/recipe-contract/CONTRACT.md", "# Contract\n\nFor example `unused`.\n")
        self.version = "7.0.0"
        self.git("init", "-q")
        self.skills = [{"name": "demo-start", "description": 'Use to start: "now".', "read": [["START_HERE.md"], ["PLAYBOOK.md", "for new work", "1. Plan"]]},
                       {"name": "demo-plan", "description": "Use to plan.", "read": [["RECIPES/plan-work/RECIPE.md"]]}]
        self.release()

    def put(self, name, words, mode=0o644):
        p = self.repo / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(words, encoding="utf-8")
        p.chmod(mode)

    def release(self, recipes=("plan-work",), published=False, extra=()):
        """Write the playbook, its manifest and the three registries, as a release pull request does."""
        base = "playbooks/demo/"
        self.put(base + "START_HERE.md", "# Demo Playbook v%s\n" % self.version)
        self.put(base + "PLAYBOOK.md", "# Playbook\n\n## 1. Plan\n\nText.\n")
        self.put(base + "NOTICE.md", "# Notice\n")
        self.put(base + "tool.py", "print('demo')\n", 0o755)
        for n in extra:
            self.put(base + n, "Its own.\n")
        names = sorted(["NOTICE.md", "PLAYBOOK.md", "START_HERE.md", "tool.py", *extra])
        manifest = "".join("%s  %s\n" % (sha((self.repo / base / n).read_bytes()), n) for n in names)
        self.put(base + "MANIFEST.sha256", manifest)
        self.put("releases.json", json.dumps({"repository": "https://example.invalid/demo", "packages": [{
            "id": "demo", "name": "Demo Playbook", "version": self.version, "path": "playbooks/demo", "published": published, "manifest": "MANIFEST.sha256",
            "manifest_sha256": sha(manifest.encode()), "file_count": len(names) + 1, "archive_root": "Demo Playbook v" + self.version}]}))
        self.put("packages.json", json.dumps({"packages": [{"id": "demo", "type": "playbook", "version": self.version, "recipes": list(recipes)}] + [
            {"id": r, "type": "recipe", "version": "0.1.0-rc.1", "path": "recipes/" + r} for r in ("plan-work", "hand-over", "unused", "recipe-contract")]}))
        self.put("plugins/skills.json", json.dumps({"demo": {"title": "Demo Playbook", "description": "A demo.", "tested": ["Demo results."], "skills": self.skills}}))

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.repo), "-c", "user.name=test", "-c", "user.email=test@example.invalid", "-c", "core.hooksPath=/dev/null", *args],
                       check=True, capture_output=True, env={"PATH": os.environ["PATH"], "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1"})

    def publish(self):
        """Build, commit and tag, as a release does."""
        self.build()
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", self.version)
        self.git("tag", "demo-v" + self.version)

    def run_it(self, what):
        return subprocess.run([sys.executable, "-I", "-B", str(self.repo / "scripts/build_plugin.py"), what], capture_output=True, text=True)

    def build(self):
        r = self.run_it("demo")
        self.assertEqual(r.returncode, 0, r.stderr)

    def tree(self, folder="plugins"):
        return {p.relative_to(self.repo / folder).as_posix(): p.read_bytes() for p in (self.repo / folder).rglob("*") if p.is_file()}

    def refused(self, words, what="demo"):
        before = self.tree()
        r = self.run_it(what)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn(words, r.stderr)
        self.assertEqual(self.tree(), before)                   # a refusal changes nothing

    def differs(self, words):
        r = self.run_it("--check")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn(words, r.stdout)

    def skill(self, name):
        return self.repo / "plugins/demo-7/skills" / name / "SKILL.md"

    def test_the_playbook_its_recipes_and_the_licences_go_in_unchanged(self):
        self.build()
        have = self.tree("plugins/demo-7/playbook")
        want = self.tree("playbooks/demo")
        for r in ("plan-work", "hand-over", "recipe-contract"):     # declared, named by it, and the contract
            want.update({"RECIPES/%s/%s" % (r, n): d for n, d in self.tree("recipes/" + r).items()})
        want.update({n: (self.repo / n).read_bytes() for n in ("LICENSE", "LICENSING.md", "DISCLAIMER.md", "LICENSES/Apache-2.0.txt")})
        self.assertEqual(have, want)                            # so recipes/unused is not there, and neither is SOURCE.txt
        self.assertTrue(os.access(self.repo / "plugins/demo-7/playbook/tool.py", os.X_OK))
        first = self.tree()
        self.build()
        self.assertEqual(self.tree(), first)                    # the same input gives the same bytes

    def test_the_plugin_holds_only_pages_and_skills(self):
        self.build()
        self.assertEqual({p.name for p in (self.repo / "plugins/demo-7").iterdir()}, {"playbook", "skills", "README.md", ".claude-plugin"})
        manifest = json.loads((self.repo / "plugins/demo-7/.claude-plugin/plugin.json").read_text())
        self.assertEqual(set(manifest), {"name", "version", "description", "author", "homepage", "repository", "license"})
        self.assertEqual((manifest["name"], manifest["version"]), ("demo-7", "7.0.0"))
        words = (self.repo / "plugins/demo-7/README.md").read_text()
        for line in ("`demo-v7.0.0`", "/plugin install demo-7 --marketplace example.invalid/demo", "codex plugin add demo-7@business-os", "--ref demo-v7.0.0",
                     "not named here as tested is not tested", "\n- Demo results.\n", "installs no guard, hook or setting", "does not protect another agent"):
            self.assertIn(line, words)

    def test_each_playbook_states_its_own_test_results(self):
        shutil.copytree(self.repo / "playbooks/demo", self.repo / "playbooks/other")
        for name in ("releases.json", "packages.json"):
            data = json.loads((self.repo / name).read_text())
            data["packages"].append(dict(data["packages"][0], id="other", **({"path": "playbooks/other"} if name == "releases.json" else {})))
            self.put(name, json.dumps(data))
        skills = json.loads((self.repo / "plugins/skills.json").read_text())
        skills["other"] = dict(skills["demo"], title="Other Playbook", tested=["Other results.", "Nothing else."])
        self.put("plugins/skills.json", json.dumps(skills))
        for name in ("demo", "other"):
            self.assertEqual(self.run_it(name).returncode, 0, self.run_it(name).stderr)
        demo, other = ((self.repo / "plugins" / n / "README.md").read_text() for n in ("demo-7", "other-7"))
        self.assertIn("\n- Demo results.\n", demo)
        self.assertNotIn("Other results", demo)
        self.assertIn("\n- Other results.\n- Nothing else.\n", other)
        self.assertNotIn("Demo results", other)
        self.assertEqual(self.run_it("--check").returncode, 0)
        for bad in (None, [], "Demo results.", [""], [1]):
            skills["other"]["tested"] = bad
            self.put("plugins/skills.json", json.dumps(skills))
            self.refused("other does not say what has been tested", "other")
            self.refused("other does not say what has been tested", "--check")

    def test_a_skill_opens_pages_that_exist_and_asks_for_no_permission(self):
        self.build()
        words = self.skill("demo-start").read_text()
        self.assertTrue((self.skill("demo-start").parent / "../../playbook/START_HERE.md").is_file())
        self.assertIn('2. `PLAYBOOK.md`, section "1. Plan", for new work', words)
        self.assertIn("file-reading tool, not with a shell command", words)
        self.assertIn("grants no access", words)
        self.assertNotIn("raft-only", words)
        for name in ("demo-start", "demo-plan"):
            head = self.skill(name).read_text().split("---\n")[1]
            self.assertEqual([line.split(":")[0] for line in head.splitlines()], ["name", "description"])

    def test_an_extra_field_in_a_skill_is_refused(self):
        self.skills[0]["allowed-tools"] = "Bash(*)"
        self.release()
        self.refused("and nothing else")

    def test_a_skill_keeps_the_stop_of_a_draft_only_recipe(self):
        self.build()
        for p in (self.skill("demo-plan"), self.repo / "plugins/demo-7/README.md"):
            self.assertIn("prepare and show, and stop before any effect", p.read_text())
        self.assertIn("never changes that status", self.skill("demo-plan").read_text())
        self.put("recipes/plan-work/RECIPE.md", RECIPE % ("plan", "plan-work", "checked", ""))
        self.build()
        self.assertNotIn("stop before any effect", self.skill("demo-plan").read_text())

    def test_a_teamwork_recipe_sends_the_reader_to_its_own_first_step(self):
        body = RECIPE % ("plan", "plan-work", "draft-only", "")
        self.put("recipes/plan-work/RECIPE.md", body + "\n" + build_plugin.validate.TEAM_FIRST_STEP + "\n")
        self.build()
        for p in (self.skill("demo-plan"), self.repo / "plugins/demo-7/README.md"):
            self.assertIn(build_plugin.TEAM_DRAFT, p.read_text())
        self.assertNotIn("stop before any effect", self.skill("demo-plan").read_text())
        self.assertIn("never changes that status", self.skill("demo-plan").read_text())

    def test_every_published_skill_says_what_the_first_step_of_its_recipe_says(self):
        seen = set()
        for page in sorted((ROOT / "plugins/coding-9").glob("skills/*/SKILL.md")):
            for line in re.findall(r"(?m)^\*\*Draft-only:\*\*.*$", page.read_text(encoding="utf-8")):
                for name in re.findall(r"`RECIPES/([a-z0-9-]+)/RECIPE\.md`", line):
                    with self.subTest(skill=page.parent.name, recipe=name):
                        team = build_plugin.validate.TEAM_FIRST_STEP in (ROOT / "recipes" / name / "RECIPE.md").read_text(encoding="utf-8")
                        self.assertIn(build_plugin.TEAM_DRAFT if team else build_plugin.DRAFT, line)
                        self.assertNotIn(build_plugin.DRAFT if team else build_plugin.TEAM_DRAFT, line)
                        seen.add(name)
        self.assertLessEqual(build_plugin.validate.TEAMWORK, seen)

    def test_every_declared_recipe_needs_a_skill(self):
        self.release(recipes=["hand-over", "plan-work"])
        self.refused("no skill opens the recipe hand-over")

    def test_an_unknown_recipe_page_or_section_stops_the_build(self):
        self.release(recipes=["gone"])
        self.refused("recipes/gone/RECIPE.md is missing")
        for read in ([["GONE.md"]], [["PLAYBOOK.md", "", "9. Gone"]], [["RECIPES/unused/RECIPE.md"]]):
            self.skills = [{"name": "demo-start", "description": "Use.", "read": read}]
            self.release(recipes=[])
            self.refused("is not in this playbook")

    def test_a_playbook_that_fails_its_own_check_is_refused(self):
        self.put("playbooks/demo/PLAYBOOK.md", "changed\n")
        self.refused("does not match its manifest hash")
        self.release()
        self.put("playbooks/demo/extra.md", "x")
        self.refused("unlisted file extra.md")

    def test_a_playbook_with_its_own_licence_file_is_refused(self):
        self.release(extra=["LICENSE"])
        self.refused("the playbook already holds LICENSE")

    def test_a_link_in_a_recipe_is_refused(self):
        (self.repo / "recipes/plan-work/link.md").symlink_to("/etc/hosts")
        self.refused("is a link")

    def two_majors(self):
        self.publish()
        self.version = "7.10.0"
        self.release()
        self.publish()                                          # the last 7, although "7.10.0" sorts before "7.9.0" as text
        self.git("tag", "demo-v7.9.0", "demo-v7.0.0")
        self.git("tag", "demo-v70.0.0", "demo-v7.0.0")          # another major that starts with the same digit
        self.version = "8.0.0"
        self.release()
        self.build()

    def test_a_new_major_stands_beside_the_old_one(self):
        self.two_majors()
        listing = json.loads((self.repo / ".claude-plugin/marketplace.json").read_text())
        self.assertEqual([e["name"] for e in listing["plugins"]], ["demo-7", "demo-8"])
        self.assertIn('"7.10.0"', (self.repo / "plugins/demo-7/.claude-plugin/plugin.json").read_text())
        r = self.run_it("--check")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_an_older_major_stays_as_its_release_tag_holds_it(self):
        self.two_majors()
        skill, tool = self.skill("demo-plan"), self.repo / "plugins/demo-7/playbook/tool.py"
        good = skill.read_text()
        skill.write_text(good.replace("description:", "allowed-tools: Bash(*)\ndescription:", 1))
        self.differs("demo-7/skills/demo-plan/SKILL.md differs")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "a commit does not make it right")
        self.build()
        self.differs("demo-7/skills/demo-plan/SKILL.md differs")
        skill.write_text(good)
        self.put("plugins/demo-7/hooks/hooks.json", "{}")
        self.differs("demo-7/hooks/hooks.json should not be there")
        shutil.rmtree(self.repo / "plugins/demo-7/hooks")
        tool.chmod(0o644)
        self.differs("demo-7/playbook/tool.py differs")
        tool.unlink()
        self.differs("demo-7/playbook/tool.py is missing")
        shutil.rmtree(self.repo / "plugins/demo-7")             # gone, but still in the catalogue
        self.differs("demo-7/README.md is missing")

    def test_a_published_version_stays_as_its_tag_holds_it(self):
        self.publish()
        self.release(published=True)
        self.put("recipes/hand-over/RECIPE.md", RECIPE % ("hand over", "hand-over", "draft-only", " New."))
        self.assertEqual(self.run_it("--check").returncode, 0)  # main moves on; the published plugin does not
        self.refused("a change needs a new version")
        self.skill("demo-plan").write_text("edited\n")
        self.differs("demo-plan/SKILL.md differs")
        self.version = "7.0.1"
        self.release(published=True)
        self.refused("no release tag holds this version", "--check")

    def test_a_version_named_as_without_a_plugin_gets_none_before_and_after_its_tag(self):
        self.publish()
        before = self.tree()
        self.version = "8.0.0"
        self.release()
        self.differs("plugins/demo-8")                          # without the entry the missing plugin is a fault
        skills = json.loads((self.repo / "plugins/skills.json").read_text())
        skills["demo"]["no_plugin_for"] = ["8.0.0"]
        self.put("plugins/skills.json", json.dumps(skills))
        self.assertEqual(self.run_it("--check").returncode, 0)
        self.refused("gets no plugin")
        self.assertEqual({k: v for k, v in self.tree().items() if k != "skills.json"}, {k: v for k, v in before.items() if k != "skills.json"})
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "8.0.0")
        self.git("tag", "demo-v8.0.0")
        self.assertEqual(self.run_it("--check").returncode, 0)
        shutil.rmtree(self.repo / "plugins/demo-7")             # the last plugin and the catalogue gone together are still a fault
        shutil.rmtree(self.repo / ".claude-plugin")
        self.differs("plugins/demo-7")

    def test_a_release_candidate_gets_no_plugin_and_the_last_release_stays(self):
        self.publish()
        before = self.tree()
        self.version = "7.1.0-rc.1"
        self.release()
        self.assertEqual(self.run_it("--check").returncode, 0)  # the published plugin is what it should be
        self.refused("is a release candidate")
        self.assertEqual(self.tree(), before)                   # so an installer is never offered it as an update
        self.skill("demo-plan").write_text("edited\n")
        self.differs("demo-plan/SKILL.md differs")

    def test_the_latest_released_plugin_is_expected_from_the_tags(self):
        self.publish()
        self.version = "7.1.0-rc.1"                             # the candidate is skipped, so nothing else names plugins/demo-7
        self.release()
        self.assertEqual(self.run_it("--check").returncode, 0)
        shutil.rmtree(self.repo / "plugins/demo-7")             # the folder and its catalogue entry go together
        (self.repo / ".claude-plugin/marketplace.json").unlink()
        self.differs("demo-7/README.md is missing")

    def test_the_tag_decides_and_not_the_flag(self):
        self.publish()
        self.put("recipes/hand-over/RECIPE.md", RECIPE % ("hand over", "hand-over", "draft-only", " New."))
        self.refused("a change needs a new version")            # published is still false
        self.assertEqual(self.run_it("--check").returncode, 0)
        self.put("plugins/demo-7/playbook/RECIPES/hand-over/RECIPE.md", "what a build would make\n")
        self.differs("hand-over/RECIPE.md differs")

    def test_a_major_version_never_goes_back(self):
        self.version = "7.10.0"
        self.release()
        self.publish()
        self.version = "7.9.0"
        self.release()
        for what in ("--check", "demo"):
            self.refused("older than the released 7.10.0", what)

    def test_a_second_catalogue_is_refused_wherever_it_is(self):
        self.build()
        for name in (".agents/plugins/marketplace.json", ".cursor-plugin/marketplace.json", "docs/Marketplace.JSON"):
            self.put(name, "{}")
            self.differs(name + " is a second catalogue")
            (self.repo / name).unlink()
        (self.repo / ".agents/plugins/marketplace.json").symlink_to("../../README.md")
        self.differs("is a second catalogue")

    def test_a_submodule_is_refused(self):
        self.publish()
        for name in ("plugins/demo-7/hooks", ".agents"):
            self.git("update-index", "--add", "--cacheinfo", "160000,%s,%s" % ("1" * 40, name))
            self.differs(name + " is a submodule")
            self.git("update-index", "--force-remove", name)
        self.assertEqual(self.run_it("--check").returncode, 0)

    def test_an_older_major_without_a_tag_is_refused(self):
        self.build()
        self.version = "8.0.0"
        self.release()
        self.build()
        self.refused("no release tag holds this version", "--check")
        self.git("add", "playbooks")
        self.git("commit", "-q", "-m", "x")
        self.git("tag", "demo-v7.0.0")
        self.refused("does not hold it", "--check")

    def test_an_older_version_never_replaces_a_newer_one(self):
        self.version = "7.10.0"
        self.release()
        self.build()
        self.version = "7.9.0"
        self.release()
        self.refused("already has demo-7 7.10.0")

    def test_the_check_passes_only_on_an_exact_plugin(self):
        self.differs("is missing")                              # never built
        self.build()
        r = self.run_it("--check")
        self.assertEqual((r.returncode, r.stdout), (0, "PASS 1 playbooks have an up-to-date plugin\n"))
        page = self.repo / "plugins/demo-7/playbook/PLAYBOOK.md"
        page.write_text("edited\n")
        self.differs("playbook/PLAYBOOK.md differs")
        self.build()
        self.skill("demo-plan").write_text("edited\n")
        self.differs("demo-plan/SKILL.md differs")
        self.build()
        self.put("plugins/demo-7/hooks/hooks.json", "{}")
        self.differs("hooks/hooks.json should not be there")
        self.build()
        (self.repo / "plugins/demo-7/playbook/tool.py").chmod(0o644)
        self.differs("tool.py differs")
        self.build()
        self.put("recipes/hand-over/RECIPE.md", RECIPE % ("hand over", "hand-over", "draft-only", " New."))
        self.differs("hand-over/RECIPE.md differs")             # the source moved on and the plugin did not

    def test_the_check_refuses_a_link(self):
        self.build()
        for name, target in (("plugins/demo-7/skills/more", "/etc"), ("plugins/demo-7/note.md", "README.md"), ("plugins/demo-6", "demo-7"), (".claude-plugin/more", "/etc")):
            (self.repo / name).symlink_to(target)
            self.differs(name + " is a link")
            (self.repo / name).unlink()
        self.assertEqual(self.run_it("--check").returncode, 0)

    def test_nothing_else_may_be_in_the_catalogue(self):
        self.build()
        index = self.repo / ".claude-plugin/marketplace.json"
        good = json.loads(index.read_text())
        twice = dict(good, plugins=good["plugins"] * 2)
        for bad in (dict(good, plugins=[dict(good["plugins"][0], source="./plugins/other")]), dict(good, plugins=[]), dict(good, hooks={}), twice):
            index.write_text(json.dumps(bad, indent=2) + "\n")
            self.differs("marketplace.json differs")
        self.build()
        for extra in (".claude-plugin/settings.json", "plugins/run.sh"):
            self.put(extra, "x")
            self.differs(extra + " should not be there")
            (self.repo / extra).unlink()
        self.assertEqual(self.run_it("--check").returncode, 0)
        self.put("plugins/stray-1/README.md", "x")
        self.refused("plugins/stray-1: no release tag", "--check")


if __name__ == "__main__":
    unittest.main()


class PathsAsGitRecords(unittest.TestCase):
    """On a file system that ignores case a wrong spelling of a folder hides. Git's record is the spelling that other machines see."""

    def test_the_paths_git_records_are_the_paths_the_build_makes_by_exact_case(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        import build_plugin
        pkg, about, reg = build_plugin.package(ROOT, "coding")
        # a candidate gets no plugin and a released one stays as its tag holds it; any other version is built from the folder
        # a version without a plugin leaves the last one, coding-9, as its tag holds it
        name = "coding-9" if pkg["version"] in about.get("no_plugin_for", []) else build_plugin.major(pkg)
        files, entry = (build_plugin.published(ROOT, name) if name == "coding-9" or build_plugin.candidate(pkg) or build_plugin.tagged(ROOT, pkg)
                        else build_plugin.plugin(ROOT, pkg, about, reg))
        folder = "plugins/%s/" % entry["name"]
        made = {n for n in files if n.startswith(folder)}
        recorded = set(subprocess.run(["git", "-C", str(ROOT), "ls-files", folder], capture_output=True, text=True, check=True).stdout.split("\n")) - {""}
        self.assertEqual(sorted(made - recorded), [], "made by the build, not recorded by Git (case counts)")
        self.assertEqual(sorted(recorded - made), [], "recorded by Git, not made by the build (case counts)")
