# Order-to-delivery procedure and exception log

Executes route O07 (fulfilment and logistics) with O05 (receipt), O06 (stock and ATP), O09 (returns) and O10 (hold and recall). Starts from a reservation made with the [capacity plan and ATP check](CAPACITY_PLAN_AND_ATP_CHECK.md); feeds the [supplier scorecard](SUPPLIER_SCORECARD.md), [cost-to-serve calculator](COST_TO_SERVE_CALCULATOR.md) and the OTIF measure in `../SCORECARD.md`.

## Purpose

Get the right items to the right place, once, by the date actually promised, with evidence at each change of custody, and keep every exception visible with one owner until resolved. Two rules shape it. Under XFI-01 a reservation is not a promise: Ops holds stock, and the contracting owner promises only on a firm, current reservation. Under XFI-02 Quality's hold is rechecked at the last reversible step, which for a courier shipment is the handover to the carrier; an acknowledged hold, a booking cancellation or a board note is not containment.

## When to use (and when not)

Use it:

- for every order that ships physical goods, and for replacements under a CX case (O09), linked to the original order;
- for on-site service deliveries, using the service variant in section 5;
- whenever an order hits an exception (short, damaged, held, late, lost, refused, failed collection).

Do not use it:

- to make the customer promise (the contracting owner does);
- for internal transfers (use the stock record's source, in transit, destination receipt process);
- for international shipments until that module is enabled and a competent owner has reviewed customs data (O07);
- as a billing trigger: POD is evidence for Finance, not an instruction to invoice (XFI-03).

## Inputs and evidence

| Input | Source |
|---|---|
| Order, line, quantity, requested and confirmed dates | Billing or CRM order record; contracting owner's confirmation |
| Firm reservation ID, state, expiry, revision | Stock record (from the ATP check) |
| Quality hold register, current revision and scope by SKU, lot and serial | QMS (owned by Quality) |
| Verified delivery address and constraints | Relationship owner's record, verified; not taken from an email reply |
| Carrier service, quote and approved booking | Carrier portal; authority record for the booking |
| Pick, pack and serial scans | Stock record and pick sheet |
| Handover and proof of delivery | Carrier read-back; signed or photographed POD from the carrier |
| CX case (for replacements and complaints) | Support system |

## Template

### 1. Order header

| Field | Entry |
|---|---|
| Order ID, customer ID, line(s) | |
| Original confirmed date (never overwritten) | |
| Revised date and reason (if any) | |
| Reservation ID, state, expiry, as-of | |
| Contracting owner who confirmed the date | |
| Route mode for each side effect (SHADOW, SUPERVISED, HUMAN_EXECUTED) | |
| Custodian (named human) | |
| Exceptions raised (IDs) | |

### 2. Procedure

| # | Step | Owner | Evidence | Stop if |
|---|---|---|---|---|
| 1 | Confirm the reservation is firm, current and covers every line; record revision | Ops agent | Reservation read-back | Conditional, expired, stale or partial: no pick; back to ATP |
| 2 | Confirm address verified and service constraints recorded | Ops agent | Address verification reference | Unverified or changed by unverified message |
| 3 | Check Quality hold register for every SKU and lot to be picked (first check) | Ops agent | QMS revision and time | Hold in scope, or register stale or unavailable |
| 4 | Pick by reservation; scan every serial or lot | Custodian | Pick sheet, scan file | Short, wrong revision or damaged: exception; no substitution without approved decision |
| 5 | Verify scan file against reservation (independent of picker) | Verifier | Verification note | Mismatch |
| 6 | Pack; record cartons, weights, contents by serial or lot | Custodian | Pack list | Damage found: exception |
| 7 | Request carrier quote; prepare exact booking intent (carrier, service, cost, collection window, cartons) | Ops agent | Frozen booking intent with key | Quote above cap or no authority |
| 8 | Book under authority: exact approval (SUPERVISED) or human booking (HUMAN_EXECUTED); read back booking | Approver or executor | Booking reference, read-back | Timeout or unclear: UNKNOWN; do not rebook |
| 9 | **Dispatch boundary check**: immediately before handover, recheck hold register revision and scope for every packed lot and serial; recheck reservation state | Ops agent, with custodian attending | QMS revision and time, result | Any hit, stale or unavailable source: do not hand over |
| 10 | Hand over to carrier; record carrier scan or signature and time | Custodian | Handover evidence | Driver cannot scan: record manually, flag |
| 11 | Track to POD; record delivered, partial, damaged, refused or lost | Ops agent | Carrier events, POD | Overdue by one working day: exception |
| 12 | Hand POD and residuals to CX, Finance and relationship owner; record acknowledgement | Ops agent | Acknowledgements | No acknowledgement by SLA: chase, escalate |
| 13 | Close only when delivered quantities, POD, residual obligations and open exceptions each have an owner | Ops Lead | Closure note | Anything unowned |

Step 9 is the last reversible step for a courier shipment. If the dispatch boundary check cannot be run, or the custodian cannot stop the handover, the shipment does not leave. A pass at step 3 never substitutes for step 9.

### 3. Exception log (one row per exception)

| Column | Heading | Rule |
|---|---|---|
| A | Exception ID | EX-YYYY-NNN |
| B | Raised (date, time, by) | |
| C | Order, line, reservation | |
| D | Category | Short, damaged, wrong item, hold, address, carrier failure, late, lost, refused, unknown outcome, return |
| E | Units affected (SKU, lot, serial, quantity) | |
| F | Custody state | In store, quarantined, picked, with carrier, delivered, unknown |
| G | Containment evidence | Physical evidence only; "acknowledged" or "booking cancelled" is not containment |
| H | Customer impact and original date at risk (Y/N) | |
| I | Owner and next action | One owner |
| J | Due | |
| K | Other owners notified (Quality, CX, Finance, GTM) and acknowledgement time | |
| L | Cost or exposure (to Finance) | |
| M | Status | Open, contained, resolved, closed |
| N | Resolution evidence | |
| O | Lesson ID (if repeated or material) | |

Summary formulas: open exceptions `=COUNTIF(M:M,"<>closed")`; aged over five working days `=COUNTIFS(M:M,"<>closed",B:B,"<"&WORKDAY(TODAY(),-5))`; orders with original date missed `=COUNTIF(H:H,"Y")`. Report counts by category weekly; never delete a row, close it with evidence.

### 4. Outcome record (XFI-03)

| Evidence | Recorded |
|---|---|
| Provider accepted booking | |
| Handed over (carrier scan) | |
| Delivered (POD) | |
| Customer accepted (where criteria require) | |
| Planned and actual: collection, each handover, delivery; cost quoted and charged | |
| Delivered quantity vs ordered; residual owed | |
| OTIF against original confirmed date (Y/N) and against revised date (Y/N) | |

### 5. Service variant (on-site visit)

Replace steps 7 to 11 with: confirm the visit reservation and qualified person; recheck holds on any items taken to site on the morning of the visit and before handover on site (the handover to the customer is the last reversible step); deliver; obtain a signed acceptance sheet listing serials and remaining scope. Attendance or a booking is not acceptance.

### 6. Returned goods: grade and route

| Grade | Meaning | May go to |
|---|---|---|
| A | Unopened, seal intact, Quality check passed | Stock as new, only if the owner's rule and local law allow |
| B | Opened or used, tested and passed, faults repaired, data erased | Sale described as refurbished, with its own item code and warranty terms |
| C | Works but fails grade B | Spares, internal use or training, as Quality decides |
| D | Unsafe, failed or not worth repair | Licensed recycling or disposal, with evidence |

Quality sets the test and grades each unit; the owner decides which grades are sold and Legal confirms how they are described. Ungraded units stay restricted. For electrical goods, record who holds the producer and waste duties in each country, the registration reference and the next report date, confirmed by a qualified adviser.

### 7. Shipping rules and staff supply

| Owner decision | Entry |
|---|---|
| Shipping policy: carriers, cut-off, who pays, insurance limit, permits, when goods change owner | |
| Staff product programme: who is eligible, price or loan, tax treatment (Finance), approval | |

Staff units follow this same procedure with a normal order, reservation, serial record and receipt. Installation at a staff member's home uses the [installation template](INSTALLATION_READINESS_AND_PROOF.md). Nothing leaves stock informally.

### 8. Open decisions and next actions

Each missing input, pending approval, open exception decision and known gap, with an owner and what it unblocks.

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. **Start from a firm reservation**; without one, send the order back to the ATP check.
2. **If prerequisites are missing.** If any of these is missing (firm reservation, verified address, current QMS hold register, booking authority for the route's mode, a named custodian or an independent verifier), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or a physical observation: a missing approval blocks use, not drafting. Nothing is picked, booked or handed over on an assumption: an Unknown reservation, hold or custody state is treated as the safe state (not reserved, held, not confirmed contained), never as clear.
3. **Prepare** steps 1 to 3, pick lists and the booking intent; the custodian picks, packs and hands over.
4. **Hold the door**: run step 9 with the custodian present and report pass or block directly to them.
5. **Track, log and close**: raise exceptions as they appear with one owner, send facts to CX, hand POD and residuals to CX and Finance, close only with evidence.

**What the agent may do alone.** Prepare pick lists, pack lists and booking intents; run steps 1 to 3, 5, 9 and 11; raise and chase exceptions; initiate authorised containment (stop allocation, pick and dispatch of affected items) and notify Quality immediately; draft facts for CX.

**What the agent may not do alone.** Make or change a customer promise; handle goods physically (the custodian does); book outside the route's mode (in SUPERVISED, each booking needs exact human approval); rebook after an unclear result; substitute an item, revision or lot without an approved decision and fresh checks; lift or reinterpret a hold; contact the customer (CX, XFI-06) or offer a remedy (CX and Finance, ADR-018); close on POD alone; delete an exception. Approvers: the route's named approver for bookings; Quality for anything held; Finance for cost.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is picked, booked, handed over or closed while a gate for that step is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Original confirmed date recorded and never overwritten; any revised date has a reason.
- [ ] Reservation ID, state, expiry and as-of recorded, or marked Unknown with the ATP check named as the next action.
- [ ] Every hold check recorded carries a QMS revision and time.
- [ ] Every exception has one owner, a due date and custody state; containment claims rest on physical evidence.
- [ ] Transferred or unknown-custody units recorded as not confirmed contained.
- [ ] No Ops promise, remedy or customer contact is drafted; customer facts go to CX.
- [ ] Outcome record separates booking, handover, delivery and acceptance; OTIF measured against the original date.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before goods are picked, booked, handed over or the order is closed)

- [ ] Pick started only on a firm, current reservation.
- [ ] Hold checked at pick and again at the dispatch boundary, both passed, with QMS revision and time.
- [ ] Scan file verified by someone other than the picker.
- [ ] Booking matches an exact approval or a human booking; unknown outcomes were not retried.
- [ ] Customer contact went through CX.
- [ ] Order closed only with residuals and exceptions owned.

## Worked example

*Fictional example. Fernhill Software Ltd, its customers and every figure below are invented for illustration.*

**Order ORD-2026-1184**, customer C-0412 (a heating firm with 14 engineers): 12 Field Kits, delivery Thursday 3 December 2026 so engineers have them before their Setup Day on 9 December. Reservation RSV-2026-0318, firm, line 1 12 FK-T8 and line 2 12 FK-ACC at SKU level, made 30 November at 09:20 after the ATP check; the head of growth confirmed 3 December to the customer after the reservation was firm. Original confirmed date: 3 December. Custodian: operations assistant. Courier booking: L1 SUPERVISED.

**Wednesday 2 December.**

- 10:40 Steps 1 to 3 pass (reservation revision 2; address verified 30 November; QMS revision 14, no holds).
- 11:00 to 13:30 Operations assistant picks and scans 12 FK-T8 serials and 12 FK-ACC packs from lot A-2611; the shared reviewer agent matches the scan file to the reservation; four cartons packed, pack list records serials and lot.
- 13:45 Finance and operations manager approves exact booking intent BK-INT-2026-0412 (SUP-031, next-day tracked, £38.40 plus VAT, collection 16:00 to 17:00); read-back shows booking accepted.
- 14:10 SUP-022 tells the Head of Product that some vehicle chargers in batch A-2611 may overheat. Hold QH-2026-03 revision 1 is issued: FK-ACC lot A-2611, all units.
- 15:45 **Step 9, dispatch boundary check**, operations assistant at the cartons: QMS revision 15 shows the hold. Block; the cartons do not leave.
- 15:50 Ops initiates authorised containment: the agent stops allocation and pick of A-2611; the operations assistant moves 39 shelf units and the 12 packed packs to quarantine location QUAR-01 and photographs the labelled shelf; Head of Product, CX lead and finance and operations manager notified.
- 16:05 Handover declined to the driver. The booking is recorded as not executed only after the portal read-back ("collection failed", £8 fee), not from the driver's word.

**Lot A-2611 accounting (60 units received 24 November).** 39 on the shelf, now quarantined; 12 in the packed cartons, now quarantined; 9 shipped on 30 November and 1 December in nine orders between ORD-2026-1171 and ORD-2026-1181 (the 27 November count had found all 60 on the shelf). The 9 shipped units are transferred: recorded **not confirmed contained**. The Head of Product decides scope and any recall; the CX lead owns any customer notice; Ops supplies the order and serial list and makes no customer contact.

**Recovery.** Tablets are not on hold and are separable from the accessories. FK-ACC lot A-2610 is the same approved part from an unheld lot, but eligible FK-ACC falls to 22 against 34 active reservations and a buffer of 10: ATP is zero, new accessory promises are blocked, and every accessory reservation is flagged, not freed or double counted. The finance and operations manager, who owns resource priorities, approves the agent's proposal to allocate 12 from A-2610 to ORD-2026-1184 (earliest confirmed date), leaving exactly the buffer. The other 22 reserved units stay as obligations awaiting supply, and the CX lead and head of growth receive the affected orders (EX-2026-044). Repack from 16:30 with fresh steps 3 to 6 (step 3 at 16:30, QMS revision 15: A-2610 not held; scan file reverified by the shared reviewer agent); new exact booking approved by the finance and operations manager 3 December 08:30, read back as accepted; step 9 passes at 15:40 (QMS revision 15, still current); handover 16:10 by carrier scan; POD 4 December 11:02.

**Outcome record.** Revised date: 4 December, reason hold QH-2026-03 at dispatch (EX-2026-041), confirmed by the head of growth as contracting owner; the original 3 December stays on the order. Booking accepted 3 December 08:30; handed over 3 December 16:10; delivered 4 December 11:02 (POD), 12 of 12, nothing owed. Acceptance: at the Setup Day on 9 December against the signed sheet, not by POD. OTIF against the original date: N; against the revised date: Y. The CX lead told the customer on 2 December at 17:00. Setup Day unaffected. POD went to Finance as evidence; invoicing follows the contract.

**Exception log extract.**

| ID | Category | Units | Custody | Owner | Due | Status |
|---|---|---|---|---|---|---|
| EX-2026-041 | Hold at dispatch, ORD-2026-1184 | 12 FK-ACC, lot A-2611 | Quarantined QUAR-01 (photographed) | Finance and operations manager | 4 Dec 2026 | Resolved 4 Dec (repacked, delivered) |
| EX-2026-042 | Held lot already shipped | 9 FK-ACC, lot A-2611 | With customers: not confirmed contained | Head of Product (scope; the single owner); CX lead notified for customers | 4 Dec 2026 (scope decision) | Open |
| EX-2026-043 | Failed collection fee | £8 | Not applicable | Finance and operations manager, to Finance | 9 Dec 2026 | Resolved |
| EX-2026-044 | Accessory reservations without eligible supply | 22 FK-ACC on other open orders | Not allocated | Finance and operations manager (supply, after Head of Product assesses SUP-022); CX lead notified for customers | 7 Dec 2026 (supply plan) | Open |

If the Head of Product later lifts QH-2026-03, the 51 quarantined units return to normal checks; nothing blocked is replayed automatically and any new order using them starts again at step 1.

**Honest gap:** step 9 ran 15 minutes before collection, so a hold issued in that window would have been missed; the operations assistant now also opens the hold register at the moment of handover. The stock record cannot block a pick by lot, so step 3 relies on people. Owner: finance and operations manager with the CTO; review 31 January 2027.

**Open decisions and next actions.**

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Decide scope and any recall for the 9 shipped A-2611 units (EX-2026-042) | Head of Product | Customer notice by the CX lead; closing EX-2026-042 | OPEN |
| 2 | Supply plan for the 22 reserved FK-ACC units (EX-2026-044) | Finance and operations manager | New accessory promises; closing EX-2026-044 | OPEN |
| 3 | Assess whether the stock record can block a pick by lot | Finance and operations manager with the CTO | Removing reliance on people at step 3 | OPEN, review 31 January 2027 |

## Common mistakes

- **Checking the hold once.** A pass at pick says nothing about a hold issued an hour later.
- **Treating "acknowledged" as contained.** A hold everyone has read can still leave in a van.
- **Overwriting the promised date.** It makes OTIF look perfect and hides the miss.
- **Rebooking after a timeout.** Read back first; otherwise two collections, two charges.
- **Swapping in "the same thing".** Another revision is a substitution; even another lot needs fresh checks.
- **Closing on POD.** Delivered is not accepted; residuals and damage may still be open.
