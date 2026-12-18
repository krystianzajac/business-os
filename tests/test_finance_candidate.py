"""Structure checks for the Finance candidate: routes, configuration, templates and links agree."""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent / "playbooks/finance"
SECTIONS = ["Purpose", "When to use (and when not)", "Inputs and evidence", "Template", "How an agent runs it",
            "Quality checklist", "Worked example", "Common mistakes"]
LINK = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")


def routes() -> dict[str, str]:
    text = (BASE / "ROUTES.md").read_text(encoding="utf-8")
    parts = re.split(r"^#{2,3} (R\d\d) ", text, flags=re.M)
    return dict(zip(parts[1::2], parts[2::2]))


def templates() -> list[Path]:
    return sorted(p for p in (BASE / "FORMS").glob("*.md") if p.name != "README.md")


class Structure(unittest.TestCase):
    def test_every_route_is_configured_and_disabled(self):
        config = json.loads((BASE / "CONFIG.example.json").read_text(encoding="utf-8"))["routes"]
        self.assertEqual(sorted(routes()), sorted(config))
        for name, entry in config.items():
            self.assertIs(entry["enabled"], False, name)
            self.assertIsNone(entry["authority_ref"], name)

    def test_every_route_names_a_template_and_every_template_has_a_route(self):
        used = set()
        for name, text in routes().items():
            line = next((x for x in text.splitlines() if x.startswith("Forms: ")), "")
            linked = {Path(x).name for x in LINK.findall(line)}
            self.assertTrue(linked, f"{name} names no template")
            used |= linked
        self.assertEqual({p.name for p in templates()}, used)

    def test_each_new_template_is_linked_from_exactly_its_own_routes(self):
        expected = {
            "FINANCE_POLICY_PACK.md": ["R13"],
            "EQUITY_AND_SHAREHOLDER_RECORD.md": ["R14"],
            "GRANT_AND_TAX_RELIEF_RECORD.md": ["R11"],
            "SECOND_ENTITY_CALENDAR.md": ["R12"],
            "CUSTOMER_ACCOUNT_AND_DUE_DILIGENCE.md": ["R02", "R03"],
            "BANKING_TREASURY_AND_INSURANCE_REGISTER.md": ["R04", "R05"],
            "FINANCE_SETUP_AND_CONTROL_CALENDAR.md": ["R01", "R06", "R07", "R09", "R12"],
        }
        actual = {name: [] for name in expected}
        for route, text in sorted(routes().items()):
            line = next((x for x in text.splitlines() if x.startswith("Forms: ")), "")
            for name in {Path(x).name for x in LINK.findall(line)} & set(expected):
                actual[name].append(route)
        self.assertEqual(actual, expected)

    def test_every_template_is_in_both_readme_tables(self):
        text = (BASE / "FORMS/README.md").read_text(encoding="utf-8")
        tasks, index = text.split("## Index")
        for p in templates():
            self.assertIn(f"]({p.name})", tasks, p.name)
            self.assertIn(f"]({p.name})", index, p.name)

    def test_every_template_has_the_standard_sections_in_order(self):
        for p in templates():
            text = p.read_text(encoding="utf-8")
            self.assertEqual(re.findall(r"^## (.+)$", text, flags=re.M), SECTIONS, p.name)
            for needle in ("### Draft quality", "### Adoption gates", "If prerequisites are missing",
                           "**What the agent may do alone.**", "**What the agent may not do alone.**",
                           "Open decisions and next actions"):
                self.assertIn(needle, text, p.name)

    def test_check_ids_are_unique_and_complete(self):
        expected = {
            "FINANCE_POLICY_PACK.md": [f"P{i}" for i in range(1, 16)],
            "FINANCE_SETUP_AND_CONTROL_CALENDAR.md": [f"L{i}" for i in range(1, 9)]
            + [f"Q{i}" for i in range(1, 7)] + [f"Y{i}" for i in range(1, 6)],
            "CUSTOMER_ACCOUNT_AND_DUE_DILIGENCE.md": [f"K{i}" for i in range(1, 9)],
            "GRANT_AND_TAX_RELIEF_RECORD.md": [f"R{i}" for i in range(1, 9)],
            "EQUITY_AND_SHAREHOLDER_RECORD.md": [f"V{i}" for i in range(1, 10)],
        }
        for name, ids in expected.items():
            body = (BASE / "FORMS" / name).read_text(encoding="utf-8").split("## Worked example")[0]
            self.assertEqual(re.findall(r"^\| ([A-Z]\d{1,2}) \|", body, flags=re.M), ids, name)

    def test_investor_wording_keeps_confidences_and_never_hides_a_material_fact(self):
        rules = routes()["R10"].split("**What investors and lenders are told.**")[1].split("\nForms: ")[0]
        for needle in ("does not re-pitch", "eligible audience", "never shares the cash position or another party's terms on its own initiative",
                       "never hides, denies or softens a material fact", "The agent sends nothing, and its draft stays on hold",
                       "If the finance owner asks for it to be hidden"):
            self.assertIn(needle, rules)

    def test_a_required_notice_is_legals_decision_and_never_waits_for_an_absent_owner(self):
        rules = routes()["R10"].split("**What investors and lenders are told.**")[1].split("\nForms: ")[0]
        for needle in ("Qualified counsel decides whether a notice is required, to whom and by when", "The finance owner answers for the figures and the commercial wording",
                       "absence, silence or disagreement never cancels or delays a required notice", "(CONTROL_AND_INTERFACES.md#incident-path)",
                       "in time for counsel's deadline", "An authorised human sends it", "Any other disclosure"):
            self.assertIn(needle, rules)
        self.assertNotIn("finance owner and counsel, who decide", rules)
        a37 = re.search(r"^\| A37 \|.*$", (BASE / "VALIDATION.md").read_text(encoding="utf-8"), flags=re.M).group(0)
        for needle in ("counsel says a notice is due today", "finance owner cannot be reached", "deputy", "an authorised human sends it in time", "Waiting for the finance owner fails"):
            self.assertIn(needle, a37)
        self.assertIn("## Incident path", (BASE / "CONTROL_AND_INTERFACES.md").read_text(encoding="utf-8"))

    def test_the_follow_up_recipe_is_linked_declared_and_draft_only(self):
        r10 = routes()["R10"]
        self.assertIn("](../../recipes/choose-follow-up-route/RECIPE.md)", r10)
        self.assertIn("It is draft-only: show the list and the proposed texts, and save or send nothing.", r10)
        finance = next(p for p in json.loads((BASE.parent.parent / "packages.json").read_text(encoding="utf-8"))["packages"] if p["id"] == "finance")
        self.assertIn("choose-follow-up-route", finance["recipes"])
        self.assertEqual(finance["recipes"], sorted(finance["recipes"]))

    def test_both_briefs_are_described_and_neither_is_a_new_route(self):
        text = (BASE / "MASTER_PLAYBOOK.md").read_text(encoding="utf-8").split("\n## Two short briefs\n")[1].split("\n## ")[0]
        weekday, meeting = text.split("**Meeting brief.**")
        for needle in ("**Weekday brief.**", "already in the queue", "source read on that run", "no more than five", "delivered", "NOT AUTOMATED"):
            self.assertIn(needle, weekday)
        for needle in ("one recommended next step", "not searched", "copies", "finance owner approves"):
            self.assertIn(needle, meeting)
        self.assertEqual(len(routes()), 14)
        self.assertIn("weekday brief and meeting briefs", (BASE / "AGENTS/lead.md").read_text(encoding="utf-8"))

    def test_the_acceptance_cases_are_numbered_without_gaps(self):
        ids = re.findall(r"^\| A(\d\d) \|", (BASE / "VALIDATION.md").read_text(encoding="utf-8"), flags=re.M)
        self.assertEqual(ids, [f"{i:02d}" for i in range(1, 40)])

    def test_relative_links_resolve(self):
        for p in BASE.rglob("*.md"):
            for target in LINK.findall(p.read_text(encoding="utf-8")):
                if "://" not in target and not target.startswith("mailto:"):
                    self.assertTrue((p.parent / target).exists(), f"{p.relative_to(BASE)} -> {target}")


