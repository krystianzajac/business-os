# Supplier scorecard

Executes routes O02 (supplier qualification and performance drift), O03 (PO lifecycle), O05 (receipt) and O11 (cost and continuity improvement). Built on the "Supplier reliability" measure in [SCORECARD.md](../SCORECARD.md); uses suppliers approved through [supplier onboarding and due diligence](SUPPLIER_ONBOARDING_AND_DUE_DILIGENCE.md); feeds the [business continuity plan](BUSINESS_CONTINUITY_PLAN.md) and the [cost-to-serve calculator](COST_TO_SERVE_CALCULATOR.md).

## Purpose

A scorecard tells you, from records rather than impressions, which suppliers keep their promises, which ones send faulty goods and which ones you depend on too much. It gives each supplier one quarterly view: delivery reliability against the date they originally confirmed, quality, responsiveness, cost variance, documentation and continuity risk, each with its denominator. It then proposes a proportionate action.

The scorecard is evidence for decisions, not a decision engine. A low rating never automatically delists a supplier, changes a contract or moves orders elsewhere; those are consequential changes that need their own approval.

## When to use (and when not)

Use it:

- quarterly for every approved supplier with at least one due PO line in the quarter;
- before renewing a contract, changing volumes between suppliers or approving a supplier's scope extension;
- after a material incident (a recall, a lost shipment, a defective lot), as an interim update.

Do not use it:

- to score a supplier on fewer data points than it pretends to have; show the denominator and let a small count speak for itself;
- for one-off purchases outside the vendor master;
- to judge a supplier on dates you changed, or on rejections caused by your own handling.

## Inputs and evidence

| Input | Source |
|---|---|
| PO lines due in the period, with original confirmed date and any revised date | Purchasing record (PO revision history) |
| Receipts: date, accepted quantity, restricted or rejected quantity | Receipt records (O05) |
| Inspection records: units inspected, units rejected, inspection method | QMS or receipt inspection log |
| NCRs and corrective action requests raised against the supplier | QMS (Quality owner) |
| Query log: date raised, date of useful answer | Board or shared mailbox with timestamps |
| Invoice price against PO price, credits | Finance three-way match exceptions |
| Document completeness: delivery notes, serial lists, conformity documents | Receipt records |
| Continuity indicators: single-source status, lead-time trend, financial notices | Onboarding record, official register, business continuity plan |

## Template

### 1. Header

| Field | Entry |
|---|---|
| Period (quarter, start and end dates) | |
| Sources and as-of times | |
| Prepared by | |
| Verified by (separate identity, samples raw records) | |
| Reviewed with (Ops owner; Quality owner for quality rows) | |

### 2. Measures per supplier (spreadsheet columns)

| Column | Heading | Formula or rule |
|---|---|---|
| A | Supplier ID | |
| B | Due PO lines (original confirmed date in period) | Count from PO history; cancelled-by-us lines excluded and listed separately |
| C | Lines on time and in full against original date | Accepted quantity in full on or before original confirmed date |
| D | OTIF % (original) | `=IF(B2=0,"NO DATA",C2/B2)` |
| E | OTIF % (revised date), shown separately | `=IF(B2=0,"NO DATA",revised_on_time/B2)` |
| F | Units inspected | |
| G | Units rejected | |
| H | Units received | |
| I | Inspection coverage % | `=IF(H2=0,"NO DATA",F2/H2)` |
| J | Defect rate % | `=IF(F2=0,"NO DATA",G2/F2)` |
| K | Queries raised | |
| L | Queries answered within agreed time | Agreed time from the profile, for example two working days |
| M | Responsiveness % | `=IF(K2=0,"NO DATA",L2/K2)` |
| N | Invoiced value | |
| O | Unagreed price variance value | Invoice above PO price without an approved revision |
| P | Cost variance % | `=IF(N2=0,"NO DATA",O2/N2)` |
| Q | Receipts with complete documents / all receipts | `=IF(receipts=0,"NO DATA",complete/receipts)` |
| R | Continuity risk (low, medium, high) with reason | Single source, lead-time trend, financial notice |
| S | Open NCRs and actions | QMS references |

"NO DATA" is not zero and not 100%. A supplier with no inspected units has an unknown defect rate.

### 3. Weighted score

Each measure converts to points 0 to 4 by band, then is weighted. Weights come from the private profile; the default below suits a goods supplier.

| Measure | Weight | 4 points | 3 | 2 | 1 | 0 |
|---|---|---|---|---|---|---|
| OTIF % (original date) | 35% | at least 98% | 95% to under 98% | 90% to under 95% | 80% to under 90% | under 80% |
| Defect rate % | 30% | at most 0.5% | over 0.5% to 1% | over 1% to 2% | over 2% to 5% | over 5% |
| Responsiveness % | 15% | at least 95% | 85% to under 95% | 70% to under 85% | 50% to under 70% | under 50% |
| Cost variance % | 10% | 0% | over 0% to 0.5% | over 0.5% to 1% | over 1% to 3% | over 3% |
| Documents complete % | 10% | 100% | 95% to under 100% | 90% to under 95% | 80% to under 90% | under 80% |

