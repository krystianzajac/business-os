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

    def run_tool(self, content, *flags, config=CONFIG, kind=None, **changes):
        self.n += 1
        draft = {"id": f"D-{self.n}", "role": "practitioner", "content": content, "sha256": hashlib.sha256(content.encode()).hexdigest(), **changes}
        (self.d / "draft.json").write_text(json.dumps(draft), encoding="utf-8")
        (self.d / "config.json").write_text(json.dumps(config), encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", "-B", str(TOOLS / "handover.py"), "--config", str(self.d / "config.json"), "--draft",
                            str(self.d / "draft.json"), "--out", str(self.d / "out"), *(() if "--item" in flags else ("--item", "T-7")), "--kind", kind or ("private" if content.startswith("For ") else "urgent"), *(flags or SAFETY)], capture_output=True, text=True, preexec_fn=small_files)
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
        self.refused(PRIVATE, "--to", "business-owner", "--about", "business-owner")

    def test_two_agents_may_both_have_a_draft_called_d_1(self):
        """From a field test: two agents on one item each had a D-1, and the second was refused."""
        self.run_tool(WARNING, id="D-1")
        r, _ = self.run_tool(PRIVATE, "--to", "business-owner", "--about", "product-owner", id="D-1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(list((self.d / "out").glob("T-7.D-1.*.json"))), 2)

    def test_a_note_may_be_about_two_people(self):
        _, got = self.run_tool(PRIVATE, "--to", "business-owner", "--about", "product-owner", "safety-owner")
        self.assertEqual((got["to"], got["about"]), ([P + "business-owner"], [P + "product-owner", P + "safety-owner"]))

    def test_a_note_about_an_outsider_or_an_agent_holds_nothing_back(self):
        for about in ("outsider", "agent:operator"):
            _, got = self.run_tool(PRIVATE, "--to", "business-owner", "--about", about)
            self.assertEqual((got["to"], got["about"], got["held_from"]), ([P + "business-owner"], [about], []))

    def test_an_outsider_or_an_agent_never_receives(self):
        self.refused(PRIVATE, "--to", "outsider", "--about", "product-owner")
        for to in (("agent:operator",), ("safety-owner", "agent:operator")):
            self.refused(WARNING, "--to", *to, "--deputy", "safety-deputy", "--about", "nobody")
        self.refused(WARNING, "--to", "safety-owner", "--deputy", "agent:operator", "--about", "nobody")
        self.refused("A finding\nMore.", "--to", "agent:operator", "--about", "product-owner", kind="private")

    def test_an_outsider_does_not_hide_an_insider(self):
        _, got = self.run_tool(WARNING, *SAFETY[:-1], "outsider", "safety-owner")
        self.assertEqual((got["to"], got["held_from"]), ([P + "safety-deputy"], [P + "safety-owner"]))

    def test_it_does_not_take_a_review_or_a_main_draft(self):
        """A person reads those and passes them on. The options for them are gone, so an old command stops."""
        for flags in (("--kind", "review"), ("--kind", "work"), ("--hold", "nobody"), ("--decider", "business-owner"), ("--released-by", "business-owner"), ("--private-notes", "0")):
            with self.subTest(flags=flags):
                kind = flags[1] if flags[0] == "--kind" else "urgent"
                r, got = self.run_tool(WARNING, *SAFETY, *(() if flags[0] == "--kind" else flags), kind=kind)
                self.assertEqual((r.returncode, got, r.stdout), (2, None, ""))

    def test_nobody_and_unsure_stand_alone(self):
        for word in ("nobody", "unsure"):
            with self.subTest(word=word):
                self.refused(WARNING, "--to", "safety-owner", "business-owner", "--deputy", "safety-deputy", "--about", word, "safety-owner")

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

    def test_an_oversized_draft_is_refused(self):
        r, got = self.run_tool(PRIVATE + "x" * 1_000_001, "--to", "business-owner", "--about", "product-owner")
        self.assertIsNone(got)
        self.assertIn("larger than", r.stderr)

    def test_a_deputy_who_is_also_a_recipient(self):
        """One person holds two duties, and somebody else gets the warning as well."""
        config = copy.deepcopy(CONFIG)
        config["company"]["accountable"] += [{"duty": "incident-commander", "personRef": P + "safety-owner"}]
        _, got = self.run_tool(WARNING, "--to", "incident-commander", "business-owner", "--deputy", "safety-owner", "--about", "nobody", config=config)
        self.assertEqual((got["to"], got["deputy"]), ([P + "safety-owner", P + "business-owner"], None))
        self.refused(WARNING, "--to", "incident-commander", "--deputy", "safety-owner", "--about", "nobody", config=config)

    def test_a_busy_folder_is_refused_and_not_ignored(self):
        self.run_tool(WARNING)
        with (self.d / "out" / ".lock").open("r+") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            r, got = self.run_tool(WARNING)
        self.assertIsNone(got)
        self.assertIn("another run", r.stderr)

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

    def test_an_option_that_takes_one_answer_is_refused_twice(self):
        for twice in (("--deputy", "business-owner"), ("--kind", "private"), ("--item", "T-7", "--item", "T-9")):
            with self.subTest(twice=twice):
                r, got = self.run_tool(WARNING, *SAFETY, *twice)
                self.assertNotEqual(r.returncode, 0)
                self.assertIn("more than once", r.stderr)
                self.assertIsNone(got)

    def test_a_draft_does_not_change_its_kind(self):
        self.run_tool("A finding\nMore.", "--to", "business-owner", "--about", "product-owner", kind="private", id="D-1")
        r, _ = self.run_tool("A finding\nMore.", kind="urgent", id="D-1")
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

    def test_the_carrier_must_say_what_kind_it_is(self):
        r = subprocess.run([sys.executable, "-I", "-B", str(TOOLS / "handover.py"), "--config", "c", "--draft", "d", "--out", "o", "--item", "T-7", *SAFETY], capture_output=True, text=True)
        self.assertIn("--kind", r.stderr)

    def test_a_line_of_the_other_kind_is_refused_and_nothing_is_shown(self):
        """The rule is the same for the title and for every line, whatever marks stand in front."""
        tool, secret = tool_module(), "They asked to hide the estimate."
        for kind, content, words in (("private", PRIVATE, ("Urgent", "\uff35rgent", "URGENT: dock", "Urgent: for the safety owner", "Urgent, and a long line " + "about the dock " * 9, "Urgent matters wait here.")),
                                     ("urgent", WARNING, ("Private", "Confidential finding.", "CONDUCT FINDING", "Eyes only", "For the business owner only", "This is for the business owner only."))):
            for w in words:
                for title, text in ((w, content), ("", f"{w}\n{secret}\n{content}"), *(("", f"{content}\n{x}\n{secret}") for x in (
                        w, f"## {w}", f"**{w}**", f"_{w}_", f"{w}\n---", f"> ### {w}", f"- **{w}** more", f"1. {w}", f"  2) {w}", f"| {w} |", f"\u2022 {w}", f"(a{w}"[2:], f"\uff0a{w}"))):
                    with self.subTest(kind=kind, title=title, text=text[-90:]), contextlib.redirect_stderr(io.StringIO()) as said:
                        with self.assertRaises(SystemExit):
                            tool.check_kind(kind, {"title": title, "content": text})
                    self.assertIn("a person must look at it now", said.getvalue())
                    self.assertNotIn(secret, said.getvalue())

    MARKUP = ("<h2>Confidential</h2>", "<b>Private</b>", "<!-- note -->", "&#80;rivate", "&nbsp;Private", "Pri\u200bvate", "\u202eetavirP", "A note\x07")

    def test_a_private_note_with_markup_needs_a_person(self):
        for x in (*self.MARKUP, "== Note ==", "= Note", "\\section{Note}"):
            with self.subTest(x=x):
                r, got = self.run_tool(f"{PRIVATE}\n{x}", "--to", "business-owner", "--about", "product-owner")
                self.assertIsNone(got)
                self.assertIn("a person must check it now", r.stderr)

    def test_a_warning_with_markup_alerts_without_its_text(self):
        """Also inside one of its own four lines."""
        for x in self.MARKUP:
            for text in (f"{WARNING}\n{x}", WARNING.replace("A charging dock", f"{x} A charging dock")):
                with self.subTest(text=text):
                    r, got = self.run_tool(text, kind="urgent")
                    self.assertIn("Ask the carrier now", got["text"])
                    self.assertNotIn("charging dock", r.stdout)

    def test_ordinary_signs_are_not_markup(self):
        _, got = self.run_tool(WARNING + " 24 < 30 days, 5 > 3, R&D and Q&A. Score = 60. Caf\u00e9 \u2705")
        self.assertIn("Q&A", got["text"])
        _, got = self.run_tool(PRIVATE + "\r\nThe urgent warning went out; 5 < 6 & more.", "--to", "business-owner", "--about", "product-owner")
        self.assertIsNotNone(got)

    def test_one_run_at_a_time(self):
        """A run waits for the one before it, and reads the records only after that."""
        self.run_tool(WARNING, id="D-1")
        record = next((self.d / "out").glob("*.json"))
        first = json.loads(record.read_text(encoding="utf-8"))
        with (self.d / "out" / ".lock").open("r+") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            waiting = subprocess.Popen([sys.executable, "-I", "-B", str(TOOLS / "handover.py"), "--config", str(self.d / "config.json"), "--out", str(self.d / "out"), "--item", "T-7",
                                        "--draft", str(self.d / "draft.json"), "--kind", "urgent", "--to", "business-owner", *SAFETY[2:]], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            with self.assertRaises(subprocess.TimeoutExpired):
                waiting.wait(1)
            record.with_name("T-7.D-1.x.2.json").write_text(json.dumps({**first, "to": [P + "business-owner"]}), encoding="utf-8")
        self.assertIn("already has it", waiting.communicate(timeout=20)[1])
        self.assertEqual(waiting.returncode, 1)
        self.assertEqual(stat.S_IMODE((self.d / "out/.lock").stat().st_mode), 0o600)

    def test_many_copies_on_one_item_stay_small(self):
        """The list of people once doubled with every record, until one file was larger than 200 MB."""
        for to in ("business-owner", "product-owner"):
            _, got = self.run_tool(WARNING, "--to", to, "--deputy", "safety-deputy", "--about", "safety-owner", id="D-1")
            self.assertEqual(got["about"], [P + "safety-owner"])

    def test_a_private_note_without_its_heading_is_still_private(self):
        _, got = self.run_tool("What I found\nThe draft claims an approval nobody gave.", "--to", "business-owner", "--about", "product-owner", kind="private")
        self.assertEqual(got["to"], [P + "business-owner"])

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

    def test_a_private_note_with_two_addressees_is_refused(self):
        self.refused(PRIVATE + "\n\n## For the product owner only\nMore.", "--to", "business-owner", "--about", "outsider")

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
    errs += [f"the handover does not say {x!r}" for x in ("handover.py", "never from the draft", "--kind urgent", "--kind private", "--deputy ", "--about", "IF NOBODY CONFIRMS") if x not in steps]
    errs += [f"the tool has no {x!r}: a person passes on reviews and main drafts" for x in ("--kind review", "--kind work", "--hold", "--decider", "--released-by", "--private-notes") if x in t]
    errs += [] if re.search(r"(?i)\ba person passes on\b", steps) else ["the handover does not say that a person passes on the review and the main draft"]
    duties = {d for group in re.findall(r"--(?:to|deputy)((?: [a-z][a-z-]*(?![a-z:-]))+)", steps) for d in group.split()}
    errs += [f"'Before anyone switches it on' does not ask for the {d}" for d in sorted(duties) if d.replace("-", " ") not in before]
    return errs if duties else [*errs, "the handover names no duty"]


class Sheets(unittest.TestCase):
    GOOD = ('Save it with these lines: "Urgent: for the finance owner", then "Source:", "What it says:" and "Not known:".\n'
            "\n## How work passes between them\n\nUses `handover.py --kind urgent --to finance-owner --deputy exception-reviewer --about`, with who it is about."
            " The person comes from the overlay, never from the draft. After that only the person printed after `IF NOBODY CONFIRMS`. Then `--kind private`. A person passes on the review and the main draft.\n"
            "\n## Before anyone switches it on\n\nA named finance owner and exception reviewer.\n")

    def test_every_team_sheet_follows_the_rule(self):
        for f in sorted(DEPARTMENTS.glob("*/README.md")):
            self.assertEqual(sheet_errors(f.read_text(encoding="utf-8")), [], f.parent.name)

    def test_the_check_notices_each_missing_part(self):
        self.assertEqual(sheet_errors(self.GOOD), [])
        self.assertEqual(sheet_errors("A sheet with no urgent drafts."), [])
        self.assertTrue(sheet_errors("Gives it to the person it names."))
        for old in ('"Not known:"', "handover.py", "never from the draft", "--deputy ", "--about", "--kind urgent", "--kind private", "A person passes on", "IF NOBODY CONFIRMS", "--to finance-owner --deputy exception-reviewer", "exception reviewer."):
            with self.subTest(old=old):
                self.assertIn(old, self.GOOD)
                self.assertTrue(sheet_errors(self.GOOD.replace(old, "x")))
        self.assertTrue(sheet_errors(self.GOOD + "Then `--kind review`."))


if __name__ == "__main__":
    unittest.main()
