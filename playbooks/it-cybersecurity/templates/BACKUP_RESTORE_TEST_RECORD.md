# Backup and restore test record

Executes route IT08 (backup, restore, continuity and recovery). Scope and recovery objectives come from [ASSET_AND_SAAS_REGISTER.md](ASSET_AND_SAAS_REGISTER.md); results feed the register's restore column, [CYBER_ESSENTIALS_READINESS.md](CYBER_ESSENTIALS_READINESS.md) and the recovery inject in [TABLETOP_EXERCISE_SCRIPT.md](TABLETOP_EXERCISE_SCRIPT.md). A real restore during an incident is coordinated through [SECURITY_INCIDENT_RUNBOOK.md](SECURITY_INCIDENT_RUNBOOK.md).

## Purpose

A backup is only a hope until a restore has been done from it, timed, checked for integrity and accepted by the system owner. This record proves four things per system: the backup exists and is protected from the identities it protects against; a restore works within the owner's recovery objectives; the restored data is correct; and old authority (tokens, approvals, schedules, accounts) did not come back with the data.

Restoring old authority is the subtle failure. A restored configuration or database can contain revoked tokens, retired accounts, stale approvals or paused schedules. The rule is "restore data, never old authority" (CORE_RULES rule 12).

## When to use (and when not)

Use it:

- quarterly for each tier-one system, and at least yearly for every system with a recovery objective;
- after a change to backup tooling, retention, encryption, hosting provider or account structure;
- after a real restore, to record what happened in the same format.

Do not use it:

- to restore into production as a "test". A drill restores into an isolated environment; a production restore is I3 with exact human authority;
- to prove backups from a configuration screen. "Backups enabled" is not evidence of recovery;
- for systems where the supplier holds the only copy and offers no restore test. Record that as an exception and a supplier question (IT09).

## Inputs and evidence

| Input | Source |
|---|---|
| System, tier, owner, recovery objectives (time to recover, acceptable data loss) | Asset register; security owner decision |
| Backup job history and retention | Backup console, read-only |
| Who can delete or change backups | Backup store access list, read back from the provider |
| Isolated restore target | Approved test environment, with data classification controls matching production |
| Integrity checks | Owner-defined: row counts, checksums, application smoke test, sample records |
| Current revocation list and policy epoch | Control records |

## Template

### 1. Test header

| Field | Entry |
|---|---|
| Test ID, date, system (asset ID) | |
| System owner (accepts the result) | |
| Restore operator (human or SUPERVISED exact) | |
| Recorder (agent) and verifier (separate identity) | |
| Recovery objectives: time to recover; acceptable data loss | |
| Backup selected (ID, timestamp, type) | |
| Restore target (isolated environment reference) | |

### 2. Protection checks (before the restore)

| # | Check | Result | Evidence |
|---|---|---|---|
| P1 | Backup is immutable, or held in a separate account or under an identity the protected system cannot reach | | |
| P2 | Identities that can delete or shorten retention listed; none are agent identities or production service identities | | |
| P3 | Backups encrypted; key held outside the protected system's reach | | |
| P4 | Last successful job time within acceptable data loss | | |
| P5 | Alerting on failed jobs reaches a human | | |
| P6 | The restore is run with access that current, named operators hold today, read back on the test date; no retired account, departed person's credential or undocumented admin path is used | | |

### 3. Restore steps and timing

| Step | Planned | Started | Finished | Notes |
|---|---|---|---|---|
| Authority confirmed (drill approval reference) | | | | |
| Backup located and access obtained | | | | |
| Restore started | | | | |
| Restore completed | | | | |
| Integrity checks completed | | | | |
| Owner acceptance | | | | |
| Total elapsed against recovery objective | | | | |

### 4. Integrity checks

| Check | Expected | Observed | Pass |
|---|---|---|---|

### 5. Authority not restored

| # | Check | Result |
|---|---|---|
| A1 | Restored configuration contains no credential that is valid today, or all were invalidated by current revocations | |
| A2 | Accounts and identities retired since the backup date are disabled in the restored copy | |
| A3 | Schedules and automations in the restored copy are paused until checked afresh | |
| A4 | Approvals and leases from before the backup are not honoured | |
| A5 | Current policy epoch and revocation list applied before anything resumes | |

### 6. Result

| Field | Entry |
|---|---|
| Verdict | Pass, pass with gaps, fail |
| Time to recover achieved; data loss achieved | |
| Gaps and fixes (owner, due) | |
| Restored copy disposed of (time, method) | |
| Accepted by system owner and date | |

### 7. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. **Plan.** Draft the test header from the register and confirm the isolated target with the system owner. Get the drill approved (restores, even to test environments, touch real data).
2. **If prerequisites are missing.** If any of these is missing (owner-set recovery objectives, the drill approval, an isolated restore target, owner-defined integrity checks, read access to the backup console and access list, the current revocation list, or a separate verifier), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or evidence: a missing approval blocks use, not drafting. A backup whose restore is Unknown is reported as restore not proven, never as backed up, and no restore starts on an assumed approval or target.
3. **Check protection.** Read back backup access lists and job history. Flag any agent or production identity that can delete backups as a SEV3 finding at least.
4. **Support the restore.** The restore operator runs it; the agent records timings and observations.
5. **Check integrity.** Run the owner's checks; record expected against observed.
6. **Check authority.** Confirm A1 to A5 with the verifier. Any valid old credential found is a suspected exposure (IT07).
7. **Close.** Owner accepts or rejects; the restored copy is disposed of; the register's restore column is updated with the date and verdict.

