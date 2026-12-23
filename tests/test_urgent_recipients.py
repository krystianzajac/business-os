"""Every urgent duty a department playbook lists has a named usual recipient and a fallback in its own table.

The sentence "Urgent warnings still go out" in each department's AGENTS/README.md lists the duties that are never held back.
This test reads that list and the playbook's "People and routes" table and refuses the playbook when a listed duty has no
usual recipient, when the table has no fallback row, or when the sentence lists a duty this test has no rule for (so
a new duty cannot be added without a recipient). It names who receives a warning; it grants nobody any authority.
All work reads files; nothing is written.
"""
import re
import shutil
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEPARTMENTS = ["customer-experience", "executive-management", "finance", "it-cybersecurity", "legal-compliance",
               "operations", "people-culture", "project-management", "quality-management"]
# Each duty in the sentence. The short keys are used in ROUTES below.
DUTIES = {
    "danger to a person": "D",
    "suspected fraud or theft": "F",
    "a statutory or legal deadline": "L",
    "a security or cyber exposure": "S",
    "a legal hold": "H",
    "a payroll cut-off": "P",
}
# For each playbook and duty: the words of its own table that name the usual recipient, and the words that name who the warning
# goes to instead when that recipient is, or may be, the person concerned. Both are looked for in the table, the first in any row
# and the second in a fallback row (one whose second cell is the fallback cell). Removing either makes the playbook fail here.
EXEC_FB = "the warning goes instead to the human executive owner, or to the deputy if the owner is concerned, or to the independent person if both are"
LEGAL_L = "Legal owner (a statutory or legal deadline, a legal hold)"
FIN_PAY = "Finance owner (suspected fraud or theft; a payroll cut-off)"
OPS_BO = "the business owner or their business deputy where the Ops owner, the Finance owner, the IT and security owner or the Legal owner may be the person concerned"
OPS_OWN = "The accountable Ops owner or their deputy for any urgent duty above"
PM_FB = "the Executive owner when the safety and incident owner, the Quality owner, the IT owner, the Finance owner or the Legal owner is the person concerned"
QM_FB = "Independent escalation, or an external qualified delegate"
CX_FB = "Accountable CX owner for every urgent duty above"
IT_SEC = "and danger to a person, suspected fraud or theft, a statutory or legal deadline and a legal hold as they arise"
IT_FB = "the business owner or business deputy, for the security owner"
PEO_FB = "for every urgent duty above (the same deputy where the people owner is implicated or conflicted)"
FIN_OTHER = "For every other urgent duty (a payroll cut-off, a statutory deadline, a security or cyber exposure, a legal hold, danger to a person)"
ROUTES = {
    "executive-management": {
        "D": ("Danger to a person, a security or cyber exposure and a material incident go to the incident commander", [EXEC_FB]),
        "F": ("suspected fraud or theft go to the Finance owner", ["direct to the human executive owner if the Finance owner is, or may be, concerned"]),
        "L": ("a statutory or legal deadline and a legal hold go to the Legal owner", [EXEC_FB]),
        "S": ("Danger to a person, a security or cyber exposure and a material incident go to the incident commander", [EXEC_FB]),
        "H": ("a statutory or legal deadline and a legal hold go to the Legal owner", [EXEC_FB]),
        "P": ("a payroll cut-off goes to the Finance owner", [EXEC_FB]),
    },
    "customer-experience": {
        "D": ("Incident owner, with a tested backup, for any credible immediate harm", [CX_FB]),
        "F": ("Finance owner, for suspected fraud or theft and a payroll cut-off", [CX_FB]),
        "L": ("Privacy and Legal owners, for a personal data request, a rights, contract or complaint deadline", [CX_FB]),
        "S": ("immediate harm (P0/P1), suspected breach", [CX_FB]),
        "H": ("and a legal hold", [CX_FB]),
        "P": ("Finance owner, for suspected fraud or theft and a payroll cut-off", [CX_FB]),
    },
    "finance": {
        "D": ("a material misstatement, a data leak and danger to a person", [FIN_OTHER]),
        "F": ("receives the incident path for suspected fraud", ["Where the finance owner is implicated (always, for an exception on a one-signer line): the exception reviewer named in the one-signer enablement decision, otherwise the board or an external reviewer"]),
        "L": ("legal holds, statutory or legal deadlines, contracts", [FIN_OTHER]),
        "S": ("IT owner (identities, the runtime and the stop; a security or cyber exposure)", [FIN_OTHER]),
        "H": ("Legal owner (counsel: required notices, legal holds", [FIN_OTHER]),
        "P": ("a cash floor, payroll, tax or covenant risk", [FIN_OTHER]),
    },
    "it-cybersecurity": {
        "D": (IT_SEC, [IT_FB]),
        "F": (IT_SEC, [IT_FB]),
        "L": (IT_SEC, [IT_FB]),
        "S": ("a SEV1 or SEV2 signal, a security or cyber exposure", ["The incident deputy, for the incident commander"]),
        "H": (IT_SEC, [IT_FB]),
        "P": ("a payroll cut-off that an IT change puts at risk, at once to the Finance owner, with the People owner", ["for a payroll cut-off when both the People owner and the Finance owner may be the person concerned"]),
    },
    "legal-compliance": {
        "D": ("Safety and incident owner, for danger to a person", ["for danger to a person, the safety and incident owner"]),
        "F": ("Human legal owner, who receives these warnings directly, bypassing the Legal Lead (suspected fraud or theft", ["the board or an independent adviser if the legal owner is, or may be, the person concerned"]),
        "L": ("an unacknowledged alert near a deadline", ["for a legal hold or a statutory or legal deadline, the legal owner"]),
        "S": ("IT and security owner (identities, the runtime, the stop, and cyber incidents)", ["for a security or cyber exposure, the IT and security owner"]),
        "H": ("Qualified owner or adviser, with a backup (legal advice, reporting and disclosure determinations, legal holds)", ["for a legal hold or a statutory or legal deadline, the legal owner"]),
        "P": ("Finance owner (a payroll cut-off)", ["for a payroll cut-off, the legal owner"]),
    },
    "operations": {
        "D": ("Competent person for health and safety, who may stop work (danger to a person)", [OPS_OWN]),
        "F": ("suspected fraud, with IT and security, reached directly by the procurement specialist", [OPS_OWN, OPS_BO]),
        "L": (LEGAL_L, [OPS_OWN, OPS_BO]),
        "S": ("IT and security owner (identities, the runtime and the stop; security or cyber exposure; suspected fraud)", [OPS_OWN, OPS_BO]),
        "H": (LEGAL_L, [OPS_OWN, OPS_BO]),
        "P": ("Finance owner (bank and payment anomalies; a payroll cut-off", [OPS_OWN, OPS_BO]),
    },
    "people-culture": {
        "D": ("Case handler (restricted record, safeguarding and harassment)", ["the people owner where the case handler is the person concerned in a safeguarding or harassment matter"]),
        "F": ("Finance and payroll owner (payroll cut-off; suspected fraud or theft)", [PEO_FB]),
        "L": (LEGAL_L, [PEO_FB]),
        "S": ("IT owner (access and identities; a security or cyber exposure", [PEO_FB]),
        "H": (LEGAL_L, [PEO_FB]),
        "P": ("Finance and payroll owner (payroll cut-off; suspected fraud or theft)", [PEO_FB]),
    },
    "project-management": {
        "D": ("Safety and incident owner, for danger to a person", [PM_FB]),
        "F": (FIN_PAY, [PM_FB]),
        "L": (LEGAL_L, [PM_FB]),
        "S": ("revocation and a security or cyber exposure", [PM_FB]),
        "H": (LEGAL_L, [PM_FB]),
        "P": (FIN_PAY, [PM_FB]),
    },
    "quality-management": {
        "D": ("Accountable Quality human, with a deputy (serious risk or harm", [QM_FB]),
        "F": (FIN_PAY, [QM_FB, "the accountable Quality human for the Finance owner duties"]),
        "L": ("a statutory or legal reporting deadline", [QM_FB, "the Executive for the incident commander and IT steward duties"]),
        "S": ("IT runtime and data steward (a security or cyber exposure", [QM_FB, "the Executive for the incident commander and IT steward duties"]),
        "H": ("a legal hold on records", [QM_FB, "the Executive for the incident commander and IT steward duties"]),
        "P": (FIN_PAY, [QM_FB, "the accountable Quality human for the Finance owner duties"]),
    },
}
FALLBACK_CELL = "Receives an urgent warning when the usual recipient is, or may be, the person concerned"


