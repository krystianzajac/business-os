# Master playbook v1.2.0-rc.1

Template: MASTER_PLAYBOOK v1

## Scope

Organisation-wide digital infrastructure and security for any industry or size: assets and software, identity and access for people and agents, secrets, endpoints, SaaS and cloud, networks, patching and vulnerabilities, logging and agent observability, backup and continuity, cyber incidents, supplier and model-provider security, data classification and retention, access-controlled knowledge search, the agent runtime (scheduler, watchdog, failover, cost), office and endpoint standards, the internal service desk, tools help and security awareness, and system assurance with a yearly IT plan.

Complements Coding: Coding owns project-level delivery gates, code review and release; IT owns the organisation baseline those gates rely on (identities, repository protection settings, CI runner trust, secret custody). IT never duplicates a delivery gate.

Optional modules: M1 host reboot (off), M2 phishing simulation and awareness, M3 security operations at scale, M4 data platform and specialist data engineering. Non-goals: a security certification, a compliance attestation, a SIEM product, a replacement identity provider, legal breach determination, physical security, product security engineering (Engineering owns it) or any claim of complete prevention.

Writing for people. For anything another person will read, follow the [copywriting recipe](../../recipes/copywriting/RECIPE.md); your brand book wins where they differ.

## Roles

| Role | Owns | Cannot do |
|---|---|---|
| Human security owner | Risk appetite, reserved decisions ([CORE_RULES.md](CORE_RULES.md) rule 7), incident disclosure decision with Legal, exceptions | Approve their own access expansion |
| Credential owner (human) | Holds issuer and signing custody, approves issuance policy changes, provisions and revokes identities | Be the requester or the verifier for the same identity |
| IT Lead (agent) | Prioritises exposure, incidents and BAU; orchestrates specialists; proposes autonomy changes with evidence | Issue credentials to itself, or be the sole verifier |
| Specialists (pooled agents) | Inventory, access review, patch and vulnerability analysis, log triage, backup checks, supplier review. Read and draft by default | Act except through qualified routes |
| Containment executor | A separate identity holding only the standing containment allowlist (revoke IT-issued agent tokens, pause routes, isolate agent hosts) | Grant or widen anything |
| Verifier | Fresh context and separate identity for consequential changes; checks frozen intent against independent read-back (provider audit log, identity provider, actual denial) | Execute |
| Incident commander and deputy | Named humans or a human-supervised role per XFI-02; coordinate | Override protected authority |
| Data steward (shared) | Classification scheme, retention schedule, knowledge-search access rules | Decide access to records: record owners decide access to their records |
| Devil's advocate | Challenges anything the team does, where a challenge is warranted | Approve or edit the work, or hold up sound work |

Small business: one IT Lead agent with pooled specialists, the founder or a named person as security owner, a separate person (or contracted provider) as credential owner and incident deputy, a shared independent verifier. If only one human exists, they can't be both requester and approver for their own expansion; hold expansion or use a contracted second party. Large business: add M3, per-entity pods and an on-call rota, still one identity directory and one incident record.

In this function the Devil's Advocate row reads: "Challenges access designs, isolation claims, containment plans and drift; protected direct route to the security owner when the Lead is implicated."

## Risk, authority and modes

| Local class | Shared class | Examples |
|---|---|---|
| I0 | INTERNAL_LOW | Inventory reads, drafts, dashboards from existing logs |
| I1 | ROUTINE_BOUNDED | Renewing an existing agent token at same scope, routine patch on a tested ring, standing containment allowlist |
| I2 | NEW_OR_CHANGED | New agent role scope, new monitoring rule, new SaaS connection with read scope |
| I3 | CONSEQUENTIAL | Any permission expansion, human account changes, production config, restores, destructive operations, incident disclosure input, sensitive data access, issuer changes |
| I4 | PROHIBITED | Self-grant, credential reuse or fallback, unauthorised testing, disabling audit, cross-entity access, vendor terms bypass |

Unknown, compound or aggregate risk takes the stricter class. A "read-only" change that alters who can write is I3. Autonomy (L0 to L3) is per route and earned; modes are DISABLED/SHADOW, SUPERVISED, CONTROLLED_AUTONOMOUS, HUMAN_EXECUTED. Lightweight L2 (common §2.2) is allowed only for I1 renewal at unchanged scope and inventory sync, never for issuance, expansion, containment beyond the allowlist, restores or destructive work.

Every route starts DISABLED/SHADOW. Who decides: I3 needs exact human authority, and the reserved decisions in [CORE_RULES.md](CORE_RULES.md) rule 7 stay with the human security owner and the credential owner. I4 is never allowed. Limits that the owner must choose are named fields in the private copy of [CONFIG.example.json](CONFIG.example.json), for example `max_token_lifetime_minutes`, `max_actions_per_hour`, `tier1_rto_minutes` and `tier1_rpo_minutes`. This playbook suggests no value for them.

## GOALS, LOOPS and GRAPHS

### The sequence

