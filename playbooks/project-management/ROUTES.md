# Routes

Template: ROUTES v1

## Rules for every route

Every route defaults shadow; record handoff envelope, source revision, side effects, risk, evidence, authority, acceptance criteria, next owner, SLA, stop and compensating action. Apply DEPLOYMENT.md before live write; board updates may send messages, trigger purchase, dispatch or release.

## Route index

| ID | Route | Owner | Starting mode | Recipes | Forms |
|---|---|---|---|---|---|
| PM01 | Intake/charter | PM Lead | SHADOW | [brief-and-scope](../../recipes/brief-and-scope/RECIPE.md) | [project charter](FORMS/PROJECT_CHARTER.md), [RAID log](FORMS/RAID_LOG.md) |
| PM02 | Backlog grooming | PM Lead | SHADOW | [weekly-grooming](../../recipes/weekly-grooming/RECIPE.md) | none |
| PM03 | Plan/reserve | Planner and controller (the PM Lead in a small team) | SHADOW | none | [plan and milestone tracker](FORMS/PLAN_AND_MILESTONE_TRACKER.md), [capacity and WIP board rules](FORMS/CAPACITY_AND_WIP_BOARD_RULES.md), [dependency map](FORMS/DEPENDENCY_MAP.md) |
| PM04 | Monitor/unblock | PM Lead | SHADOW | none | [weekly status report](FORMS/WEEKLY_STATUS_REPORT.md), [RAID log](FORMS/RAID_LOG.md), [dependency map](FORMS/DEPENDENCY_MAP.md), [project decision log](FORMS/PROJECT_DECISION_LOG.md) |
| PM05 | Change/rebaseline | PM Lead | SHADOW | none | [change request](FORMS/CHANGE_REQUEST.md), [project decision log](FORMS/PROJECT_DECISION_LOG.md) |
| PM06 | Accept/handover | PM Lead | SHADOW | none | [closure and handover record](FORMS/CLOSURE_AND_HANDOVER.md) |
| PM07 | Customer delivery | PM Lead | SHADOW | none | [customer delivery pack](FORMS/CUSTOMER_DELIVERY_PACK.md), [RAID log](FORMS/RAID_LOG.md) |
| PM08 | Portfolio | PM Lead | SHADOW | none | [capacity and WIP board rules](FORMS/CAPACITY_AND_WIP_BOARD_RULES.md), [weekly status report](FORMS/WEEKLY_STATUS_REPORT.md), [dependency map](FORMS/DEPENDENCY_MAP.md) |
| PM09 | Close/benefits | PM Lead | SHADOW | none | [closure and handover record](FORMS/CLOSURE_AND_HANDOVER.md), [lessons learned record](FORMS/LESSONS_LEARNED.md) |
| PM10 | Incident/recover | PM Lead | SHADOW | [durable-memory-and-resume](../../recipes/durable-memory-and-resume/RECIPE.md) | [RAID log](FORMS/RAID_LOG.md), [lessons learned record](FORMS/LESSONS_LEARNED.md) |

## Routes

Each route has a trigger and the work, then what counts as accepted, what stops it and the next owner. Forms execute the routes; they grant no authority and change no rule here (index in [FORMS/README.md](FORMS/README.md)). Every route starts in SHADOW.

### PM01 Intake/charter

**Trigger and work.** Sponsor request; link goal, outcome, business case/options incl. do nothing, benefits, scope/exclusions, constraints, cost estimate, acceptance owner, tests; assess overlap

**Acceptance, stop and next owner.** Sponsor ratifies charter; Executive priority; Finance exposure and affected owner feasibility. Missing owner/evidence proposed, no promise

Forms: [project charter](FORMS/PROJECT_CHARTER.md); [RAID log](FORMS/RAID_LOG.md) (seeded assumptions).

### PM02 Backlog grooming

**Trigger and work.** Method for every function (common v0.2 §10, capture first). Weekly by default; whoever prepares it, person or agent, makes one page: new and waiting items in their author's words, possible duplicates grouped for the owner to decide on, cost, value and what each would displace. The weekly order is decided with the recipe [weekly-grooming](../../recipes/weekly-grooming/RECIPE.md); PM02 adds to it merging the duplicates the owner says are one, and what happens after a decision (a next goes to PM01, and an item not decided stays on the next page)

**Acceptance, stop and next owner.** Owner marks each next, later, drop or leave open, with the reason for drop, and says which duplicates to merge; next goes to Intake/charter; nothing expires silently, and an item not decided stays on the next page

Forms: none; the owner decides on the one page described in the trigger and work above.

### PM03 Plan/reserve

**Trigger and work.** Approved charter; graph, cycles, critical path, uncertainty, resource owner confirms skill/window/amount; atomic or demonstrated serial exclusive reservation

**Acceptance, stop and next owner.** Confirm ID/expiry and prerequisites before ready; conflict/expiry blocked; seek alternate sequence; no PM assertion of capacity

