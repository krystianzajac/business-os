"""Every playbook says it in the rules that are always read: an agent never asks a person about its own work, and still asks where an approval is named."""
import pathlib
import unittest

PLAYBOOKS = pathlib.Path(__file__).resolve().parent.parent / "playbooks"


class OwnWork(unittest.TestCase):
    def test_all_eleven_core_rules_say_it(self):
        pages = sorted(PLAYBOOKS.glob("*/CORE_RULES.md"))
        self.assertEqual(len(pages), 11)
        for page in pages:
            text = " ".join(page.read_text(encoding="utf-8").split())
            with self.subTest(page.parent.name):
                self.assertIn("Never ask about your own work", text)
                if page.parent.name != "coding":
                    for words in ("Make sure it is yours and nobody is using it", "Ask only where this playbook names an approval", "money, someone else's work, data or access, a promise or a publication"):
                        self.assertIn(words, text)

    def test_coding_keeps_the_real_exceptions_and_names_the_question_that_is_never_sent(self):
        core = " ".join((PLAYBOOKS / "coding" / "CORE_RULES.md").read_text(encoding="utf-8").split())
        self.assertIn("request one precise decision only for out-of-mandate scope, irreversible actions, privileged changes, unapproved financial commitments or protected policy changes", core)
        lead = " ".join((PLAYBOOKS / "coding" / "AGENTS" / "lead.md").read_text(encoding="utf-8").split())
        for words in ("Never ask the owner about your own work", "Make sure it is yours and nobody is using it", 'A question like "may I delete my old test copies?" is never sent.'):
            self.assertIn(words, lead)


if __name__ == "__main__":
    unittest.main()
