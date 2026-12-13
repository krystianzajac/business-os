"""The GTM 1.4 hand-off check: each case is one way a review or an approval was skipped, and must be refused.

Run: python3 -I -m unittest discover -s tests -p 'test_gtm_next_handoff.py'
"""
from __future__ import annotations

import copy
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "playbooks" / "gtm"
SCRIPT = FOLDER / "VALIDATION" / "check_handoff.py"
CLAIM = "Invoices go out the same day, for jobs closed before 5 pm."
DRAFT = "Less paperwork for small teams.\n" + CLAIM + " Book a call to see it.\n"
SHA = hashlib.sha256(DRAFT.encode()).hexdigest()
OLD = "0" * 64
REGISTER = {"revision": "r12", "claims": [
    {"id": "C1", "status": "APPROVED", "wording": CLAIM, "qualifier": "for jobs closed before 5 pm", "expires": "2099-01-01", "surfaces": []},
    {"id": "C2", "status": "APPROVED_WITH_LIMITS", "wording": "Set up in one day.", "qualifier": "", "expires": "2099-01-01", "surfaces": ["web page"]},
]}
HANDOFF = {
    "author": "writer", "surface": "email", "artifact_sha256": SHA, "register_revision": "r12",
    "claims": [{"id": "C1", "sentence": CLAIM}],
    "renders": [{"form": "email preview, phone width", "artifact_sha256": SHA, "seen_by": "challenger"}],
    "reviews": [
        {"kind": "checks", "by": "check_handoff", "artifact_sha256": SHA, "verdict": "PASS", "conditions": []},
        {"kind": "challenge", "by": "challenger", "artifact_sha256": SHA, "verdict": "PASS", "conditions": []},
    ],
    "request": {"gates": ["publish"]},
    "approvals": [{"gate": "publish", "by": "owner", "artifact_sha256": SHA}],
}


