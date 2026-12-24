# Cost-to-serve calculator

Executes route O11 (cost and continuity improvement), with O01 (planning) and the Finance interface in [../RECORDS.md](../RECORDS.md). Uses Finance-valued costs and the cost-to-serve measure in [../SCORECARD.md](../SCORECARD.md); feeds [CAPACITY_PLAN_AND_ATP_CHECK.md](CAPACITY_PLAN_AND_ATP_CHECK.md) and pricing work owned by Finance and GTM.

## Purpose

Most small businesses know their product margin and guess the rest. Cost-to-serve adds the operational costs that sit between the sale and an accepted delivery (picking, packing, courier, vehicle time, returns, rework, payment fees) and spreads them over the orders or jobs the customer actually accepted. The result shows which service lines, channels or customer types earn their keep and which are quietly subsidised.

The calculator is analysis, not a decision. It gives Finance and GTM evidence for pricing, minimum order and service-design choices, and gives Ops a baseline for a bounded improvement experiment. It never changes a price, a contract or a supplier term by itself (CORE_RULES rule 14; O11).

## When to use (and when not)

Use it:

- monthly, after Finance has closed the month and valued the costs;
- quarterly, for the supplier and cost review in O11;
- before proposing a change to fulfilment method, carrier, packaging, visit model or minimum order;
- after an incident or a run of returns, to size the cost of failure.

Do not use it:

- with unvalued or estimated costs presented as actuals. If Finance has not closed the month, label the run DRAFT;
- to set prices. Price belongs to Finance and GTM;
- to rank individual staff. Time drivers measure process, not people.

## Inputs and evidence

| Input | Source |
|---|---|
| Cost pools for the period, valued | Finance ledger and management accounts (lineage reference) |
| Landed cost of goods (price, inbound freight, duties) | Purchasing record, matched invoices |
| Accepted orders and jobs by service line | Order record, POD and customer acceptance (not shipped or booked) |
| Shipped but not yet accepted, cancelled, returned | Order record, exception log |
| Driver quantities: units handled, minutes logged, visit days, miles | Time log, visit calendar, mileage log |
| Revenue by service line | Finance (net of VAT and credits) |
| Allocation method agreed with Finance | Private profile or Finance memo |

## Template

### 1. Run header

| Field | Entry |
|---|---|
| Run ID, period, status (DRAFT or FINANCE-VALUED) | |
| Finance lineage reference | |
| Service lines in scope | |
| Denominator rule | Accepted orders or jobs in the period |
| Allocation method and owner | |
| Named owner of the company cost register, and date it was last agreed to the ledger | |
| Prepared by, checked by (separate) | |

### 2. Volumes sheet

| Cell | Item | Line 1 | Line 2 | Line 3 |
|---|---|---|---|---|
| Row 3 | Service line name | B3 | C3 | D3 |
| Row 4 | Orders or jobs shipped or attended | B4 | C4 | D4 |
| Row 5 | Orders or jobs accepted (denominator) | B5 | C5 | D5 |
| Row 6 | Units shipped | B6 | C6 | D6 |
| Row 7 | Units accepted | B7 | C7 | D7 |
| Row 8 | Ops minutes logged | B8 | C8 | D8 |
| Row 9 | Visit days (excluding rework) | B9 | C9 | D9 |
| Row 10 | Miles | B10 | C10 | D10 |
| Row 11 | Revenue (net) | B11 | C11 | D11 |

### 3. Cost pools sheet

| Column | Heading | Rule |
|---|---|---|
| A | Pool | One row per cost pool |
| B | Total (Finance-valued) | From ledger |
| C | Method | DIRECT (traced per order or unit) or ALLOCATED |
| D | Driver | Units shipped, minutes, visit days, miles, orders |
| E | Driver total | `=SUM` of the driver row on the volumes sheet, plus any non-line driver (for example rework days) |
| F | Rate | `=IF(C2="ALLOCATED",B2/E2,"")` |
| G, H, I | Allocated to line 1, 2, 3 | Direct: traced amount. Allocated: `=$F2*Volumes!B$x` for the driver row x |
| J | Check | `=B2-SUM(G2:I2)-K2`, must be 0 |
| K | Not allocated to a line (disclosed) | For example idle capacity, if Finance chooses not to load it |

Keep logistics visible as separate pools: inbound freight, duty and customs, storage, pick and pack, outbound carrier, returns, insurance. For field work, run own crew and contractor as two lines with the same acceptance measure, and include travel, idle time, supervision and rework in both.

### 4. Results sheet

