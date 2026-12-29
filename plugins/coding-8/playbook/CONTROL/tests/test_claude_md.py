"""Contract tests for FORMS/CLAUDE.md: the template survives compaction.

Claude Code reloads the project's root CLAUDE.md (and what it imports) from disk after the context is compacted, so the
rules that apply on every turn, the import of AGENTS.md and the instructions for compaction live there. The checker is a
pure function over text. Each negative test feeds it the real file with one defect introduced and expects exactly that
defect to be reported, so a checker that passes everything fails here.
"""
import re
import unittest
from pathlib import Path

PKG = Path(__file__).resolve().parents[2]
TEMPLATE = PKG / "FORMS" / "CLAUDE.md"
CORE_RULES = PKG / "CORE_RULES.md"

IMPORT_LINE = "@AGENTS.md"
MAX_LINES = 100                      # the Claude Code documentation advises staying under 200
MIN_RULES, MAX_RULES, MAX_RULE_LINES = 8, 11, 2
SHOUTING = re.compile(r"\b(?:MUST|NEVER|ALWAYS|IMPORTANT|CRITICAL|WARNING|DO NOT)\b")
READ_AGENTS = re.compile(r"(?i)\b(?:read|open|load|consult)\b[^\n]*AGENTS\.md")
# One phrase per obligation that the rules restate. If a rule is shortened away, its phrase goes with it.
OBLIGATIONS = {
    "authority (core rule 2)": "Never self-authorise",
    "roles (core rule 3)": "normally do not code",
    "tiers (core rule 5)": "splitting commits never lowers a tier",
    "evidence (core rule 6)": "exact SHA and tree",
    "exit codes (convention 7)": "Never hide an exit code",
    "states (core rule 7)": "paused and blocked are not verified",
    "release (core rule 10)": "protected pipeline",
    "critical DA finding (core rule 10)": "critical DA finding",
    "credentials (core rule 11)": "not sandboxes",
    "cost (core rule 13)": "Missing billing data is not zero spend",
    "disk (core rule 9)": "heavy_run.py",
    "security (core rule 14)": "cannot pass",
    "delegated capability before asking (lead)": "delegated capability and budget",
    "one precise question (lead)": "`Waiting on you`",
    "release mode (delivery profile)": "`protected_ci`",
    "unattended cycle (delivery profile)": "without waiting for a routine click",
    "ask-first exceptions (delivery profile)": "Ask first before",
    "governance path (runtime)": "trusted governance path",
}
COMPACT_KEEP = ("task card ID", "frozen SHA", "open findings", "exit codes", "next safe action")


def section(text, heading):
    """The lines under a heading, up to the next heading of the same or a higher level."""
    lines = text.splitlines()
    level = len(heading) - len(heading.lstrip("#"))
    try:
        start = lines.index(heading)
    except ValueError:
        return None
    body = []
    for line in lines[start + 1:]:
        m = re.match(r"(#+) ", line)
        if m and len(m.group(1)) <= level:
            break
        body.append(line)
    return body


def rule_blocks(body):
    blocks = []
    for line in body:
        if re.match(r"\d+\. ", line):
            blocks.append([line])
        elif line.startswith("   ") and blocks:
            blocks[-1].append(line)
    return blocks


def check_template(text):
    errs, lines = [], text.splitlines()
    if lines.count(IMPORT_LINE) != 1:
        errs.append("needs exactly one line '@AGENTS.md' on its own")
    if [l for l in lines if l.strip().startswith("@") and l.strip() != IMPORT_LINE]:
        errs.append("has an import other than AGENTS.md")
    if any(READ_AGENTS.search(l) for l in lines if l.strip() != IMPORT_LINE):
        errs.append("tells the agent to read AGENTS.md instead of importing it")
    if len(lines) > MAX_LINES:
        errs.append("has %d lines, over the limit of %d" % (len(lines), MAX_LINES))
    rules = section(text, "## Rules for every turn")
    if rules is None:
        errs.append("has no 'Rules for every turn' section")
        rules = []
    blocks = rule_blocks(rules)
    if not MIN_RULES <= len(blocks) <= MAX_RULES:
        errs.append("has %d numbered rules, wanted %d to %d" % (len(blocks), MIN_RULES, MAX_RULES))
    for b in blocks:
        if len(b) > MAX_RULE_LINES:
            errs.append("rule starting '%s' has %d lines, over %d" % (b[0][:30], len(b), MAX_RULE_LINES))
    body = "\n".join(rules)
    if SHOUTING.search(body):
        errs.append("rules contain a shouting word")
    for name, phrase in OBLIGATIONS.items():
        if phrase not in body:
            errs.append("rules lost their statement of %s" % name)
    compact = section(text, "# Compact instructions")
    if compact is None:
        errs.append("has no 'Compact instructions' heading")
    else:
        for need in COMPACT_KEEP:
            if need not in "\n".join(compact):
                errs.append("Compact instructions do not name: %s" % need)
    if "[Project name]" not in text or "[installed playbook path]" not in text:
        errs.append("lost its project placeholders")
    return errs


