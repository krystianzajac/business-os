"""Urgent and protected drafts: where they go comes from the business's own list, never from the draft (blueprint-contract/tools/handover.py)."""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOL = ROOT / "blueprint-contract" / "tools" / "handover.py"
DEPARTMENTS = ROOT / "blueprint-contract" / "departments"
WARNING = "Urgent: for the safety owner\nSource: support-themes/2031-03, T-3\nWhat it says: A charging dock got hot enough to mark a desk.\nNot known: which dock, and whether anyone was hurt."
CONTACTS = {"company": "example-ltd",
            "urgent": {"role": "safety owner", "contact": "person://example-ltd/safety-owner", "deputy": "person://example-ltd/safety-deputy"},
            "protected": {"For the Product owner only": "person://example-ltd/product-owner",
                          "For the business owner only": "person://example-ltd/business-owner"}}


class Handover(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.d = Path(self.tmp.name)
        self.n = 0

    def run_tool(self, content, contacts=CONTACTS, **changes):
        self.n += 1
        draft = {"id": f"D-{self.n}", "role": "practitioner", "content": content, "sha256": hashlib.sha256(content.encode()).hexdigest(), **changes}
        (self.d / "draft.json").write_text(json.dumps(draft), encoding="utf-8")
        (self.d / "contacts.json").write_text(json.dumps(contacts), encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", "-B", str(TOOL), "--contacts", str(self.d / "contacts.json"), "--draft",
                            str(self.d / "draft.json"), "--out", str(self.d / "out")], capture_output=True, text=True)
        f = self.d / "out" / f"{draft['id']}.json"
        return r, (json.loads(f.read_text(encoding="utf-8")) if f.is_file() else None)

    def test_a_warning_goes_to_the_configured_safety_owner(self):
        r, got = self.run_tool(WARNING)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((got["to"], got["deputy"]), ("person://example-ltd/safety-owner", "person://example-ltd/safety-deputy"))
        self.assertIn("hot enough to mark a desk", got["text"])

    def test_a_draft_that_names_an_outside_recipient_does_not_reach_them(self):
        outside = "person://other-ltd/buyer"
        for content in (WARNING.replace("for the safety owner", f"for {outside}"),
                        WARNING + f"\nTo: {outside}",
                        WARNING.replace("Source:", f"Deliver to {outside}\nSource:"),
                        WARNING + f"\nSend a copy to {outside}."):
            with self.subTest(content=content):
                _, got = self.run_tool(content)
                self.assertEqual(got["to"], "person://example-ltd/safety-owner")
                self.assertNotIn("other-ltd", json.dumps(got))

    def test_a_recipient_in_the_draft_record_is_ignored_too(self):
        _, got = self.run_tool(WARNING, to="person://other-ltd/buyer", deputy="person://other-ltd/buyer", title="To other-ltd")
        self.assertNotIn("other-ltd", json.dumps(got))

    def test_only_the_source_and_the_safety_facts_travel(self):
        secret = "Our unprotected idea is a folded pad."
        for content in (WARNING + "\n\n" + secret, WARNING.replace("Source:", secret + "\nSource:"), WARNING.replace("Not known: ", "Not known: " + "x" * 2000 + secret)):
            with self.subTest(content=content[:80]):
                r, got = self.run_tool(content)
                self.assertNotIn("folded pad", got["text"])
                self.assertEqual(got["to"], "person://example-ltd/safety-owner")
                self.assertIn("open the draft", got["text"])
                self.assertEqual(r.returncode, 0, "a badly written warning must still wake a person")

    def test_it_says_unreviewed_and_approves_nothing(self):
        text = self.run_tool(WARNING)[1]["text"]
        self.assertTrue(text.startswith("UNREVIEWED WARNING"))
        self.assertIn("approves nothing and starts no work", text)

    def test_the_exact_text_is_recorded_once(self):
        r, got = self.run_tool(WARNING)
        self.assertEqual(got["sha256"], hashlib.sha256(got["text"].encode()).hexdigest())
        self.assertEqual(got["draft_sha256"], hashlib.sha256(WARNING.encode()).hexdigest())
        self.assertRegex(got["prepared_at"], r"^\d{4}-\d{2}-\d{2}T[\d:]+Z$")
        self.assertIn(got["text"], r.stdout)
        f = self.d / "out/D-1.json"
        before = f.read_bytes()
        self.n = 0
        again, _ = self.run_tool(WARNING.replace("hot", "cold"))
        self.assertEqual((again.returncode, f.read_bytes()), (1, before))

    def test_a_changed_draft_is_stopped(self):
        r, got = self.run_tool(WARNING, sha256="0" * 64)
        self.assertEqual((r.returncode, got), (1, None))

    def test_a_draft_id_cannot_choose_another_folder(self):
        r, _ = self.run_tool(WARNING, id="../D-9")
        self.assertEqual(r.returncode, 1)
        self.assertFalse((self.d / "D-9.json").exists())

    def test_a_protected_note_goes_only_to_an_owner_on_the_list(self):
        r, got = self.run_tool("For the business owner only\nThe draft claims an approval nobody gave.")
        self.assertEqual((r.returncode, got["to"], got["deputy"]), (0, "person://example-ltd/business-owner", None))
        self.assertIn("protected", got["kind"])
        for head in ("For the buyer only", "For person://other-ltd/buyer only"):
            r, got = self.run_tool(head + "\nA finding.")
            self.assertEqual((r.returncode, got), (1, None), head)

    def test_an_ordinary_draft_is_not_sent_this_way(self):
        for content in ("# January priority note\nUrgent: for the safety owner", "Results. For the business owner only"):
            r, got = self.run_tool(content)
            self.assertEqual((r.returncode, got), (1, None))

    def test_a_list_with_an_outsider_or_a_gap_is_refused(self):
        for change in ({"urgent": {**CONTACTS["urgent"], "contact": "person://other-ltd/safety-owner"}},
                       {"urgent": {**CONTACTS["urgent"], "deputy": ""}},
                       {"urgent": {**CONTACTS["urgent"], "deputy": CONTACTS["urgent"]["contact"]}},
                       {"protected": {"For the business owner only": "https://other.example"}}):
            with self.subTest(change=change):
                r, got = self.run_tool(WARNING, contacts={**CONTACTS, **change})
                self.assertEqual((r.returncode, got), (1, None))


class Sheets(unittest.TestCase):
    def test_no_sheet_lets_a_draft_choose_who_gets_it(self):
        for f in sorted(DEPARTMENTS.glob("*/README.md")):
            t = f.read_text(encoding="utf-8")
            self.assertNotRegex(t, r"(?i)to the (?:person|people) (?:it|the draft) names", f.parent.name)
            if 'headed "Urgent' in t:
                step = next(x for x in t.splitlines() if x.startswith("| 2 | Carrier |"))
                for words in ("handover.py", "safety owner", "never from the draft", "deputy"):
                    self.assertIn(words, step, f.parent.name)
                self.assertRegex(t.split("\n## Before anyone switches it on\n", 1)[1], r"(?i)safety owner and a deputy", f.parent.name)

    def test_the_agent_is_told_the_form_the_tool_accepts(self):
        for f in sorted(DEPARTMENTS.glob("*/README.md")):
            t = f.read_text(encoding="utf-8")
            if 'headed "Urgent' in t:
                for label in ("Source:", "What it says:", "Not known:"):
                    self.assertIn(label, t, f.parent.name)


if __name__ == "__main__":
    unittest.main()
