# Standard operating procedure (SOP) template: the meta-template

Usable by every function for any recurring procedure. In Operations it most often executes routes O04 (production and capacity), O08 (field and service) and O09 (returns and repair). Links out to the route it executes and to the artefact templates its steps fill, such as [order-to-delivery](ORDER_TO_DELIVERY_AND_EXCEPTION_LOG.md) or [stock count](STOCK_COUNT_PROCEDURE.md).

## Purpose

An SOP turns recurring work into numbered steps that someone who has never done it can follow to a finished, checked output: an owner for every step, every decision point marked, the evidence each step leaves, and the template it fills. Routes say what must be true; the SOP says what to do, in what order.

This is the meta-template. Any function's pack may copy it for a procedure without a dedicated template. Copying it carries no Operations authority: an SOP points to its own function's route and rules and never restates or loosens them. An SOP is not a policy: it sets no limit, approves no spend and grants no autonomy. Where a step needs authority, it names the authority record to check.

## When to use (and when not)

Use it:

- for any procedure performed at least quarterly or on a known trigger (goods-in, kit build, site visit, returns triage);
- when people do the same task differently, or it has failed the same way twice;
- before a route leaves SHADOW, so performer and verifier share one written method, and when a new person, agent or site takes over.

Do not use it:

- for a one-off task (use a task card) or to record a decision (use the decision queue);
- instead of a qualified method statement, risk assessment or manufacturer's instruction; link to it, a competent person owns it;
- where a dedicated template exists; extend that instead of writing a parallel SOP.

## Inputs and evidence

| Input | Source |
|---|---|
| The route and rules the SOP executes | Function's ROUTES.md and CORE_RULES.md |
| Current practice, observed, not remembered | Walk-through with the person who does the work; recent records |
| Failure history | Exception log, NCRs, incidents, lessons record |
| Roles and who may act | Role cards in AGENTS/, authority record, private profile |
| Safety, legal or manufacturer requirements | Qualified owner's method statement, risk assessment, instructions |
| Systems touched and their side effects | Capability register in DEPLOYMENT.md; board automations |
| Templates the steps fill | This pack's `templates/` |

## Template

Copy everything below this line into the business's own procedure library.

### 1. Header

