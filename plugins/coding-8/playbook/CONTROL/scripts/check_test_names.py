#!/usr/bin/env python3
"""A change to tests must not lose a check unnoticed. Read-only; it reads the source and runs nothing.

    check_test_names.py OLD_DIR NEW_DIR [--gone FILE]

It lists the names of the tests in two copies of a test folder (every test*.py and *_test.py; a function whose name
starts with test, at the top or in a class) and fails on any name in OLD that NEW does not have, unless FILE gives it a
reason: one line per name, the name, a tab, the reason. A test counts once per case it can show without running:
each literal case of a parameter list (expand, parametrize, data) and each subTest call with literal arguments.
Not seen: a parameter list or subTest made by a loop, a name or a call, and every test made at run time. A
case lost there is not noticed. Exit 0: nothing lost. 1: a name gone with no reason. 2: not checked (unreadable file).
"""
import ast
import sys
from pathlib import Path


def listed(kind, call):
    """The literal cases of a parameter decorator, or None when they cannot be read. pytest's first argument holds the argument names, never cases."""
    if kind == 'data': items = call.args
    else:
        at, key = (1, 'argvalues') if kind == 'parametrize' else (0, 'input')
        value = call.args[at] if len(call.args) > at else next((k.value for k in call.keywords if k.arg == key), None)
        items = value.elts if isinstance(value, (ast.List, ast.Tuple, ast.Set)) else None
    return None if items is None or any(isinstance(i, ast.Starred) for i in items) else [ast.unparse(i) for i in items]


def label(call):
    """A subTest call as a name: its values, then its named arguments in the order of their names. Raises when one is not literal."""
    if any(k.arg is None for k in call.keywords): raise ValueError('** arguments')
    return '{' + ', '.join([repr(ast.literal_eval(a)) for a in call.args] + sorted(f'{k.arg}={ast.literal_eval(k.value)!r}' for k in call.keywords)) + '}'


def numbered(labels):
    """Equal labels stay apart: the second one gets ' #2', and so on."""
    return [l if not labels[:n].count(l) else f'{l} #{labels[:n].count(l) + 1}' for n, l in enumerate(labels)]


def names(root):
    """(set of test names, how many cases could not be seen)."""
    found, blind = set(), 0
    def walk(body, prefix, rel):
        nonlocal blind
        for n in body:
            if isinstance(n, ast.ClassDef): walk(n.body, prefix + n.name + '.', rel)
            elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith('test'):
                cases = {''}
                for d in n.decorator_list:
                    fn = d.func if isinstance(d, ast.Call) else d
                    kind = getattr(fn, 'attr', getattr(fn, 'id', ''))
                    if kind not in ('expand', 'parametrize', 'data') or not isinstance(d, ast.Call): continue
                    items = listed(kind, d)
                    if items is None: blind += 1; continue
                    cases = {f'{c}[{i}]' for c in cases for i in numbered(items)}
                subs = []
                for c in ast.walk(n):
                    if isinstance(c, ast.Call) and getattr(c.func, 'attr', '') == 'subTest':
                        try: subs.append(label(c))
                        except (ValueError, TypeError): blind += 1
                cases |= {k + s for k in cases for s in numbered(subs)}
                found.update(f'{rel}::{prefix}{n.name}{k}' for k in cases)
    files = [f for f in sorted(Path(root).rglob('*.py')) if f.name.startswith('test') or f.stem.endswith('_test')]
    if not files: raise ValueError(f'no test file in {root}')
    for f in files:
        walk(ast.parse(f.read_bytes(), str(f)).body, '', f.relative_to(root).as_posix())
    return found, blind


def main(argv):
    if len(argv) not in (2, 4) or (len(argv) == 4 and argv[2] != '--gone'): return print(__doc__) or 2
    try:
        (old, b1), (new, b2) = names(argv[0]), names(argv[1])
        why = dict(l.split('\t', 1) for l in Path(argv[3]).read_text().splitlines() if '\t' in l) if len(argv) == 4 else {}
    except (OSError, SyntaxError, ValueError) as exc: return print(f'NOT CHECKED: {exc}') or 2
    lost = sorted(n for n in old - new if not why.get(n, '').strip())
    print(f'tests seen: {len(old)} before, {len(new)} after; cases not seen: {b1} before, {b2} after')
    for n in lost: print('GONE with no reason:', n)
    return 1 if lost else 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
