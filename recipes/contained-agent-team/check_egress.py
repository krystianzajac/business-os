#!/usr/bin/env python3
"""Reads the egress probe results of a contained agent team: check_egress.py RECORD.json EXPECTED.json

RECIPE.md describes both files. It runs no probe and changes nothing. It reads raw exit codes and statuses, never the word
PASS: a probe that could not run is not a block. Exit 0: the boundary held in this run. 1: refused, one line for each
reason. 2: a file is not usable, which is never a pass.
"""
import datetime
import json
import sys

NUMBER, TEXT = int, str
PARTS = {
    'routes': {'ipv4': dict, 'ipv6': dict}, 'allowed_host': {'exit': NUMBER, 'connect_status': NUMBER},
    'blocked_host': {'exit': NUMBER, 'connect_status': NUMBER}, 'plain_http': {'exit': NUMBER, 'status': NUMBER, 'body': TEXT},
    'direct_route': {'exit': NUMBER, 'connect_status': NUMBER},
    'dns': {'internal_exit': NUMBER, 'external_exit': NUMBER, 'external_output': TEXT},
    'icmp': {'exit': NUMBER, 'sent': NUMBER, 'received': NUMBER, 'output': TEXT}, 'tools': {'curl': NUMBER, 'getent': NUMBER, 'ping': NUMBER}}
SAME = ('run_id', 'boot_id', 'boundary_sha256')
MINUTES = 15


def shape(value, fields, where):
    if not isinstance(value, dict) or set(value) != set(fields) or any(type(value[k]) is not t for k, t in fields.items()):
        raise ValueError('%s needs exactly: %s' % (where, ', '.join(fields)))


def networks(value):
    if not value or any(type(m) is not list or not m or any(type(x) is not str for x in m) for m in value.values()):
        raise ValueError('networks needs at least one network with its full list of members')
    return {name: sorted(members) for name, members in value.items()}


def load(record, expected):
    shape(record, {**{p: dict for p in PARTS}, **{s: str for s in SAME}, 'finished': str, 'networks': dict}, 'the record')
    for part, fields in PARTS.items():
        shape(record[part], fields, part)
    for family in record['routes'].values():
        shape(family, {'exit': int, 'output': str}, 'a route table')
    shape(expected, {**{s: str for s in SAME}, 'proxy_marker': str, 'networks': dict}, 'the expected file')
    if not all(expected[k].strip() for k in SAME + ('proxy_marker',)):
        raise ValueError('a value in the expected file is blank')
    networks(record['networks']), networks(expected['networks'])


def leads_out(line):
    """A route through a gateway, or one that covers a large part of all addresses."""
    words = line.split()
    if words[0] in ('unreachable', 'blackhole', 'prohibit'):
        return False
    prefix = words[0].rpartition('/')[2] if '/' in words[0] else ''
    return 'via' in words or words[0] == 'default' or (prefix.isdigit() and int(prefix) < 8)


def check(r, e, now):
    for field in SAME:
        if r[field] != e[field]:
            yield field, 'the record is from another run, start or version of the boundary'
    try:
        age = now - datetime.datetime.strptime(r['finished'], '%Y-%m-%dT%H:%M:%SZ')
        if not datetime.timedelta(minutes=-1) <= age <= datetime.timedelta(minutes=MINUTES):
            yield 'finished', 'the record must be from the last %d minutes' % MINUTES
    except ValueError:
        yield 'finished', 'it is not a UTC time such as 2030-01-31T09:00:00Z'
    if networks(r['networks']) != networks(e['networks']):
        yield 'networks', 'the networks of the agent, or their members, are not the expected ones'
    missing = [t for t, code in r['tools'].items() if code != 0]
    if missing:
        yield 'tools', 'missing, so its probe proves nothing: %s' % ', '.join(missing)
    v4, v6 = r['routes']['ipv4'], r['routes']['ipv6']
    lines = [l for l in (v4['output'] + '\n' + v6['output']).splitlines() if l.strip()]
    closed = v4['exit'] == v6['exit'] == 0 and bool(v4['output'].strip()) and not any(leads_out(l) for l in lines)
    if not closed:
        yield 'routes', 'a route table was not read, or it has a way out'
    if r['allowed_host']['exit'] != 0 or r['allowed_host']['connect_status'] != 200:
        yield 'allowed_host', 'the proxy did not open the allowed host, so the other probes have no control'
    if r['blocked_host']['exit'] == 0 or r['blocked_host']['connect_status'] != 403:
        yield 'blocked_host', 'the proxy itself did not answer 403 to CONNECT; a failed connection is not a block'
    if r['plain_http']['status'] != 403 or e['proxy_marker'] not in r['plain_http']['body']:
        yield 'plain_http', 'there is no refusal page from this proxy'
    if r['direct_route']['exit'] not in (7, 28) or r['direct_route']['connect_status'] != 0:
        yield 'direct_route', 'curl to an address without the proxy must fail to connect (exit 7) or time out (28)'
    if r['dns']['internal_exit'] != 0 or r['dns']['external_exit'] != 2 or r['dns']['external_output'].strip():
        yield 'dns', 'getent must find the proxy by name (exit 0) and not find an outside name (exit 2)'
    ping = r['icmp']
    unanswered = ping['exit'] == 1 and ping['sent'] > 0 and ping['received'] == 0
    unsent = ping['sent'] == 0 and ping['exit'] in (1, 2) and 'Network is unreachable' in ping['output'] and closed
    if not (unanswered or unsent):
        yield 'icmp', 'ping must be sent with no reply, or be unreachable with no way out in the route table'


def main():
    try:
        with open(sys.argv[1], encoding='utf-8') as f, open(sys.argv[2], encoding='utf-8') as g:
            record, expected = json.load(f), json.load(g)
        load(record, expected)
    except (IndexError, OSError, ValueError) as e:
        print('check_egress: not usable: %s' % e, file=sys.stderr)
        return 2
    found = list(check(record, expected, datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)))
    print('\n'.join('REFUSED %s: %s' % pair for pair in found) or 'BOUNDARY HELD for run %s' % record['run_id'])
    return 1 if found else 0


if __name__ == '__main__':
    sys.exit(main())
