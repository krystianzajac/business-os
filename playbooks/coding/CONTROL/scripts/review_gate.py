#!/usr/bin/env python3
"""Review gates: refuse work that no independent challenger has attacked. Standard library only.

  builder --hook --root DIR [--settings FILE]
                                PreToolUse hook: refuses to start or message a builder (pattern or settings list, matched on
                                type and name) unless the plan named on a 'Plan: PATH' line has a GO record for its exact
                                sha256 (T1, or no tier line). An agent on neither the builders nor the non_builders list is
                                refused (a visible warning on stderr when no --settings file is given).
  builder --plan FILE           the same check from the command line.
  merge --head SHA --tier N     pre-merge / CI: T1 and T2 need a commit record bound to the head (T1: the verifier's, plus
                                the plan's GO, with --plan FILE); T3 passes.
  patrol [--max-days N]         warns (never blocks) when the DA has no scheduled patrol record inside the period.

Records are JSON files committed under .playbook/reviews/{da,verifier,combined}/ and read from Git, never from the working
tree, so an uncommitted record counts for nothing. Fields: kind (plan|commit|patrol), verdict (GO for a plan, PASS for a
commit), plan_sha256 or commit, author, challenger (must differ), attacks [{attack, evidence}] (at least one; a bare pass is
invalid), date. There is no bypass flag and no free-text reason. An exception is a record under .playbook/owner/exceptions/
whose last commit carries a good Git signature (the host's allowed-signers list decides who is the owner). The owner
authorises the REVIEWED revision, named in the record as 'commit'; the merge head may differ from it only by added valid review records and the exception file itself;
any other exception file added later needs a fresh review.

NOT a security boundary by itself: protect this script, the hook settings and .playbook/ with CODEOWNERS and branch protection
(CONTROL/README.md). 'author' and 'challenger' are self-attested names unless the reviewers commit under their own identities.
Exit 0 allowed, 2 refused (also on any error: fails closed).
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

REVIEWS = '.playbook/reviews'
EXCEPTIONS = '.playbook/owner/exceptions'
FOLDERS = ('da', 'verifier', 'combined')
SHA = re.compile(r'^[0-9a-f]{40}$')
RECORD_PATH = re.compile(r'\.playbook/reviews/(da|verifier|combined)/[A-Za-z0-9._-]{1,100}\.json')
EXCEPTION_PATH = re.compile(r'\.playbook/owner/exceptions/[A-Za-z0-9._-]{1,100}\.json')
KINDS = {'da': ('plan', 'patrol'), 'verifier': ('commit',), 'combined': ('commit',)}   # kind allowed in each folder
VERDICTS = {'plan': ('GO', 'NO_GO'), 'commit': ('PASS', 'FAIL'), 'patrol': ('PASS', 'FAIL')}


class Refused(Exception):
    pass


def git(root, *args, raw=False):
    r = subprocess.run(['git', '-C', str(root), *args], capture_output=True, timeout=60)
    if r.returncode:
        raise Refused(f'git {args[0]} failed: {r.stderr.decode(errors="replace").strip()[:200]}')
    return r.stdout if raw else r.stdout.decode(errors='replace')


def load(root, ref):
    """Committed records at ref as (folder, path, dict). A file that is not a JSON object is ignored."""
    out = []
    for path in git(root, 'ls-tree', '-r', '--name-only', ref, '--', REVIEWS, EXCEPTIONS).split('\n'):
        parts = path.split('/')
        if not path.endswith('.json'):
            continue
        folder = 'owner' if path.startswith(EXCEPTIONS + '/') else parts[2] if len(parts) > 3 and path.startswith(REVIEWS + '/') else None
        if folder not in FOLDERS + ('owner',):
            continue
        try:
            rec = json.loads(git(root, 'show', f'{ref}:{path}'))
        except (ValueError, Refused):
            continue
        if isinstance(rec, dict):
            out.append((folder, path, rec))
    return out


def faults(rec):
    """Why a record cannot count as an independent, evidenced challenge; empty when it can."""
    found = []
    a, c = str(rec.get('author') or '').strip().lower(), str(rec.get('challenger') or '').strip().lower()
    if rec.get('kind') != 'patrol' and not a:
        found.append('no author named')
    if not c:
        found.append('no challenger named')
    if a and a == c:
        found.append('the challenger is the author')
    attacks = rec.get('attacks')
    # EVERY listed attack or check must carry its own evidence, not just one of them.
    if not (isinstance(attacks, list) and attacks and all(
            isinstance(x, dict) and len(str(x.get('attack') or '').strip()) >= 8 and len(str(x.get('evidence') or '').strip()) >= 8
            for x in attacks)):
        found.append('no attack with evidence, or an attack without its own evidence (a bare pass is invalid)')
    return found


def problems(rec, folder):
    """THE record validator, shared with risk_tier.py: every reason a record does not fully meet the documented format for
    its folder (kind, verdict, binding, date, author and challenger, attacks with evidence); empty when it does."""
    if not isinstance(rec, dict):
        return ['not a JSON object']
    kind = rec.get('kind')
    found = []
    if kind not in KINDS.get(folder, ()):
        return [f'kind {kind!r} does not belong in {folder}/']
    if rec.get('verdict') not in VERDICTS[kind]:
        found.append(f"verdict {rec.get('verdict')!r} is not one of {'/'.join(VERDICTS[kind])}")
    if kind == 'plan' and not re.fullmatch(r'[0-9a-f]{64}', str(rec.get('plan_sha256'))):
        found.append('no plan_sha256')
    if kind != 'plan' and not SHA.match(str(rec.get('commit'))):
        found.append('no full commit SHA')
    if kind == 'patrol' and rec.get('trigger') not in ('schedule', 'request'):
        found.append('no trigger (schedule or request)')
    try:
        date.fromisoformat(str(rec.get('date')))
    except ValueError:
        found.append('no ISO date')
    return found + faults(rec)


def valid_exception(rec):
    return (isinstance(rec, dict) and rec.get('kind') == 'exception' and bool(str(rec.get('decision_ref') or '').strip())
            and bool(SHA.match(str(rec.get('commit'))) or re.fullmatch(r'[0-9a-f]{64}', str(rec.get('plan_sha256')))))


def valid_added(root, ref, path, allow=None):
    """After an authorised revision the only additions are valid review records, plus the one exception file `allow`
    that grants the authorisation (if it is itself valid). Any other exception file needs a fresh review."""
    m = RECORD_PATH.fullmatch(path)
    if not (m or (path == allow and EXCEPTION_PATH.fullmatch(path))):
        return False
    try:
        rec = json.loads(git(root, 'show', f'{ref}:{path}'))
    except (ValueError, Refused):
        return False
    return not problems(rec, m.group(1)) if m else valid_exception(rec)


def signed(root, ref, path):
    return git(root, 'log', '-1', '--format=%G?', ref, '--', path).strip() == 'G'


def bound(root, rec_commit, head, allow=None):
    """The record's commit is the head, or an ancestor of it from which the head differs only by VALID review records ADDED
    under .playbook/reviews/ (problems()), plus, for an owner exception, its own file `allow`. Any other change, an invalid
    addition, an edit or deletion, or another exception file makes it stale. One rule binds a review record and an owner
    exception to the reviewed revision."""
    if not isinstance(rec_commit, str) or not SHA.match(rec_commit):
        return False
    try:
        if git(root, 'rev-parse', '--verify', rec_commit + '^{commit}').strip() == head:
            return True
        subprocess.run(['git', '-C', str(root), 'merge-base', '--is-ancestor', rec_commit, head], check=True, capture_output=True, timeout=60)
        changed = git(root, 'diff', '--no-renames', '--name-status', rec_commit, head).split('\n')
    except (Refused, subprocess.SubprocessError):
        return False
    return all(c.startswith('A\t') and valid_added(root, head, c[2:], allow) for c in changed if c)


def exception(root, ref, recs, match, is_signed=signed):
    for folder, path, r in recs:
        if (folder == 'owner' and r.get('kind') == 'exception' and match(r, path)
                and str(r.get('decision_ref') or '').strip() and is_signed(root, ref, path)):
            return path
    return None


def plan_gate(root, ref, plan_text, is_signed=signed, low_tier_ok=True):
    digest = hashlib.sha256(plan_text).hexdigest()
    if low_tier_ok and re.search(rb'(?mi)^tier:\s*T?[23]\b', plan_text):
        return f'plan {digest[:12]} declares a tier below T1; builder gate not required (merge gate still applies)'
    recs, why = load(root, ref), []
    for folder, path, r in recs:
        if folder == 'da' and r.get('kind') == 'plan' and r.get('plan_sha256') == digest:
            bad = problems(r, folder) + ([] if r.get('verdict') == 'GO' else [f"verdict is {r.get('verdict')!r}, not GO"])
            if not bad:
                return f'GO for plan {digest[:12]} in {path}'
            why.append(f'{path}: ' + ', '.join(bad))
    ex = exception(root, ref, recs, lambda r, path: r.get('plan_sha256') == digest, is_signed)
    if ex:
        return f'owner-signed exception {ex} for plan {digest[:12]}'
    raise Refused(f'no GO record for plan sha256 {digest} at {ref} under {REVIEWS}/da/ (plan edited since its GO, or never challenged)'
                  + ('; ' + '; '.join(why) if why else ''))


def merge_gate(root, head, tier, plan=None, is_signed=signed):
    head = git(root, 'rev-parse', '--verify', head + '^{commit}').strip()
    if tier not in (1, 2, 3):
        tier = 1
    if tier == 3:
        return 'T3: no record required'
    recs, notes = load(root, head), []
    if tier == 1:
        if not plan:
            raise Refused('T1 needs --plan FILE (the plan committed at the head) so its GO can be checked')
        plan_gate(root, head, git(root, 'show', f'{head}:{plan}', raw=True), is_signed, low_tier_ok=False)
    allowed = ('verifier',) if tier == 1 else ('verifier', 'combined')
    for folder, path, r in recs:
        if folder in allowed and r.get('kind') == 'commit':
            bad = problems(r, folder) + ([] if r.get('verdict') == 'PASS' else [f"verdict is {r.get('verdict')!r}, not PASS"]) \
                + ([] if bound(root, r.get('commit'), head) else [f"bound to {str(r.get('commit'))[:12]}, not the head {head[:12]} (stale or unknown)"])
            if not bad:
                return f'T{tier}: {path} passes at {head[:12]}'
            notes.append(f'{path}: ' + ', '.join(bad))
    ex = exception(root, head, recs, lambda r, path: bound(root, r.get('commit'), head, path), is_signed)
    if ex:
        return f'T{tier}: owner-signed exception {ex} at {head[:12]}'
    raise Refused(f'T{tier}: no valid record in {"/".join(allowed)} for head {head}' + ('; ' + '; '.join(notes) if notes else ''))


def patrol(root, ref, max_days, today=None):
    today = today or date.today()
    last = None
    for folder, path, r in load(root, ref):
        if folder == 'da' and r.get('kind') == 'patrol' and r.get('trigger') == 'schedule' and not problems(r, 'da'):
            try:
                d = date.fromisoformat(str(r.get('date')))
            except ValueError:
                continue
            if d <= today and (last is None or d > last):
                last = d
    if last is None or today - last > timedelta(days=max_days):
        return f'WARNING: no scheduled DA patrol record in the last {max_days} days (latest: {last or "none"})'
    return f'patrol ok: latest {last}'


def load_settings(path):
    """The project's declared lists: {"builders": [...], "non_builders": [...]}, each entry an agent type or name. A missing,
    unreadable or malformed file raises; it is never read as 'nothing to check'."""
    try:
        data = json.loads(Path(path).read_text(encoding='utf-8'))
    except (OSError, ValueError) as exc:
        raise Refused(f'review gate settings {path} cannot be read ({type(exc).__name__})')
    ok = isinstance(data, dict) and all(isinstance(data.get(k), list) and all(isinstance(x, str) and x.strip() for x in data[k])
                                        for k in ('builders', 'non_builders'))
    if not ok:
        raise Refused(f'review gate settings {path} must be a JSON object with the lists "builders" and "non_builders" of non-empty strings')
    return {k: {x.strip().lower() for x in data[k]} for k in ('builders', 'non_builders')}


def classify(ids, pattern, settings):
    """'builder' when the pattern or the builders list matches the agent's type or name (builder wins over everything), 'other'
    when the non_builders list names its type or name, else None (unknown)."""
    low = [i.lower() for i in ids]
    if any(re.search(pattern, i, re.I) for i in ids) or (settings and any(i in settings['builders'] for i in low)):
        return 'builder'
    return 'other' if settings and any(i in settings['non_builders'] for i in low) else None


def hook(event, root, pattern, ref, is_signed=signed, settings=None, settings_error=None):
    """settings: the parsed lists, or None when the project declared none; settings_error: why a declared file could not be read."""
    if not isinstance(event, dict) or not isinstance(event.get('tool_input'), dict):
        raise Refused('invalid hook event')
    ti = event['tool_input']
    if event.get('tool_name') in ('Agent', 'Task'):
        ids, text, what = [ti.get('subagent_type'), ti.get('name')], ti.get('prompt'), 'agent'
    elif event.get('tool_name') == 'SendMessage':
        ids, text, what = [ti.get('to')], ti.get('message'), 'message target'      # a name or an id; its type is not in the event
    else:
        return None
    ids = [str(i).strip() for i in ids if i is not None and str(i).strip()]
    kind = classify(ids, pattern, settings)
    if kind == 'other':
        return None
    if kind is None:
        label = f'{what} {" / ".join(map(repr, ids)) or "(no type and no name)"}'
        if settings_error:
            raise Refused(f'{label} cannot be told from a builder: {settings_error}')
        if settings is not None:
            raise Refused(f'{label} is on neither the builders nor the non_builders list of the review gate settings; add it to one')
        print(f'review gate WARNING: {label} is not checked: no builder lists are declared (--settings), so it cannot be told '
              f'from a builder. Declare the project\'s builders and non-builders.', file=sys.stderr)
        return None
    m = re.search(r'(?m)^Plan:[ \t]*(\S+)[ \t]*$', text if isinstance(text, str) else '')
    if not m:
        raise Refused('no "Plan: PATH" line in the message to the implementer')
    base = Path(root).resolve(strict=True)
    path = (base / m.group(1)).resolve(strict=False)
    if base not in path.parents or not path.is_file():
        raise Refused(f'plan {m.group(1)} is not a file inside the project')
    return plan_gate(base, ref, path.read_bytes(), is_signed)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode', choices=('builder', 'merge', 'patrol'))
    p.add_argument('--root', default='.')
    p.add_argument('--ref', default='HEAD', help='commit whose records are read (builder, patrol)')
    p.add_argument('--hook', action='store_true')
    p.add_argument('--plan')
    p.add_argument('--head')
    p.add_argument('--tier', type=lambda s: int(s.lstrip('Tt')), default=1)
    p.add_argument('--max-days', type=int, default=7)
    p.add_argument('--implementer-pattern', default='implementer', help='regex matched against an agent type and name')
    p.add_argument('--settings', help='JSON file listing the project\'s builders and non_builders (types or names); with it, an agent on neither list is refused')
    a = p.parse_args(argv)
    try:
        if a.mode == 'builder' and a.hook:
            loaded, error = None, None
            if a.settings:
                try:
                    loaded = load_settings(a.settings)
                except Refused as exc:
                    error = str(exc)
            out = hook(json.load(sys.stdin), a.root, a.implementer_pattern, a.ref, settings=loaded, settings_error=error)
        elif a.mode == 'builder':
            out = plan_gate(a.root, a.ref, Path(a.plan).read_bytes())
        elif a.mode == 'merge':
            out = merge_gate(a.root, a.head or 'HEAD', a.tier, a.plan)
        else:
            out = patrol(a.root, a.ref, a.max_days)
    except Exception as exc:
        print(f'review gate refused: {exc}', file=sys.stderr)
        return 2
    if out:
        print(out)
    return 0


if __name__ == '__main__':
    sys.exit(main())
