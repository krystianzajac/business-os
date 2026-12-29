"""One task list: the rules stand in the recipe, and the invented day of the example is replayed and checked against them and against the list it ends with.

Run: python3 -I -B -m unittest discover -s tests -p test_one_task_list.py
"""
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from caught import not_proved  # noqa: E402

REAL = HERE.parent / "recipes" / "one-task-list"
FOLDER = pathlib.Path(os.environ.get("TASK_LIST_FOLDER", REAL))   # the weakened copy of a safeguard test


def read(name):
    return (FOLDER / name).read_text(encoding="utf-8")


def rows(block):
    tables = re.findall(r"(?m)(?:^\|.*\|\n?)+", block)
    return [[[c.strip() for c in line.strip("|").split("|")] for line in t.splitlines()[2:]] for t in tables]


def replay(events):
    """(what the events break, the list they end with: task -> who, report by, state, proof or reason). Times are all written alike, so text order is time order."""
    tasks, faults, to_check, paid, had, started = {}, [], set(), set(), set(), {}
    for time, task, who, event, note in events:
        t = tasks.setdefault(task, {"who": "", "by": "", "state": "free", "why": ""})
        by = re.search(r"report by (\d{4}-\d\d-\d\d \d\d:\d\d)", note)
        lapsed = t["state"] == "taken" and time > t["by"]
        if event == "take":
            if t["state"] == "done" or (t["state"] == "taken" and not lapsed):
                faults.append(f"{task}: taken while {t['state']} by another")
                continue
            if not by:
                faults.append(f"{task}: taken without a report time")
                continue
            to_check.update({task} if task in had else set())
            had.add(task)
            t.update(who=who, by=by.group(1), state="taken", why="")
            continue
        if t["state"] != "taken" or t["who"] != who or lapsed:
            faults.append(f"{task}: {event} by {who}, whose task it is not")
            continue
        if event == "report" and by:
            t["by"] = by.group(1)
        elif event == "check":   # the note begins with the outcome; what is not known stays open, whatever else the note says
            outcome = re.match(r"(happened|did not happen|not known): \S", note)
            if not outcome:
                faults.append(f"{task}: a check without an outcome")
            if not outcome or outcome.group(1) == "not known":
                continue
            paid.update({task} if outcome.group(1) == "happened" else set())
            started.pop(task, None)
            to_check.discard(task)
        elif event == "start":
            faults += [f"{task}: started before looking outside"] if task in to_check else []
            faults += [f"{task}: started again while the first may be under way"] if task in started else []
            started[task] = who
        elif event == "effect":
            faults += [f"{task}: effect without saying so first"] if started.pop(task, None) != who else []
            faults += [f"{task}: effect before looking outside"] if task in to_check else []
            faults += [f"{task}: the same effect twice"] if task in paid else []
            paid.add(task)
        elif event == "done":
            faults += [f"{task}: done before looking outside"] if task in to_check else []
            if not re.search(r"\b[A-Z]+-\d+\b", note):
                faults.append(f"{task}: done without proof")
                continue
            t.update(who="", by="", state="done", why=note)
        elif event == "back":
            if not note:
                faults.append(f"{task}: given back without a reason")
                continue
            t.update(who="", by="", state="free", why=note)
        else:
            faults.append(f"{task}: {event} is not a complete event")
    return faults, {k: [v["who"], v["by"], v["state"], v["why"]] for k, v in tasks.items()}


def problems(text):
    listed, events = rows(text.split("\n## The list on", 1)[1].split("\n## ")[0])[0], rows(text.split("\n## How it got there", 1)[1])[0]
    faults, end = replay(events)
    shown = {r[0]: [r[2], r[3], r[4], r[5]] for r in listed}
    return faults + ([] if shown == end else ["the list does not show what the events say"])


class Rules(unittest.TestCase):
    def says(self, *words):
        text = " ".join(read("RECIPE.md").split())
        for word in words:
            self.assertIn(word, text)

    def test_one_worker(self):
        self.says("one worker at a time has it", "Only a free task, or one whose report time has passed")

    def test_two_cannot_take_it(self):
        self.says("fails if the line changed since you read it", "one named person or agent gives out the tasks")

    def test_silent_gives_it_back(self):
        self.says("A worker that stays silent past it has given the task back")

    def test_look_before_an_effect(self):
        self.says("if the task is no longer yours, stop")

    def test_says_so_before_an_effect(self):
        self.says("write on the line what you are starting and when, in the same way as in step 2")

    def test_an_empty_record_proves_nothing(self):
        self.says("An empty record alone does not show that nothing happened", "it can still be under way", "do it again only when the place says it was refused, or confirms that you stopped it there", "A stop that was refused, or not confirmed, leaves it not known")

    def test_takeover_checks_outside(self):
        self.says("before doing anything again, look in the record", "happened, did not happen, or not known", "nobody repeats it until a person has said what happened")

    def test_done_is_shown(self):
        self.says("A done line names its proof", '"Done" alone leaves the task taken')

    def test_goes_back_with_the_reason(self):
        self.says("goes back** as free, with the reason and what was already done")

    def test_no_approval(self):
        self.says("A task on the list is not an approval")


