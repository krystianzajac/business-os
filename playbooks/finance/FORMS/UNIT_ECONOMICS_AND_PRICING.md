# Pricing and unit economics model

Executes route R09 (performance, profitability and spend review). GTM pricing and packaging work depends on it; it feeds [BUDGET_AND_ROLLING_FORECAST.md](BUDGET_AND_ROLLING_FORECAST.md) and the KPI section of [MANAGEMENT_ACCOUNTS_BOARD_PACK.md](MANAGEMENT_ACCOUNTS_BOARD_PACK.md).

## Purpose

Unit economics answer whether each customer, plan and acquisition channel makes money, how fast, and what a price or packaging change would do. The model gives one agreed set of definitions for gross margin by plan, customer acquisition cost (CAC), payback and lifetime value, so that Finance, GTM and the board argue about decisions, not arithmetic.

The model informs pricing; it does not set prices. Price, discount and packaging decisions belong to the Executive and GTM owners under their own playbooks.

## When to use (and when not)

Use it:

- quarterly after the close, to refresh margins, CAC and payback by plan and segment;
- before any pricing, packaging, discount or free-offer decision;
- when choosing where to spend acquisition budget, or before the annual budget;
- when a cost driver changes (hosting contract, messaging rates, payment fees, support model).

Do not use it:

- with fewer than about three months of data for a plan or segment without marking every figure low confidence;
- to justify a decision already taken. If the numbers say otherwise, report them;
- as a valuation. Lifetime value here is a capped decision aid, not an asset value.

## Inputs and evidence

| Input | Source | Note |
|---|---|---|
| Users, accounts and MRR by plan and segment | Billing system | Month-end snapshots |
| Cohort retention by start month and segment | Billing system | Logo and revenue retention |
| Cost of sales by line | Locked ledger | Hosting, messaging, payment fees, support and onboarding staff |
| Allocation drivers | Product usage, ticket counts, time records | Documented and versioned |
| Marketing programme spend | Ledger and ad platforms, reconciled | By channel and quarter |
| Sales and marketing staff costs | Payroll via ledger | For fully loaded CAC |
| New paying customers by channel and segment | Billing and CRM | Same definition as GTM |
| Current prices, discounts, terms | Approved price list | |

## Template

### 1. Definitions (freeze before use)

| Measure | Definition |
|---|---|
| MRR | Sum of active subscription monthly values at period end, excluding VAT, after recurring discounts |
| ARPU | MRR / active paid users (or accounts; state which) |
| Cost of sales per user | Directly attributable costs of delivering and supporting the service, allocated by stated drivers |
| Gross margin % | (Revenue - cost of sales) / revenue |
| Paid CAC | Marketing programme spend in period / new paying customers in period |
| Fully loaded CAC | (Marketing programme spend + sales and marketing staff costs + onboarding cost) / new paying customers |
| Payback (months) | CAC / (starting MRR per new customer x gross margin %) |
| Monthly churn (cohort) | 1 - (12-month cohort retention) ^ (1/12), per segment |
| Capped lifetime gross profit (36 months) | Monthly gross profit x (1 - (1 - churn)^36) / churn |
| LTV to CAC | Capped lifetime gross profit / CAC (state paid or fully loaded) |

### 2. Gross margin by plan (spreadsheet layout)

| Column | Heading | Formula |
|---|---|---|
| A | Plan | |
| B | Price per user per month | Price list |
| C | Active users | Billing |
| D | MRR | `=B*C` (check against billing MRR; difference means discounts) |
| E | Hosting per user | `=total hosting * usage share / C` |
| F | Messaging per user | `=messaging cost by plan / C` |
| G | Payment fees per user | `=B * blended fee rate` |
| H | Support and onboarding per user | `=support staff cost * ticket share / C` |
| I | Cost of sales per user | `=SUM(E:H)` |
| J | Gross profit per user | `=B-I` |
| K | Gross margin % | `=J/B` |
| L | Check: total cost of sales | `=SUM(I*C)` must equal ledger cost of sales for the month |

