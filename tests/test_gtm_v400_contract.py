"""GTM 4.0.0: the text rules that the review of the move onto the shared templates asked for. Each rule has a function that
reads a copy of the package and lists what is wrong, and a test that it passes on the real package and fails on a copy
with the text taken out. This proves wording is present, not that an agent follows it.

Run: python3 -I -m unittest discover -s tests -p test_gtm_v400_contract.py
"""
import re
import shutil
import tempfile
import unittest
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent / "playbooks" / "gtm"
ROLES = sorted(p.name for p in (PKG / "AGENTS").glob("*.md") if p.name != "README.md")


def read(root, rel):
    return (root / rel).read_text(encoding="utf-8")


def board_update(root):
    t = read(root, "MASTER_PLAYBOOK.md")
    block = t.split("## Safe action protocol", 1)[1].split("\n## ", 1)[0]
    errs = []
    if re.search(r"(?i)updates? to the team's own board (and|are not)[^.]*never held", block):
        errs.append("the board exemption has no condition")
    if "no material downstream effect" not in block or "A46" not in block:
        errs.append("a board update with a downstream effect is not tied to the usual checks (A46)")
    return errs


def urgent_routes(root):
    r, core = read(root, "AGENTS/README.md"), read(root, "CORE_RULES.md")
    errs = []
    for duty in ("danger to a person", "suspected fraud or theft", "security or cyber exposure", "exposed secret", "abnormal spend",
                 "statutory or legal deadline", "legal hold", "payroll cut-off", "data-rights request"):
        usual = [l for l in r.splitlines() if l.startswith("|") and duty in l.lower() and "receives these urgent warnings first" in l.lower()]
        fallback = [l for l in r.splitlines() if l.startswith("|") and duty in l.lower() and "may be, the person concerned" in l]
        if not usual:
            errs.append(f"no usual recipient for {duty}")
        if not fallback:
            errs.append(f"no confidential fallback for {duty}")
    if "Absent and involved are different" not in r or "takes precedence over the deputy" not in r:
        errs.append("absent and involved are not separated, or the confidential route has no precedence")
    if "WARNING_UNACKNOWLEDGED" not in r:
        errs.append("no end state for an unacknowledged warning")
    rule = re.search(r"- \*\*25\.\*\*[^\n]*", core).group(0)
    if "confidential fallback" not in rule or "precedence" not in rule or "may be, the person concerned" not in rule:
        errs.append("rule 25 does not give the confidential route precedence")
    return errs


def deposit(root):
    r = read(root, "AGENTS/README.md")
    errs = []
    if "protected_findings_guard.py" not in r or "--check-folder" not in r or ".playbook/reviews/protected-findings" not in r:
        errs.append("the deposit has no guard or installation check")
    for role in ("devils-advocate", "verifier"):
        head = read(root, f"AGENTS/{role}.md").split("\n---\n", 1)[0]
        if not re.search(r"(?m)^tools:.*\bWrite\b", head) or "protected_findings_guard.py" not in head or f'"{role}"' not in head:
            errs.append(f"{role} may not write there through the guard")
    for role in ROLES:
        if role in ("devils-advocate.md", "verifier.md"):
            continue
        head = read(root, f"AGENTS/{role}").split("\n---\n", 1)[0]
        if "protected_findings_guard" in head:
            errs.append(f"{role} has the deposit hook")
    return errs


def role_duties(root):
    errs = []
    for role in ROLES:
        t = read(root, f"AGENTS/{role}")
        if not re.search(r"When you take on work, check its scope and dependencies and take the task lease", t):
            errs.append(f"{role}: no scope and dependency check when taking on work")
    da = read(root, "AGENTS/devils-advocate.md")
    for need, why in (("keep the lease and state current", "lease and state duty"), ("FORMS/RECORDS.md", "records-form handover"),
                      ("whether external or internal", "challenge of internal new work")):
        if need not in da:
            errs.append(f"devils-advocate: no {why}")
    return errs


def first_hour(root):
    f, c = read(root, "BOOTSTRAP/FIRST_HOUR.md"), read(root, "CHANGELOG.md")
    errs = []
    rows = re.findall(r"(?m)^\| (\d+) \|", f)
    word = {"seven": 7, "eight": 8}
    said = re.search(r"Answer the (\w+) owner questions", c)
    if not said or word.get(said.group(1)) != len(rows):
        errs.append(f"the change log counts {said.group(1) if said else 'no'} owner questions, the page has {len(rows)}")
    row6 = next((l for l in f.splitlines() if l.startswith("| 6 |")), "")
    if not all(x in row6 for x in ("verified purpose", "approval", "reviewed service exception", "SHADOW")):
        errs.append("the service-message default drops a condition")
    if "(README.md)" in f or "(../AGENTS/README.md)" not in f:
        errs.append("a link to the people page does not leave BOOTSTRAP/")
    if "every working day" not in f or "pass on every urgent warning" not in f:
        errs.append("the carrier's duties or the daily inspection are missing from the checklist")
    for need in ("carrier", "independent person", "every working day", "protected_findings_guard.py"):
        if need not in c:
            errs.append(f"the upgrade section does not say {need}")
    return errs


