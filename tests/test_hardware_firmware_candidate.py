"""Checks of the hardware and firmware playbook (its first candidate became the release): its small offline model runs, and its first page, boundaries and registry entries are still there.

Text checks prove what the pages say, never that the rules work. The model checks have mutations that must be rejected:
removing any one guard of the flash gate must make the model's own tests fail."""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HW = ROOT / "playbooks" / "hardware-firmware"

# Each guard of the model, and what it protects. Replacing the guard must make the tests of the model fail.
GUARDS = {
    "halt unknown or set": ('halt is not False', "False"),
    "a file other than the approved one": ('file != approval["file"]', "False"),
    "a device other than the approved one": ('device not in approval["devices"]', "False"),
    "another hardware revision": ('revision != approval["revision"]', "False"),
    "outside the window": ('not approval["not_before"] <= now < approval["not_after"]', "False"),
    "the end of the window is outside it": ('now < approval["not_after"]', 'now <= approval["not_after"]'),
    "a device written twice": ('device in written', "False"),
    "an earlier write not confirmed": ('not written <= confirmed', "False"),
    "the first unit not confirmed": ('approval["devices"][0] not in confirmed', "False"),
    "the author as decider, verifier or bench person": ('approval[a].casefold() == approval[b].casefold()', "False"),
    "a bench person who is not the named one": ('person != approval["bench_person"]', "False"),
    "a recovery test that is not PASS": ('record[0] == "PASS"', "True"),
    "a record for another file": ('record[1] == file', "True"),
    "a record for another revision": ('record[2] == approval["revision"]', "True"),
    "a record that is too old or from the future": ('approval["tested_since"] <= record[3] <= now', "True"),
    "a record by anyone but the verifier": ('record[4] == approval["verifier"]', "True"),
    "no bench test of the new file": ('if approval["purpose"] == "update" and not passed(bench_test, approval["file"], approval, now):', "if False:"),
    "a bench test before the recovery test": ('not way_back[3] < bench_test[3]', "False"),
    "no recovery test": ('if approval["purpose"] != "recovery test" and not passed(way_back, approval["way_back"], approval, now):', "if False:"),
    "the file as its own way back": ('and approval["way_back"] != approval["file"]', ""),
    "no IT confirmation in the field": ('approval["it_confirmed"] != approval["file"]', "False"),
    "a first unit in the field": ('devices[0] not in field', "True"),
    "a customer's device outside the field": ('set(customer) <= set(field)', "True"),
    "a customer's device with no own unit": ('own_unit_confirmed is not True', "False"),
    "a narrow write on a board the business cannot lose": ('approval["expendable"] == devices[0]', "True"),
    "a narrow write on more than one board": ('len(devices) == 1', "True"),
    "a recovery test with a way back of its own": ('approval["way_back"] is None if recovery', "True if recovery"),
    "a reading outside the limits": ('low <= volts <= high and temp <= approval["temp_max"]', "True"),
    "heat": (' and temp <= approval["temp_max"])', ")"),
    "no reading before, inside or after the write": ('if not before or not inside or not after', "if False"),
    "a gap inside the write": ('any(b - a > gap for a, b in zip(chain, chain[1:]))', "False"),
    "a gap that is not the approval's": ('approval["max_gap"] >= 1', "True"),
    "a name with something unseen in it": ('x != unicodedata.normalize("NFKC", x) or ', ""),
    "a digest in two spellings": ('[0-9a-f]{64}', '[0-9a-fA-F]{64}'),
    "more than a small batch": ('1 <= len(devices) <= SMALL_BATCH', '1 <= len(devices)'),
    "two devices that differ in case": ('len({d.casefold() for d in devices}) == len(devices)', "True"),
    "a hazard the model does not know": ('set(approval["hazards"]) <= HAZARDS', "True"),
    "a silent device counted as a success": ('batch[1:] != (batch[0], 0, 0)', "False"),
    "a wider step with no named decider": ('decider != named_decider or ', ""),
    "a wider step that is not wider": ('size <= batch[0]', "False"),
}


