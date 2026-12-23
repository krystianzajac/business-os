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
# For each playbook and duty: the role that must receive the warning (ROLE), the words of the same row that name the duty (DUTY),
# and the words that name who it goes to instead when that recipient is, or may be, the person concerned (FALLBACK).
# The role and the duty must be in the same row of the table: the duty alone, with its recipient removed, fails. The fallback
# words are looked for in a fallback row (one whose second cell is the fallback cell). Each entry is written out on purpose.
EXEC_FB = "the warning goes instead to the human executive owner, or to the deputy if the owner is concerned, or to the independent person if both are"
LEGAL_FB = "for a legal hold or a statutory or legal deadline, the legal owner"
FIN_OTHER = "For every other urgent duty (a payroll cut-off, a statutory deadline, a security or cyber exposure, a legal hold, danger to a person)"
OPS_BO = "the business owner or their business deputy where the Ops owner, the Finance owner, the IT and security owner or the Legal owner may be the person concerned"
OPS_OWN = "The accountable Ops owner or their deputy for any urgent duty above"
PM_FB = "the Executive owner when the safety and incident owner, the Quality owner, the IT owner, the Finance owner or the Legal owner is the person concerned"
QM_FB = "Independent escalation, or an external qualified delegate"
QM_EXEC = "the Executive for the incident commander and IT steward duties"
QM_FIN = "the accountable Quality human for the Finance owner duties"
CX_FB = "Accountable CX owner for every urgent duty above"
IT_FB = "the business owner or business deputy, for the security owner"
PEO_FB = "for every urgent duty above (the same deputy where the people owner is implicated or conflicted)"
NEITHER = "neither of them if they are, or may be, the person concerned"
ROUTES = {  # dept: {duty key: (ROLE, DUTY, [FALLBACK, ...])}
    "executive-management": {
        "D": ("go to the incident commander", "Danger to a person", [EXEC_FB]),
        "F": ("go to the Finance owner, or direct", "suspected fraud or theft", ["direct to the human executive owner if the Finance owner is, or may be, concerned"]),
        "L": ("go to the Legal owner", "a statutory or legal deadline", [EXEC_FB]),
        "S": ("go to the incident commander", "a security or cyber exposure", [EXEC_FB]),
        "H": ("go to the Legal owner", "a legal hold", [EXEC_FB]),
        "P": ("goes to the Finance owner and the People owner, " + NEITHER, "a payroll cut-off", [EXEC_FB]),
    },
    "customer-experience": {
        "D": ("Incident owner, with a tested backup", "immediate harm", [CX_FB]),
        "F": ("Finance owner, for", "suspected fraud or theft", [CX_FB]),
        "L": ("Privacy and Legal owners", "complaint deadline", [CX_FB]),
        "S": ("Incident owner, with a tested backup", "suspected breach", [CX_FB]),
        "H": ("Privacy and Legal owners", "a legal hold", [CX_FB]),
        "P": ("Finance owner, for", "a payroll cut-off", [CX_FB]),
    },
    "finance": {
        "D": ("Accountable finance owner, with the named deputy", "danger to a person", [FIN_OTHER]),
        "F": ("Accountable finance owner, with the named deputy", "suspected fraud", ["Where the finance owner is implicated (always, for an exception on a one-signer line): the exception reviewer named in the one-signer enablement decision, otherwise the board or an external reviewer"]),
        "L": ("Legal owner (counsel", "statutory or legal deadlines", [FIN_OTHER]),
        "S": ("IT owner (identities", "a security or cyber exposure", [FIN_OTHER]),
        "H": ("Legal owner (counsel", "legal holds", [FIN_OTHER]),
        "P": ("Accountable finance owner, with the named deputy", "payroll, tax or covenant risk", [FIN_OTHER]),
    },
    "it-cybersecurity": {
        "D": ("Security owner: at once, directly", "danger to a person", [IT_FB]),
        "F": ("Security owner: at once, directly", "suspected fraud or theft", [IT_FB]),
        "L": ("Security owner: at once, directly", "a statutory or legal deadline", [IT_FB]),
        "S": ("Incident commander, with a deputy", "a security or cyber exposure", ["The incident deputy, for the incident commander"]),
        "H": ("Security owner: at once, directly", "a legal hold", [IT_FB]),
        "P": ("at once to the Finance owner, with the People owner, " + NEITHER, "a payroll cut-off that an IT change puts at risk", ["for a payroll cut-off when both the People owner and the Finance owner may be the person concerned"]),
    },
    "legal-compliance": {
        "D": ("Safety and incident owner", "danger to a person", ["for danger to a person, the safety and incident owner"]),
        "F": ("Human legal owner", "suspected fraud or theft", ["the board or an independent adviser if the legal owner is, or may be, the person concerned"]),
        "L": ("Human legal owner", "an unacknowledged alert near a deadline", [LEGAL_FB]),
        "S": ("IT and security owner", "cyber incidents", ["for a security or cyber exposure, the IT and security owner"]),
        "H": ("Qualified owner or adviser", "legal holds", [LEGAL_FB]),
        "P": ("Finance owner (a payroll cut-off)", "a payroll cut-off", ["for a payroll cut-off, the legal owner"]),
    },
    "operations": {
        "D": ("Competent person for health and safety", "danger to a person", [OPS_OWN]),
        "F": ("Finance owner (bank and payment anomalies", "suspected fraud", [OPS_OWN, OPS_BO]),
        "L": ("Legal owner (a statutory or legal deadline", "a statutory or legal deadline", [OPS_OWN, OPS_BO]),
        "S": ("IT and security owner (identities", "security or cyber exposure", [OPS_OWN, OPS_BO]),
        "H": ("Legal owner (a statutory or legal deadline", "a legal hold", [OPS_OWN, OPS_BO]),
        "P": ("Finance owner (bank and payment anomalies", "a payroll cut-off", [OPS_OWN, OPS_BO]),
    },
    "people-culture": {
        "D": ("Case handler", "safeguarding", ["the people owner where the case handler is the person concerned in a safeguarding or harassment matter"]),
        "F": ("Finance and payroll owner", "suspected fraud or theft", [PEO_FB]),
        "L": ("Legal owner (a statutory or legal deadline", "a statutory or legal deadline", [PEO_FB]),
        "S": ("IT owner (access and identities", "a security or cyber exposure", [PEO_FB]),
        "H": ("Legal owner (a statutory or legal deadline", "a legal hold", [PEO_FB]),
        "P": ("Finance and payroll owner", "payroll cut-off", [PEO_FB]),
    },
    "project-management": {
        "D": ("Safety and incident owner", "danger to a person", [PM_FB]),
        "F": ("Finance owner (suspected fraud or theft", "suspected fraud or theft", [PM_FB]),
        "L": ("Legal owner (a statutory or legal deadline", "a statutory or legal deadline", [PM_FB]),
        "S": ("IT owner (identities", "a security or cyber exposure", [PM_FB]),
        "H": ("Legal owner (a statutory or legal deadline", "a legal hold", [PM_FB]),
        "P": ("Finance owner (suspected fraud or theft", "a payroll cut-off", [PM_FB]),
    },
    "quality-management": {
        "D": ("Accountable Quality human, with a deputy", "serious risk or harm", [QM_FB]),
        "F": ("Finance owner (suspected fraud or theft", "suspected fraud or theft", [QM_FB, QM_FIN]),
        "L": ("Incident commander, with a deputy", "statutory or legal reporting deadline", [QM_FB, QM_EXEC]),
        "S": ("IT runtime and data steward", "a security or cyber exposure", [QM_FB, QM_EXEC]),
        "H": ("IT runtime and data steward", "a legal hold on records", [QM_FB, QM_EXEC]),
        "P": ("Finance owner (suspected fraud or theft", "a payroll cut-off", [QM_FB, QM_FIN]),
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
        role, words, fallback = route
        if not any(role in r[0] and words in r[0] for r in rows):
            out.append(f"{dept}: no usual recipient is named for {duty}: the row must hold both {role!r} and {words!r}")
        for f in fallback:
            if not any(f in row for row in fallbacks):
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


# The rows that are new since the published version, and what holds when a business names nobody for one of them.
NEW_ROWS = {
    "customer-experience": "The Finance owner row is new", "legal-compliance": "The Finance owner row is new",
    "operations": "The Legal owner row is new", "people-culture": "The Legal owner row is new",
    "project-management": "The Finance owner and Legal owner rows are new", "quality-management": "The Finance owner row is new",
}
DEFAULT = ("the accountable owner of this team counts as the named person for that row and receives the warning; "
           "the fallback row applies when that owner may be the person concerned. Every other row still needs its own named person.")


def default_problems(texts):
    return [d for d, row in NEW_ROWS.items() if not re.search(re.escape(row) + r" in this version\. If the business names nobody for (it|one of them), " + re.escape(DEFAULT), texts[d])]


class NobodyNamed(unittest.TestCase):
    """A new row left unnamed still has a person behind it, and only the new rows may be left unnamed. This checks wording, not behaviour."""

    def test_the_default_is_stated_for_exactly_the_new_rows(self):
        texts = {d: readme(ROOT, d) for d in NEW_ROWS}
        self.assertEqual(default_problems(texts), [])
        self.assertEqual([d for d in DEPARTMENTS if "names nobody for" in readme(ROOT, d)], [d for d in DEPARTMENTS if d in NEW_ROWS])
        for old, new in ((DEFAULT, ""), ("receives the warning; the fallback", "need not be told; the fallback"), ("may be the person concerned. Every", "is away. Every"),
                         ("Every other row still needs its own named person.", "Any other row may be left empty too."), ("is new in this version", "is optional")):
            changed = {d: t.replace(old, new) for d, t in texts.items()}
            self.assertTrue(default_problems(changed), (old, new))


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

    @staticmethod
    def strip_in_row(text, role, words, remove):
        """Remove `remove` (the role or the duty words) only from the row that holds both, leaving the rest of the table as it is."""
        out, done = [], False
        for line in text.split("\n"):
            cells = line.split(" | ")
            if not done and line.startswith("|") and role in cells[0] and words in cells[0] and len(cells) == 2:
                line, done = line.replace(remove, "(removed)"), True
            out.append(line)
        return "\n".join(out)

    def test_removing_only_the_role_from_the_row_that_names_the_duty_is_found(self):
        """The recipient is taken out and the duty text stays. The duty alone is no recipient."""
        for dept in DEPARTMENTS:
            for key, (role, words, _) in ROUTES[dept].items():
                duty = next(k for k, v in DUTIES.items() if v == key)
                with self.subTest(dept=dept, duty=duty):
                    self.fresh(dept)
                    self.edit(dept, lambda t: self.strip_in_row(t, role, words, role))
                    self.assertTrue(any(f"named for {duty}" in p for p in problems(self.tmp, dept)), problems(self.tmp, dept))

    def test_removing_only_the_duty_words_from_the_row_is_found(self):
        for dept in DEPARTMENTS:
            for key, (role, words, _) in ROUTES[dept].items():
                duty = next(k for k, v in DUTIES.items() if v == key)
                with self.subTest(dept=dept, duty=duty):
                    self.fresh(dept)
                    self.edit(dept, lambda t: self.strip_in_row(t, role, words, words))
                    self.assertTrue(any(f"named for {duty}" in p for p in problems(self.tmp, dept)), problems(self.tmp, dept))

    def test_a_removed_fallback_for_a_duty_is_found(self):
        """Each duty's own fallback words, taken out alone, leave the usual recipient with no fallback that covers them."""
        for dept in DEPARTMENTS:
            for key, (_, _, fallback) in ROUTES[dept].items():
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
