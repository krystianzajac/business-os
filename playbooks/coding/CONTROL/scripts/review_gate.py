#!/usr/bin/env python3
"""Review gates: refuse work that no independent challenger has attacked. Standard library only.

  builder --hook --root DIR [--settings FILE]
                                PreToolUse hook: refuses to start or message a builder (pattern or settings list, matched on
                                type and name) unless the plan named on a 'Plan: PATH' line has a GO record for its exact
                                sha256 (T1, or no tier line). A start is exempt only by a TYPE on the non_builders list; a name
                                never exempts. An agent on neither list is refused (a visible warning on stderr when no --settings file is given).
  builder --plan FILE           the same check from the command line (add --settings FILE to apply the design check).
  Design check (only when the settings file says "design_gate": true; a missing key changes nothing, a value that is not true
                or false, or a file that cannot be read, is refused): the plan must hold exactly ONE line, 'Design: none, REASON' (nothing a person will see, or an
                agreed design used unchanged), 'Design: mock-up, WHAT' (versions with invented data for the owner to choose from, in
                their own branch; merge with --plan refuses such a plan), both with at least 8 characters of text, or
                'Design: .playbook/designs/NAME.json',
                a committed record with design (repository path or https link), version, design_sha256 (for a repository path:
                the sha256 of the exact committed bytes), agreed_by, agreed_at (ISO date), where, recorded_by (who wrote this record, not who
                drew the design). agreed_by must differ from recorded_by, and the design file must still match its hash. It runs for T1, T2 and T3 plans alike, before the tier
                check, and never replaces the challenge of a T1 plan.
                Limits: it checks that a record of the yes exists and fits the design, not that the person really said yes;
                agreed_by is a typed name unless the record is protected or signed; it cannot see whether a task is visible
                when the plan says 'none', so the reviewer checks that reason.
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
import os
import re
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

REVIEWS = '.playbook/reviews'
DESIGN_RECORD = re.compile(r'\.playbook/designs/[A-Za-z0-9._-]{1,100}\.json')
EXCEPTIONS = '.playbook/owner/exceptions'
FOLDERS = ('da', 'verifier', 'combined')
SHA = re.compile(r'^[0-9a-f]{40}$')
RECORD_PATH = re.compile(r'\.playbook/reviews/(da|verifier|combined)/[A-Za-z0-9._-]{1,100}\.json')
EXCEPTION_PATH = re.compile(r'\.playbook/owner/exceptions/[A-Za-z0-9._-]{1,100}\.json')
KINDS = {'da': ('plan', 'patrol'), 'verifier': ('commit',), 'combined': ('commit',)}   # kind allowed in each folder
VERDICTS = {'plan': ('GO', 'NO_GO'), 'commit': ('PASS', 'FAIL'), 'patrol': ('PASS', 'FAIL')}


class Refused(Exception):
    pass


class NotAFile(Refused):
    """The path is committed, but as a link, a folder or a submodule."""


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


MOCK_UP = re.compile(rb'(?m)^Design:[ \t]*mock-up\b')


def regular_file(root, ref, path, what):
    """The bytes of a committed regular file. A link or a folder is refused by name: Git would hand out the link's own text, not the file."""
    entry = git(root, 'ls-tree', '-z', ref, '--', path).split('\0')[0]
    mode = entry.split(' ', 1)[0]
    if mode in ('120000', '040000', '160000'):
        kind = {'120000': 'link', '040000': 'folder'}.get(mode, 'submodule')
        raise NotAFile(f'{what} {path} is a {kind}, not a regular file' + ('; name the file it points at' if kind == 'link' else ''))
    return git(root, 'show', f'{ref}:{path}', raw=True)


