# Agent role assignment record

## Purpose

An agent role assignment record documents who (which agent runtime) fills a logical role, on what criteria, on what evidence, and who decided. It is the working artefact of route E06 (../ROUTES.md) and applies four rules: People recommends on qualification evidence, IT provisions identity, Executive decides within mandate, and accountable human roles are founder decisions. People owns the role register; IT owns the identity directory; the two are linked by principal ID.

The record exists to stop three failures: assigning a role to a runtime that cannot actually do it (for example a runtime whose connector reads only part of a list, given a check that needs every row); blaming an agent for a platform limit; and moving the goalposts during an improvement period. It does this by fixing the criteria before anyone looks at the evidence, separating platform limits from execution shortfalls, and recording a human or in-mandate decision on that evidence.

A previous holder of a role may become the reviewer of its successor's output. That uses existing knowledge, gives independent checking, and keeps the separation between doer and checker.

The record grants nothing. Authority comes from IT provisioning against the protected authority record; the new holder gets provisioned authority, never inherited authority.

## When to use (and when not)

Use it when:

- setting up the Executive function or any function's agent roles;
- a role is vacant, stalled or missing its criteria for a whole evidence window;
- a runtime's capability changes (new wake mode, lost connector, persistence change);
- moving a role between runtimes, including swaps with identical permissions.

Do not use it:

- for any human role or employment matter. That is People and a human decision, never an agent (../CORE_RULES.md rule 10);
- to let an agent assign or promote itself;
- to widen permissions without an owner decision and IT. A record for a permission-widening change is a proposal until both exist;
- to judge performance on criteria written after the evidence was seen.

## Inputs and evidence

| Input | Where it usually lives | Minimum useful amount |
|---|---|---|
| Role definition: outcomes, criteria, evidence window | People role register | Current revision |
| Required capabilities: wake mode, connectors, persistence, scopes | Role definition | Explicit list |
| Candidate runtime's verified capability | IT capability register (../DEPLOYMENT.md) | Verified, dated |
| Performance evidence | PM board, decision log, review records | The fixed window |
| Qualification evidence and People recommendation | People qualification record | One recommendation |
| Current holder's pending work, leases and identity | IT directory, PM board | Full list |
| Authority record for the role's permissions | Protected authority record | Revision |

## Template

### 1. Role and criteria (fixed before evidence is reviewed)

