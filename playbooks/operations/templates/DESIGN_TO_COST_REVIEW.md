# Design-to-cost and production change review

Executes routes O14 (manufacturing) and O11 (cost improvement). Engineering owns the design, Quality owns the effect on the product, Finance values the saving. Delivery and service costs belong in the [cost-to-serve calculator](COST_TO_SERVE_CALCULATOR.md).

## Purpose

Find where a product costs more than it should, test ideas to lower the cost without harming quality, and bring a new production method into use safely.

## When to use (and when not)

Use it every half year for each product with material volume; when a part price moves beyond the owner's threshold; before a new design is frozen; and before new production equipment or methods are introduced.

Do not use it to swap a part quietly. Every change goes through Quality's change control.

## Inputs and evidence

| Input | Source |
|---|---|
| Bill of materials at the approved revision | Engineering |
| Paid prices and dated quotations | Purchasing record |
| Labour, test, scrap and rework | Manufacturer's run report, Finance |
| Target cost and price-move threshold | Product owner with Finance |
| Failure and return data | Quality and CX |

## Template

### 1. Cost watch

| Column | Heading | Rule |
|---|---|---|
| A | Part, revision, quantity per unit | |
| B | Price at last review, price now, currency, source date | Same volume and terms, or say what differs |
| C | Line cost per unit | `=quantity*price_now` |
| D | Share of total | `=line_cost/SUM(line_cost)` |
| E | Change | `=IF(price_last=0,"NO DATA",price_now/price_last-1)` |
| F | Sources available, lead time, end-of-life notice | |
| G | Above threshold? | Owner's threshold |

Then add assembly, test, packaging, freight, duty, scrap, warranty and tooling per unit. Total unit cost against target shows the gap.

### 2. Ideas

| Idea | Type (remove, combine, standardise, re-source, change process, change test) | Saving per unit | One-off cost | Yearly volume, with range | Payback | Risk to quality, safety, compliance | Decision |
|---|---|---|---|---|---|---|---|

Payback in months: `=IF(saving*volume_year<=0,"NONE",one_off/(saving*volume_year/12))`.

Start with the few parts that make most of the cost. Always ask first whether the part is needed.

### 3. Production method or equipment change

| Gate | Evidence needed | Approver |
|---|---|---|
| Need | Problem, options, cost, effect on people and safety | Operations owner |
| Trial | Trial units made beside the current method, limits set in advance | Quality |
| Ready | Work instructions, training, maintenance, spares and safety assessment done | Operations, competent person |
| Switch | Date, stock of old parts, way back to the old method | Operations owner |
| Check | Yield, cost and failures after the agreed period against the case | Finance and Quality |

### 4. Decision record

Idea, approved by (Engineering, Quality, Finance, owner), change reference, date effective, expected saving, real saving at the check date.

### 5. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. Build the cost watch from the approved revision and paid prices.
2. **If prerequisites are missing.** Show NO DATA, never a guessed price, and list the gap in section 5. With no target, report the cost and ask the owner for one.
3. Rank cost lines, collect ideas from Engineering, the manufacturer and purchasing, and calculate payback.
4. Route each idea to its approvers. Track approved ones to the real saving.

**What the agent may do alone.** Collect, calculate, rank, draft and chase.

**What the agent may not do alone.** Approve a change, request a trial that costs money, accept lower quality, or report a saving Finance has not valued.

## Quality checklist

### Draft quality (a first draft must pass these)

- [ ] The revision and every price source and date are shown.
- [ ] One-off cost and volume range are included in payback.
- [ ] Every idea states its quality and compliance risk.

### Adoption gates (before a change is made)

- [ ] Engineering and Quality approved through change control.
- [ ] Finance valued the case.
- [ ] A way back exists for a method change.

## Worked example

*Fictional example; Fernhill and all figures are invented.*

The Field Kit case pack costs £20.00 per unit; the charger is £9.00 (45%) and the case £7.00 (35%). A shorter charger cable would save £0.60. One-off cost is £720 and volume is 480 a year: yearly saving £288, payback 30 months. The agent reports that the idea saves little and risks complaints about cable length. The owner rejects it and asks for a second charger quotation instead.

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Second charger quotation at the same specification | Finance and operations manager | A re-sourcing idea | OPEN |

## Common mistakes

- **Comparing prices at different volumes.**
- **Counting the saving and forgetting the one-off cost.**
- **Saving pennies on a part that then fails in the field.**
