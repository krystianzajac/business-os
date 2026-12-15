"""Coding 8.0.0, review round 1: what the review asked for stays in the pages, and each check can fail.

Every check works on a function of the page text, and the last test of each group runs it on text with the thing removed,
so that a check which can never fail is noticed.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def read(name):
    return (ROOT / name).read_text(encoding='utf-8')


def section(text, heading):
    found = re.findall(r'(?ms)^#{2,3} %s\n(.*?)(?=^#{2,3} |\Z)' % re.escape(heading), text)
    return found[0] if found else ''


def protocol_gaps(text):
    body = section(text, 'Safe action protocol')
    need = ('A release', 'another action', 'urgent warning', 'board', '`protected_ci`', 'elevated', 'What stays held', 'lock on its SHA and branch',
            'spend reserved in step 3', 'no second attempt')
    return [w for w in need if w.lower() not in body.lower()]


def limits_gaps(text):
    body = section(text, 'What must be in place before live use')
    need = ('Before the first protected release', 'Only for 24/7 or unattended operation')
    gaps = [w for w in need if w not in body]
    dev = body.split('Before the first protected release')[0]
    if re.search(r'release credentials|external scheduler', dev):
        gaps.append('a release or watchdog condition stands in the part that every project needs')
    return gaps


CLASSES = ('danger to a person', 'suspected fraud or theft', 'statutory or legal deadline', 'security or cyber exposure', 'legal hold',
           'payroll cut-off', 'spend incident')


def fallback_gaps(text):
    body = section(text, 'People and routes')
    rows = [l for l in body.splitlines() if l.startswith('|') and 'Receives an urgent warning when' in l]
    return [c for c in CLASSES if not any(c in r.lower() and 'person concerned' in r for r in rows)]


def deposit_gaps(text):
    body = section(text, 'People and routes')
    need = ('.playbook/reviews/protected-findings/', 'the UX reviewer and the lead may not', 'saves nothing about the matter and gives only "Stopped."',
            'acceptance scenario A17', 'no agent identity')
    return [w for w in need if w not in body]


def duty_gaps(text):
    body = text.split('### If you are on 7.0.0')[1].split('### Going back to 7.0.0')[0]
    need = ('The carrier', 'passes on only the item\'s ID', 'holds the item', 'every working day', 'A matter about the independent person',
            'role_write_guard.py', 'protected-findings', 'safe action protocol', 'remove any `model:` line')
    return [w for w in need if w.lower() not in body.lower()]


class ReviewRound1(unittest.TestCase):
    def test_the_protocol_has_a_path_for_each_kind_of_action_and_names_what_stays_held(self):
        self.assertEqual(protocol_gaps(read('MASTER_PLAYBOOK.md')), [])

    def test_the_protocol_check_fails_on_the_old_text(self):
        old = '## Safe action protocol\n\n1. **Reserve what it uses.** The incremental cost is stated.\n\nWhile a result is unknown, retry later.\n'
        self.assertGreater(len(protocol_gaps(old)), 5)

    def test_live_use_conditions_are_scoped(self):
        self.assertEqual(limits_gaps(read('KNOWN_LIMITS.md')), [])

    def test_the_scoping_check_fails_when_a_release_condition_is_asked_of_every_project(self):
        bad = '## What must be in place before live use\n\n- Release credentials that agents cannot reach, and an external scheduler.\n'
        self.assertTrue(limits_gaps(bad))

    def test_every_mandatory_warning_has_a_fallback_that_is_never_the_person_concerned(self):
        self.assertEqual(fallback_gaps(read('AGENTS/README.md')), [])

    def test_the_fallback_check_fails_when_a_class_is_missing(self):
        text = '\n'.join(l for l in read('AGENTS/README.md').splitlines() if 'a legal hold' not in l.lower().split(':')[0] or 'Receives' not in l)
        self.assertEqual(fallback_gaps(text), ['legal hold'])

    def test_the_deposit_is_defined_tested_and_has_a_safe_outcome(self):
        self.assertEqual(deposit_gaps(read('AGENTS/README.md')), [])
        scenarios = read('VALIDATION.md')
        self.assertIn('The confidential deposit is tested before the first live draft', scenarios)
        self.assertIn('The confidential deposit is unavailable', scenarios)

    def test_the_deposit_check_fails_without_the_safe_outcome(self):
        text = read('AGENTS/README.md').replace('saves nothing about the matter and gives only "Stopped."', 'carries on')
        self.assertEqual(deposit_gaps(text), ['saves nothing about the matter and gives only "Stopped."'])

    def test_the_guard_page_and_the_role_files_name_the_folder(self):
        self.assertIn('.playbook/reviews/protected-findings/', read('CONTROL/REVIEWER_WRITE_FENCE.md'))
        for role in ('devils-advocate', 'independent-verifier', 'combined-reviewer'):
            with self.subTest(role=role):
                self.assertIn('protected-findings', read('AGENTS/%s.md' % role))
        self.assertNotIn('protected-findings', read('AGENTS/ux-reviewer.md'))

    def test_the_upgrade_section_lists_the_operational_duties(self):
        self.assertEqual(duty_gaps(read('CHANGELOG.md')), [])

    def test_role_files_have_no_model_key_and_one_model_line_in_the_body(self):
        for f in sorted((ROOT / 'AGENTS').glob('*.md')):
            if f.name == 'README.md':
                continue
            text = f.read_text(encoding='utf-8')
            head, body = text.split('\n---\n', 1)
            with self.subTest(f.name):
                self.assertNotRegex(head, r'(?m)^model\s*:')
                self.assertEqual(len(re.findall(r'(?m)^Model: the lead names the model when it starts this agent[.;]', body)), 1)

    def test_the_model_check_fails_on_a_model_key(self):
        head = '---\nname: x\nmodel: the lead names the model\ntools: Read\n---'
        self.assertTrue(re.search(r'(?m)^model\s*:', head))

    def test_the_duty_check_fails_when_the_carrier_is_left_out(self):
        text = read('CHANGELOG.md').replace('The carrier', 'Somebody').replace("passes on only the item's ID", 'forwards')
        self.assertTrue(duty_gaps(text))


if __name__ == '__main__':
    unittest.main()
