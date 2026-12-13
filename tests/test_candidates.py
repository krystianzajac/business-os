"""Negative controls for scripts/check_candidate.py and the Quality candidate's own pin check.

Each test copies what it needs into a temporary directory and makes one change; the repository is never written.
"""
from __future__ import annotations

import hashlib
import io
import json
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
              if p.get("status") == "candidate" and p.get("type") == "playbook"]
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
        shutil.copytree(ROOT / "core", self.tmp / "core")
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
        self.assertEqual(len(with_manifest), 9)
        for p in with_manifest:
            c = p["common_contract"]
            self.assertRegex(c["sha256"], r"^[0-9a-f]{64}$")
            self.assertIs(c["required"], True)
            self.assertIs(c["available_to_installers"], False)

    def test_no_candidate_is_in_releases_json(self):
        released = {p["id"] for p in json.loads((ROOT / "releases.json").read_text(encoding="utf-8"))["packages"]}
        self.assertFalse(released & {p["id"] for p in CANDIDATES})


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
        p = next(p for p in CANDIDATES if "manifest" not in p)
        shutil.rmtree(self.tmp / p["path"])
        rc, out = run(self.tmp, "--all")
        self.assertEqual(rc, 1, out)
        self.assertIn(f"FAIL {p['id']}: folder {p['path']} is missing", out)
        self.assertNotIn(f"NOTHING TO VERIFY {p['id']}", out)

    def test_a_pin_stated_differently_in_the_package_is_refused(self):
        p = self.tmp / "candidates/finance/COMMON_PIN.md"
        p.write_text(p.read_text(encoding="utf-8").replace("c3586548", "00000000"), encoding="utf-8")
        self.assertFails("COMMON_PIN.md does not state the pinned contract digest", "finance")

    def test_an_extra_unlisted_file_is_refused_in_every_manifest_format(self):
        for p in (p for p in CANDIDATES if "manifest" in p):
            extra = self.tmp / p["path"] / "templates" / "EXTRA.md"
            extra.write_text("extra\n", encoding="utf-8")
            self.assertFails("unlisted file templates/EXTRA.md", p["id"])
            extra.unlink()

    def test_a_missing_or_changed_file_is_refused(self):
        base = self.tmp / "candidates/customer-experience"
        (base / "ROUTES.md").write_text("changed\n", encoding="utf-8")
        self.assertFails("ROUTES.md does not match its manifest hash", "customer-experience")
        (base / "CORE_RULES.md").unlink()
        self.assertFails("listed file CORE_RULES.md is missing", "customer-experience")

    def test_a_symlink_is_refused(self):
        base = self.tmp / "candidates/operations"
        (base / "link.md").symlink_to(base / "CORE_RULES.md")
        self.assertFails("symlink link.md is not allowed", "operations")


class QualityPackageCheck(unittest.TestCase):
    """The Quality candidate's own check-package.js has the same strict mode. Needs Node.js; never skipped."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="quality-"))
        self.pkg = self.tmp / "quality-management"
        shutil.copytree(ROOT / "candidates/quality-management", self.pkg)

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


class CoreModules(Fixture):
    def test_a_changed_or_missing_core_module_fails(self):
        f = self.tmp / "core/WEEKLY_RETRO.md"
        f.write_bytes(f.read_bytes() + b" ")
        self.assertFails("core module core/WEEKLY_RETRO.md does not match its pinned SHA-256", "--all")
        f.unlink()
        self.assertFails("core module core/WEEKLY_RETRO.md is missing", "--all")

    def test_a_pin_the_playbook_does_not_state_fails(self):
        f = self.tmp / "packages.json"
        inv = json.loads(f.read_text(encoding="utf-8"))
        next(p for p in inv["packages"] if p["id"] == "finance")["core_modules"][0]["sha256"] = "0" * 64
        f.write_text(json.dumps(inv), encoding="utf-8")
        self.assertFails("FAIL finance: MASTER_PLAYBOOK.md does not state the pin of core module core/WEEKLY_RETRO.md", "finance")


if __name__ == "__main__":
    unittest.main()
