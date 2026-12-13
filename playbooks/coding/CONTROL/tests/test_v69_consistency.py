"""Consistency checks: version in every entry point, and release-note states."""
from pathlib import Path
import re
import unittest
ROOT=Path(__file__).resolve().parents[2]
class ConsistencyRegressionTests(unittest.TestCase):
    def test_current_version_in_all_entrypoints(self):
        for file, pattern in [('START_HERE.md',r'^# Claude Code playbook v(\d+\.\d+\.\d+)'),('PLAYBOOK.md',r'^# Claude Code playbook v(\d+\.\d+\.\d+)'),('CORE_RULES.md',r'^# Core autonomous development rules \(v(\d+\.\d+\.\d+)\)')]:
            s=(ROOT/file).read_text(); m=re.search(pattern,s,re.M); self.assertIsNotNone(m,file); self.assertEqual(m.group(1),'6.12.0')
        self.assertIn('Adopt this playbook v6.12.0',(ROOT/'START_HERE.md').read_text())
    def test_history_headings_are_top_level_and_first(self):
        for file, heading in [('CHANGELOG.md','# Release history - shareable edition'),('VALIDATION.md','# Validation and adversarial review')]:
            s=(ROOT/file).read_text(); self.assertEqual(s.splitlines()[0],heading); self.assertEqual(s.count(heading),1)
            self.assertLess(s.index(heading),s.index('## v6.12.0'))
    def test_release_notes_use_existing_machine_states(self):
        s=(ROOT/'TEMPLATES/PRODUCT_RELEASE_NOTES.md').read_text()
        line=next(x for x in s.splitlines() if 'Task state (existing vocabulary)' in x)
        actual={x.strip().strip('*').strip() for x in line.split(':',1)[1].split('|')}
        expected={'READY','RUNNING','FAILED','LIMIT_REACHED','PAUSED','BLOCKED','VERIFIED','RELEASE_NOT_ENFORCED'}
        self.assertEqual(actual,expected)
        self.assertIn('Deployment outcome (descriptive, not a machine status)',s)
        self.assertNotRegex(line,r'SHIPPED|ROLLED_BACK|PARTIAL|DRAFT')
    def test_rollback_is_outcome_not_status(self):
        s=(ROOT/'OPERATIONS/RELEASE_NOTES.md').read_text()
        self.assertIn('separate factual deployment outcome',s)
        self.assertNotIn('`SHIPPED`',s)
        self.assertNotIn('`ROLLED_BACK`',s)