def design_gate(root, ref, plan_text):
    """The plan names its agreed design (or says why none is needed) on exactly one 'Design:' line. Returns a short note or raises."""
    lines = re.findall(rb'(?m)^Design:[ \t]*(.*?)[ \t]*\r?$', plan_text)
    if len(lines) != 1:
        raise Refused(f'the plan has {len(lines)} "Design:" lines; it needs exactly one: "Design: none, REASON" (nothing a person will see), '
                      f'"Design: mock-up, WHAT" (something to choose from, never merged), '
                      f'or "Design: .playbook/designs/NAME.json" (the committed record of the agreed design)')
    line = lines[0].decode(errors='replace')
    m = re.fullmatch(r'none(?:,[ \t]*(.*))?', line)
    if m:
        if len((m.group(1) or '').strip()) < 8:
            raise Refused('"Design: none" needs a reason of at least 8 characters after the comma: say what is not visible, or which agreed design is used unchanged')
        return 'design: none, reason given'
    m = re.fullmatch(r'mock-up(?:,[ \t]*(.*))?', line)
    if m:
        if len((m.group(1) or '').strip()) < 8:
            raise Refused('"Design: mock-up" needs at least 8 characters after the comma: say what it shows and to whom')
        return 'design: mock-up only, with invented data, in its own branch, never merged'
    if not DESIGN_RECORD.fullmatch(line):
        raise Refused(f'the "Design:" line {line[:80]!r} is not "none, REASON", not "mock-up, WHAT" and not a path like .playbook/designs/NAME.json; fix the line')
    try:
        text = regular_file(root, ref, line, 'design record')
    except NotAFile:
        raise
    except Refused:
        text = b''
    try:
        rec = json.loads(text)
    except ValueError:
        raise Refused(f'design record {line} is not a committed JSON file at {ref}; commit it (an uncommitted file counts for nothing) or correct the path')
    if not isinstance(rec, dict):
        raise Refused(f'design record {line} is not a JSON object')
    missing = [k for k in ('design', 'version', 'agreed_by', 'agreed_at', 'where', 'recorded_by')
               if not (isinstance(rec.get(k), (str, int, float)) and not isinstance(rec.get(k), bool) and str(rec.get(k)).strip())]
    if missing:
        raise Refused(f'design record {line} has no value for: {", ".join(missing)}; fill them in')
    try:
        date.fromisoformat(str(rec['agreed_at']))
    except ValueError:
        raise Refused(f'design record {line}: agreed_at must be an ISO date such as 2026-12-31')
    if str(rec['agreed_by']).strip().lower() == str(rec['recorded_by']).strip().lower():
        raise Refused(f'design record {line}: whoever wrote the record also gave the yes; the owner, or the person the owner named for design, must agree it')
    design = str(rec['design']).strip()
    if design.startswith('https://'):
        return f'design {line} agreed by {str(rec["agreed_by"]).strip()} (link; its content is not checked)'
    if design.startswith('/') or '\\' in design or {'', '.', '..'} & set(design.split('/')):
        raise Refused(f'design record {line}: design must be a plain path inside the repository or an https link')
    try:
        data = regular_file(root, ref, design, f'design record {line}: the design')
    except NotAFile:
        raise
    except Refused:
        raise Refused(f'design record {line}: the design file {design} is not committed at {ref}; commit it, or give an https link')
    want = str(rec.get('design_sha256') or '').strip().lower()
    if not re.fullmatch(r'[0-9a-f]{64}', want):
        raise Refused(f'design record {line}: a design in the repository needs design_sha256, the sha256 of the committed file')
    if hashlib.sha256(data).hexdigest() != want:
        raise Refused(f'design record {line}: the design file {design} changed since it was agreed; get the new version agreed and update the record')
    return f'design {line} agreed by {str(rec["agreed_by"]).strip()}'


def plan_gate(root, ref, plan_text, is_signed=signed, low_tier_ok=True, design=False):
    note = design_gate(root, ref, plan_text) if design else None
    out = plan_gate_tier(root, ref, plan_text, is_signed, low_tier_ok)
    return f'{note}; {out}' if note else out


