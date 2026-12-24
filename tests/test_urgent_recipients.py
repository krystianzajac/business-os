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
# and the fallback: pairs of (words that say when it applies, the people it goes to). The role and the duty must be in the same
# row of the table: the duty alone, with its recipient removed, fails. Each fallback pair is looked for in a fallback row (one whose
# second cell is the fallback cell), and its people are checked as well as its words: "nobody" in place of them fails.
# Each entry is written out on purpose.
EXEC_FB = ("If the usual recipient is, or may be, the person concerned, the warning goes instead to", "the human executive owner, or to the deputy if the owner is concerned, or to the independent person if both are")
FIN_OTHER = ("For every other urgent duty (a payroll cut-off, a statutory deadline, a security or cyber exposure, a legal hold, danger to a person)", "the finance owner or the named deputy, whichever is not concerned, or the board if both are")
FIN_F = ("Where the finance owner is implicated (always, for an exception on a one-signer line)", "the exception reviewer named in the one-signer enablement decision, otherwise the board or an external reviewer")
LEGAL_FB = ("for a legal hold or a statutory or legal deadline", "the legal owner, who passes it to the qualified owner unless that person is the person concerned")
LEGAL_BOARD = ("if the legal owner is, or may be, the person concerned", "the board or an independent adviser")
OPS_OWN = ("for any urgent duty above", "The accountable Ops owner or their deputy")
OPS_BO = ("the Ops owner, the Finance owner, the IT and security owner or the Legal owner may be the person concerned", "the business owner or their business deputy")
PM_FB = ("the Quality owner, the IT owner, the Finance owner or the Legal owner is the person concerned", "the Executive owner when")
PM_DEFAULT = ("whichever is not the person concerned", "The Executive owner for portfolio and priority matters, or the sponsor")
QM_FB = ("for each urgent duty above", "Independent escalation, or an external qualified delegate")
QM_EXEC = ("the incident commander and IT steward duties", "the Executive for")
QM_FIN = ("for the Finance owner duties", "the accountable Quality human, then the deputy, then the independent escalation, taking the first who can receive it and is not the person concerned")
CX_FB = ("for every urgent duty above", "Accountable CX owner")
CX_NEXT = ("is the person concerned", "their deputy; if that is unsure, the independent person")
IT_FB = ("for the security owner", "the business owner or business deputy")
IT_INC = ("for the incident commander", "The incident deputy")
IT_PAY = ("for a payroll cut-off when both the People owner and the Finance owner may be the person concerned", "the business owner or business deputy")
PEO_FB = ("for every urgent duty above", "The deputy named in Executive's charter")
PEO_CASE = ("where the case handler is the person concerned in a safeguarding or harassment matter", "the people owner")
ROUTES = {  # dept: {duty key: (ROLE, DUTY, [(fallback words, fallback people), ...])}
    "executive-management": {
        "D": ("go to the incident commander", "Danger to a person", [EXEC_FB]),
        "F": ("go to the Finance owner, or direct", "suspected fraud or theft", [EXEC_FB, ("if the Finance owner is, or may be, concerned", "direct to the human executive owner")]),
        "L": ("go to the Legal owner", "a statutory or legal deadline", [EXEC_FB]),
        "S": ("go to the incident commander", "a security or cyber exposure", [EXEC_FB]),
        "H": ("go to the Legal owner", "a legal hold", [EXEC_FB]),
        "P": ("a payroll cut-off goes to the People owner", "a payroll cut-off", [EXEC_FB]),
    },
    "customer-experience": {
        "D": ("Incident owner, with a tested backup", "immediate harm", [CX_FB, CX_NEXT]),
        "F": ("Finance owner, for", "suspected fraud or theft", [CX_FB, CX_NEXT]),
        "L": ("Privacy and Legal owners", "complaint deadline", [CX_FB, CX_NEXT]),
        "S": ("Incident owner, with a tested backup", "suspected breach", [CX_FB, CX_NEXT]),
        "H": ("Privacy and Legal owners", "a legal hold", [CX_FB, CX_NEXT]),
        "P": ("Finance owner, for", "a payroll cut-off", [CX_FB, CX_NEXT]),
    },
    "finance": {
        "D": ("Accountable finance owner, with the named deputy", "danger to a person", [FIN_OTHER]),
        "F": ("Accountable finance owner, with the named deputy", "suspected fraud", [FIN_F]),
        "L": ("Legal owner (counsel", "statutory or legal deadlines", [FIN_OTHER]),
        "S": ("IT owner (identities", "a security or cyber exposure", [FIN_OTHER]),
        "H": ("Legal owner (counsel", "legal holds", [FIN_OTHER]),
        "P": ("Accountable finance owner, with the named deputy", "payroll, tax or covenant risk", [FIN_OTHER]),
    },
    "it-cybersecurity": {
        "D": ("Security owner: at once, directly", "danger to a person", [IT_FB]),
        "F": ("Security owner: at once, directly", "suspected fraud or theft", [IT_FB]),
        "L": ("Security owner: at once, directly", "a statutory or legal deadline", [IT_FB]),
        "S": ("Incident commander, with a deputy", "a security or cyber exposure", [IT_INC]),
        "H": ("Security owner: at once, directly", "a legal hold", [IT_FB]),
        "P": ("at once to the People owner, with the Finance owner", "a payroll cut-off that an IT change puts at risk", [IT_PAY]),
    },
    "legal-compliance": {
        "D": ("Safety and incident owner", "danger to a person", [("for danger to a person", "the safety and incident owner")]),
        "F": ("Human legal owner", "suspected fraud or theft", [LEGAL_BOARD]),
        "L": ("Human legal owner", "an unacknowledged alert near a deadline", [LEGAL_FB, LEGAL_BOARD]),
        "S": ("IT and security owner", "cyber incidents", [("for a security or cyber exposure", "the IT and security owner, unless either is the person concerned")]),
        "H": ("Qualified owner or adviser", "legal holds", [LEGAL_FB, LEGAL_BOARD]),
        "P": ("Finance owner (a payroll cut-off)", "a payroll cut-off", [("for a payroll cut-off", ", the legal owner;"), LEGAL_BOARD]),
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
        "D": ("Case handler", "safeguarding", [PEO_CASE]),
        "F": ("Finance and payroll owner", "suspected fraud or theft", [PEO_FB]),
        "L": ("Legal owner (a statutory or legal deadline", "a statutory or legal deadline", [PEO_FB]),
        "S": ("IT owner (access and identities", "a security or cyber exposure", [PEO_FB]),
        "H": ("Legal owner (a statutory or legal deadline", "a legal hold", [PEO_FB]),
        "P": ("Finance and payroll owner", "payroll cut-off", [PEO_FB]),
    },
    "project-management": {
        "D": ("Safety and incident owner", "danger to a person", [PM_FB, PM_DEFAULT]),
        "F": ("Finance owner (suspected fraud or theft", "suspected fraud or theft", [PM_FB, PM_DEFAULT]),
        "L": ("Legal owner (a statutory or legal deadline", "a statutory or legal deadline", [PM_FB, PM_DEFAULT]),
        "S": ("IT owner (identities", "a security or cyber exposure", [PM_FB, PM_DEFAULT]),
        "H": ("Legal owner (a statutory or legal deadline", "a legal hold", [PM_FB, PM_DEFAULT]),
        "P": ("Finance owner (suspected fraud or theft", "a payroll cut-off", [PM_FB, PM_DEFAULT]),
    },
    "product-management": {  # a candidate: its sheet is checked below, its playbook is read from candidates/ by the candidate checks
        "D": ("Product owner, with a deputy", "danger to a person", []),
        "F": ("Finance owner (suspected fraud or theft", "suspected fraud or theft", []),
        "L": ("Legal owner (a statutory or legal deadline", "a statutory or legal deadline", []),
        "S": ("Security owner, or IT (a security or cyber exposure", "a security or cyber exposure", []),
        "H": ("Legal owner (a statutory or legal deadline", "a legal hold", []),
        "P": ("Finance owner (suspected fraud or theft", "a payroll cut-off", []),
    },
    "hardware-firmware": {  # a candidate: its sheet is checked below, its playbook is read from candidates/ by the candidate checks
        "D": ("Hardware owner, with a deputy", "danger to a person", []),
        "F": ("Finance owner (suspected fraud or theft", "suspected fraud or theft", []),
        "L": ("Legal owner (a statutory or legal deadline", "a statutory or legal deadline", []),
        "S": ("Security owner, or IT (a security or cyber exposure", "a security or cyber exposure", []),
        "H": ("Legal owner (a statutory or legal deadline", "a legal hold", []),
        "P": ("Finance owner (suspected fraud or theft", "a payroll cut-off", []),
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
        for when, people in fallback:
            for part_, what in ((when, "words"), (people, "people")):
                if not any(part_ in row for row in fallbacks):
                    out.append(f"{dept}: the usual recipient of {duty} has no fallback that covers them: the fallback {what} {part_!r} are missing")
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


# The default case: a new row left unnamed, so the team's accountable owner receives the warning, and that owner is the person
# concerned. The fallback row must then send it to somebody else: for each of the six playbooks that has a new row, who that is.
NEXT_AFTER_OWNER = {
    "customer-experience": [CX_NEXT],
    "legal-compliance": [LEGAL_BOARD, ("for a payroll cut-off", ", the legal owner;")],
    "operations": [OPS_BO],
    "people-culture": [PEO_FB],
    "project-management": [PM_DEFAULT, PM_FB],
    "quality-management": [QM_FIN],
}
OTHER_PERSON = {"customer-experience": "their deputy", "legal-compliance": "the board", "operations": "the business owner",
                "people-culture": "The deputy named in Executive's charter", "project-management": "the sponsor",
                "quality-management": "then the independent escalation"}


def next_problems(root, dept):
    fallbacks = [r[0] for r in routes_table(readme(root, dept)) if r[1].startswith(FALLBACK_CELL)]
    out = []
    for when, people in NEXT_AFTER_OWNER[dept]:
        for part_, what in ((when, "words"), (people, "people")):
            if not any(part_ in f for f in fallbacks):
                out.append(f"{dept}: an unnamed new row whose owner is the person concerned has no next recipient: the fallback {what} {part_!r} are missing")
    if not any(OTHER_PERSON[dept] in people for _, people in NEXT_AFTER_OWNER[dept]):
        out.append(f"{dept}: the next recipient after the owner is not a different person")
    return out


class DefaultCase(unittest.TestCase):
    """Row unnamed and the team's owner concerned: in all six playbooks with a new row the warning goes on to somebody else."""

    def test_the_fallback_row_sends_it_to_somebody_else(self):
        self.assertEqual({d: next_problems(ROOT, d) for d in NEXT_AFTER_OWNER}, {d: [] for d in NEXT_AFTER_OWNER})

    def test_taking_out_the_next_recipient_or_writing_nobody_is_found(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        for dept, pairs in NEXT_AFTER_OWNER.items():
            (tmp / "playbooks" / dept / "AGENTS").mkdir(parents=True)
            for when, people in pairs:
                for words, instead in ((when, "(removed)"), (people, "nobody")):
                    with self.subTest(dept=dept, words=words[:40]):
                        path = tmp / "playbooks" / dept / "AGENTS" / "README.md"
                        shutil.copy(ROOT / "playbooks" / dept / "AGENTS" / "README.md", path)
                        text = Rejection.strip(path.read_text(encoding="utf-8"), words, instead)
                        self.assertNotEqual(text, path.read_text(encoding="utf-8"))
                        path.write_text(text, encoding="utf-8")
                        self.assertTrue(next_problems(tmp, dept), words)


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
    def strip(text, words, instead="(removed)"):
        """Replace the words in the table's rows only, as an editor removing that recipient or fallback would."""
        head, rest = text.split("## People and routes", 1)
        lines = [l.replace(words, instead) if l.startswith("|") else l for l in rest.split("\n")]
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
                for when, people in fallback:
                    for what, words in (("words", when), ("people", people)):
                        with self.subTest(dept=dept, duty=duty, what=what, words=words[:40]):
                            self.fresh(dept)
                            self.edit(dept, lambda t: self.strip(t, words, "nobody" if what == "people" else "(removed)"))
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


# The team sheets of the last Blueprint pairs copy the playbook's row for each urgent duty, one line per duty. Each of the six duties needs its own line, under the row that
# names its recipient, with a usual recipient and a fallback; a line taken out or emptied, or a row that no longer names the recipient, is found.
BLUEPRINT_PAIRS = ("executive-management", "project-management", "product-management", "hardware-firmware")
SHEET_KINDS = {"D": "Danger to a person", "F": "Suspected fraud or theft", "L": "A statutory or legal deadline", "S": "A security or cyber exposure", "H": "A legal hold", "P": "A payroll cut-off"}


PROJECT_EXPOSURE = ("A security or cyber exposure that is only a project's own matter", "A security or cyber exposure that is a portfolio matter, or whose scope is not known")


def kinds_of(dept, key):
    """The lines of one duty: the Project sheet splits a security or cyber exposure by scope, as the playbook's default clause does, so it has two."""
    return PROJECT_EXPOSURE if (dept, key) == ("project-management", "S") else (SHEET_KINDS[key],)


def sheet_problems(dept, sheet):
    import test_department_shared_rules as shared  # the sheet's table is read the way the routing check reads it
    rows = shared.routes_sheet(sheet)
    out = []
    for key in SHEET_KINDS:
        role, words, _ = ROUTES[dept][key]
        for kind in kinds_of(dept, key):
            lines = [r for r in rows if r[1] == kind]
            if len(lines) != 1:
                out.append(f"{dept}: {len(lines)} lines for {kind}")
            elif role not in lines[0][0] or words not in lines[0][0]:
                out.append(f"{dept}: the line for {kind} is not under a playbook row that names {role!r} and {words!r}")
            elif not shared.routes_ids(lines[0][2]) or not shared.routes_ids(lines[0][3]):
                out.append(f"{dept}: the line for {kind} has no usual recipient or no fallback")
    return out


class BlueprintSheets(unittest.TestCase):
    def sheet(self, dept):
        return (ROOT / "blueprint-contract" / "departments" / dept / "README.md").read_text(encoding="utf-8")

    def test_each_urgent_duty_has_a_line_with_a_recipient_and_a_fallback(self):
        for dept in BLUEPRINT_PAIRS:
            self.assertEqual(sheet_problems(dept, self.sheet(dept)), [], dept)

    def test_a_removed_or_emptied_line_or_a_row_that_no_longer_names_the_recipient_is_found(self):
        for dept in BLUEPRINT_PAIRS:
            lines = self.sheet(dept).split("\n")
            for key in SHEET_KINDS:
                for kind in kinds_of(dept, key):
                    n = next(i for i, x in enumerate(lines) if x.startswith("|") and f"| {kind} |" in x)
                    cells = [c.strip() for c in lines[n].strip().strip("|").split(" | ")]
                    role, words, _ = ROUTES[dept][key]
                    for what, line in (("removed", None), ("usual emptied", "| " + " | ".join([cells[0], cells[1], "-", cells[3]]) + " |"),
                                       ("fallback emptied", "| " + " | ".join([cells[0], cells[1], cells[2], "-"]) + " |"),
                                       ("row changed", "| " + " | ".join([cells[0].replace(words, "something else"), cells[1], cells[2], cells[3]]) + " |")):
                        changed = lines[:n] + ([] if line is None else [line]) + lines[n + 1:]
                        self.assertTrue(sheet_problems(dept, "\n".join(changed)), (dept, kind, what))
            self.assertEqual(len(SHEET_KINDS), len(DUTIES))


if __name__ == "__main__":
    unittest.main()
