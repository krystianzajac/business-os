#!/usr/bin/env python3
"""Allowlist forward proxy for finance-agent. HTTPS CONNECT only, to the listed host:port pairs.
usage: allowproxy.py --listen 127.0.0.1:3128 --allow <host>:443 [--allow ...] --log <file>
Runs as the operator's admin account, so finance-agent can neither stop nor change it.
One log line per request: <UTC time> <client> <ALLOW|DENY|FAIL> <method> <target> <bytes up> <bytes down>"""
import argparse, select, socket, socketserver, threading, time

p = argparse.ArgumentParser()
p.add_argument("--listen", default="127.0.0.1:3128")
p.add_argument("--allow", action="append", default=[])
p.add_argument("--log", required=True)
a = p.parse_args()
ALLOW = {x.lower() for x in a.allow}
lock = threading.Lock()


def log(*f):
    with lock, open(a.log, "a") as fh:
        fh.write(" ".join([time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())] + [str(x) for x in f]) + "\n")


class H(socketserver.BaseRequestHandler):
    def handle(self):
        c = self.request
        c.settimeout(15)
        head = b""
        try:
            while b"\r\n\r\n" not in head and len(head) < 8192:
                d = c.recv(1024)
                if not d:
                    return
                head += d
        except OSError:
            return
        line = head.split(b"\r\n", 1)[0].decode("latin-1").split()
        method, target = (line + ["-", "-"])[:2]
        who = self.client_address[0]
        if method != "CONNECT" or target.lower() not in ALLOW:
            log(who, "DENY", method, target, 0, 0)
            c.sendall(b"HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\nConnection: close\r\n\r\n")
            return
        host, port = target.rsplit(":", 1)
        try:
            u = socket.create_connection((host, int(port)), timeout=15)
        except OSError as e:
            log(who, "FAIL", method, target, 0, 0, type(e).__name__)
            c.sendall(b"HTTP/1.1 502 Bad Gateway\r\nContent-Length: 0\r\nConnection: close\r\n\r\n")
            return
        c.sendall(b"HTTP/1.1 200 Connection Established\r\n\r\n")
        up = down = 0
        c.settimeout(None)
        u.settimeout(None)
        try:
            while True:
                r, _, _ = select.select([c, u], [], [], 300)
                if not r:
                    break
                for s in r:
                    d = s.recv(65536)
                    if not d:
                        raise EOFError
                    (u if s is c else c).sendall(d)
                    if s is c:
                        up += len(d)
                    else:
                        down += len(d)
        except (EOFError, OSError):
            pass
        finally:
            u.close()
            log(who, "ALLOW", method, target, up, down)


class S(socketserver.ThreadingTCPServer):
    daemon_threads = True
    allow_reuse_address = True


h, prt = a.listen.rsplit(":", 1)
if h not in ("127.0.0.1", "localhost"):
    raise SystemExit("listen on loopback only")
log("-", "START", "-", ",".join(sorted(ALLOW)) or "nothing", 0, 0)
S((h, int(prt)), H).serve_forever()