def readme(root, dept):
    return (Path(root) / "playbooks" / dept / "AGENTS" / "README.md").read_text(encoding="utf-8")


def listed_duties(text):
    """The duties of the 'Urgent warnings still go out' sentence, without the closing 'any duty ... immediate'."""
    m = re.search(r"Urgent warnings still go out:\*\*.*?\bfor: (.+?)\. It goes to the recipient", text, re.S)
    if not m:
        return None
    items = [re.sub(r"^and ", "", i.strip()) for i in m.group(1).split(", ")]
    return [i for i in items if not i.startswith("any duty this playbook names as immediate")]


def routes_table(text):
    m = re.search(r"^## People and routes\n(.*?)(?=^## )", text, re.S | re.M)
    rows = []
    for line in (m.group(1) if m else "").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split(" | ")]
        if line.startswith("|") and len(cells) == 2 and not set(cells[0]) <= set("-"):
            rows.append(cells)
    return rows


def problems(root, dept):
    text = readme(root, dept)
    duties = listed_duties(text)
    if not duties:
        return [f"{dept}: the 'Urgent warnings still go out' sentence or its list of duties is missing"]
    rows = routes_table(text)
    fallbacks = [r[0] for r in rows if r[1].startswith(FALLBACK_CELL)]
    out = []
    if not fallbacks:
        out.append(f"{dept}: no fallback row in People and routes for when the usual recipient is the person concerned")
    for duty in duties:
        route = ROUTES.get(dept, {}).get(DUTIES.get(duty))
        if route is None:
            out.append(f"{dept}: '{duty}' is listed with no rule here for who receives it: add its recipient and fallback to the table and this test")
            continue
        usual, fallback = route
        if not any(usual in r[0] for r in rows):
            out.append(f"{dept}: no usual recipient is named for {duty}")
        for words in fallback:
            if not any(words in f for f in fallbacks):
                out.append(f"{dept}: the usual recipient of {duty} has no fallback that covers them")
    return out


