"""Test helpers for test_ci_poll.py, test_test_digest.py and test_output_trim_hook.py: a fake `gh` program on a private PATH.

A fake tool is a small shell wrapper that runs one Python file. The file reads a scenario (JSON) and answers the
exact arguments it was given; any call the scenario does not list answers exit 99 and is logged. Every call is
appended to a log so a test can assert which commands ran.

Scenario shape: {"gh": {"<args joined by spaces>": ENTRY, "<prefix>*": ENTRY}}
ENTRY is {"rc": 0, "out": "text", "err": "text", "sleep": 0.0}, or a list of entries consumed one per call (the
last one repeats).
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PKG = Path(__file__).resolve().parents[2]
SCRIPTS = PKG / "CONTROL" / "scripts"
DIGEST = SCRIPTS / "test_digest.py"
CI_POLL = SCRIPTS / "ci_poll.py"
HEAVY_RUN = SCRIPTS / "heavy_run.py"

IMPL = r'''
import hashlib, json, os, sys, time
tool, args = sys.argv[1], sys.argv[2:]
scenario = json.load(open(os.environ["FAKE_SCENARIO"]))
log = os.environ["FAKE_LOG"]
with open(log, "a") as f:
    f.write(json.dumps([tool] + args) + "\n")
key = " ".join(args)
table = scenario.get(tool, {})
entry = table.get(key)
if entry is None:
    for k, v in table.items():
        if k.endswith("*") and key.startswith(k[:-1]):
            entry = v
            break
if entry is None:
    sys.stderr.write("fake %s: unexpected call: %s\n" % (tool, key))
    sys.exit(99)
if isinstance(entry, list):
    counter = log + "." + hashlib.sha1((tool + key).encode()).hexdigest()
    n = int(open(counter).read()) if os.path.exists(counter) else 0
    open(counter, "w").write(str(n + 1))
    entry = entry[min(n, len(entry) - 1)]
time.sleep(entry.get("sleep", 0))
sys.stdout.write(entry.get("out", ""))
sys.stderr.write(entry.get("err", ""))
sys.exit(entry.get("rc", 0))
'''


class Sandbox:
    """A temporary folder with a bin folder of fake tools. Use as a context manager, or call close()."""

    def __init__(self, tools=("gh",)):
        self.root = Path(os.path.realpath(tempfile.mkdtemp(prefix="control-scripts-")))
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.log = self.root / "calls.log"
        self.log.write_text("")
        self.scenario_path = self.root / "scenario.json"
        self.scenario_path.write_text("{}")
        impl = self.root / "fake_tool.py"
        impl.write_text(IMPL)
        for tool in tools:
            wrapper = self.bin / tool
            wrapper.write_text(f'#!/bin/sh\nexec "{sys.executable}" -I -B "{impl}" {tool} "$@"\n')
            wrapper.chmod(0o755)

    def close(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    def scenario(self, data):
        self.scenario_path.write_text(json.dumps(data))

    def calls(self, tool=None):
        rows = [json.loads(l) for l in self.log.read_text().splitlines() if l]
        return [r for r in rows if tool is None or r[0] == tool]

    def env(self, extra=None):
        env = {"PATH": str(self.bin), "HOME": str(self.root), "FAKE_SCENARIO": str(self.scenario_path), "FAKE_LOG": str(self.log),
               "LC_ALL": "C"}
        env.update(extra or {})
        return env

    def popen(self, script, *args, **kw):
        return subprocess.Popen([sys.executable, "-I", "-B", str(script), *map(str, args)], env=self.env(kw.pop("env", None)),
                                cwd=str(self.root), stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True, **kw)

    def run(self, script, *args, timeout=60, env=None, stdin=subprocess.DEVNULL):
        return subprocess.run([sys.executable, "-I", "-B", str(script), *map(str, args)], env=self.env(env), cwd=str(self.root),
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True, timeout=timeout, stdin=stdin)


def entry(out="", rc=0, err="", sleep=0.0):
    return {"out": out, "rc": rc, "err": err, "sleep": sleep}


SHA = "a" * 40


def run_view_entry(status, conclusion=None, jobs=(("a", "completed"),), **kw):
    body = {"status": status, "conclusion": conclusion, "name": "validate", "headSha": SHA, "url": "https://example.com/run/1",
            "jobs": [{"name": n, "status": s} for n, s in jobs]}
    return entry(json.dumps(body), **kw)
