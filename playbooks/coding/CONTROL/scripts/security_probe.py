#!/usr/bin/env python3
"""Self-attested security snapshot health checker. NOT a scanner, scheduler or trusted gate."""
import argparse
from datetime import datetime, timezone, timedelta
import json
from pathlib import Path
import re
import sys

MODES = {'pr', 'scheduled'}
SHA = re.compile(r'^[0-9a-f]{40}(?:[0-9a-f]{24})?$')

def instant(s):
    if not isinstance(s, str) or not s:
        raise ValueError('timestamp missing')
    try:
        d = datetime.fromisoformat(s.replace('Z', '+00:00'))
    except ValueError as exc:
        raise ValueError('invalid timestamp') from exc
    if d.tzinfo is None:
        raise ValueError('timestamp must have timezone')
    return d.astimezone(timezone.utc)

def evaluate(policy, snapshot, mode, *, expected_revision=None, now=None):
    now = now or datetime.now(timezone.utc)
    if now.tzinfo is None:
        raise ValueError('now must be timezone-aware')
    now = now.astimezone(timezone.utc)
    if mode not in {'pr', 'scheduled', 'all'}:
        raise ValueError('unsupported mode')
    if not isinstance(policy, dict) or policy.get('schema_version') != 1:
        raise ValueError('invalid protected policy schema')
    if not isinstance(snapshot, dict) or snapshot.get('schema_version') != 1:
        raise ValueError('invalid snapshot schema')
    proj = policy.get('project_id')
    if not isinstance(proj, str) or not proj.strip() or proj != snapshot.get('project_id'):
        raise ValueError('project ID missing/mismatched')
    checks = policy.get('checks')
    data = snapshot.get('checks')
    if not isinstance(checks, list) or not checks or not isinstance(data, dict):
        raise ValueError('policy checks and snapshot checks required')
    ids=set()
    selected=[]
    for check in checks:
        if not isinstance(check, dict):
            raise ValueError('policy check not an object')
        name=check.get('id')
        cmode=check.get('mode')
        max_age=check.get('max_age_hours')
        if (not isinstance(name,str) or not re.fullmatch(r'[a-z][a-z0-9-]{2,63}',name)
                or name in ids or cmode not in MODES or isinstance(max_age,bool)
                or not isinstance(max_age,(int,float)) or not 0 < max_age <= 24*31):
            raise ValueError('bad/duplicate security policy check')
        ids.add(name)
        if mode in (cmode, 'all'):
            selected.append(check)
    # A protected monitor policy must account for both changing code and newly
    # disclosed vulnerabilities after deployment. Its actual coverage remains
    # an external, independently verified project responsibility.
    if not {'pr', 'scheduled'}.issubset({item['mode'] for item in checks}):
        raise ValueError('security policy needs both PR and scheduled checks')
    if not selected:
        raise ValueError('selected mode has no required security checks')
    if mode in ('pr', 'all'):
        if not isinstance(expected_revision, str) or not SHA.fullmatch(expected_revision):
            raise ValueError('PR security scan needs exact 40/64-character Git revision')
    alerts=[]
    for item in selected:
        name=item['id']
        record=data.get(name)
        if not isinstance(record,dict):
            alerts.append({'check':name,'reason':'MISSING_SCAN'})
            continue
        status=record.get('status')
        if status not in {'pass','fail','error','skipped'}:
            alerts.append({'check':name,'reason':'INVALID_STATUS'})
        completed=record.get('completed_at')
        try:
            when=instant(completed)
            if when>now+timedelta(minutes=5):
                alerts.append({'check':name,'reason':'FUTURE_TIMESTAMP'})
            elif now-when>timedelta(hours=item['max_age_hours']):
                alerts.append({'check':name,'reason':'STALE_SCAN'})
        except ValueError:
            alerts.append({'check':name,'reason':'INVALID_TIMESTAMP'})
        report=record.get('report_ref')
        if not isinstance(report,str) or not report.strip() or any(s in report.upper() for s in ('TODO','CHANGE_ME','TBD')):
            alerts.append({'check':name,'reason':'NO_REPORT_EVIDENCE'})
        revision=record.get('revision')
        if not isinstance(revision,str) or not revision.strip():
            alerts.append({'check':name,'reason':'MISSING_REVISION_OR_INVENTORY'})
        if item['mode']=='pr' and revision!=expected_revision:
            alerts.append({'check':name,'reason':'WRONG_REVISION'})
        findings=record.get('blocking_findings')
        if isinstance(findings,bool) or not isinstance(findings,int) or findings<0:
            alerts.append({'check':name,'reason':'MISSING_FINDING_COUNT'})
        elif findings>0:
            alerts.append({'check':name,'reason':'UNRESOLVED_BLOCKING_FINDINGS'})
        if status != 'pass':
            alerts.append({'check':name,'reason':'SCAN_NOT_PASSING'})
    return {'status':'ALERT' if alerts else 'CLEAR_SELF_ATTESTED',
            'self_attested_only':True,'mode':mode,'alerts':alerts,
            'warning':'Checks supplied snapshot fields, not scanner execution, data provenance, policy authenticity or release authority.'}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('policy',type=Path)
    p.add_argument('snapshot',type=Path)
    p.add_argument('--mode',choices=('pr','scheduled','all'),required=True)
    p.add_argument('--revision',default=None)
    a=p.parse_args(argv)
    try:
        policy=json.loads(a.policy.read_text(encoding='utf-8'))
        snapshot=json.loads(a.snapshot.read_text(encoding='utf-8'))
        result=evaluate(policy,snapshot,a.mode,expected_revision=a.revision)
    except (OSError,json.JSONDecodeError,ValueError,TypeError) as exc:
        print(json.dumps({'status':'ERROR','error':str(exc),'self_attested_only':True}))
        return 2
    print(json.dumps(result,indent=2))
    return 1 if result['alerts'] else 0

if __name__=='__main__':
    sys.exit(main())
