"""Every playbook says it in the rules that are always read: an agent never asks a person about its own work, and still asks where an approval is named."""
import pathlib
import unittest

PLAYBOOKS = pathlib.Path(__file__).resolve().parent.parent / "playbooks"


class OwnWork(unittest.TestCase):
    def test_all_fourteen_core_rules_say_it(self):
        pages = sorted(PLAYBOOKS.glob("*/CORE_RULES.md"))
        self.assertEqual(len(pages), 14)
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



class NoCompliancePolice(unittest.TestCase):
    def test_all_fourteen_core_rules_say_it_and_keep_what_the_law_requires(self):
        for page in sorted(PLAYBOOKS.glob("*/CORE_RULES.md")):
            text = " ".join(page.read_text(encoding="utf-8").split())
            with self.subTest(page.parent.name):
                if page.parent.name == "coding":
                    self.assertIn("Add no unrequested disclaimers, caveats or labels.", text)
                    text = " ".join((page.parent / "AGENTS" / "lead.md").read_text(encoding="utf-8").split())
                if page.parent.name == "gtm":    # the work itself has its own rule there; the message stays here
                    for words in ("Don't play compliance police", "Add no unrequested disclaimer, caveat or label to messages about your work",
                                  "Confident copy, nothing left to remove", "the law, a platform, this playbook or the owner requires it", "Never state what is false",
                                  "tell the owner once, in one line, outside the work. Where this playbook says stop"):
                        self.assertIn(words, text)
                    continue
                for words in ("Don't play compliance police", "Add no disclaimer, caveat, safety note or label that nobody asked for", "Keep the text that the law, the owner or this playbook requires", "never state what is false",
                              "tell the owner once, in one line, outside the work. Where this playbook says stop, stop that part and carry on with the rest"):
                    self.assertIn(words, text)

    def test_the_writing_rules_say_it_too(self):
        folder = PLAYBOOKS.parent / "recipes" / "copywriting"
        for name in ("SKILL.md", "RECIPE.md"):
            self.assertIn("**Confident copy: nothing left to remove.**", (folder / name).read_text(encoding="utf-8"), name)


if __name__ == "__main__":
    unittest.main()
