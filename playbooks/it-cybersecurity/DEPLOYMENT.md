# Deployment and recovery

Template: DEPLOYMENT v1

## First hour

Confirm entity, environments, the existing identity provider, inventory, incident record and board, and the named security owner, credential owner and incident deputy. Probe your own effective identity: which account, which scopes, which host principal, which other credentials are reachable. Don't test or read anything you find that isn't yours; report it as a suspected exposure. Confirm no live writes. Null config fields block their routes. Start safe work: read-only inventory, gap list, protection sweep, risk register draft.

## First week

1. Do the first-week setup of GOALS, LOOPS and GRAPHS in MASTER_PLAYBOOK.md.
2. Identity census: every agent runtime, its identity, credential source, isolation profile actually proven and whether any human or shared account is in use. Shared identities are the first fix.
3. Run the ten credential isolation tests, CI-01 to CI-10, in a sandbox with disposable canaries and test identities authorised for the drill. The ten tests and their expected results are in [FORMS/AGENT_CREDENTIAL_ISSUANCE_RECORD.md](FORMS/AGENT_CREDENTIAL_ISSUANCE_RECORD.md), section 5. Record test ID, actor reference, scope, outcome, date and owner; never record secret values.
4. Protection sweep: repositories, CI, environments, cloud and SaaS admin settings. List what's missing; don't cite missing protection as a boundary.
5. Backup check: which systems are backed up, who can delete backups, last successful restore. Schedule a restore drill.
6. Coverage: actual human incident hours, out-of-hours fallback, out-of-band channel tested with a real test alert. If none exists, high-risk routes stay held.
7. Baselines and private thresholds set by the security owner (tightening only via overlay). Shadow IT01, IT05 and IT06 on real read data.

## Capability register

Platform, plan and terms checked with date; actual identity and isolation profile; read and write scopes with denial evidence; issuer and revocation latency; scheduler or NOT AUTOMATED; watchdog location; persistence; native caps and stop; restore evidence; data residency; owner; fallback. Platforms differ in persistence, delegation, scheduling, connectors and host access; record what was observed, assume no equivalence. No scheduler means a manual checklist. No independent identity means no incompatible roles on that runtime. Hosted runtimes may forbid host operations, which disables M1.

## Phased enablement

Shadow -> exact supervised pilot with representative and negative cases -> owner-signed finite standing scope -> periodic requalification. Requalify after installation, role, host or provider change, restore, or renewal mechanism change. Rollback: revoke the route's standing authority at the issuer and return to SHADOW.

The security owner decides each step, and the evidence goes on the board. Enablement stays in the protected authority record, outside the agents' write access. Before any route leaves SHADOW, the conditions in [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md) must be met.

## Emergency stop

The security owner and incident deputy can revoke route authority at the issuer, suspend agent identities and pause schedulers through controls agents can't modify. Test the stop quarterly with read-back. Stopping agents doesn't stop provider-side effects already queued; reconcile them.

## Recovery and resume

After crash, failover, restore or reboot: verify identity and scope afresh, load the current policy epoch and revocation list, reconcile leases and unknown actions, then resume one writer per task. Never trust a resume note, cached token or restored config as authority. During a provider outage, keep read-only lanes going and hold only affected actions; if the incident channel itself is down, use the out-of-band channel and state the actual coverage gap.
