"""Adopter feedback: the agent-runtime-upgrade recipe's synthetic cases, the agent-teams shared-channel rules,
and the Agent Experience Report template. Synthetic records only; nothing live is read or written.

Run: python3 -I -m unittest discover -s tests -v   (from the repository root)
"""
from __future__ import annotations

import copy
import importlib.util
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
UPGRADE = ROOT / "recipes" / "agent-runtime-upgrade"
TEAMS = ROOT / "recipes" / "agent-teams"
MEMORY = ROOT / "recipes" / "durable-memory-and-resume"


def load(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[path.stem] = mod
    spec.loader.exec_module(mod)
    return mod


gate = load(UPGRADE / "upgrade_gate.py")
ingress = load(TEAMS / "ingress_policy.py")

TEMPLATE = {
    "install_path": "@HOST@/agent/app",
    "upgrade_started_at": "2027-01-04T03:00:00Z",
    "old_process_stopped_at": "2027-01-04T03:10:00Z",
    "topology": {"agent_reported_supervisor": "system-service", "supervisor_domain": "system-service",
                 "service_identity": "agent.gateway", "process_owner": "agent", "executable": "@HOST@/agent/venv-2/bin/python",
                 "environment_source": "service definition", "restart_command": "service manager restart",
                 "restart_command_domain": "system-service", "boot_behaviour": "starts at boot without a login"},
    "handoff": {"mechanism": "supervisor action", "survives_old_process": True, "needs_old_agent_turn": False},
    "checkpoint": {"location": "@HOST@/checkpoints/2027-01-04", "source_bundle": "repo.bundle", "local_patches": "patches",
                   "state_backup": "state.db.backup", "migration_notes": "NOTES.md", "checksums": "SHA256SUMS", "verified": True,
                   "contains_secret_values": False},
    "migration": {"installed_service_executable": "@HOST@/agent/venv-2/bin/python", "selected_runtime_executable": "@HOST@/agent/venv-2/bin/python",
                  "installed_service_environment": "env-2", "selected_runtime_environment": "env-2",
                  "config_schema_valid": True, "boot_credentials_readable": True, "selected_runtime_version": "2.0",
                  "adapters": {"chat": {"declared_fields": ["thread", "mention"], "emitted_fields": ["thread", "mention"], "tested_against": "2.0"}}},
    "verifier": {"scheduled_at": "2027-01-04T03:05:00Z", "persisted": True, "runs_in_old_process": False, "result": "healthy"},
    "expected": {"runtime_version": "2.0", "repository_commit": "abc1234"},
    "read_back": {"process_id": 4242, "process_start_time": "2027-01-04T03:11:00Z", "executable": "@HOST@/agent/venv-2/bin/python",
                  "runtime_version": "2.0", "supervisor_state": "running", "platform_connections": ["chat: connected"],
                  "scheduled_jobs": ["daily summary"], "repository_commit": "abc1234", "rollback_artefacts": "@HOST@/checkpoints/2027-01-04"},
}

HOST = ""
GOOD: dict = {}


def setUpModule():
    """A synthetic host tree: an installation, two runtimes and a checkpoint with each item of its kind."""
    global HOST, GOOD
    HOST = os.path.realpath(tempfile.mkdtemp(prefix="upgrade-gate-"))
    for d in ("agent/app/backup", "agent/venv-1/bin", "agent/venv-2/bin", "checkpoints/2027-01-04/patches", "outside"):
        os.makedirs(os.path.join(HOST, d))
    for f in ("agent/venv-1/bin/python", "agent/venv-2/bin/python"):
        Path(HOST, f).write_text("#!/bin/sh\n", encoding="utf-8")
        os.chmod(os.path.join(HOST, f), 0o755)
    for f in ("repo.bundle", "state.db.backup", "NOTES.md", "SHA256SUMS"):
        Path(HOST, "checkpoints/2027-01-04", f).write_text("x", encoding="utf-8")
    Path(HOST, "outside/secret.db").write_text("x", encoding="utf-8")
    Path(HOST, "agent/notes.txt").write_text("x", encoding="utf-8")
    GOOD = json.loads(json.dumps(TEMPLATE).replace("@HOST@", HOST))


def tearDownModule():
    shutil.rmtree(HOST, ignore_errors=True)



def record(**changes):
    rec = copy.deepcopy(GOOD)
    for path, value in changes.items():
        *parents, leaf = path.split("__")
        node = rec
        for p in parents:
            node = node[p]
        if value is None:
            node.pop(leaf, None)
        else:
            node[leaf] = value
    return rec


class UpgradeGate(unittest.TestCase):
    """Each case fails the gate; the full lifecycle (GOOD) passes it."""

    def test_control_case_passes(self):
        self.assertEqual(gate.evaluate(record()), [])

    def test_u1_manual_claim_against_a_service_manager_is_refused(self):
        errs = gate.evaluate(record(topology__agent_reported_supervisor="manual"))
        self.assertTrue(any("R1 conflict" in e and "no restart path selected" in e for e in errs), errs)

    def test_u1_unknown_topology_fact_is_refused(self):
        self.assertTrue(any(e.startswith("R1 boot_behaviour unknown") for e in gate.evaluate(record(topology__boot_behaviour=None))))

    def test_u1_restart_command_for_another_domain_is_refused(self):
        errs = gate.evaluate(record(topology__restart_command_domain="user-service"))
        self.assertTrue(any(e.startswith("R1 the restart command does not control the observed supervisor") for e in errs), errs)

    def test_u2_restart_that_needs_the_old_agent_is_refused(self):
        errs = gate.evaluate(record(handoff__needs_old_agent_turn=True, handoff__survives_old_process=False))
        self.assertEqual(len([e for e in errs if e.startswith("R2")]), 2, errs)

    def test_u3_service_still_names_the_old_interpreter(self):
        errs = gate.evaluate(record(migration__installed_service_executable=HOST + "/agent/venv-1/bin/python"))
        self.assertTrue(any(e.startswith("R3 the installed service still names") for e in errs), errs)

    def test_u3_undeclared_adapter_field_fails_before_deployment(self):
        errs = gate.evaluate(record(migration__adapters={"chat": {"declared_fields": ["thread"], "emitted_fields": ["thread", "passive_context"], "tested_against": "2.0"}}))
        self.assertIn("R3 adapter chat emits undeclared fields ['passive_context']", errs)

    def test_u3_adapter_not_tested_at_the_new_version(self):
        errs = gate.evaluate(record(migration__adapters={"chat": {"declared_fields": [], "emitted_fields": [], "tested_against": "1.9"}}))
        self.assertIn("R3 adapter chat has no contract test at the selected version", errs)

    def test_u4_checkpoint_inside_the_installation_or_unverified(self):
        errs = gate.evaluate(record(checkpoint__location=HOST + "/agent/app/backup", checkpoint__verified=False, checkpoint__local_patches=None))
        for words in ("R4 checkpoint is not outside the installation", "R4 checkpoint checksums not verified", "R4 checkpoint lacks local_patches"):
            self.assertTrue(any(e.startswith(words) for e in errs), (words, errs))

    def test_u5_installer_success_with_an_old_process_is_incomplete(self):
        errs = gate.evaluate(record(read_back__process_start_time="2027-01-04T02:00:00Z"))
        self.assertIn("R5 the running process did not start after the upgrade began", errs)

    def test_u5_missing_item_needs_a_named_exception(self):
        self.assertTrue(any(e.startswith("R5 scheduled_jobs not read back and no exception named") for e in gate.evaluate(record(read_back__scheduled_jobs=None))))
        self.assertEqual(gate.evaluate(record(read_back__scheduled_jobs=None, read_back__exceptions={"scheduled_jobs": "none configured"})), [])

    def test_u5_wrong_version_read_back(self):
        self.assertTrue(any(e.startswith("R5 runtime_version") for e in gate.evaluate(record(read_back__runtime_version="1.9"))))

    # The expected version and commit are required; a missing report is its own error.
    def test_the_expected_version_and_commit_are_required(self):
        for key in ("runtime_version", "repository_commit"):
            with self.subTest(key):
                errs = gate.evaluate(record(**{f"expected__{key}": None}))
                self.assertIn(f"R5 no expected {key} to compare the read-back with", errs)
        errs = gate.evaluate(record(expected=None, read_back__runtime_version="1.9"))
        self.assertIn("R5 no expected runtime_version to compare the read-back with", errs)

    def test_the_expected_version_is_the_one_the_migration_selected(self):
        # Selected 2.0, expected and observed both 1.9, and the gate passed.
        errs = gate.evaluate(record(expected__runtime_version="1.9", read_back__runtime_version="1.9"))
        self.assertIn("R5 the expected runtime_version '1.9' is not the version the migration selected ('2.0')", errs)
        errs = gate.evaluate(record(migration__selected_runtime_version=None))
        self.assertTrue(any(e.startswith("R5 the expected runtime_version") for e in errs), errs)
        self.assertEqual(gate.evaluate(record()), [], "control: a consistent record still passes")

    def test_the_core_readings_cannot_be_waived(self):
        for key in ("process_id", "executable", "runtime_version", "supervisor_state"):
            with self.subTest(key):
                errs = gate.evaluate(record(**{f"read_back__{key}": None}, read_back__exceptions={key: "not applicable"}))
                self.assertIn(f"R5 {key} cannot be waived: it is the proof that the new runtime is running", errs)
        waived = record(read_back__repository_commit=None, expected__repository_commit=None,
                        read_back__exceptions={"repository_commit": "installed from a release archive, no checkout"})
        self.assertEqual(gate.evaluate(waived), [], "control: an item outside the core may carry a named exception")
        self.assertIn("R5 exception for 'anything': not a read-back item", gate.evaluate(record(read_back__exceptions={"anything": "x"})))

    def test_a_missing_agent_report_is_not_a_conflict_with_none(self):
        errs = gate.evaluate(record(topology__agent_reported_supervisor=None))
        self.assertIn("R1 the agent's own report of its supervisor is missing or unusable; no restart path selected", errs)
        self.assertFalse(any("None" in e for e in errs), errs)
        errs = gate.evaluate(record(topology__supervisor_domain=None))
        self.assertFalse(any(e.startswith("R1 conflict") for e in errs), errs)
        self.assertTrue(any(e.startswith("R1 supervisor_domain unknown") for e in errs), errs)

    def test_u6_verifier_after_the_stop_or_missing_result_fails(self):
        errs = gate.evaluate(record(verifier__scheduled_at="2027-01-04T03:20:00Z", verifier__result=None))
        self.assertIn("R6 verifier not scheduled before the old process stopped", errs)
        self.assertIn("R6 verifier result is missing: failure", errs)

    def test_missing_paired_readings_fail_closed(self):
        cases = {
            "R3 the installed service still names": dict(migration__installed_service_executable=None, migration__selected_runtime_executable=None),
            "R3 the installed service environment": dict(migration__installed_service_environment=None, migration__selected_runtime_environment=None),
            "R3 adapter chat has no contract test": dict(migration__selected_runtime_version=None,
                                       migration__adapters={"chat": {"declared_fields": [], "emitted_fields": []}}),
            "R1 the agent's own report of its supervisor is missing": dict(topology__agent_reported_supervisor=None),
            "R1 the restart command": dict(topology__restart_command_domain=None),
            "R5 runtime_version": dict(read_back__runtime_version=None, expected__runtime_version=None),
            "R5 repository_commit": dict(expected__repository_commit=""),
        }
        for words, change in cases.items():
            with self.subTest(words):
                self.assertTrue(any(e.startswith(words) for e in gate.evaluate(record(**change))), gate.evaluate(record(**change)))

    def test_present_but_unusable_readings_fail_closed(self):
        for bad in ("   ", True, False, 0, 1.5, {}, ["  "]):
            with self.subTest(bad=bad):
                cases = {
                    "R3 the installed service still names": dict(migration__installed_service_executable=bad, migration__selected_runtime_executable=bad),
                    "R3 the installed service environment": dict(migration__installed_service_environment=bad, migration__selected_runtime_environment=bad),
                    "R1 the agent's own report of its supervisor is missing": dict(topology__agent_reported_supervisor=bad, topology__supervisor_domain=bad),
                    "R1 executable unknown": dict(topology__executable=bad),
                    "R4 checkpoint lacks state_backup": dict(checkpoint__state_backup=bad),
                    "R5 runtime_version": dict(read_back__runtime_version=bad, expected__runtime_version=bad),
                }
                for words, change in cases.items():
                    errs = gate.evaluate(record(**change))
                    self.assertTrue(any(e.startswith(words) for e in errs), (words, errs))

    def test_readings_are_field_specific(self):
        self.assertEqual([gate.usable(v) for v in ("x", 7, ["a"], " ", True, 0, None, 1.0, {"a": 1})],
                         [True, False, False, False, False, False, False, False, False])
        self.assertEqual([gate.usable(v, "process_id") for v in (4242, "4242", True, 0, -1, 1.0)], [True, False, False, False, False, False])
        self.assertEqual([gate.usable(v, "scheduled_jobs") for v in (["a"], [], ["a", " "], "a", [1])], [True, False, False, False, False])

    def test_wrong_type_executables_fail_through_evaluate(self):
        bad = {"an integer": 7, "a list": [HOST + "/agent/venv-2/bin/python"], "a boolean": True,
               "a relative path": "agent/venv-2/bin/python", "a dot-dot path": HOST + "/agent/venv-2/../venv-2/bin/python",
               "a trailing slash": HOST + "/agent/venv-2/bin/python/", "a folder": HOST + "/agent/venv-2/bin",
               "a missing file": HOST + "/agent/venv-3/bin/python", "a non-executable file": HOST + "/agent/notes.txt"}
        for why, value in bad.items():
            with self.subTest(why):
                both = gate.evaluate(record(migration__installed_service_executable=value, migration__selected_runtime_executable=value))
                self.assertTrue(any(e.startswith("R3 the installed service still names") for e in both), both)
                self.assertTrue(any(e.startswith("R1 executable unknown or invalid") for e in gate.evaluate(record(topology__executable=value))))
                self.assertTrue(any(e.startswith("R5 executable not read back") for e in gate.evaluate(record(read_back__executable=value))))

    def test_executable_reached_through_a_link_to_a_real_file_is_accepted(self):
        link = HOST + "/agent/venv-2/bin/python3"
        if not os.path.lexists(link):
            os.symlink(HOST + "/agent/venv-2/bin/python", link)
        self.assertEqual(gate.evaluate(record(migration__installed_service_executable=link, migration__selected_runtime_executable=link)), [])

    def test_wrong_type_or_escaping_checkpoint_fails_through_evaluate(self):
        link_dir = HOST + "/checkpoint-link"
        if not os.path.lexists(link_dir):
            os.symlink(HOST + "/checkpoints/2027-01-04", link_dir)
        for why, value in {"an integer": 7, "a list": [HOST + "/checkpoints/2027-01-04"], "a relative path": "checkpoints/2027-01-04",
                           "a file": HOST + "/agent/notes.txt", "a link to a folder": link_dir, "missing": HOST + "/nowhere"}.items():
            with self.subTest(location=why):
                self.assertTrue(any(e.startswith("R4 checkpoint is not outside the installation") for e in gate.evaluate(record(checkpoint__location=value))))
        cp = HOST + "/checkpoints/2027-01-04"
        escape = cp + "/escape.db"
        if not os.path.lexists(escape):
            os.symlink(HOST + "/outside/secret.db", escape)
        if not os.path.lexists(cp + "/sub"):
            os.symlink(HOST + "/outside", cp + "/sub")
        for name in ("escape.db", "sub/secret.db"):
            with self.subTest(link=name):
                errs = gate.evaluate(record(checkpoint__state_backup=name))
                self.assertIn("R4 checkpoint lacks state_backup: a link, which may lead outside the checkpoint, or not strictly inside it", errs)
        for why, change in {"an absolute name": dict(checkpoint__state_backup=HOST + "/outside/secret.db"),
                            "a dot-dot name": dict(checkpoint__state_backup="../../outside/secret.db"),
                            "a link out of the checkpoint": dict(checkpoint__state_backup="escape.db"),
                            "a file where a folder belongs": dict(checkpoint__local_patches="NOTES.md"),
                            "a folder where a file belongs": dict(checkpoint__state_backup="patches"),
                            "an integer": dict(checkpoint__state_backup=7), "a list": dict(checkpoint__state_backup=["state.db.backup"])}.items():
            with self.subTest(item=why):
                errs = gate.evaluate(record(**change))
                self.assertTrue(any(e.startswith("R4 checkpoint lacks") for e in errs), errs)
        self.assertTrue(any(e.startswith("R4 checkpoint is not outside") for e in gate.evaluate(record(install_path=7))))
        self.assertTrue(any(e.startswith("R4 checkpoint or transcript may hold") for e in gate.evaluate(record(checkpoint__contains_secret_values=None))))

    def test_checkpoint_root_never_counts_as_an_item(self):
        for name in (".", "./", "patches/..", "./patches", "patches/.", ""):
            with self.subTest(name=name):
                errs = gate.evaluate(record(checkpoint__local_patches=name))
                self.assertTrue(any(e.startswith("R4 checkpoint lacks local_patches") for e in errs), errs)
        cp = HOST + "/checkpoints/2027-01-04"
        self.assertIsNone(gate.strict_child(cp, "."))
        self.assertIsNone(gate.strict_child(cp, "patches/.."))
        self.assertEqual(gate.strict_child(cp, "patches"), cp + "/patches")

    def test_invalid_names_are_failed_readings_and_the_report_continues(self):
        for name in ("state\0.db", "state\n.db", "\x7f", "state\x85.db", "state\x9f.db",
                     "state\u200b.db", "state\u202e.db", "\ufeffstate.db"):
            with self.subTest(name=repr(name)):
                errs = gate.evaluate(record(checkpoint__state_backup=name, verifier__result=None))
                self.assertTrue(any(e.startswith("R4 checkpoint lacks state_backup: holds a control or format character") for e in errs), errs)
                self.assertIn("R6 verifier result is missing: failure", errs)
                self.assertFalse(any("could not be checked" in e for e in errs), errs)

    def test_no_checkpoint_item_may_be_contain_or_sit_inside_the_installation(self):
        common = {"checkpoint__location": HOST, "checkpoint__source_bundle": "checkpoints/2027-01-04/repo.bundle",
                  "checkpoint__state_backup": "checkpoints/2027-01-04/state.db.backup",
                  "checkpoint__migration_notes": "checkpoints/2027-01-04/NOTES.md", "checkpoint__checksums": "checkpoints/2027-01-04/SHA256SUMS"}
        self.assertEqual(gate.evaluate(record(**common, checkpoint__local_patches="checkpoints/2027-01-04/patches")), [],
                         "control: a common-parent root with every item outside the installation passes")
        for name in ("agent/app/backup", "agent/app", "agent"):
            with self.subTest(local_patches=name):
                errs = gate.evaluate(record(**common, checkpoint__local_patches=name))
                self.assertIn("R4 checkpoint lacks local_patches: it is, contains or sits inside the installation, so the upgrade can change it", errs)
        link = HOST + "/install-link"
        if not os.path.lexists(link):
            os.symlink(HOST + "/agent/app", link)
        errs = gate.evaluate(record(**common, checkpoint__local_patches="agent/app/backup", install_path=link))
        self.assertIn("R4 checkpoint lacks local_patches: it is, contains or sits inside the installation, so the upgrade can change it", errs,
                      "an installation named through a link is resolved before the comparison")
        app = HOST + "/agent/app"
        if not os.path.isdir(HOST + "/agent/apple"):
            os.makedirs(HOST + "/agent/apple")
        self.assertTrue(gate.overlaps(app, app) and gate.overlaps(HOST + "/agent", app) and gate.overlaps(app + "/backup", app))
        self.assertFalse(gate.overlaps(HOST + "/agent/apple", app) or gate.overlaps(HOST + "/checkpoints", app))
        with self.assertRaises(OSError):
            gate.overlaps(HOST + "/nowhere", app)

    def case_variant_cases(self):
        """On a case-insensitive volume, "agent/APP" is the installation folder spelled differently."""
        variant = HOST + "/agent/APP"
        common = {"checkpoint__location": HOST, "checkpoint__source_bundle": "checkpoints/2027-01-04/repo.bundle",
                  "checkpoint__state_backup": "checkpoints/2027-01-04/state.db.backup",
                  "checkpoint__migration_notes": "checkpoints/2027-01-04/NOTES.md", "checkpoint__checksums": "checkpoints/2027-01-04/SHA256SUMS"}
        root_inside = gate.evaluate(record(install_path=variant, checkpoint__location=HOST + "/agent/app/backup"))
        self.assertIn("R4 checkpoint is not outside the installation", root_inside)
        item_inside = gate.evaluate(record(**common, install_path=variant, checkpoint__local_patches="agent/app/backup"))
        self.assertIn("R4 checkpoint lacks local_patches: it is, contains or sits inside the installation, so the upgrade can change it", item_inside)
        self.assertEqual(gate.evaluate(record(**common, install_path=variant, checkpoint__local_patches="checkpoints/2027-01-04/patches")), [],
                         "control: an independent sibling of the installation still passes")
        self.assertEqual(gate.evaluate(record(install_path=variant)), [], "control: the standard checkpoint still passes")

    def test_case_variant_on_this_volume_when_case_insensitive(self):
        if not os.path.isdir(HOST + "/agent/APP"):
            self.skipTest("this temporary volume is case-sensitive; the simulated case below still runs")
        self.assertNotEqual(os.path.realpath(HOST + "/agent/APP"), os.path.realpath(HOST + "/agent/app"))
        self.case_variant_cases()

    def test_case_variant_on_a_simulated_case_insensitive_volume(self):
        """Every way the gate reads the file system (stat, lstat, scandir behind os.walk, listdir) sees one folder
        for every spelling of its name under the fixture, as a case-insensitive volume does; so the simulation
        holds on a case-sensitive host such as the Linux runner. The gate opens no files."""
        real = {name: getattr(os, name) for name in ("stat", "lstat", "scandir", "listdir")}
        prefix = HOST + "/"

        def fold(path):
            """Each name under the fixture matches the entry that exists with the same letters in any case,
            and keeps its own spelling where no entry matches."""
            s = os.fspath(path)
            if not isinstance(s, str) or not s.startswith(prefix):
                return path
            here = HOST
            for part in s[len(prefix):].split("/"):
                try:
                    found = [e for e in real["listdir"](here) if e.casefold() == part.casefold()]
                except OSError:
                    found = []
                here = os.path.join(here, found[0] if found else part)
            return here

        def folding(name):
            def call(path=".", *args, **kwargs):
                return real[name](fold(path), *args, **kwargs)
            return call

        for name in real:
            setattr(os, name, folding(name))
        try:
            self.assertEqual(os.path.realpath(HOST + "/agent/APP"), HOST + "/agent/APP", "spelling is kept, as on a real volume")
            self.assertEqual(sorted(os.listdir(HOST + "/agent/APP")), sorted(real["listdir"](HOST + "/agent/app")))
            self.case_variant_cases()
        finally:
            for name, fn in real.items():
                setattr(os, name, fn)

    def test_checkpoint_files_must_be_independent_copies(self):
        cp, app = HOST + "/checkpoints/2027-01-04", HOST + "/agent/app"
        live = app + "/state.db"
        if not os.path.exists(live):
            Path(live).write_text("live state", encoding="utf-8")
            os.link(live, cp + "/linked.db")                      # shares its contents with the installation
            shutil.copy2(live, cp + "/copied.db")                 # an independent copy
            Path(cp, "twin-a.db").write_text("x", encoding="utf-8")
            os.link(cp + "/twin-a.db", cp + "/twin-b.db")         # two names inside the checkpoint
            os.makedirs(cp + "/patches-linked")
            os.link(live, cp + "/patches-linked/0001.patch")
            os.makedirs(cp + "/patches-symlink")
            os.symlink(live, cp + "/patches-symlink/0001.patch")
            os.makedirs(cp + "/patches-copied")
            shutil.copy2(live, cp + "/patches-copied/0001.patch")
        self.assertEqual(gate.evaluate(record(checkpoint__state_backup="copied.db", checkpoint__local_patches="patches-copied")), [],
                         "control: independently copied files pass")
        errs = gate.evaluate(record(checkpoint__state_backup="linked.db"))
        self.assertIn("R4 checkpoint lacks state_backup: the same file as one in the installation, not a copy", errs)
        errs = gate.evaluate(record(checkpoint__state_backup="twin-a.db"))
        self.assertIn("R4 checkpoint lacks state_backup: a hard link (it has other names that can change it), not an independent copy", errs)
        errs = gate.evaluate(record(checkpoint__local_patches="patches-linked"))
        self.assertIn("R4 checkpoint lacks local_patches: holds 0001.patch: the same file as one in the installation, not a copy", errs)
        errs = gate.evaluate(record(checkpoint__local_patches="patches-symlink"))
        self.assertIn("R4 checkpoint lacks local_patches: holds a link (0001.patch), not a copy", errs)

    def test_same_file_with_one_link_is_still_refused(self):
        """A bind mount, for example, shows the installation's file with a link count of one."""
        live = os.lstat(HOST + "/agent/venv-2/bin/python")
        single = os.stat_result((live.st_mode, live.st_ino, live.st_dev, 1) + tuple(live)[4:10])
        ids = gate.installation_files(HOST + "/agent")
        self.assertEqual(gate.copy_error("x", single, ids), "the same file as one in the installation, not a copy")
        other = os.lstat(HOST + "/checkpoints/2027-01-04/NOTES.md")
        self.assertIsNone(gate.copy_error("x", other, ids))

    def scan_fixture(self):
        cp = HOST + "/checkpoints/2027-01-04"
        if not os.path.isdir(cp + "/patches-deep/sub"):
            os.makedirs(cp + "/patches-deep/sub")
            Path(cp, "patches-deep/sub/0001.patch").write_text("x", encoding="utf-8")
            os.makedirs(cp + "/patches-locked")
            Path(cp, "patches-locked/0001.patch").write_text("x", encoding="utf-8")
            os.makedirs(HOST + "/locked-install/lib")
            Path(HOST, "locked-install/lib/core.py").write_text("x", encoding="utf-8")
        return cp

    def scan_refusals(self, errs, path):
        return [e for e in errs if e.startswith("R4 checkpoint lacks") and f"could not read {path}" in e]

    def test_readable_copied_checkpoint_passes(self):
        self.scan_fixture()
        self.assertEqual(gate.evaluate(record(checkpoint__local_patches="patches-deep")), [])

    def evaluate_locked(self, locked, force_simulated=False, **change):
        """chmod 0 makes the folder unreadable; where that does not bind (the superuser), the refusal is simulated."""
        os.chmod(locked, 0)
        try:
            if force_simulated or os.access(locked, os.R_OK | os.X_OK):
                return self.run_with_scandir(locked, False, **change)
            return gate.evaluate(record(**change))
        finally:
            os.chmod(locked, 0o755)

    def test_unreadable_installation_root_refuses_the_checkpoint(self):
        self.scan_fixture()
        locked = HOST + "/locked-install"
        for simulated in (False, True):
            errs = self.evaluate_locked(locked, simulated, install_path=locked)
            self.assertTrue(self.scan_refusals(errs, locked), errs)
            self.assertNotEqual(errs, [])

    def test_unreadable_patches_folder_refuses_the_checkpoint(self):
        cp = self.scan_fixture()
        locked = cp + "/patches-locked"
        for simulated in (False, True):
            errs = self.evaluate_locked(locked, simulated, checkpoint__local_patches="patches-locked")
            self.assertTrue(self.scan_refusals(errs, locked), errs)

    def with_scandir(self, fails_at, after_first=False):
        """Make listing one folder fail: at once, or after its first entry (an error raised mid-enumeration)."""
        real = os.scandir
        class Partial:
            def __init__(self, it):
                self.it, self.n = it, 0
            def __enter__(self):
                return self
            def __exit__(self, *exc):
                self.it.close()
            def __iter__(self):
                return self
            def __next__(self):
                if self.n:
                    raise OSError(5, "Input/output error", fails_at)
                self.n += 1
                return next(self.it)
            def close(self):
                self.it.close()
        def fake(path="."):
            if os.fspath(path) == fails_at:
                if after_first:
                    return Partial(real(path))
                raise PermissionError(13, "Permission denied", fails_at)
            return real(path)
        return real, fake

    def run_with_scandir(self, fails_at, after_first, **change):
        real, fake = self.with_scandir(fails_at, after_first)
        os.scandir = fake
        try:
            return gate.evaluate(record(**change))
        finally:
            os.scandir = real

    def test_enumeration_errors_mid_walk_refuse_the_checkpoint(self):
        cp = self.scan_fixture()
        cases = {
            "installation root": (HOST + "/agent/app", False, {}),
            "installation subfolder": (HOST + "/agent/app/backup", False, {}),
            "installation listing breaks partway": (HOST + "/agent/app", True, {}),
            "patches subfolder": (cp + "/patches-deep/sub", False, {"checkpoint__local_patches": "patches-deep"}),
            "patches listing breaks partway": (cp + "/patches-deep", True, {"checkpoint__local_patches": "patches-deep"}),
        }
        for why, (where, partway, change) in cases.items():
            with self.subTest(why):
                errs = self.run_with_scandir(where, partway, **change)
                self.assertTrue(self.scan_refusals(errs, where), errs)

    def test_an_unreadable_entry_refuses_the_checkpoint(self):
        cp = self.scan_fixture()
        for target, change in ((HOST + "/agent/venv-2/bin/python", {"install_path": HOST + "/agent"}),
                               (cp + "/patches-deep/sub/0001.patch", {"checkpoint__local_patches": "patches-deep"})):
            with self.subTest(target=target):
                real = os.lstat
                def fake(path, *args, **kwargs):
                    if os.fspath(path) == target:
                        raise PermissionError(13, "Permission denied", target)
                    return real(path, *args, **kwargs)
                os.lstat = fake
                try:
                    errs = gate.evaluate(record(**change))
                finally:
                    os.lstat = real
                self.assertTrue(self.scan_refusals(errs, target), errs)

    def test_a_stage_that_raises_never_cuts_off_the_report(self):
        original = gate.checkpoint
        def broken(*args):
            raise ValueError("embedded null byte")
        gate.checkpoint = broken
        try:
            errs = gate.evaluate(record(read_back__process_start_time="2027-01-04T02:00:00Z"))
        finally:
            gate.checkpoint = original
        self.assertIn("R4 could not be checked: a reading is malformed (ValueError)", errs)
        self.assertIn("R5 the running process did not start after the upgrade began", errs)

    def test_wrong_type_through_the_command_line(self):
        with tempfile.TemporaryDirectory() as d:
            for change in (dict(migration__installed_service_executable=7, migration__selected_runtime_executable=7),
                           dict(checkpoint__location=[HOST + "/checkpoints/2027-01-04"]),
                           dict(checkpoint__state_backup="state\0.db"), dict(checkpoint__local_patches=".")):
                f = Path(d, "r.json")
                f.write_text(json.dumps(record(**change)), encoding="utf-8")
                out = subprocess.run([sys.executable, "-I", "-B", str(UPGRADE / "upgrade_gate.py"), str(f)], capture_output=True, text=True)
                self.assertEqual(out.returncode, 1, out.stdout + out.stderr)
                self.assertIn("problem(s): the upgrade is not complete", out.stdout)
                self.assertNotIn("Traceback", out.stderr)

    def test_cli_exit_codes(self):
        with tempfile.TemporaryDirectory() as d:
            good, bad, broken = Path(d, "g.json"), Path(d, "b.json"), Path(d, "x.json")
            good.write_text(json.dumps(record()), encoding="utf-8")
            bad.write_text(json.dumps(record(read_back__process_start_time="2027-01-04T02:00:00Z")), encoding="utf-8")
            broken.write_text("{", encoding="utf-8")
            run = lambda p: subprocess.run([sys.executable, "-I", "-B", str(UPGRADE / "upgrade_gate.py"), str(p)], capture_output=True, text=True).returncode
            self.assertEqual([run(good), run(bad), run(broken)], [0, 1, 2])


class Failure(Exception):
    def __init__(self, failure_class):
        super().__init__("Traceback: AdmissionError in gateway.adapter: see logs")
        self.failure_class = failure_class


class SharedChannelIngress(unittest.TestCase):
    def setUp(self):
        self.policy = ingress.Policy(authorised_senders=frozenset({"u1"}), authorised_channels=frozenset({"c1", "dm-u1"}),
                                     declared_metadata=frozenset({"thread"}),
                                     approved_wording={"provider_unavailable": "I can't answer right now; I'll come back to this."})
        self.model_calls, self.sent, self.logs = [], [], []

    def run_event(self, **event):
        base = {"authenticated": True, "surface": "group", "kind": "observation", "sender": "u1", "channel": "c1", "metadata": {}}
        base.update(event)
        model = getattr(self, "model", lambda e: self.model_calls.append(e) or "answer")
        return ingress.handle(base, self.policy, model, self.sent.append, self.logs.append)

    def test_m1_m2_ordinary_group_comment_makes_no_call_and_no_output(self):
        d = self.run_event(kind="observation")
        self.assertEqual((d.outcome, self.model_calls, self.sent), ("silent", [], []))
        self.assertTrue(self.logs and "silent" in self.logs[0])

    def test_m5_same_text_eligible_in_dm_and_silent_in_group_without_mention(self):
        self.assertEqual(self.run_event(surface="group", kind="direct_request").outcome, "silent")
        self.assertEqual(self.run_event(surface="direct", kind="direct_request", channel="dm-u1").outcome, "turn")
        self.assertEqual(self.run_event(surface="group", kind="mention").outcome, "turn")
        self.assertEqual(len(self.model_calls), 2)

    def test_m3_unauthorised_comment_with_malformed_metadata_posts_nothing(self):
        for kind in ("observation", "mention"):
            d = self.run_event(kind=kind, sender="stranger", metadata={"passive_context": True})
            self.assertEqual(d.outcome, "silent")
        self.assertEqual((self.model_calls, self.sent), ([], []))

    def test_m3_unauthenticated_event_is_silent(self):
        self.assertEqual(self.run_event(authenticated=False, kind="mention").outcome, "silent")
        self.assertEqual(self.sent, [])

    def test_m4_undeclared_metadata_on_an_eligible_event_never_reaches_the_model(self):
        self.assertEqual(self.run_event(kind="mention", metadata={"thread": 1, "x_extra": 2}).outcome, "silent")
        self.assertEqual(self.model_calls, [])

    def test_m6_failure_after_eligibility_uses_only_approved_wording(self):
        def failing(event):
            raise Failure("provider_unavailable")
        self.model = failing
        self.run_event(kind="mention")
        self.assertEqual(self.sent, ["I can't answer right now; I'll come back to this."])

    def test_m6_unknown_failure_without_approved_wording_is_silent_and_never_leaks(self):
        def failing(event):
            raise Failure("something_new")
        self.model = failing
        self.run_event(kind="mention")
        self.assertEqual(self.sent, [])
        self.assertFalse(any("Traceback" in s for s in self.sent + self.logs))

    def test_m6_fuzz_no_text_before_eligibility(self):
        for auth in (True, False):
            for surface in ("group", "direct", "unknown"):
                for kind in ingress.KINDS + ("garbage",):
                    for sender in ("u1", "stranger"):
                        d = ingress.decide({"authenticated": auth, "surface": surface, "kind": kind, "sender": sender,
                                            "channel": "c1", "metadata": {"bad": 1}}, self.policy)
                        self.assertEqual(d.outcome, "silent")

    def test_observation_retained_only_from_an_authorised_source(self):
        self.policy = ingress.Policy(**{**self.policy.__dict__, "keep_observations": True})
        for change in ({"sender": "stranger"}, {"channel": "elsewhere"}, {"metadata": {"undeclared": 1}},
                       {"surface": "unknown"}, {"authenticated": False}):
            with self.subTest(change):
                d = self.run_event(kind="observation", **change)
                self.assertEqual((d.outcome, d.store_observation), ("silent", False))
        self.assertTrue(self.run_event(kind="observation").store_observation)
        self.assertEqual((self.model_calls, self.sent), ([], []))

    def test_malformed_authentication_is_unauthenticated(self):
        for value in ("yes", "false", 1, [True], {"ok": True}, None):
            with self.subTest(value=value):
                self.assertEqual(self.run_event(authenticated=value, kind="mention").outcome, "silent")
        self.assertEqual((self.model_calls, self.sent), ([], []))

    # A malformed event is silent, never an exception.
    def test_malformed_fields_are_silent_and_never_raise(self):
        for change in ({"metadata": None}, {"metadata": ["thread"]}, {"metadata": "thread"}, {"sender": ["u1"]},
                       {"channel": {"c1": 1}}, {"surface": ["group"]}, {"kind": ["mention"]}, {"sender": None}):
            with self.subTest(change):
                d = self.run_event(**{"kind": "mention", **change})
                self.assertEqual(d.outcome, "silent")
        for event in (None, [], "mention", 7):
            with self.subTest(event=event):
                self.assertEqual(ingress.handle(event, self.policy, lambda e: "x", self.sent.append, self.logs.append).outcome, "silent")
        self.assertEqual((self.model_calls, self.sent), ([], []))

    def test_the_module_states_that_the_caller_authenticates(self):
        self.assertIn("The caller authenticates", ingress.__doc__)

    def test_triggers_only_narrow_never_promote_observation_or_noise(self):
        for kinds in ({"mention", "observation"}, {"noise"}, {"garbage"}):
            with self.subTest(kinds=kinds), self.assertRaises(ValueError):
                ingress.Policy(**{**self.policy.__dict__, "triggers": {"group": kinds}})
        narrowed = ingress.Policy(**{**self.policy.__dict__, "triggers": {"group": {"mention"}, "direct": {"approval"}}})
        self.policy = narrowed
        self.assertEqual(self.run_event(surface="direct", channel="dm-u1", kind="direct_request").outcome, "silent")
        self.assertEqual(self.run_event(surface="direct", channel="dm-u1", kind="approval").outcome, "turn")
        narrowed.triggers["group"].update({"observation", "noise"})  # edited after construction
        for kind in ("observation", "noise"):
            self.assertEqual(self.run_event(kind=kind).outcome, "silent")
        self.assertEqual(len(self.model_calls), 1)

    def test_observation_store_only_when_the_policy_allows(self):
        self.assertFalse(self.run_event(kind="observation").store_observation)
        self.policy = ingress.Policy(**{**self.policy.__dict__, "keep_observations": True})
        self.assertTrue(self.run_event(kind="observation").store_observation)

    def test_recipe_section_states_the_rules(self):
        text = (TEAMS / "RECIPE.md").read_text(encoding="utf-8")
        section = text.split("\n## Shared channels\n", 1)[1].split("\n## ", 1)[0]
        for words in ("**Observation is not instruction:**", "**Silence is decided before the model:**",
                      "decide whether it is eligible, authorise the sender and the channel", "only an explicit, verified yes counts",
                      "observation and noise are never a trigger, and a policy that names them is refused",
                      "in a shared space, an explicit mention only", "**Adapter metadata has a declared contract:**",
                      "the only public outcome is silence", "[`ingress_policy.py`](ingress_policy.py)"):
            self.assertIn(words, section)


class AgentExperienceReport(unittest.TestCase):
    def setUp(self):
        self.text = (MEMORY / "templates" / "AGENT_EXPERIENCE_REPORT.md").read_text(encoding="utf-8")

    def test_seven_parts_in_order(self):
        parts = re.findall(r"^- \*\*(\d)\. ", self.text, re.M)
        self.assertEqual(parts, [str(n) for n in range(1, 8)])

    def test_evidence_discipline_and_redaction(self):
        for words in ("Never hidden reasoning", "**[verified]**", "**[agent report]**", "**[inference]**",
                      "A report is not verified fact by default", "No credentials, personal data",
                      "reviewed on its own", "link it from the lesson's permanent guard",
                      "before the report is filed", "uses invented content only"):
            self.assertIn(words, self.text)

    def test_linked_from_the_lessons_recipe_and_the_incident_runbook(self):
        recipe = (MEMORY / "RECIPE.md").read_text(encoding="utf-8")
        lesson = (MEMORY / "templates" / "LESSON_ENTRY.md").read_text(encoding="utf-8")
        runbook = (ROOT / "playbooks" / "it-cybersecurity" / "FORMS" / "SECURITY_INCIDENT_RUNBOOK.md").read_text(encoding="utf-8")
        self.assertIn("(templates/AGENT_EXPERIENCE_REPORT.md)", recipe)
        self.assertIn("AGENT_EXPERIENCE_REPORT.md", lesson)
        self.assertIn("(../../../recipes/durable-memory-and-resume/templates/AGENT_EXPERIENCE_REPORT.md)", runbook)
        self.assertTrue((ROOT / "playbooks" / "it-cybersecurity" / "FORMS" / "../../../recipes/durable-memory-and-resume/templates/AGENT_EXPERIENCE_REPORT.md").resolve().is_file())


class Registry(unittest.TestCase):
    def test_versions_index_and_links(self):
        packages = {p["id"]: p for p in json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["packages"]}
        self.assertEqual(packages["agent-runtime-upgrade"]["version"], "0.1.0-rc.1")
        self.assertEqual(packages["durable-memory-and-resume"]["version"], "0.3.0-rc.1")
        self.assertIn("`durable-memory-and-resume`, v0.3.0-rc.1, candidate", (MEMORY / "RECIPE.md").read_text(encoding="utf-8"))
        self.assertEqual(packages["it-cybersecurity"]["recipes"], ["agent-runtime-upgrade", "brief-and-scope", "company-knowledge-pages", "copywriting", "durable-memory-and-resume",
                                                                      "onboard-agent-identity", "one-list-of-decisions", "one-task-list", "qualify-agent-for-role", "stay-current", "versioning", "weekly-retro", "work-with-other-agents"])
        self.assertIn("(agent-runtime-upgrade/RECIPE.md)", (ROOT / "recipes" / "README.md").read_text(encoding="utf-8"))
        self.assertIn("(../../recipes/agent-runtime-upgrade/RECIPE.md)", (ROOT / "playbooks" / "it-cybersecurity" / "ROUTES.md").read_text(encoding="utf-8"))
        recipe = (UPGRADE / "RECIPE.md").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r"^- \*\*(U\d) \(R\d\):\*\*", recipe, re.M), [f"U{n}" for n in range(1, 7)])
        for link in re.findall(r"\]\(([^)#]+)\)", recipe):
            if not link.startswith("http"):
                self.assertTrue((UPGRADE / link).resolve().exists(), link)


if __name__ == "__main__":
    unittest.main()
