# Routes and interfaces
Every route defaults shadow; record handoff envelope, source revision, side effects, risk, evidence, authority, acceptance criteria, next owner, SLA, stop and compensating action. Apply DEPLOYMENT.md before live write; board updates may send messages, trigger purchase, dispatch or release.
| Route | Trigger and work | Acceptance, stop and next owner |
|---|---|---|
| Intake/charter | Sponsor request; link goal, outcome, business case/options incl. do nothing, benefits, scope/exclusions, constraints, cost estimate, acceptance owner, tests; assess overlap | Sponsor ratifies charter; Executive priority; Finance exposure and affected owner feasibility. Missing owner/evidence proposed, no promise |
| Backlog grooming | Method for every function (common v0.2 §10, capture first). Weekly by default; whoever prepares it, person or agent, makes one page: new and waiting items in their author's words, duplicates merged, cost, value and what each would displace | Owner marks each do, later, merge or drop, with the reason for drop; do goes to Intake/charter; nothing expires silently, and an item not decided stays on the next page |
| Plan/reserve | Approved charter; graph, cycles, critical path, uncertainty, resource owner confirms skill/window/amount; atomic or demonstrated serial exclusive reservation | Confirm ID/expiry and prerequisites before ready; conflict/expiry blocked; seek alternate sequence; no PM assertion of capacity |
| Monitor/unblock | Event or sweep, check evidence, overdue, hidden blockers, orphan, forecast drift, dependencies, negotiate sequence inside mandate | Record next owner/due/evidence; escalate missing response; no green default; no unapproved external reminder |
| Change/rebaseline | Freeze old/new intent, impact on acceptance, benefits, cost, contract, safety, release, other projects; material DA | Sponsor/Executive baseline decision, actual domain approvals separately; preserve original, invalidate stale approvals, recheck capacity; no implicit spending |
| Accept/handover | Exact artifact/revision and evidence against original agreed criteria, independent check, recipient readiness | Reject/repair/reverify or verified with required acknowledgement and domain sign-off -> completed. Ack not resolution; hold blocks acceptance |
| Customer delivery | Project for a paying customer or with an outside partner; link Operations O08 survey, permits, site-ready and proof records; role-based views; project measures; customer report; emergency contacts and decision tree; who pays for damage and delay, from the contract; delivery people ready | Gates met before people travel; views tested before sharing; relationship owner approves report and recipients (XFI-06); Legal confirms clauses. Danger stops work at once and goes to the safety and incident owners; unknown clause or contact blocks the affected work; no PM send or payment promise |
| Portfolio | New project/weekly/overload; compare cumulative planned and actual allocation incl BAU, incident cover and scarce reviewers/approvers against the last approved baseline (XFI-04); risk, confidence, benefit and Finance exposure. Now needs approved commitment and capacity, Next planned, Later conditional | Executive resolves trade-offs beyond mandate as one explicit displacement decision; no silent rebaseline; ordinary in-mandate work needs no fresh approval; resource owner reallocates; preserve cancelled/blocked history |
| Close/benefits | Evidence, assigned residual issues and partial delivery visible, contractual/financial closure via owners, assets/support handover, reconciled release of unused capacity | Sponsor accepts closure, cannot waive protected gates; benefits owner/window remains active, report delivery separately; PM closure is administrative, not delivery, billing eligibility, resolution or settlement (XFI-03); reopen material escaped issue |
| Incident/recover | Safety/security/quality concern, outage, unknown write, revoked policy | Stop affected actions, preserve evidence, actual owner/direct escalation, reconcile current policy, state and reservations; resume only cleared safe nodes. Quality owns holds (XFI-02): stale, conflicting or missing hold source blocks affected nodes; qualified lift needs fresh ready checks, never automatic replay |

Optional modules: software links Product criteria and Engineering protected release; hardware links verification/traceability/Quality; installations link site readiness, access, qualified sign-off, inventory, customer acceptance, no automatic dispatch, with External Project Delivery or named qualified owner executing per XFI-07; client implementation links Legal scope, relationship owner and CX support; campaigns link GTM claims/audience/budget/results, no PM send authority; transformation links adoption, data migration, People and IT. Complex programme earned value only with reliable baseline and Finance actuals. Regulated work qualified human boundaries and jurisdiction determined on installation.
Interfaces: Executive objectives/portfolio; Product requirements; Engineering code/releases; Ops stock/purchasing/delivery; Quality QMS/NCR/CAPA/holds; Finance ledger/exposure/actuals; Legal contracts; GTM/CX customer records and relationship/suppression; IT runtime/security; People employment and capacity privacy; steward access/retention. Each sends authoritative pointer/revision, outcome/criteria, due/SLA, semantic risk, authority reference not permission, acknowledgement, next owner, exception/rollback. PM owns coordination only; one accountable execution owner per work package (XFI-07). Customer contact follows XFI-06 via relationship/case owner. Missing function assigns named accountable equivalent, genuinely irrelevant N/A with rationale. Disputes to record owner, not last writer wins.

## Templates by route
Templates execute the routes; they grant no authority and change no rule above (index in templates/README.md).

## PM01 Intake/charter
Templates: [project charter](templates/PROJECT_CHARTER.md); [RAID log](templates/RAID_LOG.md) (seeded assumptions).

## PM02 Backlog grooming
Templates: none; the owner decides on the one page described in the table above.

## PM03 Plan/reserve
Templates: [plan and milestone tracker](templates/PLAN_AND_MILESTONE_TRACKER.md); [capacity and WIP board rules](templates/CAPACITY_AND_WIP_BOARD_RULES.md); [dependency map](templates/DEPENDENCY_MAP.md).

## PM04 Monitor/unblock
Templates: [weekly status report](templates/WEEKLY_STATUS_REPORT.md); [RAID log](templates/RAID_LOG.md); [dependency map](templates/DEPENDENCY_MAP.md); [project decision log](templates/PROJECT_DECISION_LOG.md).

## PM05 Change/rebaseline
Templates: [change request](templates/CHANGE_REQUEST.md); [project decision log](templates/PROJECT_DECISION_LOG.md).

## PM06 Accept/handover
Templates: [closure and handover record](templates/CLOSURE_AND_HANDOVER.md) (acceptance evidence and handover rows).

## PM07 Customer delivery
Templates: [customer delivery pack](templates/CUSTOMER_DELIVERY_PACK.md); [RAID log](templates/RAID_LOG.md).

## PM08 Portfolio
Templates: [capacity and WIP board rules](templates/CAPACITY_AND_WIP_BOARD_RULES.md); portfolio roll-up in [weekly status report](templates/WEEKLY_STATUS_REPORT.md); [dependency map](templates/DEPENDENCY_MAP.md) function view; Executive's decision memo and log for displacement.

## PM09 Close/benefits
Templates: [closure and handover record](templates/CLOSURE_AND_HANDOVER.md); [lessons learned record](templates/LESSONS_LEARNED.md).

## PM10 Incident/recover
Templates: [RAID log](templates/RAID_LOG.md) (issue pointer to the owning incident or hold record); [lessons learned record](templates/LESSONS_LEARNED.md).
