# Stock count procedure (inventory businesses only)

Executes routes O05 (receipt) and O06 (stock and ATP). Feeds [CAPACITY_PLAN_AND_ATP_CHECK.md](CAPACITY_PLAN_AND_ATP_CHECK.md) and the inventory accuracy measure in [../SCORECARD.md](../SCORECARD.md); variances and corrections go to Finance through the stock record.

## Purpose

A stock record is only as good as its last honest count. This procedure produces a blind physical count by a named person, compares it with a frozen system snapshot, investigates every variance outside tolerance with independent evidence, and changes the record only through an authorised, explained correction. It applies CORE_RULES rules 2, 6 and 13: a physical observation and a system quantity are different evidence, unknown custody is unavailable, and no one invents a count or adjusts stock to make a promise work.

The same blind method applies at goods-in: the receiver counts what arrived without seeing the expected quantity, then compares with the delivery note and purchase order.

## When to use (and when not)

Use it:

- for scheduled cycle counts (monthly for high-value or serialised lines, quarterly for the rest, or as the profile sets);
- for a full count at year end or when Finance or the auditor asks;
- for a trigger count: negative or impossible stock, a failed pick, a hold, a suspected loss, or before a large promise;
- at goods-in for every delivery (O05), using sections 2 and 3.

Do not use it:

- if you hold no stock (pure service or digital businesses use the capacity half of the ATP template instead);
- to "true up" stock to match a sale or a promise. Investigate the variance; never adjust to fit;
- to replace Quality inspection. A count confirms quantity and identity, not acceptance.

## Inputs and evidence

| Input | Source |
|---|---|
| Frozen snapshot by SKU, revision, location, lot or serial, with time | Authoritative stock record |
| Open transactions at snapshot time (picks, receipts, transfers, returns) | Stock record |
| Hold and restriction list | QMS register |
| Count tolerance by SKU class | Private profile (`count_tolerance` policy) |
| Named counter and independent second counter | Ops owner's roster |
| Location list, including vehicles, demo kit and off-site custody | Stock record and custody log |

## Template

### 1. Count header

| Field | Entry |
|---|---|
| Count ID, type (cycle, full, trigger, goods-in) | |
| Entity, location(s) | |
| Snapshot time; transactions frozen from to | |
| Counter (named human) | |
| Second counter for variances (different person) | |
| Reviewer of material variances (not a counter) | |
| Correction approver | |
| Tolerance applied per SKU class | |

### 2. Blind count sheet (counter sees no system quantity)

| Column | Heading | Rule |
|---|---|---|
| A | Location or bin | |
| B | SKU and revision | |
| C | Lot or serial (scanned or read) | Serialised: one row per serial |
| D | Counted quantity | Physical observation only |
| E | Condition (sealed, opened, damaged) | |
| F | Restricted marker seen (hold label, quarantine shelf) | |
| G | Counter initials, time | |

### 3. Comparison (filled after the count sheet is locked)

| Column | Heading | Formula or rule |
|---|---|---|
| H | System quantity at snapshot | From frozen snapshot |
| I | Variance | `=D2-H2` |
| J | Variance percentage | `=IF(H2=0,IF(D2=0,0,1),ABS(I2)/H2)` |
| K | Within tolerance | Serialised: `=IF(I2=0,"Y","N")`; others: `=IF(J2<=tol,"Y","N")` |
| L | Serial match (serialised only) | Serials in snapshot but not found; found but not in snapshot |
| M | Recount result (second counter) | Blind recount of every N line |
| N | Status | MATCH, RECOUNT MATCH, VARIANCE OPEN, RESOLVED |

### 4. Variance investigation

| Field | Entry |
|---|---|
| Line, SKU, lot or serial | |
| Variance after recount | |
| Checks made: unposted transactions, transfers, other locations, returns, picks in progress, custody log, CCTV or seal if policy allows | |
| Independent evidence found | |
| Cause (stated as found, or "not established") | |
| Restriction while open | Line restricted from ATP until resolved |
| Investigated by (not the person who caused or counted the variance where material) | |

### 5. Correction request

