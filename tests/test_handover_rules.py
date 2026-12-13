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
        real = tool.prepare(draft, config, argparse.Namespace(item="T-1", kind="urgent", to=to, deputy=deputy, about=list(about), private_notes=None, released_by=None), [])
        real = real[0] if isinstance(real, tuple) else real
        short = [p.rpartition("/")[2] for p in real["to"]], real["deputy"] and real["deputy"].rpartition("/")[2]
        assert short == (gets, after), (short, gets, after)
    return gets, after


WARNING = "Urgent: unreviewed warning\nSource: a record\nWhat it says: something\nNot known: the rest"


def holds(text: str) -> list[list[str]]:
    return [c.split() for c in re.findall(r"`--hold ([^`]+)`", text)]


def carrier(folder: Path, person: dict[str, str]):
    """Run the real tool as the carrier would, always on one item. Gives who got the draft, and the refusal."""
    config = {"instance": {"company": "example"}, "company": {"accountable": [{"duty": d, "personRef": f"person://example/{p}"} for d, p in person.items()]}}
    (folder / "config.json").write_text(json.dumps(config), encoding="utf-8")

    def run(name, content, *flags):
        draft = []
        if name:
            (folder / "draft.json").write_text(json.dumps({"id": name, "title": "", "content": content, "sha256": hashlib.sha256(content.encode()).hexdigest()}), encoding="utf-8")
            draft = ["--draft", str(folder / "draft.json")]
        r = subprocess.run([sys.executable, "-I", "-B", str(TOOL), "--config", str(folder / "config.json"), "--out", str(folder / "out"), "--item", "T-1", *draft, *flags], capture_output=True, text=True)
        first = r.stdout.split("\n")[0]
        return {p.rpartition("/")[2] for p in first[3:].split(", ")} if name and first.startswith("TO ") else set(), r.stderr
    return run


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

    def test_the_hold_is_decided_before_the_draft_or_the_review_is_prepared(self):
        for text, steps, owners in self.each():
            if len(owners) == 1:
                continue  # Finance: not added yet
            first = next(r[3] for r in steps if "before any review" in r[3])
            self.assertIn("uses the same command again", first)
            step = next(r[3] for r in steps if "names a protected finding" in r[3])
            private, decide, work = (step.index(x) for x in ("--kind private", "--hold nobody", "--kind work"))
            self.assertTrue(private < decide < work, "private notes, then the hold, then the rest")
            self.assertIn("earlier urgent drafts", step)
            self.assertEqual(holds(step), [["nobody"], *[[*p, "--decider", "exception-reviewer"] for p in ((owners[0],), (owners[1],), owners, ("unsure",), ("nobody",))]])
            hold = next(r[3] for r in steps if r[3].startswith("**The hold.**"))
            self.assertIn("--released-by exception-reviewer", hold)
            self.assertIn("The tool refuses a release to a person the matter concerns", hold)
            self.assertIn("On a held item, the person the exception reviewer names does this", next(r[3] for r in steps if "approves one set" in r[3]))

    @unittest.skipUnless(TOOL.exists() and "--decider" in TOOL.read_text(encoding="utf-8"), "the tool comes with another change")
    def test_this_sheets_commands_in_order_with_the_tool(self):
        """A matter about either owner, both, or unclear. Found as a private note, or as an urgent draft after another one went out."""
        for text, steps, owners in self.each():
            if len(owners) == 1:
                continue  # Finance: not added yet
            urgent = commands(next(r[3] for r in steps if "before any review" in r[3]))
            self.assertEqual(len(holds(next(r[3] for r in steps if "names a protected finding" in r[3]))), 6)
            step = next(r[3] for r in steps if "names a protected finding" in r[3])
            one_person = "who are two different people" not in text and "who is another person" not in text
            for hold, people, late in itertools.product(holds(step)[1:5], (owners, ("one-person",) * 2) if one_person else (owners,), ("private", "urgent")):
                about = tuple(hold[:hold.index("--decider")])
                if about == ("unsure",) and late == "private":
                    continue  # a private note says who it is about
                with self.subTest(about=about, people=people, late=late), tempfile.TemporaryDirectory() as d:
                    person = {**dict(zip(owners, people)), "exception-reviewer": "exception-reviewer"}
                    run = carrier(Path(d), person)
                    usual = next(c for c in urgent if c[2] == ("nobody",) and "exception-reviewer" not in c[0])
                    both = next(c for c in urgent if c[2] == ("nobody",) and "exception-reviewer" in c[0])
                    warn = lambda c: ("--kind", "urgent", "--to", *c[0], "--deputy", c[1], "--about", *c[2])
                    self.assertEqual(run("D-1", WARNING, *warn(usual))[0], {person[usual[0][0]]})
                    if late == "private":
                        got, err = run("D-2", "For the exception reviewer only\nA finding", "--kind", "private", "--to", "exception-reviewer", "--about", *about)
                    else:
                        got, err = run("D-2", WARNING + " about it", *warn(next(c for c in urgent if c[2] == about)))
                    self.assertEqual(got, {"exception-reviewer"}, err)
                    got, err = run("D-1", WARNING, *warn(both))
                    self.assertEqual(got, {"exception-reviewer"}, "the earlier warning, for the one person who lacks it: " + err)
                    notes = ("--about", "nobody", "--private-notes", "1" if late == "private" else "0")
                    for name, kind, content in (("D-3", "work", "# A draft"), ("D-4", "review", "Review of D-3: PASS")):
                        self.assertIn("--hold", run(name, content, "--kind", kind, "--to", owners[0], *notes)[1], "refused until the hold is decided")
                    self.assertEqual(run(None, None, "--hold", *hold)[1], "")
                    for name, kind, content in (("D-3", "work", "# A draft"), ("D-4", "review", "Review of D-3: PASS")):
                        for duty in owners:
                            self.assertEqual(run(name, content, "--kind", kind, "--to", duty, *notes)[0], set(), "held, also from the owner it is not about")
                        self.assertEqual(run(name, content, "--kind", kind, "--to", "exception-reviewer", *notes)[0], {"exception-reviewer"})
                    release = ("--kind", "work", "--to", owners[0], *notes, "--released-by", "exception-reviewer")
                    concerned = {person[x] for x in about if x != "unsure"}  # unsure names nobody
                    for duty in dict.fromkeys(next(o for o in owners if person[o] == p) for p in people):
                        got, err = run("D-3", "# A draft", *release[:3], duty, *release[4:])
                        self.assertEqual(got, {person[duty]} - concerned, "after a written release, never the person concerned: " + err)
                    self.assertEqual(run("D-5", "# Another draft", *release)[0], set(), "a release is for one draft")

    @unittest.skipUnless(TOOL.exists() and "--decider" in TOOL.read_text(encoding="utf-8"), "the tool comes with another change")
    def test_a_finding_about_the_operator_only(self):
        """The owner gets the work at once. The operator gets the review only after a release."""
        for text, steps, owners in self.each():
            if len(owners) == 1:
                continue  # Finance: not added yet
            step = next(r[3] for r in steps if "names a protected finding" in r[3])
            self.assertLess(step.index("prepares the owner's copies first"), step.index("--hold nobody --decider"))
            with tempfile.TemporaryDirectory() as d:
                run = carrier(Path(d), {x: x for x in (*owners, "exception-reviewer")})
                run("D-2", "For the exception reviewer only\nA finding", "--kind", "private", "--to", "exception-reviewer", "--about", "agent:operator")
                self.assertEqual(run(None, None, "--hold", *holds(step)[0])[1], "")
                notes, review = ("--about", "nobody", "--private-notes", "1"), "Review of D-3: FAIL"
                self.assertEqual(run("D-3", "# A draft", "--kind", "work", "--to", owners[0], *notes)[0], {owners[0]})
                self.assertEqual(run("D-4", review, "--kind", "review", "--to", owners[0], "agent:operator", *notes)[0], {owners[0]})
                self.assertEqual(run(None, None, "--hold", *holds(step)[5])[1], "")
                self.assertEqual(run("D-4", review, "--kind", "review", "--to", "agent:operator", *notes)[0], set())
                self.assertEqual(run("D-4", review, "--kind", "review", "--to", "exception-reviewer", *notes)[0], {"exception-reviewer"})
                self.assertEqual(run("D-4", review, "--kind", "review", "--to", "agent:operator", *notes, "--released-by", "exception-reviewer")[0], {"agent:operator"})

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
