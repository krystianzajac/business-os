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

    # The protected-findings folder: a deposit place for matters about the business's own people.
    PF='.playbook/reviews/protected-findings'
    def deposit(self):
        folder=self.root/self.PF; folder.mkdir(parents=True,exist_ok=True); return folder
    def test_the_three_reviewers_that_may_deposit_can_write_there(self):
        self.deposit()
        for role in ('devils-advocate','independent-verifier','combined-reviewer'):
            with self.subTest(role=role):
                self.assertIsNone(self.check(self.root/self.PF/'item.md',role=role))
    def test_ux_reviewer_and_lead_cannot_write_there(self):
        self.deposit()
        for role in ('ux-reviewer','lead'):
            with self.subTest(role=role):
                self.assertIsNotNone(self.check(self.root/self.PF/'item.md',role=role))
    def test_the_deposit_folder_opens_nothing_else(self):
        for path in ('src/app.ts','.playbook/reviews/verifier/f.md','.playbook/reviews/protected-findings-extra/f.md','.playbook/reviews/da/../../x'):
            with self.subTest(path=path):
                self.assertIsNotNone(self.check(self.root/path,role='devils-advocate'))
    def test_the_deposit_folder_cannot_escape_by_traversal(self):
        self.deposit()
        self.assertIsNotNone(self.check(self.root/self.PF/'../../../src/app.ts',role='independent-verifier'))
    def test_the_deposit_folder_cannot_be_a_symlink(self):
        target=self.root/'src'; target.mkdir()
        folder=self.root/self.PF; folder.parent.mkdir(parents=True)
        folder.symlink_to(target,target_is_directory=True)
        self.assertIsNotNone(self.check(folder/'item.md',role='combined-reviewer'))
    def test_a_redirected_own_folder_still_leaves_the_deposit_folder_usable_and_nothing_else(self):
        src=self.root/'src'; src.mkdir()
        own=self.root/'.playbook/reviews/da'; own.parent.mkdir(parents=True)
        own.symlink_to(src,target_is_directory=True)
        self.deposit()
        self.assertIsNotNone(self.check(own/'f.md'))
        self.assertIsNone(self.check(self.root/self.PF/'item.md'))
    def test_the_command_line_refuses_the_ux_reviewer_in_the_deposit_folder(self):
        self.deposit()
        import subprocess,sys
        def run(role):
            ev=json.dumps({'tool_name':'Write','tool_input':{'file_path':str(self.root/self.PF/'item.md')}})
            return subprocess.run([sys.executable,'-I','-B',str(ROOT/'scripts/role_write_guard.py'),'--role',role,'--root',str(self.root)],input=ev,capture_output=True,text=True).returncode
        self.assertEqual(run('ux-reviewer'),2)
        self.assertEqual(run('devils-advocate'),0)

    # The deposit folder must already exist as a real directory: an empty project has none.
    def test_an_empty_project_has_no_deposit_folder_and_every_depositor_is_refused(self):
        for role in ('devils-advocate','independent-verifier','combined-reviewer'):
            with self.subTest(role=role):
                denial=self.check(self.root/self.PF/'item.md',role=role)
                self.assertIsNotNone(denial)
                self.assertIn('missing',denial)
        self.assertFalse((self.root/self.PF).exists())
    def test_a_file_in_place_of_the_deposit_folder_is_refused(self):
        folder=self.root/self.PF; folder.parent.mkdir(parents=True); folder.write_text('x')
        self.assertIsNotNone(self.check(folder/'item.md',role='devils-advocate'))
    def test_the_deposit_folder_must_not_be_a_symlink_even_to_a_real_directory(self):
        real=self.root/'elsewhere'; real.mkdir()
        folder=self.root/self.PF; folder.parent.mkdir(parents=True); folder.symlink_to(real,target_is_directory=True)
        self.assertIsNotNone(self.check(folder/'item.md',role='independent-verifier'))
    def test_the_own_findings_folder_still_needs_no_precreation(self):
        self.assertIsNone(self.check(self.root/'.playbook/reviews/da/finding.md'))
    def test_the_command_line_refuses_a_missing_deposit_folder(self):
        import subprocess,sys
        ev=json.dumps({'tool_name':'Write','tool_input':{'file_path':str(self.root/self.PF/'item.md')}})
        r=subprocess.run([sys.executable,'-I','-B',str(ROOT/'scripts/role_write_guard.py'),'--role','devils-advocate','--root',str(self.root)],input=ev,capture_output=True,text=True)
        self.assertEqual(r.returncode,2); self.assertIn('missing',r.stderr)

if __name__=='__main__':unittest.main()