The Executive sets approved outcomes and limits -> the Lead turns them into GOALS and exception-driven LOOPS -> specialists plan GRAPHS -> the devil's advocate challenges material plans -> the verifier checks the frozen plan and result -> an authorised executor or person acts -> the result is read back from its source -> it is reconciled with the functions it affects -> the Lead measures, learns and adjusts the GOALS.

In this function the human security owner sets approved outcomes and limits. The IT Lead turns them into GOALS and LOOPS, and specialists plan GRAPHS. The Devil's Advocate challenges access designs, isolation claims, containment plans and drift. The verifier checks the frozen intent against independent read-back. An authorised executor acts: the credential owner, the containment executor inside its allowlist, or a person. The result is read back from the provider audit log, the identity provider or an actual denial, and is reconciled with People, Legal, Finance, Quality, Operations and Customer experience through the interfaces in [CONTROL_AND_INTERFACES.md](CONTROL_AND_INTERFACES.md). What proves a result is that independent read-back, never the preparer's word.

**Capture before closing.** Before the Lead closes a piece of work, it asks: did we invent a process that is ours and hard to copy, such as a hardening recipe, a recovery runbook or a monitoring rule? If so, the agent drafts an entry for the [Intangible Assets Register](https://github.com/krystianzajac/business-os/blob/main/templates/intangible-assets-register/INTANGIBLE_ASSETS_REGISTER.md) and the owner approves it. Legal checks the protection of each entry, and Finance reviews the cost-to-rebuild figures every quarter. The register is private. Its contents never go in a public repository.

### GOALS

Each GOAL records: approved outcome, owner, measure, baseline, target, deadline, limits it must not break, budget and review date.

GOALS (examples, fictional): every agent runtime on its own attributable identity by a date; restore drill passes for all tier-one systems; access drift below the owner's tolerance.

Fictional example of one GOAL record. Approved outcome: every agent runtime on its own attributable identity. Owner: the IT Lead, approved by the human security owner. Measure: identity attribution, from the scorecard below. Baseline: Unknown, to be measured by the identity census in the first week (date: the end of that week). Target and deadline: set by the owner once the baseline exists. Limits it must not break: no shared or human credential is used on the way, and no scope widens. Budget: set by the owner. Review date: weekly. GOAL records live on the existing board.

### LOOPS

Each LOOP records: owner, trigger, last success, next due, time and cost limit, number of attempts, who hears about a missed run, and the fallback.

| Loop | Trigger | What it checks | Result and who gets it | Automated, or NOT AUTOMATED and who starts it |
|---|---|---|---|---|
| Identity events | Identity event (joiner, mover, leaver, agent onboard or retire) | IT02 or IT03 within owner SLA; leaver and agent retirement revocation verified by actual denial | The closed access record with the denial evidence, to People | NOT AUTOMATED: the IT Lead starts it by hand until a tested scheduler exists |
| Credential expiry | Credential expiry window | Renew at same scope only; anything else is an I3 request | Renewal recorded on the existing board; a request beyond that goes to the credential owner | NOT AUTOMATED: the IT Lead starts it by hand until a tested scheduler exists |
| Daily checks | Daily | Service desk requests, alert triage, failed backups, missed loops, watchdog health, cost against cap, new critical advisories | Exceptions to the IT Lead; a missed run to the security owner | NOT AUTOMATED: the IT Lead starts it by hand until a tested scheduler exists |
| Weekly review | Weekly | Patch ring progress, vulnerability ageing, open exceptions, drift against last approved access baseline, decision queue | Weekly digest to the security owner | NOT AUTOMATED: the IT Lead starts it by hand until a tested scheduler exists |
| Monthly review | Monthly | Access review sample, supplier and SaaS changes, repository and CI protection sweep, cost review, network and admin rights check, licence check, service desk repeats | Findings and exceptions to the IT Lead's decision queue | NOT AUTOMATED: the IT Lead starts it by hand until a tested scheduler exists |
| Quarterly drills | Quarterly | Restore drill, revocation drill, incident tabletop, recovery objective review, canary negative tests, office and endpoint baseline, system assurance for tier one, one awareness topic | Drill and exercise records on the existing board; gaps to the security owner | NOT AUTOMATED: the IT Lead starts it by hand until a tested scheduler exists |
| Yearly plan | Yearly | Penetration test with retest, bug bounty decision, device refresh plan, one-year IT plan for the budget calendar | A costed one-year plan to the owner | NOT AUTOMATED: the IT Lead starts it by hand until a tested scheduler exists |

### BAU cadence (suggested; configure real triggers)

LOOPS have an actual trigger, owner, last success, next due, bounds and escalation. The table above is the suggested cadence from this playbook; configure real triggers.

### GRAPHS

Each step records: owner, what must come first, how it is accepted, deadline, limits, number of attempts and next action. Steps live on the existing board.

GRAPHS live on the existing board.

Main graph for this function: request or trigger -> identify entity, environment, system of record and owner -> check your effective identity, current policy epoch, revocations and authority -> prepare with evidence pointers -> challenge early if novel or consequential -> freeze the exact change -> independent verification for I3 -> authorised dispatch -> independent read-back (provider audit log, identity provider, actual denial) -> record, monitor, learn. If evidence is missing, the item is held with an owner and a due date. A blocked step holds only the steps that depend on it.

### First-week setup

1. **Goals.** The Lead proposes one to three GOALS from the owner's approved outcomes. The owner approves them. Done when each has an owner, a measure, and a baseline or a date to measure one.
2. **Loops.** The Lead sets up every loop in the table above. For each automated loop, run it once on time and once as a missed run, and check that the right person hears about the miss. Mark every other loop NOT AUTOMATED and name who starts it.
3. **Graphs.** Specialists put one GRAPH for each goal on the existing board. Done when every step has an owner and a way to accept it, and no step waits on itself.
4. **Dry run.** Take one real item through the whole sequence in SHADOW, with the challenge, the check and the read-back. Change nothing outside the workspace.
5. **Review.** The Lead shows the owner the goals, the loop states, the board and the dry run. The owner decides what may start.

This function starts with the identity attribution goal. The first loops to set up are the daily and the weekly loops in the table above, and every loop that has no tested scheduler is marked NOT AUTOMATED with the IT Lead as the person who starts it. For the dry run, take one agent runtime from the identity census through the sequence in SHADOW, as a read-only check of its identity under IT03, with the challenge, the check and the read-back.

## Priorities and decision queue

Priority: active incident and confirmed exposure, then expiring credentials and critical patches, then BAU, then improvement. One decision queue with options, recommendation, cost of delay, deadline and evidence; incidents use the protected urgent path, not the queue. A blocked item doesn't stop unrelated safe work. Silence is never consent.

## Safe action protocol

Applies to any action that changes something outside the workspace, such as issuing, renewing or revoking a credential, changing access, a containment action, a restore or a patch. For each action:

1. Freeze the exact change: actor, identity, resource, permission set, lifetime and policy epoch.
2. Confirm authority and limits: exact human approval or a standing mandate, as set out in the mode table in [CONTROL_AND_INTERFACES.md](CONTROL_AND_INTERFACES.md). The requester is not the approver.
3. Reserve what the action uses: native cost caps and any spend reservation from Finance, and one writer for the task.
4. Check again just before acting: effective identity, current policy epoch and revocation list.
5. Act once, through the authorised dispatch.
6. Read back from an independent source: the provider audit log, the identity provider or an actual denial.
7. Reconcile with the functions affected, record, and close.

While a result is unknown, the item is held and reconciled, and nothing is retried blindly. The approval stays consumed and the authority stays as it was until the read-back is known. A review PASS is not an execution credential.

## Measures

| Measure | Formula and source | What it must not hide |
|---|---|---|
| Identity attribution | Agent runtimes with their own attributable identity / all agent runtimes; shared identities listed by name of role, not hidden. Window: set with the baseline | Shared identities, which are listed by name of role and not hidden |
| Access drift | Effective permissions beyond approved baseline / total grants, from the identity provider, not agent reports. Window: set with the baseline | Drift that agents did not report: the figure comes from the identity provider. It is compared with the last approved baseline, not the previous request |
| Revocation latency | Time from decision to first verified denial, per provider; measured in drills and real events. Window: set with the baseline | A revocation with no observed denial, which does not count as done |
| Time to detect, contain, recover | From first signal to commander notified, to containment verified, to service restored with read-back; report false-positive containments and their cost alongside. Window: set with the baseline | False-positive containments and their cost, which are reported alongside (the measure that shows harm) |
| Patch and vulnerability exposure | Exploitable criticals open past owner SLA, weighted by exposure; not scan counts. Window: set with the baseline | Scan counts, which are not the measure |
| Backup recovery success | Successful restores with integrity check / attempted drills; untested backups count as unknown. Window: set with the baseline | Untested backups, which count as unknown |
| Protection coverage | Repositories and environments with verified protection / in-scope total. Window: set with the baseline | Protection that was not read back, which counts as missing |
| Availability and missed loops | Service availability against target; loops overdue / scheduled. Window: set with the baseline | A missed run, which is always reported |
| Cost and human load | Infrastructure and agent cost per accepted outcome, human interruption minutes, approval latency. Window: set with the baseline | A cost fall bought with more exposure: read it together with the measures above |

### Baseline, promotion and lessons

Balanced scorecard (baseline first). Take the baseline before setting a target, and show an unknown as Unknown.

Promotion: the Lead proposes scope-specific autonomy with clean representative cycles, negative tests, caps, expiry and rollback; the security owner decides. Suspend on incidents, drift or failed controls. Lessons go to the existing incident or issue record with root cause, smallest enforceable fix, test and owner.

## Weekly self-improvement retro

- **Failure signals:** access not removed on time; credentials that expired unnoticed; failed or untested backups; controls reported as on but found off; incidents and near misses.
- **Metric:** accounts and agent identities still live past their agreed removal time.

### Shared rule and recipe

Hold one every week under the shared core rule `core/WEEKLY_RETRO.md`, with the shared recipe `weekly-retro`. Both are proposed separately. This duty starts when they are approved; the links and the rule's SHA-256 are added here then.
