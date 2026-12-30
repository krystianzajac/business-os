"""Every department playbook can be packaged by id: as a dry run while it is a candidate, and as a release once promoted.

The departments are read from packages.json (playbooks that pin a common contract), so a new one is covered as soon as
it is registered. A released one is first turned back into a candidate in the copy (as_candidate.py). All work happens on a temporary copy; nothing is released.
"""
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))
import as_candidate  # noqa: E402
import check_versions  # noqa: E402
import package_release  # noqa: E402
import validate  # noqa: E402

COMMIT = "0123456789abcdef0123456789abcdef01234567"
REGISTRY = json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["packages"]
DEPARTMENTS = [{**p, "version": as_candidate.RC, "status": "candidate"} for p in as_candidate.departments(REGISTRY)]
SKIP = shutil.ignore_patterns(".git", "__pycache__", "dist", "node_modules")


def run(fn, argv):
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = fn(argv)
    return code, buf.getvalue()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_manifest(base, name):
    files = sorted(p.relative_to(base).as_posix() for p in base.rglob("*") if p.is_file() and p.name != name)
    (base / name).write_text("".join(f"{sha(base / f)}  {f}\n" for f in files), encoding="utf-8")
    return sha(base / name), len(files) + 1


class Copy(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="pb-departments-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.root = self.tmp / "repo"
        shutil.copytree(ROOT, self.root, ignore=SKIP)
        as_candidate.as_candidate(self.root)
        # The copy is not a git checkout; SourceControls in test_validate.py and TagBuild below use a real one.
        for name, fake in (("check_source", mock.Mock(return_value=[])),
                           ("git_object", mock.Mock(return_value=COMMIT)),
                           ("in_commit", lambda root, ref, path: (root / path).exists())):
            patcher = mock.patch.object(package_release, name, fake)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.out = self.tmp / "out"

    def assert_names_its_contract(self, p, source):
        """SOURCE.txt in the ZIP names what the package requires: the pin in packages.json, or else the files that its own
        COMMON_PIN.md pins."""
        if "common_contract" in p:
            self.assertIn(p["common_contract"]["sha256"], source)
            return
        pins = package_release.own_pins(self.root, p)
        self.assertEqual([n for n, _ in pins], ["core/COMMON_ARCHITECTURE.md", "core/DURABLE_MEMORY.md", "core/STOPS_AND_GATES.md"], p["id"])
        for name, digest in pins:
            self.assertEqual(digest, sha(ROOT / name), name)
            self.assertIn(f"Requires, not included here: {name}, SHA-256 {digest}\n", source)

    def build(self, pid, *extra):
        return run(package_release.main, [pid, "--root", str(self.root), "--out", str(self.out), "--commit", COMMIT, *extra])

    def built(self):
        zips = list(self.out.glob("*.zip"))
        self.assertEqual(len(zips), 1, zips)
        return zips[0]

    def edit_json(self, name, fn):
        path = self.root / name
        data = json.loads(path.read_text(encoding="utf-8"))
        fn(data)
        path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

    def promote(self, pid, changelog=True, wording=True):
        """What a release pull request does (candidates/README.md): move, version, change log, manifest, pins."""
        p = next(x for x in DEPARTMENTS if x["id"] == pid)
        rc, version = p["version"], p["version"].split("-rc.")[0]
        base = self.root / "playbooks" / pid
        if self.root / p["path"] != base:
            shutil.move(str(self.root / p["path"]), str(base))
        for f in sorted(x for x in base.rglob("*") if x.is_file() and x.name not in ("CHANGELOG.md", p["manifest"])):
            text = f.read_text(encoding="utf-8").replace(rc, version)
            if wording and f.name in ("START_HERE.md", "NOTICE.md"):
                text = text.replace(" (candidate)", "").replace("Candidate: not released", "Released")
            if wording:
                text = text.replace("not yet published", "published")
            f.write_text(text, encoding="utf-8")
        if changelog:
            log = base / "CHANGELOG.md"
            log.write_text(log.read_text(encoding="utf-8").replace("\n", f"\n\n## v{version}\n\nFirst release.\n", 1), encoding="utf-8")
        else:  # a change log that already names the version (a refreshed playbook) must not hide the missing entry
            log = base / "CHANGELOG.md"
            log.write_text(log.read_text(encoding="utf-8").replace(version, "0.0.0"), encoding="utf-8")
        pin, count = write_manifest(base, p["manifest"])
        path = f"playbooks/{pid}"

        def register(data):
            next(x for x in data["packages"] if x["id"] == pid).update(path=path, version=version, status="release prepared", manifest_sha256=pin)

        def release(data):
            data["packages"].append({
                "id": pid, "name": f"{pid} playbook", "version": version, "path": path, "manifest": p["manifest"],
                "manifest_sha256": pin, "file_count": count, "status": "release prepared", "published": False,
                "tag": f"{pid}-v{version}", "archive_root": f"{pid} playbook v{version}", "offline_tests": []})
        self.edit_json("packages.json", register)
        self.edit_json("releases.json", release)
        return version


class DryRun(Copy):
    def test_there_are_departments_to_check(self):
        self.assertGreaterEqual(len(DEPARTMENTS), 9)

    def test_every_department_packages_as_a_dry_run(self):
        for p in DEPARTMENTS:
            with self.subTest(id=p["id"]):
                shutil.rmtree(self.out, ignore_errors=True)
                code, out = self.build(p["id"], "--dry-run")
                self.assertEqual(code, 0, out)
                self.assertIn("DRY RUN", out)
                z = self.built()
                self.assertNotIn(" ", z.name)
                self.assertTrue(z.name.endswith(f"v{p['version']}.zip"), z.name)
                self.assertEqual((self.out / f"{z.name}.sha256").read_text(), f"{sha(z)}  {z.name}\n")
                first = sha(z)
                with zipfile.ZipFile(z) as zf:
                    top = zf.namelist()[0].split("/")[0]
                    source = zf.read(f"{top}/SOURCE.txt").decode("utf-8")
                    names = {n[len(top) + 1:] for n in zf.namelist()}
                have = {f.relative_to(self.root / p["path"]).as_posix() for f in (self.root / p["path"]).rglob("*") if f.is_file()}
                recipes = {n for n in names if n.startswith("RECIPES/")}
                self.assertEqual(names - have - recipes, {"LICENSE", "LICENSING.md", "DISCLAIMER.md", "SOURCE.txt", "LICENSES/Apache-2.0.txt"})
                self.assertEqual(have - names, set())
                self.assertIn("CHANGELOG.md", names)
                self.assertIn("Candidate: not released, no release tag", source)
                self.assertNotIn("Release tag:", source)
                self.assert_names_its_contract(p, source)
                self.assertEqual(self.build(p["id"], "--dry-run")[0], 0)
                self.assertEqual(sha(z), first)

    def test_every_zip_holds_each_recipe_its_files_use(self):
        """Unpacked alone, every recipe the playbook or a packed recipe names is there, unchanged, with its status."""
        recipes = {p.name for p in (ROOT / "recipes").iterdir() if p.is_dir()}
        for p in DEPARTMENTS:
            with self.subTest(id=p["id"]):
                shutil.rmtree(self.out, ignore_errors=True)
                code, out = self.build(p["id"], "--dry-run")
                self.assertEqual(code, 0, out)
                with zipfile.ZipFile(self.built()) as zf:
                    top = zf.namelist()[0].split("/")[0] + "/"
                    files = {n[len(top):]: zf.read(n) for n in zf.namelist()}
                packed = {n.split("/")[1] for n in files if n.startswith("RECIPES/")}
                own, used = set(), set()
                for n, data in files.items():
                    if n.endswith("CHANGELOG.md") or n in ("SOURCE.txt", "RECIPES.sha256"):
                        continue
                    text = re.sub(r"(?m)^The ZIP also has .*$", "", data.decode("utf-8"))  # recipes another recipe needs, not this playbook
                    found = recipes & (set(re.findall(r"`([a-z0-9-]+)`", text)) | set(re.findall(r"(?:recipes|RECIPES)/([a-z0-9-]+)", text)))
                    if not n.startswith("RECIPES/"):
                        own |= found
                    if n.startswith("RECIPES/recipe-contract/"):
                        continue  # the contract only names recipes as examples
                    used |= found
                self.assertEqual(own - {"recipe-contract"}, set(p["recipes"]))
                self.assertEqual(p["recipes"], sorted(p["recipes"]))
                self.assertLessEqual(used, packed)
                self.assertIn("recipe-contract", packed)
                source, first = files["SOURCE.txt"].decode("utf-8"), files["START_HERE.md"].decode("utf-8")
                for rid in packed:
                    base = self.root / "recipes" / rid
                    want = {"RECIPES/" + f.relative_to(self.root / "recipes").as_posix(): f.read_bytes() for f in base.rglob("*") if f.is_file()}
                    self.assertEqual({n: d for n, d in files.items() if n.startswith(f"RECIPES/{rid}/")}, want)
                    for n, data in want.items():
                        self.assertIn(f"{hashlib.sha256(data).hexdigest()}  {n}", source)
                    self.assertIn(f"`{rid}`" if rid not in p["recipes"] and rid != "recipe-contract" else f"`RECIPES/{rid}/", first)
                self.assertIn("except links to ../../recipes/, see below", source)
                for rid in packed - {"recipe-contract"}:
                    self.assertRegex(source, rf"(?m)^- {rid}, v[^;]+; draft-only, not independently checked$")
                for rid in p["recipes"]:
                    _, version, status = package_release.RECIPE_STATUS.search(files[f"RECIPES/{rid}/RECIPE.md"].decode("utf-8")).groups()
                    self.assertIn(f"- {rid}, v{version}, {status}", source)
                    self.assertRegex(first, rf"(?m)^\| \[{rid}\].*\| v{re.escape(version)}, {re.escape(status)} \| `RECIPES/{rid}/RECIPE\.md` \| Draft only: prepare and show \|$")

    def test_publishing_a_release_never_changes_its_recipes(self):
        self.assertEqual(package_release.WITHOUT_RECIPES, {"coding-v6.12.0", "gtm-v1.3.0", "design-kit-v1.0"})
        for pkg in json.loads((ROOT / "releases.json").read_text(encoding="utf-8"))["packages"]:
            reg = {**next(p for p in REGISTRY if p["id"] == pkg["id"]), "recipes": ["versioning"]}
            want = ([], []) if pkg["tag"] in package_release.WITHOUT_RECIPES else (["versioning", "recipe-contract"], [])
            for published in (False, True):
                with self.subTest(tag=pkg["tag"], published=published):
                    self.assertEqual(package_release.package_recipes(self.root, {**pkg, "published": published}, reg), want)

    def test_a_missing_recipe_stops_the_build(self):
        shutil.rmtree(self.root / "recipes" / "versioning")
        code, out = self.build("finance", "--dry-run")
        self.assertEqual(code, 1, out)
        self.assertIn("recipes/versioning/RECIPE.md is missing", out)
        self.assertEqual(list(self.out.glob("*.zip")), [])

    def test_a_recipe_script_is_listed_as_software(self):
        self.assertEqual(self.build("it-cybersecurity", "--dry-run")[0], 0)
        with zipfile.ZipFile(self.built()) as zf:
            top = zf.namelist()[0].split("/")[0]
            source = zf.read(f"{top}/SOURCE.txt").decode("utf-8")
        self.assertIn("RECIPES/agent-runtime-upgrade/upgrade_gate.py", source.split("\nLicences\n")[1])

    def test_a_candidate_never_builds_as_a_release(self):
        for p in DEPARTMENTS:
            with self.subTest(id=p["id"]):
                for extra in ((), ("--expect-version", p["version"]), ("--expect-version", p["version"].split("-rc.")[0])):
                    code, out = self.build(p["id"], *extra)
                    self.assertEqual(code, 2, out)
                    self.assertIn("is a candidate", out)
                self.assertFalse(list(self.out.glob("*")))

    def test_a_dry_run_cannot_claim_a_tag_version(self):
        with self.assertRaises(SystemExit), mock.patch("sys.stderr", io.StringIO()):
            self.build("finance", "--dry-run", "--expect-version", "1.0.0")

    def test_a_dry_run_refuses_an_unknown_id_and_a_package_without_a_manifest(self):
        for pid in ("no-such-package", next(p["id"] for p in REGISTRY if p["status"] == "candidate" and not p.get("manifest"))):
            code, out = self.build(pid, "--dry-run")
            self.assertEqual(code, 2, out)

    def test_a_changed_file_is_not_packaged(self):
        f = self.root / next(p["path"] for p in DEPARTMENTS if p["id"] == "operations") / "ROUTES.md"
        f.write_text(f.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        code, out = self.build("operations", "--dry-run")
        self.assertEqual(code, 1, out)
        self.assertIn("ROUTES.md does not match", out)
        self.assertFalse(list(self.out.glob("*")))


class Release(Copy):
    def test_every_department_releases_by_id_once_promoted(self):
        for p in DEPARTMENTS:
            with self.subTest(id=p["id"]):
                shutil.rmtree(self.out, ignore_errors=True)
                version = self.promote(p["id"])
                code, out = self.build(p["id"], "--expect-version", version)
                self.assertEqual(code, 0, out)
                self.assertNotIn("DRY RUN", out)
                with zipfile.ZipFile(self.built()) as zf:
                    source = zf.read(next(n for n in zf.namelist() if n.endswith("/SOURCE.txt"))).decode("utf-8")
                self.assertIn(f"Release tag: {p['id']}-v{version}", source)
                self.assert_names_its_contract(p, source)
        for fn in (validate.main, check_versions.main):
            code, out = run(fn, ["--root", str(self.root)])
            self.assertEqual(code, 0, out)

    def test_a_rebuild_after_publishing_gives_the_same_zip(self):
        for p in DEPARTMENTS:
            with self.subTest(id=p["id"]):
                version, made = self.promote(p["id"]), []
                for status, published in (("release prepared", False), ("released", True)):
                    self.edit_json("packages.json", lambda d: next(x for x in d["packages"] if x["id"] == p["id"]).update(status=status))
                    self.edit_json("releases.json", lambda d: next(x for x in d["packages"] if x["id"] == p["id"]).update(status=status, published=published))
                    shutil.rmtree(self.out, ignore_errors=True)
                    code, out = self.build(p["id"], "--expect-version", version)
                    self.assertEqual(code, 0, out)
                    made.append((self.built().name, sha(self.built())))
                self.assertEqual(made[0], made[1])

    def test_a_release_needs_its_change_log_entry(self):
        version = self.promote("operations", changelog=False)
        code, out = self.build("operations", "--expect-version", version)
        self.assertEqual(code, 1, out)
        self.assertIn(f"CHANGELOG.md does not name {version}", out)
        self.assertFalse(list(self.out.glob("*")))

    def test_a_release_cannot_still_call_itself_a_candidate(self):
        version = self.promote("finance", wording=False)
        code, out = self.build("finance", "--expect-version", version)
        self.assertEqual(code, 1, out)
        for name in ("START_HERE.md", "NOTICE.md"):
            self.assertIn(f"{name} still says it is a candidate", out)
        self.assertFalse(list(self.out.glob("*")))


class TagBuild(Copy):
    """What an adopter reads must be true at the tag: no release state that is out of date, and no link to a missing file.

    Each case is a real commit in a real checkout, because a file on disk proves nothing about the tagged commit."""

    ENV = {"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}
    SITE = "https://github.com/krystianzajac/business-os"

    def setUp(self):
        super().setUp()
        mock.patch.stopall()
        patcher = mock.patch.dict(os.environ, self.ENV)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.version = self.promote("operations")
        self.base = self.root / "playbooks" / "operations"
        self.git("init", "-q")
        self.commit()
        self.git("tag", "old-v1.0.0")

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True, text=True).stdout.strip()

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", "c")

    def tagged(self, name="NOTICE.md", add="", *extra, then=()):
        """Add text to one package file, pin it as a release pull request would, commit, tag, run one more git command if
        asked, and build as the tag workflow does."""
        f = self.base / name
        keep = f.read_text(encoding="utf-8")
        f.write_text(f"{keep}\n{add}\n", encoding="utf-8")
        self.repin()
        self.commit()
        self.git("tag", "-f", f"operations-v{self.version}")
        if then:
            self.git(*then)
        shutil.rmtree(self.out, ignore_errors=True)
        result = run(package_release.main, ["operations", "--root", str(self.root), "--out", str(self.out), "--commit", self.git("rev-parse", "HEAD"),
                                            *(extra or ("--expect-version", self.version))])
        f.write_text(keep, encoding="utf-8")
        return result

    def repin(self):
        entry = next(p for p in DEPARTMENTS if p["id"] == "operations")
        pin, _ = write_manifest(self.base, entry["manifest"])
        for name in ("packages.json", "releases.json"):
            self.edit_json(name, lambda d: next(p for p in d["packages"] if p["id"] == "operations").update(manifest_sha256=pin))

    def refused(self, text, *, name="NOTICE.md", add):
        code, out = self.tagged(name, add)
        self.assertEqual(code, 1, f"{add!r} was accepted: {out}")
        self.assertIn(f"{name}: ", out)
        self.assertIn(text, out)
        self.assertFalse(list(self.out.glob("*")))

    def test_a_clean_release_builds(self):
        code, out = self.tagged()
        self.assertEqual(code, 0, out)

    def test_wording_from_before_the_release_is_refused(self):
        for add in ("Release: tag operations-v1.0.0 (prepared, not yet published).", "Status: Release prepared", "It is not yet\npublished."):
            with self.subTest(add=add):
                self.refused("wording from before the release", add=add)
        self.refused("wording from before the release", name="UPSTREAM.md", add="This is not yet published in this repository.")

    def test_ordinary_use_of_prepared_and_the_change_log_history_pass(self):
        for name, add in (("NOTICE.md", "An action is prepared, then approved. A payment is prepared for release."), ("CHANGELOG.md", "rc.1 was not yet published.")):
            with self.subTest(name=name):
                code, out = self.tagged(name, add)
                self.assertEqual(code, 0, out)

    def test_a_link_that_does_not_resolve_at_the_commit_is_refused(self):
        for link in (f"[a]({self.SITE}/blob/main/recipes/none/RECIPE.md)", f"{self.SITE}/tree/main/none", f"[a]: {self.SITE}/raw/main/none.md",
                     "https://raw.githubusercontent.com/krystianzajac/business-os/main/none.md", f"[a]({self.SITE}/blob/no-such-ref/README.md)",
                     f"{self.SITE}/releases/tag/operations-v9.9.9", "[a](NONE.md)", "[a](../../none/README.md)", "[a](<../none.md>)", "[a](../../../README.md)",
                     f"[a]({self.SITE}/blob/main/readme.md)"):
            for name in ("NOTICE.md", "START_HERE.md"):
                with self.subTest(link=link, name=name):
                    self.refused("does not resolve", name=name, add=link)

    def test_good_links_pass(self):
        own = f"operations-v{self.version}"
        code, out = self.tagged("START_HERE.md", " ".join((
            f"[a]({self.SITE}/blob/main/README.md#top)", f"{self.SITE}/tree/main/playbooks/operations/.", f"[a]({self.SITE}/blob/{own}/README.md)",
            f"{self.SITE}/blob/old-v1.0.0/README.md,", f"{self.SITE}/releases/tag/{own}", f"{self.SITE}/releases/tag/old-v1.0.0", self.SITE + ".",
            "[a](ROUTES.md#x)", "[a](../../README.md)", "[a](#here)", "[a](https://example.com/none.md)", "[a](mailto:x)")))
        self.assertEqual(code, 0, out)

    def test_a_release_link_needs_a_tag_of_that_name(self):
        for ref in ("main", "HEAD", self.git("rev-parse", "HEAD")):
            with self.subTest(ref=ref):
                self.refused("does not resolve", add=f"{self.SITE}/releases/tag/{ref}")

    def test_the_own_release_tag_must_be_at_the_built_commit(self):
        own = f"operations-v{self.version}"
        for link in (f"{self.SITE}/releases/tag/{own}", f"{self.SITE}/blob/{own}/README.md"):
            for state, change in (("at another commit", ("tag", "-f", own, "old-v1.0.0^{commit}")), ("missing", ("tag", "-d", own))):
                with self.subTest(link=link, state=state):
                    code, out = self.tagged("NOTICE.md", link, then=change)
                    self.assertEqual(code, 1, f"{state} was accepted: {out}")
                    self.assertIn("does not resolve", out)
        code, out = self.tagged("NOTICE.md", f"{self.SITE}/releases/tag/{own}", "--dry-run", then=("tag", "-d", own))
        self.assertEqual(code, 0, out)
        self.assertNotIn("does not resolve", out, "before the release the tag does not exist yet")
        for at in ("old-v1.0.0^{commit}", "HEAD:README.md"):
            with self.subTest(dry_run_with_the_tag_name_taken_by=at):
                code, out = self.tagged("NOTICE.md", f"{self.SITE}/releases/tag/{own}", "--dry-run", then=("tag", "-f", own, at))
                self.assertEqual(code, 0, out)
                self.assertIn("NOTE a tag build would refuse this", out)

    def test_a_file_on_disk_that_is_not_in_the_commit_does_not_count(self):
        (self.root / ".git" / "info" / "exclude").write_text("LOCAL.md\n", encoding="utf-8")
        (self.root / "LOCAL.md").write_text("x\n", encoding="utf-8")
        self.refused("does not resolve", add="[a](../../LOCAL.md)")

    def test_a_dry_run_says_what_the_tag_build_would_refuse(self):
        code, out = self.tagged("NOTICE.md", "Not yet published.", "--dry-run")
        self.assertEqual(code, 0, out)
        self.assertIn("NOTE a tag build would refuse this: operations: NOTICE.md: ", out)


class OwnChecksInTheZip(Copy):
    """An adopter unpacks the ZIP and runs the package's own checks there, beside the licence files the build adds."""

    def setUp(self):
        super().setUp()
        self.assertIsNotNone(shutil.which("node"), "Node.js runs the departments' own checks; its absence is a failure, not a skip")

    CHECKS = {"reference_checks.js": [[]], "reference_checks.mjs": [[], ["--package"]], "policy_model.js": [[]],
              "policy-model.js": [[]], "check-package.js": [[]], "policy_model.py": [[], ["--package"]]}

    def unpack(self, pid):
        shutil.rmtree(self.out, ignore_errors=True)
        code, out = self.build(pid, "--dry-run")
        self.assertEqual(code, 0, out)
        dest = self.tmp / "unpacked" / pid
        with zipfile.ZipFile(self.built()) as zf:
            zf.extractall(dest)
        return next(dest.iterdir())

    def node(self, base, name, *args):
        """Run a package's own check as an adopter would: a .py file with this Python, the others with Node.js."""
        runner = [sys.executable, "-I", "-B"] if name.endswith(".py") else [shutil.which("node")]
        return subprocess.run([*runner, str(base / name), *args], capture_output=True, text=True, timeout=60)

    def test_own_checks_pass_in_the_unpacked_zip(self):
        for p in DEPARTMENTS:
            base, ran = self.unpack(p["id"]), 0
            for name, calls in self.CHECKS.items():
                for args in calls if (base / name).is_file() else ():
                    with self.subTest(id=p["id"], check=name, args=args):
                        r = self.node(base, name, *args)
                        self.assertEqual(r.returncode, 0, r.stderr[-600:])
                        ran += 1
            self.assertGreater(ran, 0, p["id"])

    def test_package_checks_still_refuse_any_other_extra_file(self):
        for pid, name, args in (("customer-experience", "reference_checks.mjs", ["--package"]), ("quality-management", "check-package.js", []), ("code-health", "check-package.js", []), ("product-management", "policy_model.py", ["--package"])):
            for extra in ("EXTRA.md", "AGENTS/LICENSE", "RECIPES/EXTRA.md", "RECIPES/versioning/EXTRA.md", "RECIPES/versioning/RECIPE.md"):
                with self.subTest(id=pid, extra=extra):
                    base = self.unpack(pid)
                    (base / extra).write_text("x\n", encoding="utf-8")
                    self.assertNotEqual(self.node(base, name, *args).returncode, 0)
                    shutil.rmtree(base.parent)

    def test_package_checks_refuse_a_changed_recipe_even_when_source_txt_agrees(self):
        for pid, name, args in (("customer-experience", "reference_checks.mjs", ["--package"]), ("quality-management", "check-package.js", []), ("code-health", "check-package.js", []), ("product-management", "policy_model.py", ["--package"])):
            with self.subTest(id=pid):
                base = self.unpack(pid)
                recipe = base / "RECIPES/brief-and-scope/RECIPE.md"
                old = hashlib.sha256(recipe.read_bytes()).hexdigest()
                recipe.write_text(recipe.read_text(encoding="utf-8") + "changed\n", encoding="utf-8")
                new = hashlib.sha256(recipe.read_bytes()).hexdigest()
                source = base / "SOURCE.txt"
                source.write_text(source.read_text(encoding="utf-8").replace(old, new), encoding="utf-8")
                self.assertNotEqual(self.node(base, name, *args).returncode, 0)
                shutil.rmtree(base.parent)


class Workflows(unittest.TestCase):
    RELEASE = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")

    def resolve(self, **env):
        """Run the workflow's own resolve step, with git stubbed, and return its outputs."""
        step = self.RELEASE.split("- name: Resolve package and version", 1)[1].split("run: |\n", 1)[1].split("\n      - name:", 1)[0]
        script = "git() { :; }\n" + "\n".join(l[10:] for l in step.splitlines())
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "out"
            out.touch()
            r = subprocess.run(["bash", "-e", "-c", script], cwd=ROOT, capture_output=True, text=True,
                               env={"PATH": os.environ["PATH"], "GITHUB_OUTPUT": str(out), "GITHUB_SHA": COMMIT, "REF_NAME": "", "INPUT_PACKAGE": "", **env})
            return r.returncode, dict(l.split("=", 1) for l in out.read_text().splitlines())

    def test_any_package_tag_resolves(self):
        for pid in [p["id"] for p in DEPARTMENTS] + ["coding", "gtm", "design-kit"]:
            with self.subTest(id=pid):
                code, got = self.resolve(EVENT="push", REF_NAME=f"{pid}-v1.2.3")
                self.assertEqual((code, got["package"], got["version"]), (0, pid, "1.2.3"))
                code, got = self.resolve(EVENT="workflow_dispatch", INPUT_PACKAGE=pid)
                self.assertEqual((code, got["package"], got["version"]), (0, pid, ""))
        self.assertEqual(self.resolve(EVENT="push", REF_NAME="coding-v6.11")[1]["version"], "6.11")

    def test_a_malformed_candidate_tag_or_odd_input_is_refused(self):
        for env in (dict(EVENT="push", REF_NAME="finance-v1.0.0-rc"), dict(EVENT="push", REF_NAME="v1.0.0"), dict(EVENT="push", REF_NAME="finance"),
                    dict(EVENT="workflow_dispatch", INPUT_PACKAGE="--root=/tmp"), dict(EVENT="workflow_dispatch", INPUT_PACKAGE="gtm\nversion=9.9.9")):
            with self.subTest(env=env):
                code, got = self.resolve(**env)
                self.assertNotEqual(code, 0)
                self.assertEqual(got, {})

    def test_no_department_is_listed_by_hand(self):
        for p in DEPARTMENTS:
            self.assertIsNone(re.search(rf"\b{re.escape(p['id'])}-v", self.RELEASE), p["id"])


if __name__ == "__main__":
    unittest.main()