class Handoff(unittest.TestCase):
    def run_it(self, step, handoff=HANDOFF, register=REGISTER, draft=DRAFT):
        with tempfile.TemporaryDirectory() as d:
            paths = []
            for name, body in (("h.json", json.dumps(handoff)), ("r.json", json.dumps(register)), ("d.txt", draft)):
                p = Path(d) / name
                p.write_bytes(body.encode())
                paths.append(str(p))
            r = subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), step, *paths], capture_output=True, text=True, timeout=30)
        return r.returncode, r.stdout + r.stderr

    def changed(self, **fields):
        return {**copy.deepcopy(HANDOFF), **fields}

    def refused(self, why, step, **inputs):
        code, out = self.run_it(step, **inputs)
        self.assertEqual(code, 1, out)
        self.assertIn(why, out)

    def with_draft(self, draft, sentence):
        sha = hashlib.sha256(draft.encode()).hexdigest()
        text = json.dumps(HANDOFF).replace(SHA, sha)
        return {"draft": draft, "handoff": {**json.loads(text), "claims": [{"id": "C1", "sentence": sentence}]}}

    def test_a_complete_hand_off_passes_each_step(self):
        for step in ("challenge", "approver", "publish"):
            self.assertEqual(self.run_it(step)[0], 0, step)

    # A1
    def test_a_paraphrase_fails_until_the_register_changes(self):
        new = "Invoices are sent the same day, for jobs closed before 5 pm."
        inputs = self.with_draft(DRAFT.replace(CLAIM, new), new)
        self.refused("not the approved wording", "challenge", **inputs)
        register = copy.deepcopy(REGISTER)
        register["claims"][0]["wording"] = new
        self.assertEqual(self.run_it("challenge", register=register, **inputs)[0], 0)

    def test_a_moved_qualifier_or_added_words_fail(self):
        for new in ("Invoices go out the same day. This is for jobs closed before 5 pm.", "It is certain that " + CLAIM):
            self.refused("not the approved wording", "challenge", **self.with_draft(DRAFT.replace(CLAIM, new), new))
        hidden = self.with_draft(DRAFT.replace(CLAIM, "Nobody says: " + CLAIM), CLAIM)
        self.refused("not a whole sentence of the draft", "challenge", **hidden)

    def test_a_register_entry_that_leaves_its_qualifier_out_fails(self):
        register = copy.deepcopy(REGISTER)
        register["claims"][0]["qualifier"] = "in the UK"
        self.refused("qualifier is not in its wording", "challenge", register=register)

    def test_the_register_revision_is_recorded_and_current(self):
        for revision in ("", "r11"):
            self.refused("register revision", "challenge", handoff=self.changed(register_revision=revision))

    def test_only_a_live_claim_on_an_allowed_surface_is_used(self):
        for field, value, why in (("status", "PROPOSED", "status"), ("status", "BLOCKED", "status"), ("expires", "2020-01-01", "expired")):
            register = copy.deepcopy(REGISTER)
            register["claims"][0][field] = value
            self.refused(why, "challenge", register=register)
        limited = self.with_draft("Set up in one day.\n", "Set up in one day.")
        limited["handoff"]["claims"][0]["id"] = "C2"
        self.refused("surface", "challenge", **limited)
        limited["handoff"]["surface"] = "web page"
        self.assertEqual(self.run_it("challenge", **limited)[0], 0)
        self.refused("not in the register", "challenge", handoff=self.changed(claims=[{"id": "C9", "sentence": CLAIM}]))

    # A2
    def test_a_request_names_exactly_one_gate(self):
        for gates in ([], ["publish", "send_or_spend"], ["everything"]):
            self.refused("exactly one gate", "approver", handoff=self.changed(request={"gates": gates}))

    def test_one_yes_never_carries_over(self):
        self.refused("no approval for send_or_spend", "send_or_spend")
        wording = self.changed(approvals=[{"gate": "wording", "by": "owner", "artifact_sha256": SHA}])
        self.refused("no approval for publish", "publish", handoff=wording)

    def test_an_approval_is_for_this_version_and_not_by_its_author(self):
        for gap in ({"artifact_sha256": OLD}, {"by": "writer"}, {"by": "challenger"}):
            self.refused("no approval for publish", "publish",
                         handoff=self.changed(approvals=[{**HANDOFF["approvals"][0], **gap}]))

    # A3
    def test_a_review_of_the_source_alone_is_incomplete(self):
        self.refused("no render", "challenge", handoff=self.changed(renders=[]))
        old = [{**HANDOFF["renders"][0], "artifact_sha256": OLD}]
        self.refused("no render", "challenge", handoff=self.changed(renders=old))
        mine = [{**HANDOFF["renders"][0], "seen_by": "writer"}]
        self.refused("challenger did not open a render", "approver", handoff=self.changed(renders=mine))

    # A4
    def test_the_challenge_is_neither_skipped_nor_first(self):
        checks, challenge = HANDOFF["reviews"]
        self.refused("no independent challenge", "approver", handoff=self.changed(reviews=[checks]))
        self.refused("before the checks passed", "approver", handoff=self.changed(reviews=[challenge, checks]))
        self.refused("before the checks passed", "approver", handoff=self.changed(reviews=[{**checks, "verdict": "FAIL"}, challenge]))
        self.refused("no independent challenge", "approver", handoff=self.changed(reviews=[checks, {**challenge, "by": "writer"}]))
        self.refused("another version", "publish", handoff=self.changed(
            reviews=[{**r, "artifact_sha256": OLD} for r in HANDOFF["reviews"]]))

    # A5
    def test_a_conditional_pass_is_a_fail_until_its_reviewer_confirms_each_condition(self):
        def reviews(**confirmed):
            old = [{**r, "artifact_sha256": OLD} for r in copy.deepcopy(HANDOFF["reviews"])]
            old[1].update(verdict="PASS_WITH_CONDITIONS", conditions=[{"text": "Fix the crop", "confirmed_by": "", "confirmed_sha256": "", **confirmed}])
            return old + [copy.deepcopy(HANDOFF["reviews"][0])]          # the checks, run again on the corrected version
        done = {"confirmed_by": "challenger", "confirmed_sha256": SHA}
        self.assertEqual(self.run_it("publish", handoff=self.changed(reviews=reviews(**done)))[0], 0)
        for gap in ({}, {**done, "confirmed_by": "writer"}, {**done, "confirmed_sha256": OLD}):
            self.refused("condition not confirmed", "publish", handoff=self.changed(reviews=reviews(**gap)))
        none = reviews()
        none[1]["conditions"] = []
        self.refused("lists no condition", "publish", handoff=self.changed(reviews=none))
        self.refused("checks of this version", "publish", handoff=self.changed(reviews=reviews(**done)[:2]))

    def test_the_latest_checks_of_a_version_count(self):
        checks, challenge = HANDOFF["reviews"]
        for verdict in ("FAIL", "PASS_WITH_CONDITIONS", "", "pass"):
            bad = {**checks, "verdict": verdict}
            for step in ("approver", "publish"):
                self.refused("before the checks passed", step, handoff=self.changed(reviews=[checks, bad, challenge]))
                self.refused("checks of this version", step, handoff=self.changed(reviews=[checks, challenge, bad]))
        fixed = [{**checks, "verdict": "FAIL"}, checks, challenge]
        self.assertEqual(self.run_it("publish", handoff=self.changed(reviews=fixed))[0], 0)
        other = {**checks, "verdict": "FAIL", "artifact_sha256": OLD}
        self.assertEqual(self.run_it("publish", handoff=self.changed(reviews=[checks, challenge, other]))[0], 0)

    def test_one_actor_has_one_spelling_in_every_role(self):
        def named(role, name):
            h = copy.deepcopy(HANDOFF)
            if role == "author":
                h["author"] = name
            elif role == "confirmed_by":
                h["reviews"][1]["conditions"] = [{"text": "x", "confirmed_by": name, "confirmed_sha256": SHA}]
            else:
                {"reviews": h["reviews"][1], "renders": h["renders"][0], "approvals": h["approvals"][0]}[role]["seen_by" if role == "renders" else "by"] = name
            return h
        for role in ("author", "reviews", "renders", "approvals", "confirmed_by"):
            for name in ("Writer", "writer ", " writer", "wri ter", "writer\u200b", "wr\u0456ter", "writer\n", "\uff57riter", "writer."):
                code, out = self.run_it("publish", handoff=named(role, name))
                self.assertEqual(code, 2, (role, name, out))
                self.assertIn("is not an actor ID", out)
        for name in ("agent:gtm-writer", "person:a.b", "check_handoff", "7"):
            self.assertEqual(self.run_it("publish", handoff=named("author", name))[0], 0, name)

    def test_the_latest_challenge_counts(self):
        failed = {**HANDOFF["reviews"][1], "verdict": "FAIL"}
        self.refused("the latest challenge is FAIL", "publish", handoff=self.changed(reviews=HANDOFF["reviews"] + [failed]))

    def test_a_changed_draft_or_an_unusable_file_never_passes(self):
        self.refused("draft is not the version", "publish", draft=DRAFT + "One more line.\n")
        for broken in ([], {}, self.changed(claims="none"), self.changed(reviews=[None]), {**HANDOFF, "note": "x"}):
            code, out = self.run_it("publish", handoff=broken)
            self.assertEqual(code, 2, out)
            self.assertNotIn("Traceback", out)
        self.assertEqual(self.run_it("everything")[0], 2)


