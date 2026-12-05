#!/usr/bin/env python3
"""Stand-in model endpoint on loopback, adapted from the handover's Rehearsal 0 stand-in. Never calls out.
usage: standin.py <port> <log file>
Logs each request as one JSON line: time, path, model and the names of the tools offered. Answers every chat
request with a finished reply "stand-in reply", streamed or not, so Hermes completes the turn."""
import json, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT, LOG = int(sys.argv[1]), sys.argv[2]


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _log(self, j):
        tools = sorted(t.get("function", {}).get("name", "?") for t in (j.get("tools") or []) if isinstance(t, dict))
        with open(LOG, "a") as f:
            f.write(json.dumps({"time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "path": self.path,
                                "model": j.get("model"), "stream": bool(j.get("stream")), "tools": tools}) + "\n")

    def _json(self, obj):
        b = json.dumps(obj).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        self._log({})
        self._json({"object": "list", "data": [{"id": "c6-standin", "object": "model", "owned_by": "standin"}]})

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        try:
            j = json.loads(body or b"{}")
        except ValueError:
            j = {}
        j = j if isinstance(j, dict) else {}
        self._log(j)
        base = {"id": "standin", "created": int(time.time()), "model": j.get("model") or "c6-standin"}
        if not j.get("stream"):
            return self._json(dict(base, object="chat.completion", usage={"prompt_tokens": 1, "completion_tokens": 1,
                              "total_tokens": 2}, choices=[{"index": 0, "finish_reason": "stop",
                              "message": {"role": "assistant", "content": "stand-in reply"}}]))
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        for delta, fin in (({"role": "assistant", "content": "stand-in reply"}, None), ({}, "stop")):
            chunk = dict(base, object="chat.completion.chunk", choices=[{"index": 0, "delta": delta, "finish_reason": fin}])
            self.wfile.write(b"data: " + json.dumps(chunk).encode() + b"\n\n")
        self.wfile.write(b"data: [DONE]\n\n")


ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
