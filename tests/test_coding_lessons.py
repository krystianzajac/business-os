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
    ),
    "OPERATIONS/OBSERVABILITY_AND_RECOVERY.md": (
        ("Keep a short list of the behaviours you rely on", "run a small probe on the test environment before you accept the new version"),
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
