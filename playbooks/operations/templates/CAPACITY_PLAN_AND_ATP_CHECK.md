# Capacity plan and available-to-promise check

Executes routes O01 (planning), O04 (production and capacity), O06 (stock and ATP) and O08 (field and service). Uses [STOCK_COUNT_PROCEDURE.md](STOCK_COUNT_PROCEDURE.md) for trusted on-hand; feeds [ORDER_TO_DELIVERY_AND_EXCEPTION_LOG.md](ORDER_TO_DELIVERY_AND_EXCEPTION_LOG.md) and the GTM quote or order.

## Purpose

This template answers two questions that small businesses usually answer from memory: "how much can we make, supply or deliver over the coming weeks?" (the capacity plan) and "can we promise this order, for this date, right now?" (the available-to-promise or capable-to-promise check). It turns CORE_RULES rule 6 and the XFI-01 reservation rule into a routine: on-hand is not available, an inbound purchase order is not stock, a reservation is not a promise, and nobody promises what is not reserved.

The output is a dated answer with a reservation ID, a state (available, conditional, firm, expired, cancelled) and an expiry. The contracting owner in GTM or CX uses that answer to make or decline the customer promise. Ops never makes the customer promise itself.

## When to use (and when not)

Use it:

- weekly, to refresh the rolling capacity plan for stock, people, vehicles and visit slots;
- for every order or quote that needs a delivery date, a quantity or a visit slot;
- when a hold, count variance, supplier delay or absence changes what is available, to re-check existing reservations;
- for service and digital businesses, using the capacity half only (person-hours, visit slots, licence seats).

Do not use it:

- to justify a purchase. Demand forecasts go to O01 and O03; this check reserves existing or reliably dated supply;
- to count stock. If the system quantity is in doubt, run the stock count first and treat the line as unavailable until it is reconciled;
- as customer communication. The answer goes to the contracting owner, not the customer.

## Inputs and evidence

| Input | Source | Freshness rule |
|---|---|---|
| On-hand by SKU, revision, location, lot or serial | Authoritative stock record | As-of time recorded; stale beyond the profile limit blocks new promises |
| Restricted stock (quarantine, Quality hold, inspection pending, damaged, expired, unknown custody) | Stock record plus QMS hold register | Current hold revision; missing or conflicting hold source blocks |
| Active reservations with IDs, quantities, expiry | Stock record or reservation register | Current |
| Protected buffer | Private profile (`stock_buffer` policy) | Current policy version |
| Inbound supply: open POs, supplier acknowledgement, ETA | Purchasing record, supplier confirmation | Acknowledged ETA only; unacknowledged is an estimate |
| Capacity calendar: people, skills, vehicles, equipment, slots | Visit or production calendar, leave record | Current |
| Constraints: travel limits, servicing, maintenance, site access | Fleet and site records, policy | Current |
| Order or quote request | GTM or CX record with demand ID | Single demand ID, deduplicated across channels |

## Template

### 1. Rolling capacity plan (weekly, spreadsheet columns)

| Column | Heading | Rule or formula |
|---|---|---|
| A | Week commencing | Monday date |
| B | Resource (SKU, person, vehicle, slot type) | One row per resource |
| C | Unit | Units, visit days, hours |
| D | Gross capacity | Stock: eligible on-hand at start; people: contracted days |
| E | Less: leave, servicing, maintenance, training | From calendars |
| F | Less: existing firm bookings or reservations | From reservation register |
| G | Less: protected buffer | From policy (stock buffer, corrective visit slot, incident cover) |
| H | Free capacity | `=MAX(0,D2-E2-F2-G2)`; if `D2-E2-F2-G2<0`, flag OVERBOOKED and block new promises |
| I | Conditional inbound or extra capacity | Acknowledged inbound POs, agreed overtime; never added to H |
| J | Forecast demand (probability-weighted) | From O01; for planning only |
| K | Gap | `=H2+I2-J2`; negative means shortage action to O01 or O03 |
| L | Owner and action | Named owner, due date |

### 2. Available-to-promise check (stock, one row per SKU line)

| Field | Entry | Rule |
|---|---|---|
| Check ID, as-of time | | |
| Demand ID, requested quantity, requested date | | One demand ID only |
| SKU, revision, location | | Exact revision required by the order |
| On-hand (custody verified) | | From stock record |
| Restricted (distinct union) | | Count each unit once even if it has two restrictions |
| Eligible on-hand | | `= on-hand - restricted` |
| Active reservations against eligible | | Do not subtract held reserved units twice |
| Protected buffer | | |
| ATP now | | `=MAX(0, eligible - reservations - buffer)`; if eligible minus reservations is negative, or data stale, result is BLOCKED, not zero |
| Conditional future ATP | | Acknowledged inbound by date, stated as conditional with its source |
| Answer | | AVAILABLE, CONDITIONAL (date and dependency), NOT AVAILABLE, BLOCKED (reason) |
| Reservation ID, state, quantity, lot or serial, expiry | | Created only if AVAILABLE and route permits |

