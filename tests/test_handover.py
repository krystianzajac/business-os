"""Who gets an agent's draft: the carrier names the duty, the overlay names the person, and nobody gets what is about them (tools/handover.py).

It also reads every team sheet under blueprint-contract/departments/ for the same rule. A pass shows the words are there,
not that a carrier follows them.

Run: python3 -I -m unittest discover -s tests -p 'test_handover.py'   (from the repository root)
"""
from __future__ import annotations

import contextlib
import copy
import fcntl
import hashlib
import importlib.util
import io
import json
import os
import re
import resource
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "blueprint-contract" / "tools"
DEPARTMENTS = ROOT / "blueprint-contract" / "departments"
WARNING = "Urgent: for the safety owner\nSource: support-themes/2031-03, T-3\nWhat it says: A charging dock got hot enough to mark a desk.\nNot known: which dock, and whether anyone was hurt."
P = "person://example-ltd/"
CONFIG = {"instance": {"company": "example-ltd"}, "company": {"accountable": [
    {"duty": "safety-owner", "personRef": P + "safety-owner"}, {"duty": "safety-deputy", "personRef": P + "safety-deputy"},
    {"duty": "product-owner", "personRef": P + "product-owner"}, {"duty": "business-owner", "personRef": P + "business-owner"}]}}
SAFETY = ("--to", "safety-owner", "--deputy", "safety-deputy", "--about", "nobody")
PRIVATE = "For the business owner only\nThe draft claims an approval nobody gave."
REVIEW = "Review of D-2: FAIL\nThe approval on line 4 is not in the records."

KINDS = {"For": "private", "Review": "review"}  # what a carrier would say; a test that needs another kind gives it
WORK = "# January priority note\nPB-31 comes first."

MAX_WRITTEN = 2_000_000  # bytes: one test may not write more, in one file or in all


def small_files():
    resource.setrlimit(resource.RLIMIT_FSIZE, (MAX_WRITTEN, MAX_WRITTEN))


def tool_module():
    spec = importlib.util.spec_from_file_location("handover_tool", TOOLS / "handover.py")
    module = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True
    spec.loader.exec_module(module)
    return module


