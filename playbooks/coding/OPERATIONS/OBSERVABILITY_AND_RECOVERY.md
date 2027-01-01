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

**Build reports from an allow-list.** A user's text leaves in more than the message. An error or performance report holds only what the list names, such as the error type, your own error code and your own code's stack lines. The list covers every route: exception text, file names in stack lines, addresses with their search terms, envelope headers, labels in performance spans and print output during start. Your own error code has a field of its own, or the cleaning removes it with the text around it. Prove it on the bytes that leave the device, not on the object before sending: raise a synthetic error that holds a made-up name and a made-up address in each of those places and capture what is sent; it holds neither, and your error code is still there.

**The app starts without its monitoring.** The start neither waits for monitoring nor depends on it: the set-up has a limit of a few seconds, and its failure is caught and never stops the start. Reports made before monitoring is ready are kept, pass the same allow-list and are sent when it is ready. Prove it: hold the set-up pending with its timeout clock stopped; the app starts and a user action works. Make a report that holds the made-up name and address, then let the set-up finish: the report arrives, without them. In a second run, move the clock past the limit with the set-up still held: it is given up and the app works on. In a third, make the set-up fail: the app starts and a user action works.

## 4. Backups and recovery

Define per data class and service owner: assets covered (database, files, object storage, configuration, encryption keys, IaC and critical third-party exports), RPO, RTO, frequency, retention, legal holds, sovereignty, encryption, recovery credential custody and restoration owner. Backups must be outside the production agent's deletion authority and outside the same failure domain; immutability/retention lock for high-impact systems. Separate backup credentials, with write-only or limited scopes where possible. A replica, snapshot in the same compromised account or automated backup status is not proof of recoverability. Include recoverable application versions and secrets re-provisioning; no plaintext secrets in archives.

Test isolated restoration using fresh credentials; measure actual RPO/RTO and data consistency, permission/tenant isolation, application function and integrity hashes; preserve a **dated restore proof**. Exercise poisoned/deleted data, compromised agent, unavailable primary provider and lost privileged credential. Alert on failed, stale, unexpectedly small or unverified backups. A backup job that skipped its real step (its configuration or access was missing) and ended green counts as failed: a monitor, and any report that a backup works, reads the file made, its age and its size from the store, not the job's colour. When deleting customer data, distinguish live deletion from expiry of backup copies: maintain suppression/tombstone safeguards during restore and a documented deletion/retention timetable consistent with legal obligations.

## 5. Minimum evidence before production

- Named accountable owner, affected data/services and threat/incident profile.
- Test evidence for audit events, independent audit custody, traceable application error, delivered alert, backup isolation and successful restore with measured recovery.
- Retention/redaction and vendor access/transfer inventory, including AI/agent logs and observability providers.
- Independent source of evidence (provider control plane / protected CI / security destination), link in existing board or assurance map, with last-verified and next-test dates.
- Runbook for failure of observability itself, incident response, key rotation, backup restoration and emergency agent revocation. The key-rotation runbook lists every consumer of the credential (the main app, each server-side relay, scheduled jobs), probes each one after the change and records a dated result for each; the rotation is not complete while any probe is missing or failed; see `BOOTSTRAP/SERVICE_ACCESS.md`.

Do not allow automatic deployment to advance when the product's mandatory assurance is missing. **Reference probe:** `CONTROL/scripts/operational_assurance_probe.py` validates an evidence record, not external enforcement or whether the evidence is genuine. See `FORMS/OPERATIONAL_ASSURANCE_RECORD.json`.

### Silent integration failures

A relay or function can fail on every call while page-load checks stay green, so these checks are separate from uptime.

- **Probe relay error rates:** the routine health check reads production relay or function logs daily (counts only) and reports the share of non-2xx answers per relay over the last 24 hours. A relay whose recent calls all failed raises a flag that reaches the owner's summary. Page-load uptime checks do not see this. Prove it by running the same collector and summary path against an isolated staging window, not production events: an all-failed window raises the alert, a mixed window reports the right rate, and an idle relay is listed as unproven.
- **Treat silence as unknown:** a relay with no calls in the team's chosen period is reported as "unproven", listed apart from healthy ones, and given a synthetic send outside production. That send does not prove the production key, and the report says so. The team sets the period; 7 days is only a starting point.
- **Pin what the provider manages:** record the versions and function hashes that a provider runs for you (runtime, managed library, deployed function). When one changes without a release of ours, run the hosted proof again for whatever depends on it. Keep a short list of the behaviours you rely on for each such service. A new version opens a task: compare the two versions for each behaviour on the list, from the source where it is published and otherwise from the release notes, and run a small probe on the test environment before you accept the new version there or anywhere else. If the provider has already changed the live environment, run the probe on the test environment at once and treat a failure as an incident. Test: remove one behaviour in a test copy; the probe fails.
- **A live fix is done when the source has it:** a change made directly on a running system stays open, with an owner and the status "live, not yet in the source", until the scripts or configuration that would rebuild that system contain it. Prove it: rebuild from the source, or compare the rebuilt setting with the live one. A serious finding that waits for a decision stays on the open list until someone decides.