| Field | Entry |
|---|---|
| Correction type: transfer between locations, receipt or issue not posted, write-off, write-on | |
| Quantity and value (Finance-valued) | |
| Evidence references | |
| Requested by, approved by (authorised, separate) | |
| Posted in stock record, read-back | |
| Finance notified (reference) | |
| Process fix proposed (lesson) | |

### 6. Count summary

| Measure | Value |
|---|---|
| Lines counted / lines planned (coverage) | |
| Lines within tolerance / lines counted (accuracy) | |
| Absolute unit and value variance before and after correction | |
| Open variances, owner, due | |
| Stock value per stock record agreed to Finance's ledger figure (difference, owner) | |

### 7. Open decisions and next actions

Each open variance, pending recount, review or correction approval, missing input and process fix, with an owner and what it unblocks.

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. **Plan.** Propose the count list from the cycle schedule and triggers, with all custody locations (including vehicles and demo kit).
2. **If prerequisites are missing.** If any of these is missing (the count tolerance policy, a named counter and a different second counter, a reviewer who is not a counter, a correction approver, the full list of custody locations, a frozen snapshot), do not wait silently: proceed with labelled assumptions in its place for planning, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or a physical observation: a missing approval blocks use, not drafting. A quantity nobody has counted is Unknown and the line is restricted from ATP; an assumption never stands in for a count.
3. **Freeze.** At the agreed time, take the snapshot from the stock record, list open transactions and confirm with the Ops owner that movements are paused or logged.
4. **Prepare blind sheets.** Issue section 2 without system quantities to the named counter.
5. **Receive the count.** The counter returns the locked sheet. The agent does not edit it.
6. **Compare.** Fill section 3. Request a blind recount from the second counter for every line outside tolerance or with a serial mismatch.
7. **Restrict.** Mark every open variance line restricted in the ATP check and flag affected reservations.
8. **Investigate.** Assemble independent evidence in section 4 and route material variances to the reviewer.
9. **Request correction.** Draft section 5 for the approver; after posting, read the record back and notify Finance.
10. **Summarise.** Fill section 6 and feed the scorecard.

**What the agent may do alone.** Plan counts, take read-only snapshots, prepare blind sheets, compare, request recounts, mark lines restricted, gather evidence from records, draft corrections and summaries, and notify Finance of approved corrections.

**What the agent may not do alone.** Count, or record a quantity it did not receive from a named counter; edit a locked count sheet; post or approve a stock correction; close a variance without evidence; release a restriction to meet an order; verify a material discrepancy it helped investigate. Counting and recounting are human physical acts (CORE_RULES rule 8). The finance and operations manager, or the profile's correction approver, authorises corrections; a counter never verifies or approves their own material discrepancy; Finance values and posts any write-off.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and no correction is posted and no count result is used for ATP or Finance while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Snapshot time recorded and movements paused or logged.
- [ ] Count sheet was blind and locked before comparison; every counted quantity came from a named counter.
- [ ] Every custody location, including vehicles and demo kit, was in scope.
- [ ] Serialised lines matched serial by serial, tolerance zero.
- [ ] Every out-of-tolerance line has a blind recount by a named different person, recorded or requested.
- [ ] Open variances are restricted from ATP and affected reservations flagged.
- [ ] Each correction request states its evidence and names a separate approver.
- [ ] No correction was made to satisfy an order or promise.
- [ ] Coverage and accuracy reported with denominators.
- [ ] No separate stock or cost total is kept outside the authoritative records.
- [ ] Missing prerequisites, open variances, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before a correction is posted or the count is used)

- [ ] Every out-of-tolerance line has had its blind recount.
- [ ] Material variances were reviewed by someone who did not count them.
- [ ] Each correction was approved by its separate approver, posted, read back and notified to Finance.
- [ ] Count value agreed to Finance's ledger figure, with any difference owned.

## Worked example

*Fictional example. Fernhill Software Ltd, its customers and every figure below are invented for illustration.*

