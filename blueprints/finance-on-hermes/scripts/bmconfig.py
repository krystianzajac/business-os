#!/usr/bin/env python3
"""Print a basic-memory 1.0.0 config.json with exactly one local project, locked to a path root.
usage: bmconfig.py <project name> <project path> <project root>
Keys checked in the basic-memory 1.0.0 wheel (config_models.py). Anything not set keeps its default."""
import json, sys

name, path, root = sys.argv[1:4]
if not path.startswith(root.rstrip("/") + "/"):
    sys.exit("project path must sit under the project root")
print(json.dumps({
    "env": "user",
    "projects": {name: {"path": path, "mode": "local"}},
    "default_project": name,
    "project_root": root,            # every project path is rewritten under this root (trial test 4)
    "auto_update": False,            # the default self-updates on every stdio start (trial test 9)
    "cloud_promo_opt_out": True,
    "logfire_enabled": False,
    "logfire_send_to_logfire": False,
    "reranker_enabled": False,       # would download a second model
    "enable_project_delete": False,
}, indent=2))
