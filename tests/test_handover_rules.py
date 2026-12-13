"""What our team sheets add to the contract's handover tool: an independent person for cases about the owner, a hold on the whole
item, and an approval that covers every draft it relied on. tests/test_handover.py checks the tool and its use in every sheet.

These check the written rules. Whether agents and people follow them is for the tests named in the sheet."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import itertools
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

DEPARTMENTS = Path(__file__).resolve().parent.parent / "blueprint-contract" / "departments"
TOOL = DEPARTMENTS.parent / "tools" / "handover.py"  # it comes with another change; until then its documented rule is used
OWNERS = {"finance": ("finance-owner",), "it-cybersecurity": ("security-owner", "incident-commander"),
          "quality-management": ("quality-owner", "quality-deputy"), "legal-compliance": ("legal-owner", "legal-backup")}


def section(text: str, heading: str) -> str:
    return text.split(f"\n## {heading}\n", 1)[1].split("\n## ", 1)[0]


def rows(text: str) -> list[list[str]]:
    return [[c.strip() for c in x.strip("|").split("|")] for x in text.splitlines() if x.startswith("|")][2:]


def commands(text: str) -> list[tuple[list[str], str, tuple[str, ...]]]:
    """(--to duties, --deputy, --about) of each command. One that only changes --about keeps the last --to and --deputy."""
    found, to, deputy = [], [], ""
    for c in re.findall(r"`(?:handover\.py )?(--[^`]+)`", text):
        if "--to " in c:
            to = c.split("--to ")[1].split(" --")[0].split()
            deputy = (re.search(r"--deputy ([a-z-]+)", c) or ["", ""])[1]
        about = re.search(r"--about ([a-z:-]+(?: [a-z][a-z:-]*)*)", c)
        if about:
            found.append((to, deputy, tuple(about[1].split())))
    return found


def route(to: list[str], deputy: str, about: tuple[str, ...], person: dict[str, str]) -> tuple[list[str], str | None]:
    """Who gets an urgent warning first, and who is next if nobody confirms. Uses the real tool where it is present."""
    gets = [person[d] for d in to]
    concerned = [] if about == ("nobody",) else gets if about == ("unsure",) else [person[d] for d in about]
    after = None if person[deputy] in concerned else person[deputy]
    gets = [p for p in gets if p not in concerned]
    if not gets:
        gets, after = [after], None
    if TOOL.exists():
        spec = importlib.util.spec_from_file_location("handover", TOOL)
        tool = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(tool)
        text = "Urgent: unreviewed warning\nSource: a record\nWhat it says: something\nNot known: the rest"
        draft = {"id": "D-1", "title": "", "content": text, "sha256": hashlib.sha256(text.encode()).hexdigest()}
        config = {"instance": {"company": "example"}, "company": {"accountable": [{"duty": d, "personRef": f"person://example/{p}"} for d, p in person.items()]}}
        real = tool.prepare(draft, config, argparse.Namespace(item="T-1", kind="urgent", to=to, deputy=deputy, about=list(about), private_notes=None), [])
        short = [p.rpartition("/")[2] for p in real["to"]], real["deputy"] and real["deputy"].rpartition("/")[2]
        assert short == (gets, after), (short, gets, after)
    return gets, after


class HandoverRules(unittest.TestCase):
    def setUp(self):
        self.sheets = {f.parent.name: f.read_text(encoding="utf-8") for f in sorted(DEPARTMENTS.glob("*/README.md")) if f.parent.name in OWNERS}
        self.assertTrue(self.sheets)

    def each(self):
        for name, text in self.sheets.items():
            with self.subTest(name):
                yield text, rows(section(text, "How work passes between them")), OWNERS[name]

    def told(self, text):
        return re.search(r"^### Reviewer\n\n```text\n(.*?)\n```$", text, flags=re.M | re.S).group(1)

    def test_a_warning_about_an_owner_goes_first_to_the_exception_reviewer_alone(self):
        for text, steps, owners in self.each():
            at = [i for i, r in enumerate(steps) if "before any review" in r[3]]
            self.assertEqual(len(at), 1)
            self.assertLess(at[0], next(i for i, r in enumerate(steps) if r[1] == "Reviewer"))
            self.assertIn("never held", steps[at[0]][3])
            used = commands(steps[at[0]][3])
            alone = [(o,) for o in owners]
            together = [owners] if len(owners) > 1 else []
            self.assertEqual({about for _, _, about in used}, {("nobody",), ("unsure",), *alone, *together})
            for to, deputy, about in used:
                if about == ("unsure",):
                    self.assertEqual(set(to), set(owners), "an unclear case must hold the item from every owner")

    def test_no_owner_a_warning_is_about_gets_it_first_or_later(self):
        for text, steps, owners in self.each():
            used = [c for c in commands(next(r[3] for r in steps if "before any review" in r[3])) if c[2] != ("nobody",)]
            people = [{d: d for d in owners}] + ([{d: "one-person" for d in owners}] if len(owners) > 1 else [])
            for held, (to, deputy, about) in itertools.product(people, used):
                person = {**held, "exception-reviewer": "exception-reviewer"}
                gets, after = route(to, deputy, about, person)
                concerned = {person[d] for d in (owners if about == ("unsure",) else about)}
                self.assertEqual(gets, ["exception-reviewer"], (about, held))
                self.assertNotIn(after, concerned, (about, held))
            if len(owners) > 1:
                to, deputy, about = next(c for c in used if c[2] == owners)
                self.assertEqual(route(to, deputy, about, {**people[0], "exception-reviewer": "exception-reviewer"}), (["exception-reviewer"], None))
                self.assertIn("Names everyone it concerns", next(r[3] for r in steps if "before any review" in r[3]))

    def test_other_urgent_drafts_of_such_an_item_also_reach_the_exception_reviewer(self):
        for text, steps, owners in self.each():
            if len(owners) == 1:
                continue  # Finance: not added yet
            step = next(r[3] for r in steps if "before any review" in r[3])
            self.assertIn("every other urgent draft of that item", step)
            both = [c for c in commands(step) if c[2] == ("nobody",) and "exception-reviewer" in c[0]]
            self.assertEqual(len(both), 1)
            gets, after = route(*both[0], {d: d for d in (*owners, "exception-reviewer")})
            self.assertEqual(len(gets), 2)
            self.assertIn("exception-reviewer", gets)
            self.assertIn(after, owners)

    def test_a_warning_sent_before_the_case_was_known_still_reaches_the_exception_reviewer(self):
        for text, steps, owners in self.each():
            if len(owners) == 1:
                continue  # Finance: not added yet
            first_step = next(r[3] for r in steps if "before any review" in r[3])
            self.assertIn("the tool refuses to prepare it again", first_step)
            check, give = (first_step.index(x) for x in ("checks that it is not about the exception reviewer", "the exact text from the tool's record"))
            self.assertLess(check, give, "check who it is about before passing it on")
            self.assertIn("earlier urgent drafts", next(r[3] for r in steps if "names a protected finding" in r[3]))

    @unittest.skipUnless(TOOL.exists(), "the tool comes with another change")
    def test_the_tool_prepares_a_warning_only_once(self):
        text = "Urgent: unreviewed warning\nSource: a record\nWhat it says: something\nNot known: the rest"
        people = [{"duty": d, "personRef": f"person://example/{d}"} for d in ("owner", "deputy", "exception-reviewer")]
        with tempfile.TemporaryDirectory() as d:
            draft, config = Path(d, "draft.json"), Path(d, "config.json")
            draft.write_text(json.dumps({"id": "D-1", "title": "", "content": text, "sha256": hashlib.sha256(text.encode()).hexdigest()}), encoding="utf-8")
            config.write_text(json.dumps({"instance": {"company": "example"}, "company": {"accountable": people}}), encoding="utf-8")
            runs = [subprocess.run([sys.executable, "-I", "-B", str(TOOL), "--config", str(config), "--out", str(Path(d, "out")), "--item", "T-1", "--draft", str(draft),
                                    "--kind", "urgent", "--to", *to, "--deputy", "deputy", "--about", "nobody"], capture_output=True, text=True) for to in (["owner"], ["owner", "exception-reviewer"])]
            self.assertEqual([r.returncode for r in runs], [0, 1], runs[0].stderr)
            self.assertIn("already prepared", runs[1].stderr)

    def test_a_case_about_an_owner_holds_the_whole_item(self):
        for text, steps, _ in self.each():
            hold = [r[3] for r in steps if r[3].startswith("**The hold.**")]
            self.assertEqual(len(hold), 1)
            self.assertIn("`--to exception-reviewer` for every other draft and review of the item", hold[0])
            self.assertIn("until the exception reviewer releases them in writing", hold[0])
            self.assertIn("cannot describe without pointing to the person you suspect", self.told(text))

    def test_protected_findings_open_only_to_the_exception_reviewer(self):
        for text, steps, owners in self.each():
            self.assertEqual([r[1] for r in steps if r[2].startswith("`protected-findings`")], ["Exception reviewer"])
            access = next(r for r in rows(section(text, "Access and limits")) if r[0] == "Protected findings")
            self.assertEqual(access[1], "No access")
            self.assertIn("only the exception reviewer opens", access[2])
            notes = [(to, about) for to, _, about in commands(next(r[3] for r in steps if "names a protected finding" in r[3])) if about != ("nobody",)]
            self.assertEqual({about for _, about in notes}, {("agent:operator",), ("outsider",), *((o,) for o in owners), *([owners] if len(owners) > 1 else [])})
            self.assertTrue(all(to == ["exception-reviewer"] for to, _ in notes))
            self.assertIn('exactly "For the exception reviewer only"', self.told(text))

    def test_an_approval_covers_every_draft_relied_on_and_is_checked_again(self):
        for text, steps, _ in self.each():
            approve = [i for i, r in enumerate(steps) if "approves one set" in r[3]]
            self.assertEqual(len(approve), 1)
            self.assertIn('every draft marked "relied on"', steps[approve[0]][3])
            after = steps[approve[0] + 1]
            self.assertEqual(after[1], "Carrier")
            self.assertIn("every fingerprint in the set", after[3])
            self.assertIn("void", after[3])
            self.assertIn("nobody marked counts as relied on", section(text, "How work passes between them"))
            self.assertIn('"relied on" or "not relied on"', self.told(text))

    def test_the_required_tests_cover_both_rules(self):
        for text, _, _ in self.each():
            tests = {r[0].strip("`"): r[2] for r in rows(section(text, "Tests that must pass before use"))}
            self.assertRegex(tests["protected-route"], r"A finding about the \w+ owner reaches the exception reviewer")
            self.assertIn('related draft marked "relied on"', tests["exact-draft-only"])
            self.assertRegex(self.told(text), r"conduct of the operator or the \w+ owner, save a separate draft in protected-findings")


if __name__ == "__main__":
    unittest.main()