| Row | Measure | Formula per line |
|---|---|---|
| 1 | Total cost to serve | `=SUM(Pools!G:G)` for that line |
| 2 | Cost per accepted order or job | `=Row1/Volumes!B5` |
| 3 | Revenue per accepted order or job | `=Volumes!B11/Volumes!B5` |
| 4 | Contribution per accepted order or job | `=Row3-Row2` |
| 5 | Cost per accepted unit | `=Row1/Volumes!B7` |
| 6 | Cost of failure (returns, rework, unaccepted shipments) | Sum of those pools and lines |

### 5. Disclosure and findings

| Field | Entry |
|---|---|
| Allocation choices and their effect | |
| Shipped but not accepted at period end (count and cost, included in pools) | |
| Costs excluded and why | |
| Mix changes versus prior period | |
| Confidence and missing data | |
| Finding | |
| Proposed bounded experiment (hypothesis, scope, duration, measure, stop condition, cost limit, owner) | |
| Consulted: Finance, GTM, Quality, CX as relevant | |

### 6. Open decisions and next actions

Each missing input, unvalued cost, pending agreement or approval and open question, with an owner and what it unblocks.

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. **Wait for Finance.** Start after month-end close; if not closed, label DRAFT.
2. **If prerequisites are missing.** If any of these is missing (Finance close and lineage reference, valued cost pools, an allocation method agreed with Finance, acceptance records, time, visit or mileage logs), do not wait silently: proceed with labelled assumptions in its place and label the run DRAFT, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or a physical observation: a missing approval blocks use, not drafting.
3. **Collect volumes.** Fill section 2 from order, acceptance, time, visit and mileage records. The denominator is accepted orders or jobs; shipped but unaccepted work stays in the costs and is disclosed.
4. **Load pools.** Enter Finance-valued totals with the lineage reference; trace direct costs; apply the agreed allocation method.
5. **Check.** Every pool's check column is zero; volumes reconcile to the order record; no cost counted in two pools.
6. **Compute and compare.** Fill section 4 and compare with prior periods, noting mix changes.
7. **Disclose and propose.** Fill section 5 with any finding and at most one bounded experiment.
8. **Review.** A separate checker re-performs the reconciliation; send to the Ops owner and Finance; GTM receives it where price or offer is affected.

**What the agent may do alone.** Collect and reconcile volumes, load Finance-valued pools, compute results, flag anomalies, draft findings and propose a bounded experiment.

**What the agent may not do alone.** Change prices, discounts, minimum orders or contract terms; change carrier, packaging or supplier; start an experiment that spends money, changes customer experience or touches a customer promise; present DRAFT figures as actuals; change Finance's valuation or allocation method. The Ops owner approves experiments inside Ops scope and caps; Finance owns valuation and allocation; Finance and GTM decide price; contract changes follow O11 as consequential work.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Status is FINANCE-VALUED with a lineage reference, or labelled DRAFT.
- [ ] Denominator is accepted orders or jobs, with shipped but unaccepted disclosed.
- [ ] Every pool reconciles: allocated plus disclosed unallocated equals the total.
- [ ] No cost appears in two pools (for example a rework visit in both specialist time and rework).
- [ ] Allocation method is stated, with the Finance agreement reference or "PENDING approval".
- [ ] Mix changes and missing data are disclosed.
- [ ] Any experiment is bounded: scope, duration, measure, stop condition, cost limit and owner.
- [ ] No price, contract or supplier change is implied as decided.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] Finance has agreed the allocation method.
- [ ] Prepared and checked by different identities; the checker re-performed the reconciliation.
- [ ] Any experiment was approved by the Ops owner within Ops scope and caps before it starts.

## Worked example

*Fictional example. Fernhill Software Ltd, its customers and every figure below are invented for illustration.*

**Run CTS-2026-10, October 2026, FINANCE-VALUED** (external accountant lineage MA-2026-10). Prepared by the pooled Ops specialist agent; checked by the shared independent reviewer agent. Allocation method agreed by the finance and operations manager: tablets, accessories, courier, packaging, returns, rework and payment fees traced directly; store room share by units shipped; operations assistant time by logged minutes; specialist time, van lease and fuel by visit days and miles, with the one rework revisit kept in its own pool.

**Volumes.**

| Item | Field Kit self-serve dispatch | Field Kit with Setup Day | Setup Day only |
|---|---|---|---|
| Shipped or attended | 23 orders | 2 orders | 8 jobs |
| Accepted (denominator) | 22 orders | 2 orders | 8 jobs |
| Units shipped / accepted | 27 / 26 | 16 / 16 | n/a |
| Ops minutes | 1,035 | 210 | 0 |
| Visit days (excluding rework) | 0 | 2 | 8 |
| Revenue (net) | £9,074 (26 accepted kits at £349) | £6,034 (16 kits at £349, plus one Setup Day at £450; the other was included in an annual Plus contract) | £3,600 (8 at £450) |

