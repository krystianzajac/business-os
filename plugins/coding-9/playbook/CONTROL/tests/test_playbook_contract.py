"""Static integration contracts for the distributable guidance.

These tests inspect the *wording*, not enforcement in a real project.
"""
import re
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]

def read(relative):
    return (ROOT / relative).read_text(encoding="utf-8")

ARTICLE = "https://github.com/resources/insights/2026-pricing-changes-for-github-actions"


def unapproved(text):
    """Every github.com address with an owner and a repository that is not on the short list. The punctuation around an address is not part of it."""
    found = [u.rstrip(".,;:!?*_'") for u in re.findall(r"https://github\.com/[^\s()<>\[\]\"`|]+", text)]
    return [u for u in found if u != ARTICLE and re.match(
        r"https://github\.com/(?!example/|owner/|actions/|openai/codex-plugin-cc\b|krystianzajac/business-os\b)[^/]+/[^/]+", u)]


class PlaybookContractTests(unittest.TestCase):
    def test_root_templates_are_separate_and_short(self):
        for fname in ("FORMS/AGENTS.md", "FORMS/CLAUDE.md"):
            data = read(fname)
            self.assertGreater(len(data), 300)
            self.assertLess(len(data.split()), 700)
        self.assertIn("One test", read("FORMS/AGENTS.md"))
        self.assertIn("AGENTS.md", read("FORMS/CLAUDE.md"))

    def test_provisioning_is_on_demand_and_company_scoped(self):
        x = read("BOOTSTRAP/PROJECT_LAUNCH.md")
        self.assertIn("one-time", x)
        self.assertIn("legal entity", x)
        self.assertIn("SERVICE_ACCESS.md", x)
        self.assertIn("MOBILE_DELIVERY.md", x)
        self.assertIn("restore drill", x)

    def test_mobile_default_and_delivery_proof(self):
        x = read("BOOTSTRAP/TECHNOLOGY_DEFAULTS.md")
        y = read("BOOTSTRAP/MOBILE_DELIVERY.md")
        self.assertIn("Flutter", x)
        self.assertIn("exception", x.lower())
        for q in ("Xcode", "TestFlight", "Android", "signing", "unattended", "App Store Connect"):
            self.assertIn(q, y)
        self.assertIn("FLUTTER_APP_PROFILE.md", y)

    def test_root_start_references_valid_resources(self):
        x = read("START_HERE.md")
        for f in ("FORMS/AGENTS.md", "FORMS/CLAUDE.md", "BOOTSTRAP/PROJECT_LAUNCH.md", "OPERATIONS/LESSONS_AND_IMPROVEMENT.md"):
            self.assertIn(f, x)
            self.assertTrue((ROOT / f).is_file(), f)
        start_version = re.search(r"playbook v(\d+\.\d+\.\d+)", x, re.I)       # MAJOR.MINOR.PATCH in full since 6.12.0
        core_version = re.search(r"playbook v(\d+\.\d+\.\d+)", read("MASTER_PLAYBOOK.md"), re.I)   # CORE_RULES.md has the template's fixed title, so the master playbook carries the version
        self.assertIsNotNone(start_version)
        self.assertIsNotNone(core_version)
        self.assertEqual(start_version.group(1), core_version.group(1))

    def test_lessons_are_bounded_and_not_self_authorising(self):
        x = read("OPERATIONS/LESSONS_AND_IMPROVEMENT.md")
        for q in ("weekly", "monthly", "Devil's Advocate", "baseline", "revert", "protected", "company"):
            self.assertIn(q.lower(), x.lower())
        self.assertIn("time/cost/attempt limit", x)
        self.assertIn("not a new project manager", x)

    def test_core_rules_have_unique_increasing_numbers(self):
        x = read("CORE_RULES.md")
        keys = [int(n) for n in re.findall(r"(?m)^(\d+)\. \*\*", x)]
        self.assertEqual(keys, list(range(1, len(keys)+1)))
        self.assertIn("Lessons learnt", x)
        self.assertLess(len(x.split()), 1000)

    def test_security_lifecycle_is_both_pre_and_post_release(self):
        x = read("SECURITY/CONTINUOUS_SECURITY.md")
        for q in ("Every PR", "After deployment", "daily", "weekly", "known-exploited", "T1", "NOT installed", "IoT", "protected"):
            self.assertIn(q.lower(), x.lower())
        self.assertIn("SECURITY/CONTINUOUS_SECURITY.md", read("MASTER_PLAYBOOK.md"))
        self.assertIn("scheduled_vulnerability_monitor", read("FORMS/PROJECT_SETUP_RECORD.json"))

    def test_security_monitor_is_not_mistaken_for_a_trusted_scan(self):
        x = read("CONTROL/scripts/security_probe.py")
        self.assertIn("self_attested_only", x)
        self.assertIn("NOT a scanner", x)
        self.assertIn("SECURITY_PROFILE.md", read("SECURITY/CONTINUOUS_SECURITY.md"))
        self.assertIn("osv-scanner scan source", read("SECURITY/SETUP_RECIPES.md"))

    def test_no_spec_kit_dependency_or_parallel_tracker(self):
        x = read("MASTER_PLAYBOOK.md") + read("START_HERE.md")
        self.assertNotIn("npx specify", x)
        self.assertIn("no duplicate", read("START_HERE.md").lower() + read("BOOTSTRAP/PROJECT_LAUNCH.md").lower())

    def test_cost_and_release_controls_remain_explicit(self):
        x = read("MASTER_PLAYBOOK.md")
        for q in ("T1", "T2", "T3", "protected", "spending", "risk_tier.py", "cost_probe.py", "Devil's Advocate"):
            self.assertIn(q.lower(), x.lower())
        self.assertIn("NOT SUPPLIED", x)
        self.assertIn("timeout-minutes:", read("CONTROL/examples/playbook-tier.yml"))

    def test_setup_probe_is_not_self_protecting(self):
        x = read("CONTROL/scripts/bootstrap_probe.py")
        self.assertIn("self_attested_only", x)
        self.assertIn("NOT an authorisation gate", x)

    def test_public_package_does_not_embed_unapproved_private_repo_urls(self):
        # A generic URL to an organisation's own approved repo can appear in a
        # deployed project's instructions, but no private URL is shipped here.
        # One exception is this playbook's own public source, named by the credit line and NOTICE.md (v6.12.0).
        # One exact address, ARTICLE, is GitHub's own pricing article, not a repository (v7.0.0).
        for p in ROOT.rglob("*.md"):
            if p.name == "test_playbook_contract.py":
                continue
            data = p.read_text(encoding="utf-8")
            self.assertEqual(unapproved(data), [], p.as_posix())

    def test_the_one_article_is_allowed_in_any_sentence_and_nothing_near_it_is(self):
        for text in ("see %s; then", "see %s.", "[pricing](%s)", "<%s>", "(%s), and", "%s"):
            self.assertEqual(unapproved(text % ARTICLE), [], text)
        for other in (ARTICLE + "-2", ARTICLE + "/more", ARTICLE.replace("2026", "2027"), "https://github.com/resources/insights", "https://github.com/some-team/private-repo"):
            for text in ("see %s; then", "[pricing](%s)"):
                self.assertEqual(unapproved(text % other), [other], text)

if __name__ == "__main__":
    unittest.main()
