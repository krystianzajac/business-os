"""Checks of the code health playbook's own wording, each with a negative control.

Text checks prove what the pages say, never that the rules work. Every rule here has a mutation that must be rejected."""
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CH = "playbooks/code-health"


def read(root: Path, rel: str) -> str:
    return (root / rel).read_text(encoding="utf-8")


def front_matter_problems(text: str) -> list[str]:
    """A line `key: value` whose unquoted value holds ': ' is read by a YAML parser as a second mapping."""
    m = re.match(r"---\n(.*?\n)---\n", text, re.S)
    if not m:
        return ["no front matter"]
    out = []
    for line in m.group(1).splitlines():
        k, _, v = line.partition(": ")
        v = v.strip()
        if not v:
            out.append(f"{k}: empty")
        elif v[0] in "\"'":
            if v[-1] != v[0] or len(v) < 2 or v[0] in v[1:-1].replace("\\" + v[0], ""):
                out.append(f"{k}: bad quoting")
        elif ": " in v or " #" in v:
            out.append(f"{k}: unquoted value holds ': '")
    return out


def check(root: Path) -> list[str]:
    p: list[str] = []
    c = lambda name: read(root, f"{CH}/{name}")
    allmd = {f.relative_to(root).as_posix(): f.read_text(encoding="utf-8") for f in (root / CH).rglob("*.md")}
    # 1 author and merger are separate
    for name, text in allmd.items():
        if re.search(r"(?i)the steward (?:may )?merges?\b|steward only if|merge right|holds the merge", text):
            p.append(f"self-merge: {name} lets the steward merge")
    r03 = c("ROUTES/R03_FIX_LANE.md")
    for need in ("A different identity merges", "never merges its own pull request", "the merger would be the author"):
        if need not in r03:
            p.append(f"self-merge: R03 lacks '{need}'")
    if "not the steward's" not in c("DEPLOYMENT.md"):
        p.append("self-merge: DEPLOYMENT phase 4 does not name a merger other than the steward")
    if "never merges work it authored" not in c("AGENTS/code-steward.md"):
        p.append("self-merge: the steward role does not forbid merging its own work")
    # 2 tests stay unchanged
    for need in ("no test file and no test gate edited", "test file or test gate would have to change"):
        if need not in r03:
            p.append(f"test-edit: R03 lacks '{need}'")
    if "behaviour under test is unchanged" in c("ROUTES/R06_REGRESSION_HEALTH.md") or "Route every edit to a test file" not in c("ROUTES/R06_REGRESSION_HEALTH.md"):
        p.append("test-edit: R06 lets a test edit through the fix lane")
    if "never edits a test file" not in c("CORE_RULES.md"):
        p.append("test-edit: core rule 10 does not forbid test edits")
    # 3 scan scope and secret handling
    rules = c("CORE_RULES.md")
    if "PROHIBITED" not in rules.split("**7.**")[1].split("**8.**")[0] or "without the owner's recorded approval" in rules:
        p.append("scan-scope: rule 7 allows a third-party scan on approval")
    r02 = c("ROUTES/R02_SCANS_AND_TRIAGE.md")
    if "PROHIBITED" not in r02 or re.search(r"any scan of a system the business does not own\.", r02):
        p.append("scan-scope: R02 leaves a third-party scan to a person")
    if re.search(r"(?i)original (scanner )?output", "\n".join(allmd.values())):
        p.append("secret-handling: a page asks for original scanner output")
    for need in ("Read only redacted output", "stop reading it, keep nothing"):
        if need not in r02:
            p.append(f"secret-handling: R02 lacks '{need}'")
    if "redacted scanner record" not in c("START_HERE.md"):
        p.append("secret-handling: START_HERE still reads raw scanner output")
    if "never held for a challenge" not in rules or "at once, unchallenged" not in c("ROUTES/R07_WHOLE_ESTATE_REVIEW.md"):
        p.append("urgent-escalation: an exposure can wait for a challenge or a second model")
    # 4 one accountable owner for a vulnerability, and deployed-version closure
    for name in ("ROUTES/R02_SCANS_AND_TRIAGE.md", "ROUTES/R04_ROUTE_LANE.md", "MASTER_PLAYBOOK.md"):
        if "security owner" not in c(name):
            p.append(f"security-owner: {name} does not name the security owner")
    for name in ("CORE_RULES.md", "ROUTES/R03_FIX_LANE.md", "ROUTES/R04_ROUTE_LANE.md"):
        if "deployed version" not in c(name):
            p.append(f"deployed-version: {name} lets a default-branch rescan close the finding")
    if "the steward's own severity" in c("ROUTES/R04_ROUTE_LANE.md") or "dispute about a vulnerability" not in c("ROUTES/R04_ROUTE_LANE.md"):
        p.append("security-owner: R04 leaves a vulnerability dispute to the Foreman")
    # 5 risk approval carries a challenge and a dated human decision
    if "challenges the draft" not in r02 or "the approver and the date" not in r02:
        p.append("risk-approval: R02 goes straight to the human")
    reg = c("FORMS/FINDINGS_REGISTER.md")
    for need in ("Approved by", "Date approved", "Devil's advocate challenge", "Risk owner"):
        if need not in reg:
            p.append(f"risk-approval: the register lacks '{need}'")
    row = [l for l in reg.splitlines() if l.startswith("| F-003 | core agent")]
    if not row or any(not x.strip() for x in row[0].strip("|").split("|")):
        p.append("risk-approval: the accepted example has no approver or date")
    # 6 role front matter parses
    for name, text in allmd.items():
        if re.fullmatch(rf"{CH}/AGENTS/(?!README|human-roles)[^/]+\.md", name):
            p += [f"role-yaml: {name}: {e}" for e in front_matter_problems(text)]
    # 7 status claims
    readme = read(root, "README.md")
    registry = json.loads(read(root, "packages.json"))["packages"]
    if any(x["id"] == "code-health" and x["status"] != "candidate" for x in registry):
        if f"({CH}/START_HERE.md)" not in readme or "candidates/code-health" in readme:
            p.append("status: the root README does not list the playbook, or still calls it a candidate")
    ci = c("CONTROL_AND_INTERFACES.md")
    if "because the host enforces it" in ci or "SPECIFIED only" not in ci or "denied attempt" not in ci:
        p.append("status: the control boundary claims host enforcement that nothing has observed")
    # disclosure: no page tells how it was written or reviewed
    told = re.compile(r"(?i)\b(?:was|were|been) (?:written|drafted|authored|generated|reviewed) by\b|\b(?:last|earlier|previous) (?:review|round)\b|\boutline\b")
    for name, text in {**allmd, "KNOWN_LIMITS.md": read(root, "KNOWN_LIMITS.md"), "README.md": read(root, "README.md")}.items():
        if told.search(text):
            p.append(f"disclosure: {name} recounts how it was written or reviewed")
    # 8 the fix log, conflicts, routed task, closure and acceptance scenarios agree with the routes
    log = c("FORMS/FIX_LOG.md")
    if re.search(r"(?i)\[[^\]]*steward[^\]]*\]", log.replace("never the steward", "")) or "separate merger identity" not in log or "The merger is not the steward" not in log:
        p.append("fix-log-merger: the fix log offers the steward as merger")
    conflicts = c("CONTROL_AND_INTERFACES.md").split("## Who decides conflicts")[1]
    if "severity or deadline of a vulnerability goes to the security owner" not in conflicts or re.search(r"about severity goes to the Foreman", conflicts) or "only the scheduling of other work" not in conflicts:
        p.append("conflict-owner: a vulnerability dispute goes to the Foreman")
    task = c("FORMS/ROUTED_TASK.md")
    if "Security owner's decision" not in task or "only where the security owner set none" not in task:
        p.append("routed-deadline: the routed task takes its deadline from the profile")
    if "release record" not in task.split("## Worked example")[1].split("## Quality checklist")[0]:
        p.append("routed-closure: the worked example has no release record")
    route_path = [l for l in c("MASTER_PLAYBOOK.md").splitlines() if l.startswith("Main chain:")]
    if not route_path or "deployed-version check in R04" not in route_path[0].split("Route:")[1].split("Accept:")[0]:
        p.append("deployed-version: the routed path closes a vulnerability on a rescan")
    a = [l for l in c("VALIDATION.md").splitlines() if re.match(r"\| A\d+ \|[^|]*no second model", l)]
    urgent = [l for l in a if "exposed secret" in l and "at once" in l]
    ordinary = [l for l in a if "ordinary" in l and "at once" not in l]
    if len(a) < 2 or not urgent or not ordinary:
        p.append("validation-a11: the second-model scenario has one outcome for urgent and ordinary findings")
    # 9 required checks are read from the workflow as well as the host, and a host setting has its own outcome
    master, r01, r03 = c("MASTER_PLAYBOOK.md"), c("ROUTES/R01_ESTATE_INVENTORY.md"), c("ROUTES/R03_FIX_LANE.md")
    for need in ("still blocks if a required job depends on it and fails when the check fails, is skipped or is cancelled", "a required job that is merely skipped does not block",
                 "the merge verdict succeeds only when the scan succeeded", "failed, skipped and cancelled each hold the merge"):
        if need not in master:
            p.append(f"required-check: the severity rules lack '{need}'")
    if "tied to no source app is an inventory finding" not in master or re.search(r"anyone able to post a status satisfies|counts as optional", master):
        p.append("source-app: the severity rules misstate what a required check with no source app is")
    if "Read the workflow as well as the host setting" not in r01 or "false gap" not in r01:
        p.append("required-check: R01 reads the host setting alone")
    if "with its source app" not in r01 or "tied to no source app" not in r01:
        p.append("source-app: R01 does not record the source app of a required check")
    if "one of four" not in r02 or "owner action on a host setting" not in r02 or "the steward cannot change settings" not in r02:
        p.append("owner-action: R02 has no fourth outcome for a host setting")
    r04 = c("ROUTES/R04_ROUTE_LANE.md")
    for need in ("triaged as route or owner action", "(for a host setting, the human owner).", "the wanted value, the due date and the read-back", "(for a host setting, the human owner), and record", "the setting read again from the host", "(for a host setting, the human owner), due on the task's date"):
        if need not in r04:
            p.append(f"owner-action: R04 lacks '{need}'")
    if "a due date -> daily follow-up -> the owner changes the setting -> read back from the host" not in master:
        p.append("owner-action: the main chain lacks the owner path")
    if "a same-named status from another source must also pass" not in c("MASTER_PLAYBOOK.md"):
        p.append("same-named-status: the master playbook lacks it")
    if "owner action on a host setting (R04, to the human owner: the steward cannot change settings)" not in c("ROUTES/R02_SCANS_AND_TRIAGE.md"):
        p.append("owner-action-r02: R02 does not send a host setting to the human owner")
    if "the merge verdict succeeds" in c("CHANGELOG.md"):
        p.append("changelog-repeats-rule: state the merge-verdict rule once, in the master playbook")
    if "[fix, route, owner action, accept]" not in reg or "Triage: fix, route, owner action or accept" not in reg or "owner action on a host setting" not in c("MASTER_PLAYBOOK.md") or "host setting the task goes to the human owner" not in r04:
        p.append("owner-action: the register, the main chain or R04 does not carry the fourth outcome")
    if "A test gate is any workflow" not in r03 or ".github/workflows/*" not in r03 or "action pin bump there is a gate change" not in r03 or "configuration file (such as a scanner's)" not in r03:
        p.append("test-gate: R03 does not define a test gate")
    if "an edit to a test file or test gate (R03 defines the gate, including a scanner's configuration file)" not in r04:
        p.append("test-gate: R04 does not route an edit to a test gate")
    if "All refs" not in r02 or "its pass line means history, files and the planted control were covered" not in r02:
        p.append("scan-refs: R02 lacks the all-refs row or the self-checking script")
    if "cleared as a false positive only by the security owner, with evidence that the example is inert, never by the steward" not in r02:
        p.append("false-positive: R02 lets someone other than the security owner clear a hit, or clears it without evidence")
    if "NOT RUN with the reason" not in master:
        p.append("dry-run: the dry run has no way out when no update exists")
    if "Unknown version" not in c("ROUTES/R05_SHARED_BASE_REPOSITORIES.md"):
        p.append("shared-base: R05 routes an unversioned mention")
    if "one at a time" not in c("ROUTES/R06_REGRESSION_HEALTH.md") or "free disk space" not in c("ROUTES/R06_REGRESSION_HEALTH.md"):
        p.append("suite-run: R06 does not say how to run suites")
    if "cannot call a different model returns the record, unchallenged" not in c("ROUTES/R07_WHOLE_ESTATE_REVIEW.md"):
        p.append("no-second-model: R07 does not stop a helper that has no second model")
    if "NOT RUN, not drafted on paper" not in c("START_HERE.md"):
        p.append("small-estate: START_HERE lets unrun routes be filled on paper")
    return p