One self-serve order (1 kit) was shipped on 29 October but delivery was disputed and not accepted at month end; its costs are included and the order is excluded from the denominator.

**Cost pools (£).**

| Pool | Total | Method and driver | Self-serve | Kit with Setup Day | Setup Day only |
|---|---|---|---|---|---|
| Tablet landed cost (£235 each) | 10,105 | Direct, units shipped | 6,345 | 3,760 | 0 |
| Accessories (£18 each) | 774 | Direct, units shipped | 486 | 288 | 0 |
| Courier | 246.50 | Direct, per consignment | 218.50 | 28 | 0 |
| Packaging (£2.50 per kit) | 107.50 | Direct, units shipped | 67.50 | 40 | 0 |
| Store room share | 344 | Allocated, £8 per unit shipped | 216 | 128 | 0 |
| Operations assistant time | 622.50 | Allocated, £0.50 per minute | 517.50 | 105 | 0 |
| Specialist time (£180 per visit day) | 1,800 | Allocated, visit days | 0 | 360 | 1,440 |
| Van lease (£50 per van day; 10 here, 1 in rework) | 500 | Allocated, van days | 0 | 100 | 400 |
| Fuel and mileage | 280 | Direct, miles (rework fuel in rework pool) | 0 | 65 | 215 |
| Returns and rework | 318 | Direct: 2 self-serve returns £58; 1 Setup Day revisit £260 (specialist £180, van £50, fuel £30) | 58 | 0 | 260 |
| Payment fees | 158 | Direct | 136 | 0 | 22 |
| **Total** | **15,255.50** | | **8,044.50** | **4,874** | **2,337** |

All check columns are zero, and the rework revisit is counted once: the October van lease of £550 is £500 here plus £50 in the rework pool, specialist time of £1,980 is £1,800 here plus £180, and fuel of £310 is £280 here plus £30.

**Results.**

| Measure | Self-serve | Kit with Setup Day | Setup Day only |
|---|---|---|---|
| Cost per accepted order or job | £365.66 | £2,437.00 | £292.13 |
| Revenue per accepted order or job | £412.45 | £3,017.00 | £450.00 |
| Contribution per accepted order or job | £46.80 | £580.00 | £157.88 |
| Cost per accepted kit | £309.40 | £304.63 | n/a |
| Cost of failure | £58 returns plus one unaccepted order | 0 | £260 rework |

**Disclosure.** Mix versus prior period: not compared, because this is the first run; November's run will compare against October. Missing data: none in the October pools; idle van capacity is loaded, not shown separately (see honest gap). Confidence: medium, one month of data, two bundled orders.

**Finding.** Self-serve kits cost about the same per kit as bundled kits but earn far less per order, because each small order carries its own picking, configuration and courier cost. Operations assistant minutes (45 per self-serve order) are the largest controllable item after the tablet itself.

**Proposed experiment EXP-2026-04.** Hypothesis: pre-configuring self-serve kits in batches of ten cuts logged minutes per order from 45 to 30 without raising configuration faults. Scope: FK-T8 revision C self-serve orders only, four weeks from 7 December. Measure: minutes per order, configuration faults found at pick, returns, accepted on time. Stop condition: any configuration fault reaching a customer, or a Quality concern from the Head of Product. Cost limit: no new spend; existing staff time only. Owner: finance and operations manager, who approved it within Ops scope on 3 December. Finance and the head of growth were informed; no price or minimum order change is proposed until the result is in.

**Honest gap:** the van lease is fixed, so loading it over used van days makes each visit look dearer in quiet months. Finance has not yet decided whether to show idle van capacity separately (section 3 column K); until it does, month-to-month visit costs are not fully comparable.

**Open decisions and next actions.**

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Decide whether idle van capacity is shown separately in column K | Finance and operations manager, with the external accountant | Comparable month-to-month visit costs | OPEN |
| 2 | Report EXP-2026-04 results after four weeks | Finance and operations manager | Any proposal on self-serve minimum order or price, for Finance and GTM | OPEN |

## Common mistakes

- **Dividing by shipped, not accepted.** Failed and disputed deliveries then disappear from the cost per order.
- **Counting the rework visit twice.** Put it in one pool, not in specialist time and rework both.
- **Using estimates as actuals.** Unclosed months are DRAFT.
- **Hiding the allocation choice.** A different driver can reverse a conclusion; state it.
- **Jumping to a price change.** Ops proposes a bounded experiment; Finance and GTM own price.
- **Ignoring mix.** A month with more bundled orders looks cheaper per kit for reasons that have nothing to do with efficiency.
- **Optimising utilisation over the buffer.** Filling every visit slot removes the corrective-visit buffer that protects acceptance.