def disclosure(root):
    errs = []
    for rel in ("REVIEW.md", "PRESERVATION.md", "VALIDATION.md", "CHANGELOG.md", "KNOWN_LIMITS.md"):
        t = read(root, rel)
        for bad in ("Codex", "who is also the author", "For the independent reviewer", "review requested", "the AI engineer who wrote", "findings were fixed by"):
            if bad in t:
                errs.append(f"{rel} recounts the review: '{bad}'")
    return errs


CHECKS = (board_update, urgent_routes, deposit, role_duties, first_hour, disclosure)


class Contract(unittest.TestCase):
    def copy(self):
        d = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, d)
        shutil.copytree(PKG, d / "gtm"); return d / "gtm"

    def edit(self, root, rel, a, b):
        p = root / rel; t = p.read_text(encoding="utf-8"); self.assertIn(a, t, (rel, a)); p.write_text(t.replace(a, b, 1), encoding="utf-8")

    def test_the_package_passes_every_check(self):
        for check in CHECKS:
            self.assertEqual(check(PKG), [], check.__name__)

    def test_a_board_update_with_a_downstream_effect_is_not_exempt(self):
        r = self.copy(); self.edit(r, "MASTER_PLAYBOOK.md", "An update to the team's own board is not one either when it has no material downstream effect.", "An update to the team's own board is never held by it.")
        self.assertTrue(board_update(r))

    def test_a_duty_with_no_confidential_fallback_fails(self):
        r = self.copy(); self.edit(r, "AGENTS/README.md", "| A payroll cut-off: the business deputy", "| A payroll run: the business deputy")
        self.assertIn("no confidential fallback for payroll cut-off", urgent_routes(r))

    def test_the_deputy_cannot_take_precedence_over_the_confidential_route(self):
        r = self.copy(); self.edit(r, "CORE_RULES.md", "that route takes precedence over the deputy", "go to the deputy")
        self.assertTrue(any("rule 25" in e for e in urgent_routes(r)))
        r = self.copy(); self.edit(r, "AGENTS/README.md", "**Absent and involved are different.**", "**Absent.**")
        self.assertTrue(urgent_routes(r))

    def test_no_end_state_for_an_unacknowledged_warning_fails(self):
        r = self.copy(); self.edit(r, "AGENTS/README.md", "`WARNING_UNACKNOWLEDGED`", "`DONE`")
        self.assertIn("no end state for an unacknowledged warning", urgent_routes(r))

    def test_a_role_without_the_guard_cannot_deposit_and_others_must_not_have_it(self):
        r = self.copy(); self.edit(r, "AGENTS/verifier.md", "tools: Read, Grep, Glob, Write", "tools: Read, Grep, Glob")
        self.assertTrue(any("verifier" in e for e in deposit(r)))
        r = self.copy(); self.edit(r, "AGENTS/devils-advocate.md", '"devils-advocate"\n', '"verifier"\n')
        self.assertTrue(any("devils-advocate" in e for e in deposit(r)))
        r = self.copy(); self.edit(r, "AGENTS/writer.md", "tools:", "hooks: protected_findings_guard\ntools:")
        self.assertTrue(any("writer" in e for e in deposit(r)))

    def test_a_role_that_checks_scope_only_on_resuming_fails(self):
        r = self.copy(); self.edit(r, "AGENTS/sales.md", "When you take on work, check its scope and dependencies and take the task lease; ", "On resuming, ")
        self.assertIn("sales.md: no scope and dependency check when taking on work", role_duties(r))

    def test_a_devils_advocate_without_its_duties_fails(self):
        for need in ("keep the lease and state current", "FORMS/RECORDS.md", "whether external or internal"):
            r = self.copy(); p = r / "AGENTS/devils-advocate.md"; p.write_text(p.read_text(encoding="utf-8").replace(need, "x"), encoding="utf-8")
            self.assertTrue(role_duties(r), need)

    def test_a_question_count_that_does_not_match_the_page_fails(self):
        r = self.copy(); self.edit(r, "CHANGELOG.md", "Answer the eight owner questions", "Answer the six owner questions")
        self.assertTrue(first_hour(r))

    def test_a_service_message_default_without_its_conditions_fails(self):
        r = self.copy(); self.edit(r, "BOOTSTRAP/FIRST_HOUR.md", "A service message goes on only with a verified purpose, an approval and a reviewed service exception", "service messages go on")
        self.assertTrue(first_hour(r))

    def test_a_broken_people_link_in_the_first_hour_fails(self):
        r = self.copy(); self.edit(r, "BOOTSTRAP/FIRST_HOUR.md", "(../AGENTS/README.md)", "(README.md)")
        self.assertTrue(first_hour(r))

    def test_an_account_of_the_review_in_a_public_page_fails(self):
        for rel, text in (("REVIEW.md", "Codex reviewed it."), ("PRESERVATION.md", "judged by a person who is also the author"), ("VALIDATION.md", "by the AI engineer who wrote the version")):
            r = self.copy(); p = r / rel; p.write_text(p.read_text(encoding="utf-8") + "\n" + text + "\n", encoding="utf-8")
            self.assertTrue(disclosure(r), rel)


if __name__ == "__main__":
    unittest.main()
