#!/usr/bin/env python3
"""Allowlist forward proxy for finance-agent. HTTPS CONNECT only, to the listed host:port pairs.
usage: allowproxy.py --listen 127.0.0.1:3128 --allow <host>:443 [--allow ...] --log <file>
Runs as the operator's admin account, so finance-agent can neither stop nor change it.
One log line per request: <UTC time> <client> <ALLOW|DENY|FAIL> <method> <target> <bytes up> <bytes down>.
ALLOW is written when the tunnel opens, so a connection still open is already on record; its byte counts are
then "- -". Each direction is relayed by its own thread, so a slow reader on one side never stalls the other."""
import argparse, socket, socketserver, threading, time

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
        log(who, "ALLOW", method, target, "-", "-")
        try:
            c.sendall(b"HTTP/1.1 200 Connection Established\r\n\r\n")
            c.settimeout(IDLE)
            u.settimeout(IDLE)
            last = [time.monotonic()]      # the tunnel's last traffic, either way
            back = threading.Thread(target=pipe, args=(u, c, last), daemon=True)
            back.start()
            pipe(c, u, last)
            back.join()
        except OSError:
            pass
        finally:
            u.close()


IDLE = 300   # a tunnel with no traffic either way for five minutes closes, as before


def pipe(src, dst, last):
    """Copy one direction until it ends or the whole tunnel is idle, then pass the end on."""
    try:
        while True:
            try:
                d = src.recv(65536)
            except socket.timeout:
                if time.monotonic() - last[0] < IDLE:
                    continue               # this side is quiet, the other is not
                break
            if not d:
                break
            last[0] = time.monotonic()
            dst.sendall(d)
    except OSError:
        pass
    try:
        dst.shutdown(socket.SHUT_WR)
    except OSError:
        pass


class S(socketserver.ThreadingTCPServer):
    daemon_threads = True
    allow_reuse_address = True


h, prt = a.listen.rsplit(":", 1)
if h not in ("127.0.0.1", "localhost"):
    raise SystemExit("listen on loopback only")
log("-", "START", "-", ",".join(sorted(ALLOW)) or "nothing", 0, 0)
S((h, int(prt)), H).serve_forever()
