"""agent-teams v0.6: supervision links to the public tools that exist, and the owner-attention rules stay in the recipe.

Run: python3 -I -m unittest discover -s tests -v   (from the repository root)
"""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RECIPE = ROOT / "recipes" / "agent-teams" / "RECIPE.md"


class AgentTeamsV06(unittest.TestCase):
    def setUp(self) -> None:
        self.text = RECIPE.read_text(encoding="utf-8")

    def section(self, title: str) -> str:
        m = re.search(r"^## %s\n(.*?)(?=^## )" % re.escape(title), self.text, re.M | re.S)
        self.assertIsNotNone(m, "section %r is missing" % title)
        return m.group(1)

    def test_revision_matches_the_package_registry(self) -> None:
        self.assertIn("`agent-teams`, v0.6.0-rc.1, candidate", self.text)
        packages = json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["packages"]
        self.assertEqual([p["version"] for p in packages if p["id"] == "agent-teams"], ["0.6.0-rc.1"])

    def test_every_relative_link_resolves(self) -> None:
        links = [l for l in re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", self.text) if not l.startswith("http")]
        self.assertTrue(links)
        for link in links:
            self.assertTrue((RECIPE.parent / link).resolve().exists(), link)

    def test_supervision_links_the_existing_material(self) -> None:
        rules = self.section("Operating rules")
        for words in ("watchdog_probe.py", "WATCHDOG_SETUP.md", "health_probe.py", "`WATCHER_STALE`",
                      "register-recurring-responsibility/RECIPE.md", "never the watcher itself",
                      '"Running" alone is never healthy', "compares the live teammates with the watch list",
                      "the freeze waits for the teammate's written acknowledgement"):
            self.assertIn(words, rules)

    def test_owner_attention(self) -> None:
        owner = self.section("Owner attention")
        for words in ("**Every ask is a card:**", "in the same turn the ask is made",
                      "**The answer goes last:**", "final message of the turn",
                      "**No announced-but-unrun actions:**", "register it with a date",
                      "**No local paths:**", "never send a remote owner to a local path or localhost", "say which route was used",
                      "**Answers you haven't seen:** rule 6a", "holds one ask", "are not an approval",
                      "Ask for typed text or a tap", "This never widens the mandate", "check a current source and name it"):
            self.assertIn(words, owner)

    def test_checklist_scores_owner_attention(self) -> None:
        checklist = self.section("Checklist (scorable)")
        for words in ("Every ask to the owner is a card", "Each turn ends with the answer",
                      "No local path or localhost sent to a remote owner", "checked by a separate scheduled check",
                      "started the next unblocked item within one routine check", "live request of the right kind",
                      "what did not run says NOT CHECKED", "a sign of delivery per recipient", "No review thread resolved with a question open",
                      "no approval was taken from dictated words", "the smallest that would do"):
            self.assertIn(words, checklist)


if __name__ == "__main__":
    unittest.main()