**Count SC-2026-11, monthly cycle count, Friday 27 November 2026, store room.** Snapshot 08:00 from the stock record; picks paused until 10:00, movements logged after that. Counter: operations assistant. Second counter: customer success lead. Reviewer: finance and operations manager reviewed the investigation; CTO (deputy Quality owner) confirmed no hold implications. Correction approver: finance and operations manager. Tolerance: FK-T8 serialised, zero; FK-ACC plus or minus 2 percent.

**Comparison.**

| SKU, location | Counted | System | Variance | Within tolerance | Status |
|---|---|---|---|---|---|
| FK-T8 rev C, store room, eligible shelf | 70 | 71 | minus 1 | N (serial ending 4417 not found) | VARIANCE OPEN |
| FK-T8 rev C, store room, returns shelf (inspection pending) | 4 | 4 | 0 | Y | MATCH |
| FK-ACC lot A-2610 | 22 | 22 | 0 | Y | MATCH |
| FK-ACC lot A-2611 (received 24 November, blind-counted at goods-in) | 60 | 60 | 0 | Y | MATCH |
| FK-T8 rev C, van VAN-01 (added during the count, see below) | 1 (serial 4417) | 0 | plus 1 | N (serial not in snapshot for this location) | RESOLVED |

**Recount.** The customer success lead blind-recounted the eligible shelf at 09:10: 70, serial 4417 still missing. The line was restricted in the ATP check at 09:15 and the agent confirmed no reservation had allocated serial 4417.

**Investigation.** No unposted pick, dispatch or return referenced 4417. The Setup Day kit bag is kept in the van, which was missing from the count list: a scope defect in this count. The agent added the van as a location at 10:40. At 11:30 the operations assistant counted the van on a blind sheet and found one FK-T8, serial 4417, sealed, in the kit bag; the customer success lead recounted it blind at 11:40 with the same result. A specialist had taken it as a spare for a visit on 20 November and the custody transfer to the van was never recorded. Cause: unrecorded transfer, not loss.

**Correction CR-2026-031.** Type: transfer store room to van location, quantity 1, no value change. Requested by the Ops Lead agent; approved by the finance and operations manager; posted and read back at 12:05; Finance notified as an information item (note to the external accountant, 27 November). The store room now shows 74 FK-T8 on-hand (70 eligible, 4 restricted), the figure used in the 30 November ATP check. The van unit is excluded from ATP by policy because the van is not a dispatch location.

**Summary.** Coverage 5 of 5 lines (4 planned, plus the van added during the count); accuracy 3 of 5 lines within tolerance before correction; absolute variance 2 units (minus 1 and plus 1, the same serial), nil after correction; value variance nil. Stock value agreed to Finance's ledger figure: Unknown until the external accountant produces the November ledger figure (open action 2). Lesson LES-OPS-2026-07 proposed: add the van as a counted custody location and require a transfer entry before any unit leaves the store room.

**Honest gap:** the operations assistant both picks and counts. For serialised lines the recount by the customer success lead and the serial-by-serial match compensate, but a fully independent counter is not available on most days. The Ops owner accepted this for now and asked for a quarterly count by the external accountant.

**Open decisions and next actions.**

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Add the van to every count list; require a transfer entry before a unit leaves the store room (LES-OPS-2026-07) | Finance and operations manager | Complete custody scope; SOP-OPS-003 change | OPEN |
| 2 | Agree the count value to the November ledger figure | External accountant | Closing the count's Finance gate | OPEN |
| 3 | Schedule a quarterly count by the external accountant | Finance and operations manager | An independent counter for serialised lines | OPEN |

## Common mistakes

- **Showing the counter the expected number.** People find what they expect; blind counts find what is there.
- **Forgetting vehicles and demo kit.** Stock outside the store room is still stock, and it is where units go missing.
- **Adjusting first, investigating later.** A write-off without investigation hides theft, mis-picks and process gaps.
- **Writing off a serialised unit as a quantity.** Serials must match one to one; "one tablet down" is not enough.
- **Counting during picking.** Without a frozen snapshot, timing differences look like losses.
- **Letting the counter close their own variance.** Material variances need a different reviewer.
- **Leaving a variance line available.** Until resolved, it is unknown custody and cannot be promised.