Forms: [plan and milestone tracker](FORMS/PLAN_AND_MILESTONE_TRACKER.md); [capacity and WIP board rules](FORMS/CAPACITY_AND_WIP_BOARD_RULES.md); [dependency map](FORMS/DEPENDENCY_MAP.md).

### PM04 Monitor/unblock

**Trigger and work.** Event or sweep, check evidence, overdue, hidden blockers, orphan, forecast drift, dependencies, negotiate sequence inside mandate

**Acceptance, stop and next owner.** Record next owner/due/evidence; escalate missing response; no green default; no unapproved external reminder

Forms: [weekly status report](FORMS/WEEKLY_STATUS_REPORT.md); [RAID log](FORMS/RAID_LOG.md); [dependency map](FORMS/DEPENDENCY_MAP.md); [project decision log](FORMS/PROJECT_DECISION_LOG.md).

### PM05 Change/rebaseline

**Trigger and work.** Freeze old/new intent, impact on acceptance, benefits, cost, contract, safety, release, other projects; material DA

**Acceptance, stop and next owner.** Sponsor/Executive baseline decision, actual domain approvals separately; preserve original, invalidate stale approvals, recheck capacity; no implicit spending

Forms: [change request](FORMS/CHANGE_REQUEST.md); [project decision log](FORMS/PROJECT_DECISION_LOG.md).

### PM06 Accept/handover

**Trigger and work.** Exact artifact/revision and evidence against original agreed criteria, independent check, recipient readiness

**Acceptance, stop and next owner.** Reject/repair/reverify or verified with required acknowledgement and domain sign-off -> completed. Ack not resolution; hold blocks acceptance

Forms: [closure and handover record](FORMS/CLOSURE_AND_HANDOVER.md) (acceptance evidence and handover rows).

### PM07 Customer delivery

**Trigger and work.** Project for a paying customer or with an outside partner; link Operations O08 survey, permits, site-ready and proof records; role-based views; project measures; customer report; emergency contacts and decision tree; who pays for damage and delay, from the contract; delivery people ready

**Acceptance, stop and next owner.** Gates met before people travel; views tested before sharing; relationship owner approves report and recipients (XFI-06); Legal confirms clauses. Danger stops work at once and goes to the safety and incident owners; unknown clause or contact blocks the affected work; no PM send or payment promise

Forms: [customer delivery pack](FORMS/CUSTOMER_DELIVERY_PACK.md); [RAID log](FORMS/RAID_LOG.md).

### PM08 Portfolio

**Trigger and work.** New project/weekly/overload; compare cumulative planned and actual allocation incl BAU, incident cover and scarce reviewers/approvers against the last approved baseline (XFI-04); risk, confidence, benefit and Finance exposure. Now needs approved commitment and capacity, Next planned, Later conditional

**Acceptance, stop and next owner.** Executive resolves trade-offs beyond mandate as one explicit displacement decision; no silent rebaseline; ordinary in-mandate work needs no fresh approval; resource owner reallocates; preserve cancelled/blocked history

Forms: [capacity and WIP board rules](FORMS/CAPACITY_AND_WIP_BOARD_RULES.md); portfolio roll-up in [weekly status report](FORMS/WEEKLY_STATUS_REPORT.md); [dependency map](FORMS/DEPENDENCY_MAP.md) function view; Executive's decision memo and log for displacement.

### PM09 Close/benefits

**Trigger and work.** Evidence, assigned residual issues and partial delivery visible, contractual/financial closure via owners, assets/support handover, reconciled release of unused capacity

**Acceptance, stop and next owner.** Sponsor accepts closure, cannot waive protected gates; benefits owner/window remains active, report delivery separately; PM closure is administrative, not delivery, billing eligibility, resolution or settlement (XFI-03); reopen material escaped issue

Forms: [closure and handover record](FORMS/CLOSURE_AND_HANDOVER.md); [lessons learned record](FORMS/LESSONS_LEARNED.md).

### PM10 Incident/recover

**Trigger and work.** Safety/security/quality concern, outage, unknown write, revoked policy

**Acceptance, stop and next owner.** Stop affected actions, preserve evidence, actual owner/direct escalation, reconcile current policy, state and reservations; resume only cleared safe nodes. Quality owns holds (XFI-02): stale, conflicting or missing hold source blocks affected nodes; qualified lift needs fresh ready checks, never automatic replay

Forms: [RAID log](FORMS/RAID_LOG.md) (issue pointer to the owning incident or hold record); [lessons learned record](FORMS/LESSONS_LEARNED.md).

## Optional modules

Optional modules: software links Product criteria and Engineering protected release; hardware links verification/traceability/Quality; installations link site readiness, access, qualified sign-off, inventory, customer acceptance, no automatic dispatch, with External Project Delivery or named qualified owner executing per XFI-07; client implementation links Legal scope, relationship owner and CX support; campaigns link GTM claims/audience/budget/results, no PM send authority; transformation links adoption, data migration, People and IT. Complex programme earned value only with reliable baseline and Finance actuals. Regulated work qualified human boundaries and jurisdiction determined on installation.