### 3. Capable-to-promise check (service capacity, one row per slot)

| Field | Entry |
|---|---|
| Slot (date, resource, skill) | |
| Gross available | |
| Less leave, vehicle or equipment unavailability | |
| Less existing bookings | |
| Less protected buffer (corrective visits, incident cover) | |
| Travel and site constraints met (evidence) | |
| Free (Y/N) | |
| Reservation ID, expiry | |

### 4. Answer to the contracting owner

| Field | Entry |
|---|---|
| Demand ID and customer reference | |
| Lines and slots with answer, reservation IDs and expiry | |
| What is firm, what is conditional, and on what | |
| What would invalidate it (hold, count, cancellation, absence) | |
| Next re-check point (promise boundary and dispatch boundary) | |
| Statement | "Reservation, not a promise. The contracting owner decides the customer commitment." |

### 5. Reservation lifecycle log

| Reservation ID | State | Quantity reserved | Converted (picked, booked, delivered) | Unknown | Released (verified unused only) | Remaining | Evidence | Owner |
|---|---|---|---|---|---|---|---|---|

Release rule: releasable = `MAX(0, reserved - converted - unknown)` and only once the unused quantity is verified. An expired reservation with unknown conversion stays held.

### 6. Open decisions and next actions

Each stale or missing source, pending confirmation, shortage action and known gap, with an owner and what it unblocks.

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. **Refresh the plan.** Weekly, read the stock record, hold register, reservations, inbound POs and calendars; fill section 1 for the next horizon (at least the longest replenishment lead time). Flag any OVERBOOKED row and every negative gap with an owner.
2. **Receive a request.** Confirm one demand ID, the exact SKU revision and the requested date. Reject duplicates across channels.
3. **Check freshness.** If the stock record, hold source or calendar is stale, conflicting or unavailable, answer BLOCKED and say why.
4. **If prerequisites are missing.** If any of these is missing (current stock record, current QMS hold revision, reservation register, protected buffer policy, capacity and leave calendars, supplier acknowledgement for inbound supply), do not wait silently: proceed with labelled assumptions in its place for the capacity plan, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or a physical observation: a missing approval blocks use, not drafting. An ATP or CTP answer never rests on an assumption: an Unknown stock, hold, custody or reservation state is treated as unavailable, and the answer is BLOCKED with the missing source named.
5. **Compute ATP and CTP.** Fill sections 2 and 3. Inbound supply goes only in the conditional column.
6. **Reserve.** Where the answer is AVAILABLE and the route permits, create the reservation in the authoritative record with an expiry; read it back.
7. **Answer.** Send section 4 to the contracting owner with the reservation IDs and conditions. Record the acknowledgement.
8. **Re-check.** Re-check the reservation, hold revision and custody at the promise boundary and again before pick or dispatch (ORDER_TO_DELIVERY). If a reserved unit becomes held, flag the promise, keep the obligation for reallocation and tell the contracting owner.
9. **Release.** On cancellation or expiry, release only verified unused quantity and log it in section 5.

**What the agent may do alone.** Read sources; compute the capacity plan and ATP or CTP; answer BLOCKED or NOT AVAILABLE; draft reservations; create, read back and expire reservations where the route's authority record allows it; flag invalidated reservations; propose shortage actions.

**What the agent may not do alone.** Make or imply a customer promise; count inbound POs, forecasts or restricted stock as available; reduce the protected buffer; allocate held, quarantined or unknown-custody stock; release a reservation with unknown conversion; override another reservation to fit a new order; change a stock quantity; book overtime or extra capacity. The contracting owner (GTM or CX) makes the promise; the Ops owner approves buffer changes under the authenticated policy; the resource owner confirms people and vehicle capacity; Quality alone lifts holds.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and no answer is sent or relied on, and no reservation released, while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every figure has a source and as-of time; stale or missing sources produced BLOCKED, not a number.
- [ ] Restricted stock is a distinct union; no unit subtracted twice.
- [ ] ATP uses eligible on-hand minus active reservations minus buffer, never on-hand.
- [ ] Inbound supply appears only as conditional, with its acknowledgement reference.
- [ ] CTP subtracts leave, servicing, existing bookings, travel limits and a buffer.
- [ ] Each AVAILABLE answer names a reservation ID, state and expiry.
- [ ] The answer says "reservation, not a promise" and names the contracting owner.
- [ ] Re-checks at the promise and dispatch boundaries are scheduled.
- [ ] No release is proposed for unknown quantity; unknown stays held.
- [ ] Missing prerequisites, pending confirmations and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the answer is sent or relied on, or a reservation is released)

- [ ] Each reservation was created under the route's authority and read back from the authoritative record.
- [ ] The resource owner has confirmed the people and vehicle capacity used.
- [ ] Any buffer change was approved by the Ops owner under the authenticated policy.
- [ ] The contracting owner's acknowledgement is recorded, and any customer promise followed a re-check.
- [ ] Releases cover verified unused quantity only.

## Worked example

