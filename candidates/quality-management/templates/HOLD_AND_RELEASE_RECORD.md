# Hold and release record

Implements XFI-02 for route R05 (stop-ship and disposition), with R04 (release eligibility) and R07 (field failure and recall) in `../ROUTES.md`. Opened from an [NCR](NCR_FORM.md); enforced by Ops at the dispatch boundary in [order-to-delivery](../../operations/templates/ORDER_TO_DELIVERY_AND_EXCEPTION_LOG.md) step 9. The predicate cases S31a to S31p in `../policy-model.js` test its logic. Supports ISO 9001 clauses 8.5.2, 8.6 and 8.7, as a map only, not a claim of conformity.

## Purpose

One authoritative record, owned by qualified Quality, saying what must not move, where it can still be stopped, what has been stopped and what has escaped. Every gate that could release, allocate, dispatch, hand over, restock or deploy affected scope reads it at its last reversible step and stops on a hold in scope, or if the record is unreadable, stale or conflicting.

Three ideas carry the record. The **hold epoch** (the QMS register revision when a gate reads the hold) lets every gate prove it checked the current state, not a cached one. **Containment** is a physical or enforced fact, never an instruction someone acknowledged. **Lift** is a separate, exact, qualified human transition after fresh checks, and it never replays work that the hold blocked.

## When to use (and when not)

Use it:

- whenever a hold is requested or issued, from an NCR, complaint, audit, calibration failure or trace gap;
- when scope changes (expansion, narrowing, split), each change being a new hold revision;
- for a qualified lift, partial lift or re-hold.

Do not use it:

- for disposition reasoning (the NCR holds it; this record points to it);
- as a release certificate: a lift restores normal checks, it releases nothing.

## Inputs and evidence

| Input | Source |
|---|---|
| Hold request and reason | NCR, CX case, audit finding |
| Current QMS register revision | QMS |
| Lots, serials, builds, jobs, locations and custody | Stock and trace records; Ops read-back |
| Per-route last reversible step and stop mechanism | Ops (and Engineering for software) route owners |
| Physical containment evidence | Photographs of labelled quarantine, signed custody lists, gate logs |
| Transfer evidence | Carrier scans, PODs, signed handover sheets, deployment receipts |

## Template

### 1. Hold header

| Field | Entry |
|---|---|
| Hold ID, revision | QH-YYYY-NN, revision N |
| Epoch (QMS register revision at this revision) | |
| Issued or revised by (qualified Quality human), UTC time | |
| Reason and linked NCR | |
| Status | Active / partially lifted / lifted / superseded |
| Hold source for gates (system and query) | |
| Next review (timed review never lifts by itself) | |

### 2. Scope

| Line | Item (SKU, lot, serial, build, job) | Basis | Quantity |
|---|---|---|---|
| | | Affected / plausibly affected | |
| | | Out of scope, separable (evidence, decided by) | |

### 3. Route boundaries

| Route | Last reversible step | Stop mechanism | Prevention evidence | Transfer evidence |
|---|---|---|---|---|
| Courier dispatch (O07) | Handover to carrier, step 9 | Attended: custodian present, recheck at handover | Units at QUAR-01, photo, declined handover logged | Carrier scan, POD |
| Setup Day (SOP-OPS-003) | Handover to customer on site | Attended: specialist rechecks before handover | Kit scanned back or still in van with label | Signed Setup Day sheet |
| Returns restock (O09) | Move to eligible stock | Enforced status or attended check at restock | Returned unit routed to QUAR-01 | Unit available to pick |
| Software release (where relevant) | Production deployment gate | Coding's protected release gate plus QMS hold query | Gate denial log | Deployment receipt |
| Allocation and pick (O06) | Before pick | Ops stops allocation | Allocation blocked | Packed or shipped |

If a route cannot demonstrate a stop at its boundary, no automated affected work runs on it (S31h). A check only at preflight is not a boundary check (S31a, S31i).

### 4. Containment register

| Unit or group | Custody | Status | Evidence | Next action, owner |
|---|---|---|---|---|
| | | contained / not_confirmed_contained / unknown | | |

Status rules:

- **contained** only with physical custody evidence or an enforced block (S31p).
- **not_confirmed_contained** when transferred, or when only an acknowledgement, booking cancellation or instruction exists (S31m, S31o).
- **unknown** when custody cannot be established. Report it separately so it is chased, but every decision treats it exactly as not_confirmed_contained (S31n).

Units that cannot be separated from held scope, such as two lots in one booking or one carton, are blocked with it (S31d). Demonstrably separable out-of-scope units may proceed (S31c).

### 5. Gate rules

- Hold in scope at the boundary: deny (S31b).
- Hold source missing, stale or conflicting: deny the affected handoff (S31e, S31f, S31g).
- Epoch older than current at the boundary: recheck first.

