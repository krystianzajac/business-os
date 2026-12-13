"""Protected findings: where a department has a place for them, only its reviewer may save there, and no agent may read it."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

DEPARTMENTS = Path(__file__).resolve().parent.parent / "blueprint-contract" / "departments"
PLACE = "protected-findings"


class ProtectedFindings(unittest.TestCase):
    def test_only_the_reviewer_has_access_and_only_to_draft(self):
        checked = 0
        for folder in sorted(p for p in DEPARTMENTS.iterdir() if p.is_dir()):
            specs = [json.loads(p.read_text(encoding="utf-8"))["spec"] for p in sorted(folder.glob("*.blueprint.json"))]
            held = {s["roles"][0]: [c for c in s["permissions"]["allow"] if c.split(".")[0] == PLACE] for s in specs}
            if any(held.values()) or PLACE in (folder / "README.md").read_text(encoding="utf-8"):
                checked += 1
                for role, access in held.items():
                    self.assertEqual(access, [f"{PLACE}.draft"] if role == "reviewer" else [], f"{folder.name} {role}")
        self.assertTrue(checked)


if __name__ == "__main__":
    unittest.main()
