import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from contextlib import redirect_stderr
from io import StringIO

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('role_guard', ROOT/'scripts/role_write_guard.py')
role_guard=importlib.util.module_from_spec(spec)
spec.loader.exec_module(role_guard)

class RoleWriteGuardTests(unittest.TestCase):
    def setUp(self):
        self.dir=tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.root=Path(self.dir.name)

    def check(self,path,role='devils-advocate',tool='Write'):
        return role_guard.decide({'tool_name':tool, 'tool_input':{'file_path':str(path)}},role,self.root)

    def test_da_can_write_own_findings(self):
        self.assertIsNone(self.check(self.root/'.playbook/reviews/da/finding.md'))
    def test_da_cannot_edit_product_code(self):
        self.assertIsNotNone(self.check(self.root/'src/app.ts'))
    def test_da_cannot_write_another_reviewers_state(self):
        self.assertIsNotNone(self.check(self.root/'.playbook/reviews/verifier/findings.md'))
    def test_lead_can_write_state_only(self):
        self.assertIsNone(self.check(self.root/'.playbook/state/lead/resume.md',role='lead'))
        self.assertIsNotNone(self.check(self.root/'src/app.ts',role='lead'))
    def test_traversal_escape_is_denied(self):
        self.assertIsNotNone(self.check(self.root/'.playbook/reviews/da/../../../../secrets.env'))
    def test_symlink_escape_is_denied(self):
        target=self.root/'secret'
        target.mkdir()
        allowed=self.root/'.playbook/reviews/da'
        allowed.mkdir(parents=True)
        (allowed/'escape').symlink_to(target, target_is_directory=True)
        self.assertIsNotNone(self.check(allowed/'escape/file.md'))
    def test_allowed_findings_root_cannot_be_a_symlink(self):
        target=self.root/'src'
        target.mkdir()
        allowed=self.root/'.playbook/reviews/da'
        allowed.parent.mkdir(parents=True)
        allowed.symlink_to(target, target_is_directory=True)
        self.assertIsNotNone(self.check(allowed/'file.md'))

    def test_edit_is_guarded(self):
        self.assertIsNotNone(self.check(self.root/'src/main.py',tool='Edit'))
    def test_bad_role_does_not_fall_through(self):
        self.assertIsNotNone(role_guard.decide({'tool_name':'Write','tool_input':{'file_path':str(self.root/'x')}}, 'made-up', self.root))
    def test_malformed_event_fails_closed(self):
        with self.assertRaises(ValueError): role_guard.decide({'tool_name':'Write','tool_input':None},'lead',self.root)

if __name__=='__main__':unittest.main()
