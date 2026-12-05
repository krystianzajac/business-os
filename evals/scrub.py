#!/usr/bin/env python3
"""Redact the operator's identity from a saved results folder, in place (see run.operator_identity).
Prints only counts, never the values.

Usage: python3 -I evals/scrub.py RUN_DIR [RUN_DIR ...]
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run as runner  # noqa: E402


def scrub(root: Path, identity: list) -> int:
    changed = 0
    for p in sorted(root.rglob("*")):
        if p.is_file() and not p.is_symlink():
            text = p.read_text(encoding="utf-8", errors="replace")
            new = text
            for v in identity:
                new = new.replace(v, "<operator>")
            if new != text:
                p.write_text(new, encoding="utf-8")
                changed += 1
    return changed


if __name__ == "__main__":
    ident = runner.operator_identity()
    for d in sys.argv[1:]:
        print(f"{d}: {scrub(Path(d), ident)} file(s) redacted ({len(ident)} identity strings)")
