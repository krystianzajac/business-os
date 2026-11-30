# Operational assurance: audit, logs, errors and recovery

**Scope:** apply proportional controls to systems, agents and CI. These are production assurances, not instructions to install five new vendors. Extend existing telemetry, incident and backup tooling where it meets the tests. Classify affected features T1 where access control, evidence integrity, personal data, production security or destructive recovery is at stake. Owner chooses and documents retention by data class and legal needs: no universal retention number is safe.

## 1. Audit trail: who did what, to which resource, when, and under whose authority

Record material access to sensitive/customer data, admin and privilege changes, impersonation, secrets/key access events where available, changes to security and tenancy policy, production deploy/rollback, data export/deletion, backup restore, incident actions, and autonomous agent actions that mutate code, CI, infrastructure or customer state. Capture at least UTC time, actor and actor *type* (human/service/agent), attributable principal and job/session, action, target identifier, tenant/environment, outcome, request/correlation ID and trusted source. Include authority/approval and before/after *safe metadata* for material changes; never store passwords, tokens, full payloads or personal records in the audit event. Use an allow-list of fields with pseudonymous identifiers where viable.

Audit entries require access restricted independently of the agent or application writer; forward to separately controlled storage where consequence warrants it, with append-only/immutable retention when feasible, tested deletion-denial, clock synchronisation, integrity/retention monitoring and documented access/export procedure. A repository log written by an autonomous agent is not an independent audit trail. Sensitive events must be confirmed from a trusted provider or destination, not just asserted by the agent. Retain lawful access/erasure exceptions and manage personal data in audit events per privacy schedule.

**Prove:** run an unauthorised cross-tenant access, privilege change, production release and agent destructive attempt in a safe test environment; verify expected success/failure events, actor attribution, correlation, redaction, tamper resistance and alarm receipt. A missing audit event for a critical mutation is a release blocker.

## 2. System/application logs and operational signals

Structured UTC logs should provide severity, service, build/version, environment, trace/correlation ID, event name and safe dimensions; capture errors, lifecycle, dependency failures, auth denials and resource pressure. Ensure redaction by default in HTTP handlers, SDKs, agent transcripts, CI, queues, third-party APM and crash reports. Sample noisy success logs; never silently sample security events. Secure transport and segregated access; log storage/retention ceilings and access reviews; watch collection freshness, dropped events and clock drift. Prefer central collection for multi-instance production systems, with a deliberately documented small-project alternative.

**Prove:** inject an application error and a dependency outage; correlate an alert with the corresponding traces; simulate collector outage and confirm an independent missing-telemetry alert; run a canary-secret/PII leakage test without using real customer data.

## 3. Error reporting and incident ownership

Capture handled and unhandled exceptions, crashes, background job failures and failed critical workflows with fingerprint, severity, affected release/tenant count (minimised), first/last seen, owning team, ticket reference and alert delivery evidence. Group duplicates but do not mask first occurrence of new regressions. Define severity and thresholds based on user impact, including a zero-tolerance route for security, payment integrity, data loss and tenant isolation; paging goes to a human-controlled route independent of the agent. Record acknowledgement, mitigation, rollback/recovery and closure with regression test, release SHA and post-deploy read-back. Avoid reporting raw request bodies or secrets to SaaS vendors without an approved processor/transfer assessment.

**Prove:** fresh release introduces an exception; it produces a distinct event and on-call notification, is triaged, rolled back if needed, and validated closed. Monitor alert delivery itself; a dashboard without a recipient is not an incident response process.

## 4. Backups and recovery

Define per data class and service owner: assets covered (database, files, object storage, configuration, encryption keys, IaC and critical third-party exports), RPO, RTO, frequency, retention, legal holds, sovereignty, encryption, recovery credential custody and restoration owner. Backups must be outside the production agent's deletion authority and outside the same failure domain; immutability/retention lock for high-impact systems. Separate backup credentials, with write-only or limited scopes where possible. A replica, snapshot in the same compromised account or automated backup status is not proof of recoverability. Include recoverable application versions and secrets re-provisioning; no plaintext secrets in archives.

Test isolated restoration using fresh credentials; measure actual RPO/RTO and data consistency, permission/tenant isolation, application function and integrity hashes; preserve a **dated restore proof**. Exercise poisoned/deleted data, compromised agent, unavailable primary provider and lost privileged credential. Alert on failed, stale, unexpectedly small or unverified backups. When deleting customer data, distinguish live deletion from expiry of backup copies: maintain suppression/tombstone safeguards during restore and a documented deletion/retention timetable consistent with legal obligations.

## 5. Minimum evidence before production

- Named accountable owner, affected data/services and threat/incident profile.
- Test evidence for audit events, independent audit custody, traceable application error, delivered alert, backup isolation and successful restore with measured recovery.
- Retention/redaction and vendor access/transfer inventory, including AI/agent logs and observability providers.
- Independent source of evidence (provider control plane / protected CI / security destination), link in existing board or assurance map, with last-verified and next-test dates.
- Runbook for failure of observability itself, incident response, key rotation, backup restoration and emergency agent revocation.

Do not allow automatic deployment to advance when the product's mandatory assurance is missing. **Reference probe:** `CONTROL/scripts/operational_assurance_probe.py` validates an evidence record, not external enforcement or whether the evidence is genuine. See `TEMPLATES/OPERATIONAL_ASSURANCE_RECORD.json`.