| Field | Value |
|---|---|
| Record ID | [RAR-YYYY-NNN] |
| Logical role | |
| Role register revision | |
| Outcomes the role must deliver | |
| Criteria and thresholds | [measurable, with denominator] |
| Evidence window | [start] to [end] |
| Criteria frozen on | [date, before the window's evidence is read] |
| Required capabilities | [wake mode EVENT / SCHEDULED / SESSION / HUMAN_ASSISTED; connectors; persistence; read and write scope] |
| Permissions class | [identical to current holder / widened / narrowed] |
| Accountable role? (People role register) | [yes / no; Unknown counts as yes] |

### 2. Trigger and diagnosis

| Field | Value |
|---|---|
| Trigger | [setup / vacancy / stall / missed criteria / capability change] |
| Evidence summary | [figures with source, as-of, denominator] |
| Diagnosis | [PLATFORM_LIMIT / EXECUTION_SHORTFALL / NOT_YET_KNOWN] |
| Reasoning | |

Platform limit: the runtime cannot do what the role requires. Fix the capability with IT or reassign; record no fault. Execution shortfall: the runtime can, but did not. Open an improvement period with criteria frozen at its start and interim cover; changing the criteria restarts the period.

### 3. Candidates

| Runtime (principal ID) | Verified capability match | Gaps | People recommendation | Cost per period |
|---|---|---|---|---|

### 4. Decision

| Field | Value |
|---|---|
| Decision | [assign / retain / reassign / improvement period / no change] |
| Decided by | [Executive Lead within mandate (role not accountable, identical permissions) / named human (accountable role) / owner plus IT (widened) / People and human (any human role)] |
| Authority reference | [AUTH-NNN] |
| Decision log ID | [DEC-YYYY-NNN] |
| Effective date | |
| DA challenge | [findings and disposition] |

### 5. Transition

| Step | Owner | Done (date) |
|---|---|---|
| Outgoing identity, leases and sessions revoked | IT | |
| Pending work reconciled and reassigned | Executive Lead | |
| New identity provisioned with role permissions only | IT | |
| Read-back of new scope and denial test | IT | |
| Previous holder's new role, if any (for example reviewer) | Executive Lead | |
| First output checked by reviewer | Reviewer | |
| Next review date | | |

Open decisions and next actions:

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. **Confirm the trigger and role** against the People role register. If the role is a human role, stop and route to People: that scope limit is not a missing prerequisite and the next step does not relax it.
2. **If prerequisites are missing.** If any of these is missing (a current role definition, approved criteria, a verified capability entry for a candidate runtime, the People qualification recommendation, the current holder's pending work list or the authority record revision), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the record, with the action, an owner and what it unblocks. Unverified capability is recorded as NOT_YET_KNOWN, never as a match. If no independent reviewer is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval: a missing approval blocks use, not drafting.
3. **Freeze criteria first.** Copy the current criteria into section 1 with today's date before reading the evidence window. If none exist, draft criteria marked PROPOSED and get them approved; do not read or assess the evidence window until they are approved and frozen.
4. **Gather evidence read-only** from the board, decision log, review records and IT capability register.
5. **Diagnose cause.** Compare required against verified capability. A mismatch is a platform limit; record no fault.
6. **List candidates** whose verified capability fits. Ask People for a qualification recommendation.
7. **Check accountability, then permissions.** Accountable role, or not known: a human decides and the Lead only proposes. Not accountable, with identical permissions: within the Lead's mandate. Widened: owner decision plus IT. Any human: People and a human.
8. **Challenge.** Send to the Devil's Advocate.
9. **Decide or queue.** Decide in-mandate cases and log them; otherwise queue one decision-ready item.
10. **Run the transition** with IT: revoke, reconcile, provision, read back. The new holder starts only after read-back.
11. **Use the previous holder well.** Where useful and independent, propose the previous holder as reviewer of the new holder's output.
12. **What the agent may do alone.** Draft criteria, gather evidence, diagnose, list candidates, decide identical-permission swaps of roles that are not accountable, on fixed criteria within mandate, reconcile pending work.
13. **What the agent may not do alone.** Appoint to an accountable role, assign or promote itself, change criteria during a window, widen any permission, provision or revoke identities (IT does), or touch any human role.
14. **Decisions that stay with the human owner.** Any change that widens permissions or autonomy; accountable roles; any human role or employment consequence (with People); disputes over a diagnosis.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Criteria were frozen and dated before the evidence window was assessed, or are marked PROPOSED and no evidence has been assessed against them.
- [ ] Criteria are measurable with a denominator.
- [ ] Required capabilities list wake mode, connectors, persistence and scope.
- [ ] Evidence figures have source, as-of and denominator.
- [ ] Diagnosis distinguishes platform limit from execution shortfall, with reasoning.
- [ ] No fault is recorded for a platform limit.
- [ ] The decider named matches the accountability and permissions class.
- [ ] No agent assigned itself.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] Criteria written for this record are approved before any assessment.
- [ ] People's recommendation is recorded.
- [ ] Devil's Advocate findings are recorded and closed or accepted by the decider.
- [ ] The decision is logged with its authority reference, by the decider that accountability and the permissions class require.
- [ ] Revocation, reconciliation, provisioning and read-back are all done, by IT where IT owns the step, before the new holder starts.
- [ ] A next review date is set.

## Worked example

*Fictional example. Fernhill and all roles, figures and references below are invented for illustration.*

### 1. Role and criteria

| Field | Value |
|---|---|
| Record ID | RAR-2026-007 |
| Logical role | Daily figures checker (Executive) |
| Role register revision | PRR-2026.3 |
| Outcomes | Every figure on the daily figures sheet checked against its source, with each difference listed |
| Criteria | Every figure checked against the complete source list in at least 95% of reports; each report states how many rows were read and how many the source holds; no wrong figure later found in a weekly sample that the checker had passed |
| Evidence window | 9 Nov to 27 Nov 2026 (15 business days) |
| Criteria frozen on | 6 Nov 2026 |
| Required capabilities | Reads every row of a list, whatever its length; SCHEDULED wake mode; read access to the four source lists; carries open differences forward; no write except difference notes |
| Permissions class | Identical to current holder |
| Accountable role? | No (People role register PRR-2026.3) |

### 2. Trigger and diagnosis

| Field | Value |
|---|---|
| Trigger | Missed criteria |
| Evidence | Complete on 8 of 15 reports (53%); the other seven covered a list of more than 100 rows. Row count stated in 4 of 15 (27%). On lists of up to 100 rows no wrong figure was passed (3 weekly samples) |
| Diagnosis | PLATFORM_LIMIT for the incomplete lists; EXECUTION_SHORTFALL for the missing row counts |
| Reasoning | The connector returns the first 100 rows and no error (probe P-A-03, three times). No instruction can change that, so it is no fault of the agent. The row count was possible, and four reports had it; the instruction was unclear and has been rewritten. An improvement period could fix the row counts but not the limit, so the role needs another runtime |

### 3. Candidates

| Runtime | Match | Gaps | People recommendation | Cost |
|---|---|---|---|---|
| Runtime A (current) | No: reads 100 rows at most | No verified way to read longer lists; the supplier's plan for a later version is not evidence | Consider for other work, after its own qualification | n/a |
| Runtime B | Yes: whole lists and SCHEDULED verified by IT, 24 Nov (IT capability register) | One wrong row count in three shadow reports | Recommend for a first period (qualification record PQR-2026-012) | Within existing envelope FIN-RES-014, Finance confirmed |

### 4. Decision

Reassign to Runtime B. Decided by the Executive Lead within mandate (role not accountable, identical permissions), AUTH-014, logged as DEC-2026-055 on 3 Dec 2026, after the founder's qualification decision (DEC-2026-056), effective 7 Dec 2026. DA challenge: "What if a list grows beyond what Runtime B was tested on?" The probe used 1,250 rows, and the longest real list so far had 340; each report now compares its count with the source's own total, so a short read shows at once. Closed.

### 5. Transition

| Step | Owner | Done (date) |
|---|---|---|
| Outgoing identity, leases and sessions revoked | IT | Runtime A's access to the source lists and its scheduled run revoked, 4 Dec 2026 |
| Pending work reconciled and reassigned | Executive Lead | One open difference moved to Runtime B with its source rows, 4 Dec 2026 |
| New identity provisioned with role permissions only | IT | Runtime B, 4 Dec 2026 |
| Read-back of new scope and denial test | IT | Passed (write to a source list refused), 4 Dec 2026 |
| Previous holder's new role | Executive Lead | None yet. Runtime A left the role and does not review it; drafting meeting notes is proposed, with its own qualification first |
| First output checked by reviewer | Shared independent reviewer agent | 7 Dec 2026: PASS |
| Next review date | Executive Lead | 4 Jan 2027 |

Honest gap: the qualification covers three days. Until the first evaluation period is complete, the finance and operations manager still checks one figure a day by hand.

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Review the first evaluation period (7 Dec 2026 to 1 Jan 2027), then decide whether the daily hand check can stop | Executive Lead, with the finance and operations manager | End of the hand check | OPEN, check 4 Jan 2027 |

## Common mistakes

- **Writing criteria after looking at performance.** Then the decision is a judgement wearing a measurement.
- **Calling a platform limit a performance problem.** The fix is capability or reassignment, with no fault.
- **Inherited authority.** The new holder must be provisioned, not handed the old credentials.
- **Starting the new holder before read-back.** Unverified scope is assumed scope.
- **Self-assignment.** An agent nominating itself for a role it then fills.
- **Treating a human role like an agent role.** Human roles go to People and a human.
- **Forgetting the previous holder.** Decide its next use, as a reviewer or in another role, or remove its access completely.