def run_model(path: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-I", "-B", str(path)], capture_output=True, text=True, timeout=120, cwd=path.parent)


class Model(unittest.TestCase):
    def test_the_model_and_its_tests_pass(self):
        r = run_model(HW / "policy_model.py")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_a_model_without_any_one_guard_is_rejected(self):
        text = (HW / "policy_model.py").read_text(encoding="utf-8")
        for name, (guard, replacement) in GUARDS.items():
            with self.subTest(guard=name):
                self.assertEqual(text.count(guard), 1, guard)
                with tempfile.TemporaryDirectory(prefix="hw-model-") as tmp:
                    copy = Path(tmp) / "policy_model.py"
                    copy.write_text(text.replace(guard, replacement), encoding="utf-8")
                    self.assertNotEqual(run_model(copy).returncode, 0, name)

    def test_the_model_never_says_a_write_is_safe(self):
        text = (HW / "policy_model.py").read_text(encoding="utf-8")
        self.assertIn('MET = "conditions met: a person decides"', text)
        self.assertNotRegex(re.sub(r'"""(.|\n)*?"""|#.*|test_\w+|"[^"\n]*safe[^"\n]*"\)', "", text.split("class GateTests")[0]).lower(), r"return [\"']safe")


class FirstPage(unittest.TestCase):
    def setUp(self):
        self.start = (HW / "START_HERE.md").read_text(encoding="utf-8")

    def test_it_says_what_it_does_for_an_owner_what_to_try_first_and_what_never_to_start_with(self):
        for words in ("**What it does for an owner.**", "**Try one job first", "**Never start with**"):
            self.assertIn(words, self.start)
        self.assertLess(self.start.index("**Never start with**"), self.start.index("## Adoption instruction"))

    def test_both_introductions_say_that_the_two_earlier_records_are_what_an_update_needs(self):
        form = " ".join((HW / "FORMS" / "FLASH_APPROVAL.md").read_text(encoding="utf-8").split())
        start = " ".join(self.start.split())
        self.assertIn("For an update, the way back was also tested beforehand on that revision, and a verifier has passed both the recovery test and, after it, the bench test of that file;", start)
        self.assertIn("a recovery test none, and a bench test the recovery test first", start)
        self.assertIn("for an update, the way back already tested and the file's own bench test passed. A recovery test and a bench test need fewer earlier records: a recovery test none, and a bench test the recovery test first.", form)
        for text in (start, form):  # the general claim that every write needs both records is gone
            self.assertNotIn("a verifier has passed both the bench test of that file and the recovery test.", text)
            self.assertNotIn("with the way back already tested and the limits written down.", text)

    def test_each_neighbouring_playbook_has_a_boundary_that_says_who_decides(self):
        section = self.start.split("## Where this playbook stops")[1].split("\n## ")[0]
        for name in ("Quality", "Coding", "Operations", "Legal", "Product management", "IT and cybersecurity"):
            line = [l for l in section.splitlines() if l.startswith(f"- **{name}**")]
            self.assertEqual(len(line), 1, name)
            self.assertRegex(line[0], r"decid")


class Rules(unittest.TestCase):
    def test_the_flash_gate_names_each_condition(self):
        rule = [l for l in (HW / "CORE_RULES.md").read_text(encoding="utf-8").splitlines() if l.startswith("- **9.**")][0]
        for words in ("digest", "named small batch (at most five)", "time window", "bench record for exactly this file and hardware revision",
                      "recovery test of the way back that the verifier has passed", "The first recovery test and the bench test of a new file are themselves writes", "its own small approval",
                      "the bench person named in the approval present at every write", "a decider, a verifier and a bench person who did not write the change",
                      "FAIL, NOT CHECKED", "stops at once", "never try again blindly", "never says that a write is safe"):
            self.assertIn(words, rule)

    def test_a_mass_update_and_a_customer_device_have_their_own_rules(self):
        text = (HW / "CORE_RULES.md").read_text(encoding="utf-8")
        self.assertIn("- **10.** Never a mass update.", text)
        self.assertIn("A device at a customer is a matter of its own.", text)
        self.assertIn("consent", text)

    def test_urgent_warnings_put_danger_to_a_person_first_and_name_a_fallback(self):
        text = (HW / "AGENTS" / "README.md").read_text(encoding="utf-8")
        self.assertLess(text.index("Hardware owner, with a deputy (danger to a person"), text.index("Quality owner"))
        self.assertIn("Independent fallback for each urgent duty above", text)


# What the release added from the shared contract that concerns a write. Each is refused when it is taken out of a copy.
KEPT = {
    "CORE_RULES.md": ("A trial never writes to a device, a rig or a programmer.",
                      "A write to a device, a rig job that writes and a programmer run are never your own work in this sense, also on a spare board: rules 9 to 12 apply every time.",
                      "are required by this playbook and are never left out.",
                      "They add to rules 1 to 22 and never loosen one: where they differ, the stricter text wins."),
    "CONTROL_AND_INTERFACES.md": ("A write to a device is never a containment step: a way back is used only under rule 9",
                                  "never covers a write to a device: each write has its own approval on the form (rule 9).",
                                  "and no write goes on while it is open.",
                                  "A halt, a hold and the stops of rule 9 need nobody's leave.",
                                  "No write to a device runs unattended.",
                                  "where that record is stale, conflicting or unavailable, nothing is written.",
                                  "keep one writer at a time for a device under a lease or a fencing token",
                                  "where a control that the consequence or the law needs cannot be shown, nothing is written."),
}


def kept_problems(read):
    return [f"{name}: {words}" for name, all_words in KEPT.items() for words in all_words if " ".join(read(name).split()).count(words) != 1]


class SharedRules(unittest.TestCase):
    def test_the_shared_rules_loosen_nothing_about_a_write(self):
        self.assertEqual(kept_problems(lambda name: (HW / name).read_text(encoding="utf-8")), [])

    def test_each_sentence_taken_out_is_refused(self):
        for name, all_words in KEPT.items():
            text = " ".join((HW / name).read_text(encoding="utf-8").split())
            for words in all_words:
                with self.subTest(words=words):
                    copy = lambda n, name=name, words=words: text.replace(words, "") if n == name else (HW / n).read_text(encoding="utf-8")
                    self.assertEqual(kept_problems(copy), [f"{name}: {words}"])


class Download(unittest.TestCase):
    def check(self, folder):
        return subprocess.run([sys.executable, "-I", "-B", str(folder / "policy_model.py"), "--package"], capture_output=True, text=True, timeout=120)

    def test_the_folder_matches_its_checksum_lists_and_a_change_is_refused(self):
        self.assertEqual(self.check(HW).returncode, 0, self.check(HW).stdout)
        with tempfile.TemporaryDirectory(prefix="hw-package-") as tmp:
            copy = Path(tmp) / "hw"
            shutil.copytree(HW, copy)
            self.assertEqual(self.check(copy).returncode, 0)
            rules = copy / "CORE_RULES.md"
            rules.write_text(rules.read_text(encoding="utf-8") + "\n", encoding="utf-8")
            self.assertNotEqual(self.check(copy).returncode, 0)
            shutil.copy2(HW / "CORE_RULES.md", rules)
            (copy / "extra.txt").write_text("x", encoding="utf-8")
            self.assertNotEqual(self.check(copy).returncode, 0)


class Registry(unittest.TestCase):
    def test_the_playbook_is_listed_and_the_readmes_name_it(self):
        entry = [p for p in json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["packages"] if p["id"] == "hardware-firmware"]
        self.assertEqual(len(entry), 1)
        self.assertEqual(entry[0]["path"], "playbooks/hardware-firmware")
        self.assertIn(entry[0]["status"], ("release prepared", "released"))
        self.assertIn("playbooks/hardware-firmware", (ROOT / "README.md").read_text(encoding="utf-8"))
        self.assertIn("playbooks/hardware-firmware", (ROOT / "KNOWN_LIMITS.md").read_text(encoding="utf-8"))
        self.assertNotIn("hardware-firmware", (ROOT / "templates" / "playbook" / "not-refreshed.json").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