Score = sum of (points x weight) / sum of weights for measures that have data, x 25, giving 0 to 100. Spreadsheet: `=SUMPRODUCT(points,weights*(points<>"NO DATA"))/SUMPRODUCT(weights*(points<>"NO DATA"))*25`. Show the weight actually used beside the score: a score on 55% of the weight is weaker evidence than a score on 100%. For a service supplier (courier, fleet), replace defect rate with the service equivalent, such as damaged or lost consignments per consignment, and say so. For a carrier, use: delivered on the planned date, damaged or lost per consignment, query response, invoice against quote, and proof of delivery complete. Choose the carrier and transport mode per lane on cost, time, risk, tracking, insurance and emissions, and retest the choice yearly.

Continuity risk is not in the score. It is reported beside it, because a reliable single source can still be a large risk.

### 4. Rating and proposed action

| Score | Rating | Proposed action (each needs the stated approver) |
|---|---|---|
| 85 to 100 | Preferred | Continue; consider for scope extension (Ops owner) |
| 70 to under 85 | Approved | Continue; raise specific improvement request (Ops Lead may send through verified channel) |
| 50 to under 70 | Watch | Improvement plan with dates; tighten inspection (Quality owner decides inspection); review next quarter |
| Under 50 | At risk | Review meeting; consider requalification or alternate source (Ops owner; contract changes through Legal; volume shifts are consequential O03 decisions) |

Any open safety-related NCR overrides the band: the Quality owner decides the supplier's status for affected items.

### 5. Actions log

| Supplier | Finding | Action | Owner | Approver | Due | Evidence of closure |
|---|---|---|---|---|---|---|

### 6. Open decisions and next actions

Each missing extract, NO DATA measure to fill, pending review or approval and open question, with an owner and what it unblocks.

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. **Extract.** After quarter end, pull PO lines by original confirmed date, receipts, inspection counts, NCRs, query timestamps and match exceptions. Record the as-of time of each extract.
2. **If prerequisites are missing.** If any of these is missing (PO history with original confirmed dates, receipt and inspection records, NCRs, query timestamps, matched invoices, the profile's weights and agreed response time), do not wait silently: proceed with labelled assumptions in its place (NO DATA for any measure, never an estimate), and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or a physical observation: a missing approval blocks use, not drafting.
3. **Calculate.** Fill section 2 per supplier. Use the original confirmed date for OTIF; show the revised-date figure separately, never instead.
4. **Mark gaps.** Where a measure has no data, write NO DATA, exclude its weight and show the weight used. Note sampling bias, such as inspecting only first deliveries.
5. **Score and band.** Fill sections 3 and 4 and draft actions with owners.
6. **Verify.** A separate verifier samples at least five raw PO lines and two receipts per supplier back to source and rechecks the formulas and denominators.
7. **Review.** The Ops owner reviews ratings and actions; the Quality owner reviews defect and NCR rows. Consequential actions go to their own route.
8. **Share.** Where the profile allows, send each supplier its own figures only, through the verified contact channel, after review.

**What the agent may do alone.** Extract and calculate, mark gaps, draft ratings and actions, request missing data internally, and send a reviewed improvement request to a supplier through its verified channel where the route allows external messages.

**What the agent may not do alone.** Delist, suspend or approve a supplier; move volume between suppliers; change contract terms or prices; raise or close an NCR; change inspection levels; change a confirmed date in the PO history; or treat missing data as good performance. Ratings are approved by the Ops owner; quality findings and inspection levels by the Quality owner; contract changes by Legal or the delegated owner.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used, acted on or shared with a supplier while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Sources and as-of times recorded for every extract.
- [ ] OTIF uses the original confirmed date; revised-date figure is separate.
- [ ] Every percentage shows its numerator and denominator.
- [ ] Missing data is NO DATA, its weight excluded and the weight used shown.
- [ ] Inspection coverage is shown beside the defect rate.
- [ ] Our own cancellations and handling damage are excluded and listed, or the scorecard states there were none.
- [ ] Points match the bands, and each score's arithmetic is shown.
- [ ] Continuity risk is reported separately from the score.
- [ ] Every proposed action has an owner, due date and the right approver.
- [ ] No automatic delisting, volume shift or contract change.
- [ ] Missing prerequisites, pending reviews and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used, acted on or shared)

- [ ] Verifier sampled raw records and recorded the sample.
- [ ] The Ops owner has approved ratings and actions; the Quality owner has reviewed defect and NCR rows.
- [ ] Figures go to a supplier only after review, through its verified contact channel, and only its own.

## Worked example