class RealFile(unittest.TestCase):
    def setUp(self):
        self.text = TEMPLATE.read_text(encoding="utf-8")

    def test_template_passes_every_check(self):
        self.assertEqual([], check_template(self.text))

    def test_the_import_is_on_its_own_line_once(self):
        self.assertEqual(1, self.text.splitlines().count(IMPORT_LINE))

    def test_what_the_old_paragraphs_said_is_still_there(self):
        for kept in ("## Start here", "## Project-specific pointers", "`MEMORY_INDEX.md`", "`RESUME_POINT.md`", "an externally authenticated, active elevated decision",
                     "a file an agent can edit never switches it", "new ideas go to the backlog"):
            self.assertIn(kept, self.text)

    def test_the_form_stays_short(self):
        self.assertLess(len(self.text.split()), 700)           # test_playbook_contract.py holds the same limit for the root forms

    def test_core_rules_still_has_the_seventeen_rules_that_the_template_restates(self):
        core = CORE_RULES.read_text(encoding="utf-8")
        self.assertEqual(list(range(1, 18)), sorted(int(m.group(1)) for m in re.finditer(r"(?m)^- \*\*(\d+)\.\*\*", core)))


class NegativeControls(unittest.TestCase):
    def setUp(self):
        self.text = TEMPLATE.read_text(encoding="utf-8")

    def assertReported(self, text, needle):
        errs = check_template(text)
        self.assertTrue(any(needle in e for e in errs), "%r not reported in %s" % (needle, errs))

    def test_missing_import(self):
        self.assertReported(self.text.replace("@AGENTS.md\n", ""), "exactly one line")

    def test_import_not_on_its_own_line(self):
        self.assertReported(self.text.replace("@AGENTS.md\n", "See @AGENTS.md here\n"), "exactly one line")

    def test_second_import(self):
        self.assertReported(self.text.replace("@AGENTS.md\n", "@AGENTS.md\n" "@CORE_RULES.md\n"), "import other than")

    def test_an_instruction_to_read_instead_of_import(self):
        self.assertReported(self.text.replace("## Start here\n", "## Start here\n\n- Read `AGENTS.md` first.\n", 1), "instead of importing")

    def test_too_many_lines(self):
        self.assertReported(self.text + "\n" * 60 + "extra line\n", "over the limit")

    def test_shouting_word_in_the_rules(self):
        self.assertReported(self.text.replace("Never self-authorise", "NEVER self-authorise", 1), "shouting")

    def test_a_rule_of_three_lines(self):
        longer = self.text.replace("\n6. Release:", "\n   One line too many.\n   And another.\n6. Release:", 1)
        self.assertReported(longer, "lines, over 2")

    def test_too_few_rules(self):
        text = self.text
        for n in (11, 10, 9, 8):
            text = re.sub(r"(?m)^%d\. .*\n" % n, "", text)
        self.assertReported(text, "numbered rules")

    def test_no_rules_section(self):
        self.assertReported(self.text.replace("## Rules for every turn", "## Notes"), "Rules for every turn")

    def test_each_obligation_is_enforced(self):
        for name, phrase in OBLIGATIONS.items():
            with self.subTest(name):
                self.assertReported(self.text.replace(phrase, "removed", 1), name)

    def test_compact_instructions_missing(self):
        self.assertReported(self.text.replace("# Compact instructions", "# Notes"), "Compact instructions")

    def test_each_compact_item_is_checked(self):
        for need in COMPACT_KEEP:
            with self.subTest(need):
                head, tail = self.text.split("# Compact instructions", 1)
                self.assertReported(head + "# Compact instructions" + tail.replace(need, "something", 1), need)

    def test_lost_placeholder(self):
        self.assertReported(self.text.replace("[installed playbook path]", "/x"), "placeholders")


if __name__ == "__main__":
    unittest.main()
