"""Negative controls for scripts/check_candidate.py and the Quality candidate's own pin check.

Each test copies what it needs into a temporary directory and makes one change; the repository is never written.
"""
from __future__ import annotations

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
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import check_candidate  # noqa: E402

CANDIDATES = [p for p in json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["packages"]
              if p.get("type") == "playbook" and (p.get("status") == "candidate" or p.get("common_contract"))]
NO_CONTRACT = "content checks only, compatibility not asserted"
NOTHING = "no-manifest-fixture"


def run(root: Path, *args: str) -> tuple[int, str]:
    out = io.StringIO()
    with redirect_stdout(out):
        rc = check_candidate.main(["--root", str(root), *args])
    return rc, out.getvalue()


class Fixture(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="candidates-"))
        registry = json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))
        # A candidate with no manifest and no checks of its own, independent of which real candidates exist.
        registry["packages"].append({"id": NOTHING, "type": "playbook", "version": "0.0-candidate", "status": "candidate",
                                     "path": f"candidates/{NOTHING}", "entry": "README.md", "requires": []})
        (self.tmp / "packages.json").write_text(json.dumps(registry), encoding="utf-8")
        for p in CANDIDATES:
            shutil.copytree(ROOT / p["path"], self.tmp / p["path"])
        (self.tmp / "candidates" / NOTHING).mkdir(parents=True)
        (self.tmp / "candidates" / NOTHING / "README.md").write_text("# Fixture candidate\n", encoding="utf-8")
        self.contract = self.tmp / "contract.md"

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def assertFails(self, needle: str, *args: str):
        rc, out = run(self.tmp, *args)
        self.assertEqual(rc, 1, out)
        self.assertIn(needle, out)