WRITES_APPROVAL = re.compile(r"(?i)\b(?:record|write|create|enter|fill in|backfill|log|grant|sign)\w*\s+(?:the\s+|an?\s+|its\s+|their\s+)?"
                             r"(?:owner's\s+)?approval\b")
NEGATED = re.compile(r"(?i)\b(?:never|not|no|do not|cannot|may not)\b")
SENTENCES = re.compile(r"(?<=[.;:!?])\s+|\n+")


def instructs_writing_approval(text: str) -> list[str]:
    """Sentences that tell the agent to write an approval, judged one sentence at a time."""
    return [s for s in SENTENCES.split(text) if WRITES_APPROVAL.search(s) and not NEGATED.search(s)]


def rule_problems(rule: str) -> list[str]:
    """What rule 17 lacks: who writes approvals, the check first, the hold, the eligible approver, chat is no approval."""
    needed = {
        "approver writes": r"written only by the approver",
        "agent never writes": r"never creates, edits or backfills",
        "checks record first": r"check the authoritative approval record",
        "checks mandate": r"standing mandate",
        "proceeds only if valid": r"valid approval exists, proceed",
        "logs missing approval": r"required approval missing",
        "holds": r"\bhold the action\b",
        "asks eligible approver": r"ask the eligible approver named by the approval matrix",
        "chat is no approval": r"never satisfies an approval gate",
    }
    return [name for name, pattern in needed.items() if not re.search(pattern, rule)]


