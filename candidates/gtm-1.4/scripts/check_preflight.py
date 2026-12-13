#!/usr/bin/env python3
"""Checks one plan before its route starts: check_preflight.py KIND PLAN.json

KIND is claim, outbound_test, paid, replace_copy, public_action, comments or video; ../ROUTE_ADDITIONS.md lists the fields.
Exit 0: nothing found. 1: refused, one line for each reason. 2: an input is not usable, which is never a pass.
It only reads, it approves nothing, and every check in GTM 1.3 still applies.
"""
import datetime
import json
import re
import sys

ABSOLUTE = re.compile(r'\b(every|everyone|always|never|all|any|only|none)\b', re.I)
LONGEST_SECONDS = 60
FIELDS = {
    'claim': {'text': str, 'absolute_words_checked': [{'word': str, 'plans': list, 'settings': list, 'holds': bool}]},
    'outbound_test': {'explanations': [{'explains': str, 'stop_test': str, 'smallest_activity': int, 'counts': str, 'review': str}], 'commitment': str},
    'paid': {'spend': int, 'condition': str, 'condition_met': bool},
    'replace_copy': {'stage': str, 'preview_approved_by': str, 'waived_in_writing_by': str, 'approved_copy': str, 'saved_copy': str, 'live_matches_approved_copy': bool},
    'public_action': {'action': str, 'expected_account': str, 'account_on_screen': str, 'seconds_before': int},
    'comments': {'comments': [{'theme': str, 'at': str}]},
    'video': {'surfaces': [{'surface': str, 'made_by': str, 'tool_tested': str}], 'footage': [{'clip': str, 'licence': str, 'dated': str}],
              'unintended_text_scan': str, 'unexplained_changes': int}}


def shape(value, fields, where):
    if not isinstance(value, dict) or set(value) != set(fields):
        raise ValueError('%s needs exactly: %s' % (where, ', '.join(fields)))
    for name, kind in fields.items():
        if type(kind) is list:
            if type(value[name]) is not list:
                raise ValueError('%s must be a list' % name)
            for row in value[name]:
                shape(row, kind[0], 'each row of %s' % name)
        elif type(value[name]) is not kind or (kind is int and value[name] < 0):
            raise ValueError('%s is not usable' % name)


def date(text):
    try:
        return datetime.datetime.strptime(text, '%Y-%m-%d').date()
    except ValueError:
        return None


def named(names):
    return bool(names) and all(type(n) is str and n.strip() for n in names)


def claim(p):
    rows = {r['word'].strip().lower(): r for r in p['absolute_words_checked']}
    for word in sorted({w.lower() for w in ABSOLUTE.findall(p['text'])}):
        row = rows.get(word)
        if row is None:
            yield '%r was not checked against every plan and every setting' % word
        elif not named(row['plans']) or not named(row['settings']):
            yield '%r: name the plans and settings it was checked against' % word
        elif not row['holds']:
            yield '%r does not hold everywhere: limit the claim or rewrite it' % word


def outbound_test(p):
    for needed in ('not reached', 'not valued'):
        if not any(e['explains'] == needed for e in p['explanations']):
            yield 'silence has two explanations, and %r has no test' % needed
    for e in p['explanations']:
        if not e['stop_test'].strip():
            yield '%s: there is no stopping test' % e['explains']
        if not e['smallest_activity']:
            yield '%s: there is no smallest activity, so a quiet week could end it' % e['explains']
        if e['counts'] not in ('verified contacts', 'conversations', 'orders'):
            yield '%s: count verified contacts, conversations or orders, not %s' % (e['explains'], e['counts'])
        if date(e['review']) is None:
            yield '%s: there is no review date' % e['explains']
    if p['commitment'] not in ('order', 'deposit'):
        yield 'commitment means an order or a deposit, not %s' % p['commitment']


def paid(p):
    if p['spend'] and p['condition'].strip() and not p['condition_met']:
        yield 'the owner\'s condition is not met, so spend nothing: %s' % p['condition']


def replace_copy(p):
    if not p['preview_approved_by'].strip() and not p['waived_in_writing_by'].strip():
        yield 'the owner has neither approved a preview nor waived it in writing'
    if not p['approved_copy'].strip():
        yield 'name the exact approved copy: the preview, or the text that the waiver covers'
    if not p['saved_copy'].strip():
        yield 'there is no saved copy to return to'
    elif p['saved_copy'] == p['approved_copy']:
        yield 'the saved copy and the new copy are the same file, so there is nothing to return to'
    if p['stage'] not in ('publish', 'close'):
        yield 'the stage is publish or close'
    if p['stage'] == 'close' and not p['live_matches_approved_copy']:
        yield 'not closed: compare the live page with the approved copy'


def public_action(p):
    if not p['account_on_screen'].strip() or not p['expected_account'].strip():
        yield 'no account was read on screen, or none was expected'
    elif p['account_on_screen'] != p['expected_account']:
        yield 'the screen shows another account: stop'
    if p['seconds_before'] > LONGEST_SECONDS:
        yield 'the account was read %d seconds before the action: read it again' % p['seconds_before']


def comments(p):
    if not all(c['theme'].strip() for c in p['comments']):
        yield 'a comment has no theme'
    rows = sorted((c['theme'].strip().lower(), datetime.datetime.strptime(c['at'], '%Y-%m-%dT%H:%M')) for c in p['comments'])
    for (theme, first), (other, second) in zip(rows, rows[1:]):
        if theme == other and second - first < datetime.timedelta(hours=1):
            yield 'two comments on %r within the hour: hold the second' % theme


def video(p):
    if not all(s['surface'].strip() for s in p['surfaces']) or not all(f['clip'].strip() for f in p['footage']):
        yield 'a surface or a clip has no name'
    for s in p['surfaces']:
        if not s['made_by'].strip():
            yield '%s: nothing says how it is made' % s['surface']
        elif s['made_by'] == 'generated' and not s['tool_tested'].strip():
            yield '%s: generated text needs a dated test of this tool and version' % s['surface']
    for f in p['footage']:
        if not f['licence'].strip() or date(f['dated']) is None:
            yield '%s: there is no dated licence record' % f['clip']
    if not p['unintended_text_scan'].strip():
        yield 'there is no scan of the frames for unintended text'
    if p['unexplained_changes']:
        yield 'this version holds changes nobody asked for: %d' % p['unexplained_changes']


CHECKS = {'claim': claim, 'outbound_test': outbound_test, 'paid': paid, 'replace_copy': replace_copy,
          'public_action': public_action, 'comments': comments, 'video': video}


def main():
    try:
        kind, path = sys.argv[1:]
        if kind not in CHECKS:
            raise ValueError('KIND is one of: %s' % ', '.join(CHECKS))
        with open(path, encoding='utf-8') as f:
            plan = json.load(f)
        shape(plan, FIELDS[kind], 'the plan')
        found = list(CHECKS[kind](plan))
    except (OSError, ValueError) as e:
        print('check_preflight: not usable: %s' % e, file=sys.stderr)
        return 2
    print('\n'.join('REFUSED ' + f for f in found) or 'NOTHING FOUND for %s' % kind)
    return 1 if found else 0


if __name__ == '__main__':
    sys.exit(main())