*Fictional example. Fernhill Software Ltd, its suppliers and every figure below are invented for illustration.*

**Q3 2026 (1 July to 30 September).** Extracts taken 2 October 2026 at 09:00 from the inventory and purchasing module, the QMS register and the shared purchasing mailbox. Prepared by the Ops Lead agent; verified by the shared reviewer agent (sampled 5 PO lines and 2 receipts per supplier); reviewed by the finance and operations manager, with the Head of Product for quality rows. SUP-040 (van lease) has no PO lines in the quarter and is reviewed annually. Fernhill cancelled or rescheduled no lines in Q3 and recorded no handling damage of its own, so nothing is excluded.

**Measures.**

| Measure | SUP-014 tablets | SUP-022 accessories | SUP-031 courier |
|---|---|---|---|
| Due lines (original date) | 9 | 6 | 118 consignments |
| On time in full (original) | 7 (77.8%) | 6 (100%) | 112 (94.9%) |
| On time in full (revised) | 9 (100%) | 6 (100%) | n/a |
| Units received / inspected / rejected | 140 / 140 / 2 | 150 / 30 / 0 | n/a |
| Inspection coverage | 100% | 20% | n/a |
| Defect rate | 1.4% | 0% (on 20% sample) | 1 damaged of 118 (0.8%) |
| Queries answered in 2 working days | 5 of 6 (83.3%) | 2 of 2 (100%) | 3 of 4 (75.0%) |
| Unagreed price variance | £0 of £32,340 | £36 of £2,700 (1.3%) | NO DATA (invoices not yet matched by consignment) |
| Documents complete | 8 of 9 (88.9%) | 6 of 6 (100%) | 118 of 118 (100%) |
| Continuity risk | High: single source, worst-case lead time rose from 15 to 35 days | Low: two other stockists | Medium: no second courier account |

**Scores.**

| Supplier | Points (OTIF, defect, response, cost, docs) | Weight used | Score | Rating |
|---|---|---|---|---|
| SUP-014 | 0, 2, 2, 4, 1 | 100% | (0x35+2x30+2x15+4x10+1x10)/100 x 25 = 35.0 | At risk |
| SUP-022 | 4, 4, 4, 1, 4 | 100% | (4x35+4x30+4x15+1x10+4x10)/100 x 25 = 92.5 | Preferred |
| SUP-031 | 2, 3, 2, NO DATA, 4 | 90% | (2x35+3x30+2x15+4x10)/90 x 25 = 63.9 | Watch |

SUP-014's two late lines were delivered within the revised dates it gave, which is why the revised-date OTIF is 100%; the original-date figure is the one scored. Using the revised date would have rated SUP-014 as Approved and hidden the lead-time trend.

**Actions.**

| Supplier | Action | Owner | Approver | Due |
|---|---|---|---|---|
| SUP-014 | Review meeting on lead-time commitments; proceed with alternate source onboarding (ON-2026-06) | Finance and operations manager | Finance and operations manager as Ops owner; any contract change through Legal | 31 Oct 2026 |
| SUP-014 | Ask for serial lists with every delivery (one missing) | Ops Lead agent, verified channel | Finance and operations manager (reviewed request) | 9 Oct 2026 |
| SUP-022 | Ask for credit of £36 price variance; price rise had no notice | Finance via match exception | Finance | 16 Oct 2026 |
| SUP-031 | Match courier invoices to consignments so cost variance can be scored | External accountant with operations assistant | Finance | 30 Nov 2026 |
| SUP-031 | Explore a second courier account (business continuity plan) | Finance and operations manager | CEO, if above routine limits | 31 Dec 2026 |

No supplier was delisted and no volume moved; the alternate source for SUP-014 follows its own onboarding and approval.

**Honest gap:** SUP-022's 0% defect rate rests on inspecting 20% of units, all from the first two deliveries, so it says little about later lots. The Head of Product decided to keep the sample but spread it across every delivery from Q4.

**Open decisions and next actions.**

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Match SUP-031 invoices to consignments | External accountant with operations assistant | SUP-031 cost variance, now NO DATA | OPEN, due 30 Nov 2026 |
| 2 | Spread SUP-022 inspection across every delivery from Q4 | Operations assistant, as decided by the Head of Product | A defect rate that covers later lots | OPEN |

## Common mistakes

- **Scoring against the revised date.** It rewards suppliers for moving their promises; keep the original.
- **Missing data scored as zero or as perfect.** Both distort the ranking; exclude and disclose.
- **Defect rate without inspection coverage.** A low rate on a tiny sample is not a good result.
- **Penalising the supplier for your own changes.** Lines you cancelled or rescheduled come out of the denominator, with a list.
- **Hiding continuity risk inside a good score.** A perfect single source can still stop your business.
- **Treating the band as the decision.** The scorecard proposes; approvers decide, and contract changes go through Legal.