### 3. CAC and payback by segment

| Segment | New customers | Starting MRR per new customer | Gross margin % | Paid CAC | Fully loaded CAC | Paid payback | Loaded payback | 12-month retention | Capped 36-month GP | LTV to paid CAC |
|---|---|---|---|---|---|---|---|---|---|---|

### 4. Price and packaging scenarios

| Scenario | Price change | Assumed user loss or gain | New GP per user | Break-even user loss | Net monthly GP effect | Risks | Owner of decision |
|---|---|---|---|---|---|---|---|

Break-even user loss: `= 1 - (current GP per user / new GP per user)`.

### 5. Sensitivities

Show the effect on gross margin and payback of plus or minus 10% in hosting, messaging rates, payment fees, support headcount and churn.

### 6. Findings and recommendations

Numbered findings with evidence, confidence and the decision owner each would go to.

### 7. Open decisions and next actions

| ID | Decision, data request or gap | Owner | Unblocks | Due date | Status |
|---|---|---|---|---|---|

## How an agent runs it

1. **Freeze definitions.** Confirm the definitions table with the controller and GTM owner; record version. Any change later is restated.
2. **If prerequisites are missing.** If billing snapshots, locked ledger costs, allocation drivers or GTM segments are missing, do not wait and do not estimate them silently: use labelled assumptions (low confidence) or Unknown with who will supply each, and list each gap in section 7 with an owner and what it unblocks. A figure that cannot be computed is shown as Unknown, never as a plausible number.
3. **Pull and reconcile.** Extract billing snapshots and ledger costs; reconcile plan MRR to billing and total cost of sales to the locked ledger (column L).
4. **Allocate transparently.** Use documented drivers; record the allocation key and its source. Where a driver is estimated, mark it.
5. **Compute by segment.** Use the GTM ICP segments so that both teams use the same cuts.
6. **Scenarios.** Model requested price or packaging options with explicit churn and conversion assumptions and the break-even figure.
7. **Challenge.** The DA checks for margin inflation (costs left out, capitalised support, discounts ignored), denominator shifts and survivor bias in cohorts.
8. **Share.** Send to the finance owner, Executive and GTM owners with the uncertainty stated.

**What the agent may do alone.** Analyse, model, allocate under documented drivers, and share internal findings with the finance owner, Executive and GTM.

**What the agent may not do alone.** Change prices, discounts or plans, publish prices or claims, offer customers terms, or cancel suppliers to improve margin. Pricing is an Executive and GTM decision; any public price claim goes through GTM's claims controls.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used, sent, filed or paid while any gate is open. A field marked Unknown, with how and from whom it will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Definitions are written and versioned; any change is restated.
- [ ] Plan MRR reconciles to billing and total cost of sales reconciles to the ledger, with any difference explained.
- [ ] Every allocation key is documented with source and confidence.
- [ ] Both paid and fully loaded CAC are shown and labelled; any segment figure that cannot be computed is Unknown with who will supply the data.
- [ ] Payback uses gross profit, not revenue.
- [ ] Lifetime value is capped and uses segment cohort retention, not a blended churn.
- [ ] Price scenarios show the break-even user loss and name the decision owner.
- [ ] Segments match the GTM ICP definitions.
- [ ] Low-sample figures are marked low confidence.
- [ ] Gaps and open questions are listed in section 7, each with an owner.

### Adoption gates (before the output is used)

- [ ] Definitions are frozen with the controller and GTM owner.
- [ ] DA challenge (margin inflation, denominator shifts, survivor bias) is recorded and closed or accepted by the finance owner.

## Worked example

*Fictional example. Fernhill Software Ltd and every figure below are invented for illustration.*

**October 2026 snapshot, definitions v1.0 agreed with the head of growth.**

**Gross margin by plan.**