class Registry(unittest.TestCase):
    def test_every_candidate_with_a_manifest_pins_an_unavailable_contract(self):
        with_manifest = [p for p in CANDIDATES if "manifest" in p]
        # The nine department playbooks. Code health and product management pin the released contract, as test_reconciled_pins.py checks.
        self.assertEqual(len([p for p in with_manifest if p["status"] != "candidate"]), 9)
        for p in with_manifest:
            c = p["common_contract"]
            self.assertRegex(c["sha256"], r"^[0-9a-f]{64}$")
            self.assertIs(c["required"], True)
            self.assertIs(c["available_to_installers"], False)

    def test_an_empty_registry_is_a_pass_that_says_so_unless_a_contract_was_asked_for(self):
        tmp = Path(tempfile.mkdtemp(prefix="none-"))
        self.addCleanup(shutil.rmtree, tmp)
        (tmp / "packages.json").write_text('{"packages": []}', encoding="utf-8")
        rc, out = run(tmp, "--all")
        self.assertEqual(rc, 0, out)
        self.assertIn("nothing to check", out)
        rc, out = run(tmp, "--contract", str(ROOT / "core/v0.2-candidate/COMMON_ARCHITECTURE.md"), "--all")
        self.assertEqual(rc, 1, out)
        self.assertIn("no playbook to check", out)

    def registry_with(self, text):
        tmp = Path(tempfile.mkdtemp(prefix="shape-"))
        self.addCleanup(shutil.rmtree, tmp)
        (tmp / "packages.json").write_text(text, encoding="utf-8")
        return tmp

    def test_a_valid_empty_list_is_the_only_empty_registry_that_is_nothing_due(self):
        rc, out = run(self.registry_with('{"packages": []}'), "--all")
        self.assertEqual(rc, 0, out)

    def test_an_empty_object_instead_of_the_list_fails(self):
        rc, out = run(self.registry_with('{"packages": {}}'), "--all")
        self.assertEqual(rc, 1, out)
        self.assertIn("needs a list called packages", out)
        self.assertNotIn("nothing to check", out)

    def test_a_null_list_fails(self):
        rc, out = run(self.registry_with('{"packages": null}'), "--all")
        self.assertEqual(rc, 1, out)
        self.assertIn("needs a list called packages", out)

    def test_a_text_instead_of_the_list_fails(self):
        rc, out = run(self.registry_with('{"packages": "none"}'), "--all")
        self.assertEqual(rc, 1, out)
        self.assertIn("needs a list called packages", out)

    def test_a_missing_field_fails(self):
        rc, out = run(self.registry_with("{}"), "--all")
        self.assertEqual(rc, 1, out)
        self.assertIn("needs a list called packages", out)

    def test_an_entry_without_the_fields_that_decide_whether_it_is_due_is_an_error_naming_its_position(self):
        good = {"id": "x", "type": "recipe", "status": "released"}
        cases = (('{"packages": [{}]}', 1, "id, type, status"),
                 (json.dumps({"packages": [good, {k: v for k, v in good.items() if k != "type"}]}), 2, "entry 2 needs a non-empty text for: type"),
                 (json.dumps({"packages": [{**good, "status": ""}]}), 1, "status"),
                 (json.dumps({"packages": [{**good, "id": "  "}]}), 1, "id"),
                 (json.dumps({"packages": [{**good, "type": 7}]}), 1, "type"))
        for text, position, needle in cases:
            with self.subTest(text=text):
                rc, out = run(self.registry_with(text), "--all")
                self.assertEqual(rc, 1, out)
                self.assertIn(f"entry {position}", out)
                self.assertIn(needle, out)
                self.assertNotIn("nothing to check", out)

    def test_a_complete_entry_that_is_not_a_candidate_is_nothing_due(self):
        rc, out = run(self.registry_with(json.dumps({"packages": [{"id": "x", "type": "recipe", "status": "released"}]})), "--all")
        self.assertEqual(rc, 0, out)
        self.assertIn("nothing to check", out)

    def test_a_registry_that_is_not_an_object_and_a_list_of_non_objects_fail(self):
        for text in ("[]", '{"packages": ["coding"]}'):
            rc, out = run(self.registry_with(text), "--all")
            self.assertEqual(rc, 1, (text, out))

    def test_a_registry_that_lists_candidates_none_of_which_could_be_checked_fails(self):
        tmp = Path(tempfile.mkdtemp(prefix="unchecked-"))
        self.addCleanup(shutil.rmtree, tmp)
        (tmp / "candidates" / NOTHING).mkdir(parents=True)
        (tmp / "candidates" / NOTHING / "README.md").write_text("# Fixture candidate\n", encoding="utf-8")
        entry = {"id": NOTHING, "type": "playbook", "version": "0.0-candidate", "status": "candidate", "path": f"candidates/{NOTHING}",
                 "entry": "README.md", "requires": []}
        (tmp / "packages.json").write_text(json.dumps({"packages": [entry]}), encoding="utf-8")
        rc, out = run(tmp, "--all")
        self.assertEqual(rc, 1, out)
        self.assertIn(f"NOTHING TO VERIFY {NOTHING}", out)
        self.assertIn("none had a manifest to check", out)
        self.assertEqual(run(tmp, NOTHING)[0], 0)     # a package asked for by name is still only named

    def test_the_ci_contract_step_covers_all_nine_and_fails_when_it_finds_none(self):
        # Runs the step's own commands from the workflow, as GitHub does (bash -e).
        text = (ROOT / ".github/workflows/validate.yml").read_text(encoding="utf-8")
        step = re.search(r"published v0\.2 contract \(strict\)\n        run: \|\n((?:          .*\n)+)", text).group(1)
        script = "".join(l[10:] for l in step.splitlines(True))
        tmp = Path(tempfile.mkdtemp(prefix="ci-"))
        self.addCleanup(shutil.rmtree, tmp)
        shutil.copytree(ROOT / "scripts", tmp / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
        for name in ("core", "playbooks", "candidates"):
            os.symlink(ROOT / name, tmp / name)
        shutil.copy2(ROOT / "packages.json", tmp / "packages.json")
        go = lambda: subprocess.run(["bash", "-e", "-c", script], cwd=tmp, capture_output=True, text=True)
        r = go()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(r.stdout.count("DIGEST OK "), 9 + 1 + len([p for p in CANDIDATES if p["status"] == "candidate" and "manifest" in p]), r.stdout)
        (tmp / "packages.json").write_text('{"packages": []}', encoding="utf-8")
        self.assertNotEqual(go().returncode, 0)

    def test_a_playbook_that_pins_a_contract_stays_covered_after_release(self):
        for p in (p for p in CANDIDATES if p["status"] != "candidate"):
            rc, out = run(ROOT, "--contract", str(ROOT / "core/v0.2-candidate/COMMON_ARCHITECTURE.md"), p["id"])
            self.assertEqual(rc, 0, out)
            self.assertIn(f"DIGEST OK {p['id']}", out)

    def test_no_candidate_is_in_releases_json(self):
        released = {p["id"] for p in json.loads((ROOT / "releases.json").read_text(encoding="utf-8"))["packages"]}
        self.assertFalse(released & {p["id"] for p in CANDIDATES if p["status"] == "candidate"})


class ContentAndContract(Fixture):
    def test_repository_candidates_pass_content_checks_and_assert_no_compatibility(self):
        rc, out = run(self.tmp, "--all")
        self.assertEqual(rc, 0, out)
        self.assertIn(NO_CONTRACT, out)
        self.assertNotIn("PASS", out)

    def test_a_missing_contract_file_is_refused(self):
        for p in (p for p in CANDIDATES if "manifest" in p):
            self.assertFails("is missing", "--contract", str(self.tmp / "no-such-contract.md"), p["id"])

    def test_a_mismatched_contract_file_is_refused(self):
        self.contract.write_text("# Not the pinned contract\n", encoding="utf-8")
        for p in (p for p in CANDIDATES if "manifest" in p):
            self.assertFails("does not match the pinned SHA-256", "--contract", str(self.contract), p["id"])

    def test_a_contract_matching_the_pin_passes(self):
        # The real contract is not public: pin a synthetic one in the copy to prove the passing path.
        self.contract.write_text("# Synthetic contract\n", encoding="utf-8")
        digest = hashlib.sha256(self.contract.read_bytes()).hexdigest()
        reg = json.loads((self.tmp / "packages.json").read_text(encoding="utf-8"))
        pkg = next(p for p in reg["packages"] if p["id"] == "finance")
        old = pkg["common_contract"]["sha256"]
        pkg["common_contract"]["sha256"] = digest
        (self.tmp / "packages.json").write_text(json.dumps(reg), encoding="utf-8")
        base = self.tmp / pkg["path"]
        for name in ("START_HERE.md", "COMMON_PIN.md"):
            (base / name).write_text((base / name).read_text(encoding="utf-8").replace(old, digest), encoding="utf-8")
        # START_HERE.md and COMMON_PIN.md are in the manifest: re-hash them so only the pin differs.
        lines = []
        for line in (base / "MANIFEST.sha256").read_text(encoding="utf-8").splitlines():
            h, rel = line.split("  ", 1)
            if rel in ("START_HERE.md", "COMMON_PIN.md"):
                h = hashlib.sha256((base / rel).read_bytes()).hexdigest()
            lines.append(f"{h}  {rel}")
        (base / "MANIFEST.sha256").write_text("\n".join(lines) + "\n", encoding="utf-8")
        # ... and re-pin the manifest in the copy's registry, as a maintainer would.
        pkg["manifest_sha256"] = hashlib.sha256((base / "MANIFEST.sha256").read_bytes()).hexdigest()
        (self.tmp / "packages.json").write_text(json.dumps(reg), encoding="utf-8")
        rc, out = run(self.tmp, "--contract", str(self.contract), "finance")
        self.assertEqual(rc, 0, out)
        self.assertIn("contract digest matches the pinned revision", out)
        # A digest match is not a compatibility claim, and is never reported as a plain PASS.
        self.assertNotIn("compatibility asserted", out)
        self.assertNotIn("PASS", out)
        # Strict mode with a package that has nothing to verify is not success, even beside a match.
        rc, out = run(self.tmp, "--contract", str(self.contract), "finance", NOTHING)
        self.assertEqual(rc, 3, out)
        self.assertIn("RESULT NOT VERIFIED", out)

    def test_strict_mode_with_nothing_to_verify_is_not_success(self):
        self.contract.write_text("# Any contract\n", encoding="utf-8")
        rc, out = run(self.tmp, "--contract", str(self.contract), NOTHING)
        self.assertEqual(rc, 3, out)
        self.assertIn("RESULT NOT VERIFIED", out)
        # With --all, the other packages' digests do not match this file: a failure, which also is not success.
        rc, out = run(self.tmp, "--contract", str(self.contract), "--all")
        self.assertEqual(rc, 1, out)
        for r in (out,):
            self.assertNotIn("RESULT PASS", r)
            self.assertNotIn("RESULT DIGEST OK", r)

    def test_without_a_contract_a_package_with_nothing_to_verify_is_named(self):
        rc, out = run(self.tmp, NOTHING)
        self.assertEqual(rc, 0, out)
        self.assertIn(f"NOTHING TO VERIFY {NOTHING}", out)

    def test_a_registered_candidate_with_no_folder_fails(self):
        p = {"id": NOTHING, "path": f"candidates/{NOTHING}"}      # the fixture candidate: no real candidate need exist
        shutil.rmtree(self.tmp / p["path"])
        rc, out = run(self.tmp, "--all")
        self.assertEqual(rc, 1, out)
        self.assertIn(f"FAIL {p['id']}: folder {p['path']} is missing", out)
        self.assertNotIn(f"NOTHING TO VERIFY {p['id']}", out)

    def test_a_pin_stated_differently_in_the_package_is_refused(self):
        p = self.tmp / "playbooks/finance/COMMON_PIN.md"
        p.write_text(p.read_text(encoding="utf-8").replace("c3586548", "00000000"), encoding="utf-8")
        self.assertFails("COMMON_PIN.md does not state the pinned contract digest", "finance")

    def test_an_extra_unlisted_file_is_refused_in_every_manifest_format(self):
        for p in (p for p in CANDIDATES if "manifest" in p):
            extra = self.tmp / p["path"] / "AGENTS" / "EXTRA.md"
            extra.write_text("extra\n", encoding="utf-8")
            self.assertFails("unlisted file AGENTS/EXTRA.md", p["id"])
            extra.unlink()

    def test_a_missing_or_changed_file_is_refused(self):
        base = self.tmp / "playbooks/customer-experience"
        (base / "ROUTES.md").write_text("changed\n", encoding="utf-8")
        self.assertFails("ROUTES.md does not match its manifest hash", "customer-experience")
        (base / "CORE_RULES.md").unlink()
        self.assertFails("listed file CORE_RULES.md is missing", "customer-experience")

    def test_a_symlink_is_refused(self):
        base = self.tmp / "playbooks/operations"
        (base / "link.md").symlink_to(base / "CORE_RULES.md")
        self.assertFails("symlink link.md is not allowed", "operations")


class ManifestPinAndParsing(Fixture):
    """B33: the manifest itself is pinned in packages.json, a malformed manifest fails cleanly, and the
    contract digest must appear as a whole token, never inside a longer hex string."""

    def set_reg(self, pid, **fields):
        f = self.tmp / "packages.json"; reg = json.loads(f.read_text(encoding="utf-8"))
        next(p for p in reg["packages"] if p["id"] == pid).update(fields)
        f.write_text(json.dumps(reg), encoding="utf-8")

    def test_every_candidate_manifest_is_pinned(self):
        for p in (p for p in CANDIDATES if "manifest" in p):
            self.assertRegex(p.get("manifest_sha256", ""), r"^[0-9a-f]{64}$", p["id"])
            self.assertEqual(hashlib.sha256((ROOT / p["path"] / p["manifest"]).read_bytes()).hexdigest(), p["manifest_sha256"], p["id"])

    def test_a_consistently_rewritten_manifest_is_refused_by_its_pin(self):
        # Change a file and re-hash its manifest line: the content check alone would pass.
        base = self.tmp / "playbooks/finance"; f = base / "CHANGELOG.md"
        f.write_text(f.read_text(encoding="utf-8") + "\nTampered.\n", encoding="utf-8")
        m = base / "MANIFEST.sha256"
        m.write_text("".join(f"{hashlib.sha256(f.read_bytes()).hexdigest() if l.endswith('  CHANGELOG.md') else l.split('  ')[0]}  {l.split('  ', 1)[1]}\n" for l in m.read_text(encoding="utf-8").splitlines()), encoding="utf-8")
        self.assertFails("MANIFEST.sha256 does not match its pinned SHA-256", "finance")

    def test_a_missing_manifest_pin_is_refused(self):
        self.set_reg("finance", manifest_sha256=None)
        self.assertFails("packages.json records no pinned manifest digest", "finance")

    def test_a_malformed_manifest_fails_cleanly(self):
        m = self.tmp / "playbooks/customer-experience/MANIFEST.sha256"
        for body in ("[]", "null", "\"x\"", "{not json", "\xff"):
            m.write_bytes(body.encode("latin-1"))
            self.set_reg("customer-experience", manifest_sha256=hashlib.sha256(m.read_bytes()).hexdigest())
            rc, out = run(self.tmp, "customer-experience")
            self.assertEqual(rc, 1, (body, out))
            self.assertRegex(out, "FAIL customer-experience: (manifest line|MANIFEST.sha256)")
            self.assertNotIn("Traceback", out)

    def test_the_digest_inside_a_longer_hex_string_is_not_a_statement(self):
        pinned = next(p for p in CANDIDATES if p["id"] == "finance")["common_contract"]["sha256"]
        for name in ("COMMON_PIN.md", "START_HERE.md"):
            with self.subTest(name=name):
                self.tearDown(); self.setUp()
                f = self.tmp / "playbooks/finance" / name
                f.write_text(f.read_text(encoding="utf-8").replace(pinned, "ab" + pinned + "cd"), encoding="utf-8")
                self.assertFails(f"{name} does not state the pinned contract digest", "finance")


class QualityPackageCheck(unittest.TestCase):
    """The Quality candidate's own check-package.js has the same strict mode. Needs Node.js; never skipped."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="quality-"))
        self.pkg = self.tmp / "quality-management"
        shutil.copytree(ROOT / "playbooks/quality-management", self.pkg)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def node(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(["node", str(self.pkg / "check-package.js"), *args], capture_output=True, text=True, timeout=60)

    def test_without_a_contract_it_asserts_no_compatibility(self):
        r = self.node()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(NO_CONTRACT, r.stdout)
        self.assertNotIn("PASS", r.stdout)

    def test_a_missing_contract_file_is_refused(self):
        r = self.node("--contract", str(self.tmp / "no-such-contract.md"))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("contract file missing", r.stderr)

    def test_a_mismatched_contract_file_is_refused(self):
        c = self.tmp / "contract.md"
        c.write_text("# Not the pinned contract\n", encoding="utf-8")
        r = self.node("--contract", str(c))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("does not match the SHA-256 pinned", r.stderr)

    def test_a_matching_contract_reports_only_the_digest_match(self):
        # The real contract is not public: pin a synthetic one in the copy, and re-hash COMMON_PIN.md in the manifest.
        c = self.tmp / "contract.md"
        c.write_text("# Synthetic contract\n", encoding="utf-8")
        digest = hashlib.sha256(c.read_bytes()).hexdigest()
        pin = self.pkg / "COMMON_PIN.md"
        text = pin.read_text(encoding="utf-8")
        old = text.split("SHA-256: ")[1][:64]
        pin.write_text(text.replace(old, digest), encoding="utf-8")
        sums = self.pkg / "SHA256SUMS.txt"
        sums.write_text("".join(
            (f"{hashlib.sha256(pin.read_bytes()).hexdigest()}  COMMON_PIN.md\n" if line.endswith("  COMMON_PIN.md") else line + "\n")
            for line in sums.read_text(encoding="utf-8").splitlines()), encoding="utf-8")
        r = self.node("--contract", str(c))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("contract digest matches the pinned revision", r.stdout)
        self.assertNotIn("compatibility asserted", r.stdout)
        self.assertNotIn("PASS", r.stdout)

    def test_an_extra_unlisted_file_is_refused(self):
        (self.pkg / "EXTRA.md").write_text("extra\n", encoding="utf-8")
        r = self.node()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("unexpected EXTRA.md", r.stderr)


if __name__ == "__main__":
    unittest.main()
