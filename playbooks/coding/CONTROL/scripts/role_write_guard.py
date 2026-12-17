#!/usr/bin/env python3
"""Advisory PreToolUse path guard. Not OS containment or trusted identity.

Install in each role's OWN hook context with a trusted hard-coded --role and
--root, then self-test denial before enabling Write/Edit. NEVER infer role
from model-controlled event fields. A Bash call can still write unless a
separate OS/container permission boundary makes source read-only.
"""
import argparse
import json
import sys
from pathlib import Path

REVIEWERS = {'devils-advocate':'da', 'independent-verifier':'verifier',
             'combined-reviewer':'combined', 'ux-reviewer':'ux'}
# The roles that may deposit a matter about the business's own people, and the one folder they may deposit it in.
DEPOSITORS = ('devils-advocate', 'independent-verifier', 'combined-reviewer')
PROTECTED = '.playbook/reviews/protected-findings'


def decide(event, role, root):
    if not isinstance(event, dict) or not isinstance(event.get('tool_input'), dict):
        raise ValueError('invalid hook event')
    tool = event.get('tool_name')
    if tool not in ('Write', 'Edit', 'MultiEdit', 'NotebookEdit'):
        return None
    candidate = event['tool_input'].get('file_path', event['tool_input'].get('notebook_path'))
    if not isinstance(candidate, str) or not candidate:
        return 'missing target path'
    # canonicalise even when a final file does not yet exist. Symlinks in
    # ancestors resolve; '/../' cannot escape via lexical string tricks.
    target = Path(candidate).expanduser().resolve(strict=False)
    base = Path(root).expanduser().resolve(strict=True)
    if role == 'lead':
        rel = '.playbook/state/lead'
    elif role in REVIEWERS:
        rel = f'.playbook/reviews/{REVIEWERS[role]}'
    else:
        return f'unknown role {role}'
    # A reviewer that may keep a matter about the business's own people (see AGENTS/README.md) may also write
    # in the one protected-findings folder. No other role may, and the folder gives no access to any other path.
    rels = [rel] + ([PROTECTED] if role in DEPOSITORS else [])
    redirected = unavailable = None
    for r in rels:
        expected = base / r
        # The deposit folder is provisioned at installation. A write is refused unless it already exists as a real directory
        # (not a symlink), so a missing folder is never created by the first write. Whether only the independent person can
        # read it is a host setting that this guard does not check: it is a separate installation check (fence page).
        if r == PROTECTED and (expected.is_symlink() or not expected.is_dir()):
            unavailable = f'{role}: the deposit folder {PROTECTED} is missing, is not a directory or is a symlink'
            continue
        allowed = expected.resolve(strict=False)
        # A findings root must not be a symlink to a different tree. Otherwise a direct Write aimed at the
        # apparent allowed path could land in source, credentials or another reviewer's state.
        if allowed != expected:
            redirected = f'{role} findings directory is redirected by a symlink'
            continue
        if target == allowed or allowed in target.parents:
            return None
    if redirected:
        return redirected
    if unavailable and (target == base / PROTECTED or base / PROTECTED in target.parents):
        return unavailable
    return f'{role} may write ONLY within {" or ".join(rels)}; attempted {target}'


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--role', required=True, choices=['lead', *REVIEWERS])
    p.add_argument('--root', required=True)
    a = p.parse_args()
    try:
        event = json.load(sys.stdin)
        denial = decide(event, a.role, a.root)
    except Exception as exc:
        print(f'role write guard failed closed: {exc}', file=sys.stderr)
        return 2
    if denial:
        print(denial, file=sys.stderr)
        return 2
    return 0

if __name__ == '__main__':
    sys.exit(main())
