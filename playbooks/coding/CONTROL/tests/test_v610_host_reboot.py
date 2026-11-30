"""Optional host-reboot safety guidance contracts (not live OS enforcement)."""
from pathlib import Path
import unittest
ROOT = Path(__file__).resolve().parents[2]
def read(path): return (ROOT / path).read_text()
class OptionalHostRebootTests(unittest.TestCase):
    def test_off_by_default_and_owner_authority(self):
        s=read('OPERATIONS/HOST_REBOOT_AND_RESUME.md')
        for x in ('Default: DISABLED','owner-authorised','outside agent-writable','No approved record','no delegated reboot'):
            self.assertIn(x,s)
    def test_recovery_before_reboot_right(self):
        s=read('OPERATIONS/HOST_REBOOT_AND_RESUME.md')
        self.assertLess(s.index('Recover after reboot'),s.index('Initiate an unattended reboot'))
        self.assertIn('Owner manually reboots',s)
        self.assertIn('HOST_RESUME_NOT_AUTOMATED',s)
    def test_security_not_sacrificed_silently(self):
        s=read('OPERATIONS/HOST_REBOOT_AND_RESUME.md')
        for x in ('FileVault','not','default','non-admin','administrator password','sudoers','visudo -c','rate limits','physical-access'):
            self.assertIn(x,s)
    def test_one_writer_and_host_quiescence(self):
        s=read('OPERATIONS/HOST_REBOOT_AND_RESUME.md')
        for x in ('one active writer','quiescence barrier','teammate','backup restore','CI','--continue','wrong','reboot in a loop'):
            self.assertIn(x,s)
    def test_templates_and_adoption_links(self):
        for f in ('TEMPLATES/HOST_REBOOT_APPROVAL.md','TEMPLATES/HOST_REBOOT_RESUME_NOTE.md'):
            self.assertTrue((ROOT/f).is_file())
        for f in ('START_HERE.md','BOOTSTRAP/AGENT_HOST_AND_CI.md','PLAYBOOK.md'):
            self.assertIn('OPERATIONS/HOST_REBOOT_AND_RESUME.md',read(f))
        self.assertIn('Agent host (optional)',read('TEMPLATES/CAPABILITIES_TEMPLATE.md'))
