"""Checks of the hardware and firmware candidate: its small offline model runs, and its first page, boundaries and registry entries are still there.

Text checks prove what the pages say, never that the rules work. The model checks have mutations that must be rejected:
removing any one guard of the flash gate must make the model's own tests fail."""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HW = ROOT / "candidates" / "hardware-firmware"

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
    "the same person on both sides": ('approval["decider"].casefold() == approval["author"].casefold()', "False"),
    "no person at the bench": ('unnamed(person)', "False"),
    "a hazard needs a person for every unit": ('or approval["hazards"]) and', "or False) and"),
    "no way back tested for this file": ('way_back[0] == "tested"', "True"),
    "a way back for another revision": ('way_back[2] == approval["revision"]', "True"),
    "the file as its own way back": ('and approval["way_back"] != approval["file"]', ""),
    "a customer's device with no own unit": ('own_unit_confirmed is not True', "False"),
    "a customer's device as the first unit": ('devices[0] not in customer', "True"),
    "a reading outside the limits": ('low <= volts <= high and temp <= approval["temp_max"]', "True"),
    "heat": (' and temp <= approval["temp_max"])', ")"),
    "a gap in the readings": ('t - last > max_gap or ', ""),
    "readings that end early": ('end - last > max_gap', "False"),
    "a name with something unseen in it": ('x != unicodedata.normalize("NFKC", x) or ', ""),
    "a digest in two spellings": ('[0-9a-f]{64}', '[0-9a-fA-F]{64}'),
    "more than a small batch": ('1 <= len(devices) <= SMALL_BATCH', '1 <= len(devices)'),
    "two devices that differ in case": ('len({d.casefold() for d in devices}) == len(devices)', "True"),
    "a silent device counted as a success": ('batch[1:] != (batch[0], 0, 0)', "False"),
    "a wider step with no named decider": ('decider != named_decider or ', ""),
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

    def test_each_neighbouring_playbook_has_a_boundary_that_says_who_decides(self):
        section = self.start.split("## Where this playbook stops")[1].split("\n## ")[0]
        for name in ("Quality", "Coding", "Operations", "Legal", "Product management", "IT and cybersecurity"):
            line = [l for l in section.splitlines() if l.startswith(f"- **{name}**")]
            self.assertEqual(len(line), 1, name)
            self.assertRegex(line[0], r"decid")


class Rules(unittest.TestCase):
    def test_the_flash_gate_names_each_condition(self):
        rule = [l for l in (HW / "CORE_RULES.md").read_text(encoding="utf-8").splitlines() if l.startswith("- **9.**")][0]
        for words in ("digest", "named small batch (at most five)", "time window", "way back that has already been tested", "mains voltage, a battery, heat, movement or radio",
                      "a person who did not write the change", "stops at once", "never try again blindly", "never says that a write is safe"):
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


class Registry(unittest.TestCase):
    def test_the_candidate_is_listed_and_the_readmes_name_it(self):
        entry = [p for p in json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["packages"] if p["id"] == "hardware-firmware"]
        self.assertEqual(len(entry), 1)
        self.assertEqual(entry[0]["status"], "candidate")
        self.assertIn("candidates/hardware-firmware", (ROOT / "README.md").read_text(encoding="utf-8"))
        self.assertIn("hardware-firmware", (ROOT / "candidates" / "README.md").read_text(encoding="utf-8"))
        self.assertIn("candidates/hardware-firmware", (ROOT / "KNOWN_LIMITS.md").read_text(encoding="utf-8"))
        self.assertNotIn("hardware-firmware", (ROOT / "templates" / "playbook" / "not-refreshed.json").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