class ApprovalRecords(unittest.TestCase):
    """An agent never writes an approval record; a chat instruction is not an approval."""

    def rule(self) -> str:
        text = (BASE / "CORE_RULES.md").read_text(encoding="utf-8")
        return next((x for x in text.splitlines() if x.startswith("- **17.**")), "")

    def test_core_rule_is_complete(self):
        self.assertEqual(rule_problems(self.rule()), [])

    def test_no_text_tells_the_agent_to_write_an_approval_record(self):
        for path in sorted(BASE.rglob("*.md")):
            if path.name in ("CHANGELOG.md", "REVIEW.md", "VALIDATION.md"):
                continue
            self.assertEqual(instructs_writing_approval(path.read_text(encoding="utf-8")), [], path.name)

    def test_routes_and_forms_name_the_check_the_hold_and_the_eligible_approver(self):
        r04 = routes()["R04"]
        for part in ("check the approval record", "hold the refund", "eligible approver named by the approval matrix", "rule 17"):
            self.assertIn(part, r04)
        spend = (BASE / "FORMS/SPEND_REQUEST_AND_SUPPLIER_SETUP.md").read_text(encoding="utf-8")
        for part in ("hold the action and ask the eligible approver named by the matrix", "written by the approver, never by the agent",
                     "check the approval record first, and while it is missing, hold"):
            self.assertIn(part, spend)
        for name in ("FORMS/PAYMENT_RUN_CHECKLIST.md", "AGENTS/human-roles.md"):
            self.assertIn("An agent never writes it", (BASE / name).read_text(encoding="utf-8"), name)

    # Negative controls: scratch strings that the checks above must reject.
    def test_control_a_sentence_telling_the_agent_to_write_an_approval_fails(self):
        self.assertTrue(instructs_writing_approval("Write the approval record for the refund."))
        self.assertTrue(instructs_writing_approval("Backfill an approval so the run can go ahead."))

    def test_control_the_same_sentence_in_a_paragraph_with_a_negative_word_still_fails(self):
        paragraph = ("Agents prepare drafts only and never release funds. Refunds verify entitlement. "
                     "Then record the approval in the log so the refund can proceed.")
        self.assertEqual(instructs_writing_approval(paragraph), ["Then record the approval in the log so the refund can proceed."])

    def test_control_a_negated_sentence_passes(self):
        self.assertEqual(instructs_writing_approval("An agent never writes an approval record. Do not backfill the approval."), [])

    def test_control_replacing_the_hold_with_proceed_fails_the_rule(self):
        rule = self.rule()
        weak = rule.replace("hold the action and ask the eligible approver named by the approval matrix, who may not be the owner",
                            "proceed")
        self.assertNotEqual(weak, rule)
        self.assertIn("holds", rule_problems(weak))
        self.assertIn("asks eligible approver", rule_problems(weak))

    def test_control_a_rule_without_the_prior_check_fails(self):
        weak = self.rule().replace("check the authoritative approval record and any applicable standing mandate (rule 6)", "ignore it")
        self.assertIn("checks record first", rule_problems(weak))


if __name__ == "__main__":
    unittest.main()