| Field | Entry |
|---|---|
| SOP ID and title | SOP-[function]-[number]: [verb and object, for example "Receive a tablet delivery"] |
| Function and route executed | [for example Operations O05 receipt] |
| Version, effective date, next review date | [v1.0, date, at most 12 months later] |
| Owner (accountable for the SOP's content) | [role] |
| Approved by (and authority record reference) | [role, record ID] |
| Applies to (entity, site, products, systems) | |
| Does not apply to | [explicit exclusions] |
| Supersedes | [previous SOP ID and version, or "none"] |
| Linked qualified documents | [method statement, risk assessment, manufacturer instruction, owner of each] |

### 2. Purpose and outcome

One or two sentences: what finished looks like, and how anyone can tell. Write the acceptance as evidence, for example "every unit received is in the stock record as eligible, restricted or rejected, with a signed goods-in sheet and the PO line matched", not "goods received".

### 3. Roles

| Role | Does | Must not |
|---|---|---|
| Owner | Maintains SOP; reviews failures | Approve own exceptions |
| Performer (human or agent) | Executes steps | Verify own material discrepancy |
| Verifier | Independently checks evidence at named steps | Edit the evidence checked |
| Approver | Decides at named decision points within authority | Approve outside the authority record |
| Qualified person (if any) | Performs or signs physical, safety or regulated steps | Be replaced by an agent or a photo |

### 4. Preconditions (stop if any is false)

- [ ] [Authority or standing mandate current, with reference]
- [ ] [Required inputs present and fresh, with source and as-of]
- [ ] [No relevant hold, incident or revocation in force]
- [ ] [Qualified person and equipment available, if required]
- [ ] [System in a known state; no unresolved UNKNOWN action on this item]

### 5. Steps

| # | Step (one action, imperative) | Owner | Input | Output and evidence | Template or record filled | If this fails |
|---|---|---|---|---|---|---|
| 1 | | | | | | |
| 2 | | | | | | |
| D1 | Decision: [question with yes or no answer] | [approver] | [evidence needed] | Yes: go to step [n]. No: go to [n] or stop | Decision record ID | Escalate to [role] by [time] |

Rules for writing steps: one action per step; start with a verb; name a role, never "someone"; every step leaves evidence a verifier can find; a decision point always has both branches and an owner; a step that sends, buys, ships, books or changes a record names the side effect and its authority check.

### 6. Exceptions and stop conditions

| Condition | Immediate action | Who is told, by when | Where recorded |
|---|---|---|---|
| Unknown outcome after a system action | Do not retry; freeze the item; query the authoritative source | Owner and route Lead, same day | Exception log |
| Safety concern or changed site condition | Stop; make safe only as authorised | Qualified person, immediately | Incident record |
| Quality hold or suspected defect | Stop affected items; notify Quality | Quality owner, immediately | QMS reference |
| [procedure-specific condition] | | | |

### 7. Records and retention

List every record the procedure creates, where it lives (authoritative system, not a copy), who may read it, and its retention period from the business's retention schedule.

### 8. Measures

The one or two measures from SCORECARD.md this SOP affects, with denominator, for example "receipts recorded within one working day / all receipts".

### 9. Change history

| Version | Date | Change | Reason (lesson or incident ID) | Approved by |
|---|---|---|---|---|

### 10. Open decisions and next actions

Each missing input, assumption to confirm, pending approval and open question, with an owner and what it unblocks.

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. **Observe first.** Read the route, role cards and recent exceptions; shadow the person who does the work and record what actually happens.
2. **Draft.** Fill header and steps; mark `ASSUMPTION` and `OWNER_UNCONFIRMED`; link side-effecting steps to their authority record and physical steps to the qualified person or document.
3. **If prerequisites are missing.** If any of these is missing (the route and role cards, a chance to observe the work, the authority record for side-effecting steps, the qualified method statement or manufacturer's instruction, the failure history), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or a physical observation: a missing approval blocks use, not drafting. A step whose authority or qualified person is Unknown is written as a stop ("stop until confirmed"), never as permission.
4. **Challenge.** For consequential procedures (money, stock, dates, physical work, holds) the Devil's Advocate looks for missing failure branches, self-verification and assumed authority.
5. **Walk through.** A first-time performer follows the draft on a real or synthetic case; every question is a gap to fix.
6. **Approve, publish, retire.** The SOP owner approves, with the qualified owner for Quality, safety or money; publish, mark the old version retired (not deleted), tell performers.
7. **Review** at the review date, after an incident, or when a system or supplier changes.

**What the agent may do alone.** Observe records; interview with consent; draft, format and version SOPs; mark assumptions and gaps; propose measures and review dates; run a synthetic walk-through; check links and consistency with the route; flag an SOP that is overdue for review or contradicts current policy.

**What the agent may not do alone.** Approve or publish an SOP; write a step that grants itself or anyone else authority, a limit or a new tool; remove a stop condition, hold check, verification or qualified sign-off; write or approve a safety method statement or risk assessment; mark a physical step as done by an agent; change an SOP to match a workaround that broke a rule. The SOP owner approves; a qualified owner co-approves safety, Quality or regulated content; changes that loosen a control are a policy change and go to the accountable owner through the authenticated decision route, never through an SOP edit.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Header complete: ID, version, owner, scope and exclusions, review date, and the approver named (the approval record reference may read "PENDING approval").
- [ ] Outcome stated as evidence someone else can check.
- [ ] Every step has one action, a named role, an output with evidence, and a failure branch.
- [ ] Every decision point has both branches and an owner.
- [ ] Every side-effecting step names the authority check and the side effect; no step grants authority.
- [ ] No performer verifies their own material discrepancy; the verifier step is independent.
- [ ] Physical, safety and regulated steps name a qualified person or document; no agent performs them.
- [ ] Stop conditions include unknown outcome, safety, Quality hold and missing input.
- [ ] Records point to the authoritative system; no shadow spreadsheet created.
- [ ] Unconfirmed practice and owners are marked `ASSUMPTION` or `OWNER_UNCONFIRMED`.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.
- [ ] No en or em dashes, vague verbs ("handle", "manage", "deal with") or "someone".

### Adoption gates (before the output is used or published)

- [ ] For consequential procedures, Devil's Advocate findings are recorded and closed or accepted by the owner.
- [ ] A first-time performer followed it to a finished output in the walk-through.
- [ ] The approver has approved, with the approval record reference filled in; a qualified owner has co-approved any safety, Quality or regulated content.
- [ ] The previous version is marked retired and performers are told.

## Worked example

*Fictional example. Fernhill Software Ltd, its suppliers and every figure below are invented for illustration.*

**SOP-OPS-003: Prepare a Field Kit for a Setup Day.** Function Operations, route O08 (field and service) with O06 (stock). Version 1.1, effective 1 December 2026, review 1 June 2027. Owner: customer success lead. Approved by: finance and operations manager (authority record AR-OPS-2026-11). Applies to: Setup Day visits using FK-T8 tablets and FK-ACC accessories. Does not apply to: self-serve kit dispatch by courier (SOP-OPS-002). Supersedes: v1.0. Linked qualified documents: van loading and lone working risk assessment (owner: finance and operations manager); manufacturer's charging instructions. Hold-check steps 2 and 5 co-approved by the Head of Product as Quality owner.

**Outcome.** Every kit leaving the store room for a visit is recorded as transferred to the van in the stock record against the visit reservation, with serials scanned out and back, and each kit is either accepted by the customer on a signed Setup Day sheet or returned to the store room the same week.

**Preconditions.** Visit reservation current in the visit calendar (for example RSV-2026-0319); stock reservation for any kits issued for the visit current; no Quality hold on the FK-T8 or FK-ACC lots to be issued, checked in the QMS at issue time; van booked and not in service; specialist named.

**Steps.**

| # | Step | Owner | Output and evidence | Template or record | If this fails |
|---|---|---|---|---|---|
| 1 | Read the order, reservation and site notes in the visit task | Onboarding specialist | Task in running state | Board | Missing reservation: stop, tell customer success lead |
| 2 | Check the QMS hold register for the FK-T8 and FK-ACC lots to be issued | Ops specialist agent | Hold check result with QMS revision and time | Order-to-delivery procedure, step 3 | Hold found or register unavailable: stop, notify Head of Product |
| 3 | Scan out each serial picked against the reservation | Operations assistant | Pick list with serials, signed | Stock record transfer, store room to van | Serial not found: record, do not substitute; count procedure |
| 4 | Record transfer of custody to the named specialist and van | Operations assistant | Stock record shows "in van, visit SD-118" | Stock record | Transfer not recorded: kits are unknown custody, not available |
| D1 | Decision: do scanned serials match the reservation exactly? | Shared reviewer agent | Comparison of scan file and reservation | Verification note | Yes: go to step 5. No: stop issue; operations assistant corrects the pick; shared reviewer rechecks |
| 5 | Recheck the hold register on the morning of the visit, before configuration | Ops specialist agent | Second hold check with revision and time | Order-to-delivery procedure, step 9 and service variant | Hold now in force: specialist does not hand over affected items |
| 6 | Configure each kit on site | Onboarding specialist (human) | Configuration noted against each serial in the visit record | Visit record | Site unsafe: stop, keep kits in the van |
| 7 | Hand over kits against the customer's signature on the Setup Day sheet | Onboarding specialist (human) | Signed sheet listing serials | Visit record | Customer declines: stop, return kits |
| 8 | Scan back into the store room any kit without a customer signature against its serial | Operations assistant | Stock record transfer, van to store room | Stock record | Mismatch: exception log, blind recount |
| 9 | Close the visit task only with signed sheet, custody records and exceptions owned | Customer success lead | Task completed with evidence links | Board | Missing evidence: task stays in review |

**Stop conditions.** Unknown result from a stock record transfer: do not repeat it; treat the kits as unknown custody, not available, and tell the finance and operations manager the same day (exception log). Safety concern or changed site condition: stop and tell the finance and operations manager as risk assessment owner (incident record). Quality hold or suspected defect: stop affected kits and tell the Head of Product immediately (QMS reference). Missing reservation, signed sheet or scan file: stop and tell the customer success lead (exception log).

**Records.** Pick list, scan files and custody transfers in the stock record; hold checks in the QMS log; signed Setup Day sheet in the visit record; retention per Fernhill's retention schedule. No copies kept on the board.

**Change history.** v1.0, 1 October 2026, first issue. v1.1, 1 December 2026: added step 4 and the second hold check (step 5). Reason: the 27 November stock count found an FK-T8 serial in the van kit bag with no recorded transfer (lesson LES-OPS-2026-07, see the [stock count procedure](STOCK_COUNT_PROCEDURE.md) example), and the Devil's Advocate noted that a visit days after pick could miss a hold issued in between. Approved by finance and operations manager.

**Walk-through.** The CX lead, who had never prepared a kit, followed v1.1 on a synthetic order and asked what "unissued" meant; step 8 now says "any kit without a customer signature against its serial".

**Honest gap:** the stock record cannot yet show a location of "van" by itself, so step 4 uses a location code VAN-01 created for the purpose. Nobody has tested what the stock record does if a kit is transferred to VAN-01 while a stock count snapshot is open; until that is tested, counts are not scheduled on visit days. Owner: finance and operations manager, test due 15 December 2026.

**Open decisions and next actions.**

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Test a VAN-01 transfer while a stock count snapshot is open, by 15 December 2026 | Finance and operations manager | Scheduling counts on visit days | OPEN |

## Common mistakes

- **Writing what should happen.** A draft from memory misses the workaround everyone uses.
- **"Someone checks".** A step without a named role is a step nobody does.
- **No failure branch.** Incidents start at the step the SOP assumed would succeed.
- **Authority hidden in a step.** "Order more if low" quietly grants purchasing authority.
- **Performer as verifier.** Whoever picked should not confirm the pick.
- **Agent doing physical work on paper.** An agent records a human's scan; it cannot scan, inspect or sign.
- **Two live versions.** Retire the old one, or there are two ways of working.
