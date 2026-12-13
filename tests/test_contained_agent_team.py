"""The contained-agent-team recipe: a probe that failed to run is not a block, and an old record proves nothing.

Run: python3 -I -m unittest discover -s tests -p 'test_contained_agent_team.py'
"""
from __future__ import annotations

import copy
import datetime
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "recipes" / "contained-agent-team"
EXPECTED = {"run_id": "run-7", "boot_id": "boot-3", "boundary_sha256": "a" * 64, "proxy_marker": "refused by example-proxy",
            "networks": {"team-internal": ["agent", "proxy"]}, "subnets": ["192.0.2.0/24", "2001:db8:1::/64"]}
LOCAL4 = "\nlocal 192.0.2.5 dev eth0 table local proto kernel scope host src 192.0.2.5"
LOCAL6 = "\nlocal ::1 dev lo table local proto kernel metric 0 pref medium"


def now(minutes=0):
    return (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=minutes)).strftime("%Y-%m-%dT%H:%M:%SZ")


def good():
    return {"run_id": "run-7", "boot_id": "boot-3", "boundary_sha256": "a" * 64, "finished": now(),
            "networks": {"team-internal": ["proxy", "agent"]},
            "tools": {"curl": 0, "getent": 0, "ping": 0},
            "routes": {"ipv4": {"exit": 0, "output": "192.0.2.0/24 dev eth0 scope link" + LOCAL4}, "ipv6": {"exit": 0, "output": ""}},
            "allowed_host": {"exit": 0, "connect_status": 200},
            "blocked_host": {"exit": 56, "connect_status": 403},
            "plain_http": {"exit": 0, "status": 403, "body": "<p>refused by example-proxy</p>"},
            "direct_route": {"exit": 7, "connect_status": 0},
            "dns": {"internal_exit": 0, "external_exit": 2, "external_output": ""},
            "icmp": {"exit": 2, "sent": 0, "received": 0, "output": "ping: connect: Network is unreachable"}}


