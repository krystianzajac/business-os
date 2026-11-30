#!/usr/bin/env python3
"""Read-only metered-spend snapshot checker. NOT a billing collector or hard cap.

Policy must come from a trusted, protected location. Snapshot must be produced
by a billing/run-count adapter, not by the agent whose spending is monitored.
Exit 0 = CLEAR, 1 = ALERT, 2 = ERROR/unreliable data. Never interpret an
ERROR, missing service or missing billing access as zero spend.
"""
import argparse
from datetime import datetime, timezone
import json
import math
import re
from pathlib import Path
import sys


def iso(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('missing timestamp')
    try:
        parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
    except ValueError as exc:
        raise ValueError('invalid ISO-8601 timestamp') from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError('timestamps require timezone')
    return parsed.astimezone(timezone.utc)


def money(value, field, positive=False):
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0 or (positive and value <= 0):
        raise ValueError(f'{field} must be a finite {"positive" if positive else "nonnegative"} number')
    return float(value)


def count(value, field, positive=False):
    if type(value) is not int or value < 0 or (positive and value == 0):
        raise ValueError(f'{field} must be a {"positive" if positive else "nonnegative"} integer')
    return value


def nonblank(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f'{field} must be a non-empty string')
    return value


def service_map(items, field):
    if not isinstance(items, list):
        raise ValueError(f'{field} must be a list')
    result = {}
    for item in items:
        if not isinstance(item, dict):
            raise ValueError(f'{field} entries must be objects')
        sid = nonblank(item.get('id'), f'{field} id')
        if sid in result:
            raise ValueError(f'duplicate service {sid} in {field}')
        result[sid] = item
    return result


def evaluate(policy, snapshot, now):
    if not isinstance(policy, dict) or not isinstance(snapshot, dict):
        raise ValueError('policy and snapshot must be JSON objects')
    if not isinstance(now, datetime) or now.tzinfo is None:
        raise ValueError('now must be timezone-aware')
    now = now.astimezone(timezone.utc)
    project = nonblank(policy.get('project'), 'policy.project')
    currency = nonblank(policy.get('currency'), 'policy.currency')
    if not re.fullmatch(r'[A-Z]{3}', currency):
        raise ValueError('currency must be a three-letter ISO currency code')
    if snapshot.get('project') != project or snapshot.get('currency') != currency:
        raise ValueError('snapshot project/currency does not match protected policy')

    start = iso(snapshot.get('cycle_start'))
    end = iso(snapshot.get('cycle_end'))
    captured = iso(snapshot.get('captured_at'))
    if not start < end or not start <= now < end:
        raise ValueError('invalid billing cycle or now outside billing cycle')
    if captured > now:
        raise ValueError('snapshot is from the future')
    max_age = money(policy.get('max_snapshot_age_hours'), 'max_snapshot_age_hours', positive=True)
    max_lag = money(policy.get('max_billing_lag_hours'), 'max_billing_lag_hours', positive=True)
    if policy.get('inventory_attested') is not True:
        raise ValueError('protected metered-service inventory has not been explicitly attested')
    pservices = service_map(policy.get('services'), 'policy.services')
    sservices = service_map(snapshot.get('services'), 'snapshot.services')
    if set(pservices) != set(sservices):
        raise ValueError('observed services differ from protected inventory: missing or unexpected service')

    alerts = []
    forecasts = {}
    if (now - captured).total_seconds() > max_age * 3600:
        alerts.append({'kind': 'SPEND_SNAPSHOT_STALE', 'id': project})
    for sid, p in pservices.items():
        s = sservices[sid]
        approved = money(p.get('approved_cycle_cap'), 'approved_cycle_cap')
        max_weekly = count(p.get('max_weekly_runs'), 'max_weekly_runs')
        max_unit = money(p.get('max_estimated_cost_per_run'), 'max_estimated_cost_per_run')
        spike_factor = money(p.get('run_spike_factor'), 'run_spike_factor', positive=True)
        warning_at = money(p.get('warning_fraction'), 'warning_fraction', positive=True)
        if warning_at >= 1 or spike_factor <= 1:
            raise ValueError('warning_fraction must be below 1 and run_spike_factor above 1')
        if type(p.get('hard_stop_required')) is not bool:
            raise ValueError('hard_stop_required must be boolean')
        spent = money(s.get('billed_spend_to_date'), 'billed_spend_to_date')
        unit_cost = money(s.get('estimated_gross_cost_per_run'), 'estimated_gross_cost_per_run')
        recent = count(s.get('runs_last_7d'), 'runs_last_7d')
        prior = count(s.get('runs_previous_7d'), 'runs_previous_7d')
        billed_at = iso(s.get('billing_observed_at'))
        if billed_at > captured or billed_at < start:
            raise ValueError('billing observation is outside cycle / after capture')
        if type(s.get('hard_stop_verified')) is not bool:
            raise ValueError('hard_stop_verified must be boolean')
        nonblank(s.get('billing_source'), 'billing_source')
        nonblank(s.get('rate_source'), 'rate_source')
        if recent > 0 and unit_cost == 0 and max_unit > 0:
            raise ValueError('metered runs have no positive gross cost estimate')
        if (now - billed_at).total_seconds() > max_lag * 3600:
            alerts.append({'kind': 'BILLING_DATA_STALE', 'id': sid})
        if p['hard_stop_required'] and not s['hard_stop_verified']:
            alerts.append({'kind': 'HARD_CAP_UNVERIFIED', 'id': sid})
        if recent > max_weekly:
            alerts.append({'kind': 'WEEKLY_RUN_LIMIT', 'id': sid})
        if unit_cost > max_unit:
            alerts.append({'kind': 'COST_PER_RUN_LIMIT', 'id': sid})
        if recent >= 10 and recent > max(1, prior) * spike_factor:
            alerts.append({'kind': 'RUN_RATE_SPIKE', 'id': sid})
        # Conservative forecast using gross/list-price run cost, not an
        # allowance-adjusted marginal price that might currently be zero.
        # Billing allowance may reduce actual charges. Do not enforce a hard
        # stop using this estimate alone; the provider's budget owns the cap.
        remaining_days = (end - now).total_seconds() / 86400
        forecast = spent + remaining_days * (recent / 7.0) * unit_cost
        forecasts[sid] = round(forecast, 2)
        if spent > approved or (approved == 0 and spent > 0):
            alerts.append({'kind': 'SPEND_CAP_EXCEEDED', 'id': sid})
        elif approved > 0 and spent >= approved * warning_at:
            alerts.append({'kind': 'SPEND_APPROACHING_CAP', 'id': sid})
        if forecast > approved or (approved == 0 and forecast > 0):
            alerts.append({'kind': 'FORECAST_CAP_EXCEEDED', 'id': sid})
        elif approved > 0 and forecast >= approved * warning_at:
            alerts.append({'kind': 'FORECAST_APPROACHING_CAP', 'id': sid})
    return alerts, forecasts


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--policy', required=True, help='trusted owner-controlled cost policy')
    ap.add_argument('--snapshot', required=True, help='provider-adapter generated billing and workflow data')
    ap.add_argument('--now', default=datetime.now(timezone.utc).isoformat())
    args = ap.parse_args(argv)
    try:
        p = json.loads(Path(args.policy).read_text())
        s = json.loads(Path(args.snapshot).read_text())
        alerts, forecast = evaluate(p, s, iso(args.now))
    except (OSError, ValueError, TypeError, KeyError, json.JSONDecodeError) as exc:
        print(json.dumps({'result': 'ERROR', 'reason': str(exc), 'self_attested_only': True}), file=sys.stderr)
        return 2
    print(json.dumps({'result': 'ALERT' if alerts else 'CLEAR',
                      'alerts': alerts, 'forecast_spend': forecast, 'currency': p['currency'],
                      'self_attested_only': True,
                      'warning': 'A supplied snapshot is not authenticated billing evidence or a provider-level cap.'}, indent=2))
    return 1 if alerts else 0


if __name__ == '__main__':
    sys.exit(main())
