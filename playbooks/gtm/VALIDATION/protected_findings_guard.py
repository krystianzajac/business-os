#!/usr/bin/env python3
"""Path guard for the confidential deposit `.playbook/reviews/protected-findings/`. A tripwire, not containment.

Two uses, both with a role and a root fixed by whoever installs it, never read from the model's own event:
  as a PreToolUse hook:  protected_findings_guard.py --role ROLE --root ROOT   (reads the tool event on stdin; exit 2 = refuse)
  as an installation check:  protected_findings_guard.py --check-install --root ROOT --cards DIR   (exit 1 = the route is not ready)
     It checks the folder and, for every installed role card that can write, the hook: the guard script is installed at
     ROOT/.playbook/protected_findings_guard.py and is the same file as this one, the command is the one in the packaged card
     and the fixed role is the card's own. --check-folder checks the folder alone.
The devil's advocate and the verifier may write in their own findings folder and in the deposit folder. Every other role may
not write in the deposit folder at all. A Bash call, a shell or another tool on the same operating-system account can still
write there: real containment is a separate account or container that only the independent person can read.
"""
import argparse
import json
import os
import re
import stat
import sys
from pathlib import Path

OWN = {'devils-advocate': 'da', 'verifier': 'verifier'}
DEPOSITORS = tuple(OWN)
PROTECTED = '.playbook/reviews/protected-findings'
ROLES = ('lead', 'research-strategy', 'growth-experiments', 'creative', 'channel-community', 'paid-media', 'sales', 'lifecycle',
         'web-search', 'partnerships', 'writer', 'revops', 'risk-compliance', 'verifier', 'devils-advocate', 'executor-runtime')
WRITES = ('Write', 'Edit', 'MultiEdit', 'NotebookEdit')


def folder_problems(root):
    """What is wrong with the deposit folder, as a list. Empty means it can be used. Who may read it is a host setting that
    this cannot see, except that on a system with file modes the folder must give no access to the group or to others."""
    base = Path(root).expanduser().resolve(strict=True)
    folder = base / PROTECTED
    if folder.is_symlink():
        return [f'{PROTECTED} is a symlink']
    if not folder.is_dir():
        return [f'{PROTECTED} is missing or is not a directory']
    for parent in folder.parents:
        if parent == base.parent:
            break
        if parent.is_symlink():
            return [f'{parent.relative_to(base)} is a symlink']
    mode = stat.S_IMODE(folder.stat().st_mode)
    if os.name == 'posix' and mode != 0o700:
        return [f'{PROTECTED} has mode {mode:o}; it must be 700, with no access for the group or for others and full access for its owner']
    return []


def decide(event, role, root):
    """None to allow, or the reason for refusing."""
    if role not in ROLES:
        return f'unknown role {role}'
    if not isinstance(event, dict) or not isinstance(event.get('tool_input'), dict):
        raise ValueError('invalid hook event')
    if event.get('tool_name') not in WRITES:
        return None
    candidate = event['tool_input'].get('file_path', event['tool_input'].get('notebook_path'))
    if not isinstance(candidate, str) or not candidate:
        return 'missing target path'
    base = Path(root).expanduser().resolve(strict=True)
    target = Path(candidate).expanduser().resolve(strict=False)
    deposit = base / PROTECTED
    lexical = Path(os.path.abspath(os.path.expanduser(candidate)))  # where the path says it is, before any symlink is followed
    in_deposit = any(x == deposit or deposit in x.parents for x in (target, lexical))
    if role not in DEPOSITORS:
        return f'{role} may not write in {PROTECTED}' if in_deposit else None
    own = base / f'.playbook/reviews/{OWN[role]}'
    real_deposit = deposit.resolve(strict=False)
    if in_deposit:
        problems = folder_problems(root)
        if problems:
            return f'{role}: the deposit is unavailable: ' + '; '.join(problems)
        # the place the write really lands, after every link is followed, must still be inside the deposit
        if target != real_deposit and real_deposit not in target.parents:
            return f'{role}: {candidate} resolves outside {PROTECTED}'
        return None
    if own.resolve(strict=False) != own:
        return f'{role} findings directory is redirected by a symlink'
    if target == own or own in target.parents:
        return None
    return f'{role} may write ONLY within .playbook/reviews/{OWN[role]} or {PROTECTED}; attempted {target}'


def front_matter(text):
    return text.split('\n---\n', 1)[0] if text.startswith('---') else ''


def card_problems(card_path, root):
    """What is wrong with one installed role card that can write. The command must be the one the packaged cards give."""
    head = front_matter(Path(card_path).read_text(encoding='utf-8'))
    name = re.search(r'(?m)^name:\s*(\S+)', head)
    role = name.group(1).removeprefix('gtm-') if name else None
    label = Path(card_path).name
    if role not in ROLES:
        return [f'{label}: the name of the role is not one of this playbook\'s roles']
    want = ['-I', '${CLAUDE_PROJECT_DIR}/.playbook/protected_findings_guard.py', '--role', role, '--root', '${CLAUDE_PROJECT_DIR}']
    hook = head.split('hooks:', 1)[1] if 'hooks:' in head else ''
    args = re.findall(r'(?m)^\s+- "([^"]*)"\s*$', hook)
    problems = []
    if 'PreToolUse' not in hook or not re.search(r'matcher:\s*"[^"]*Write[^"]*Edit[^"]*"', hook) or not re.search(r'command:\s*python3\s*$', hook, re.M):
        problems.append(f'{label}: no hook before Write and Edit that runs the guard with python3')
    if args != want:
        problems.append(f'{label}: the guard command is {args or "missing"}, and must be {want} (the fixed role of this card is {role})')
    return problems


def install_problems(root, cards):
    problems = folder_problems(root)
    base = Path(root).expanduser().resolve(strict=True)
    installed = base / '.playbook/protected_findings_guard.py'
    if not installed.is_file() or installed.is_symlink():
        problems.append('.playbook/protected_findings_guard.py is not installed as a regular file')
    elif installed.read_bytes() != Path(__file__).read_bytes():
        problems.append('.playbook/protected_findings_guard.py is not the packaged guard')
    found = set()
    for card in sorted(Path(cards).glob('*.md')):
        head = front_matter(card.read_text(encoding='utf-8'))
        if not re.search(r'(?m)^tools:.*\b(Write|Edit|MultiEdit|NotebookEdit)\b', head):
            continue
        problems += card_problems(card, root)
        name = re.search(r'(?m)^name:\s*gtm-(\S+)', head)
        if name:
            found.add(name.group(1))
    for role in DEPOSITORS:
        if role not in found:
            problems.append(f'no installed card with Write for {role}')
    return problems


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--root', required=True)
    p.add_argument('--role', choices=ROLES)
    p.add_argument('--check-folder', action='store_true')
    p.add_argument('--check-install', action='store_true')
    p.add_argument('--cards')
    a = p.parse_args()
    try:
        if a.check_folder:
            problems = folder_problems(a.root)
            for line in problems:
                print(line, file=sys.stderr)
            return 1 if problems else 0
        if a.check_install:
            if not a.cards:
                print('--cards is required', file=sys.stderr)
                return 2
            problems = install_problems(a.root, a.cards)
            for line in problems:
                print(line, file=sys.stderr)
            return 1 if problems else 0
        if not a.role:
            print('--role is required', file=sys.stderr)
            return 2
        denial = decide(json.load(sys.stdin), a.role, a.root)
    except Exception as exc:
        print(f'protected findings guard failed closed: {exc}', file=sys.stderr)
        return 2
    if denial:
        print(denial, file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
