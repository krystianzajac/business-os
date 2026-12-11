#!/usr/bin/env python3
"""List the test collaborators of given files: the test files that import each one, and what else those tests import.

    list_test_collaborators.py [--root PATH] [--python-path DIR ...] [--json] FILE ...

A helper for scouting: the Scout's scout brief (TEMPLATES/SCOUT_BRIEF.md). It is a lead, not proof: the Scout reads
the code, and a file it lists is a candidate neighbour until the Scout gives the reason it is in scope.

Read-only: it reads files under --root and writes nothing. Standard library only; no network, no credentials.
Test files: test*.py and *_test.py; *.test.* and *.spec.* with a JavaScript or TypeScript extension; any such
script inside a __tests__ folder. It skips .git, node_modules, virtual environments, build output and symlinks.
Static only. Python: import and from-import, relative imports included, resolved against --root, the test's own
folder and each --python-path. JavaScript and TypeScript: import, export-from, require() and import() with a
literal relative path; a ".js" path also finds the ".ts" or ".tsx" file. Those are literal import matches with the
syntax unchecked, and the output says so. It does not see: imports built at run time,
sys.path changes, importlib by path, pytest fixtures and conftest.py, path aliases, or package imports. A commented-out
JavaScript import is still counted. Only direct imports of a target count; a test that reaches it through another
file is not listed.

"none found" is said only after a complete scan: every folder listed and every test file read (and, for Python,
parsed). Otherwise each unlistable folder and unreadable file is named, and a target with no match is reported as
"no match in the files read; the scan is incomplete", never as none.
Exit: 0 complete scan; 2 usage: no target, or a target missing, not a regular file or outside --root; 3 incomplete
scan (the partial list is still printed).
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import re
import sys
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", ".tox", ".mypy_cache", ".next"}
LITERAL = "literal import matches, syntax unchecked"
JS_EXT = (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs")
JS_TEST = re.compile(r"\.(?:test|spec)\.(?:ts|tsx|js|jsx|mjs|cjs)$")
JS_IMPORT = re.compile(
    r"""(?:\b(?:import|export)\b[^'"`;]*?\bfrom\s*|\bimport\s*\(\s*|\brequire\s*\(\s*|\bimport\s+)(['"])([^'"\n]+)\1""")


def is_test(rel: Path) -> bool:
    name = rel.name
    if name.endswith(".py"):
        return name.startswith("test") or name.endswith("_test.py")
    if name.endswith(JS_EXT):
        return bool(JS_TEST.search(name)) or "__tests__" in rel.parts[:-1]
    return False


def walk(root: Path, errors: list[str]):
    def onerror(e: OSError) -> None:
        where = Path(e.filename) if e.filename else root
        try:
            name = where.relative_to(root).as_posix() or "."
        except ValueError:
            name = str(where)
        errors.append(f"UNLISTABLE {name}: {type(e).__name__}")

    for dirpath, dirnames, filenames in os.walk(root, onerror=onerror, followlinks=False):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS and not (Path(dirpath) / d).is_symlink())
        for f in sorted(filenames):
            p = Path(dirpath) / f
            if not p.is_symlink() and p.is_file():
                yield p


def inside(root: Path, p: Path) -> Path | None:
    """The path relative to root, if p is a regular non-symlinked file under root; otherwise None."""
    try:
        rel = p.resolve().relative_to(root)
    except (OSError, ValueError):
        return None
    full = root / rel
    return rel if full.is_file() and not any((root / Path(*rel.parts[:i])).is_symlink() for i in range(1, len(rel.parts) + 1)) else None


def py_module(root: Path, base: Path, dotted: str) -> list[Path]:
    """Files for one dotted module under one base folder: the module and each parent package that exists."""
    found = []
    parts = dotted.split(".") if dotted else []
    for i in range(1, len(parts) + 1):
        stem = base.joinpath(*parts[:i])
        for cand in (stem.with_name(stem.name + ".py"), stem / "__init__.py"):
            rel = inside(root, cand)
            if rel is not None:
                found.append(rel)
                break
    return found


def py_imports(root: Path, test: Path, bases: list[Path]) -> set[Path]:
    tree = ast.parse(test.read_text(encoding="utf-8"), filename=str(test))
    out: set[Path] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                for b in bases:
                    out.update(py_module(root, b, a.name))
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                anchor = test.parent
                for _ in range(node.level - 1):
                    anchor = anchor.parent
                anchors = [anchor]
            else:
                anchors = bases
            for b in anchors:
                mod = node.module or ""
                if mod:
                    out.update(py_module(root, b, mod))
                elif node.level:
                    rel = inside(root, b / "__init__.py")
                    if rel is not None:
                        out.add(rel)
                for a in node.names:
                    if a.name != "*":
                        out.update(py_module(root, b, f"{mod}.{a.name}" if mod else a.name)[-1:])
    return out


def js_resolve(root: Path, test: Path, spec: str) -> Path | None:
    if not spec.startswith(("./", "../")):
        return None
    stem = test.parent / spec
    cands = [stem]
    if spec.endswith((".js", ".jsx", ".mjs", ".cjs")):
        bare = stem.with_suffix("")
        cands += [bare.with_name(bare.name + e) for e in (".ts", ".tsx", ".mts", ".cts")]
    cands += [stem.with_name(stem.name + e) for e in JS_EXT]
    cands += [stem / ("index" + e) for e in JS_EXT]
    for c in cands:
        rel = inside(root, c)
        if rel is not None:
            return rel
    return None


def js_imports(root: Path, test: Path) -> set[Path]:
    text = test.read_text(encoding="utf-8")
    out = set()
    for m in JS_IMPORT.finditer(text):
        rel = js_resolve(root, test, m.group(2))
        if rel is not None:
            out.add(rel)
    return out


def collect(root: Path, py_path: list[Path]) -> tuple[dict[Path, set[Path]], list[str]]:
    """Imports per test file, and every reason the scan is incomplete."""
    imports: dict[Path, set[Path]] = {}
    unreadable: list[str] = []
    for p in walk(root, unreadable):
        rel = p.relative_to(root)
        if not is_test(rel):
            continue
        try:
            if rel.suffix == ".py":
                imports[rel] = py_imports(root, p, [root, p.parent, *py_path]) - {rel}
            else:
                imports[rel] = js_imports(root, p) - {rel}
        except (OSError, UnicodeDecodeError, SyntaxError, ValueError) as e:
            unreadable.append(f"UNREADABLE {rel.as_posix()}: {type(e).__name__}")
    return imports, unreadable


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", type=Path, default=Path.cwd())
    ap.add_argument("--python-path", type=Path, action="append", default=[], help="an import root, relative to --root")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("files", nargs="*")
    args = ap.parse_args(argv)
    root = args.root.resolve()
    if not args.files or not root.is_dir():
        print("ERROR: give --root as a folder and at least one file", file=sys.stderr)
        return 2
    targets = []
    for f in args.files:
        p = Path(f)
        rel = inside(root, p if p.is_absolute() else root / p)
        if rel is None:
            print(f"ERROR: {f} is missing, not a regular file or outside {root}", file=sys.stderr)
            return 2
        targets.append(rel)
    imports, problems = collect(root, [root / d for d in args.python_path])
    complete = not problems
    literal = any(test.suffix != ".py" for test in imports)
    result = {
        t.as_posix(): [{"test": test.as_posix(), "method": "parsed" if test.suffix == ".py" else LITERAL,
                        "also_imports": sorted(i.as_posix() for i in imp - {t})}
                       for test, imp in sorted(imports.items()) if t in imp]
        for t in targets
    }
    if args.json:
        print(json.dumps({"root": str(root), "complete": complete, "targets": result, "problems": problems}, indent=2))
    else:
        for t, tests in result.items():
            print(f"TARGET {t}")
            if not tests and complete:
                print("  none found: no test file imports it directly" +
                      (f" (JavaScript and TypeScript tests: {LITERAL})" if literal else ""))
            elif not tests:
                print("  no match in the files read; the scan is incomplete")
            for row in tests:
                print(f"  test {row['test']}" + ("" if row["method"] == "parsed" else f" ({LITERAL})"))
                print(f"    also imports: {', '.join(row['also_imports']) or 'nothing else in the repository'}")
        for u in problems:
            print(f"{u} (the scan is incomplete)")
    return 0 if complete else 3


if __name__ == "__main__":
    sys.exit(main())