class Example(unittest.TestCase):
    def test_the_example_keeps_the_rules(self):
        self.assertEqual(problems(read("templates/TASK_LIST.md")), [])

    def test_the_example_shows_a_takeover_and_a_task_given_back(self):
        events = rows(read("templates/TASK_LIST.md").split("\n## How it got there", 1)[1])[0]
        self.assertEqual({e[3] for e in events}, {"take", "check", "start", "effect", "done", "back"})

    def test_a_task_given_back_and_taken_again_is_checked_first(self):
        events = [["2027-05-03 09:00", "T", "A", "take", "report by 2027-05-03 10:00"], ["2027-05-03 09:10", "T", "A", "back", "no van"],
                  ["2027-05-03 09:20", "T", "B", "take", "report by 2027-05-03 10:00"], ["2027-05-03 09:30", "T", "B", "effect", "booked"]]
        self.assertEqual(replay(events)[0], ["T: effect without saying so first", "T: effect before looking outside"])

    def test_what_was_started_is_open_until_the_place_settles_it(self):
        day = [["2027-05-03 09:00", "T", "A", "take", "report by 2027-05-03 10:00"], ["2027-05-03 09:50", "T", "A", "start", "payment"], ["2027-05-03 10:10", "T", "B", "take", "report by 2027-05-03 11:00"]]
        again = [["2027-05-03 10:20", "T", "B", "start", "payment"], ["2027-05-03 10:21", "T", "B", "effect", "paid"]]
        for note, right in (("not known: nothing at the bank", False), ("did not happen: the bank refused the payment", True), ("did not happen: the bank confirms it is stopped", True), ("happened: PAY-0001", False),
                            ("not known: the stop was refused, the payment is still waiting", False), ("not known: it could not be stopped", False), ("cancellation refused, still waiting", False), ("could not be stopped", False), ("nothing there", False), ("did not happen", False)):
            with self.subTest(note):
                self.assertEqual(replay(day + [["2027-05-03 10:15", "T", "B", "check", note]] + again)[0] == [], right)

    def test_a_faulty_day_is_refused(self):
        text = read("templates/TASK_LIST.md")
        cases = [("taken while taken", "| 2027-05-03 10:30 | T1", "| 2027-05-03 09:40 | T1"),
                 ("taken without a report time", "report by 2027-05-04 10:00 |", "soon |"),
                 ("effect before looking outside", "| Agent Office | check | happened: bank PAY-0412, 180 pounds, paid at 09:20 |", "| Agent Office | effect | paid again |"),
                 ("the same effect twice", "| Agent Office | done | bank reference PAY-0412 |", "| Agent Office | effect | paid again |"),
                 ("done before looking outside", "| check | happened: bank", "| report | bank"),
                 ("done without proof", "| Agent Office | done | bank reference PAY-0412 |", "| Agent Office | done | all paid |"),
                 ("without a reason", "| back | The hire firm has no van on Friday |", "| back |  |"),
                 ("whose task it is not", "| 2027-05-03 11:00 | T2", "| 2027-05-03 13:00 | T2"),
                 ("started again while the first may be under way", "did not happen: it was still in the outbox, which confirms it is stopped", "not known: the cancellation was refused, the order is still waiting to go out"),
                 ("a check without an outcome", "did not happen: it was still in the outbox, which confirms it is stopped", "cancellation refused, the order is still waiting to go out"),
                 ("effect without saying so first", "| Agent Orders | start | payment of 180 pounds |", "| Agent Orders | report | payment of 180 pounds |"),
                 ("does not show", "| Agent Office | 2027-05-04 10:00 | taken |", "| Tom | 2027-05-04 10:00 | taken |")]
        for want, old, new in cases:
            with self.subTest(want):
                self.assertEqual(text.count(old), 1)
                self.assertTrue([p for p in problems(text.replace(old, new)) if want in p], want)


# (rule taken out of a copy of the recipe: its text there, the test that must then fail)
SAFEGUARDS = [("Only a free task, or one whose report time has passed.", "test_one_worker"), (" in a way that fails if the line changed since you read it", "test_two_cannot_take_it"),
              (" A worker that stays silent past it has given the task back.", "test_silent_gives_it_back"), (": if the task is no longer yours, stop", "test_look_before_an_effect"),
              (" If it is, write on the line what you are starting and when, in the same way as in step 2, and afterwards what came of it.", "test_says_so_before_an_effect"),
              (" An empty record alone does not show that nothing happened: when the line says that something was started, or it may have been, it can still be under way.", "test_an_empty_record_proves_nothing"),
              (", and do it again only when the place says it was refused, or confirms that you stopped it there", "test_an_empty_record_proves_nothing"),
              (" A stop that was refused, or not confirmed, leaves it not known.", "test_an_empty_record_proves_nothing"), (" as one of three: happened, did not happen, or not known", "test_takeover_checks_outside"),
              (" If you cannot tell, give the task back saying so; nobody repeats it until a person has said what happened.", "test_takeover_checks_outside"), (' "Done" alone leaves the task taken.', "test_done_is_shown"),
              (" as free, with the reason and what was already done,", "test_goes_back_with_the_reason"), ("A task on the list is not an approval", "test_no_approval")]


class Safeguards(unittest.TestCase):
    def test_each_rule_taken_out_is_caught_by_its_test(self):
        text = (REAL / "RECIPE.md").read_text(encoding="utf-8")
        for rule, test in SAFEGUARDS:
            with self.subTest(rule), tempfile.TemporaryDirectory() as tmp:
                self.assertEqual(text.count(rule), 1)
                copy = shutil.copytree(REAL, pathlib.Path(tmp) / "copy")
                (copy / "RECIPE.md").write_text(text.replace(rule, ""), encoding="utf-8")
                run = subprocess.run([sys.executable, "-I", "-B", "-m", "unittest", "discover", "-s", str(HERE), "-p", pathlib.Path(__file__).name, "-k", test],
                                     capture_output=True, text=True, env=dict(os.environ, TASK_LIST_FOLDER=str(copy)), timeout=300)
                self.assertEqual(not_proved(run.returncode, run.stdout + run.stderr), "", run.stderr)


if __name__ == "__main__":
    unittest.main()