| Plan | Price | Users | MRR | Hosting | Messaging | Fees | Support | Cost per user | GP per user | Margin |
|---|---|---|---|---|---|---|---|---|---|---|
| Core | £39.00 | 2,901 | £113,139 | £1.85 | £0.40 | £0.62 | £3.97 | £6.84 | £32.16 | 82.5% |
| Plus | £55.00 | 396 | £21,780 | £1.85 | £2.12 | £0.88 | £5.54 | £10.39 | £44.61 | 81.1% |
| Total | | 3,297 | £134,919 | | | | | | | 82.2% |

Plan MRR £134,919 against billing MRR £134,900: the £19 is recurring discounts. Total cost of sales £23,957 against the ledger's £23,950 (rounding). Allocation keys: hosting equally per user (no usage metering yet, low confidence); messaging from the SMS provider's per-account report; payment fees at the blended 1.6%; support by ticket share (Plus 16% of tickets with 12% of users). Plus earns more per user but a slightly lower margin because it includes automated service reminder texts.

**CAC and payback by segment (Q3 2026).**

| Segment | New customers | Starting MRR | Paid CAC | Paid payback | 12-month retention | Monthly churn | Capped 36-month GP | LTV to paid CAC |
|---|---|---|---|---|---|---|---|---|
| Best fit (4 to 15 staff) | 60 | £234 | £410 | 2.1 months | 88% | 1.06% | £5,800 | 14.1 |
| Acceptable | 45 | £117 | £300 | 3.1 months | 79% | 1.95% | £2,510 | 8.4 |
| Poor fit (sole trader) | 45 | £39 | £180 | 5.6 months | 71% | 2.81% | £730 | 4.1 |
| Blended | 150 | £140 | £308 | 2.7 months | | | | |

All segments use the blended 82.2% gross margin, because cost of sales is not yet allocated by segment (assumption, low confidence). Segment sizes of 45 to 60 customers make every segment figure medium confidence at best.

Paid CAC uses Q3 marketing programme spend of £46,200. Fully loaded CAC adds sales and marketing staff of £49,800 for the quarter: £96,000 / 150 = £640, a blended payback of 5.6 months. Fully loaded CAC by segment: Unknown, because sales time is not recorded by segment; the head of growth will supply a time split from the CRM (N-UE-01). Best-fit firms remain the strongest segment on every measure, which supports the GTM ICP's targeting.

**Price scenario (requested by the CEO, for discussion only).** Core from £39 to £42 per user. New GP per user £35.11 against £32.16. Break-even user loss 8.4%: if fewer than about one user in twelve leaves or downgrades because of the change, gross profit rises. Risks: churn already above budget; price is the most cited reason in six churn calls (GTM journey map). Decision owner: CEO with head of growth, under the Executive and GTM playbooks. Finance recommends no change before the churn review reports.

**Honest gap.** The GTM ICP's 12-month cohort retention (88%, 79%, 71%) and the 2.4% blended monthly logo churn in the board pack are measured on different bases (cohorts from first paid month against all accounts each month) and do not reconcile directly; the lifetime figures above use the cohort basis and the reconciliation is open with the CX lead.

**Open decisions and next actions.** N-UE-01 sales time by segment: head of growth, unblocks loaded CAC by segment, due 18 December 2026, OPEN. N-UE-02 reconcile cohort and monthly churn bases: CX lead with Finance, unblocks lifetime figures and data room document 5.1, due 15 January 2027, OPEN. D-UE-01 Core price change: CEO with head of growth, unblocked by the churn review, due 29 January 2027, OPEN.

## Common mistakes

- **Revenue payback.** Dividing CAC by revenue rather than gross profit understates payback.
- **Paid CAC only.** Ignoring sales salaries makes inside-sales segments look far cheaper than they are.
- **Blended churn for lifetime value.** Mixing strong and weak segments overstates the weak and understates the strong.
- **Uncapped lifetime value.** Dividing by a small churn rate produces numbers no board should rely on.
- **Hidden allocations.** If nobody can see how support cost was split, nobody can trust the margin by plan.
- **Finance setting prices.** The model shows consequences; the price owner decides.