def plan_gate_tier(root, ref, plan_text, is_signed=signed, low_tier_ok=True):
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
    if plan:
        try:
            text = git(root, 'show', f'{head}:{plan}', raw=True)
        except Refused:
            text = b''                              # as before: T1 refuses a plan it cannot read below, T2 and T3 do not need one
        if MOCK_UP.search(text):
            raise Refused(f'plan {plan} says "Design: mock-up": a mock-up is never merged; get the design agreed and name its record in the plan')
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
    """The project's declared lists: {"builders": [...], "non_builders": [...]}, builders are types or names, non_builders are TYPES only. A missing,
    unreadable or malformed file raises; it is never read as 'nothing to check'."""
    try:
        data = json.loads(Path(path).read_text(encoding='utf-8'))
    except (OSError, ValueError) as exc:
        raise Refused(f'review gate settings {path} cannot be read ({type(exc).__name__})')
    if isinstance(data, dict) and 'design_gate' in data and not isinstance(data['design_gate'], bool):
        raise Refused(f'review gate settings {path}: "design_gate" must be true or false, not {json.dumps(data["design_gate"])[:40]}; '
                      f'a wrong value is never read as off')
    ok = isinstance(data, dict) and all(isinstance(data.get(k), list) and all(isinstance(x, str) and x.strip() for x in data[k])
                                        for k in ('builders', 'non_builders'))
    if not ok:
        raise Refused(f'review gate settings {path} must be a JSON object with the lists "builders" and "non_builders" of non-empty strings')
    out = {k: {x.strip().lower() for x in data[k]} for k in ('builders', 'non_builders')}
    out['design_gate'] = data.get('design_gate', False)
    return out


def is_builder(ids, pattern, settings):
    """The pattern or the builders list matches the type or the name (a name can only make an agent a builder)."""
    return any(re.search(pattern, i, re.I) for i in ids) or bool(settings and any(i.lower() in settings['builders'] for i in ids))


def read_starts(state):
    """Allowed starts recorded by the hook: [(session, name, type)]. Raises Refused when the file is unreadable or malformed;
    a missing file is an empty record. The file is only as trustworthy as the account that can write it."""
    if not state:
        return []
    try:
        text = Path(state).read_text(encoding='utf-8')
    except FileNotFoundError:
        return []
    except (OSError, ValueError) as exc:
        raise Refused(f'agent record {state} cannot be read ({type(exc).__name__})')
    out = []
    for line in text.split('\n'):
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except ValueError:
            r = None
        if not (isinstance(r, dict) and all(isinstance(r.get(k), str) and r[k] for k in ('session', 'name', 'type'))):
            raise Refused(f'agent record {state} is malformed')
        out.append((r['session'], r['name'], r['type']))
    return out


