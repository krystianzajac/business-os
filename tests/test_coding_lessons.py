"""The lessons stand in the Coding pages that the lead and the team read: each with its decisive words, and a copy without them fails.

Run: python3 -I -B -m unittest discover -s tests -p test_coding_lessons.py
"""
import pathlib
import unittest

CODING = pathlib.Path(__file__).resolve().parent.parent / "playbooks" / "coding"
LESSONS = {
    "OPERATIONS/AGENT_TEAM_CONVENTIONS.md": (
        ("read every failure and run it again alone", "It is a diagnosis, not the proof", "is closed only by a test that forces that order or load",
         "agree on a quiet time for a long proof, and ask each other for it"),
        ("Two changes can each pass every check and still break together", "test the change together with what goes in next",
         "include every program that uses the same words or fields"),
        ("The next step of a script never uses the result of a check that was allowed to fail", "(`|| true` behind a check hides a crash)",
         "confirms first that the check has run and that its result is new"),
        ("A test that takes a safeguard out proves something only if the unchanged copy passes the same test", "the changed copy fails by the named assertion",
         "an import error is not a caught fault"),
    ),
    "AGENTS/lead.md": (("A number from a helper is a claim until somebody has measured it",),),
    "BOOTSTRAP/QUALITY_BASELINE.md": (
        ("A test whose result depends on today's date sets its own clock",),
        ("Error reports and monitoring at start", "OPERATIONS/OBSERVABILITY_AND_RECOVERY.md`, section 3"),
        ("A page for testing by hand is read before it is used", "Somebody who did not write it", "the order, the state before the step, the role of the tester and the exact words",
         "The page has a time limit", "reads that test, not only its name", "What neither a step nor a test covers is named as a risk",
         "seed one step that needs a state which cannot arise", "the order in which the product itself does things"),
        ("The second tap must not hit what moved under the finger", "taps are ignored for a short moment, in one wrapper", "presses from assistive technology and keyboards, are not held", "a screen whose content really moves",
         "About 600 ms is only a starting value: measure", "On a seeded build without the wrapper", "a scroll moves the view", "a keyboard press and a press from assistive technology each work",
         "after the moment an ordinary tap works again"),
        ("A shared function of your own is pinned the same way", "write its contract at the function", "raised inside the real step, not before it",
         "calls the callback three times; a test at the function fails"),
        ("One queue for all writers of a small local store", "the clearing at a change of user included", "must not bring the earlier list back", "queue the clear for a change of user, then release the save", "read the stored list",
         "Both must fail on a control copy without the queue", "every write is held until all writers have read"),
        ('says "sent" only when the sender says it was sent', "never because something else is gone"),
        ('"cannot be read just now" is a third state', "The file stays where it is, new work is saved beside it", 'is "not known", never "nothing"'),
    ),
    "CONTROL/RELEASE_ENFORCEMENT.md": (
        ("A green run gets old", "with the test clock set to that day and to some weeks after it", "a known test that depends on the date must fail under it"),
        ("Replay the old chain first and show that it matches every written value", "exactly one named file with one fixed content hash"),
    ),
    "MASTER_PLAYBOOK.md": (
        ("Review the join, not only the parts", "can an older answer be sent or saved over a newer one", "lists every decision they made beyond the conflicts"),
        ("A hold as narrow as the doubt", "says when the hold ends", "Where the doubt covers the whole group"),
        ("compares one combined wave with several before any of them is planned", "what each wave proves for the next", "what the old version does with the files the new version saved",
         "the way back", "the working days for one wave and for several", "not made until whoever owns the release has decided"),
    ),
    "OPERATIONS/OBSERVABILITY_AND_RECOVERY.md": (
        ("Keep a short list of the behaviours you rely on", "run a small probe on the test environment before you accept the new version"),
        ("Build reports from an allow-list", "Your own error code has a field of its own", "Prove it on the bytes that leave the device", "a made-up name and a made-up address"),
        ("The app starts without its monitoring", "neither waits for monitoring nor depends on it", "pass the same allow-list and are sent when it is ready", "hold the set-up pending with its timeout clock stopped", "a user action works", "then let the set-up finish: the report arrives",
         "move the clock past the limit"),
    ),
}
RELEASE_DEFAULT = "Default: `protected_ci`."


def flat(name):
    return " ".join((CODING / name).read_text(encoding="utf-8").split())


def missing(text, words):
    return [w for w in words if w not in text]


class Lessons(unittest.TestCase):
    def test_each_lesson_is_there_once(self):
        for page, lessons in LESSONS.items():
            text = flat(page)
            for words in lessons:
                with self.subTest(words[0]):
                    self.assertEqual(missing(text, words), [])
                    self.assertEqual(text.count(words[0]), 1)

    def test_a_copy_without_a_decisive_word_fails(self):
        for page, lessons in LESSONS.items():
            text = flat(page)
            for words in lessons:
                for word in words:
                    with self.subTest(word[:40]):
                        self.assertNotEqual(missing(text.replace(word, ""), words), [])

    def test_the_release_rule_still_names_the_default_and_the_rules_stay_short(self):
        core = (CODING / "CORE_RULES.md").read_text(encoding="utf-8")
        self.assertIn(RELEASE_DEFAULT, " ".join(core.split()))
        self.assertLess(len(core.split()), 800)


if __name__ == "__main__":
    unittest.main()
