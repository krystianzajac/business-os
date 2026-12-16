"""V6.5 document and safety contracts. These do not assert provider enforcement."""
import ast
import json
import re
import unittest
from pathlib import Path
R=Path(__file__).resolve().parents[2]

def read(path):return (R/path).read_text()

class V65ContractTests(unittest.TestCase):
    def test_outcome_profiles_are_explicit_and_opt_in(self):
        s=read('OPERATIONS/ELEVATED_MODE.md')
        for word in ('protected_ci','lead_held_keys_accepted','RELEASE_NOT_ENFORCED', 'authenticated', 'low-sensitivity', 'read back', 'rollback', 'revocation'):
            self.assertIn(word.lower(),s.lower())
        self.assertIn('No approval means',read('FORMS/ELEVATED_MODE.md'))
    def test_first_hour_is_separate_from_release_readiness(self):
        s=read('BOOTSTRAP/FIRST_HOUR.md')
        self.assertIn('Owner questions, with safe defaults',s)
        self.assertIn('First-hour checklist',s)
        self.assertIn('first production release',s)
        self.assertIn('Flutter',s)
        self.assertIn('synthetic/non-sensitive',s.lower())
    def test_no_pr_code_runs_under_privileged_workflow(self):
        s=read('CONTROL/examples/risk-tier-base-only.yml')
        self.assertIn('pull_request_target',s)
        self.assertIn('persist-credentials: true',s)
        self.assertIn('git fetch --no-tags',s)
        self.assertIn('git config --local --unset-all http.https://github.com/.extraheader',s)
        self.assertNotIn('github.event.pull_request.head.sha }}\n          fetch-depth',s)
        self.assertIn('Never run them',s) if 'Never run them' in s else self.assertIn('never run them',s.lower())
        t=read('CONTROL/examples/playbook-tier.yml')
        self.assertIn('PR can remove or disable THIS JOB',t)
    def test_role_has_scoped_hook_and_persistence(self):
        for role in ('devils-advocate','independent-verifier','combined-reviewer','ux-reviewer'):
            s=read('AGENTS/'+role+'.md')
            self.assertIn('Write, Edit',s)
            self.assertIn('role_write_guard.py',s)
            self.assertIn('onFailure: block',s)
            self.assertIn('"'+role+'"',s)
        s=read('CONTROL/REVIEWER_WRITE_FENCE.md')
        self.assertIn('Bash',s)
        self.assertIn('read-only',s)
    def test_watchdog_is_supplied_but_external_scheduler_is_not(self):
        s=read('CONTROL/WATCHDOG_SETUP.md')
        self.assertIn('watchdog_probe.py',s)
        self.assertIn('independent',s.lower())
        self.assertIn('never',s.lower())
        self.assertIn('WATCHDOG_NOT_AUTOMATED',s)
    def test_spec_freeze_and_scenario_tag(self):
        for p in ('FORMS/FEATURE_SPEC.md','FORMS/AGENTS.md'):
            self.assertIn('[SPEC <',read(p))
        self.assertIn('frozen before DA',read('FORMS/FEATURE_SPEC.md'))
        self.assertIn('Permanent guard',read('FORMS/LESSON_ENTRY.md'))
    def test_one_status_glossary_covers_constant_probe_outputs(self):
        d=json.loads(read('CONTROL/STATUS_GLOSSARY.json'))
        allowed=set(d['probe_statuses'])
        self.assertEqual(len(allowed),len(d['probe_statuses']))
        # Discover direct literal status/result output values in executable probes,
        # including IfExp alternatives. No regex over all uppercase nouns.
        for p in (R/'CONTROL/scripts').glob('*.py'):
            tree=ast.parse(p.read_text())
            for node in ast.walk(tree):
                if not isinstance(node,ast.Dict):continue
                for k,v in zip(node.keys,node.values):
                    if isinstance(k,ast.Constant) and k.value in ('result','status'):
                        for n in ast.walk(v):
                            if isinstance(n,ast.Constant) and isinstance(n.value,str) and re.fullmatch(r'[A-Z_]{4,}',n.value):
                                self.assertIn(n.value,allowed, f'{p.name}: {n.value}')
    def test_public_kit_has_no_obvious_secret_or_personal_path(self):
        """Public-package smoke check; the independent human review and release
        scanner handle actual private identities outside the distributed kit."""
        bad_patterns = (
            r"(?i)-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
            r"(?i)ghp_[A-Za-z0-9]{25,}",
            r"(?i)github_pat_[A-Za-z0-9_]{40,}",
            r"(?i)AKIA[0-9A-Z]{16}",
            r"(?i)/Users/(?!person/|owner/|example/)[A-Za-z][A-Za-z0-9_.-]{2,}/",
        )
        for f in R.rglob('*'):
            if f.name == 'test_v65_contract.py':
                continue  # regex patterns are quoted above for the test itself
            if f.suffix.lower() not in ('.md', '.json', '.yml', '.yaml', '.py'):
                continue
            data = f.read_text(errors='replace')
            for pattern in bad_patterns:
                self.assertIsNone(re.search(pattern, data), str(f))

    def test_source_roots_and_roles_are_preserved(self):
        s=read('MASTER_PLAYBOOK.md')
        for word in ('NEW_SOFT', 'EXISTING_SOFT', 'CONFIG_AS_CODE', 'T1','T2','T3',
                     'independent verifier', "Devil's Advocate",'Flutter',
                     'risk_tier.py','cost_probe.py', 'CONTINUOUS_SECURITY',
                     'ELEVATED_MODE', 'FIRST_HOUR'):
            self.assertIn(word.lower(),s.lower())

if __name__=='__main__':unittest.main()