class UrgentRecipients(unittest.TestCase):
    def test_every_listed_duty_has_a_recipient_and_a_fallback(self):
        found = [p for d in DEPARTMENTS for p in problems(ROOT, d)]
        self.assertEqual(found, [], "\n" + "\n".join(found))

    def test_all_nine_use_the_same_duties(self):
        lists = {d: listed_duties(readme(ROOT, d)) for d in DEPARTMENTS}
        self.assertEqual(len({tuple(v or ()) for v in lists.values()}), 1, lists)
        self.assertEqual(set(lists[DEPARTMENTS[0]]), set(DUTIES))


class Rejection(unittest.TestCase):
    """The check must fail on a scratch copy: a recipient removed, a fallback removed, a duty added with no recipient."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        for d in DEPARTMENTS:
            (self.tmp / "playbooks" / d / "AGENTS").mkdir(parents=True)

    def fresh(self, dept):
        shutil.copy(ROOT / "playbooks" / dept / "AGENTS" / "README.md", self.tmp / "playbooks" / dept / "AGENTS" / "README.md")

    def edit(self, dept, fn):
        path = self.tmp / "playbooks" / dept / "AGENTS" / "README.md"
        old = path.read_text(encoding="utf-8")
        new = fn(old)
        self.assertNotEqual(old, new, "the edit changed nothing")
        path.write_text(new, encoding="utf-8")

    @staticmethod
    def strip(text, words):
        """Delete the words from the table's rows only, as an editor removing that recipient or fallback would."""
        head, rest = text.split("## People and routes", 1)
        lines = [l.replace(words, "(removed)") if l.startswith("|") else l for l in rest.split("\n")]
        return head + "## People and routes" + "\n".join(lines)

    def test_a_removed_recipient_is_found(self):
        for dept in DEPARTMENTS:
            for key, (usual, _) in ROUTES[dept].items():
                duty = next(k for k, v in DUTIES.items() if v == key)
                with self.subTest(dept=dept, duty=duty):
                    self.fresh(dept)
                    self.edit(dept, lambda t: self.strip(t, usual))
                    self.assertTrue(any(f"named for {duty}" in p for p in problems(self.tmp, dept)), problems(self.tmp, dept))

    def test_a_removed_fallback_for_a_duty_is_found(self):
        """Each duty's own fallback words, taken out alone, leave the usual recipient with no fallback that covers them."""
        for dept in DEPARTMENTS:
            for key, (_, fallback) in ROUTES[dept].items():
                duty = next(k for k, v in DUTIES.items() if v == key)
                for words in fallback:
                    with self.subTest(dept=dept, duty=duty, words=words[:40]):
                        self.fresh(dept)
                        self.edit(dept, lambda t: self.strip(t, words))
                        self.assertTrue(any(f"usual recipient of {duty} has no fallback" in p for p in problems(self.tmp, dept)), problems(self.tmp, dept))

    def test_a_removed_fallback_row_is_found(self):
        for dept in DEPARTMENTS:
            with self.subTest(dept=dept):
                self.fresh(dept)
                self.edit(dept, lambda t: t.replace(FALLBACK_CELL, "Reads"))
                self.assertTrue(any("no fallback row" in p for p in problems(self.tmp, dept)))

    def test_a_new_duty_without_a_recipient_is_found(self):
        for dept in DEPARTMENTS:
            with self.subTest(dept=dept):
                self.fresh(dept)
                self.edit(dept, lambda t: t.replace("a payroll cut-off, and any duty", "a payroll cut-off, a flood, and any duty"))
                self.assertTrue(any("'a flood'" in p for p in problems(self.tmp, dept)))

    def test_every_duty_has_a_route_for_every_playbook(self):
        for dept in DEPARTMENTS:
            self.assertEqual(set(ROUTES[dept]), set(DUTIES.values()), dept)


if __name__ == "__main__":
    unittest.main()
