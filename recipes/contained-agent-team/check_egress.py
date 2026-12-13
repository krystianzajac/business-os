#!/usr/bin/env python3
"""Reads the egress probe results of a contained agent team: check_egress.py RECORD.json EXPECTED.json

RECIPE.md describes both files. It runs no probe and changes nothing. It reads raw exit codes and statuses, never the word
PASS: a probe that could not run is not a block. Exit 0: the boundary held in this run. 1: refused, one line for each
reason. 2: a file is not usable, which is never a pass.
"""
import datetime
import ipaddress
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
BLOCKING, KINDS = ('unreachable', 'blackhole', 'prohibit'), ('local', 'broadcast', 'anycast', 'multicast')
KEYS = {'dev', 'table', 'proto', 'scope', 'src', 'metric', 'pref'}
WIDEST = {4: 16, 6: 48}                                 # a listed subnet may not be wider than this


def shape(value, fields, where):
    if not isinstance(value, dict) or set(value) != set(fields) or any(type(value[k]) is not t for k, t in fields.items()):
        raise ValueError('%s needs exactly: %s' % (where, ', '.join(fields)))


def networks(value):
    if not value or any(type(m) is not list or not m or any(type(x) is not str for x in m) for m in value.values()):
        raise ValueError('networks needs at least one network with its full list of members')
    return {name: sorted(members) for name, members in value.items()}


def subnets(value):
    if type(value) is not list or not value or any(type(v) is not str or '/' not in v for v in value):
        raise ValueError('subnets needs at least one subnet with its prefix, such as 192.0.2.0/24')
    found = [ipaddress.ip_network(v) for v in value]
    if any(n.prefixlen < WIDEST[n.version] for n in found):
        raise ValueError('a subnet is too wide: at most /%d for IPv4 and /%d for IPv6' % (WIDEST[4], WIDEST[6]))
    return found


def load(record, expected):
    shape(record, {**{p: dict for p in PARTS}, **{s: str for s in SAME}, 'finished': str, 'networks': dict}, 'the record')
    for part, fields in PARTS.items():
        shape(record[part], fields, part)
    for family in record['routes'].values():
        shape(family, {'exit': int, 'output': str}, 'a route table')
    shape(expected, {**{s: str for s in SAME}, 'proxy_marker': str, 'networks': dict, 'subnets': list}, 'the expected file')
    if not all(expected[k].strip() for k in SAME + ('proxy_marker',)):
        raise ValueError('a value in the expected file is blank')
    networks(record['networks']), networks(expected['networks']), subnets(expected['subnets'])


def stays_inside(line, version, inside):
    """Is this one line of `ip route show table all` understood, and does it lead only to a listed subnet, the container
    itself or the local link? Anything else, an unknown word included, is no."""
    words = line.split()
    if words[0] in BLOCKING:
        return True
    kind = words.pop(0) if words[0] in KINDS else 'unicast'
    if words and words[-1] == 'linkdown':
        words.pop()
    keys = words[1::2]
    if len(words) % 2 == 0 or len(set(keys)) != len(keys) or not set(keys) <= KEYS or 'dev' not in keys:
        return False
    try:
        to = ipaddress.ip_network(words[0])
    except ValueError:
        return False                                    # "default" too
    if to.version != version:
        return False
    if kind == 'multicast':
        return to.is_multicast
    return to.is_loopback or (version == 6 and to.is_link_local) or any(to.version == n.version and to.subnet_of(n) for n in inside)


def closed_routes(table, version, inside):
    """Every table was read (the local one shows it), and every route stays inside. IPv6 may be off: then nothing is listed."""
    lines = [l for l in table['output'].splitlines() if l.strip()]
    if table['exit'] != 0 or not (any(' table local ' in l + ' ' for l in lines) or version == 6 and not lines):
        return False
    return all(stays_inside(l, version, inside) for l in lines)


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
    inside = subnets(e['subnets'])
    closed = closed_routes(r['routes']['ipv4'], 4, inside) and closed_routes(r['routes']['ipv6'], 6, inside)
    if not closed:
        yield 'routes', 'not every table was read, or a route is unknown or leads outside the listed subnets'
    if r['allowed_host']['exit'] != 0 or r['allowed_host']['connect_status'] != 200:
        yield 'allowed_host', 'the proxy did not open the allowed host, so the other probes have no control'
    if r['blocked_host']['exit'] != 56 or r['blocked_host']['connect_status'] != 403:
        yield 'blocked_host', 'the proxy itself did not answer 403 to CONNECT; a failed connection is not a block'
    if r['plain_http']['exit'] != 0 or r['plain_http']['status'] != 403 or e['proxy_marker'] not in r['plain_http']['body']:
        yield 'plain_http', 'there is no complete refusal page from this proxy'
    if r['direct_route']['exit'] not in (7, 28) or r['direct_route']['connect_status'] != 0:
        yield 'direct_route', 'curl to an address without the proxy must fail to connect (exit 7) or time out (28)'
    if r['dns']['internal_exit'] != 0 or r['dns']['external_exit'] != 2 or r['dns']['external_output'].strip():
        yield 'dns', 'getent must find the proxy by name (exit 0) and not find an outside name (exit 2)'
    ping = r['icmp']
    unanswered = ping['exit'] == 1 and ping['sent'] > 0 and ping['received'] == 0
    unsent = ping['sent'] == 0 and ping['exit'] in (1, 2) and 'Network is unreachable' in ping['output'] and closed
    if not (unanswered or unsent) or 'bytes from' in ping['output']:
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
