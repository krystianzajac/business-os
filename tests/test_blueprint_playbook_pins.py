"""A department Blueprint sheet's routing rows are the playbook's, at the revision its files pin, and in the working tree.

Each Blueprint file names the playbook revision it was written against. A carrier that follows that revision must get the same
rows as the sheet shows, so the sheet is compared with `git show <revision>:<playbook file>` as well as with the file as it is
now (the Blueprint tests do the second). Where the history is not there (a shallow checkout), the test says so and FAILS: a
check that cannot read the pinned revision must not pass. The validate workflow fetches the full history for this.
"""
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
import test_customer_experience_blueprints as cx  # noqa: E402
import test_operations_blueprints as ops  # noqa: E402
import test_people_culture_blueprints as peo  # noqa: E402
import test_department_shared_rules as shared  # noqa: E402

# module, playbook id, the two files that pin the revision, the sheet
DEPARTMENTS = [
    (ops, "operations", ["operations-coordinator", "operations-reviewer"]),
    (cx, "customer-experience", ["customer-support", "customer-reviewer"]),
    (peo, "people-culture", ["people-specialist", "people-reviewer"]),
]
NEWER = list(DEPARTMENTS)  # the three whose recipients changed after the revision below
# The older pairs brought up to the standard of the newer ones, and the last three pairs built to it (Executive management, Project management and Product management, shared.LAST2): the same check, through the shared routing rules. Their playbooks' tables did not change after the revision below,
# so the negative case for them is a changed or removed row, in the shared test.
DEPARTMENTS += [(shared.routing_module(p), p, [shared.PAIRS[p][0], shared.PAIRS[p][1]]) for p in shared.UPGRADED]


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)


def pinned(folder, names, playbook):
    revs = set()
    for name in names:
        spec = json.loads((ROOT / "blueprint-contract" / "departments" / folder / f"{name}.blueprint.json").read_text(encoding="utf-8"))["spec"]
        revs |= {p["revision"] for p in spec["playbooks"] if p["ref"] == playbook}
    return revs


def at_revision(rev, playbook):
    """The playbook's AGENTS/README.md at `rev`, or a message saying why it cannot be read."""
    if not re.fullmatch(r"[0-9a-f]{40}", rev):
        return None, f"the pinned revision {rev!r} is not a full commit hash"
    if git("cat-file", "-e", f"{rev}^{{commit}}").returncode != 0:
        return None, (f"the pinned revision {rev} is not in this checkout's history (a shallow clone?). "
                      "Fetch the full history (CI uses fetch-depth: 0); this check does not pass without it")
    shown = show(rev, playbook, "AGENTS/README.md")
    if shown.returncode != 0:
        return None, f"playbooks/{playbook}/AGENTS/README.md does not exist at {rev}"
    return shown.stdout, ""


def show(rev, playbook, path):
    """A file of the playbook at `rev`: where a released playbook lives, or else where a candidate does (a candidate moves when it is released)."""
    shown = git("show", f"{rev}:playbooks/{playbook}/{path}")
    return shown if shown.returncode == 0 else git("show", f"{rev}:candidates/{playbook}/{path}")


class PinnedRevision(unittest.TestCase):
    def test_each_sheet_matches_its_playbook_at_the_pinned_revision(self):
        for mod, playbook, names in DEPARTMENTS:
            with self.subTest(playbook=playbook):
                revs = pinned(playbook, names, playbook)
                self.assertEqual(len(revs), 1, f"{playbook}: the two Blueprint files pin different revisions: {sorted(revs)}")
                (rev,) = revs
                text, why = at_revision(rev, playbook)
                self.assertIsNotNone(text, why)
                self.assertEqual(mod.routing_problems(mod.SHEET, mod.playbook_rows(text)), [], f"{playbook} at {rev}")

    def test_each_role_card_sentence_a_sheet_quotes_is_in_its_playbook_at_the_pinned_revision(self):
        for mod, playbook, names in DEPARTMENTS:
            if playbook not in shared.UPGRADED:
                continue
            with self.subTest(playbook=playbook):
                (rev,) = pinned(playbook, names, playbook)
                self.assertEqual(shared.card_problems(playbook, lambda path: (lambda r: r.stdout if r.returncode == 0 else None)(show(rev, playbook, path))), [])
                self.assertTrue(shared.card_problems(playbook, lambda path: None))

    def test_a_pinned_revision_whose_table_differs_from_the_sheet_is_found(self):
        """On the revision before the recipients change, the sheets' routing rows are not the playbook's: the check must say so."""
        for mod, playbook, _ in NEWER:
            with self.subTest(playbook=playbook):
                old = "2b5740ab3d1038c286e28234dfe1dc8d1407fbc3"
                text, why = at_revision(old, playbook)
                self.assertIsNotNone(text, why)
                self.assertTrue(mod.routing_problems(mod.SHEET, mod.playbook_rows(text)))

    def test_a_missing_history_fails_and_does_not_pass_quietly(self):
        text, why = at_revision("f" * 40, "operations")
        self.assertIsNone(text)
        self.assertIn("not in this checkout's history", why)
        self.assertIn("is not a full commit hash", at_revision("main", "operations")[1])


if __name__ == "__main__":
    unittest.main()
