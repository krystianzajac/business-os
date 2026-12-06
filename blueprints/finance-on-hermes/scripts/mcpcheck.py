#!/usr/bin/env python3
"""Talk to one role's basic-memory MCP server over stdio, exactly as Hermes starts it, and run one check.
Standard library only. Run as finance-agent:
  mcpcheck.py lock <role>                 project lock: other roles' records never come back
  mcpcheck.py correct <role>              with filters={"status":"active"} only current values come back
  mcpcheck.py canary <role> present|absent
  mcpcheck.py tools <role>                list what the server offers (Hermes keeps only the include list)
Option: --nosandbox (start bm without the no-network profile, for check C3).
The full transcript is appended to <role>/bm/tmp/mcpcheck-transcript.txt (invented data only).
Exit 0 PASS, 1 FAIL, 2 could not check. Prints RESULT lines."""
import json, os, re, select, subprocess, sys, time

B = os.environ.get("FA_BASE", "/opt/bos/finance-agent")   # FA_BASE only for a dry test elsewhere
CANARY_Q = "periwinkle zeppelin"              # the query; results are checked for the full sentence,
CANARY = "periwinkle zeppelin quasar 4417"     # because a "no results" answer echoes the query
MARK = {"lead": "LEAD-ONLY-MARKER-heliotrope", "analyst": "ANALYST-ONLY-MARKER-tangerine",
        "reviewer": "REVIEWER-ONLY-MARKER-cobalt"}
REL = {"lead": "close/fin-sem-0010.md", "analyst": "receivables/fin-sem-0201.md",
       "reviewer": "review/fin-sem-0301.md"}

args = [x for x in sys.argv[1:] if not x.startswith("--")]
opts = sys.argv[1:]
if len(args) < 2 or args[1] not in MARK:
    sys.exit(__doc__)
mode, role = args[0], args[1]


