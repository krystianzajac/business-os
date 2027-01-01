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
# A second set on the same pages: added to the entries above, so each rule is one more tuple.
MORE = {
    "CONTROL/RELEASE_ENFORCEMENT.md": (
        ("What runs on real parts", "before it is named ready and before the owner's first step", "stand-ins hide faults that stop the real start", "the record lists what stayed simulated",
         "watched at the first real start", "a file only its author can read", "the stand-in suite passes, this run fails"),
        ("A setting is read the way the running part reads it", "for each part", "a part that reads its own file, even in the same process", "turn it off where one part reads it"),
    ),
    "BOOTSTRAP/QUALITY_BASELINE.md": (
        ("Nor does a fixed wait show that nothing happens", "count the program's own rounds", "its first trace, not its last effect", "delay the forbidden start"),
        ("A last line that says PASS is not a result", "against the number expected", "denied (its own exit code), let through, did not run; only denied passes", "withhold one input, then remove the probed command"),
        ("An installer or package is run from the form in which it is delivered", "not only from the working folder", "lock a file in the packing step"),
        ("An upgrade script may stop anywhere", "Each progress marker names its item", "written whole beside the old one, then swapped in", "one list of open windows",
         "An undo saves the logs first", "by a relative path from another folder", "stop after the first item and resume", "stop in mid-write: the old file is whole", "run the scripts in both orders"),
        ("A tool the agent has is not yet a tool it finds", "the words people use for the job", "each search returns the tool", 'fails a search for "spreadsheet"'),
        ("A freeze of the thread that times the moment uses it up", "each started when the one before ends", "hold that thread 40, 250 and 450 ms", "One timer for the whole moment fails"),
        ("gets no retry loop", "until it fails 3 times of 3", "a temporary detector that reports writes into a deleted folder", "a test the detector did not run fails this"),
        ("a worker thread in it raised an exception", "a hook for uncaught thread exceptions makes that test fail", "a planted worker that raises turns its test red"),
    ),
    "MASTER_PLAYBOOK.md": (
        ("is tested only when somebody has run it in that order", "a README included", "a written way back that works after its window is closed", "A way back compares first",
         "refuses, or saves the present state, before it changes anything", "the change is not lost"),
    ),
    "OPERATIONS/SCOUTING.md": (
        ("The step is required where section 1 says",),
        ("Scouting is the standing rule of section 1",),
        ("A revert takes effect only when the owner has decided it",),
    ),
    "AGENTS/lead.md": (
        ("No run without a budget", "a named model, a named effort and a budget", "counted after each run", "warn at half, stop at the limit", "found known faults in several old changes and stayed quiet on a clean one",
         "settings that name no model or effort are found", "a run past the budget is reported and no other starts", "not a subscription's tokens or allowance"),
    ),
    "OPERATIONS/AGENT_TEAM_CONVENTIONS.md": (
        ("Work goes to review finished and tested", "the repaired places and their neighbours", "the author first searches for the whole class of the fault"),
    ),
    "OPERATIONS/DISK.md": (("End only processes you started yourself, by their number (PID), never by name", "a second process of the same name; after your clean-up it still runs"),
        ("Measure the whole account", "job and session temporary folders outside the projects", "cleared only by its owner", "with an end date", "a gap above 10 per cent"),),
    "BOOTSTRAP/SERVICE_ACCESS.md": (("share one account at a provider", "Design advice", "for sending only and for its own domain", "delete the old key last", "not in the days before a release",
        "a leaked key is revoked at once", "project A's key cannot read what project B sent"),),
    "START_HERE.md": (("end only processes you started, by PID, never by name",), ("What each version changed, and what an adopter then does differently",),),
    "COOKBOOK.md": (("For the record that the recipe's Coding question fills",),),
    "CHANGELOG.md": (
        ("not the two that the first hour requires, the disk watchdog and the copies report hook",),
        ("where only one provider's model is available, the review says so and the owner accepts that gap",),
        ("released since, tag `coding-v8.0.0`",),
        ("released since, tag `coding-v7.0.0`",),
        ("names the `FORMS/` records",),
    ),
}
# Coding 10.0.0, the last set: recovery code, proof behind a report, a wish that becomes a rule, old states and security reports.
for page, more in {
    "BOOTSTRAP/QUALITY_BASELINE.md": (("Recovery, stop and permission code starts from its states", "Before the first review", "healthy, half finished, a part missing, access expired", "what happens in each",
        "every writer of each shared file and the lock they share", "makes the n-th outside call fail, for every n until none is left", 'Each "X is refused" has a test that tries X and sees it refused'),),
    "CONTROL/RELEASE_ENFORCEMENT.md": (('"sent" is reported with the message\'s address', '"pushed" with the commit read back from the remote', '"tests pass" and "ready" with the exit code of that exact commit', "Without the result the word is not used"),),
    "AGENTS/lead.md": (("come from the result, never from the command given",),
        ("its own line in the project's core rules", "a pointer in the role that makes and in the role that judges", "Search for texts that ask for the opposite", "add one test", "look at real output a week later"),),
    "AGENTS/implementer.md": (("no support for an old state or version unless you can name a real place where it exists", "the states, the writers and their locks before the first review", "T23"),),
    "AGENTS/independent-verifier.md": (("with no real place named is a finding", "T23 asks"),),
    "AGENTS/combined-reviewer.md": (("with no real place named is a finding", "T23 asks"),),
    "SECURITY/CONTINUOUS_SECURITY.md": (("A security report is closed together with its repair", "a regular check counts the reports still open after a few days"),),
}.items():
    MORE[page] = MORE.get(page, ()) + more
for page, more in MORE.items():
    LESSONS[page] = LESSONS.get(page, ()) + more
GONE = {
    "OPERATIONS/SCOUTING.md": ("not as a standing rule", "It is a trial"),
    "START_HERE.md": ("This version also sharpens", "It builds on 8.0.1"),
    "COOKBOOK.md": ("still names the old",),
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

    def test_the_older_sentences_are_gone(self):
        for page, sentences in GONE.items():
            text = flat(page)
            self.assertEqual(missing(text, sentences), list(sentences), page)
            for sentence in sentences:
                with self.subTest(sentence):
                    self.assertNotEqual(missing(text + " " + sentence, sentences), list(sentences))

    def test_the_release_rule_still_names_the_default_and_the_rules_stay_short(self):
        core = (CODING / "CORE_RULES.md").read_text(encoding="utf-8")
        self.assertIn(RELEASE_DEFAULT, " ".join(core.split()))
        self.assertLess(len(core.split()), 800)


if __name__ == "__main__":
    unittest.main()