class Page(unittest.TestCase):
    def test_the_page_states_the_limits_and_links_the_shared_rules(self):
        text = (FOLDER / "OPERATIONS" / "REVIEW_AND_APPROVALS.md").read_text(encoding="utf-8")
        for needed in ("core/STOPS_AND_GATES.md", "check_handoff.py", "It grants no authority.", "PASS_WITH_CONDITIONS",
                       "cannot see a claim that the author did not list", "does not prove who", "the actor ID from the authority record", "the latest checks of this version"):
            self.assertIn(needed, text)


class WorkedExamples(unittest.TestCase):
    """The templates' invented claims and copy follow the rule that the check enforces."""

    run_it = Handoff.run_it

    def rows(self, name):
        text = (FOLDER / "TEMPLATES" / name).read_text(encoding="utf-8").split("\n## Worked example")[1]
        return [[c.strip() for c in line.strip("|").split("|")] for line in text.splitlines() if line.startswith("|")]

    def register(self):
        claims = []
        for row in self.rows("POSITIONING_AND_MESSAGING.md"):
            if len(row) == 9 and row[0].startswith("FH-C-") and row[6].startswith("APPROVED"):
                quoted = re.findall(r'"([^"]+)"', row[4])
                self.assertTrue(quoted or row[4] == "None", row[0])
                claims.append({"id": row[0], "status": "APPROVED", "wording": row[1], "qualifier": quoted[0] if quoted else "",
                               "expires": "2099-01-01", "surfaces": []})
        self.assertEqual(len(claims), 10)
        return {"revision": "r12", "claims": claims}

    def assert_passes(self, copy_text, ids, register):
        wording = {c["id"]: c["wording"] for c in register["claims"]}
        sha = hashlib.sha256(copy_text.encode()).hexdigest()
        handoff = {**json.loads(json.dumps(HANDOFF).replace(SHA, sha)), "claims": [{"id": i, "sentence": wording[i]} for i in ids]}
        code, out = self.run_it("challenge", handoff=handoff, register=register, draft=copy_text)
        self.assertEqual(code, 0, out)

    def copy_with_claims(self):
        """Each piece of example copy that names its claims: (where, copy, claim IDs). Internal notes are left out."""
        tables = (("OUTBOUND_SEQUENCES.md", 6, 3, 4), ("CAMPAIGN_BRIEF.md", 6, 1, 2), ("DISCOVERY_AND_DEMO.md", 6, 3, 4),
                  ("OBJECTION_HANDLING_AND_BATTLECARDS.md", 9, 6, 7), ("OBJECTION_HANDLING_AND_BATTLECARDS.md", 2, 1, 1),
                  ("POSITIONING_AND_MESSAGING.md", 5, 1, 3), ("POSITIONING_AND_MESSAGING.md", 4, 0, 1), ("POSITIONING_AND_MESSAGING.md", 6, 3, 4))
        for name, width, text, claim in tables:
            for row in self.rows(name):
                ids = re.findall(r"FH-C-\d+", row[claim]) if len(row) == width else []
                decision = name.startswith("POSITIONING") and row[0].isdigit()
                if not ids or decision or (width == 2 and row[0] != "What to say"):
                    continue
                quoted = re.findall(r'"([^"]+)"', row[text])
                yield name, row[text] if name.startswith("POSITIONING") else "\n".join(quoted), ids
        page = (FOLDER / "TEMPLATES" / "POSITIONING_AND_MESSAGING.md").read_text(encoding="utf-8").split("\n## Worked example")[1]
        for line in re.findall(r"^- \*\*(?:One line|Short|Long):\*\* (.+)$", page, re.M):
            yield "pitch", line, re.findall(r"FH-C-\d+", line)
        value = page.split("### 3. Value proposition")[1].split("###")[0]
        yield "value proposition", re.sub(r"(?m)^- \*\*[^*]+\*\* ", "", value), re.findall(r"FH-C-\d+", value)
        answer = {r[0]: r[1] for r in self.rows("SEO_AND_AI_SEARCH_BRIEF.md") if len(r) == 2}
        yield "search answer", answer["Direct answer"].strip('"'), re.findall(r"FH-C-\d+", answer["Claims"])

    def test_all_example_copy_that_uses_an_approved_claim_passes(self):
        register, seen = self.register(), []
        approved = {c["id"] for c in register["claims"]}
        for name, text, ids in self.copy_with_claims():
            if set(ids) <= approved:
                with self.subTest(name, ids=ids):
                    self.assert_passes(text, ids, register)
                seen.append(name)
        self.assertEqual(len(seen), 31, seen)

    def test_the_battlecards_carry_the_same_wording(self):
        wording = {c["id"]: c["wording"] for c in self.register()["claims"]}
        rows = [r for r in self.rows("OBJECTION_HANDLING_AND_BATTLECARDS.md") if len(r) == 6 and r[0].startswith("FH-C-")]
        self.assertEqual(len(rows), 8)
        for row in rows:
            self.assertEqual(row[1], wording[row[0]])

    def test_open_decisions_come_just_before_the_checklist(self):
        pages = [p for p in (FOLDER / "TEMPLATES").glob("*.md") if "### Draft quality" in p.read_text(encoding="utf-8")]
        self.assertEqual(len(pages), 17)
        for page in pages:
            self.assertIn('"Open decisions and next actions", just before the completed checklist', page.read_text(encoding="utf-8"), page.name)


if __name__ == "__main__":
    unittest.main()
