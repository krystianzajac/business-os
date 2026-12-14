"""v6.8 release note documentation contracts; not a live CI/provider gate."""
from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[2]
class ProductReleaseNoteContractTests(unittest.TestCase):
    def test_release_notes_exist_and_are_linked(self):
        for name in ('OPERATIONS/RELEASE_NOTES.md','TEMPLATES/PRODUCT_RELEASE_NOTES.md'):
            self.assertTrue((ROOT/name).is_file())
            self.assertIn(name,(ROOT/'START_HERE.md').read_text())
            self.assertIn(name,(ROOT/'PLAYBOOK.md').read_text())
    def test_release_notes_cannot_claim_unverified_ship(self):
        s=(ROOT/'OPERATIONS/RELEASE_NOTES.md').read_text()
        for phrase in ('actual deployed','read-back','rollback','FAILED','customer-facing','personal information','Git tag','release mandate'):
            self.assertIn(phrase,s)
    def test_template_tracks_truthful_deployment_and_rollback(self):
        s=(ROOT/'TEMPLATES/PRODUCT_RELEASE_NOTES.md').read_text()
        for phrase in ('Deployed revision','Previous confirmed','Actual deployment','Task state','rolled back','Known issues','Security and privacy','Publication link'):
            self.assertIn(phrase,s)
    def test_release_check_and_changelog_distinction(self):
        self.assertIn('Release notes match',(ROOT/'CONTROL/RELEASE_ENFORCEMENT.md').read_text())
        self.assertIn('playbook changelog',(ROOT/'CHANGELOG.md').read_text())