**What the agent may do alone.** Plan, read backup logs and access lists within its scope, record timings and results, run read-only integrity checks on the isolated copy if granted, draft findings.

**What the agent may not do alone.** Start a restore into production or any shared environment; change backup retention, schedules or who can delete backups; delete backups or the restored copy outside the agreed disposal step; re-enable restored accounts, schedules or tokens; set or change recovery objectives (owner decision); grant itself access to the backup store.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does. Here "used" means the result is relied on: the register's restore column is updated only after every gate closes.

### Draft quality (a first draft must pass these)

- [ ] Recovery objectives are the owner's recorded decision, or Unknown with the owner asked; never assumed.
- [ ] The plan names an isolated restore target and the backup selected.
- [ ] Integrity checks are defined, with expected results, before the restore.
- [ ] Every protection check (P1 to P6) has a result read back from the provider with its date, or "unknown"; backup deletion rights are listed from the provider.
- [ ] Measured times and data loss are recorded as measured; anything not measured says "not measured", never an estimate.
- [ ] Gaps have owners and dates; an untested system is reported as "unknown", not "backed up".
- [ ] No secret, token or key value appears in the record.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] The drill approval reference is recorded and the restore ran into the isolated target.
- [ ] Elapsed time and data loss were measured, not estimated.
- [ ] Integrity results are recorded against the checks defined beforehand.
- [ ] A1 to A5 were checked with the verifier; no old authority is active.
- [ ] Backup deletion rights exclude agent and production identities, read back from the provider.
- [ ] Restore ran under current permissions (P6); a restore that needed access nobody holds today is a fail, not a pass with gaps.
- [ ] The restored copy was disposed of, and the system owner accepted the result.

## Worked example

*Fictional example. Fernhill Software Ltd and every detail below are invented for illustration.*

**RT-2026-Q4-01, Thursday 12 November 2026, production database.** Owner: CTO. Restore operator: engineer 1, supervised by the CTO. Recorder: IT pooled specialist. Verifier: shared independent reviewer. Objectives: recover within 4 hours; data loss no more than 15 minutes. Backup: nightly export of 11 November 23:00 from the separate backup account, plus point-in-time recovery to 12 November 09:00 tested separately. Target: isolated restore project with no network route to production.

**Protection.** P1 pass: nightly export lands in a separate backup account; production identities have write-only access to it. P2 pass: two humans (CTO, IT partner) can delete; no agent or production identity; access list read back 12 November 09:00. P3 pass. P4 pass: last export 23:00, point-in-time within 5 minutes. P5 fail: failed-job alerts go to the CTO's email only; no second human receives them. P6 pass: engineer 1 restored with the access they hold today, read back from the backup account on 12 November; no retired account or undocumented admin path used.

**Timings.** Authority 09:05 (drill approval DR-2026-04). Export located 09:12. Restore started 09:20, completed 10:47. Integrity checks 10:47 to 11:25. Owner acceptance 11:40. Elapsed 2 hours 35 minutes, within the 4-hour objective.

**Integrity** (checks defined by the CTO on 10 November, before the restore). Row counts on 12 core tables matched the export manifest. Customer count 903 against 903 in the export. Application smoke test against the restored copy: sign in with a test account, open the schedule, create and cancel a job: pass. Ten sample records compared with the export by the verifier: pass.

**Authority.** A1: restored settings table held two integration tokens; both revoked since September, confirmed revoked in each provider's token administration page by the CTO, not by using them. A2: the JML log showed no identities retired between the backup and the test; the restore project had no sign-in route from the identity provider, so restored application accounts could not be used. The plan notes that a later restore (after engineer 3 leaves on 27 November) must disable that account in the restored copy before use. A3: two scheduled email jobs paused by default in the restore project. A4 and A5 pass.

**Result.** Pass with gaps. Time to recover: 2 hours 35 minutes, measured. Data loss: the export alone would have lost the 10 hours of changes since 23:00, outside the 15-minute objective; the objective rests on point-in-time recovery, measured at 4 minutes in its separate test (PT-2026-Q4-01, same day). Restored project deleted 12:10 by the CTO. Accepted by the CTO 11:40, 12 November 2026. Register updated after acceptance.

**Honest gap.** The 15-minute data loss objective was only shown for the database. The file store (customer job photos) has daily snapshots, so its real data loss could be up to a day; the owner either changes the objective for that store or funds more frequent snapshots.

**Open decisions and next actions.**

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Add a second human recipient for failed-job alerts (P5) | CTO | P5 pass | OPEN, due 4 Dec 2026 |
| 2 | Test point-in-time recovery for the file store | CTO | Restore evidence for the file store | OPEN, due 31 Mar 2027 |
| 3 | Change the file store's data loss objective or fund more frequent snapshots | CTO | An honest objective for the file store | OPEN |
| 4 | Disable engineer 3's account in any restored copy made after 27 November | Restore operator of the next test | A2 on later restores | OPEN |

## Common mistakes

- **"Backups are on" as evidence.** Only a timed, checked restore counts.
- **Restoring into production to test.** That turns a drill into an incident.
- **Agents or production able to delete backups.** Ransomware and mistakes both use that path.
- **Bringing back old authority.** Old tokens, accounts and schedules return quietly with restored data.
- **Testing the easy system only.** The tier-one system with the awkward restore is the one that matters.
- **No integrity check.** A restore that completes is not a restore that is correct.