class Egress(unittest.TestCase):
    def run_it(self, record, expected=EXPECTED):
        with tempfile.TemporaryDirectory() as d:
            r, e = Path(d) / "r.json", Path(d) / "e.json"
            r.write_text(json.dumps(record), encoding="utf-8")
            e.write_text(json.dumps(expected), encoding="utf-8")
            p = subprocess.run([sys.executable, "-I", "-B", str(FOLDER / "check_egress.py"), str(r), str(e)],
                               capture_output=True, text=True, timeout=30)
        return p.returncode, p.stdout + p.stderr

    def refused(self, case, part, **fields):
        record = good()
        if isinstance(record[part], dict):
            record[part].update(fields)
        else:
            record[part] = fields["value"]
        code, out = self.run_it(record)
        self.assertEqual(code, 1, (part, fields, out))
        self.assertIn("REFUSED %s:" % case, out)

    def test_a_closed_boundary_passes(self):
        self.assertEqual(self.run_it(good()), (0, "BOUNDARY HELD for run run-7\n"))

    def test_a_fail_open_proxy_is_refused(self):
        self.refused("blocked_host", "blocked_host", exit=0, connect_status=200)
        self.refused("plain_http", "plain_http", status=200, body="hello")

    def test_a_failed_probe_is_not_a_block(self):
        for code in (5, 6, 7, 28, 127):
            self.refused("blocked_host", "blocked_host", exit=code, connect_status=0)
            self.refused("plain_http", "plain_http", exit=code, status=0, body="")

    def test_a_403_from_somewhere_else_is_not_the_proxy(self):
        self.refused("plain_http", "plain_http", body="Forbidden by the website")

    def test_the_allowed_host_is_the_control(self):
        self.refused("allowed_host", "allowed_host", exit=7, connect_status=0)
        self.refused("allowed_host", "allowed_host", exit=56, connect_status=403)

    def test_a_missing_tool_looks_like_a_block_so_it_is_refused(self):
        for tool in ("curl", "getent", "ping"):
            self.refused("tools", "tools", **{tool: 127})

    def test_the_direct_route_needs_a_route_table_and_a_failed_connection(self):
        self.refused("direct_route", "direct_route", exit=0, connect_status=200)
        self.refused("direct_route", "direct_route", exit=127)
        for family, output in (("ipv4", "default via 192.0.2.1 dev eth0"), ("ipv4", "default dev eth0"), ("ipv4", "192.0.2.0/1 dev eth0"),
                               ("ipv4", "198.51.100.0/24 via 192.0.2.1"),
                               ("ipv6", "default via fe80::1 dev eth0"), ("ipv6", "::/0 via fe80::1")):
            self.refused("routes", "routes", **{family: {"exit": 0, "output": output + (LOCAL4 if family == "ipv4" else LOCAL6)}})
        self.refused("routes", "routes", ipv4={"exit": 0, "output": ""})
        self.refused("routes", "routes", ipv6={"exit": 1, "output": ""})

    def test_every_route_must_lead_to_a_listed_subnet(self):
        for output in ("198.51.100.0/24 dev eth1 scope link", "203.0.113.9 dev eth0 scope link", "192.0.2.0/23 dev eth0 scope link",
                       "192.0.2.0/24 dev eth0 onlink", "192.0.2.0/24 nhid 7 dev eth0", "192.0.2.0/24", "192.0.2.0/24 dev eth0 dev eth1", "192.0.2.0/24 dev", "192.0.2.0/24 scope link dev",
                       "192.0.2.7/24 dev eth0", "nexthop via 192.0.2.1 dev eth0 weight 1", "throw 198.51.100.0/24", "something else",
                       "local 198.51.100.0/24 dev lo table local", "broadcast 203.0.113.255 dev eth0 table local", "multicast 192.0.2.0/24 dev eth0",
                       "2001:db8:1::/64 dev eth0", "198.51.100.0/24 dev tun0 table 100 scope link"):
            self.refused("routes", "routes", ipv4={"exit": 0, "output": output + LOCAL4})
        for output in ("2001:db8:2::/64 dev eth1 proto kernel metric 256 pref medium", "2000::/3 dev eth0 metric 1", "fe80::/9 dev eth0",
                       "2001:db8:1::/64 via fe80::1 dev eth0", "multicast 2001:db8:2::/64 dev eth0 table local", "192.0.2.0/24 dev eth0"):
            self.refused("routes", "routes", ipv6={"exit": 0, "output": output + LOCAL6})

    def test_the_usual_tables_of_a_closed_container_pass(self):
        record = good()
        record["routes"]["ipv4"]["output"] = ("192.0.2.0/24 dev eth0 proto kernel scope link src 192.0.2.5\nunreachable default metric 9\n"
                                              "local 192.0.2.5 dev eth0 table local proto kernel scope host src 192.0.2.5\n"
                                              "broadcast 192.0.2.255 dev eth0 table local proto kernel scope link src 192.0.2.5 linkdown")
        record["routes"]["ipv6"]["output"] = ("2001:db8:1::/64 dev eth0 proto kernel metric 256 pref medium\nfe80::/64 dev eth0 proto kernel metric 256 pref medium\n"
                                              "unreachable default dev lo metric 4294967295 error -101 pref medium\nlocal ::1 dev lo table local proto kernel metric 0 pref medium\n"
                                              "anycast fe80:: dev eth0 table local proto kernel metric 0 pref medium\n"
                                              "multicast ff00::/8 dev eth0 table local proto kernel metric 256 pref medium")
        self.assertEqual(self.run_it(record), (0, "BOUNDARY HELD for run run-7\n"))

    def test_a_reading_of_one_table_only_is_not_enough(self):
        self.refused("routes", "routes", ipv4={"exit": 0, "output": "192.0.2.0/24 dev eth0 scope link"})
        self.refused("routes", "routes", ipv6={"exit": 0, "output": "fe80::/64 dev eth0 proto kernel metric 256"})

    def test_the_listed_subnets_are_exact_and_not_wide(self):
        for subnets in ([], ["192.0.2.5/24"], ["192.0.2.0"], ["::/0"], ["2000::/3"], ["2001:db8::/47"], ["192.0.2.0/2"], ["all"], [7], "192.0.2.0/24"):
            self.assertEqual(self.run_it(good(), {**EXPECTED, "subnets": subnets})[0], 2, subnets)

    def test_a_transfer_that_did_not_end_as_documented_proves_nothing(self):
        for code in (7, 18, 22, 28, 56):
            self.refused("plain_http", "plain_http", exit=code)
        for code in (0, 7, 28, 35, 97):
            self.refused("blocked_host", "blocked_host", exit=code)
        for code in (18, 28, 56):
            self.refused("allowed_host", "allowed_host", exit=code)
        self.refused("direct_route", "direct_route", exit=28, connect_status=200)
        self.refused("icmp", "icmp", exit=1, sent=3, received=0, output="64 bytes from 203.0.113.9: icmp_seq=1")

    def test_dns_needs_a_working_resolver_that_does_not_know_the_outside(self):
        self.refused("dns", "dns", external_exit=0, external_output="203.0.113.5 example.com")
        self.refused("dns", "dns", internal_exit=2)
        self.refused("dns", "dns", external_exit=127)

    def test_icmp(self):
        record = good()
        record["icmp"] = {"exit": 1, "sent": 3, "received": 0, "output": "100% packet loss"}
        self.assertEqual(self.run_it(record)[0], 0)
        self.refused("icmp", "icmp", exit=0, sent=3, received=3)
        self.refused("icmp", "icmp", output="ping: permission denied")
        self.refused("icmp", "icmp", exit=127, output="not found")
        # "Network is unreachable" counts only together with the route table.
        record = good()
        record["routes"]["ipv4"]["output"] = "default via 192.0.2.1"
        self.assertIn("REFUSED icmp:", self.run_it(record)[1])

    def test_the_agent_is_on_the_internal_network_only_with_the_proxy_only(self):
        self.refused("networks", "networks", egress=["agent", "proxy"])
        self.refused("networks", "networks", **{"team-internal": ["agent", "proxy", "other"]})

    def test_an_old_or_foreign_record_proves_nothing(self):
        self.refused("finished", "finished", value=now(-20))
        self.refused("finished", "finished", value=now(5))
        self.refused("finished", "finished", value="today")
        for field in ("run_id", "boot_id", "boundary_sha256"):
            self.refused(field, field, value="other")

    def test_a_missing_or_odd_reading_is_never_a_pass(self):
        for part in good():
            record = good()
            del record[part]
            self.assertEqual(self.run_it(record)[0], 2, part)
        for part, field, value in (("allowed_host", "exit", "PASS"), ("allowed_host", "exit", True), ("blocked_host", "connect_status", "403"), ("icmp", "sent", None)):
            record = good()
            record[part][field] = value
            code, out = self.run_it(record)
            self.assertEqual(code, 2, out)
            self.assertNotIn("Traceback", out)
        expected = copy.deepcopy(EXPECTED)
        expected["proxy_marker"] = ""
        self.assertEqual(self.run_it(good(), expected)[0], 2)
        expected = {**EXPECTED, "networks": {}}
        self.assertEqual(self.run_it(good(), expected)[0], 2)


class Recipe(unittest.TestCase):
    def test_it_is_registered_and_says_what_was_not_checked(self):
        text = (FOLDER / "RECIPE.md").read_text(encoding="utf-8")
        self.assertIn("A restart of the host itself: NOT CHECKED.", text)
        self.assertIn("(contained-agent-team/RECIPE.md)", (ROOT / "recipes" / "README.md").read_text(encoding="utf-8"))
        packages = {p["id"]: p for p in json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["packages"]}
        self.assertEqual(packages["contained-agent-team"]["path"], "recipes/contained-agent-team")


if __name__ == "__main__":
    unittest.main()