## 6. Owner alerts use fixed wording

An automatic alert to the owner is a fixed sentence filled in only with counts, times and names from a fixed list: "3 tasks are overdue. Open the board." Text that an agent chose, or that came from a task title, a message, a file or a log, never goes into it, because the owner trusts the sender and the text may carry someone else's instruction. The details stay on the board. An agent that writes to the owner does so under its own name, never through the alert sender.

Prove it: put an instruction and a link into a task title, let the alert fire, and see neither in the message.

## 7. Watchers that do not hide alerts

To silence a known alert, split combined alerts first and drop only the exact known one, and only until the expiry date written beside it. A filter that drops the whole line also drops the new alert beside it. Use only steps that pass each line on at once; some tools hold output back until a buffer fills. This filter does both:

```sh
python3 -u -c 'import sys
import datetime
def live(until):
    try: return datetime.date.today() <= datetime.date.fromisoformat(until)
    except ValueError: return False
muted = {}
for arg in sys.argv[1:]:
    text, _, until = arg.rpartition("|")
    muted[text] = until
for line in iter(sys.stdin.readline, ""):
    for alert in line.split(";"):
        a = alert.strip()
        if a and not (a in muted and live(muted[a])): print(a)' "disk low: cache|2027-03-31"
```

An entry is `alert text|YYYY-MM-DD`; keep its reason beside it in the list. An entry with no readable date mutes nothing. Prove it whenever the filter changes: while a known alert is active, plant a new one on the same line and see it arrive within one cycle; with the expiry date set to yesterday, see the known alert return too.

Never mute a whole class of alert. Mute one item only, with a reason and an expiry date; it returns when the date passes. A routine health command never filters lines out: it prints a count for every flag type, zero included. A flag that is unchanged across checks is shown with its age and names its action, and "nothing changed" is not a report while an action flag is open. A monitor that retries retries only a 502, 503 or 504, states the number of attempts in its message and never overwrites its baseline; only a person changes the baseline.

## 8. Databases

Section 4 covers backup and restore.

- **Changes.** Every schema change is a reviewed migration in the repository, tried first on a copy with realistic size and invented data. Add, then move, then remove, in separate releases, so the previous release still runs. Adding a row lock first lists every writer that changes several rows and gives them one lock order. Record how long it locks and how to go back; a step that cannot be undone needs the owner and a fresh, restored backup.
- **A rule the server starts to enforce, or an answer it changes.** A constraint, trigger, row rule or validation that narrows what the server accepts is switched on only after the rollout note lists every consumer that counts or requires the thing it narrows (clients, jobs, reports, other servers) and names the first client version that really knows the rule, checked in that version's code or by running it. "Wait for version N" is written only once N has been checked. Test: the note holds the consumer list and that version; a test runs the oldest client still supported against the changed server and every step it needs still works; if it does not, the rule stays off. A cleaner status or error code is the same kind of change. Before it is made, the real client code of each shipped version still in use runs against a fake that gives the new answer, for a direct action and for one waiting in a queue; a table has one row for each version and one column for each answer, old and new, and says what the person is told and whether the client stops trying. "Retries without end" or "told nothing" in any cell rejects the change.
- **Access.** The application, migrations, people and agents use separate accounts with least privilege. Agents read production only where the mandate says so. Personal access is named, time-limited and logged. Each database that holds personal data records who read or changed it; the probe is a read you make yourself and then find in the log.
- **Health.** Watch and alert on free space, connections, slow queries, replication delay, failed backups and long locks. The owner sets the limits.
- **Routine.** Monthly: unused access, growth against the scale plan, slow queries, version support. Findings go to the normal board.

## 9. On call

Only where someone has promised a response time.

The owner decides the hours covered, the response time, who is on the rota, and pay and rest. Then: one named person and one named back-up for every covered hour; only alerts that need a person now may page; no answer in the agreed time moves to the back-up; the handover lists what is open. Test the page end to end before relying on it and monthly after that, logged as a drill. An agent may gather evidence and run an approved rollback; it is never the only one on call.
