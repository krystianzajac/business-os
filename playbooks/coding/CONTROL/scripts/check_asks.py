#!/usr/bin/env python3
"""Checks the owner's waiting queue before it is shown: check_asks.py ASKS.json

A list of {"ask", "since": "YYYY-MM-DD", "recommend", "if_no_answer", "gated": true or false}. "gated" says whether the
recommended answer leads to an action that still needs an approval; then "recommend" must say so, for example
"yes (then one approval)". Exit 0: every ask is complete; asks older than a week are printed as information, oldest
first, and page nobody. 1: an ask is refused. 2: the file is not usable.
"""
import datetime
import json
import sys

LONGEST = {'ask': 300, 'recommend': 120, 'if_no_answer': 200}


def check(asks, today):
    refused, old = [], []
    for n, a in enumerate(asks, 1):
        wrong = []
        if not isinstance(a, dict) or set(a) != set(LONGEST) | {'since', 'gated'}:
            refused.append('ask %d: it needs exactly ask, since, recommend, if_no_answer and gated' % n)
            continue
        for field, longest in LONGEST.items():
            if not isinstance(a[field], str) or not a[field].strip() or len(a[field]) > longest or len(a[field].splitlines()) > 1:
                wrong.append('%s must be one line of 1 to %d characters' % (field, longest))
        try:
            since = datetime.datetime.strptime(a['since'], '%Y-%m-%d').date()
            if since > today:
                wrong.append('since is in the future')
        except (TypeError, ValueError):
            wrong.append('since must be a date, YYYY-MM-DD')
        if type(a['gated']) is not bool:
            wrong.append('gated must be true or false')
        elif a['gated'] and 'then one approval' not in str(a['recommend']):
            wrong.append('the answer leads to a gated action: recommend must say "(then one approval)"')
        refused += ['ask %d: %s' % (n, w) for w in wrong]
        if not wrong and (today - since).days > 7:
            old.append(((today - since).days, a['ask']))
    return refused, ['waiting %d days: %s' % pair for pair in sorted(old, key=lambda p: -p[0])]


def main():
    try:
        with open(sys.argv[1], encoding='utf-8') as f:
            asks = json.load(f)
        if not isinstance(asks, list):
            raise ValueError('a list is needed')
    except (IndexError, OSError, ValueError) as e:
        print('check_asks: not usable: %s' % e, file=sys.stderr)
        return 2
    refused, old = check(asks, datetime.datetime.now(datetime.timezone.utc).date())
    print('\n'.join(refused + old), end='\n' if refused or old else '')
    return 1 if refused else 0


if __name__ == '__main__':
    sys.exit(main())