def record_start(state, session, name, typ):
    """Append one line (a single O_APPEND write, so two hooks at once cannot interleave). Failure is reported, never hidden:
    the next message to that agent then needs the plan check."""
    if not (state and session and name and typ):
        return
    line = (json.dumps({'session': session, 'name': name, 'type': typ}) + '\n').encode()
    try:
        Path(state).parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(state, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
        try:
            os.write(fd, line)
        finally:
            os.close(fd)
    except OSError as exc:
        print(f'review gate WARNING: could not record agent {name!r} in {state} ({type(exc).__name__}); messages to it will need the plan check',
              file=sys.stderr)


def record_confirmed(event, state):
    """PostToolUse: record a start only once the launch is confirmed. The hooks documentation says PostToolUse runs after a
    call succeeds and PostToolUseFailure after one fails, with the error text as the response; a response that is not a
    mapping reporting status completed or async_launched, or that carries an error, records nothing. Returns whether a line was written."""
    if not isinstance(event, dict) or event.get('tool_name') not in ('Agent', 'Task'):
        return False
    ti, resp, session = event.get('tool_input'), event.get('tool_response'), event.get('session_id')
    if not (isinstance(ti, dict) and isinstance(resp, dict) and isinstance(session, str) and session):
        return False
    if resp.get('error') or resp.get('is_error') or resp.get('status') not in ('completed', 'async_launched'):
        return False
    name, typ = ti.get('name'), ti.get('subagent_type')
    if not (isinstance(name, str) and name.strip() and isinstance(typ, str) and typ.strip()):
        return False
    record_start(state, session, name.strip(), typ.strip())
    return True


def exempt_message_target(target, session, settings, state):
    """True only when the target was started in this session, the name has exactly one recorded type in it, and that type is on
    non_builders. Anything unresolved, an id included, is False."""
    if not (settings and session and state):
        return False
    types = {t.lower() for s_, n, t in read_starts(state) if s_ == session and n.lower() == target.lower()}
    return len(types) == 1 and types <= settings['non_builders']          # exactly one type under this name, and it is listed


def hook(event, root, pattern, ref, is_signed=signed, settings=None, settings_error=None, state=None):
    """settings: the parsed lists, or None when the project declared none; settings_error: why a declared file could not be read;
    state: the file of confirmed starts (read only; the PostToolUse record step writes it). Only a TYPE on non_builders exempts a start; a name never exempts anything."""
    if not isinstance(event, dict) or not isinstance(event.get('tool_input'), dict):
        raise Refused('invalid hook event')
    ti, session = event['tool_input'], event.get('session_id')
    session = session if isinstance(session, str) else None
    is_start = event.get('tool_name') in ('Agent', 'Task')
    if is_start:
        typ, name, text = ti.get('subagent_type'), ti.get('name'), ti.get('prompt')
        ids = [str(i).strip() for i in (typ, name) if i is not None and str(i).strip()]
        typ = str(typ).strip() if typ is not None and str(typ).strip() else None
        what = 'agent'
    elif event.get('tool_name') == 'SendMessage':
        typ, name, text, what = None, None, ti.get('message'), 'message target'      # a name or an id; its type is not in the event
        ids = [str(ti.get('to')).strip()] if ti.get('to') is not None and str(ti.get('to')).strip() else []
    else:
        return None
    builder = is_builder(ids, pattern, settings)
    if is_start and not builder and settings and typ and typ.lower() in settings['non_builders']:
        return None
    if not is_start and not builder and settings and not settings_error:
        try:
            if ids and exempt_message_target(ids[0], session, settings, state):
                return None
        except Refused:
            pass                                    # an unreadable or malformed record never exempts: the plan check follows
    if not builder:
        label = f'{what} {" / ".join(map(repr, ids)) or "(no type and no name)"}'
        if settings_error:
            raise Refused(f'{label} cannot be told from a builder: {settings_error}')
        if settings is None:
            print(f'review gate WARNING: {label} is not checked: no builder lists are declared (--settings), so it cannot be told '
                  f'from a builder. Declare the project\'s builders and non-builders.', file=sys.stderr)
            return None
        if is_start:
            raise Refused(f'{label} has a type that is not on the non_builders list and matches no builder; list its TYPE under '
                          f'non_builders (a reviewer type of its own) or under builders. A name never exempts an agent')
        # a message to a target that was not started here under an exempt type is treated as a builder: the plan check follows
    m = re.search(r'(?m)^Plan:[ \t]*(\S+)[ \t]*$', text if isinstance(text, str) else '')
    if not m:
        raise Refused('no "Plan: PATH" line in the message to the implementer')
    base = Path(root).resolve(strict=True)
    path = (base / m.group(1)).resolve(strict=False)
    if base not in path.parents or not path.is_file():
        raise Refused(f'plan {m.group(1)} is not a file inside the project')
    if settings_error:                              # nobody can tell whether the design check is on: never read as off
        raise Refused(f'the settings cannot be used, so it is unknown whether the design check is on: {settings_error}')
    return plan_gate(base, ref, path.read_bytes(), is_signed, design=bool(settings and settings.get('design_gate') is True))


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
    p.add_argument('--record', action='store_true', help='PostToolUse hook: record a confirmed start (session, name, type) in --state')
    p.add_argument('--state', help='file of confirmed starts (session, name, type), read by --hook and written by --record, so a later message can be resolved')
    p.add_argument('--settings', help='JSON file listing the project\'s builders and non_builders (builders: types or names; non_builders: types only); with it, an agent on neither list is refused')
    a = p.parse_args(argv)
    try:
        if a.mode == 'builder' and a.record:
            record_confirmed(json.load(sys.stdin), a.state)
            out = None
        elif a.mode == 'builder' and a.hook:
            loaded, error = None, None
            if a.settings:
                try:
                    loaded = load_settings(a.settings)
                except Refused as exc:
                    error = str(exc)
            out = hook(json.load(sys.stdin), a.root, a.implementer_pattern, a.ref, settings=loaded, settings_error=error, state=a.state)
        elif a.mode == 'builder':
            switch = bool(a.settings) and load_settings(a.settings)['design_gate']
            out = plan_gate(a.root, a.ref, Path(a.plan).read_bytes(), design=switch)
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
