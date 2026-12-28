import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CHECKER = ROOT / "scripts" / "risk_tier.py"
POLICY = ROOT / "examples" / "risk_policy.json"


class RiskTierTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name)
        self.git("init", "-q", "--initial-branch=main")
        self.git("config", "user.email", "tester@example.invalid")
        self.git("config", "user.name", "Test User")
        (self.repo / ".playbook").mkdir()
        shutil.copy2(POLICY, self.repo / ".playbook" / "risk_policy.json")
        self.git("add", ".")
        self.git("commit", "-q", "-m", "bootstrap\n\nTier 1")
        self.base = self.git("rev-parse", "HEAD").strip()

    def git(self, *args):
        r = subprocess.run(["git", *args], cwd=self.repo, text=True, capture_output=True, timeout=30)
        if r.returncode:
            raise AssertionError(f"git {args} failed: {r.stderr}")
        return r.stdout

    def change(self, path, content, tier):
        f = self.repo / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(content)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", f"Test change\n\n{tier}")
        return self.git("rev-parse", "HEAD").strip()

    def check(self, head=None, base=None, mode="pull_request"):
        return subprocess.run(
            [sys.executable, "-B", str(CHECKER), "--base", base or self.base,
             "--head", head or self.git("rev-parse", "HEAD").strip(), "--mode", mode],
            cwd=self.repo, capture_output=True, text=True, timeout=60,
        )

    def test_unknown_paths_fail_upwards_to_t1(self):
        self.change("unclassified/new-component.xyz", "x", "Tier 2")
        self.assertNotEqual(self.check().returncode, 0)

    def test_governance_and_hidden_risk_paths_fail_upwards(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("tier_direct", CHECKER)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        policy = json.loads(POLICY.read_text())
        for path in (
            "CLAUDE.md", "AGENTS.md", "docs/runbook.md", ".claude/agents/da.md",
            "src/middleware.ts", "src/payment/webhooks.ts", "src/db/schema.sql",
            "Auth/x.ts", "packages/app/package-lock.json", "pnpm-lock.yaml",
            "SECURITY.md", "pubspec.lock", "src/env/.env.example",
            "docs/OPS/RUNBOOK.md", "src/hooks/StripeWebhook.ts",
        ):
            with self.subTest(path=path):
                self.assertEqual(mod.path_tier(path, policy, ".playbook/risk_policy.json"), 1)
        # The end-to-end Git classifier must agree with the direct unit rule.
        self.change("CLAUDE.md", "attack fixture", "Tier 2")
        self.assertNotEqual(self.check().returncode, 0)


    def test_v66_tenancy_public_contact_rate_limit_and_security_tests_are_t1(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("tier_v66", CHECKER)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        policy = json.loads(POLICY.read_text())
        for path in (
            "src/tenancy/scope.ts", "src/app/api/contact/route.ts",
            "src/lib/rate-limit.ts", "src/security/guard.test.ts",
            "src/RBAC/grants.ts", "src/permissions/canView.ts",
            "src/lib/rateLimit.ts", "src/lib/throttle.ts",
            "src/SECURITY/guard.test.ts",
        ):
            with self.subTest(path=path):
                self.assertEqual(mod.path_tier(path, policy, ".playbook/risk_policy.json"), 1)
        self.change("src/app/api/contact/route.ts", "public form", "Tier 2")
        self.assertNotEqual(self.check().returncode, 0)

    def test_normal_tier_2_code_and_docs_tier_3_still_allowed(self):
        self.change("src/widgets.ts", "code", "Tier 2")
        self.assertEqual(self.check().returncode, 0)
        self.base = self.git("rev-parse", "HEAD").strip()
        self.change("docs/help.md", "text", "Tier 3")
        self.assertEqual(self.check().returncode, 0)

    def test_tiered_pricing_copy_not_a_tier_line(self):
        f=self.repo / "src" / "catalog.ts"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text("export const label = 'Tiered pricing'\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "Tiered pricing copy updated\n\nTier 2")
        self.assertEqual(self.check().returncode, 0)

    def test_exact_tier_syntax_still_rejects_multiple_real_lines(self):
        self.change("src/widgets.ts", "code", "Tier 2\nTier 3")
        self.assertNotEqual(self.check().returncode, 0)

    def test_hung_git_command_fails_closed(self):
        # Test the checker helper without waiting for a real timeout.
        import importlib.util
        from unittest.mock import patch
        spec = importlib.util.spec_from_file_location("tier_module_for_timeout", CHECKER)
        tier = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(tier)
        with patch.object(tier.subprocess, "run",
                          side_effect=subprocess.TimeoutExpired(cmd=["git", "show"], timeout=60)):
            with self.assertRaisesRegex(ValueError, "timed out"):
                tier.git("show", "HEAD")

    def test_docs_only_tier3_passes(self):
        self.change("docs/help.md", "a", "Tier 3")
        self.assertEqual(self.check().returncode, 0)

    def test_routine_feature_tier2_passes(self):
        self.change("src/widgets.py", "a", "Tier 2")
        self.assertEqual(self.check().returncode, 0)

    def test_tier1_auth_low_declaration_fails(self):
        self.change("src/auth/session.py", "a", "Tier 2")
        r = self.check()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("T1", r.stderr)

    def test_tier1_auth_correct_declaration(self):
        self.change("src/auth/session.py", "a", "Tier 1")
        self.assertEqual(self.check().returncode, 0)

    def test_mixed_commit_highest_risk(self):
        self.change("docs/help.md", "a", "Tier 3")
        self.change("src/payments/charge.py", "b", "Tier 2")
        self.assertNotEqual(self.check().returncode, 0)

    def test_commit_without_exact_declaration_fails(self):
        self.change("src/basic.py", "a", "tier two")
        self.assertNotEqual(self.check().returncode, 0)

    def test_duplicate_declaration_fails(self):
        self.change("src/basic.py", "a", "Tier 1\nTier 2")
        self.assertNotEqual(self.check().returncode, 0)

    def test_pr_cannot_lower_baseline_policy(self):
        f = self.repo / ".playbook" / "risk_policy.json"
        p = json.loads(f.read_text())
        p["tier_1_patterns"] = []
        f.write_text(json.dumps(p))
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "weaken policy\n\nTier 3")
        self.assertNotEqual(self.check().returncode, 0)

    def test_per_commit_tier_required_not_only_last(self):
        self.change("src/auth/session.py", "a", "Tier 2")
        self.change("src/widgets.py", "b", "Tier 1")
        self.assertNotEqual(self.check().returncode, 0)

    def test_empty_candidate_does_not_pass(self):
        self.assertNotEqual(self.check(self.base).returncode, 0)

    def test_checker_itself_is_high_risk(self):
        self.change("tools/playbook/risk_tier.py", "pass", "Tier 3")
        self.assertNotEqual(self.check().returncode, 0)

    def test_stale_base_is_not_an_unnecessary_blocker(self):
        self.git("checkout", "-q", "-b", "feature", self.base)
        feature = self.change("src/new.py", "code", "Tier 2")
        self.git("checkout", "-q", "main")
        new_base = self.change("docs/latest.md", "latest", "Tier 3")
        r = self.check(head=feature, base=new_base)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('"fork"', r.stdout)

    def test_rename_sensitive_file_into_docs_is_still_tier1(self):
        self.change("src/auth/session.py", "secret code", "Tier 1")
        self.base = self.git("rev-parse", "HEAD").strip()
        (self.repo / "docs").mkdir()
        self.git("mv", "src/auth/session.py", "docs/notes.md")
        self.git("commit", "-qm", "rename misleadingly\n\nTier 3")
        self.assertNotEqual(self.check().returncode, 0)

    def test_common_sensitive_filenames_are_tier1(self):
        for path in ("src/auth.ts", "src/payments.ts", "src/session.py", "src/rbac.dart"):
            with self.subTest(path=path):
                self.change(path, "security-significant change", "Tier 2")
                self.assertNotEqual(self.check().returncode, 0)
                self.base = self.git("rev-parse", "HEAD").strip()

    def test_deployment_security_files_are_tier1(self):
        for path in ("Dockerfile", "fly.toml", "render.yaml", "infra/main.tf", "ios/Runner/Runner.entitlements", "android/app/build.gradle.kts"):
            with self.subTest(path=path):
                self.change(path, "deployment-affecting change", "Tier 2")
                self.assertNotEqual(self.check().returncode, 0)
                self.base = self.git("rev-parse", "HEAD").strip()

    def test_docs_fast_lane_still_works_with_expanded_risk_patterns(self):
        self.change("docs/ordinary-user-guide.md", "Updated help", "Tier 3")
        self.assertEqual(self.check().returncode, 0)

    def test_root_security_dir_requires_tier1(self):
        self.change("auth/session.py", "danger", "Tier 2")
        self.assertNotEqual(self.check().returncode, 0)

    def test_merge_only_security_change_with_unrelated_tier1_cannot_pass(self):
        # Regression: a merge commit adds a Tier-1
        # modification that has no own declaration, hiding behind an earlier
        # unrelated Tier-1 commit in the same branch.
        self.git("checkout", "-q", "-b", "feature", self.base)
        self.change("infra/benign.txt", "safe", "Tier 1")
        self.change("src/widgets.py", "routine", "Tier 2")
        self.git("checkout", "-q", "main")
        self.change("docs/start.md", "docs", "Tier 3")
        self.git("checkout", "-q", "feature")
        self.git("merge", "--no-commit", "main")
        f = self.repo / "src" / "auth" / "session.py"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text("security mutation introduced solely in merge\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "manual merge missing tier declaration")
        r = self.check()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("Tier", r.stderr)

    def test_manual_merge_can_pass_with_proper_own_tier(self):
        self.git("checkout", "-q", "-b", "feature", self.base)
        self.change("src/widgets.py", "routine", "Tier 2")
        self.git("checkout", "-q", "main")
        self.change("docs/start.md", "docs", "Tier 3")
        self.git("checkout", "-q", "feature")
        self.git("merge", "--no-commit", "main")
        self.git("commit", "-qm", "manual merge with recorded risk\n\nTier 3")
        self.assertEqual(self.check().returncode, 0)

    def test_generated_merge_group_does_not_require_synthetic_tier_line(self):
        self.git("checkout", "-q", "-b", "feature", self.base)
        feature = self.change("src/widgets.py", "routine", "Tier 2")
        self.assertEqual(self.check(head=feature).returncode, 0)
        self.git("checkout", "-q", "main")
        group_base = self.git("rev-parse", "HEAD").strip()
        self.git("merge", "--no-ff", "-m", "auto-generated merge, no Tier line", "feature")
        head = self.git("rev-parse", "HEAD").strip()
        # A normal PR may not submit undeclared authored merges.
        self.assertNotEqual(self.check(head=head, base=group_base).returncode, 0)
        # Only the independently trusted GitHub merge_group workflow sets mode.
        r = self.check(head=head, base=group_base, mode="merge_group")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["synthetic_merges_skipped"], 1)

    def test_merge_group_mode_rejects_stale_target_base(self):
        self.git("checkout", "-q", "-b", "feature", self.base)
        feature = self.change("src/widgets.py", "routine", "Tier 2")
        self.git("checkout", "-q", "main")
        new_base = self.change("docs/latest.md", "latest", "Tier 3")
        r = self.check(head=feature, base=new_base, mode="merge_group")
        self.assertNotEqual(r.returncode, 0)



if __name__ == "__main__":
    unittest.main()
