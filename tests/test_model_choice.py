"""The lead chooses a model for every agent it starts; no role file forces the lead's own model on the team.
A role file carries no model key in its front matter (Claude Code reads that key as a model name); the sentence about
who names the model is a line in the body, fixed by the agent templates.

The Coding playbook gets the same rule in its own release. GTM names models in OPERATIONS/BOOTSTRAP_AND_RUNTIME.md and its
role files have no model line."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PARAGRAPH = (
    "**Model choice.** The lead chooses a model for every agent it starts, and names it when it starts the "
    "agent. Use a smaller model for bounded work that is easy to check, and a stronger one for hard judgement,"
    " design, security or anything costly to get wrong. An agent never gets the lead's model only because the "
    "lead runs on it. Use the most expensive model only for a stated reason, recorded with the task. The "
    "Devil's Advocate and the verifier run on a model at least as capable as the one that did the work they "
    "check. Use only models the business has approved for the data, follow any model or spending limit the "
    "owner has set, and change a choice on measured quality and cost. In Claude Code, an agent started without"
    " a named model normally runs on the lead's model, so always name one. If the platform cannot set a model "
    "for each agent, tell the owner. Managed settings can override the choice, so check which model an agent "
    "actually ran on before you rely on its review.")
FIXED_BODY_LINES = {
    "Model: the lead names the model when it starts this agent.",
    "Model: the lead names the model when it starts this agent; it is at least as capable as the model that did the work it challenges.",
}
PLAYBOOKS = [p for p in json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["packages"] if p["type"] == "playbook"]
# A playbook that pins a contract says so in packages.json or, when it pins the released one, in its COMMON_PIN.md.
DEPARTMENTS = [p for p in PLAYBOOKS if p.get("common_contract") or (ROOT / p["path"] / "COMMON_PIN.md").is_file()]


class ModelChoice(unittest.TestCase):
    def test_no_role_file_sets_a_model(self):
        seen = 0
        for p in (p for p in PLAYBOOKS if p["id"] != "coding"):
            for f in sorted((ROOT / p["path"]).glob("AGENTS/*.md")):
                seen += 1
                with self.subTest(file=f.relative_to(ROOT).as_posix()):
                    text = f.read_text(encoding="utf-8")
                    head = re.match(r"---\n(.*?\n)---\n", text, re.S)
                    # No model key at all: a sentence there would be read as a model name.
                    self.assertEqual(re.findall(r"(?mi)^\s*model\s*:.*$", head.group(1) if head else ""), [])
                    if head and p in DEPARTMENTS:
                        # The sentence is in the body, once, as the agent templates fix it.
                        lines = [l for l in text[head.end():].splitlines() if l.startswith("Model: ")]
                        self.assertEqual(len(lines), 1)
                        self.assertIn(lines[0], FIXED_BODY_LINES)
        self.assertGreaterEqual(seen, 57)

    def test_every_department_lead_has_the_paragraph_word_for_word(self):
        self.assertGreaterEqual(len(DEPARTMENTS), 10)  # nine department playbooks and the code health candidate
        for p in DEPARTMENTS:
            with self.subTest(id=p["id"]):
                name = {"executive-management": "executive-lead.md", "code-health": "code-steward.md"}.get(p["id"], "lead.md")
                lines = (ROOT / p["path"] / "AGENTS" / name).read_text(encoding="utf-8").splitlines()
                self.assertEqual(lines.count(PARAGRAPH), 1)


if __name__ == "__main__":
    unittest.main()
