from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]

class PublicRationaleContractTests(unittest.TestCase):
    def test_explanatory_document_is_on_adoption_path(self):
        rationale = ROOT / 'WHY_THIS_PLAYBOOK_EXISTS.md'
        self.assertTrue(rationale.is_file())
        self.assertIn('WHY_THIS_PLAYBOOK_EXISTS.md', (ROOT / 'START_HERE.md').read_text())
        self.assertIn('WHY_THIS_PLAYBOOK_EXISTS.md', (ROOT / 'MASTER_PLAYBOOK.md').read_text())

    def test_reasoning_and_non_goals_are_explicit(self):
        text = (ROOT / 'WHY_THIS_PLAYBOOK_EXISTS.md').read_text()
        for phrase in ('The problem we are trying to solve', 'What success looks like',
                       'Non-goals', 'Practical lessons', 'Why the architecture',
                       'What is specified, tested and enforced',
                       'How to measure', 'Continuous improvement'):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_rationale_does_not_claim_installed_security_controls(self):
        text = (ROOT / 'WHY_THIS_PLAYBOOK_EXISTS.md').read_text()
        self.assertIn('TESTED LOCALLY', text)
        self.assertIn('EXTERNALLY ENFORCED', text)
        self.assertIn('does **not** create', text)

    def test_root_doc_is_not_accidentally_always_loaded(self):
        core = (ROOT / 'CORE_RULES.md').read_text()
        self.assertLess(len(core.split()), 800)
        self.assertNotIn('WHY_THIS_PLAYBOOK_EXISTS.md', core)

    def test_no_machine_paths_or_long_dashes_in_public_explanatory_documents(self):
        for path in (ROOT / 'WHY_THIS_PLAYBOOK_EXISTS.md',):
            with self.subTest(path=path.name):
                text = path.read_text()
                self.assertNotIn('/mnt/data/', text)
                self.assertNotIn('/Users/', text)
                self.assertNotIn('\u2013', text)
                self.assertNotIn('\u2014', text)

if __name__ == '__main__':
    unittest.main()
