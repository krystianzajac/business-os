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


DUTIES = ("danger to a person", "suspected fraud or theft", "security or cyber exposure", "exposed secret", "abnormal spend",
          "spend above its approved limit", "pause of paid advertising", "statutory or legal deadline", "legal hold", "opt-out or complaint",
          "data-rights request", "payroll cut-off", "any other immediate duty")


def routes_table(root):
    """(usual rows, fallback rows) of the people table: the first column of each."""
    usual, fallback = [], []
    for line in read(root, "AGENTS/README.md").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.startswith("|") or len(cells) != 2:
            continue
        if cells[1] == "Acts for their own area" and "receives these urgent warnings first" in cells[0]:
            usual.append(cells[0].lower())
        elif "may be, the person concerned" in cells[1]:
            fallback.append(cells[0].lower())
    return usual, fallback


def urgent_routes(root):
    r, core = read(root, "AGENTS/README.md"), read(root, "CORE_RULES.md")
    usual, fallback = routes_table(root)
    errs = []
    for duty in DUTIES:
        for kind, rows in (("usual recipient", usual), ("confidential fallback", fallback)):
            n = sum(1 for row in rows if duty in row)
            if n != 1:
                errs.append(f"{duty}: {n} rows for the {kind}, and there must be exactly one")
    if "Absent and involved are different" not in r or "takes precedence over the deputy" not in r:
        errs.append("absent and involved are not separated, or the confidential route has no precedence")
    if "WARNING_UNACKNOWLEDGED" not in r:
        errs.append("no end state for an unacknowledged warning")
    rule = re.search(r"- \*\*25\.\*\*[^\n]*", core).group(0)
    for need in ("confidential fallback", "precedence", "may be, the person concerned", "deputy", "WARNING_UNACKNOWLEDGED"):
        if need not in rule:
            errs.append(f"rule 25 does not say '{need}'")
    if re.search(r"then the owner|then the independent person", rule + read(root, "CHANGELOG.md").split("### What changed")[0]):
        errs.append("a second route (deputy first, then someone else) is still described when the usual recipient is involved")
    return errs


def write_capable(root):
    return [p for p in sorted((root / "AGENTS").glob("*.md")) if p.name != "README.md"
            and re.search(r"(?m)^tools:.*\b(Write|Edit|MultiEdit|NotebookEdit)\b", read(root, f"AGENTS/{p.name}").split("\n---\n", 1)[0])]


def hook_args(text):
    head = text.split("\n---\n", 1)[0]
    return re.findall(r'(?m)^\s+- "([^"]*)"\s*$', head.split("hooks:", 1)[1]) if "hooks:" in head else []


def deposit(root):
    r = read(root, "AGENTS/README.md")
    errs = []
    for need in ("protected_findings_guard.py", "--check-install", ".playbook/reviews/protected-findings", ".playbook/protected_findings_guard.py"):
        if need not in r:
            errs.append(f"the deposit page does not give '{need}'")
    cards = write_capable(root)
    if not cards:
        errs.append("no role card can write")
    for card in cards:
        want = ["-I", "${CLAUDE_PROJECT_DIR}/.playbook/protected_findings_guard.py", "--role", card.stem, "--root", "${CLAUDE_PROJECT_DIR}"]
        if hook_args(read(root, f"AGENTS/{card.name}")) != want:
            errs.append(f"{card.name} can write and has no guard hook with its own role")
    for role in ("devils-advocate", "verifier"):
        if role + ".md" not in [c.name for c in cards]:
            errs.append(f"{role} may not write there")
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


BANNED = (r"(?i)\b(first|second|third|final|last) round\b", r"(?i)\breview (was|is|has been) requested\b",
          r"(?i)\bfindings (were|was) fixed by\b", r"(?i)\bjudged by a person who\b", r"(?i)\bwas run by the AI\b")