class Fixture(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="code-health-"))
        self.addCleanup(shutil.rmtree, self.tmp)
        shutil.copytree(ROOT / CH, self.tmp / CH)
        for f in ("README.md", "KNOWN_LIMITS.md", "packages.json"):
            shutil.copy2(ROOT / f, self.tmp / f)

    def mutate(self, rel: str, old: str, new: str, fresh: bool = False) -> list[str]:
        if fresh:
            self.setUp()
        f = self.tmp / rel
        text = f.read_text(encoding="utf-8")
        self.assertIn(old, text, f"the mutation target is gone from {rel}")
        f.write_text(text.replace(old, new), encoding="utf-8")
        return check(self.tmp)

    def assertRejected(self, problems: list[str], tag: str):
        self.assertTrue(any(x.startswith(tag) for x in problems), f"{tag} not reported: {problems}")


class CodeHealth(Fixture):
    def test_the_playbook_passes_its_own_checks(self):
        self.assertEqual(check(ROOT), [])

    def test_a_steward_that_merges_its_own_pull_request_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/ROUTES/R03_FIX_LANE.md", "A different identity merges:", "The steward merges, only if the owner allows it:"), "self-merge")

    def test_a_fix_lane_without_a_stop_on_self_merge_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/ROUTES/R03_FIX_LANE.md", "the merger would be the author", "nothing"), "self-merge")

    def test_a_phase_four_that_lets_the_steward_merge_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/DEPLOYMENT.md", "not the steward's", "the steward's"), "self-merge")

    def test_a_flaky_test_edit_through_the_fix_lane_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/ROUTES/R06_REGRESSION_HEALTH.md", "Route every edit to a test file or a test gate to the owning project (R04).", "Repair a flaky test in the fix lane if the behaviour under test is unchanged."), "test-edit")

    def test_a_fix_lane_that_allows_test_edits_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/ROUTES/R03_FIX_LANE.md", "no test file and no test gate edited", "tests may be adjusted"), "test-edit")

    def test_a_core_rule_that_allows_test_edits_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/CORE_RULES.md", "never edits a test file or a test gate", "may edit a test"), "test-edit")

    def test_a_third_party_scan_on_owner_approval_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/CORE_RULES.md", "is PROHIBITED for this playbook", "needs the owner's recorded approval"), "scan-scope")

    def test_a_route_that_leaves_a_third_party_scan_to_a_person_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/ROUTES/R02_SCANS_AND_TRIAGE.md", "it is PROHIBITED for this route", "any scan of a system the business does not own."), "scan-scope")

    def test_keeping_original_scanner_output_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/ROUTES/R02_SCANS_AND_TRIAGE.md", "Read only redacted output", "Keep the original output"), "secret-handling")

    def test_reading_raw_scanner_output_in_start_here_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/START_HERE.md", "redacted scanner record", "original scanner output"), "secret-handling")

    def test_an_exposure_held_for_a_challenge_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/ROUTES/R07_WHOLE_ESTATE_REVIEW.md", "at once, unchallenged", "after the challenge"), "urgent-escalation")

    def test_a_vulnerability_with_no_security_owner_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/ROUTES/R04_ROUTE_LANE.md", "security owner", "steward"), "security-owner")

    def test_a_default_branch_rescan_that_closes_a_deployed_vulnerability_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/ROUTES/R03_FIX_LANE.md", "deployed version", "default branch"), "deployed-version")

    def test_an_accepted_risk_without_a_challenge_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/ROUTES/R02_SCANS_AND_TRIAGE.md", "The devil's advocate challenges the draft", "The draft goes on"), "risk-approval")

    def test_an_accepted_example_without_an_approver_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/FORMS/FINDINGS_REGISTER.md", "| the human owner (fictional) | 2026-01-05 |", "|  |  |"), "risk-approval")

    def test_a_register_without_an_approver_column_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/FORMS/FINDINGS_REGISTER.md", "Approved by", "Owner"), "risk-approval")

    def test_a_role_description_with_an_unquoted_colon_is_rejected(self):
        steward = f"{CH}/AGENTS/code-steward.md"
        problems = self.mutate(steward, 'description: "Owns the', "description: Owns the")
        self.assertRejected(problems, "role-yaml")

    def test_every_role_file_has_valid_front_matter(self):
        for f in sorted((ROOT / CH / "AGENTS").glob("*.md")):
            if f.name not in ("README.md", "human-roles.md"):
                with self.subTest(file=f.name):
                    self.assertEqual(front_matter_problems(f.read_text(encoding="utf-8")), [])

    def test_the_front_matter_check_rejects_the_reported_line(self):
        text = "---\nname: x\ndescription: Owns the record: inventory, scans.\ntools: Read\n---\n"
        self.assertEqual(front_matter_problems(text), ["description: unquoted value holds ': '"])
        self.assertEqual(front_matter_problems(text.replace("Owns the record: inventory, scans.", '"Owns the record: inventory, scans."')), [])

    def test_a_root_readme_that_still_calls_the_playbook_a_candidate_is_rejected(self):
        self.assertRejected(self.mutate("README.md", "(playbooks/code-health/START_HERE.md)", "(candidates/code-health/START_HERE.md)"), "status")

    def test_a_control_boundary_that_claims_unobserved_enforcement_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/CONTROL_AND_INTERFACES.md", "and the host must be configured so that they cannot", "because the host enforces it"), "status")

    def test_a_page_that_recounts_how_it_was_written_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/REVIEW.md", "It has been checked only by", "This text was drafted by a script during a quiet weekend and has been checked only by"), "disclosure")

    def test_the_root_known_limits_that_repeats_a_review_history_is_rejected(self):
        self.assertRejected(self.mutate("KNOWN_LIMITS.md", "The limits of the nine department playbooks:", "The previous review round found gaps. The limits of the nine department playbooks:"), "disclosure")

    def test_a_fix_log_that_offers_the_steward_as_merger_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/FORMS/FIX_LOG.md", "merger: a person, the owning project or the separate merger identity of R03; never the steward, and date", "person or steward, date"), "fix-log-merger")

    def test_a_fix_log_without_the_merger_check_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/FORMS/FIX_LOG.md", "The merger is not the steward", "Merged"), "fix-log-merger")

    def test_a_vulnerability_dispute_sent_to_the_foreman_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/CONTROL_AND_INTERFACES.md", "about the severity or deadline of a vulnerability goes to the security owner", "about severity goes to the Foreman"), "conflict-owner")

    def test_a_foreman_who_settles_more_than_scheduling_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/CONTROL_AND_INTERFACES.md", "only the scheduling of other work", "everything else"), "conflict-owner")

    def test_a_routed_task_that_ignores_the_security_owner_deadline_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/FORMS/ROUTED_TASK.md", "only where the security owner set none", "always"), "routed-deadline")

    def test_a_routed_task_without_the_security_owner_decision_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/FORMS/ROUTED_TASK.md", "Security owner's decision", "Note"), "routed-deadline")

    def test_a_routed_example_without_a_release_record_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/FORMS/ROUTED_TASK.md", "release record", "tracker"), "routed-closure")

    def test_a_routed_path_that_closes_a_vulnerability_on_a_rescan_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/MASTER_PLAYBOOK.md", "the deployed-version check in R04 against the release record", "nothing more"), "deployed-version")

    def test_one_outcome_for_urgent_and_ordinary_findings_without_a_second_model_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/VALIDATION.md", "It is warned to the human owner at once, unchallenged; only the ordinary findings wait for the challenge", "Nothing is acted on"), "validation-a11")

    def test_a_missing_urgent_scenario_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/VALIDATION.md", "an exposed secret, active exploitation or a suspected compromise", "a finding"), "validation-a11")

    def test_a_workflow_blind_inventory_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/ROUTES/R01_ESTATE_INVENTORY.md", "Read the workflow as well as the host setting", "Read the host setting"), "required-check")

    def test_an_inventory_that_ignores_the_false_gap_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/ROUTES/R01_ESTATE_INVENTORY.md", "false gap", "gap"), "required-check")

    def test_a_check_that_blocks_through_a_required_job_reversed_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/MASTER_PLAYBOOK.md", "still blocks if a required job depends on it", "never blocks, whatever depends on it"), "required-check")

    def test_a_required_job_that_is_skipped_but_blocks_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/MASTER_PLAYBOOK.md", "merely skipped does not block", "merely skipped blocks"), "required-check")

    def test_a_required_check_without_a_source_app_misstated_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/MASTER_PLAYBOOK.md", "tied to no source app is an inventory finding", "tied to no source app counts as optional"), "source-app")
        self.assertRejected(self.mutate(f"{CH}/MASTER_PLAYBOOK.md", "tied to no source app is an inventory finding, not a lower rating", "tied to no source app is an inventory finding: anyone able to post a status satisfies it", fresh=True), "source-app")

    def test_a_skipped_or_cancelled_scan_that_does_not_hold_the_merge_is_rejected(self):
        for old, new in (("is skipped or is cancelled", "is skipped"), ("failed, skipped and cancelled each hold the merge", "a failed scan holds the merge"),
                         ("the merge verdict succeeds only when the scan succeeded", "the dependent job fails when the scan fails")):
            with self.subTest(old=old):
                self.assertRejected(self.mutate(f"{CH}/MASTER_PLAYBOOK.md", old, new, fresh=True), "required-check")

    def test_an_owner_action_that_stays_with_the_project_is_rejected(self):
        r04 = f"{CH}/ROUTES/R04_ROUTE_LANE.md"
        for old, new in (("triaged as route or owner action", "triaged as route"), ("(for a host setting, the human owner).", "."),
                         ("the wanted value, the due date and the read-back", "the wanted value and the read-back"), ("(for a host setting, the human owner), and record", ", and record"),
                         ("the setting read again from the host", "a rescan"), ("(for a host setting, the human owner), due on", ", due on")):
            with self.subTest(old=old):
                self.assertRejected(self.mutate(r04, old, new, fresh=True), "owner-action")

    def test_a_main_chain_without_the_owner_path_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/MASTER_PLAYBOOK.md", "a due date -> daily follow-up -> the owner changes", "a due date -> the owner changes"), "owner-action")

    def test_a_hit_cleared_by_the_steward_or_without_evidence_is_rejected(self):
        r02 = f"{CH}/ROUTES/R02_SCANS_AND_TRIAGE.md"
        for old, new in (("only by the security owner", "only by the steward"), ("only by the security owner, with evidence that the example is inert, never by the steward", "by the steward, who confirms the example is inert"),
                         ("with evidence that the example is inert", "on its say-so"), (", never by the steward", "")):
            with self.subTest(old=old):
                self.assertRejected(self.mutate(r02, old, new, fresh=True), "false-positive")

    def test_a_test_gate_without_configuration_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/ROUTES/R03_FIX_LANE.md", "configuration file (such as a scanner's) ", ""), "test-gate")
        self.assertRejected(self.mutate(f"{CH}/ROUTES/R04_ROUTE_LANE.md", ", including a scanner's configuration file", "", fresh=True), "test-gate")

    def test_an_inventory_that_drops_the_source_app_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/ROUTES/R01_ESTATE_INVENTORY.md", "record each required check with its source app, and whether", "record each required check, and whether"), "source-app")

    def test_a_triage_without_the_fourth_outcome_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/ROUTES/R02_SCANS_AND_TRIAGE.md", "one of four", "one of three"), "owner-action")

    def test_a_host_setting_finding_sent_to_the_steward_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/ROUTES/R02_SCANS_AND_TRIAGE.md", "the steward cannot change settings", "the steward changes settings"), "owner-action")

    def test_a_register_without_the_fourth_outcome_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/FORMS/FINDINGS_REGISTER.md", "[fix, route, owner action, accept]", "[fix, route, accept]"), "owner-action")

    def test_a_routed_host_setting_that_stays_with_the_project_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/ROUTES/R04_ROUTE_LANE.md", "host setting the task goes to the human owner", "host setting the task goes to the project"), "owner-action")
        self.assertRejected(self.mutate(f"{CH}/ROUTES/R02_SCANS_AND_TRIAGE.md", "owner action on a host setting (R04, to the human owner", "owner action on a host setting (R04, to the project agent"), "owner-action-r02")
        self.assertRejected(self.mutate(f"{CH}/MASTER_PLAYBOOK.md", "a same-named status from another source must also pass", "a same-named status from another source need not pass"), "same-named-status")
        self.assertRejected(self.mutate(f"{CH}/CHANGELOG.md", "is stated once, in MASTER_PLAYBOOK.md", "is that the merge verdict succeeds when the scan fails"), "changelog-repeats-rule")

    def test_an_undefined_test_gate_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/ROUTES/R03_FIX_LANE.md", "A test gate is any workflow", "A test gate is any test"), "test-gate")

    def test_an_action_pin_bump_treated_as_a_fix_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/ROUTES/R03_FIX_LANE.md", "an action pin bump there is a gate change", "an action pin bump there is a fix"), "test-gate")

    def test_a_scan_of_the_default_history_only_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/ROUTES/R02_SCANS_AND_TRIAGE.md", "| All refs (git: the all-refs option)", "| The default branch"), "scan-refs")

    def test_a_self_checking_script_without_its_meaning_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/ROUTES/R02_SCANS_AND_TRIAGE.md", "its pass line means history, files and the planted control were covered", "it passes"), "scan-refs")

    def test_a_dry_run_with_no_way_out_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/MASTER_PLAYBOOK.md", "or record NOT RUN with the reason", "or wait"), "dry-run")

    def test_a_shared_base_that_routes_an_unversioned_mention_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/ROUTES/R05_SHARED_BASE_REPOSITORIES.md", "Unknown version: do not route", "a user: route it"), "shared-base")

    def test_a_suite_run_without_one_at_a_time_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/ROUTES/R06_REGRESSION_HEALTH.md", "one at a time", "in parallel"), "suite-run")

    def test_a_helper_with_no_second_model_that_carries_on_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/ROUTES/R07_WHOLE_ESTATE_REVIEW.md", "returns the record, unchallenged, to the steward and stops", "acts on the record"), "no-second-model")

    def test_a_small_estate_that_fills_routes_on_paper_is_rejected(self):
        self.assertRejected(self.mutate(f"{CH}/START_HERE.md", "NOT RUN, not drafted on paper", "drafted on paper"), "small-estate")

    def test_the_registry_names_the_repository_that_exists(self):
        for p in json.loads(read(ROOT, "packages.json"))["packages"]:
            self.assertEqual(p.get("repo"), "business-os", p["id"])

    def test_the_disclosure_check_catches_invented_retellings(self):
        for line in ("The notes were generated by a tool last night.", "A previous review round changed this.", "See the outline we used."):
            with self.subTest(line=line):
                self.assertRejected(self.mutate(f"{CH}/CHANGELOG.md", "Version 0.1.0-rc.1.", line + " Version 0.1.0-rc.1."), "disclosure")


class PackageCheck(unittest.TestCase):
    """The check the ZIP carries, run on a copy whose checksum list is rebuilt, so that only the content check can refuse it."""

    def run_check(self, change=None) -> subprocess.CompletedProcess:
        tmp = Path(tempfile.mkdtemp(prefix="code-health-check-"))
        self.addCleanup(shutil.rmtree, tmp)
        base = tmp / "package"
        shutil.copytree(ROOT / CH, base)
        if change:
            change(base)
            names = sorted(f.relative_to(base).as_posix() for f in base.rglob("*") if f.is_file() and f.name != "SHA256SUMS.txt")
            (base / "SHA256SUMS.txt").write_text("".join(f"{hashlib.sha256((base / n).read_bytes()).hexdigest()}  {n}\n" for n in names), encoding="utf-8")
        node = shutil.which("node")
        self.assertIsNotNone(node, "Node.js runs the package check; its absence is a failure, not a skip")
        return subprocess.run([node, str(base / "check-package.js")], capture_output=True, text=True, timeout=60)

    @staticmethod
    def edit(rel: str, old: str, new: str):
        def change(base: Path) -> None:
            text = (base / rel).read_text(encoding="utf-8")
            assert old in text, f"the mutation target is gone from {rel}"
            (base / rel).write_text(text.replace(old, new), encoding="utf-8")
        return change

    def test_the_package_passes(self):
        r = self.run_check()
        self.assertEqual(r.returncode, 0, r.stderr[-600:])

    def test_a_broken_package_is_refused(self):
        for why, change in (
            ("route without its file", lambda b: (b / "ROUTES/R05_SHARED_BASE_REPOSITORIES.md").unlink()),
            ("unsafe starting mode", self.edit("ROUTES.md", "| DISABLED |", "| CONTROLLED_AUTONOMOUS |")),
            ("names a missing form", lambda b: (b / "FORMS/FIX_LOG.md").unlink()),
            ("not in AGENTS/README.md", self.edit("ROUTES.md", "with the fix reviewer", "with the release manager")),
            ("missing role file", lambda b: (b / "AGENTS/fix-reviewer.md").unlink()),
            ("broken link", self.edit("START_HERE.md", "(COOKBOOK.md)", "(COOKERY.md)")),
        ):
            with self.subTest(why):
                r = self.run_check(change)
                self.assertNotEqual(r.returncode, 0)
                self.assertIn(why, r.stderr)


if __name__ == "__main__":
    unittest.main()
