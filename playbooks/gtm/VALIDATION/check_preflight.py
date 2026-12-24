#!/usr/bin/env python3
"""Checks one plan before its route starts: check_preflight.py KIND PLAN.json

KIND is claim, outbound_send, outbound_test, prospects, deal_watch, tracking, paid, paid_weekly, ad_brake, money_screen, published, replace_copy, public_action, comments or video; ../OPERATIONS/ROUTE_ADDITIONS.md lists the fields.
Exit 0: nothing found. 1: refused, one line for each reason. 2: an input is not usable, which is never a pass.
It only reads, it approves nothing, and every other check in this playbook still applies.
"""
import datetime
import json
import re
import sys
from fractions import Fraction

ABSOLUTE = re.compile(r'\b(every|everyone|always|never|all|any|only|none)\b', re.I)
LONGEST_SECONDS = 60
COSTS = ('goods or service', 'delivery', 'payment fees', 'returns')
CAPS = ('new prospects per day', 'messages in the batch', 'touches per prospect')
STOPS = ('bounce percent', 'spam report percent', 'complaints')
REPLIES = ('interested', 'not now', 'wrong person', 'complaint', 'data rights')
FIELDS = {
    'outbound_send': {'spf': bool, 'dkim': bool, 'dmarc': bool, 'sender_matches': bool, 'opt_out_works': bool, 'reply_reaches_person': bool, 'tested_on': str,
                      'last_change': str, 'limits_confirmed_by': str, 'limits': [{'control': str, 'limit': str, 'now': str}],
                      'replies': [{'type': str, 'person': str}], 'companies': [{'company': str, 'sender': str, 'sequence': str}]},
    'deal_watch': {'limits_confirmed_by': str, 'times_usual': int, 'contact_days': int, 'close_moves': int, 'contacts': int, 'deals_expected': int,
                   'deals': [{'deal': str, 'stage_days': str, 'usual_days': str, 'last_contact': str, 'next_step': str, 'moved': str, 'people': str, 'reported': list}]},
    'tracking': {'last_change': str, 'events_expected': int, 'events': [{'event': str, 'arrived': int, 'matched': int, 'reported': int, 'test_sent_on': str, 'test_found': bool, 'test_removed': bool}]},
    'paid_weekly': {'limits_confirmed_by': str, 'fewest_results': int, 'fewest_days': int, 'big_move_percent': int, 'campaigns_expected': int,
                    'campaigns': [{'campaign': str, 'over_ceiling': bool, 'tracking_proven': bool, 'page_works': bool, 'frozen': bool, 'results': int, 'days': int, 'moved_percent': int,
                                   'cause_known': bool, 'result': str, 'changes': int, 'raises_spend': bool}]},
    'claim': {'text': str, 'absolute_words_checked': [{'word': str, 'plans': list, 'settings': list, 'holds': bool}]},
    'outbound_test': {'explanations': [{'explains': str, 'stop_test': str, 'smallest_activity': int, 'counts': str, 'review': str}], 'commitment': str},
    'paid': {'spend': int, 'condition': str, 'condition_met': bool, 'freeze_limit_days': str},
    'ad_brake': {'finance_sales': int, 'costs': [{'cost': str, 'amount': int, 'source': str}], 'good_until': str, 'profit_floor_percent': str,
                 'freeze_limit_days': str, 'frozen_since': str, 'automatic_pause_approved_by': str,
                 'net_sales': int, 'ad_spend': int, 'previous_net_sales': int, 'previous_ad_spend': int},
    'money_screen': {'action': str, 'approval': str, 'created_paused': bool, 'read_back_matches': bool, 'create_approval': str},
    'published': {'address': str, 'published_at': str, 'checked_at': str, 'signed_out': bool, 'right_version_seen': bool, 'extras_left_on': list},
    'prospects': {'criteria': [{'prospect': str, 'criterion': str, 'met': bool, 'quote': str, 'source': str, 'read_on': str, 'saved_text': str, 'sentence': str}]},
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


def days(text):
    return int(text) if re.fullmatch(r'[1-9]\d{0,2}', text) else None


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


def person(name):
    return bool(name.strip()) and not re.search(r'\b(?:agent|assistant|AI|bot)\b', name, re.I)


def complete(rows, expected, what, key):
    if not rows or len(rows) != expected:
        yield 'the list holds %d %s and the system %d: an empty or short list proves nothing' % (len(rows), what, expected)
    ids = [r[key].strip().lower() for r in rows]
    if not all(ids):
        yield 'every row of %s needs its own identifier from the system' % what
    elif len(set(ids)) != len(ids):
        yield 'two rows of %s share an identifier: a repeated row leaves another unchecked' % what


def number(text):
    return Fraction(text) if re.fullmatch(r'\d{1,6}(\.\d{1,4})?', text) else None


def tested_since(test, change):
    """A test counts only if it came on or after the last change, and not in the future."""
    test, change = date(test), date(change)
    return None not in (test, change) and change <= test <= datetime.date.today()


def outbound_send(p):
    for field, what in (('spf', 'SPF'), ('dkim', 'DKIM'), ('dmarc', 'DMARC'), ('sender_matches', 'the visible sender'), ('opt_out_works', 'the opt-out'),
                        ('reply_reaches_person', 'a reply to a person')):
        if not p[field]:
            yield '%s did not pass in a real test message' % what
    if not tested_since(p['tested_on'], p['last_change']):
        yield 'test the sending domain again: there is no test since the last change'
    if not p['limits_confirmed_by'].strip():
        yield 'the owner has not confirmed the limits'
    supported = (*CAPS, 'days between touches', *STOPS)
    label = lambda text: ' '.join(text.lower().split())
    named_controls = [label(r['control']) for r in p['limits']]
    for control in sorted({c for c in named_controls if c not in supported}):
        yield '%r is not one of the supported controls' % control
    for control in sorted({c for c in named_controls if named_controls.count(c) > 1}):
        yield '%s is listed more than once: one row for each control' % control
    rows = {label(r['control']): (number(r['limit']), number(r['now'])) for r in p['limits'] if named_controls.count(label(r['control'])) == 1}
    for control in supported:
        limit, now = rows.get(control, (None, None))
        if control == 'spam report percent' and limit is not None and limit >= Fraction(3, 10):
            yield 'spam report percent: the limit must stay below 0.3'
        if limit is None or now is None:
            yield '%s: the limit or the present figure is missing' % control
        elif control in STOPS and now >= limit:
            yield '%s reached its limit: stop, and a person decides on the restart' % control
        elif control in CAPS and now > limit or control == 'days between touches' and now < limit:
            yield '%s is outside its limit' % control
    people = {r['type']: person(r['person']) for r in p['replies']}
    for kind in REPLIES:
        if not people.get(kind):
            yield 'nobody is named to answer this reply: %s' % kind
    seen = {}
    if not p['companies']:
        yield 'no company is listed, so there is nothing to send'
    for c in p['companies']:
        who = (c['sender'].strip().lower(), c['sequence'].strip().lower())
        if not all(who) or seen.setdefault(c['company'].strip().lower(), who) != who:
            yield '%s: one sender and one sequence at a time' % c['company']


def deal_watch(p):
    if not p['limits_confirmed_by'].strip():
        yield 'the owner has not confirmed the limits'
    today = datetime.date.today()
    yield from complete(p['deals'], p['deals_expected'], 'deals', 'deal')
    for d in p['deals']:
        days_in, usual, moved, people = (number(d[f]) for f in ('stage_days', 'usual_days', 'moved', 'people'))
        contact, step = date(d['last_contact']), date(d['next_step'])
        fired = {'unknown: ' + name for name, value in (('stage_days', days_in), ('usual_days', usual), ('last_contact', contact), ('moved', moved), ('people', people)) if value is None}
        fired |= {name for name, yes in (
            ('stage', None not in (days_in, usual) and days_in > usual * p['times_usual']),
            ('contact', contact is not None and (today - contact).days > p['contact_days']),
            ('next step', step is None or step < today),
            ('close date', moved is not None and moved >= p['close_moves']),
            ('one contact', people is not None and people < p['contacts'])) if yes}
        said = {str(s) for s in d['reported']}
        for name in sorted(fired - said):
            yield '%s: this fired and is not in the report: %s' % (d['deal'], name)
        for name in sorted(said - fired):
            yield '%s: this is in the report and did not fire: %s' % (d['deal'], name)


def tracking(p):
    yield from complete(p['events'], p['events_expected'], 'events', 'event')
    for e in p['events']:
        if e['reported'] != e['matched'] or e['matched'] > e['arrived']:
            yield '%s: report only what matches the business\'s own record' % e['event']
        if not e['test_found'] or not tested_since(e['test_sent_on'], p['last_change']):
            yield '%s: no marked test came through since the last change' % e['event']
        if not e['test_removed']:
            yield '%s: the test is still in the figures' % e['event']


def paid_weekly(p):
    if not p['limits_confirmed_by'].strip():
        yield 'the owner has not confirmed the limits'
    yield from complete(p['campaigns'], p['campaigns_expected'], 'campaigns', 'campaign')
    for c in p['campaigns']:
        if c['over_ceiling']:
            right = 'pause'
        elif not c['tracking_proven'] or not c['page_works']:
            right = 'fix'
        elif c['frozen'] or c['results'] < p['fewest_results'] or c['days'] < p['fewest_days']:
            right = 'hold'
        elif c['moved_percent'] > p['big_move_percent'] and not c['cause_known']:
            right = 'investigate'
        else:
            right = 'test'
        if c['result'] != right:
            yield '%s: the result is %s, not %s' % (c['campaign'], right, c['result'])
        if c['changes'] != (right == 'test') and right != 'fix':
            yield '%s: %s means %s' % (c['campaign'], right, 'one change' if right == 'test' else 'no change')
        if c['raises_spend']:
            yield '%s: this check never raises spending; only the advertising brake lets an increase be proposed' % c['campaign']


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
    if p['spend'] and days(p['freeze_limit_days']) is None:
        yield 'the owner has not set the freeze limit, so spend nothing'


def ad_brake(p):
    """With an input missing or out of date it freezes and shows no figure: a wrong number is worse than none."""
    frozen, names = [], [c['cost'] for c in p['costs']]
    for cost in dict.fromkeys([*COSTS, *names]):
        if names.count(cost) != 1 or not all(c['source'].strip() for c in p['costs'] if c['cost'] == cost):
            frozen.append('%s needs one amount with its source from Finance' % cost)
    good_until = date(p['good_until'])
    if good_until is None or good_until < datetime.date.today():
        frozen.append('the margin figures are out of date, or have no last day')
    if not re.fullmatch(r'\d{1,2}(\.\d+)?', p['profit_floor_percent']):
        frozen.append('the owner has not set the profit floor')
    limit = days(p['freeze_limit_days'])
    if limit is None:
        frozen.append('the owner has not set the freeze limit')
    if not p['finance_sales'] or not p['ad_spend']:
        frozen.append('there are no sales or no advertising spend to measure')
    if frozen:
        yield from ('freeze: ' + f for f in frozen)
        began = date(p['frozen_since'])
        if not p['frozen_since']:
            yield 'record today as the first day of the freeze'
        elif limit is None or began is None or began > datetime.date.today():
            yield 'the freeze limit cannot be checked: tell the owner, and keep every increase frozen. An advance approval to pause does not cover a missing or future start date'
        elif (datetime.date.today() - began).days >= limit:
            yield 'the freeze limit is reached: ' + (
                'pause the running advertising now, as the owner approved in advance, and tell the owner' if p['automatic_pause_approved_by'].strip()
                else 'tell the owner and propose to pause the running advertising')
        return
    left = 1 - Fraction(sum(c['amount'] for c in p['costs']), p['finance_sales']) - Fraction(p['profit_floor_percent']) / 100
    if left <= 0:
        yield 'the margin does not cover the profit floor, so no advertising can'
        return
    for what, sales, spend in (('the total', p['net_sales'], p['ad_spend']),
                               ('the last extra spend', p['net_sales'] - p['previous_net_sales'], p['ad_spend'] - p['previous_ad_spend'])):
        if spend > 0 and sales * left < spend:
            yield '%s brought %.2f in sales for each 1 spent, and %.2f is needed: no increase' % (what, sales / spend, 1 / left)


def money_screen(p):
    if p['action'] not in ('read', 'create', 'edit', 'activate'):
        yield 'the action is read, create, edit or activate'
    elif p['action'] != 'read' and not p['approval'].strip():
        yield 'no approval is recorded, so do not open this screen: some save on their own'
    if p['action'] in ('create', 'activate') and not p['created_paused']:
        yield 'a new campaign is created paused'
    if p['action'] == 'activate':
        if not p['read_back_matches']:
            yield 'read the paused campaign back against the approved settings first'
        if not p['create_approval'].strip() or p['create_approval'].strip() == p['approval'].strip():
            yield 'switching it on needs its own approval, not the one for creating it'


def moment(text):
    try:
        t = datetime.datetime.fromisoformat(text)
    except ValueError:
        return None
    return t if t.tzinfo else None


def published(p):
    put, seen = moment(p['published_at']), moment(p['checked_at'])
    if put is None or seen is None or not put < seen <= datetime.datetime.now(datetime.timezone.utc):
        yield 'check the public page later, as a separate step, and write down both times with their time zone'
    if not re.match(r'https://\S+$', p['address']) or not p['signed_out'] or not p['right_version_seen']:
        yield 'open the public address signed out and see the right version'
    for extra in p['extras_left_on']:
        yield 'an extra was left on, and it needs its own approval: %s' % extra


def prospects(p):
    flat = lambda text: ' '.join(text.split())
    inside = lambda part, whole: re.search(r'(?<!\w)' + re.escape(flat(part)) + r'(?!\w)', flat(whole)) is not None
    sentences = lambda text: {flat(s).rstrip('.!?').strip() for s in re.split(r'(?<=[.!?])\s+|\n\s*\n', text) if flat(s)}
    if not p['criteria']:
        yield 'no criterion is listed: an empty list proves nothing'
    for c in p['criteria']:
        read = date(c['read_on'])
        if c['met'] and len(flat(c['quote']).split()) < 2:
            yield '%s: %r is not met: quote at least two words' % (c['prospect'], c['criterion'])
        elif c['met'] and not (inside(c['quote'], c['saved_text']) and c['source'].strip() and read and read <= datetime.date.today()):
            yield '%s: %r is not met: no exact words from a named, dated source' % (c['prospect'], c['criterion'])
        elif c['met'] and not (flat(c['sentence']) and inside(c['quote'], c['sentence']) and flat(c['sentence']).rstrip('.!?').strip() in sentences(c['saved_text'])):
            yield '%s: %r is not met: give the whole sentence of the source that holds the quote, from its first word to its end, so a reviewer reads it in context' % (c['prospect'], c['criterion'])


def replace_copy(p):
    if not p['preview_approved_by'].strip() and not p['waived_in_writing_by'].strip():
        yield 'the owner has neither approved a preview nor waived it in writing'
    if not p['approved_copy'].strip():
        yield 'name the exact approved copy: the preview, or the text that the waiver covers'
    if not p['saved_copy'].strip():
        yield 'there is no saved copy to return to'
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


CHECKS = {'claim': claim, 'outbound_send': outbound_send, 'deal_watch': deal_watch, 'tracking': tracking, 'paid_weekly': paid_weekly, 'outbound_test': outbound_test, 'paid': paid, 'ad_brake': ad_brake, 'money_screen': money_screen,
          'published': published, 'prospects': prospects, 'replace_copy': replace_copy,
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