### 6. Revision history

| Revision | Epoch | Change | By | Time |
|---|---|---|---|---|
| | | | | |

### 7. Qualified lift

| Field | Entry |
|---|---|
| Scope lines lifted (exact) | |
| Disposition decision ID and execution receipts | |
| Fresh checks: current inspection or rework record verified; trace complete; no other hold; current specification and policy; separate exact approval | |
| Lifted by (qualified Quality human), quorum if required, time | |
| New epoch and gate read-back confirming lift | |
| Blocked work: restarts from the start of its route; replay forbidden (S31k) | |

A lift without fresh checks is invalid (S31j). After a valid lift, fresh work passes only on fresh checks (S31l). New evidence after lift: re-hold at once and assess escapes.

### 8. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| | | | | OPEN / PENDING approval / DONE |

List every missing prerequisite, data request, pending approval, qualified decision and open question, each with an owner.

## How an agent runs it

1. **Draft at once** a hold request with conservative scope from trace records, to the Quality owner or deputy through the tested path.
2. **If prerequisites are missing.** If any of these is missing (the hold request and reason, the current QMS register revision, stock and trace records, a route owner's last reversible step and stop mechanism, physical containment or transfer evidence, or a reachable Quality owner or deputy), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval, an observation or a qualified human decision: a missing approval blocks use, not drafting. An Unknown hold, containment, custody or disposition state is treated as held and not contained, never as clear; only a named qualified human places a hold, lifts it or decides disposition, and no assumption, Unknown or self-review substitutes for that decision. Missing prerequisites and open gates never delay escalation, a hold request or pre-authorised containment. A route with no demonstrated stop is recorded as blocked, not assumed safe.
3. **Name boundaries** with each route owner (last reversible step, stop, evidence); a route without a demonstrated stop is blocked.
4. **Build the containment register** from Ops read-back and physical evidence, unit by unit or group by group, using the three status values.
5. **Check gates.** Confirm each gate reads the current epoch; report stale, missing or conflicting sources as blocks.
6. **Prepare lift packs.** For a proposed lift, list the exact lines, the disposition receipts and each fresh check result for the shared reviewer agent to verify, then present to the qualified human.
7. **After lift**, read back the new epoch at the gates and tell Ops that blocked work restarts at step 1.

**What the agent may do alone.** Draft hold requests and revisions; request pre-authorised containment through Ops; compile scope, boundary and containment tables; query gates; flag stale sources; prepare lift packs; chase evidence.

**What the agent may not do alone.** Issue, narrow, lift or partially lift a hold; mark units contained without physical or enforced evidence; treat an acknowledgement as containment; release, replay or re-queue blocked work; decide disposition or recall scope; contact customers. Approvers: the named qualified Quality owner or deputy for issue, revision and lift; Ops for physical custody; CX for customer notices; Legal for reporting determinations.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the record is adopted, and no lift, narrowing, release or closure rests on this record while any gate is open; an open gate never delays a hold request, containment or a block at the boundary. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every issued revision records an epoch, a qualified issuer and a time; a drafted revision not yet issued is marked "requested, not issued", and no gate treats it as clear.
- [ ] Scope includes plausibly affected items; every candidate out-of-scope line has its evidence.
- [ ] Every route touching the scope has a last reversible step, stop mechanism and evidence type; a route without a demonstrated stop is shown as blocked.
- [ ] Containment status is one of the three values; no "contained" without physical or enforced evidence.
- [ ] Unknown custody is listed separately and treated as not confirmed contained.
- [ ] Inseparable units are blocked with held scope.
- [ ] Missing, stale or conflicting hold source blocks.
- [ ] Every Unknown names how and from whom the answer will be obtained; no value is invented, and every cited ID is defined in this output or in the record it links to.
- [ ] Missing prerequisites, pending approvals, qualified decisions and open questions are listed under "Open decisions and next actions", each with an owner and status.

### Adoption gates (before the record is used to narrow, lift, release or close)

- [ ] Every issue, revision and narrowing is made by the named qualified Quality human or deputy through the authenticated decision interface; every out-of-scope line has a named decision.
- [ ] Ops has confirmed physical custody for every unit shown as contained.
- [ ] Any lift is a separate exact transition by the named qualified Quality human, after fresh checks verified by an independent reviewer, with a new epoch and gate read-back.
- [ ] No blocked work replayed after a lift; restart is fresh, confirmed by Ops.

## Worked example

*Fictional example. Fernhill Software Ltd, its suppliers, customers and every figure below are invented for illustration.*

**QH-2026-03**, linked to NCR-2026-11. Hold source for gates: the QMS hold register query by SKU and lot. Owner: Head of Product; deputy: CTO.

**Revision history.**

| Revision | Epoch | Change | By | Time |
|---|---|---|---|---|
| 1 | 15 | Issued: FK-ACC lot A-2611, all 60 packs, all routes | Head of Product | 2 Dec 14:10 |
| 2 | 17 | Narrowed to vehicle chargers from lot A-2611 (51 in QUAR-01, 9 in field); cases unaffected (evidence: the NCR-2026-11 thermal test and the supplier notice concern the charger only) but stay in QUAR-01 until re-kitted and lifted | Head of Product | 4 Dec 16:30 |
| 3 | 21 | Qualified lift of 51 re-kitted packs A-2611-RK only; hold stays active for field chargers | Head of Product | 11 Dec 15:20 |

**Out of scope with evidence.** Lot A-2610: SUP-022 traceability statement and the Head of Product's own check of PCB date codes on three chargers, recorded 2 Dec 16:15. FK-T8 tablets: separate part and supplier, decided by the Head of Product, 2 Dec 16:15.

**Route boundaries on 2 December.** Courier dispatch: step 9 at the cartons, custodian attending. Setup Day: handover on site; at 15:55 the operations assistant physically checked VAN-01 and found no A-2611 packs. Returns restock: returns shelf checked, none present; any A-2611 return goes to QUAR-01. Allocation: Ops stopped allocation and pick of A-2611 at 15:50. Software release: not in scope.

**At the boundary.** At 15:45 step 9 for ORD-2026-1184 read epoch 15 and blocked (S31b); the morning pick had passed at epoch 14 (S31a).

**Containment register, 2 December 16:00.**

| Group | Custody | Status | Evidence | Next action, owner |
|---|---|---|---|---|
| 39 shelf packs | QUAR-01 | contained | Photo of labelled shelf, custodian signature | Await disposition, Head of Product |
| 12 packed packs, ORD-2026-1184 | QUAR-01 | contained | Photo, declined handover in portal read-back | Await disposition, Head of Product |
| 9 shipped packs, ORD-2026-1171 to ORD-2026-1181 | With customers | not_confirmed_contained | Carrier PODs | R07 field action, CX lead with Head of Product |

**Field action, 18 December.** 7 old chargers returned and in QUAR-01 (contained); 1 customer signed a disposal confirmation: **not_confirmed_contained**, because a statement is not physical custody evidence, until the Head of Product decides whether to accept it; 1 customer unreachable after three attempts by the CX lead: **unknown**, reported separately and treated as not_confirmed_contained. Hold stays active for both units.

**Lift, revision 3, 11 December.** Lines lifted: 51 packs A-2611-RK. Disposition DSP-2026-05 receipts: 51 old chargers returned to SUP-022 (supplier receipt read back 11 Dec). Fresh checks, presented in a lift pack verified by the shared reviewer agent before the decision: lot A-2615 chargers 60 of 60 passed the thermal check (draft WI-QMS-004 method approved for lot A-2615 only in DSP-2026-05, performed under the Head of Product's supervision) with EQ-Q-01 in calibration; re-kit record matched to the serial list by the shared reviewer agent; trace from A-2611 cases to A-2611-RK complete; no other hold on FK-ACC; FK-ACC specification revision B current; separate exact approval by the Head of Product at 15:20. Gate read-back at epoch 21 showed A-2611-RK eligible. Nothing replayed: the 22 accessory reservations in EX-2026-044 restarted at Ops ATP step 1, and ORD-2026-1184 had already shipped from A-2610.

**Honest gap:** the stock record cannot block a pick by lot, so allocation stops and the Setup Day and returns boundaries rely on attended human checks; the QMS register is not queried automatically by any gate. Until an enforced lot block exists, Field Kit routes stay HUMAN_EXECUTED or SUPERVISED. Owner: finance and operations manager with the CTO; review 31 January 2027 (risk register RR-Q-09).

**Open decisions and next actions, 18 December.**

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Reach the last field customer through CX's process | CX lead | Unknown unit | OPEN |
| 2 | Decide whether the signed disposal confirmation is accepted as closure evidence | Head of Product | Not confirmed contained unit | PENDING approval |
| 3 | Cost an enforced lot block in the stock record | Finance and operations manager with CTO | Automated boundary for Field Kit routes | OPEN |

## Common mistakes

- **Checking at preflight only.** A pass at pick says nothing about a hold issued at 14:10.
- **Counting acknowledgements as containment.** Everyone read the hold; the van could still leave.
- **Hiding unknown inside contained.** An unreachable customer is not a returned charger.
- **Lifting by bundling.** Release and lift in one click skips the fresh checks.
- **Replaying the blocked order.** Restart from step 1 with current reservations and holds.
- **Narrowing without evidence.** "Only some chargers" needs tests and date codes, not a supplier's reassurance.
