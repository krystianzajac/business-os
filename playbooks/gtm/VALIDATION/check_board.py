#!/usr/bin/env python3
"""Checks a live team's board for things that quietly lapsed: check_board.py BOARD.json YYYY-MM-DD

The date is today in UTC. ../OPERATIONS/LIVE_TEAM.md describes the file. Exit 0: nothing found. 1: one line for each thing to act on.
2: an input is not usable, which is never a pass. It only reads, and it sees only what is on the board.
"""
import datetime
import json
import sys

LISTS = {
    'queue': {'task': str, 'owner': str, 'period': str},
    'waiting': {'ask': str, 'on': str, 'chase_by': str, 'chased': str, 'stop': bool, 'stopped': bool, 'acted': bool, 'answer': str},
    'duties': {'rule': str, 'mechanism': str, 'every_days': int, 'last_trace': str},
    'conflicts': {'question': str, 'interim': str, 'asked': str, 'settled': bool, 'answer': str},
    'live': {'asset': str, 'surface': str, 'version': str, 'link': str, 'owner': str, 'changed': str, 'recorded': str,
             'criticism': str, 'decision': str}}
MECHANISMS = ('routine', 'template field', 'reviewer gate')
DECISIONS = ('take down', 'leave while fixing')


def load(board):
    if not isinstance(board, dict) or set(board) != set(LISTS) | {'people'}:
        raise ValueError('the board needs exactly: people, %s' % ', '.join(LISTS))
    people = board['people']
    if type(people) is not list or not people or any(type(p) is not str or not p.strip() for p in people):
        raise ValueError('people needs at least one name')
    for name, fields in LISTS.items():
        for row in board[name] if type(board[name]) is list else [None]:
            if not isinstance(row, dict) or set(row) != set(fields) or any(type(row[k]) is not t for k, t in fields.items()):
                raise ValueError('each row of %s needs exactly: %s' % (name, ', '.join(fields)))
    if any(d['every_days'] < 1 for d in board['duties']):
        raise ValueError('every_days must be 1 or more')


def date(text):
    try:
        return datetime.datetime.strptime(text, '%Y-%m-%d').date()
    except ValueError:
        return None


def check(board, today):
    people = board['people']
    for q in board['queue']:
        if not q['task'].strip() or q['owner'] not in people or not q['period'].strip():
            yield 'queue: %r needs a task, a person as owner and a target period; until then it belongs on the ideas list' % q['task']
    for w in board['waiting']:
        name, due, chased = 'waiting: %r ' % w['ask'], date(w['chase_by']), date(w['chased'])
        chased = chased if chased and chased <= today else None
        if w['stop'] and not w['stopped']:
            yield name + 'is a stop, and a stop never waits: stop first, then report'
        if w['acted'] and not w['answer'].strip():
            yield name + 'was acted on without an answer: silence is never approval'
        if w['on'] not in people:
            yield name + 'waits for nobody who can answer: name a person'
        if due is None:
            yield name + 'has no chase-by date'
        elif due <= today and not w['answer'].strip() and chased is None:
            yield name + 'has had no answer and its chase is due: chase once, and put it at the top of the next update'
        if w['chased'].strip() and chased is None:
            yield name + 'has a chase that is not a past date, so it does not count: %s' % w['chased']
    for d in board['duties']:
        name, last = 'duty: %r ' % d['rule'], date(d['last_trace'])
        if d['mechanism'] not in MECHANISMS:
            yield name + 'needs a mechanism: %s' % ', '.join(MECHANISMS)
        if last is None:
            yield name + 'has left no trace'
        elif last > today:
            yield name + 'has a trace in the future'
        elif (today - last).days > d['every_days']:
            yield name + 'has left no trace since %s' % last
    for c in board['conflicts']:
        name = 'conflict: %r ' % c['question']
        if not c['interim'].strip():
            yield name + 'has no interim reading: follow the stricter one meanwhile'
        if date(c['asked']) is None or date(c['asked']) > today:
            yield name + 'was not asked: ask once'
        if c['settled'] and not c['answer'].strip():
            yield name + 'was settled without an answer'
    for a in board['live']:
        name = 'live: %r ' % a['asset']
        for field in ('asset', 'surface', 'version', 'link'):
            if not a[field].strip():
                yield name + '%s is blank' % field
        if a['owner'] not in people:
            yield name + 'has an owner who is not a person on the list'
        if date(a['changed']) is None or a['recorded'] != a['changed']:
            yield name + 'was not recorded the same day it changed'
        elif date(a['changed']) > today:
            yield name + 'has a change in the future'
        if a['criticism'].strip() and a['decision'] not in DECISIONS:
            yield name + 'was criticised: ask at once whether to take it down, or leave it while it is fixed'


def main():
    try:
        today = date(sys.argv[2])
        if today is None:
            raise ValueError('the date must be YYYY-MM-DD')
        with open(sys.argv[1], encoding='utf-8') as f:
            board = json.load(f)
        load(board)
    except (IndexError, OSError, ValueError) as e:
        print('check_board: not usable: %s' % e, file=sys.stderr)
        return 2
    found = list(check(board, today))
    print('\n'.join(found) or 'NOTHING FOUND')
    return 1 if found else 0


if __name__ == '__main__':
    sys.exit(main())