*Fictional example. Fernhill Software Ltd, its customers and every figure below are invented for illustration.*

**Request.** Order ORD-2026-1184, received 30 November 2026 from customer C-0412, a heating firm with 14 engineers: 12 Field Kits requested for delivery on Thursday 3 December (courier dispatch by SUP-031 on Wednesday 2 December, so engineers have them before training), plus one Setup Day training visit (visit SD-118) on Wednesday 9 December 2026. The kits do not travel in the van. Contracting owner: head of growth (inside sales, annual Plus contract). The Ops Lead agent ran check ATP-2026-0441 at 09:20.

**Stock (FK-T8, configuration revision C, store room).**

| Item | Quantity | Source |
|---|---|---|
| On-hand, custody verified | 74 | Stock record as of 30 Nov 09:20, reconciled at the 27 November count |
| Restricted (returned units, inspection pending) | 4 | Stock record as of 30 Nov 09:20; QMS register revision 14, read 09:20, no active hold on revision C |
| Eligible on-hand | 70 | 74 minus 4 |
| Active reservations | 31 | Reservation register as of 30 Nov 09:20 |
| Protected buffer | 10 | Private profile `stock_buffer` policy, current version |
| ATP now | 29 | 70 minus 31 minus 10 |
| Conditional future ATP | 40 | PO-2026-078 for 40 FK-T8, ETA 8 December acknowledged by SUP-014 (acknowledgement filed on the PO in the purchasing record); conditional, not used |

Answer: AVAILABLE. Reservation RSV-2026-0318, line 1: 12 FK-T8 revision C, serials allocated at pick, state firm, expires 7 December 2026 if not picked; read back from the stock record at 09:35.

**Accessories (FK-ACC).** Stock record and QMS revision 14 as of 30 Nov 09:20: lot A-2610 22 units and lot A-2611 60 units (received 24 November from SUP-022, blind-counted at goods-in), none restricted, so 82 eligible. Active accessory reservations 31 (reservation register, same as-of), buffer 10 (`stock_buffer` policy), ATP 82 minus 31 minus 10 = 41. Answer: AVAILABLE. RSV-2026-0318 line 2: 12 FK-ACC at SKU level, state firm, same expiry, read back with line 1; the lot is allocated and recorded at pick.

**Setup Day capacity, week commencing 7 December.**

| Slot | Specialist 1 | Specialist 2 |
|---|---|---|
| Mon 7 | Booked | Not rostered |
| Tue 8 | Not rostered | Booked |
| Wed 9 | Free | Booked (site 35 minutes from C-0412 by the route planner, within the 60-minute shared-van limit in the fleet policy) |
| Thu 10 | Not rostered | Rostered, but van in for service: unavailable |
| Fri 11 | Protected corrective-visit buffer | Not rostered |

Source: visit calendar and leave record as of 30 Nov 09:20; van service date from the SUP-040 lease schedule. Gross 6 specialist-days, less 1 for van service, less 3 booked, less 1 buffer: 1 free, Wednesday 9 December, specialist 1. Reservation RSV-2026-0319 created in the visit calendar for specialist 1 and the van, state firm, expiry 2 December unless the contracting owner confirms; read back at 09:38, and the customer success lead confirmed the specialist and van capacity at 09:40.

**Answer sent at 09:41.** Both reservations, their expiry, and the conditions: Wednesday works only because both specialists share the van that day; any change to the other Wednesday job re-opens this check. Statement: reservation, not a promise. The head of growth confirmed the 3 December delivery date and the 9 December visit to the customer at 11:05, only after re-checking that RSV-2026-0318 was firm and RSV-2026-0319 still current; the agent recorded the acknowledgement. The dispatch re-check is scheduled in ORDER_TO_DELIVERY.

**Honest gap:** the visit calendar has no lock, so two people could book the same Wednesday slot at once. Until it does, Setup Day reservations are made by one named person (the customer success lead) in sequence, and the agent reads the calendar back after each booking.

**Open decisions and next actions.**

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Find a visit calendar lock or a single booking queue | Customer success lead | Ending the one-person, in-sequence booking rule | OPEN |
| 2 | Confirm the 9 December visit to the customer, or let RSV-2026-0319 expire on 2 December | Head of growth | Visit SD-118 | DONE, 30 Nov 11:05 |

## Common mistakes

- **Promising on-hand.** Returned, held and reserved units sit in the same room; only eligible, unreserved stock above the buffer is available.
- **Counting the delivery that is "due Tuesday".** An inbound PO is conditional until received, counted and eligible.
- **Zero instead of BLOCKED.** A negative or stale result means the data is wrong; fix the data before answering.
- **Forgetting the van.** People capacity without vehicle, equipment or travel limits overbooks service days.
- **Spending the buffer.** The corrective-visit slot and the stock buffer exist for failures; using them for a sale removes the safety margin.
- **Treating the reservation as the promise.** The contracting owner decides, after re-checking.
- **Releasing on expiry without checking.** If anything was picked or booked against it, the unused quantity must be verified first.
