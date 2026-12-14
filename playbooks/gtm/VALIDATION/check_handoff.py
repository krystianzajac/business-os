#!/usr/bin/env python3
"""Checks one external work item before its next step: check_handoff.py STEP HANDOFF.json REGISTER.json DRAFT.txt

STEP is the step about to start: challenge, approver, publish or send_or_spend. ../OPERATIONS/REVIEW_AND_APPROVALS.md describes both
files. Exit 0: nothing found. 1: refused, one line for each reason. 2: an input is not usable, which is never a pass.
It only reads. It proves that the record is complete and consistent, not who wrote it or that a claim is true.
"""
import datetime
import hashlib
import json
import re
import sys

STEPS = ('challenge', 'approver', 'publish', 'send_or_spend')
GATES = ('wording', 'publish', 'send_or_spend')
HANDOFF = {'author': str, 'surface': str, 'artifact_sha256': str, 'register_revision': str, 'claims': list, 'renders': list,
           'reviews': list, 'request': dict, 'approvals': list}
ROWS = {'claims': {'id': str, 'sentence': str}, 'renders': {'form': str, 'artifact_sha256': str, 'seen_by': str},
        'reviews': {'kind': str, 'by': str, 'artifact_sha256': str, 'verdict': str, 'conditions': list},
        'approvals': {'gate': str, 'by': str, 'artifact_sha256': str}}
CONDITION = {'text': str, 'confirmed_by': str, 'confirmed_sha256': str}
ENTRY = {'id': str, 'status': str, 'wording': str, 'qualifier': str, 'expires': str, 'surfaces': list}

# One spelling for each actor, so that comparing two roles compares two actors: plain lower-case letters, digits and separators.
ACTOR = re.compile(r'[a-z0-9]+(?:[._:@/-][a-z0-9]+)*')


def shape(row, fields, where):
    if not isinstance(row, dict) or set(row) != set(fields) or any(type(row[k]) is not t for k, t in fields.items()):
        raise ValueError('%s needs exactly: %s' % (where, ', '.join(fields)))


def load(handoff, register):
    shape(handoff, HANDOFF, 'the hand-off')
    shape(handoff['request'], {'gates': list}, 'request')
    for field, fields in ROWS.items():
        for row in handoff[field]:
            shape(row, fields, field)
    for review in handoff['reviews']:
        for condition in review['conditions']:
            shape(condition, CONDITION, 'conditions')
    confirmed = [c['confirmed_by'] for r in handoff['reviews'] for c in r['conditions'] if c['confirmed_by']]
    for name in [handoff['author']] + [r['by'] for f in ('reviews', 'approvals') for r in handoff[f]] + [r['seen_by'] for r in handoff['renders']] + confirmed:
        if not ACTOR.fullmatch(name):
            raise ValueError('%r is not an actor ID such as person:a.b or agent:writer' % name)
    shape(register, {'revision': str, 'claims': list}, 'the register')
    for entry in register['claims']:
        shape(entry, ENTRY, 'a register entry')
        datetime.date.fromisoformat(entry['expires'])
    entries = {e['id']: e for e in register['claims']}
    if len(entries) != len(register['claims']):
        raise ValueError('a claim ID is used twice')
    return entries


def claims(h, register, entries, draft, today):
    if not h['register_revision'] or h['register_revision'] != register['revision']:
        yield 'the register revision in the hand-off is %r, the register is at %r' % (h['register_revision'], register['revision'])
    for used in h['claims']:
        entry, name = entries.get(used['id']), 'claim %s: ' % used['id']
        if entry is None:
            yield name + 'it is not in the register'
            continue
        if entry['status'] not in ('APPROVED', 'APPROVED_WITH_LIMITS'):
            yield name + 'its status is %s' % entry['status']
        if datetime.date.fromisoformat(entry['expires']) < today:
            yield name + 'it expired on %s' % entry['expires']
        if (entry['surfaces'] or entry['status'] == 'APPROVED_WITH_LIMITS') and h['surface'] not in entry['surfaces']:
            yield name + 'it is not approved for the surface %r' % h['surface']
        if entry['qualifier'] not in entry['wording']:
            yield name + 'the register entry is wrong: its qualifier is not in its wording'
        if not entry['wording'].strip() or used['sentence'] != entry['wording']:
            yield name + 'the sentence is not the approved wording; change the register first'
        elif not re.search(r'(?:^[ \t>*#-]*|[.!?][ \t]+)' + re.escape(used['sentence']) + r'(?=\s|\Z)', draft, re.M):
            yield name + 'it is not a whole sentence of the draft'


