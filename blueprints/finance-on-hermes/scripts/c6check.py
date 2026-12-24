#!/usr/bin/env python3
"""C6 checker. usage: c6check.py <stand-in log> <toolsets response> "<tool names>"
Every chat request that reached the stand-in must offer exactly the five memory tools, and the toolsets
response must have the expected schema with no built-in toolset enabled. A missing request, a missing field
or an unreadable file is a failure, never an empty list. Exit 0 PASS, 1 FAIL, 2 could not check."""
import json, sys
from urllib.parse import urlsplit

log, toolsets, names = sys.argv[1:4]
want = sorted("mcp__finance_memory__" + t for t in names.split())
rc = 0


def result(check, ok, detail):
    global rc
    print("RESULT %s %s %s" % (check, "PASS" if ok else "FAIL", detail))
    rc = rc or (0 if ok else 1)


try:
    recs = [json.loads(l) for l in open(log) if l.strip()]
    chat = [r for r in recs if isinstance(r, dict) and urlsplit(str(r.get("path", ""))).path.endswith("/chat/completions")]
    if not chat:
        result("C6-tools", False, "no chat request reached the stand-in")
    else:
        bad = [r.get("tools") for r in chat if r.get("tools") != want]
        result("C6-tools", not bad, "%d chat requests; each offered exactly %s" % (len(chat), want) if not bad
               else "%d of %d chat requests offered something else, first: %s" % (len(bad), len(chat), bad[0]))
except (OSError, ValueError) as e:
    print("RESULT C6-tools FAIL stand-in log unreadable: %s" % e)
    rc = 2
try:
    d = json.load(open(toolsets))
    data = d.get("data") if isinstance(d, dict) else None
    if not isinstance(data, list) or not all(isinstance(s, dict) and isinstance(s.get("name"), str)
                                             and isinstance(s.get("enabled"), bool) for s in data):
        result("C6-builtin", False, "toolsets response lacks the expected data list of {name, enabled}")
    else:
        on = [s["name"] for s in data if s["enabled"]]
        result("C6-builtin", not on, "enabled built-in toolsets: %s" % (on or "none"))
except (OSError, ValueError) as e:
    print("RESULT C6-builtin FAIL toolsets response unreadable: %s" % e)
    rc = 2
sys.exit(rc)
