from datetime import datetime, timezone
from pathlib import Path
import importlib.util
import unittest

PATH = Path(__file__).resolve().parents[1] / "scripts" / "health_probe.py"
spec = importlib.util.spec_from_file_location("health_probe", PATH)
health = importlib.util.module_from_spec(spec)
spec.loader.exec_module(health)

NOW = datetime(2026, 11, 11, 12, 0, tzinfo=timezone.utc)


class HealthTests(unittest.TestCase):
    def snapshot(self, **overrides):
        base = {"captured_at": "2026-11-11T11:59:00Z", "agents": [],
                "watchers": [{"id": "w", "last_heartbeat_at": "2026-11-11T11:59:00Z"}],
                "prs": [], "ready_tasks": 1, "all_work_complete": False}
        base.update(overrides)
        return base

    def test_cli_output_marks_snapshot_as_self_attested(self):
        import json
        import subprocess
        import sys
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            filepath = Path(folder) / "snapshot.json"
            filepath.write_text(json.dumps(self.snapshot(agents=[
                {"id": "a", "status": "RUNNING", "last_progress_at": "2026-11-11T11:55:00Z"}
            ])))
            result = subprocess.run([sys.executable, str(PATH), "--snapshot", str(filepath),
                                     "--now", "2026-11-11T12:00:00Z"],
                                    text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report["result"], "CLEAR")
            self.assertIs(report["self_attested_only"], True)

    def test_healthy_snapshot(self):
        snapshot = self.snapshot(agents=[{"id": "a", "status": "RUNNING", "last_progress_at": "2026-11-11T11:55:00Z"}])
        self.assertEqual(health.inspect(snapshot, NOW), [])

    def test_stall_and_unread_test(self):
        snapshot = self.snapshot(agents=[{"id": "a", "status": "RUNNING", "last_progress_at": "2026-11-11T08:00:00Z", "test_completed_at": "2026-11-11T08:20:00Z"}])
        kinds = {x["kind"] for x in health.inspect(snapshot, NOW)}
        self.assertIn("AGENT_STALE", kinds)
        self.assertIn("TEST_FINISHED_UNREAD", kinds)

    def test_stale_pr_and_watcher(self):
        snapshot = self.snapshot(prs=[{"id": "p", "state": "OPEN", "opened_at": "2026-11-11T08:00:00Z"}], watchers=[{"id": "w", "last_heartbeat_at": "2026-11-11T08:00:00Z"}], ready_tasks=0)
        kinds = {x["kind"] for x in health.inspect(snapshot, NOW)}
        self.assertTrue({"PR_STALE", "WATCHER_STALE", "NO_READY_TASKS"}.issubset(kinds))

    def test_stale_heartbeat_does_not_claim_process_dead(self):
        snapshot = self.snapshot(agents=[{"id": "a", "status": "RUNNING", "last_progress_at": "2026-11-11T08:00:00Z"}])
        alerts = health.inspect(snapshot, NOW)
        self.assertEqual(alerts[0]["kind"], "AGENT_STALE")

    def test_missing_snapshot_fields_fail_closed(self):
        with self.assertRaises(ValueError):
            health.inspect({}, NOW)
        with self.assertRaises(ValueError):
            health.inspect(self.snapshot(captured_at=None), NOW)

    def test_snapshot_cannot_report_clear_when_stale_or_watcher_absent(self):
        stale = self.snapshot(captured_at="2026-11-11T08:00:00Z", watchers=[])
        kinds = {x["kind"] for x in health.inspect(stale, NOW)}
        self.assertIn("SNAPSHOT_STALE", kinds)
        self.assertIn("WATCHER_ABSENT", kinds)

    def test_finished_test_needs_a_newer_read(self):
        agents = [{"id": "a", "status": "RUNNING", "last_progress_at": "2026-11-11T11:59:00Z",
                   "test_completed_at": "2026-11-11T11:58:00Z", "test_read_at": "2026-11-11T11:56:00Z"}]
        kinds = {x["kind"] for x in health.inspect(self.snapshot(agents=agents), NOW)}
        self.assertIn("TEST_READ_BEFORE_COMPLETION", kinds)

    def test_timezone_naive_timestamp_rejected(self):
        with self.assertRaises(ValueError):
            health.inspect(self.snapshot(captured_at="2026-11-11T12:00:00"), NOW)

    def test_ready_work_without_running_worker_alerts(self):
        kinds = {x["kind"] for x in health.inspect(self.snapshot(), NOW)}
        self.assertIn("READY_WITHOUT_RUNNING_AGENT", kinds)

    def test_malformed_entries_fail_cleanly(self):
        with self.assertRaises(ValueError):
            health.inspect(self.snapshot(agents=["not-an-object"]), NOW)
        with self.assertRaises(ValueError):
            health.inspect(self.snapshot(all_work_complete=True, ready_tasks=1), NOW)


    def test_missing_agent_id_and_status_cannot_report_clear(self):
        for agent in ({}, {"id": "a"}, {"status": "RUNNING"}):
            with self.subTest(agent=agent), self.assertRaises(ValueError):
                health.inspect(self.snapshot(ready_tasks=0, all_work_complete=True,
                                             agents=[agent]), NOW)

    def test_unknown_agent_status_rejected(self):
        with self.assertRaises(ValueError):
            health.inspect(self.snapshot(agents=[{"id": "a", "status": "???"}]), NOW)

    def test_missing_pr_fields_cannot_report_clear(self):
        for pr in ({}, {"id": "p"}, {"id": "p", "state": "OPEN"}):
            with self.subTest(pr=pr), self.assertRaises(ValueError):
                health.inspect(self.snapshot(ready_tasks=0, all_work_complete=True,
                                             prs=[pr]), NOW)

    def test_missing_watcher_id_rejected(self):
        with self.assertRaises(ValueError):
            health.inspect(self.snapshot(watchers=[{"last_heartbeat_at": "2026-11-11T11:59:00Z"}]), NOW)

    def test_completed_work_cannot_hide_active_worker_or_open_pr(self):
        active = {"id": "a", "status": "RUNNING", "last_progress_at": "2026-11-11T11:59:00Z"}
        pr = {"id": "p", "state": "OPEN", "opened_at": "2026-11-11T11:59:00Z"}
        for change in ({"agents": [active]}, {"prs": [pr]}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                health.inspect(self.snapshot(ready_tasks=0, all_work_complete=True,
                                             **change), NOW)

    def test_future_watcher_and_open_pr_do_not_report_clear(self):
        future = "2026-11-11T12:20:00Z"
        for change, alert in [
            ({"watchers": [{"id": "w", "last_heartbeat_at": future}]}, "WATCHER_FUTURE_HEARTBEAT"),
            ({"prs": [{"id": "p", "state": "OPEN", "opened_at": future}]}, "PR_FUTURE_OPEN"),
        ]:
            kinds = {x["kind"] for x in health.inspect(self.snapshot(**change), NOW)}
            self.assertIn(alert, kinds)


if __name__ == "__main__":
    unittest.main()