def checks_passed(reviews, sha):
    """The latest checks of that version decide; an earlier pass is history."""
    verdicts = [r['verdict'] for r in reviews if r['kind'] == 'checks' and r['artifact_sha256'] == sha]
    return bool(verdicts) and verdicts[-1] == 'PASS'


def challenged(h):
    sha = h['artifact_sha256']
    found = [(n, r) for n, r in enumerate(h['reviews']) if r['kind'] == 'challenge' and r['by'] != h['author']]
    if not found:
        yield 'no independent challenge: the author cannot challenge their own work'
        return
    n, last = found[-1]
    if not checks_passed(h['reviews'][:n], last['artifact_sha256']):
        yield 'the challenge ran before the checks passed on that version'
    if not checks_passed(h['reviews'], sha):
        yield 'the latest checks of this version are missing or did not pass'
    if last['verdict'] == 'PASS_WITH_CONDITIONS':
        if not last['conditions']:
            yield 'the challenge is PASS_WITH_CONDITIONS but lists no condition'
        for c in last['conditions']:
            if c['confirmed_by'] != last['by'] or c['confirmed_sha256'] != sha:
                yield 'condition not confirmed by its reviewer on this version: %s' % c['text']
    elif last['verdict'] != 'PASS':
        yield 'the latest challenge is %s' % last['verdict']
    elif last['artifact_sha256'] != sha:
        yield 'the challenge was of another version'
    if not any(r['seen_by'] == last['by'] and r['artifact_sha256'] == sha for r in h['renders']):
        yield 'the challenger did not open a render of this version'


def check(step, h, register, entries, draft, today):
    sha = h['artifact_sha256']
    if hashlib.sha256(draft).hexdigest() != sha:
        yield 'the draft is not the version in the hand-off'
    yield from claims(h, register, entries, draft.decode('utf-8'), today)
    if not any(r['form'].strip() and r['artifact_sha256'] == sha for r in h['renders']):
        yield 'no render of this version was opened: reading only the source is not a review'
    if step == 'challenge':
        return
    yield from challenged(h)
    if step == 'approver':
        gates = h['request']['gates']
        if len(gates) != 1 or gates[0] not in GATES:
            yield 'a request names exactly one gate: %s' % ', '.join(GATES)
        return
    reviewers = {r['by'] for r in h['reviews']} | {h['author']}
    if not any(a['gate'] == step and a['artifact_sha256'] == sha and a['by'] not in reviewers for a in h['approvals']):
        yield 'no approval for %s of this version by someone who neither wrote nor reviewed it' % step


def main():
    try:
        step, *paths = sys.argv[1:]
        if step not in STEPS or len(paths) != 3:
            raise ValueError('usage: check_handoff.py %s HANDOFF.json REGISTER.json DRAFT.txt' % '|'.join(STEPS))
        with open(paths[0], encoding='utf-8') as f, open(paths[1], encoding='utf-8') as g, open(paths[2], 'rb') as d:
            handoff, register, draft = json.load(f), json.load(g), d.read()
        entries = load(handoff, register)
        found = list(check(step, handoff, register, entries, draft, datetime.datetime.now(datetime.timezone.utc).date()))
    except (OSError, ValueError, TypeError) as e:
        print('check_handoff: not usable: %s' % e, file=sys.stderr)
        return 2
    print('\n'.join('REFUSED ' + f for f in found) or 'NOTHING FOUND for step: %s' % step)
    return 1 if found else 0


if __name__ == '__main__':
    sys.exit(main())