def disclosure(root, banned=BANNED):
    errs = []
    for rel in ("REVIEW.md", "PRESERVATION.md", "VALIDATION.md", "CHANGELOG.md", "KNOWN_LIMITS.md"):
        for pattern in banned:
            if re.search(pattern, read(root, rel)):
                errs.append(f"{rel} recounts how a review went: {pattern}")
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
        r = self.copy(); self.edit(r, "AGENTS/README.md", "| A payroll cut-off, and any other immediate duty this playbook names that has no recipient above: the business deputy", "| A payroll run: the business deputy")
        self.assertTrue(any("payroll cut-off" in e and "confidential fallback" in e for e in urgent_routes(r)))

    def test_a_duty_with_two_fallbacks_or_two_recipients_fails(self):
        r = self.copy(); self.edit(r, "AGENTS/README.md", "an exposed secret) | Acts", "an exposed secret, abnormal spend) | Acts")
        self.assertTrue(any("abnormal spend: 2 rows for the usual recipient" in e for e in urgent_routes(r)))
        r = self.copy(); self.edit(r, "AGENTS/README.md", "| Danger to a person, suspected fraud or theft, a security or cyber exposure, an exposed secret: the business deputy", "| Danger to a person, suspected fraud or theft, a security or cyber exposure, an exposed secret, abnormal spend: the business deputy")
        self.assertTrue(any("abnormal spend: 2 rows for the confidential fallback" in e for e in urgent_routes(r)))

    def test_the_catch_all_row_has_its_own_fallback(self):
        r = self.copy(); self.edit(r, "AGENTS/README.md", "A payroll cut-off, and any other immediate duty this playbook names that has no recipient above: the business deputy", "A payroll cut-off: the business deputy")
        self.assertTrue(any("any other immediate duty" in e and "confidential fallback" in e for e in urgent_routes(r)))

    def test_a_deputy_first_route_when_the_recipient_is_involved_fails(self):
        r = self.copy(); self.edit(r, "CORE_RULES.md", "go to the confidential fallback in AGENTS/README.md for that duty and to no one else", "go to the deputy, then the owner, then the independent person")
        self.assertTrue(urgent_routes(r))
        r = self.copy(); self.edit(r, "CHANGELOG.md", "the fallback is then the only route and takes precedence over the deputy", "the deputy goes first, then the owner, then the independent person")
        self.assertTrue(urgent_routes(r))

    def test_the_deputy_cannot_take_precedence_over_the_confidential_route(self):
        r = self.copy(); self.edit(r, "CORE_RULES.md", "that route takes precedence over the deputy", "go to the deputy")
        self.assertTrue(any("rule 25" in e for e in urgent_routes(r)))
        r = self.copy(); self.edit(r, "AGENTS/README.md", "**Absent and involved are different.**", "**Absent.**")
        self.assertTrue(urgent_routes(r))

    def test_no_end_state_for_an_unacknowledged_warning_fails(self):
        r = self.copy(); self.edit(r, "AGENTS/README.md", "`WARNING_UNACKNOWLEDGED`", "`DONE`")
        self.assertTrue(any("no end state" in e for e in urgent_routes(r)))

    def test_every_card_that_can_write_has_the_hook_with_its_own_role(self):
        self.assertEqual(len(write_capable(PKG)), 14)
        r = self.copy(); self.edit(r, "AGENTS/writer.md", '- "writer"', '- "verifier"')
        self.assertIn("writer.md can write and has no guard hook with its own role", deposit(r))
        r = self.copy(); p = r / "AGENTS/creative.md"; p.write_text(re.sub(r"(?s)hooks:.*?\n---\n", "---\n", p.read_text(encoding="utf-8"), count=1), encoding="utf-8")
        self.assertIn("creative.md can write and has no guard hook with its own role", deposit(r))
        r = self.copy(); self.edit(r, "AGENTS/risk-compliance.md", "tools: Read, Grep, Glob", "tools: Read, Grep, Glob, Write")
        self.assertIn("risk-compliance.md can write and has no guard hook with its own role", deposit(r))
        r = self.copy(); self.edit(r, "AGENTS/sales.md", ".playbook/protected_findings_guard.py", "VALIDATION/protected_findings_guard.py")
        self.assertIn("sales.md can write and has no guard hook with its own role", deposit(r))
        r = self.copy(); self.edit(r, "AGENTS/verifier.md", "tools: Read, Grep, Glob, Write", "tools: Read, Grep, Glob")
        self.assertTrue(any("verifier" in e for e in deposit(r)))

    def test_the_decision_through_every_installed_card(self):
        """Install as BOOTSTRAP/FIRST_HOUR.md says, then run the very command of each card that can write."""
        import json, os, subprocess, sys
        tmp = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, tmp)
        project = tmp.resolve()
        (project / ".playbook").mkdir()
        shutil.copy(PKG / "VALIDATION/protected_findings_guard.py", project / ".playbook/protected_findings_guard.py")
        deposit_dir = project / ".playbook/reviews/protected-findings"; deposit_dir.mkdir(parents=True); os.chmod(deposit_dir, 0o700)
        for own in ("da", "verifier"):
            (project / ".playbook/reviews" / own).mkdir(parents=True, exist_ok=True)
        (project / "src").mkdir()
        cards = write_capable(PKG)
        self.assertEqual(len(cards), 14)
        for card in cards:
            args = [a.replace("${CLAUDE_PROJECT_DIR}", str(project)) for a in hook_args(read(PKG, f"AGENTS/{card.name}"))]
            def run(path):
                return subprocess.run([sys.executable, *args], input=json.dumps({"tool_name": "Write", "tool_input": {"file_path": str(path)}}), capture_output=True, text=True).returncode
            with self.subTest(role=card.stem):
                in_deposit = run(deposit_dir / "item-1.md")
                if card.stem in ("devils-advocate", "verifier"):
                    own = "da" if card.stem == "devils-advocate" else "verifier"
                    self.assertEqual(in_deposit, 0)
                    self.assertEqual(run(project / ".playbook/reviews" / own / "f.md"), 0)
                    self.assertEqual(run(project / "src/app.md"), 2)
                    self.assertEqual(run(deposit_dir / ".." / "x.md"), 2)
                else:
                    self.assertEqual(in_deposit, 2)
                    self.assertEqual(run(project / "src/app.md"), 0)
        # and the installation check agrees with the same installed cards
        folder = project / "cards"; folder.mkdir()
        for card in cards:
            shutil.copy(card, folder / card.name)
        ok = subprocess.run([sys.executable, str(project / ".playbook/protected_findings_guard.py"), "--check-install", "--root", str(project), "--cards", str(folder)], capture_output=True, text=True)
        self.assertEqual((ok.returncode, ok.stderr), (0, ""))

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

    def test_an_account_of_a_review_in_a_public_page_fails(self):
        # wholly fictional sentences, made up for this test, to show that the patterns catch such a sentence
        for rel, text in (("REVIEW.md", "The Zorbian panel sat the second round on Tuesday."), ("PRESERVATION.md", "Quality was judged by a person who sat nearby."),
                          ("CHANGELOG.md", "Its findings were fixed by the gardener."), ("KNOWN_LIMITS.md", "A review was requested from the moon base.")):
            r = self.copy(); p = r / rel; p.write_text(p.read_text(encoding="utf-8") + "\n" + text + "\n", encoding="utf-8")
            self.assertTrue(disclosure(r), rel)
        self.assertEqual(disclosure(PKG), [])


if __name__ == "__main__":
    unittest.main()
