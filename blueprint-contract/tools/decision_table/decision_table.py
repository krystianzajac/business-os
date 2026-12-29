#!/usr/bin/env python3
"""Decision table of a workflow: check it, show it to people, and test a case against it.

Python 3.9 standard library only. Reads the files it is given, writes nothing, contacts nothing.
The file only proposes. It grants nothing, and no field of it can raise a level.

  check FILE [--previous OLDER] [--people FILE]   refuse what breaks the rules (exit 1), or print "ok"; with --previous also
                                  refuse a revision that raises a level or loosens what lowers one
  show FILE                       the table for people
  case FILE CASE                  what the table says about one case, compared with the case's own expect (exit 1 on a difference)
  cases FILE FOLDER               every case file of a folder
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

def _sibling(name):
    """Load a file of this folder by its path, so that the folder runs where it is copied, also with python -I."""
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(name + ".py"))
        sys.modules[name] = module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    return sys.modules[name]

for _name in ("table_format", "table_compare", "table_cases"):
    globals().update({k: v for k, v in vars(_sibling(_name)).items() if not k.startswith("__") and k != "_sibling"})


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("check"); a.add_argument("file"); a.add_argument("--previous"); a.add_argument("--people")
    sh = sub.add_parser("show"); sh.add_argument("file"); sh.add_argument("--lang", default="en")
    b = sub.add_parser("case"); b.add_argument("file"); b.add_argument("case")
    f = sub.add_parser("cases"); f.add_argument("file"); f.add_argument("folder")
    args = ap.parse_args(argv)
    out, reviews = check_file(args.file, getattr(args, "previous", None))
    if out:
        print("\n".join(f"REFUSED: {p}" for p in out))
        return 1
    t = load(args.file)
    if args.cmd == "check":
        if args.people:
            bad, warn = people_problems(t, load(args.people))
            for w in warn:
                print(f"WARNING: {w}")
            if bad:
                print("\n".join(f"REFUSED: {p}" for p in bad))
                return 1
        if reviews:
            print("\n".join(reviews))
            print("These changes are listed for the level owner; this tool does not record that a review took place.")
            return 3
        print("ok")
    elif args.cmd == "show":
        if args.lang != "en" and not all(args.lang in x for x in [t["title"]] + [d["title"] for d in t["decisions"]]):
            print(f"REFUSED: not every title has '{args.lang}'")
            return 1
        show(t, args.lang)
    else:
        files = [Path(args.case)] if args.cmd == "case" else sorted(Path(args.folder).glob("*.json"))
        if not files:
            print("REFUSED: no case files in the folder")
            return 1
        worst = 0
        for f in files:
            r, diff = run_case(t, load(f))
            if r is None:
                print(f"REFUSED: {f.name}: {diff[0]}")
                worst = 1
                continue
            if args.cmd == "case":
                print(json.dumps(r, indent=2))
            print(f"{f.name}: " + ("as expected" if not diff else "DIFFERS: " + "; ".join(diff)))
            worst = worst or int(bool(diff))
        return worst
    return 0


if __name__ == "__main__":
    sys.exit(main())