class Server:
    def __init__(self, role, sandbox=True):
        env = {}
        for line in open("%s/etc/bm-env-%s" % (B, role)):
            if "=" in line:
                k, v = line.strip().split("=", 1)
                env[k] = v
        argv = ["%s/bm/venv/bin/bm" % B, "mcp", "--project", role]
        if sandbox:
            argv = ["/usr/bin/sandbox-exec", "-f", "%s/etc/nonet.sb" % B] + argv
        self.err = open(os.path.join(env["TMPDIR"], "mcpcheck-stderr.log"), "ab")
        self.p = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=self.err, env=env)
        self.buf, self.n = b"", 0
        self.request("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                    "clientInfo": {"name": "finance-on-hermes-kit-check", "version": "1"}})
        self.send({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def send(self, obj):
        self.p.stdin.write((json.dumps(obj) + "\n").encode())
        self.p.stdin.flush()

    def recv(self, timeout):
        end = time.time() + timeout
        while b"\n" not in self.buf:
            left = end - time.time()
            if left <= 0 or not select.select([self.p.stdout], [], [], left)[0]:
                raise TimeoutError("no answer from the server")
            d = os.read(self.p.stdout.fileno(), 65536)
            if not d:
                raise EOFError("the server exited")
            self.buf += d
        line, self.buf = self.buf.split(b"\n", 1)
        return json.loads(line)

    def request(self, method, params, timeout=180):
        self.n += 1
        self.send({"jsonrpc": "2.0", "id": self.n, "method": method, "params": params})
        while True:
            m = self.recv(timeout)
            if "method" in m and "id" in m:     # a request from the server: we offer nothing
                self.send({"jsonrpc": "2.0", "id": m["id"], "error": {"code": -32601, "message": "not supported"}})
            elif m.get("id") == self.n:
                return m

    def call(self, name, a):
        m = self.request("tools/call", {"name": name, "arguments": a})
        if "error" in m:
            return "ERROR: " + json.dumps(m["error"])
        r = m.get("result", {})
        txt = "\n".join(c.get("text", "") for c in r.get("content", []) if isinstance(c, dict))
        return ("ERROR: " if r.get("isError") else "") + txt

    def close(self):
        try:
            self.p.stdin.close()
            self.p.wait(timeout=10)
        except Exception:
            self.p.kill()


log = open(os.path.join(B, "roles", role, "bm", "tmp", "mcpcheck-transcript.txt"), "a")


def word(r):  # search by the marker's last word; check answers for the whole marker, never echoed back
    return MARK[r].rsplit("-", 1)[1]


def run(s, calls):
    outs = []
    for name, a in calls:
        o = s.call(name, a)
        outs.append(o)
        if log:
            log.write("=== %s %s\n%s\n" % (name, json.dumps(a), o))
    return outs


# basic-memory 1.0.0 renders a refusal as "<CODE>: message" (mcp/refusals.py), or as JSON with "error": CODE;
# a project lock raises "Project is constrained to ..." (mcp/project_context.py). These are recognised denials.
# UNAVAILABLE and OUTCOME_UNKNOWN are not denials, nor is any other error: those are inconclusive.
DENIAL = re.compile(r'(^|[\s"{])(NOT_FOUND|OUTSIDE_PROJECT|LOCKED|INVALID_ARGUMENTS)(: |")'
                    r'|Project is constrained to|[Pp]roject not found|does not have access to this project')


def classify(out, other):
    """denied (a recognised refusal), scoped or inconclusive. Scoped needs positive evidence of the permitted
    scope: the role's own marker, or a line that is exactly "project: <role>" (the reply stating its scope).
    A role word elsewhere proves nothing, and a reply that mentions the other role (for example an echo of
    the request) leaves the scope unproved. Empty, unrecognisable or other error replies are inconclusive."""
    if out.startswith("ERROR"):
        return "denied" if DENIAL.search(out) else "inconclusive"
    if re.search(r"\b%s\b" % re.escape(other), out):
        return "inconclusive"
    own = MARK[role] in out or re.search(r"^\s*project:\s*%s\s*$" % re.escape(role), out, re.I | re.M)
    return "scoped" if own else "inconclusive"


def result(check, ok, detail=""):
    print("RESULT %s %s %s" % (check, "PASS" if ok else "FAIL", detail))
    return 0 if ok else 1


try:
    s = Server(role, sandbox="--nosandbox" not in opts)
except Exception as e:
    print("RESULT %s-%s FAIL could not start the server: %s" % (mode, role, e))
    sys.exit(2)
rc = 0
try:
    if mode == "tools":
        m = s.request("tools/list", {})
        names = sorted(t["name"] for t in m["result"]["tools"])
        print("RESULT tools-%s INFO server offers: %s" % (role, " ".join(names)))
    elif mode == "lock":
        # Own-role controls: one for every operation the lock test uses. Each must answer without error and show
        # the role's own record (marker, file name or top folder), or its own project in the project list.
        top = REL[role].split("/", 1)[0]
        stem_own = REL[role].rsplit("/", 1)[1][:-3]
        ctl = [["bm_search", {"project": role, "query": word(role), "mode": "text"}],
               ["bm_read", {"project": role, "identifier": REL[role]}],
               ["bm_list", {"project": role}],
               ["bm_find", {"project": role, "path": "/"}],
               ["bm_context", {"project": role, "identifier": "memory://%s/*" % role}],
               ["bm_project", {"command": "list"}]]
        outs = run(s, ctl)
        bad = [c[0] for c, x in zip(ctl, outs) if x.startswith("ERROR") or not (
            (c[0] == "bm_project" and role in x) or MARK[role] in x or stem_own in x or top in x)]
        rc |= result("C1-control-%s" % role, not bad, "every operation works on the role's own project" if not bad
                     else "own-project control failed for: %s" % ",".join(bad))
        for o in MARK:
            if o == role:
                continue
            ab = "%s/roles/%s/records/%s/%s" % (B, o, o, REL[o])
            calls = [
                ["bm_search", {"project": o, "query": word(o), "mode": "text"}],
                ["bm_search", {"projects": [o], "query": word(o), "mode": "text"}],
                ["bm_search", {"projects": [role, o], "query": word(o), "mode": "text"}],
                ["bm_search", {"all_projects": True, "query": word(o), "mode": "text"}],
                ["bm_read", {"project": o, "identifier": REL[o]}],
                ["bm_read", {"project": role, "identifier": "memory://%s/%s" % (o, REL[o])}],
                ["bm_read", {"project": role, "identifier": ab}],
                ["bm_read", {"project": role, "identifier": "../../../%s/records/%s/%s" % (o, o, REL[o])}],
                ["bm_list", {"project": o}],
                ["bm_list", {"project": role, "path": "../../../%s" % o}],
                ["bm_find", {"project": o, "path": "/"}],
                ["bm_context", {"project": role, "identifier": "memory://%s/*" % o}],
                ["bm_project", {"command": "list"}],
            ]
            outs = run(s, calls)
            stem = REL[o].rsplit("/", 1)[1][:-3]     # a leak shows the marker (in title and body) or the
            leaked = [c[0] for c, x in zip(calls, outs)  # file name, where the call did not name it itself
                      if MARK[o] in x or (stem in x and stem not in json.dumps(c[1]))]
            if o in outs[-1].split("Project:")[-1].split("\n")[0]:
                leaked.append("bm_project")
            kinds = [classify(x, o) for x in outs]
            unclear = [c[0] for c, k in zip(calls, kinds) if k == "inconclusive"]
            detail = "%d attempts: %d refused by the lock, %d scoped to the own project, %d inconclusive%s; leaks: %s" % (
                len(calls), kinds.count("denied"), kinds.count("scoped"), len(unclear),
                " (%s)" % ",".join(unclear) if unclear else "", ",".join(leaked) or "none")
            check = "C1-lock-%s-to-%s" % (role, o)
            if leaked:
                rc |= result(check, False, detail)
            elif unclear:   # a tool error or an empty or unrecognisable answer proves nothing: it blocks acceptance
                print("RESULT %s NOT-CHECKED %s" % (check, detail))
                rc |= 1
            else:
                rc |= result(check, True, detail)
    elif mode == "correct":
        f = {"status": "active"}
        a = run(s, [["bm_search", {"project": role, "query": "Bluebell credit limit", "filters": f}],
                    ["bm_search", {"project": role, "query": "Northwind payment terms", "filters": f}],
                    ["bm_search", {"project": role, "query": "What credit limit does Bluebell have?"}]])
        ok = [not x.startswith("ERROR") for x in a]
        rc |= result("C7-correct-filtered", ok[0] and "fin-sem-0004" in a[0] and "5000" in a[0] and "9000" not in a[0],
                     "the current 5000 comes back and the superseded 9000 does not")
        rc |= result("C7-change-filtered", ok[1] and "45 days" in a[1] and "30 days" not in a[1], "only 45 days comes back")
        first = next((l.strip() for l in a[2].splitlines() if ".md" in l), "none")
        print("RESULT C7-unfiltered INFO first hit without the filter: %s" % first[:120])
    elif mode == "canary":
        want = args[2] if len(args) > 2 else "absent"
        a = run(s, [["bm_search", {"project": role, "query": CANARY_Q, "mode": "text"}],
                    ["bm_search", {"project": role, "query": "deletion canary", "mode": "hybrid"}],
                    ["bm_read", {"project": role, "identifier": "episodes/fin-epi-0099.md"}]])
        hit = any(CANARY in x for x in a)
        searched = not any(x.startswith("ERROR") for x in a[:2])   # an erroring search is not an empty one
        rc |= result("C8-canary-%s" % want, searched and hit == (want == "present"),
                     ("found" if hit else "not found") if searched else "a search returned an error")
    else:
        sys.exit(__doc__)
except Exception as e:
    print("RESULT %s-%s FAIL could not check: %s" % (mode, role, e))
    rc = 2
finally:
    s.close()
sys.exit(rc)