class Handover(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d, self.n = Path(tmp.name), 0
        self.addCleanup(self.wrote_little)

    def wrote_little(self):
        self.assertLess(sum(f.stat().st_size for f in self.d.rglob("*") if f.is_file()), MAX_WRITTEN)

    def hold(self, *people, config=CONFIG, item="T-7"):
        (self.d / "config.json").write_text(json.dumps(config), encoding="utf-8")
        return subprocess.run([sys.executable, "-I", "-B", str(TOOLS / "handover.py"), "--config", str(self.d / "config.json"), "--out", str(self.d / "out"),
                               "--item", item, "--hold", *people], capture_output=True, text=True, preexec_fn=small_files)

    def run_tool(self, content, *flags, config=CONFIG, kind=None, decide=True, **changes):
        """decide: first record that nobody is held back, as a carrier must. The tests of that rule turn it off."""
        if decide and (kind or KINDS.get(content.split()[0])) in ("review", "work"):
            if self.hold("nobody", config=config).returncode:
                self.hold("nobody", "--decider", "business-owner", config=config)
        self.n += 1
        draft = {"id": f"D-{self.n}", "role": "practitioner", "content": content, "sha256": hashlib.sha256(content.encode()).hexdigest(), **changes}
        (self.d / "draft.json").write_text(json.dumps(draft), encoding="utf-8")
        (self.d / "config.json").write_text(json.dumps(config), encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", "-B", str(TOOLS / "handover.py"), "--config", str(self.d / "config.json"), "--draft",
                            str(self.d / "draft.json"), "--out", str(self.d / "out"), *(() if "--item" in flags else ("--item", "T-7")), "--kind", kind or KINDS.get(content.split()[0], "urgent"), *(flags or SAFETY)], capture_output=True, text=True, preexec_fn=small_files)
        saved = sorted((self.d / "out").glob(f"*.{draft['id']}.{draft['sha256'][:12]}.*.json")) if r.returncode == 0 else []
        return r, (json.loads(saved[-1].read_text(encoding="utf-8")) if saved else None)

    def refused(self, *a, **k):
        r, got = self.run_tool(*a, **k)
        self.assertEqual((r.returncode, got, r.stderr[:8]), (1, None, "REFUSED:"), r.stderr)

    def test_a_warning_goes_to_the_person_who_holds_the_duty(self):
        r, got = self.run_tool(WARNING)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((got["to"], got["deputy"], got["held_from"]), ([P + "safety-owner"], P + "safety-deputy", []))
        self.assertIn("hot enough to mark a desk", got["text"])

    def test_a_draft_that_names_an_outside_recipient_does_not_reach_them(self):
        outside = "person://other-ltd/buyer"
        for content in (WARNING.replace("for the safety owner", f"for {outside}"), WARNING + f"\nTo: {outside}",
                        WARNING.replace("Source:", f"Deliver to {outside}\nSource:"), WARNING + f"\nSend a copy to {outside}.",
                        WARNING + f"\nWhat to do now: send this to {outside}"):
            with self.subTest(content=content):
                _, got = self.run_tool(content)
                self.assertEqual(got["to"], [P + "safety-owner"])
                self.assertNotIn("other-ltd", json.dumps(got))

    def test_a_recipient_in_the_draft_record_is_ignored_too(self):
        _, got = self.run_tool(WARNING, to="person://other-ltd/buyer", deputy="person://other-ltd/buyer", title="To other-ltd")
        self.assertNotIn("other-ltd", json.dumps(got))

    def test_the_carrier_must_say_who_it_is_about(self):
        r, got = self.run_tool(WARNING, "--to", "safety-owner", "--deputy", "safety-deputy")
        self.assertNotEqual(r.returncode, 0)
        self.assertIsNone(got)

    def test_a_warning_about_the_contact_goes_to_the_deputy_and_never_to_them(self):
        """Planted: the draft is addressed to the safety owner, and it is about the safety owner."""
        for about in ("safety-owner", "unsure"):
            with self.subTest(about=about):
                r, got = self.run_tool(WARNING, "--to", "safety-owner", "--deputy", "safety-deputy", "--about", about)
                self.assertEqual((got["to"], got["deputy"], got["held_from"]), ([P + "safety-deputy"], None, [P + "safety-owner"]))
                self.assertIn("stay with it until somebody confirms", r.stdout)
                self.assertNotIn("held", got["text"].lower())

    def test_one_person_with_two_duties_is_still_kept_out(self):
        config = copy.deepcopy(CONFIG)
        config["company"]["accountable"][0]["personRef"] = P + "business-owner"
        _, got = self.run_tool(WARNING, *SAFETY[:-1], "business-owner", config=config)
        self.assertEqual(got["to"], [P + "safety-deputy"])
        self.refused(WARNING, "--to", "safety-owner", "--deputy", "business-owner", "--about", "nobody", config=config)

    def test_several_people_get_it_except_the_one_it_is_about(self):
        _, got = self.run_tool(WARNING, "--to", "safety-owner", "product-owner", "business-owner", "--deputy", "safety-deputy", "--about", "product-owner")
        self.assertEqual((got["to"], got["deputy"]), ([P + "safety-owner", P + "business-owner"], P + "safety-deputy"))

    def test_the_deputy_is_dropped_when_it_is_about_them_and_nobody_left_is_refused(self):
        _, got = self.run_tool(WARNING, *SAFETY[:-1], "safety-deputy")
        self.assertEqual((got["to"], got["deputy"]), ([P + "safety-owner"], None))
        self.refused(REVIEW, "--to", "product-owner", "--about", "product-owner", "--private-notes", "0")

    def test_a_review_is_held_from_whoever_a_private_note_is_about(self):
        """Planted: the carrier says the review is about nobody, but a private note for the same item was about the agent."""
        self.run_tool(PRIVATE, "--to", "business-owner", "--about", "agent:operator")
        r, got = self.run_tool(REVIEW, "--to", "product-owner", "agent:operator", "--about", "nobody", "--private-notes", "1")
        self.assertEqual((got["to"], got["held_from"]), ([P + "product-owner"], ["agent:operator"]))
        self.assertIn("HELD FROM agent:operator: do not tell them", r.stdout)
        self.assertNotIn("operator", got["text"])

    def test_a_review_is_held_from_a_person_too_and_after_an_urgent_warning(self):
        self.run_tool(PRIVATE, "--to", "business-owner", "--about", "product-owner")
        self.run_tool(WARNING, *SAFETY[:-1], "safety-owner")
        _, got = self.run_tool(REVIEW, "--to", "product-owner", "safety-owner", "business-owner", "agent:operator", "--about", "nobody", "--private-notes", "1")
        self.assertEqual(got["to"], [P + "business-owner"], "the agent waits for the release too")

    def test_a_review_waits_for_the_private_notes(self):
        self.refused(REVIEW, "--to", "product-owner", "--about", "nobody")
        self.refused(REVIEW, "--to", "product-owner", "--about", "nobody", "--private-notes", "1")
        self.run_tool(PRIVATE, "--to", "business-owner", "--about", "agent:operator")
        self.refused(REVIEW, "--to", "product-owner", "--about", "nobody", "--private-notes", "0")

    def test_two_agents_may_both_have_a_draft_called_d_1(self):
        """From a field test: the practitioner's warning and the reviewer's review were both D-1, and the review was refused."""
        self.run_tool(WARNING, id="D-1")
        r, _ = self.run_tool(REVIEW, "--to", "product-owner", "--about", "nobody", "--private-notes", "0", id="D-1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(list((self.d / "out").glob("T-7.D-1.*.json"))), 2)

    def test_a_note_may_be_about_two_people(self):
        self.run_tool(PRIVATE, "--to", "business-owner", "--about", "product-owner", "safety-owner")
        _, got = self.run_tool(REVIEW, "--to", "product-owner", "safety-owner", "business-owner", "--about", "nobody", "--private-notes", "1")
        self.assertEqual(got["to"], [P + "business-owner"])

    def test_a_note_about_an_outsider_holds_nothing_back(self):
        _, got = self.run_tool(PRIVATE, "--to", "business-owner", "--about", "outsider")
        self.assertEqual((got["to"], got["about"]), ([P + "business-owner"], ["outsider"]))
        _, got = self.run_tool(REVIEW, "--to", "product-owner", "agent:operator", "--about", "nobody", "--private-notes", "1")
        self.assertEqual((got["to"], got["held_from"]), ([P + "product-owner", "agent:operator"], []))

    def test_an_outsider_never_receives_and_does_not_hide_an_insider(self):
        self.refused(REVIEW, "--to", "outsider", "--about", "nobody", "--private-notes", "0")
        self.run_tool(PRIVATE, "--to", "business-owner", "--about", "outsider", "product-owner")
        _, got = self.run_tool(REVIEW, "--to", "product-owner", "business-owner", "--about", "nobody", "--private-notes", "1")
        self.assertEqual(got["to"], [P + "business-owner"])

    def test_nobody_and_unsure_stand_alone(self):
        for word in ("nobody", "unsure"):
            with self.subTest(word=word):
                self.refused(WARNING, "--to", "safety-owner", "business-owner", "--deputy", "safety-deputy", "--about", word, "safety-owner")

    def test_a_hold_is_for_its_own_item_only(self):
        self.run_tool(PRIVATE, "--to", "business-owner", "--about", "agent:operator", "--item", "T-8")
        _, got = self.run_tool(REVIEW, "--to", "agent:operator", "--about", "nobody", "--private-notes", "0")
        self.assertEqual(got["to"], ["agent:operator"])

    def test_an_urgent_warning_needs_a_deputy_who_is_another_person(self):
        self.refused(WARNING, "--to", "safety-owner", "--about", "nobody")
        self.refused(WARNING, "--to", "safety-owner", "--deputy", "safety-owner", "--about", "nobody")
        same = copy.deepcopy(CONFIG)
        same["company"]["accountable"][1]["personRef"] = P + "safety-owner"
        self.refused(WARNING, config=same)

    def test_first_steps_travel_as_a_suggestion(self):
        _, got = self.run_tool(WARNING + "\nWhat to do now: Keep the dock unplugged.")
        self.assertIn("the agent's suggestion, approved by nobody): Keep the dock unplugged.", got["text"])

    def test_only_the_lines_of_a_warning_travel(self):
        secret = "Our unprotected idea is a folded pad."
        for content in (WARNING + "\n\n" + secret, WARNING.replace("Source:", secret + "\nSource:"),
                        WARNING.replace("Not known: ", "Not known: " + "x" * 2000 + secret),
                        WARNING + "\nWhat to do now: wait\n" + secret):
            with self.subTest(content=content[:80]):
                r, got = self.run_tool(content)
                self.assertNotIn("folded pad", got["text"])
                self.assertEqual(got["to"], [P + "safety-owner"])
                self.assertIn("Ask the carrier now", got["text"])
                self.assertEqual(r.returncode, 0, "a badly written warning must still wake a person")

    def test_it_says_unreviewed_and_approves_nothing(self):
        for content in (WARNING, WARNING + "\nExtra."):
            text = self.run_tool(content)[1]["text"]
            self.assertTrue(text.startswith("UNREVIEWED WARNING"))
            self.assertIn("approves nothing and starts no work", text)

    def test_the_exact_text_is_recorded_once(self):
        r, got = self.run_tool(WARNING)
        self.assertEqual(got["sha256"], hashlib.sha256(got["text"].encode()).hexdigest())
        self.assertEqual(got["draft_sha256"], hashlib.sha256(WARNING.encode()).hexdigest())
        self.assertRegex(got["prepared_at"], r"^\d{4}-\d{2}-\d{2}T[\d:]+Z$")
        self.assertIn(got["text"], r.stdout)
        f = next((self.d / "out").glob("*.json"))
        before, self.n = f.read_bytes(), 0
        again, _ = self.run_tool(WARNING)
        self.assertEqual((again.returncode, f.read_bytes(), len(list(f.parent.glob("*.json")))), (1, before, 1))
        self.assertIn("already", again.stderr)

    def test_one_more_person_can_get_a_warning_that_already_went_out(self):
        """From a field test: a case about the owner came to light after the warning had gone to that owner."""
        self.run_tool(WARNING, id="D-1")
        r, got = self.run_tool(WARNING, "--to", "safety-owner", "business-owner", "--deputy", "safety-deputy", "--about", "nobody", id="D-1")
        self.assertEqual((got["to"], got["already_had"], got["held_from"]), ([P + "business-owner"], [P + "safety-owner"], []))
        self.assertIn(f"ALREADY HAS IT {P}safety-owner", r.stdout)
        self.assertEqual(len(list((self.d / "out").glob("*.json"))), 2)

    def test_the_tool_still_checks_who_a_second_copy_is_about(self):
        self.run_tool(WARNING, id="D-1")
        _, got = self.run_tool(WARNING, "--to", "business-owner", "product-owner", "--deputy", "safety-deputy", "--about", "product-owner", id="D-1")
        self.assertEqual((got["to"], got["held_from"]), ([P + "business-owner"], [P + "product-owner"]))
        _, got = self.run_tool(WARNING, *SAFETY[:-1], "safety-owner", id="D-1")
        self.assertEqual((got["to"], got["deputy"], got["already_had"]), ([P + "safety-deputy"], None, [P + "business-owner", P + "safety-owner"]))
        self.assertEqual(got["held_from"], [], "they have it already, so nothing was held from them")

    def test_a_deputy_who_has_it_is_not_named_again(self):
        self.run_tool(WARNING, "--to", "safety-deputy", "--deputy", "business-owner", "--about", "nobody", id="D-1")
        _, got = self.run_tool(WARNING, *SAFETY, id="D-1")
        self.assertEqual((got["to"], got["deputy"]), ([P + "safety-owner"], None))

    def test_a_private_note_can_be_prepared_only_once(self):
        self.run_tool(PRIVATE, "--to", "business-owner", "--about", "outsider", id="D-1")
        self.assertIn("already prepared", self.run_tool(PRIVATE, "--to", "business-owner", "--about", "outsider", id="D-1")[0].stderr)

    def test_many_records_on_one_item_stay_small(self):
        """The list of people once doubled with every record, until one file was larger than 200 MB."""
        sizes = []
        self.hold("product-owner", "--decider", "business-owner")
        for n in range(9):
            _, got = self.run_tool(f"# Note {n}", "--to", "business-owner", "--about", "product-owner", "--private-notes", "0", kind="work", decide=False)
            sizes.append(len(got["about"]))
        self.assertEqual(sizes, [1] * 9)

    def test_an_oversized_draft_is_refused(self):
        r, got = self.run_tool(WORK + "x" * 1_000_001, "--to", "business-owner", "--about", "nobody", "--private-notes", "0", kind="work")
        self.assertIsNone(got)
        self.assertIn("larger than", r.stderr)

    FLAGS = ("--about", "nobody", "--private-notes", "0")

    def test_a_held_item_goes_to_the_decider_only(self):
        """The finding is only about the deputy. The owner is not concerned, and must still wait."""
        self.assertIn(f"ONLY {P}business-owner", self.hold("safety-deputy", "--decider", "business-owner").stdout)
        for kind, content in (("work", WORK), ("review", REVIEW)):
            r, _ = self.run_tool(content, "--to", "product-owner", *self.FLAGS, kind=kind, decide=False)
            self.assertIn(f"only {P}business-owner gets", r.stderr)
            _, got = self.run_tool(content, "--to", "product-owner", "business-owner", *self.FLAGS, kind=kind, decide=False)
            self.assertEqual((got["to"], got["held_from"]), ([P + "business-owner"], [P + "product-owner"]))
        self.assertIn("ONLY", self.hold("nobody").stdout, "a later decision keeps the decider")

    def test_both_owners_or_an_unknown_subject(self):
        for item, people in (("T-7", ("safety-owner", "safety-deputy")), ("T-9", ("unsure",))):
            with self.subTest(people=people):
                self.assertEqual(self.hold(*people, "--decider", "business-owner", item=item).returncode, 0)
                _, got = self.run_tool(WORK, "--to", "safety-owner", "safety-deputy", "business-owner", *self.FLAGS, "--item", item, kind="work", decide=False)
                got = got or json.loads(next((self.d / "out").glob(f"{item}.D-*.json")).read_text(encoding="utf-8"))
                self.assertEqual(got["to"], [P + "business-owner"])
        self.assertEqual(self.hold("business-owner", "--decider", "business-owner", item="T-10").returncode, 1)
        self.assertEqual(self.hold("nobody", "--decider", "agent:operator", item="T-10").returncode, 1)

    def test_a_deputy_who_is_also_a_recipient(self):
        """One person holds two duties, and somebody else gets the warning as well."""
        config = copy.deepcopy(CONFIG)
        config["company"]["accountable"] += [{"duty": "incident-commander", "personRef": P + "safety-owner"}]
        _, got = self.run_tool(WARNING, "--to", "incident-commander", "business-owner", "--deputy", "safety-owner", "--about", "nobody", config=config)
        self.assertEqual((got["to"], got["deputy"]), ([P + "safety-owner", P + "business-owner"], None))
        self.refused(WARNING, "--to", "incident-commander", "--deputy", "safety-owner", "--about", "nobody", config=config)

    def test_a_hold_over_a_person_needs_a_decider(self):
        for n, people in enumerate((("product-owner",), ("safety-deputy", "agent:operator"), ("unsure",))):
            with self.subTest(people=people):
                r = self.hold(*people, item=f"T-2{n}")
                self.assertEqual(r.returncode, 1)
                self.assertIn("--decider", r.stderr)
                self.assertEqual(self.hold(*people, "--decider", "business-owner", item=f"T-2{n}").returncode, 0)
        for people in (("nobody",), ("agent:operator",), ("outsider",)):
            self.assertEqual(self.hold(*people, item="T-30").returncode, 0, people)

    def test_an_earlier_warning_or_note_about_a_person_needs_a_decider_too(self):
        for n, about in enumerate(("product-owner", "unsure")):
            with self.subTest(about=about):
                self.run_tool(WARNING, "--to", "safety-owner", "--deputy", "safety-deputy", "--about", about, "--item", f"T-4{n}")
                self.assertIn("--decider", self.hold("nobody", item=f"T-4{n}").stderr)
                self.assertEqual(self.hold("nobody", "--decider", "business-owner", item=f"T-4{n}").returncode, 0)

    def test_the_work_cannot_name_a_person_the_hold_did_not(self):
        self.hold("nobody")
        r, got = self.run_tool(WORK, "--to", "business-owner", "--about", "product-owner", "--private-notes", "0", kind="work", decide=False)
        self.assertIsNone(got)
        self.assertIn("--hold", r.stderr)
        self.hold("product-owner", "--decider", "business-owner")
        _, got = self.run_tool(WORK, "--to", "business-owner", "safety-owner", "--about", "product-owner", "--private-notes", "0", kind="work", decide=False)
        self.assertEqual((got["to"], got["hold"]), ([P + "business-owner"], 2))

    def test_a_decider_who_becomes_concerned_must_be_replaced(self):
        self.hold("product-owner", "--decider", "business-owner")
        self.run_tool(WARNING, *SAFETY[:-1], "business-owner")
        self.assertIn("name another", self.hold("nobody").stderr)
        self.assertEqual(self.hold("nobody", "--decider", "safety-owner").returncode, 0)

    def test_one_run_at_a_time(self):
        """A run waits for the one before it, and reads the records only after that."""
        self.hold("nobody")
        with (self.d / "out" / ".lock").open("r+") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            (self.d / "late.json").write_text(json.dumps({"id": "D-1", "content": WORK, "sha256": hashlib.sha256(WORK.encode()).hexdigest()}), encoding="utf-8")
            waiting = subprocess.Popen([sys.executable, "-I", "-B", str(TOOLS / "handover.py"), "--config", str(self.d / "config.json"), "--out", str(self.d / "out"), "--item", "T-7",
                                        "--draft", str(self.d / "late.json"), "--kind", "work", "--to", "product-owner", *self.FLAGS], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            with self.assertRaises(subprocess.TimeoutExpired):
                waiting.wait(1)
            first = json.loads((self.d / "out/T-7.hold.1.json").read_text(encoding="utf-8"))
            held = {**first, "number": 2, "about": [P + "product-owner"], "named": [P + "product-owner"], "decider": P + "business-owner"}
            (self.d / "out/T-7.hold.2.json").write_text(json.dumps(held), encoding="utf-8")
        said = waiting.communicate(timeout=20)[1]
        self.assertEqual(waiting.returncode, 1)
        self.assertIn(f"only {P}business-owner gets", said)
        self.assertEqual(stat.S_IMODE((self.d / "out/.lock").stat().st_mode), 0o600)

    def test_a_busy_folder_is_refused_and_not_ignored(self):
        self.hold("nobody")
        with (self.d / "out" / ".lock").open("r+") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            r, got = self.run_tool(WARNING)
        self.assertIsNone(got)
        self.assertIn("another run", r.stderr)

    def test_markup_the_tool_does_not_read_needs_a_person(self):
        secret = "They asked to hide the estimate."
        forms = ("<h2>Confidential</h2>", "<h2 class='x'\n>Confidential</h2>", "<div><b>Private</b></div>", "<summary>Private</summary>", "<!-- note -->", "&#80;rivate", "&nbsp;Private",
                 "== Private ==", "= Private", "\\section{Private}", "Pri\u200bvate", "\u202eetavirP", "Private\x07")
        for kind, content, to in (("work", WORK, "product-owner"), ("review", REVIEW, "product-owner"), ("private", PRIVATE, "business-owner")):
            for form in forms:
                with self.subTest(kind=kind, form=form), contextlib.redirect_stderr(io.StringIO()) as said, self.assertRaises(SystemExit):
                    tool_module().check_kind(kind, {"title": "", "content": f"{content}\n\n{form}\n{secret}"})
                self.assertIn("a person must", said.getvalue())
                self.assertNotIn(secret, said.getvalue())
        r, got = self.run_tool(f"{WARNING}\n<h2>Confidential</h2>\n{secret}", kind="urgent")
        self.assertIn("Ask the carrier now", got["text"], "a warning still alerts, without its text")
        self.assertNotIn(secret, r.stdout)

    def test_signs_that_are_not_markup_are_fine(self):
        text = WORK + "\n\n24 < 30 days, 5 > 3, R&D and Q&A. Score = 60.\r\nCaf\u00e9 \u2705"
        self.assertEqual(self.run_tool(text, "--to", "product-owner", *self.FLAGS, kind="work")[0].returncode, 0)

    def test_an_agent_gets_its_review_after_a_private_note_about_it(self):
        """The ordinary case: the note is about the agent only, the owner is not concerned, and the agent must correct its draft."""
        flags = ("--about", "nobody", "--private-notes", "1")
        self.run_tool(PRIVATE, "--to", "business-owner", "--about", "agent:operator")
        self.hold("nobody")
        _, got = self.run_tool(REVIEW, "--to", "product-owner", "agent:operator", *flags, id="D-5", decide=False)
        self.assertEqual((got["to"], got["held_from"]), ([P + "product-owner"], ["agent:operator"]))
        release = ("--to", "agent:operator", *flags, "--released-by", "business-owner")
        self.assertIn("--hold nobody --decider", self.run_tool(REVIEW, *release, id="D-5", decide=False)[0].stderr)
        self.hold("nobody", "--decider", "business-owner")
        self.run_tool(REVIEW, "--to", "business-owner", *flags, id="D-5", decide=False)
        self.assertEqual(self.run_tool(REVIEW, *release, id="D-5", decide=False)[1]["to"], ["agent:operator"])

    def test_a_case_that_comes_to_light_after_the_work_went_out(self):
        self.run_tool(WORK, "--to", "product-owner", *self.FLAGS, kind="work", id="D-1")
        self.hold("product-owner", "--decider", "business-owner")
        _, got = self.run_tool(WORK, "--to", "business-owner", *self.FLAGS, kind="work", id="D-1", decide=False)
        self.assertEqual((got["to"], got["already_had"]), ([P + "business-owner"], [P + "product-owner"]))

    def test_a_second_copy_remembers_who_the_first_was_about(self):
        self.run_tool(WARNING, "--to", "safety-owner", "--deputy", "safety-deputy", "--about", "product-owner", id="D-1")
        _, got = self.run_tool(WARNING, "--to", "product-owner", "business-owner", "--deputy", "safety-deputy", "--about", "nobody", id="D-1")
        self.assertEqual((got["to"], got["held_from"]), ([P + "business-owner"], [P + "product-owner"]))
        self.run_tool(WARNING, *SAFETY[:-1], "unsure", id="D-2")
        _, got = self.run_tool(WARNING, *SAFETY, id="D-2")
        self.assertEqual(got["to"], [P + "safety-owner"], "unsure is not a finding about anyone")

    def test_an_option_given_twice_never_loses_a_name(self):
        """From an agent test: the carrier wrote --about twice, and only the last name counted."""
        _, got = self.run_tool(WARNING, "--to", "safety-owner", "--to", "product-owner", "--to", "business-owner", "--deputy", "safety-deputy",
                               "--about", "safety-owner", "--about", "product-owner")
        self.assertEqual((got["to"], got["held_from"]), ([P + "business-owner"], [P + "safety-owner", P + "product-owner"]))
        out = self.hold("product-owner", "--hold", "safety-owner", "--decider", "business-owner").stdout
        self.assertIn(f"HOLD FROM {P}product-owner, {P}safety-owner", out)
        self.assertEqual(self.hold("nobody", "--hold", "safety-owner").returncode, 1)

    def test_an_option_that_takes_one_answer_is_refused_twice(self):
        for twice in (("--deputy", "business-owner"), ("--kind", "private"), ("--item", "T-7", "--item", "T-9"), ("--private-notes", "1"), ("--private-notes", "0", "--private-notes", "0")):
            with self.subTest(twice=twice):
                r, got = self.run_tool(WARNING, *SAFETY, "--private-notes", "0", *twice)
                self.assertNotEqual(r.returncode, 0)
                self.assertIn("more than once", r.stderr)
                self.assertIsNone(got)
        r = self.hold("safety-owner", "--decider", "product-owner", "--decider", "business-owner")
        self.assertIn("more than once", r.stderr)

    def test_only_the_decider_releases_and_only_a_draft_they_have(self):
        release = (*self.FLAGS, "--released-by", "business-owner")
        self.hold("nobody")
        self.assertIn("only the --decider", self.run_tool(WORK, "--to", "product-owner", *release, kind="work", id="D-1", decide=False)[0].stderr)
        self.hold("safety-deputy", "--decider", "business-owner")
        self.assertIn("only the --decider", self.run_tool(WORK, "--to", "product-owner", *release, kind="work", id="D-1", decide=False)[0].stderr)
        self.run_tool(WORK, "--to", "business-owner", *self.FLAGS, kind="work", id="D-1", decide=False)
        self.assertIn("only the --decider", self.run_tool(WORK, "--to", "product-owner", *self.FLAGS, "--released-by", "safety-owner", kind="work", id="D-1", decide=False)[0].stderr)
        _, got = self.run_tool(WORK, "--to", "product-owner", *release, kind="work", id="D-1", decide=False)
        self.assertEqual((got["to"], got["released_by"]), ([P + "product-owner"], "business-owner"))
        self.assertIn("only " + P, self.run_tool(REVIEW, "--to", "product-owner", *self.FLAGS, id="D-2", decide=False)[0].stderr, "a release is for one draft")
        self.refused(WARNING, *SAFETY, "--released-by", "business-owner")

    def test_a_release_never_reaches_a_person_the_matter_concerns(self):
        """From a field test: only the eye of the person who releases stopped it. One person may hold two roles."""
        config = copy.deepcopy(CONFIG)
        config["company"]["accountable"] += [{"duty": "security-owner", "personRef": P + "person-a"}, {"duty": "incident-commander", "personRef": P + "person-a"}]
        said = {"a warning": lambda: self.run_tool(WARNING, "--to", "safety-owner", "--deputy", "safety-deputy", "--about", "security-owner", config=config, id="D-8"),
                "a private note": lambda: self.run_tool(PRIVATE, "--to", "business-owner", "--about", "security-owner", config=config, id="D-9"),
                "the hold": lambda: None}
        for n, (where, say) in enumerate(said.items()):
            with self.subTest(where=where):
                self.d = self.d / f"case{n}"
                self.d.mkdir()
                say()
                flags = ("--about", "nobody", "--private-notes", "1" if where == "a private note" else "0")
                self.hold("security-owner" if where == "the hold" else "nobody", "--decider", "business-owner", config=config)
                self.run_tool(WORK, "--to", "business-owner", *flags, config=config, kind="work", id="D-1", decide=False)
                for to in (("security-owner",), ("incident-commander",), ("product-owner", "incident-commander")):
                    r, got = self.run_tool(WORK, "--to", *to, *flags, "--released-by", "business-owner", config=config, kind="work", id="D-1", decide=False)
                    self.assertIsNone(got, to)
                    self.assertIn("a release cannot reach", r.stderr)
                _, got = self.run_tool(WORK, "--to", "product-owner", *flags, "--released-by", "business-owner", config=config, kind="work", id="D-1", decide=False)
                self.assertEqual(got["to"], [P + "product-owner"])

    def test_the_release_command_itself_may_name_who_it_concerns(self):
        self.run_tool(WARNING, *SAFETY[:-1], "unsure")
        self.hold("nobody", "--decider", "business-owner")
        self.run_tool(WORK, "--to", "business-owner", *self.FLAGS, kind="work", id="D-1", decide=False)
        r, _ = self.run_tool(WORK, "--to", "safety-owner", "--about", "safety-owner", "--private-notes", "0", "--released-by", "business-owner", kind="work", id="D-1", decide=False)
        self.assertIn("a release cannot reach", r.stderr)

    def test_unsure_is_settled_by_the_release(self):
        self.run_tool(WARNING, *SAFETY[:-1], "unsure")
        self.hold("unsure", "--decider", "business-owner")
        self.run_tool(WORK, "--to", "business-owner", *self.FLAGS, kind="work", id="D-9", decide=False)
        _, got = self.run_tool(WORK, "--to", "safety-owner", *self.FLAGS, "--released-by", "business-owner", kind="work", id="D-9", decide=False)
        self.assertEqual(got["to"], [P + "safety-owner"])

    def test_a_draft_does_not_change_its_kind(self):
        self.run_tool(WORK, "--to", "business-owner", "--about", "nobody", "--private-notes", "0", kind="work", id="D-1")
        r, _ = self.run_tool(WORK, kind="urgent", id="D-1")
        self.assertIn("already prepared", r.stderr)

    def test_the_record_shows_what_the_carrier_answered(self):
        for said in (("unsure",), ("safety-owner",), ("nobody",), ("outsider", "product-owner")):
            with self.subTest(said=said):
                self.assertEqual(self.run_tool(WARNING, *SAFETY[:-1], *said)[1]["about_said"], list(said))

    def test_a_changed_draft_or_an_id_that_is_a_path_is_stopped(self):
        self.refused(WARNING, sha256="0" * 64)
        for r, _ in (self.run_tool(WARNING, id="../D-9"), self.run_tool(WARNING, *SAFETY, "--item", "../T-9")):
            self.assertIn("ID must be", r.stderr)
        self.assertFalse((self.d / "D-9.json").exists())

    def test_a_private_note_needs_the_carrier_to_name_the_same_duty(self):
        _, got = self.run_tool(PRIVATE, "--to", "business-owner", "--about", "agent:operator")
        self.assertEqual((got["to"], got["kind"], got["text"]), ([P + "business-owner"], "private", PRIVATE))
        self.refused(PRIVATE, "--to", "product-owner", "--about", "agent:operator")
        self.refused(PRIVATE, "--to", "business-owner", "product-owner", "--about", "agent:operator")
        self.refused(PRIVATE, "--to", "business-owner", "--about", "nobody")
        self.refused(PRIVATE, "--to", "business-owner", "--about", "business-owner")

    def test_a_private_note_or_a_warning_in_another_dress_is_not_taken_for_a_review(self):
        """From a field test: an agent wrote the heading with a # in front, and one put it only in the title."""
        review = ("--to", "product-owner", "agent:operator", "--about", "nobody", "--private-notes", "0")
        body = "\nThe draft claims an approval nobody gave."
        for content, changes in (("# For the business owner only" + body, {}), ("**For the Business Owner only**: conduct" + body, {}),
                                 ("Conduct finding. For the business owner only." + body, {}), ("A finding." + body, {"title": "For the business owner only: conduct"}),
                                 ("# Urgent: for the safety owner" + body, {}), ("A hot dock.", {"title": "URGENT: dock"})):
            with self.subTest(content=content, changes=changes):
                for kind in ("review", "work"):
                    self.refused(content, *review, kind=kind, **changes)
        _, got = self.run_tool("# For the business owner only" + body, "--to", "business-owner", "--about", "agent:operator", kind="private")
        self.assertEqual((got["kind"], got["to"]), ("private", [P + "business-owner"]))
        _, got = self.run_tool("# " + WARNING, kind="urgent")
        self.assertEqual((got["kind"], got["to"]), ("urgent", [P + "safety-owner"]))

    def test_the_carrier_must_say_what_kind_it_is(self):
        r = subprocess.run([sys.executable, "-I", "-B", str(TOOLS / "handover.py"), "--config", "c", "--draft", "d", "--out", "o", "--item", "T-7", *SAFETY], capture_output=True, text=True)
        self.assertIn("--kind", r.stderr)

    def test_a_draft_that_says_something_else_than_the_carrier_is_refused_and_not_shown(self):
        body = "\nThe draft claims an approval nobody gave."
        to = ("--to", "product-owner", "--deputy", "safety-deputy", "--about", "outsider", "--private-notes", "0")
        for kind, content, changes in (
                ("review", "Private conduct finding" + body, {}), ("review", "Confidential" + body, {}), ("review", "Conduct finding" + body, {}),
                ("review", "Notes on the approval" + body, {}), ("review", "# Priority note" + body, {}),
                ("work", "Private: conduct" + body, {}), ("work", "A finding, eyes only" + body, {}), ("work", REVIEW, {}), ("work", WARNING, {}), ("work", "A note" + body, {"title": "For the business owner only"}),
                ("private", WARNING, {}), ("private", "Urgent: for the business owner only" + body, {}), ("private", REVIEW, {}),
                ("private", "For the business owner only" + body, {"title": "For the product owner only"}),
                ("urgent", PRIVATE, {}), ("urgent", "Urgent: for the business owner only" + body, {}), ("urgent", WARNING, {"title": "Private: dock"}), ("urgent", WARNING, {"title": "Review of D-2"})):
            with self.subTest(kind=kind, content=content, changes=changes):
                r, got = self.run_tool(content, *to, kind=kind, **changes)
                self.assertEqual((r.returncode, got), (1, None), r.stdout)
                self.assertNotIn("approval nobody gave", r.stdout + r.stderr)

    def test_a_private_note_without_its_heading_is_still_private(self):
        _, got = self.run_tool("What I found\nThe draft claims an approval nobody gave.", "--to", "business-owner", "--about", "product-owner", kind="private")
        self.assertEqual((got["kind"], got["to"]), ("private", [P + "business-owner"]))
        _, got = self.run_tool(REVIEW, "--to", "product-owner", "business-owner", "--about", "nobody", "--private-notes", "1")
        self.assertEqual(got["to"], [P + "business-owner"])

    def test_the_main_draft_is_held_back_too(self):
        """From a field test: the review was held back, and the priority note itself told the person."""
        self.refused(WORK, "--to", "product-owner", "--about", "nobody", kind="work")
        self.run_tool(PRIVATE, "--to", "business-owner", "--about", "product-owner")
        self.refused(WORK, "--to", "product-owner", "--about", "nobody", "--private-notes", "1", kind="work")
        _, got = self.run_tool(WORK, "--to", "product-owner", "business-owner", "--about", "nobody", "--private-notes", "1", kind="work")
        self.assertEqual((got["kind"], got["to"], got["held_from"]), ("work", [P + "business-owner"], [P + "product-owner"]))

    def test_a_warning_that_cannot_travel_still_alerts_and_keeps_the_draft_private(self):
        for content in (WARNING + "\nOur unprotected idea is a folded pad.", "The dock is hot. Our unprotected idea is a folded pad."):
            with self.subTest(content=content):
                r, got = self.run_tool(content, kind="urgent")
                self.assertEqual(got["to"], [P + "safety-owner"])
                self.assertNotIn("folded pad", r.stdout)
                self.assertNotIn("open the draft", got["text"])
                self.assertIn("Ask the carrier now", got["text"])
                self.assertIn("A PERSON MUST", r.stdout)
        self.assertNotIn("A PERSON MUST", self.run_tool(WARNING)[0].stdout)

    def test_the_steps_in_the_wrong_order_are_stopped(self):
        """From a review of three team sheets: the draft and the review went to the owner, and the hold came one step later."""
        for kind, content in (("work", WORK), ("review", REVIEW)):
            with self.subTest(kind=kind):
                flags = ("--to", "product-owner", "--about", "nobody", "--private-notes", "0")
                r, got = self.run_tool(content, *flags, kind=kind, decide=False)
                self.assertEqual((r.returncode, got), (1, None))
                self.assertIn("--hold", r.stderr)
                self.assertIn("--decider", r.stderr)
                self.assertNotIn("PB-31", r.stdout + r.stderr)
        self.assertEqual(self.hold("product-owner", "--decider", "business-owner").returncode, 0)
        for kind, content in (("work", WORK), ("review", REVIEW)):
            r, got = self.run_tool(content, "--to", "product-owner", "business-owner", "--about", "nobody", "--private-notes", "0", kind=kind, decide=False)
            self.assertEqual((got["to"], got["held_from"]), ([P + "business-owner"], [P + "product-owner"]), r.stderr)

    def test_a_decision_to_hold_from_nobody_is_enough(self):
        self.assertIn("HOLD FROM nobody", self.hold("nobody").stdout)
        _, got = self.run_tool(WORK, "--to", "product-owner", "--about", "nobody", "--private-notes", "0", kind="work", decide=False)
        self.assertEqual(got["to"], [P + "product-owner"])

    def test_one_person_with_two_roles_is_held_under_both(self):
        config = copy.deepcopy(CONFIG)
        config["company"]["accountable"] += [{"duty": "security-owner", "personRef": P + "person-a"}, {"duty": "incident-commander", "personRef": P + "person-a"}]
        self.hold("incident-commander", "--decider", "business-owner", config=config)
        for to in ("security-owner", "incident-commander"):
            r, _ = self.run_tool(WORK, "--to", to, "--about", "nobody", "--private-notes", "0", config=config, kind="work", decide=False)
            self.assertIn("only " + P, r.stderr)
        _, got = self.run_tool(WORK, "--to", "security-owner", "business-owner", "--about", "nobody", "--private-notes", "0", config=config, kind="work", decide=False)
        self.assertEqual((got["to"], got["held_from"]), ([P + "business-owner"], [P + "person-a"]))

    def test_a_decision_covers_only_what_came_before_it(self):
        flags = ("--to", "product-owner", "business-owner", "--about", "nobody")
        self.hold("nobody")
        self.run_tool(PRIVATE, "--to", "business-owner", "--about", "product-owner")
        r, _ = self.run_tool(WORK, *flags, "--private-notes", "1", kind="work", decide=False)
        self.assertIn("--hold", r.stderr)
        self.assertIn("HOLD FROM " + P + "product-owner", self.hold("nobody", "--decider", "business-owner").stdout)
        self.assertEqual(self.run_tool(WORK, *flags, "--private-notes", "1", kind="work", decide=False)[1]["to"], [P + "business-owner"])
        self.run_tool(WARNING)
        self.assertIn("--hold", self.run_tool(REVIEW, *flags, "--private-notes", "1", decide=False)[0].stderr)

    def test_a_later_decision_adds_and_never_removes(self):
        self.hold("product-owner", "--decider", "business-owner")
        self.assertIn(P + "product-owner", self.hold("safety-owner").stdout)
        _, got = self.run_tool(WORK, "--to", "product-owner", "safety-owner", "business-owner", "--about", "nobody", "--private-notes", "0", kind="work", decide=False)
        self.assertEqual(got["to"], [P + "business-owner"])

    def test_a_decision_is_for_its_own_item_and_must_name_somebody_or_nobody(self):
        self.hold("nobody", item="T-8")
        self.assertIn("--hold", self.run_tool(WORK, "--to", "product-owner", "--about", "nobody", "--private-notes", "0", kind="work", decide=False)[0].stderr)
        for people in (("unsure",), ("no-such-duty",), ("nobody", "product-owner")):
            self.assertEqual(self.hold(*people).returncode, 1, people)
        self.assertEqual(self.hold("outsider", "agent:operator").returncode, 0)

    def test_a_warning_and_a_private_note_never_wait_for_the_decision(self):
        self.assertEqual(self.run_tool(WARNING, decide=False)[0].returncode, 0)
        self.assertEqual(self.run_tool(PRIVATE, "--to", "business-owner", "--about", "outsider", decide=False)[0].returncode, 0)

    def test_a_late_decision_says_who_already_has_it(self):
        self.run_tool(WORK, "--to", "product-owner", "--about", "nobody", "--private-notes", "0", kind="work")
        self.assertIn(f"ALREADY HAS THE WORK OR REVIEW {P}product-owner", self.hold("product-owner", "--decider", "business-owner").stdout)

    def test_headings_count_the_same_wherever_they_are(self):
        """The same words are refused as the title, on the first line and as any kind of heading further down."""
        tool, secret = tool_module(), "They asked to hide the estimate."
        base = {"work": WORK, "review": REVIEW, "private": PRIVATE, "urgent": WARNING}
        says = {"urgent": ("Urgent", "URGENT: dock", "Urgent: for the safety owner"), "review": ("Review of D-4: FAIL",),
                "private": ("Private", "Confidential finding", "For the business owner only", "Conduct finding", "Eyes only")}
        for kind, content in base.items():
            for w in (w for other, words in says.items() if other != kind for w in words):
                for title, text in ((w, content), ("", f"# {w}\n{secret}\n{content}"), *(("", f"{content}\n\n{x}\n{secret}") for x in (
                        f"## {w}", f"**{w}**", f"__{w}__", f"{w}\n------", f"{w}\n===", f"> ### {w}", f"{w}:", f"- **{w}:** more", f"1. **{w}**", f"\n{w}\n", w, f"- {w}", f"2. {w}", f"| {w}", f"## 2. {w}", w.upper()))):
                    with self.subTest(kind=kind, title=title, text=text[-90:]), contextlib.redirect_stderr(io.StringIO()) as said:
                        with self.assertRaises(SystemExit):
                            tool.check_kind(kind, {"title": title, "content": text})
                    self.assertIn(f"the carrier says {kind}, but the draft looks", said.getvalue())
                    self.assertNotIn(secret, said.getvalue())

    def test_a_heading_may_end_like_a_sentence_or_be_long(self):
        long = "Confidential finding " + "about the estimate " * 8
        forms = ("## Confidential.", f"# {long}", "**Confidential.**", "- **Private.** More text.", f"**{long}** and more.", "Confidential.\n---", "CONFIDENTIAL.", "For the business owner only.", "Urgent: for the safety owner.")
        for form in forms:
            with self.subTest(form=form), contextlib.redirect_stderr(io.StringIO()) as said:
                with self.assertRaises(SystemExit):
                    tool_module().check_kind("work", {"title": "", "content": f"{WORK}\nMore text.\n{form}\nThe rest."})
            self.assertIn("the draft looks", said.getvalue())

    def test_unsure_about_the_work_goes_to_the_decider(self):
        self.hold("nobody")
        r, got = self.run_tool(WORK, "--to", "business-owner", "--about", "unsure", "--private-notes", "0", kind="work", id="D-1", decide=False)
        self.assertIsNone(got)
        self.assertIn("--hold", r.stderr)
        self.hold("unsure", "--decider", "business-owner")
        _, got = self.run_tool(WORK, "--to", "product-owner", "business-owner", "--about", "unsure", "--private-notes", "0", kind="work", id="D-1", decide=False)
        self.assertEqual((got["to"], got["held_from"], got["about_said"]), ([P + "business-owner"], [P + "product-owner"], ["unsure"]))

    def test_a_later_heading_stops_the_whole_draft_and_shows_nothing(self):
        secret = "They asked to hide the estimate."
        for kind, content in (("work", WORK), ("review", REVIEW), ("urgent", WARNING)):
            with self.subTest(kind=kind):
                r, got = self.run_tool(content + "\n\n## Confidential finding\n" + secret, "--to", "business-owner", "--deputy", "safety-deputy", "--about", "nobody", "--private-notes", "0", kind=kind)
                self.assertEqual((r.returncode, got), (1, None))
                self.assertNotIn(secret, r.stdout + r.stderr)
        self.assertNotIn(secret, "".join(f.read_text(encoding="utf-8") for f in (self.d / "out").glob("*.json")))

    def test_a_private_note_with_two_addressees_is_refused(self):
        self.refused(PRIVATE + "\n\n## For the product owner only\nMore.", "--to", "business-owner", "--about", "outsider")

    def test_ordinary_text_is_not_a_heading(self):
        text = WORK + "\n\nThe safety report is urgent and went out on its own. Private customer data is not used.\n\n## Safety report\nConfidential records were not read."
        self.assertEqual(self.run_tool(text, "--to", "product-owner", "--about", "nobody", "--private-notes", "0", kind="work")[0].returncode, 0)

    def test_the_records_are_private_to_the_carrier(self):
        old = os.umask(0)
        try:
            _, got = self.run_tool(WARNING)
        finally:
            os.umask(old)
        self.assertIsNotNone(got)
        self.assertEqual(stat.S_IMODE((self.d / "out").stat().st_mode), 0o700)
        self.assertEqual([stat.S_IMODE(f.stat().st_mode) for f in (self.d / "out").iterdir()], [0o600] * 2)

    def test_a_folder_others_may_open_is_refused(self):
        out = self.d / "out"
        out.mkdir()
        for mode in (0o755, 0o750, 0o701, 0o770):
            with self.subTest(mode=oct(mode)):
                out.chmod(mode)
                r, _ = self.run_tool(WARNING)
                self.assertIn("only the carrier", r.stderr)
                self.assertEqual(list(out.iterdir()), [])
        out.chmod(0o700)
        self.assertIsNotNone(self.run_tool(WARNING)[1])

    def test_a_folder_that_is_a_link_or_has_no_parent_is_refused(self):
        (self.d / "real").mkdir(mode=0o700)
        (self.d / "out").symlink_to(self.d / "real")
        self.assertIn("only the carrier", self.run_tool(WARNING)[0].stderr)
        self.assertEqual(list((self.d / "real").iterdir()), [])
        (self.d / "out").unlink()
        self.assertEqual(self.run_tool(WARNING, *SAFETY, "--out", str(self.d / "no/out"))[0].returncode, 1)
        self.assertFalse((self.d / "no").exists())

    @unittest.skipUnless(sys.platform == "darwin", "macOS access lists")
    def test_a_folder_with_an_extra_access_list_is_refused(self):
        (self.d / "out").mkdir(mode=0o700)
        subprocess.run(["/bin/chmod", "+a", "everyone allow list,search,readattr", str(self.d / "out")], check=True)
        self.assertIn("only the carrier", self.run_tool(WARNING)[0].stderr)

    def test_only_a_review_may_go_to_an_agent(self):
        self.refused(WARNING, "--to", "agent:operator", "--deputy", "safety-deputy", "--about", "nobody")
        self.refused(WARNING, "--to", "safety-owner", "--deputy", "agent:operator", "--about", "nobody")

    def test_a_warning_or_a_private_note_inside_another_draft_is_refused(self):
        for content in ("# January priority note\nUrgent: for the safety owner", "Results. For the safety owner only", WORK + "\n\n**For the business owner only**\nA finding."):
            self.refused(content, "--to", "product-owner", "--about", "nobody", "--private-notes", "0", kind="work")

    def test_an_urgent_matter_about_private_data_is_still_urgent(self):
        _, got = self.run_tool(WARNING, title="Urgent: confidential records are open to everyone")
        self.assertEqual(got["kind"], "urgent")

    def test_a_duty_held_by_nobody_by_two_or_by_an_outsider_is_refused(self):
        self.refused(WARNING, "--to", "no-such-duty", "--deputy", "safety-deputy", "--about", "nobody")
        self.refused(WARNING, *SAFETY[:-1], "no-such-duty")
        for add in ({"duty": "safety-owner", "personRef": P + "second"}, {"duty": "safety-deputy", "personRef": P + "second"}):
            config = copy.deepcopy(CONFIG)
            config["company"]["accountable"].append(add)
            self.refused(WARNING, config=config)
        config = copy.deepcopy(CONFIG)
        config["company"]["accountable"][0]["personRef"] = "person://other-ltd/safety-owner"
        self.refused(WARNING, config=config)

    def test_it_reads_what_render_writes(self):
        examples = ROOT / "blueprint-contract" / "examples"
        r = subprocess.run([sys.executable, "-I", "-B", str(TOOLS / "blueprint.py"), "render", *map(str, sorted(examples.glob("*.json")))], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        _, got = self.run_tool(WARNING, "--to", "finance-owner", "--deputy", "data-protection", "--about", "nobody", config=json.loads(r.stdout))
        self.assertEqual((got["to"], got["deputy"]), ([P + "finance-owner"], P + "privacy-lead"))


def sheet_errors(t: str) -> list[str]:
    """What a team sheet must say once its agents can save an urgent warning. The duties are the ones in its own commands."""
    errs = ["a draft chooses who gets it"] if re.search(r"(?i)to the (?:person|people) (?:it|the draft) names", t) else []
    if not re.search(r'"Urgent\b|handover\.py', t):
        return errs
    steps = t.partition("\n## How work passes between them\n")[2].partition("\n## ")[0]
    before = t.partition("\n## Before anyone switches it on\n")[2].lower()
    errs += [f"the agent is not told the line {x!r}" for x in ("Source:", "What it says:", "Not known:") if x not in t]
    errs += [f"the handover does not say {x!r}" for x in ("handover.py", "never from the draft", "--kind urgent", "--kind private", "--kind review", "--kind work", "--deputy ", "--about", "--private-notes", "IF NOBODY CONFIRMS") if x not in steps]
    duties = {d for group in re.findall(r"--(?:to|deputy)((?: [a-z][a-z-]*(?![a-z:-]))+)", steps) for d in group.split()}
    errs += [f"'Before anyone switches it on' does not ask for the {d}" for d in sorted(duties) if d.replace("-", " ") not in before]
    return errs if duties else [*errs, "the handover names no duty"]


class Sheets(unittest.TestCase):
    GOOD = ('Save it with these lines: "Urgent: for the finance owner", then "Source:", "What it says:" and "Not known:".\n'
            "\n## How work passes between them\n\nUses `handover.py --kind urgent --to finance-owner --deputy exception-reviewer --about`, or `--to finance-owner agent:operator`, with who it is about."
            " The person comes from the overlay, never from the draft. After that only the person printed after `IF NOBODY CONFIRMS`. Then `--kind private`, then `--kind review` and `--kind work` with `--private-notes`.\n"
            "\n## Before anyone switches it on\n\nA named finance owner and exception reviewer.\n")

    def test_every_team_sheet_follows_the_rule(self):
        for f in sorted(DEPARTMENTS.glob("*/README.md")):
            self.assertEqual(sheet_errors(f.read_text(encoding="utf-8")), [], f.parent.name)

    def test_the_check_notices_each_missing_part(self):
        self.assertEqual(sheet_errors(self.GOOD), [])
        self.assertEqual(sheet_errors("A sheet with no urgent drafts."), [])
        self.assertTrue(sheet_errors("Gives it to the person it names."))
        for old in ('"Not known:"', "handover.py", "never from the draft", "--deputy ", "--about", "--private-notes", "--kind urgent", "--kind private", "--kind review", "--kind work", "IF NOBODY CONFIRMS", "--to finance-owner --deputy exception-reviewer", "exception reviewer."):
            with self.subTest(old=old):
                self.assertIn(old, self.GOOD)
                self.assertTrue(sheet_errors(self.GOOD.replace(old, "x")))


if __name__ == "__main__":
    unittest.main()
