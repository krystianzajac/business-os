"""Negative and positive controls for scripts/validate.py and scripts/package_release.py.

Each test copies the real repository content into a temporary directory, applies
one mutation and proves the validator rejects it. The baseline test proves the
unmutated copy passes, so a rejection is caused by the mutation alone.

Run: python3 -I -m unittest discover -s tests -v   (from the repository root)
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
import types
import unittest
import zipfile
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import package_release  # noqa: E402
import validate  # noqa: E402

COPY = ["releases.json", "packages.json", "core", "design-kit", "playbooks", "recipes", "LICENSE", "LICENSING.md", "DISCLAIMER.md", "LICENSES", "blueprints"]
COMMIT = "0123456789abcdef0123456789abcdef01234567"
# The label the validator prints for a package, read from the registry: a package that is released later keeps its tests.
PINNED = {p["id"]: p for p in json.loads((ROOT / "releases.json").read_text(encoding="utf-8"))["packages"]}
LABEL = {pid: f"{pid} v{p['version']}" for pid, p in PINNED.items()}


def zip_of(pid):
    """(archive folder, ZIP name, file count, tag) of a package, as the registry pins them."""
    p = PINNED[pid]
    return p["archive_root"], re.sub(r"[ _]+", "-", p["archive_root"]) + ".zip", p["file_count"], f"{pid}-v{p['version']}"


# Written out by name on purpose: the nineteen that GTM declares, then what they link to or name, then the contract.
GTM_RECIPES = {
    "brief-and-scope", "buyer-lens-check", "ask-for-public-reviews", "ai-ready-website", "book-a-meeting", "choose-follow-up-route", "cold-email-send-watch-and-resume", "durable-memory-and-resume",
    "edit-cms-draft-safely", "kpi-dashboard-and-review", "public-review-monitoring-and-reply",
    "register-recurring-responsibility", "render-brand-graphics-from-html", "shared-enquiry-triage",
    "verify-contact-and-pipeline-history", "versioning", "stay-current", "copywriting", "weekly-retro",
    "drafter-reviewer-owner-loop", "independent-parallel-verification", "label-financial-figures", "one-list-of-decisions", "work-with-other-agents", "recipe-contract",
}
# Coding declares eight; the ZIP also holds the two that they link to, and the contract.
CODING_RECIPES = {
    "agent-teams", "brief-and-scope", "durable-memory-and-resume", "independent-parallel-verification", "onboard-agent-identity",
    "qualify-agent-for-role", "versioning", "stay-current", "weekly-retro", "agent-runtime-upgrade", "register-recurring-responsibility", "one-list-of-decisions", "work-with-other-agents", "recipe-contract",
}


def run(fn, argv):
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = fn(argv)
    return code, buf.getvalue()


class Fixture(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="pb-validate-"))
        for name in COPY:
            src = ROOT / name
            if src.is_dir():
                shutil.copytree(src, self.tmp / name, ignore=shutil.ignore_patterns("__pycache__"))
            else:
                shutil.copy2(src, self.tmp / name)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def validate(self):
        return run(validate.main, ["--root", str(self.tmp)])

    def assertRejected(self, needle):
        code, out = self.validate()
        self.assertEqual(code, 1, out)
        self.assertIn(needle, out)
        self.assertIn("RESULT FAIL", out)


class ValidateControls(Fixture):
    def test_baseline_copy_passes(self):
        code, out = self.validate()
        self.assertEqual(code, 0, out)
        self.assertIn("RESULT PASS", out)
        for pkg in (LABEL["coding"], LABEL["gtm"], "design-kit v1.0", "core v0.1.2"):
            self.assertIn(f"PASS {pkg}", out)

    def test_tampered_playbook_file_is_rejected(self):
        p = self.tmp / "playbooks/coding/CORE_RULES.md"
        p.write_bytes(p.read_bytes() + b" ")
        self.assertRejected(f"{LABEL['coding']}: CORE_RULES.md does not match its manifest hash")

    def test_missing_file_is_rejected(self):
        (self.tmp / "playbooks/gtm/CORE_RULES.md").unlink()
        self.assertRejected(f"{LABEL['gtm']}: listed file CORE_RULES.md is missing")

    def test_unlisted_file_is_rejected(self):
        (self.tmp / "playbooks/gtm/NOTES.md").write_text("extra\n")
        self.assertRejected(f"{LABEL['gtm']}: unlisted file NOTES.md")

    def test_rewritten_manifest_is_rejected_by_pin(self):
        # Tamper a file AND update its manifest line, so the manifest is internally consistent.
        base = self.tmp / "playbooks/coding"
        target = base / "START_HERE.md"
        target.write_bytes(target.read_bytes() + b"\nchanged\n")
        digest = hashlib.sha256(target.read_bytes()).hexdigest()
        man = base / "MANIFEST.sha256"
        lines = [
            f"{digest}  START_HERE.md" if line.endswith("  START_HERE.md") else line
            for line in man.read_text().splitlines()
        ]
        man.write_text("\n".join(lines) + "\n")
        self.assertRejected(f"{LABEL['coding']}: manifest MANIFEST.sha256 does not match its pinned SHA-256")

    def test_unsafe_manifest_path_is_rejected(self):
        man = self.tmp / "design-kit/MANIFEST.sha256"
        man.write_text(man.read_text() + "0" * 64 + "  ../escape.md\n")
        self.assertRejected("has an unsafe path '../escape.md'")

    def test_symlink_is_rejected(self):
        (self.tmp / "playbooks/gtm/link.md").symlink_to(self.tmp / "playbooks/gtm/CORE_RULES.md")
        self.assertRejected(f"{LABEL['gtm']}: symlink link.md is not allowed")

    def test_symlinked_directory_is_rejected(self):
        target = self.tmp.parent / (self.tmp.name + "-outside")
        target.mkdir()
        self.addCleanup(shutil.rmtree, target, True)
        (self.tmp / "playbooks/gtm/linkdir").symlink_to(target, target_is_directory=True)
        self.assertRejected(f"{LABEL['gtm']}: symlinked directory linkdir")

    def _edit_inventory(self, pkg_id, **fields):
        import json

        inv_path = self.tmp / "releases.json"
        inv = json.loads(inv_path.read_text())
        next(p for p in inv["packages"] if p["id"] == pkg_id).update(fields)
        inv_path.write_text(json.dumps(inv))

    def test_version_field_alone_disagreeing_with_archive_root_is_rejected(self):
        self._edit_inventory("coding", version="8.3.0")
        self.assertRejected(f"coding v8.3.0: archive_root '{PINNED['coding']['archive_root']}' does not end with v8.3.0")

    def test_version_bump_without_content_is_rejected(self):
        # Both inventory fields moved together, content unchanged: the pinned
        # version file still names the current version, so the bump is refused.
        self._edit_inventory("coding", version="8.3.0", archive_root="Coding Playbook v8.3.0")
        self.assertRejected("coding v8.3.0: first line of START_HERE.md does not name v8.3.0")

    def test_version_prefix_does_not_match_longer_version(self):
        # v8.0 must not be satisfied by a first line that says v8.0.0.
        self._edit_inventory("coding", version="8.0", archive_root="Coding Playbook v8.0")
        self.assertRejected("coding v8.0: first line of START_HERE.md does not name v8.0")

    def test_version_file_cannot_be_repointed_from_inventory(self):
        # CONTROL/tests/test_v68_release_notes.py is pinned and its first line
        # names v6.8; an inventory field must not be able to borrow it.
        self._edit_inventory(
            "coding",
            version="6.8",
            archive_root="Coding Playbook v6.8",
            version_file="CONTROL/tests/test_v68_release_notes.py",
        )
        self.assertRejected("coding v6.8: first line of START_HERE.md does not name v6.8")

    def test_package_without_version_file_is_rejected(self):
        # Remove README.md from the files AND the manifest, and re-pin the
        # manifest, so the only remaining fault is the missing version file.
        import hashlib

        kit = self.tmp / "design-kit"
        (kit / "README.md").unlink()
        man = kit / "MANIFEST.sha256"
        lines = [l for l in man.read_text().splitlines(keepends=True) if not l.rstrip().endswith("  README.md")]
        man.write_text("".join(lines))
        self._edit_inventory(
            "design-kit",
            manifest_sha256=hashlib.sha256(man.read_bytes()).hexdigest(),
            file_count=15,
        )
        self.assertRejected("design-kit v1.0: no manifest-listed START_HERE.md or README.md at the package root to carry the version")

    def test_core_copy_drift_is_rejected(self):
        p = self.tmp / "playbooks/gtm/COMMON/COMMON_ARCHITECTURE.md"
        p.write_bytes(p.read_bytes().replace(b"v0.1", b"v0.2", 1))
        self.assertRejected("core: bundled copy playbooks/gtm/COMMON/COMMON_ARCHITECTURE.md differs")

    def test_core_module_change_is_rejected_by_pin(self):
        p = self.tmp / "core/DURABLE_MEMORY.md"
        p.write_bytes(p.read_bytes() + b" ")
        self.assertRejected("core: module core/DURABLE_MEMORY.md does not match its pinned SHA-256")
        p.unlink()
        self.assertRejected("core: module core/DURABLE_MEMORY.md is missing")

    def _edit_core(self, change):
        f = self.tmp / "releases.json"
        inv = json.loads(f.read_text(encoding="utf-8"))
        change(inv["core"])
        f.write_text(json.dumps(inv), encoding="utf-8")

    def test_omitted_core_module_entry_is_rejected(self):
        self._edit_core(lambda c: c.pop("modules"))
        self.assertRejected("core: v0.1.2 requires module core/DURABLE_MEMORY.md, which releases.json does not pin")
        self.assertRejected("core: v0.1.2 requires module core/STOPS_AND_GATES.md, which releases.json does not pin")

    def test_unknown_core_version_or_extra_module_is_rejected(self):
        self._edit_core(lambda c: c.update(version="0.1"))
        self.assertRejected("core: module core/DURABLE_MEMORY.md is not part of v0.1")
        self._edit_core(lambda c: c.update(version="0.9"))
        self.assertRejected("core: version 0.9 has no known module list")

    def test_canonical_core_change_is_rejected_by_pin(self):
        p = self.tmp / "core/COMMON_ARCHITECTURE.md"
        p.write_bytes(p.read_bytes() + b"\n")
        self.assertRejected("core: core/COMMON_ARCHITECTURE.md does not match its pinned SHA-256")


class ScanControls(Fixture):
    def plant(self, text):
        (self.tmp / "core/PLANTED.md").write_text(text + "\n")

    def test_fake_github_token_is_rejected(self):
        self.plant("token " + "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8")
        self.assertRejected("core/PLANTED.md:1 looks like a GitHub token")

    def test_fake_private_key_is_rejected(self):
        self.plant("-----BEGIN " + "RSA PRIVATE KEY-----")
        self.assertRejected("looks like a private key block")

    def test_fake_stripe_key_is_rejected(self):
        self.plant("sk_" + "live_" + "a" * 24)
        self.assertRejected("looks like a Stripe secret or restricted key")

    def test_credential_assignment_is_rejected(self):
        self.plant('password = "' + "hunter2hunter2" + '"')
        self.assertRejected("looks like a credential assignment")

    def test_real_email_is_rejected_but_example_passes(self):
        self.plant("contact someone@" + "realcompany.co.uk")
        self.assertRejected("contains a non-example email address")
        self.plant("contact tester@example.invalid or a@example.com")
        code, out = self.validate()
        self.assertEqual(code, 0, out)

    def test_personal_home_path_is_rejected_but_placeholder_passes(self):
        self.plant("see /Use" + "rs/" + "alexsmith/notes.txt")
        self.assertRejected("contains a personal home-directory path")
        self.plant("see /Users/person/.ssh/id_rsa")
        code, out = self.validate()
        self.assertEqual(code, 0, out)

    def test_worktree_git_pointer_file_is_not_scanned(self):
        (self.tmp / ".git").write_text("gitdir: /Use" + "rs/" + "alexsmith/repo/.git/worktrees/x\n")
        code, out = self.validate()
        # The broken pointer stops the Blueprint mode check (it fails closed), but the scan never reads the pointer.
        self.assertIn("blueprints: cannot list tracked files with git", out)
        self.assertNotIn("home-directory", out)
        shutil.rmtree(self.tmp / "blueprints")
        code, out = self.validate()
        self.assertEqual(code, 0, out)

    def test_file_named_like_a_skipped_directory_is_still_scanned(self):
        for name in ("dist", "__pycache__", ".pytest_cache"):
            planted = self.tmp / "core" / name
            planted.write_text("see /Use" + "rs/" + "alexsmith/notes.txt\n")
            self.assertRejected("contains a personal home-directory path")
            planted.unlink()

    def test_routable_ipv4_is_rejected_but_documentation_range_passes(self):
        self.plant("host 10.0." + "4.17")
        self.assertRejected("contains an IPv4 address")
        self.plant("host 192.0.2.10 and 127.0.0.1")
        code, out = self.validate()
        self.assertEqual(code, 0, out)

    def test_public_probe_target_passes_but_a_neighbour_is_rejected(self):
        self.plant("probe https://1.1.1.1 must be refused")
        code, out = self.validate()
        self.assertEqual(code, 0, out)
        self.plant("host 1.1.1." + "2")
        self.assertRejected("contains an IPv4 address")

    def test_blueprints_are_scanned(self):
        planted = self.tmp / "blueprints" / "finance-on-hermes" / "PLANTED.md"
        planted.write_text("see /Use" + "rs/" + "alexsmith/notes.txt and someone@" + "realcompany.co.uk\n")
        self.assertRejected("blueprints/finance-on-hermes/PLANTED.md:1 contains a personal home-directory path")
        self.assertRejected("blueprints/finance-on-hermes/PLANTED.md:1 contains a non-example email address")

    def test_binary_file_is_rejected(self):
        (self.tmp / "core/blob.bin").write_bytes(b"\x00\x01\x02")
        self.assertRejected("core/blob.bin is binary; binary files are not allowed, and there is no exception list")
        _, out = self.validate()
        self.assertNotIn("reviewed exception", out)

    # Scan and inventory repairs.
    def test_a_build_output_name_below_the_root_is_scanned(self):
        for name in ("dist", "__pycache__", ".pytest_cache"):
            planted = self.tmp / "core" / name / "notes.md"
            planted.parent.mkdir()
            planted.write_text("see /Use" + "rs/" + "alexsmith/notes.txt\n")
            self.assertRejected(f"core/{name}/notes.md:1 contains a personal home-directory path")
            shutil.rmtree(planted.parent)
        (self.tmp / "dist").mkdir()
        (self.tmp / "dist" / "notes.md").write_text("see /Use" + "rs/" + "alexsmith/notes.txt\n")
        code, out = self.validate()
        self.assertEqual(code, 0, "control: local build output at the root is not scanned\n" + out)

    def test_prefixed_names_and_unquoted_values_are_credential_assignments(self):
        for line in ('DB_PASSWORD="' + "hunter2hunter2" + '"', "password=" + "hunter2hunter2", "client_secret: " + "Zq81mWx0Lp4t",
                     "export API_KEY=" + "a1b2c3d4e5f6"):
            self.plant(line)
            self.assertRejected("core/PLANTED.md:1 looks like a credential assignment")
        self.plant("password: str\napi_key = os.environ['X']\nsecret=$SECRET_VALUE\npassword_hint: see the vault\naccess_token=<your token>\n"
                   'DB_PASSWORD="$DB_PASSWORD"\npassword=\'${SERVICE_PASSWORD}\'\napi_key: "$OPENAI_API_KEY"')
        code, out = self.validate()
        self.assertEqual(code, 0, out)
        for line in ('password="$' + 'ecretPa55!"', 'DB_PASSWORD="${' + 'X}tail-hunter2"', "api_key='$" + "TOKEN.hunter2x'"):
            self.plant(line)
            self.assertRejected("core/PLANTED.md:1 looks like a credential assignment")

    def test_an_unmatched_brace_gets_no_variable_exemption(self):
        # Only $NAME or ${NAME} is a whole-variable reference.
        for line in ('password="' + "${SERVICE_PASSWORD" + '"', 'password="' + "$SERVICE_PASSWORD}" + '"'):
            self.plant(line)
            self.assertRejected("core/PLANTED.md:1 looks like a credential assignment")

    def test_short_home_names_and_an_address_ending_a_sentence_are_found(self):
        for path in ("/Use" + "rs/" + "kz/notes.txt", "/home/" + "alexsmith and more", "C:\\Users\\" + "alexsmith."):
            self.plant("see " + path)
            self.assertRejected("contains a personal home-directory path")
        self.plant("the host is 10.0." + "4.17.")
        self.assertRejected("contains an IPv4 address")
        self.plant("version 1.2.3.4.5 and 2026.12.09")
        code, out = self.validate()
        self.assertEqual(code, 0, out)
        self.assertNotIn("routable", validate.__doc__)

    def test_a_malformed_inventory_exits_2_and_a_bad_package_fails_alone(self):
        inv = json.loads((self.tmp / "releases.json").read_text())
        for bad in ([], {"packages": inv["packages"]}, {**inv, "packages": [{"id": "x"}]}, {**inv, "packages": "x"},
                    {**inv, "packages": []}, {**inv, "packages": {}}, {**inv, "packages": ["x"]},
                    {**inv, "packages": [{**inv["packages"][0], "file_count": True}]}, {**inv, "core": {**inv["core"], "path": 1}},
                    {**inv, "core": {**inv["core"], "copies": None}}, {**inv, "packages": [{**inv["packages"][0], "file_count": "7"}]}):
            (self.tmp / "releases.json").write_text(json.dumps(bad))
            code, out = self.validate()
            self.assertEqual(code, 2, out)
            self.assertIn("ERROR: releases.json", out)
        (self.tmp / "releases.json").write_text(json.dumps(inv))
        pkg = inv["packages"][0]
        (self.tmp / pkg["path"] / pkg["manifest"]).write_bytes(b"\xff\xfe not utf-8\n")
        code, out = self.validate()
        self.assertEqual(code, 1, out)
        self.assertIn(f"{pkg['id']} v{pkg['version']}: cannot be checked", out)
        self.assertIn(f"PASS {inv['packages'][1]['id']} v", out)


class RecipeControls(unittest.TestCase):
    GOOD = {"Classification": "external, repeat", "Classified by": "agent:author", "Checked by": "agent:other, for v0.3.0-rc.1, 2026-11-30", "Record": "https://example.com/review", "Status": "checked"}

    def text(self, first=True, **change):
        rows = {**self.GOOD, **{k.replace("_", " "): v for k, v in change.items()}}
        return "# R\n\n| Field | Value |\n|---|---|\n| ID, revision, status | `r`, v0.3.0-rc.1, candidate |\n" + "".join(f"| {k} | {v} |\n" for k, v in rows.items() if v is not None) + "| Owner, approver | a; b |\n| Capabilities | `x.y` |\n| Policy pins | core |\n" + (f"\n{validate.FIRST_STEP}\n" if first else "") + "\n## Outcome\n\nx\n"

    def test_checked_and_draft_only_both_have_an_honest_form(self):
        self.assertEqual(validate.check_recipe(self.text()), [])
        self.assertEqual(validate.check_recipe(self.text(Classification="none", Checked_by="human:owner, for v0.3.0-rc.1, 2026-11-30")), [])
        self.assertEqual(validate.check_recipe(self.text(Classification="`money`", Checked_by="human:owner, for v0.3.0-rc.1, 2026-11-30")), [])
        self.assertEqual(validate.check_recipe(self.text(**{k.replace(" ", "_"): "missing" for k in self.GOOD if k != "Status"}, Status="draft-only")), [])

    def test_each_gap_forces_draft_only(self):
        for change in ({"Classification": "missing"}, {"Classification": "disputed (agent:x, why, 2026-11-30)"}, {"Classification": "external, disputed"}, {"Classification": "harmless"}, {"Classification": "none, external"}, {"Classified_by": "missing"}, {"Classified_by": "me"}, {"Checked_by": "missing"}, {"Checked_by": "agent:other"}, {"Checked_by": "agent:author, for v0.3.0-rc.1, 2026-11-30"}, {"Checked_by": "agent:other, for v0.2, 2026-11-30"}, {"Checked_by": "agent:other, for v0.3.0-rc.1, soon"}, {"Checked_by": "agent:other, for v0.3.0-rc.1, 2099-01-01"}, {"Checked_by": "agent:other, for v0.3.0-rc.1, 2026-99-99"}, {"Record": "missing"}, {"Record": "see the thread"}, {"Record": "https://"}):
            errs = validate.check_recipe(self.text(**change)); self.assertTrue(any("must be draft-only" in e for e in errs), change)
            self.assertEqual(validate.check_recipe(self.text(**{**change, "Status": "draft-only"})), [], change)
        for c in validate.PERSON_CHECKS:
            self.assertTrue(any("person" in e for e in validate.check_recipe(self.text(Classification=f"{c}, repeat"))), c)

    def test_rows_status_and_first_step_are_required_even_for_a_draft(self):
        for s in ("checked", "draft-only"):
            for row in self.GOOD:
                for v in (None, ""):
                    if not (row == "Status" and v is None and s == "x"):
                        self.assertNotEqual(validate.check_recipe(self.text(**{"Status": s, row.replace(" ", "_"): v})), [], (row, v))
            self.assertNotEqual(validate.check_recipe(self.text(first=False, Status=s)), [])
            t = self.text(Status=s); self.assertNotEqual(validate.check_recipe(t.replace("\n\n**First", "\n| Status | checked |\n\n**First")), [])
            self.assertNotEqual(validate.check_recipe(t.replace(validate.FIRST_STEP, "") + validate.FIRST_STEP), [], "below the header it does not count")
        for s in ("live", "candidate", "Draft-only", "missing", "draft-only, checked"):
            self.assertNotEqual(validate.check_recipe(self.text(Status=s)), [], s)

    # ----- dates and header form
    NOW = "2030-06-15T12:00:00+00:00"     # one fixed instant for the dates and for the checker, so a change of date mid-run cannot matter

    def setUp(self):
        import datetime
        fixed = datetime.datetime.fromisoformat(self.NOW)

        class Clock(datetime.datetime):
            @classmethod
            def now(cls, tz=None):
                return fixed.astimezone().replace(tzinfo=None) if tz is None else fixed.astimezone(tz)      # like the real one: local time, no zone, when none is given
        shim = types.SimpleNamespace(date=datetime.date, timedelta=datetime.timedelta, timezone=datetime.timezone, datetime=Clock)
        patch = mock.patch.object(validate, "datetime", shim)
        patch.start()
        self.addCleanup(patch.stop)

    def day(self, n):
        import datetime
        return (datetime.datetime.fromisoformat(self.NOW).date() + datetime.timedelta(days=n)).isoformat()

    def test_check_date_is_no_later_than_today_utc(self):
        for n in (-400, -1, 0):
            self.assertEqual(validate.check_recipe(self.text(Checked_by=f"agent:other, for v0.3.0-rc.1, {self.day(n)}")), [], n)
        for n in (1, 2, 400):
            self.assertTrue(any("date" in e for e in validate.check_recipe(self.text(Checked_by=f"agent:other, for v0.3.0-rc.1, {self.day(n)}"))), n)

    def test_check_date_uses_utc_and_not_local_time(self):
        import os, time
        keep = os.environ.get("TZ")
        try:
            for zone in ("Etc/GMT+12", "Etc/GMT-14", "UTC"):
                os.environ["TZ"] = zone; time.tzset()
                self.assertEqual(validate.check_recipe(self.text(Checked_by=f"agent:other, for v0.3.0-rc.1, {self.day(0)}")), [], zone)
                self.assertNotEqual(validate.check_recipe(self.text(Checked_by=f"agent:other, for v0.3.0-rc.1, {self.day(1)}")), [], zone)
        finally:
            os.environ.pop("TZ", None) if keep is None else os.environ.__setitem__("TZ", keep); time.tzset()

    def test_exactly_one_well_formed_revision_row(self):
        row = "| ID, revision, status | `r`, v0.3.0-rc.1, candidate |\n"
        for status in ("checked", "draft-only"):
            t = self.text(Status=status)
            for new in (row + row, row + row.replace("v0.3", "v0.2"), row + row.replace("ID, revision", "id,  revision"), "", row.replace("v0.3", "v3"), row.replace("v0.3", "0.3"), row.replace("v0.3", "v0.3, v0.4"), row.replace("`r`", ""), row.replace(", candidate", ""), row.replace("candidate", "released"), row.replace("v0.3.0-rc.1", "v0.3"), row.replace("-rc.1", "")):
                self.assertNotEqual(validate.check_recipe(t.replace(row, new)), [], (status, new))
            self.assertEqual(validate.check_recipe(t.replace("candidate |", "candidate (draft, not approved); more |")), [])

    def test_exactly_one_status_row_however_it_is_spelled(self):
        for extra in ("| Status | checked |", "| status | checked |", "| STATUS | checked |", "|  Status | checked |", "| Status  | checked |", "|Status|checked|", " | Status | checked |", "| Checked  by | human:x |", "| record | x |"):
            self.assertNotEqual(validate.check_recipe(self.text(Status="draft-only").replace("\n\n**First", f"\n{extra}\n\n**First")), [], extra)

    def test_header_in_a_comment_or_fence(self):
        for a, b in (("<!--", "-->"), ("```", "```"), ("~~~", "~~~")):
            t = self.text(Status="draft-only"); h, rest = t.split("\n\n## ", 1)
            self.assertNotEqual(validate.check_recipe(f"{a}\n{h}\n{b}\n\n## {rest}"), [], a)

    # Variants that GitHub renders as a second Status or revision row, or that a reader takes for one.
    # Each must be refused wherever in the header it stands.
    NAMES = ("Status", "status", "**Status**", "`Status`", "Status:", "[Status](x)", "[Status](https://example.com)", "<b>Status</b>", "<span>Status</span>", "<kbd>Status</kbd>", "<a href='x'>Status</a>", "Status<br>", "<br>Status", "Sta<wbr>tus", "Status&nbsp;", "&nbsp;Status", "&emsp;Status", "&#83;tatus", "Stat&#x75;s", "St&shy;atus", ":warning: Status", "~~Status~~", "Status\u00a0", "\u200bStatus", "Current status", "Mode")
    ROW_FORMS = ("| {} | {} |", "| {} | {}", "{} | {} |", "{} | {}", "{}|{}", "|{}|{}", "   | {} | {}", "   {} | {}", "\t{} | {}", "| {} | {} | extra |", "{} | {} | extra", "||{} | {}", "> | {} | {} |", "- {} | {}")
    REVISIONS = ("ID, revision, status", "id,revision,status", "ID, revision, status&nbsp;", "[ID, revision, status](x)", "<b>ID, revision, status</b>", "I&#68;, revision, status")
    LINES = ("Capabilities | x | Status | checked", "| Capabilities | x | Status | checked |", "| Field | Status |", "| a | b | Status |", "Status", "note | Status | checked", "**Status:** checked", "Status: checked", "### Status", "# Status", "Status\n------", "<dl><dt>Status</dt><dd>checked</dd></dl>", "<p>Status: checked</p>", "<div>Status: checked</div>", "| Mode | draft-only<br>Status: checked |", "<table><tr><td>Status</td><td>checked</td></tr></table>", "<!-- note -->", "```", "Vendor neutral.", "- Status | checked", "> | Status | checked |", "\\| Status | checked |", "| Policy pins | again |", "| Unknown | row |", " ", "|---|---|")

    def test_only_the_plain_header_is_accepted(self):
        step = validate.FIRST_STEP
        for status in ("draft-only", "checked"):
            good = self.text(Status=status); self.assertEqual(validate.check_recipe(good), [])
            lines = good.split("\n## ")[0].split("\n")
            extras = [f.format(n, "checked") for n in self.NAMES for f in self.ROW_FORMS] + [f.format(n, "`r`, v0.2.0-rc.1, candidate") for n in self.REVISIONS for f in self.ROW_FORMS] + list(self.LINES)
            for at in (1, 3, 5, len(lines) - 5, len(lines) - 3, len(lines) - 1):  # after the title, in the table, at its end, around the first step
                for extra in extras:
                    t = "\n".join(lines[:at] + [extra] + lines[at:]) + "\n## " + good.split("\n## ", 1)[1]
                    self.assertNotEqual(validate.check_recipe(t), [], (status, at, extra))
            for old, new in ((f"| Status | {status} |\n", ""), ("| Policy pins | core |\n", ""), (f"{step}\n", ""), (step, step.replace("stop", "pause")), (step, step.strip("*")), ("| Field | Value |", "| Field | Status |"), ("|---|---|", "|:--|--:|"), ("# R\n", ""), (f"\n\n{step}", f"\n{step}"), ("| Record |", "| record |"), ("| Record |", "|Record |"), ("\n", "\r\n"), ("| core |", "| core | x |"), ("| core |", "|  |"), ("| core |", "| a<br>Status: checked |"), ("| core |", "| a &nbsp; b |")):
                self.assertNotEqual(validate.check_recipe(good.replace(old, new)), [], (status, old, new))
            swapped = good.replace("| Owner, approver | a; b |\n| Capabilities | `x.y` |\n", "| Capabilities | `x.y` |\n| Owner, approver | a; b |\n"); self.assertNotEqual(validate.check_recipe(swapped), [])

    def test_no_status_cell_in_a_table_elsewhere(self):
        for status in ("draft-only", "checked"):
            for name in ("Status", "status", "**Status**", "`Status`", "Status:", "ID, revision, status"):
                for form in ("| {} | x |", "{} | x", "| x | {} |", "x | {}", "| a | {} | b |"):
                    self.assertNotEqual(validate.check_recipe(self.text(Status=status) + "\n" + form.format(name) + "\n"), [], form.format(name))
            for fine in ("The status is read from the platform.", "Read it | then go on.", "Status is a word here.", "| a | b |"):
                self.assertEqual(validate.check_recipe(self.text(Status=status) + f"\n{fine}\n"), [], fine)

    def test_no_first_cell_of_a_body_table_shows_status_or_revision(self):
        cells = ("[Status](#acceptance-evidence)", "[Status][1]", "[Status]", "![Status](x.png)", "Work status", "Status of the check", "**Sta**tus", "<b>Status</b>", "<a href='x'>Status</a>", "Sta<wbr>tus", "Stat&#x75;s", "&#83;tatus", "St&shy;atus", "&nbsp;Status", ":warning: Status", "S-t-a-t-u-s", "\u200bStatus", "Revision", "[Revision](x)", "ID, revision, status", "<kbd>Revision</kbd>", "Statuses")
        for status in ("draft-only", "checked"):
            good = self.text(Status=status)
            for c in cells:
                for form in self.ROW_FORMS[:-2] + ("> | {} | {} |", "- {} | {}", "1. {} | {}"):
                    self.assertNotEqual(validate.check_recipe(good + "\n" + form.format(c, "checked") + "\n"), [], form.format(c, "checked"))
            for fine in ("| State | x |", "Status and revision in prose.", "[Status](x) in prose.", "a | b"):
                self.assertEqual(validate.check_recipe(good + f"\n{fine}\n"), [], fine)

    def test_honest_text_with_a_pipe_and_one_of_the_words_is_refused_with_advice(self):
        """Declared: the rule reads lines, not Markdown, and errs towards refusing."""
        for status in ("draft-only", "checked"):
            for t in ("Compare the revision with `git show HEAD | head` first.", "git status | head", "Run `git status | head` first.", "- ```\n  x\n  ```\n\n| Status | checked |\n|---|---|", "```\n| Status | x |\n```"):
                errs = validate.check_recipe(self.text(Status=status) + f"\n{t}\n")
                self.assertTrue(any("use another word, or put the command in a separate file or on a line without a pipe" in e for e in errs), t)

    def test_an_html_table_tag_is_refused_anywhere(self):
        for status in ("draft-only", "checked"):
            for tag in ("<table>", "<tr>", "<td>", "<th>", "<TABLE>", "<Td colspan=2>", "<table\n class=x>", "<table><tr><td>Revision</td><td>v0.2</td></tr></table>", "`<td>`", "```\n<tr>\n```"):
                self.assertNotEqual(validate.check_recipe(self.text(Status=status) + f"\nSee {tag} here.\n"), [], tag)
            for fine in ("Use `<table-name>` here.", "<table-name>", "<three>", "<the owner>", "<trigger>"):
                self.assertEqual(validate.check_recipe(self.text(Status=status) + f"\n{fine}\n"), [], fine)

    def test_no_cell_of_a_body_line_shows_status_or_revision(self):
        for status in ("draft-only", "checked"):
            for c in ("Status", "[Status](#acceptance-evidence)", "Sta<wbr>tus", "St&shy;atus", "Work status", "[Revision](x)", "the revision read here"):
                for form in ("| Recipe | {} |\n|---|---|\n| agent-teams | checked |", "| agent-teams | {} | checked |", "agent-teams | {}", "| x < 1 | {} | > |", "| a | b | {} |"):
                    self.assertNotEqual(validate.check_recipe(self.text(Status=status) + "\n" + form.format(c) + "\n"), [], form.format(c))

    def test_a_row_under_a_table_needs_no_pipe_to_be_refused(self):
        table = "| a | b |\n|---|---|\n"
        for status in ("draft-only", "checked"):
            for t in (table + "Status", table + "Status:", table + "<b>Status</b>", table + "Status<br>now", table + "#Status", table + "\u00a0Status", "> Status\n> :--\n> checked", "> - Status\n>   :--\n>   checked"):
                self.assertNotEqual(validate.check_recipe(self.text(Status=status) + f"\n{t}\n"), [], t)

    def test_one_name_is_one_identity(self):
        self.assertTrue(any("same" in e for e in validate.check_recipe(self.text(Classified_by="agent:p", Checked_by="human:p, for v0.3.0-rc.1, 2026-11-30"))))

    def test_record_is_not_the_recipe_itself(self):
        for link in ("https://example.com/x/recipes/r/RECIPE.md", "https://example.com/blob/main/recipes/r/RECIPE.md#x", "https://example.com/recipes/r/"):
            self.assertTrue(any("itself" in e for e in validate.check_recipe(self.text(Record=link))), link)

    TWO = {"merge-verified-candidate", "independent-parallel-verification"}

    def test_the_merge_rule_stands_beside_the_first_step_in_two_recipes_only(self):
        for d in (p for p in (ROOT / "recipes").iterdir() if p.is_dir() and p.name != "recipe-contract"):
            head = (d / "RECIPE.md").read_text(encoding="utf-8").split("\n## ")[0]
            after = head.split(validate.FIRST_STEP)[1].strip()
            self.assertEqual(after, validate.MERGE_RULE if d.name in self.TWO else "", d.name)
            self.assertNotIn("exception", head.lower(), d.name)

    def test_the_merge_rule_grants_nothing_and_keeps_every_stop(self):
        for w in ("owner's own recorded rules", "grants no authority to merge, disclose, release or deploy", "Stop here until", "a person has checked this classification", "written mandate", "someone who did not write it has verified", "frozen commit", "no reserved owner decision is open"):
            self.assertIn(w, validate.MERGE_RULE)
        stop, merge = validate.MERGE_RULE.split(" Do not merge until ")
        self.assertIn("Stop here until a person has checked this classification", stop)
        for w in ("written mandate", "verified the frozen commit", "reserved owner decision"):
            self.assertIn(w, merge); self.assertNotIn(w, stop)
        for w in ("exception", "founder", "#", "our ", "programme", "the lead", "standing", "may merge", "`"):
            self.assertNotIn(w, validate.MERGE_RULE.lower())

    def test_step_8_and_authority_here_keep_the_mandate(self):
        t = (ROOT / "recipes/merge-verified-candidate/RECIPE.md").read_text(encoding="utf-8"); step = [x for x in t.split("## Steps")[1].split("\n## ")[0].splitlines() if x.startswith("8. ")]
        self.assertEqual(step, ["8. [agent] Merge with a head guard (`--match-head-commit <sha>`), under the owner's recorded written mandate only."])
        self.assertEqual([x.split(" It covers")[0] for x in t.splitlines() if x.startswith("**Authority, here:**")], ["**Authority, here:** only what the repository owner's recorded written mandate grants."])

    def test_authority_here_is_none_in_the_verification_recipe(self):
        t = (ROOT / "recipes/independent-parallel-verification/RECIPE.md").read_text(encoding="utf-8")
        self.assertEqual([x.split(" Step 2")[0] for x in t.splitlines() if x.startswith("**Authority, here:**")], ["**Authority, here:** none from this recipe."])

    def test_index_and_contract_state_the_rule_once_word_for_word(self):
        for f in ("README.md", "recipe-contract/CONTRACT.md"):
            t = (ROOT / "recipes" / f).read_text(encoding="utf-8")
            self.assertEqual(t.count(validate.MERGE_INDEX), 1, f); self.assertNotIn("exception", t.lower(), f)
        for w in ("merge-verified-candidate", "independent-parallel-verification", "a person", "written mandate", "own recorded rules", "grants no authority", "frozen commit", "someone who did not write it", "no open reserved owner decision"):
            self.assertIn(w, validate.MERGE_INDEX)

    def test_contract_lists_the_same_triggers_and_rows_and_is_one_page(self):
        import re
        t = (ROOT / "recipes/recipe-contract/CONTRACT.md").read_text(encoding="utf-8")
        rows = dict(re.findall(r"^\| `(\w+)` \|.*\| ([^|]+) \|$", t, re.M))
        self.assertEqual(set(rows), validate.TRIGGERS); self.assertEqual({k for k, v in rows.items() if "B" in v.split(", ")}, validate.PERSON_CHECKS)
        for h in validate.HEADER:
            self.assertIn(f"| {h} |", t)
        self.assertLess(len(t.split()), 600)

    def test_adopters_receive_the_contract_and_links_resolve(self):
        import json
        pk = {p["id"]: p for p in json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["packages"]}
        self.assertEqual((pk["recipe-contract"]["path"], pk["recipe-contract"]["entry"]), ("recipes/recipe-contract", "CONTRACT.md"))
        for d in (p for p in (ROOT / "recipes").iterdir() if p.is_dir() and p.name != "recipe-contract"):
            self.assertIn("recipe-contract", pk[d.name]["requires"])
        for i in ("merge-verified-candidate", "independent-parallel-verification"):
            self.assertIn("(../recipe-contract/CONTRACT.md)", (ROOT / "recipes" / i / "RECIPE.md").read_text(encoding="utf-8"))

    def test_template_is_a_valid_draft(self):
        self.assertEqual(validate.check_recipe((ROOT / "recipes/recipe-contract/TEMPLATE.md").read_text(encoding="utf-8")), [])

    def test_the_validator_reports_a_bad_or_missing_recipe(self):
        tmp = Path(tempfile.mkdtemp(prefix="pb-recipes-"))
        try:
            (tmp / "recipes/a").mkdir(parents=True); self.assertTrue(validate.check_recipes(tmp))
            (tmp / "recipes/a/RECIPE.md").write_text(self.text(Record="missing"), encoding="utf-8"); self.assertTrue(validate.check_recipes(tmp))
            (tmp / "recipes/a/RECIPE.md").write_text(self.text(), encoding="utf-8"); self.assertEqual(validate.check_recipes(tmp), [])
        finally:
            shutil.rmtree(tmp)

    def test_merging_waits_for_verification_as_core_section_10_says(self):
        t = (ROOT / "recipes/merge-verified-candidate/RECIPE.md").read_text(encoding="utf-8"); steps = t.split("## Steps")[1].split("\n## ")[0]
        order = [steps.index(w) for w in ("Freeze", "reserved owner decisions", "Ask for verification", "Read the verdict", "Merge with a head guard")]
        self.assertEqual(order, sorted(order)); self.assertIn("section 10", t); self.assertNotIn("standing mandate", t.lower())


class RecipeCheckIsOn(Fixture):
    """The whole validator, not only its parts: switching the recipe check off must be noticed."""

    def test_a_package_version_other_than_its_recipes_is_refused(self):
        f = self.tmp / "packages.json"; good = f.read_text(encoding="utf-8")
        self.assertEqual(self.validate()[0], 0)
        for p in (p for p in json.loads(good)["packages"] if (self.tmp / p["path"] / "RECIPE.md").is_file()):
            for version in ("9.9.9-rc.1", p["version"].split("-rc.")[0], p["version"].rsplit(".0-rc.", 1)[0] + "-candidate", ""):
                d = json.loads(good); next(x for x in d["packages"] if x["id"] == p["id"])["version"] = version
                f.write_text(json.dumps(d), encoding="utf-8"); self.assertRejected(f"package {p['id']}")

    def test_a_recipe_package_whose_entry_is_not_the_validated_recipe_is_refused(self):
        f = self.tmp / "packages.json"; good = f.read_text(encoding="utf-8"); shutil.copytree(self.tmp / "recipes/agent-teams", self.tmp / "other/agent-teams")
        self.assertEqual(self.validate()[0], 0)
        ids = [p["id"] for p in json.loads(good)["packages"] if p["type"] == "recipe"]; self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(set(ids), {d.name for d in (self.tmp / "recipes").iterdir() if (d / "RECIPE.md").is_file()})
        self.assertLessEqual({"onboard-agent-identity", "qualify-agent-for-role", "agent-teams", "merge-verified-candidate", "independent-parallel-verification", "durable-memory-and-resume", "register-recurring-responsibility", "council-session"}, set(ids))
        for i in ids:
            for change in ({"entry": "OTHER.md"}, {"entry": "templates/X.md"}, {"entry": "../agent-teams/RECIPE.md"}, {"entry": "recipe.md"}, {"entry": ""}, {"entry": None}, {"path": "other/agent-teams"}, {"path": "recipes/recipe-contract"}, {"path": "recipes/agent-teams/templates"}, {"path": "recipes/../other/agent-teams"}, {"path": "recipes/no-such"}):
                d = json.loads(good); next(p for p in d["packages"] if p["id"] == i).update(change)
                f.write_text(json.dumps(d), encoding="utf-8"); errs = validate.check_versions(self.tmp)
                self.assertTrue(any(f"package {i}: its entry" in e for e in errs), (i, change))
        self.assertRejected("its entry is not a validated")

    def test_a_registry_whose_packages_is_not_a_list_is_refused_by_the_version_check(self):
        f = self.tmp / "packages.json"
        good = json.loads(f.read_text(encoding="utf-8"))
        for shape in ({}, None, "none"):
            f.write_text(json.dumps({**good, "packages": shape}), encoding="utf-8")
            self.assertEqual(validate.check_versions(self.tmp), ["packages.json needs a list called packages"], shape)

    def test_every_evidence_claim_in_a_bundled_recipe_is_qualified_beside_it(self):
        """Contract S3 leaves this to the checker; this only keeps our own recipes honest."""
        for f in sorted((ROOT / "recipes").glob("*/RECIPE.md")):
            for line in f.read_text(encoding="utf-8").splitlines():
                for claim in re.finditer(r"observed in operation|was integrated|field trial|live trial", line, re.I):
                    self.assertRegex(line[:claim.start()].lower(), r"(reported, unchecked|not yet)[^.]*$", f"{f.parent.name}: {line[:90]}")

    def test_a_bad_recipe_fails_the_run(self):
        folders = sorted(p for p in (self.tmp / "recipes").iterdir() if p.is_dir() and p.name != "recipe-contract")
        self.assertGreaterEqual(len(folders), 8)
        for d in folders:
            p = d / "RECIPE.md"; t = p.read_text(encoding="utf-8")
            p.write_text(t.replace("| Status | draft-only |", "| Status | checked |"), encoding="utf-8"); self.assertRejected(f"recipe {d.name}: must be draft-only")
            p.unlink(); self.assertRejected(f"recipe {d.name}: RECIPE.md is missing"); p.write_text(t, encoding="utf-8")
        code, out = self.validate(); self.assertEqual(code, 0, out); self.assertIn("PASS recipes", out)

    def test_no_header_names_an_exception(self):
        for d in (p for p in (self.tmp / "recipes").iterdir() if p.is_dir() and p.name != "recipe-contract"):
            f = d / "RECIPE.md"; t = f.read_text(encoding="utf-8")
            for row in ("# Recipe", "| Classification |", "| Record |", "| Owner, approver |", "| Policy pins |", "| ID, revision, status |"):
                line = next(x for x in t.split("\n") if x.startswith(row))
                for words in ("Exception: our lead may skip this", "EXCEPTION for us", "exceptions apply"):
                    new = f"{line} {words}" if row == "# Recipe" else f"{line[:-2]} {words} |"
                    f.write_text(t.replace(line, new, 1), encoding="utf-8"); self.assertTrue(any(d.name in e for e in validate.check_recipes(self.tmp)), (d.name, new))
            f.write_text(t, encoding="utf-8")
        self.assertEqual(validate.check_recipes(self.tmp), [])

    def test_windows_line_endings_read_the_same(self):
        for d in (p for p in (self.tmp / "recipes").iterdir() if p.is_dir() and p.name != "recipe-contract"):
            f = d / "RECIPE.md"; t = f.read_bytes(); f.write_bytes(t.replace(b"\n", b"\r\n"))
        self.assertEqual(validate.check_recipes(self.tmp), [])
        f = self.tmp / "recipes/agent-teams/RECIPE.md"; f.write_bytes(f.read_bytes().replace(b"| Status | draft-only |", b"| Status | checked |")); self.assertTrue(validate.check_recipes(self.tmp))

    def test_a_loose_file_is_not_a_recipe(self):
        (self.tmp / "recipes/loose.md").write_text("# Recipe\n", encoding="utf-8"); self.assertRejected("loose.md")

    def test_the_merge_rule_cannot_be_added_to_another_recipe_changed_moved_or_dropped(self):
        rule = validate.MERGE_RULE; other = self.tmp / "recipes/agent-teams/RECIPE.md"; o = other.read_text(encoding="utf-8")
        other.write_text(o.replace(validate.FIRST_STEP, f"{validate.FIRST_STEP}\n\n{rule}"), encoding="utf-8"); self.assertRejected("recipe agent-teams"); other.write_text(o, encoding="utf-8")
        for name in ("merge-verified-candidate", "independent-parallel-verification"):
            f = self.tmp / "recipes" / name / "RECIPE.md"; t = f.read_text(encoding="utf-8"); words = rule.split(" ")
            bad = [t.replace(rule, ""), t.replace(rule, rule + " And releases."), t.replace(rule, "And releases. " + rule), t.replace(rule, rule + "\n\n" + rule), t.replace(rule, "").replace("## Outcome", f"## Outcome\n\n{rule}"), t.replace(rule, rule.lower())]
            bad += [t.replace(rule, " ".join(words[:k] + words[k + 1:])) for k in range(len(words))] + [t.replace(rule, rule.replace(a, b)) for a, b in (("no authority", "authority"), ("Stop here", "Go on"), ("Do not merge", "Do merge"), ("until a person", "unless a person"), ("a person", "an agent"), ("written mandate", "mandate"), ("no reserved", "a reserved"), ("did not write it", "wrote it"), ("frozen commit", "commit"))]
            for k, b in enumerate(bad):
                self.assertNotEqual(b, t, k); f.write_text(b, encoding="utf-8"); self.assertTrue(any(name in e for e in validate.check_recipes(self.tmp)), (name, k))
            f.write_text(t, encoding="utf-8")
        self.assertEqual(validate.check_recipes(self.tmp), [])

    def test_the_index_and_the_contract_keep_the_rule_word_for_word(self):
        for f in ("README.md", "recipe-contract/CONTRACT.md"):
            p = self.tmp / "recipes" / f; t = p.read_text(encoding="utf-8"); rule = validate.MERGE_INDEX; words = rule.split(" ")
            for b in [t.replace(rule, ""), t + "\n" + rule + "\n"] + [t.replace(rule, " ".join(words[:k] + words[k + 1:])) for k in range(len(words))]:
                self.assertNotEqual(b, t); p.write_text(b, encoding="utf-8"); self.assertTrue(any(f in e for e in validate.check_merge_rule(self.tmp)), b[:60])
            p.unlink(); self.assertRejected(f); p.write_text(t, encoding="utf-8")
        self.assertEqual(validate.check_merge_rule(self.tmp), [])

    def test_no_recipe_file_states_a_private_merge_authority(self):
        for f in sorted((self.tmp / "recipes").rglob("*.md")):
            t = f.read_text(encoding="utf-8")
            for words in ("Only exception: this one.", "Only exception: the lead merges.", "**Only exception (the founder's word, os#1):** x", "The lead may merge here.", "Our lead merges a frozen commit.", "the  lead\nmerges it", "Standing mandate, here: merge.", "**Standing  mandate,** here", "for this programme's own work", "See issuecomment-1.", "(os#2)", "The founder\u2019s word is enough.", "THE LEAD MERGES", "the *lead* merges"):
                f.write_text(f"{t}\n{words}\n", encoding="utf-8"); self.assertTrue(any("private merge authority" in e for e in validate.check_merge_rule(self.tmp)), (f.name, words))
            f.write_text(t, encoding="utf-8")
        self.assertEqual(validate.check_merge_rule(self.tmp), []); p = self.tmp / "recipes/agent-teams/RECIPE.md"; p.write_text(p.read_text(encoding="utf-8") + "\nThe lead merges.\n", encoding="utf-8"); self.assertRejected("private merge authority"); self.assertRejected("passing it is not proof")


def candidate_version(root, pkg):
    """Whether releases.json pins this package as a candidate: the release build refuses it, only --dry-run builds it."""
    entry = next((p for p in json.loads((root / "releases.json").read_text(encoding="utf-8"))["packages"] if p["id"] == pkg), None)
    return bool(entry) and "-rc." in entry["version"]


class PackageControls(Fixture):
    def setUp(self):
        super().setUp()
        # The copy is not a git checkout; SourceControls proves the source check on a real one.
        patcher = mock.patch.object(package_release, "check_source", return_value=[])
        patcher.start(); self.addCleanup(patcher.stop)

    def package(self, pkg, *extra):
        out = self.tmp / "out"
        if not any(a.startswith("--commit") for a in extra):
            extra = ("--commit", COMMIT, *extra)
        if candidate_version(self.tmp, pkg) and "--expect-version" not in extra:
            extra = (*extra, "--dry-run")      # a candidate is built only in the candidate mode
        return run(package_release.main, [pkg, "--root", str(self.tmp), "--out", str(out), *extra]), out

    def test_each_package_builds_and_is_deterministic(self):
        apache = "LICENSES/Apache-2.0.txt"
        for pkg, root_name, zip_name, count, tag, software in (
            ("coding", *zip_of("coding")[:3], zip_of("coding")[3], True),
            ("gtm", *zip_of("gtm")[:3], zip_of("gtm")[3], True),
            ("design-kit", "Design_Kit_v1.0", "Design-Kit-v1.0.zip", 16, "design-kit-v1.0", False),
        ):
            with self.subTest(pkg=pkg):
                (code, out), outdir = self.package(pkg)
                self.assertEqual(code, 0, out)
                zpath = outdir / zip_name
                self.assertNotIn(" ", zip_name)
                first = hashlib.sha256(zpath.read_bytes()).hexdigest()
                with zipfile.ZipFile(zpath) as zf:
                    added = ["LICENSE", "LICENSING.md", "DISCLAIMER.md", "SOURCE.txt"] + ([apache] if software else [])
                    recipes = {"gtm": GTM_RECIPES, "coding": CODING_RECIPES}.get(pkg, set())
                    packed = {n.split("/")[2] for n in zf.namelist() if n.startswith(root_name + "/RECIPES/")}
                    self.assertEqual(packed, recipes, "exactly the named recipes")
                    self.assertEqual(bool(recipes), pkg in ("gtm", "coding"), "Design kit is rebuilt without recipes")
                    in_recipes = sum(1 for r in recipes for f in (self.tmp / "recipes" / r).rglob("*") if f.is_file())
                    self.assertEqual(len(zf.namelist()), count + len(added) + in_recipes)
                    self.assertTrue(all(n.startswith(root_name + "/") for n in zf.namelist()))
                    for rel in ("LICENSE", "LICENSING.md", "DISCLAIMER.md", apache):
                        if rel in added:
                            self.assertEqual(zf.read(f"{root_name}/{rel}"), (ROOT / rel).read_bytes(), rel)
                    self.assertEqual(f"{root_name}/{apache}" in zf.namelist(), software)
                    source = zf.read(f"{root_name}/SOURCE.txt").decode("utf-8")
                    for needle in ("Candidate: not released, no release tag." if "-rc." in tag else f"Release tag: {tag}", f"Commit: {COMMIT}", "Source repository: https://github.com/", "Attribution", "CC BY-SA 4.0"):
                        self.assertIn(needle, source)
                    self.assertEqual("Apache" in source, software)
                self.assertEqual((outdir / f"{zip_name}.sha256").read_text(), f"{first}  {zip_name}\n")
                self.assertFalse([p.name for p in outdir.iterdir() if " " in p.name])
                (code, out), _ = self.package(pkg)
                self.assertEqual(code, 0, out)
                self.assertEqual(hashlib.sha256(zpath.read_bytes()).hexdigest(), first)

    def test_commit_is_required_and_exact(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("GITHUB_SHA", None)
            for extra in ((), ("--commit", COMMIT[:12]), ("--commit", COMMIT.upper()), ("--commit", "main")):
                code, out = run(package_release.main, ["gtm", "--root", str(self.tmp), "--out", str(self.tmp / "o"), *extra, "--dry-run"])
                self.assertEqual(code, 2, (extra, out))
                self.assertIn("--commit must be", out)
            os.environ["GITHUB_SHA"] = COMMIT
            code, out = run(package_release.main, ["gtm", "--root", str(self.tmp), "--out", str(self.tmp / "o"), "--dry-run"])
            self.assertEqual(code, 0, out)

    def test_another_commit_changes_only_source_txt(self):
        (code, out), outdir = self.package("design-kit")
        self.assertEqual(code, 0, out)
        z = outdir / "Design-Kit-v1.0.zip"
        with zipfile.ZipFile(z) as zf:
            a = {n: zf.read(n) for n in zf.namelist()}
        (code, out), _ = self.package("design-kit", "--commit", "f" * 40)
        self.assertEqual(code, 0, out)
        with zipfile.ZipFile(z) as zf:
            b = {n: zf.read(n) for n in zf.namelist()}
        self.assertEqual([n for n in a if a[n] != b[n]], ["Design_Kit_v1.0/SOURCE.txt"])

    def test_missing_licence_text_is_rejected(self):
        (self.tmp / "LICENSES/Apache-2.0.txt").unlink()
        (code, out), outdir = self.package("gtm")
        self.assertEqual(code, 1, out)
        self.assertIn("licence material", out)
        self.assertFalse((outdir / zip_of("gtm")[1]).exists())

    def test_missing_repository_is_rejected(self):
        inv = self.tmp / "releases.json"
        data = json.loads(inv.read_text())
        del data["repository"]
        inv.write_text(json.dumps(data))
        (code, out), _ = self.package("gtm")
        self.assertEqual(code, 2, out)
        self.assertIn("public repository address", out)

    def test_release_file_clash_is_refused(self):
        p = self.tmp / "design-kit/SOURCE.txt"
        p.write_text("x\n")
        (code, out), _ = self.package("design-kit")
        self.assertEqual(code, 1, out)

    def test_tag_version_mismatch_is_rejected(self):
        (code, out), _ = self.package("gtm", "--expect-version", "9.9.9")
        self.assertEqual(code, 1, out)
        self.assertIn(f"does not match pinned version {PINNED['gtm']['version']}", out)

    def _unpublish(self, pkg_id):
        inv = self.tmp / "releases.json"
        data = json.loads(inv.read_text())
        next(p for p in data["packages"] if p["id"] == pkg_id)["published"] = False
        inv.write_text(json.dumps(data))

    def test_unpublished_release_without_notice_is_refused(self):
        # A release not yet published must carry NOTICE.md; design-kit has none, so its build is refused.
        self._unpublish("design-kit")
        (code, out), outdir = self.package("design-kit")
        self.assertEqual(code, 1, out)
        self.assertIn("design-kit v1.0: NOTICE.md is missing from the package folder", out)
        self.assertFalse((outdir / "Design-Kit-v1.0.zip").exists())

    def test_unpublished_release_with_an_unlisted_notice_is_refused(self):
        self._unpublish("design-kit")
        (self.tmp / "design-kit/NOTICE.md").write_text("# Notice\n")
        (code, out), outdir = self.package("design-kit")
        self.assertEqual(code, 1, out)
        # The validator already refuses a file the manifest does not list, before the notice check runs.
        self.assertIn("design-kit v1.0: unlisted file NOTICE.md", out)
        self.assertFalse((outdir / "Design-Kit-v1.0.zip").exists())

    def test_unpublished_release_with_a_missing_manifest_fails_cleanly(self):
        # The validator's diagnostic is reported; the notice check never reads a missing manifest.
        self._unpublish("design-kit")
        (self.tmp / "design-kit/NOTICE.md").write_text("# Notice\n")
        (self.tmp / "design-kit/MANIFEST.sha256").unlink()
        (code, out), _ = self.package("design-kit")
        self.assertEqual(code, 1, out)
        self.assertIn("design-kit v1.0: manifest MANIFEST.sha256 is missing", out)
        self.assertNotIn("Traceback", out)

    def test_published_release_is_rebuilt_without_notice(self):
        self.assertFalse((self.tmp / "design-kit/NOTICE.md").exists())
        (code, out), _ = self.package("design-kit")
        self.assertEqual(code, 0, out)

    def test_old_and_new_tag_forms_both_match_the_pin(self):
        # core/VERSIONING.md: design-kit-v1.0 and design-kit-v1.0.0 name the same release; a different version still fails.
        for v in ("1.0", "1.0.0"):
            (code, out), _ = self.package("design-kit", "--expect-version", v)
            self.assertEqual(code, 0, (v, out))
        for v in ("1.0.1", "1.00", "1.0.0-rc.1"):
            (code, out), _ = self.package("design-kit", "--expect-version", v)
            self.assertEqual(code, 1, (v, out))

    def test_a_failed_build_leaves_no_zip_or_checksum_behind(self):
        # B32: a ZIP that fails its own re-check, and a .sha256 from an earlier run, are both removed.
        (code, out), outdir = self.package("gtm")
        self.assertEqual(code, 0, out)
        z = outdir / zip_of("gtm")[1]; s = outdir / (zip_of("gtm")[1] + ".sha256")
        self.assertTrue(z.exists() and s.exists())
        with mock.patch.object(package_release, "verify_zip", return_value=["simulated failure"]):
            (code, out), _ = self.package("gtm")
        self.assertEqual(code, 1, out)
        self.assertFalse(z.exists(), out); self.assertFalse(s.exists(), out)
        # An earlier failure (here a tampered tree) also leaves no stale output of the same asset.
        self.assertEqual(self.package("gtm")[0][0], 0)
        p = self.tmp / "playbooks/gtm/START_HERE.md"; p.write_bytes(p.read_bytes() + b" ")
        (code, out), _ = self.package("gtm")
        self.assertEqual(code, 1, out)
        self.assertFalse(z.exists(), out); self.assertFalse(s.exists(), out)

    def test_a_record_for_another_version_never_reaches_the_zip(self):
        # Codex review 2026-12-09, item 7: build the real package with a stale record listed in its manifest
        # (pin and count updated, as a maintainer would) and inspect the outcome, not the source.
        cases = (("notes/REVIEW.md", "# Review\n\nThe reviewed version was v0.9.0.\n"),
                 ("EVIDENCE.md", "# Acceptance evidence for v0.9.0\n"),
                 ("notes/WHOLE_SYSTEM_REVIEW.md", "# Review of v1.3.0\n\nReviewed: coding 1.3.0\n\nBased on v1.1.\n"))
        for rel, body in cases:
            with self.subTest(rel=rel):
                base = self.tmp / "playbooks/gtm"; f = base / rel; f.parent.mkdir(parents=True, exist_ok=True)
                f.write_text(body, encoding="utf-8")
                man = base / "SHA256SUMS.txt"; keep_man = man.read_text(encoding="utf-8")
                rows = sorted(keep_man.splitlines() + [f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {rel}"], key=lambda l: l.split("  ", 1)[1])
                man.write_text("\n".join(rows) + "\n", encoding="utf-8")
                inv = self.tmp / "releases.json"; keep_inv = inv.read_text(encoding="utf-8"); data = json.loads(keep_inv)
                pkg = next(p for p in data["packages"] if p["id"] == "gtm")
                pkg["manifest_sha256"] = hashlib.sha256(man.read_bytes()).hexdigest(); pkg["file_count"] += 1
                inv.write_text(json.dumps(data), encoding="utf-8")
                self.assertEqual(validate.check_package(self.tmp, pkg), [])  # the package itself is consistent
                (code, out), outdir = self.package("gtm")
                self.assertEqual(code, 1, out)
                self.assertIn(rel, out)
                self.assertFalse((outdir / zip_of("gtm")[1]).exists(), out)
                f.unlink(); man.write_text(keep_man, encoding="utf-8"); inv.write_text(keep_inv, encoding="utf-8")
        (code, out), _ = self.package("gtm")
        self.assertEqual(code, 0, out)

    def test_the_docstring_does_not_promise_identical_bytes_across_zlib_builds(self):
        # B31: the bytes are the same for the same commit, Python and zlib; the manifest proves content.
        doc = package_release.__doc__
        self.assertIn("zlib", doc)
        self.assertNotIn("always yields the same bytes", doc)

    def test_unknown_package_is_rejected(self):
        (code, out), _ = self.package("no-such-package")
        self.assertEqual(code, 2, out)

    def test_tampered_tree_is_not_packaged(self):
        p = self.tmp / "playbooks/gtm/START_HERE.md"
        p.write_bytes(p.read_bytes() + b" ")
        (code, out), outdir = self.package("gtm")
        self.assertEqual(code, 1, out)
        self.assertFalse((outdir / zip_of("gtm")[1]).exists())

    def test_tampered_zip_is_detected(self):
        (code, out), outdir = self.package("gtm")
        self.assertEqual(code, 0, out)
        good = outdir / zip_of("gtm")[1]
        bad = outdir / "bad.zip"
        pkg = next(p for p in validate_inventory(self.tmp) if p["id"] == "gtm")
        with zipfile.ZipFile(good) as src, zipfile.ZipFile(bad, "w") as dst:
            for info in src.infolist():
                data = src.read(info)
                if info.filename.endswith("/START_HERE.md"):
                    data += b" "
                dst.writestr(info, data)
        errs = package_release.verify_zip(bad, pkg, package_release.release_files(self.tmp, pkg, "https://example.com/r", COMMIT))
        self.assertTrue(any("START_HERE.md does not match" in e for e in errs), errs)


class VerifyZipControls(Fixture):
    """Each structural check inside verify_zip, proved by a ZIP built to break only that check."""

    def setUp(self):
        super().setUp()
        patcher = mock.patch.object(package_release, "check_source", return_value=[])
        patcher.start(); self.addCleanup(patcher.stop)
        self.out = self.tmp / "out"
        code, out = run(package_release.main, ["gtm", "--root", str(self.tmp), "--out", str(self.out), "--commit", COMMIT, "--dry-run"])
        self.assertEqual(code, 0, out)
        self.good = self.out / zip_of("gtm")[1]
        self.pkg = next(p for p in validate_inventory(self.tmp) if p["id"] == "gtm")
        repo = json.loads((self.tmp / "releases.json").read_text())["repository"]
        reg = next(p for p in json.loads((self.tmp / "packages.json").read_text())["packages"] if p["id"] == "gtm")
        ids, errs = package_release.recipe_set(self.tmp, reg["recipes"])  # the build's own order, for SOURCE.txt only
        self.assertEqual((set(ids), errs), (GTM_RECIPES, []))
        self.added = package_release.release_files(self.tmp, self.pkg, repo, COMMIT, None, ids)
        self.expected = 98 + len(self.added)

    def rebuild(self, edit=None, extra=()):
        bad = self.out / "bad.zip"
        with zipfile.ZipFile(self.good) as src, zipfile.ZipFile(bad, "w") as dst:
            for info in src.infolist():
                data = src.read(info)
                if edit:
                    info, data = edit(info, data)
                    if info is None:
                        continue
                dst.writestr(info, data)
            for name, data in extra:
                dst.writestr(name, data)
        return package_release.verify_zip(bad, self.pkg, self.added)

    def test_good_zip_has_no_errors(self):
        self.assertEqual(package_release.verify_zip(self.good, self.pkg, self.added), [])

    def test_missing_or_changed_release_file_is_detected(self):
        for rel in ("LICENSE", "LICENSING.md", "DISCLAIMER.md", "LICENSES/Apache-2.0.txt", "SOURCE.txt"):
            with self.subTest(rel=rel):
                name = f"{zip_of('gtm')[0]}/{rel}"
                errs = self.rebuild(edit=lambda i, d: (None, d) if i.filename == name else (i, d))
                self.assertTrue(any(f"lacks the release file {rel}" in e for e in errs), errs)
                errs = self.rebuild(edit=lambda i, d: (i, d + b"x") if i.filename == name else (i, d))
                self.assertTrue(any(f"release file {rel} differs" in e for e in errs), errs)

    def test_extra_entry_is_detected(self):
        errs = self.rebuild(extra=[(zip_of("gtm")[0] + "/EXTRA.md", b"x")])
        self.assertTrue(any("unlisted entries" in e for e in errs), errs)
        self.assertTrue(any(f"entries, expected {self.expected}" in e for e in errs), errs)

    def test_missing_entry_is_detected(self):
        errs = self.rebuild(edit=lambda i, d: (None, d) if i.filename.endswith("/START_HERE.md") else (i, d))
        self.assertTrue(any("lacks START_HERE.md" in e for e in errs), errs)
        self.assertTrue(any(f"entries, expected {self.expected}" in e for e in errs), errs)

    def test_entry_outside_root_is_detected(self):
        errs = self.rebuild(extra=[("../escape.md", b"x")])
        self.assertTrue(any("outside the archive root" in e for e in errs), errs)

    def test_packed_manifest_change_is_detected(self):
        def edit(info, data):
            if info.filename.endswith("/SHA256SUMS.txt"):
                data += b"\n"
            return info, data

        errs = self.rebuild(edit=edit)
        self.assertTrue(any("packed manifest does not match" in e for e in errs), errs)


class SourceControls(unittest.TestCase):
    """B30: the archive is built only from a clean checkout whose HEAD is the --commit it names."""

    ENV = {"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.tmp), *args], check=True, capture_output=True, text=True, env={**os.environ, **self.ENV}).stdout.strip()

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="pb-source-"))
        for name in ("releases.json", "packages.json", "design-kit", "LICENSE", "LICENSING.md", "DISCLAIMER.md", "LICENSES"):
            src = ROOT / name
            shutil.copytree(src, self.tmp / name) if src.is_dir() else shutil.copy2(src, self.tmp / name)
        (self.tmp / "README.md").write_text("x\n")
        self.git("init", "-q"); self.git("add", "-A"); self.git("commit", "-q", "-m", "c")
        self.head = self.git("rev-parse", "HEAD")
        self.patch = mock.patch.dict(os.environ, self.ENV); self.patch.start()

    def tearDown(self):
        self.patch.stop(); shutil.rmtree(self.tmp, ignore_errors=True)

    def build(self, commit=None):
        return run(package_release.main, ["design-kit", "--root", str(self.tmp), "--out", str(Path(tempfile.mkdtemp(dir=self.tmp.parent))), "--commit", commit or self.head])

    def test_a_clean_checkout_at_the_commit_builds(self):
        code, out = self.build()
        self.assertEqual(code, 0, out)
        (self.tmp / "README.md").write_text("changed outside the package\n")
        self.assertEqual(self.build()[0], 0)

    def test_another_commit_is_refused(self):
        code, out = self.build("f" * 40)
        self.assertEqual(code, 1, out)
        self.assertIn("is not the checked-out HEAD", out)

    def test_changes_in_the_package_or_licence_files_are_refused(self):
        for rel, mode in (("design-kit/README.md", "edit"), ("design-kit/EXTRA.md", "new"), ("LICENSE", "edit"), ("LICENSES/Apache-2.0.txt", "edit"), ("releases.json", "edit"), ("packages.json", "edit")):
            with self.subTest(rel=rel):
                p = self.tmp / rel; keep = p.read_bytes() if p.exists() else None
                p.write_bytes((keep or b"") + b"\n")
                code, out = self.build()
                self.assertEqual(code, 1, out)
                self.assertIn("uncommitted or untracked changes", out)
                p.write_bytes(keep) if keep is not None else p.unlink()

    def test_no_git_checkout_is_refused(self):
        shutil.rmtree(self.tmp / ".git")
        code, out = self.build()
        self.assertEqual(code, 2, out)
        self.assertIn("cannot confirm the source", out)


def validate_inventory(root):
    import json

    return json.loads((root / "releases.json").read_text())["packages"]


if __name__ == "__main__":
    unittest.main()
