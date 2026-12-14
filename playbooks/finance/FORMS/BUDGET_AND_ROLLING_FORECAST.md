# Annual budget and rolling forecast

Executes route R08 (budget, commitments and forecasts). Uses [UNIT_ECONOMICS_AND_PRICING.md](UNIT_ECONOMICS_AND_PRICING.md) for revenue drivers and feeds [CASH_FLOW_13_WEEK.md](CASH_FLOW_13_WEEK.md), [MANAGEMENT_ACCOUNTS_BOARD_PACK.md](MANAGEMENT_ACCOUNTS_BOARD_PACK.md) and [SPEND_REQUEST_AND_SUPPLIER_SETUP.md](SPEND_REQUEST_AND_SUPPLIER_SETUP.md).

## Purpose

The annual budget is the plan the board approves: revenue, costs, headcount and cash for the financial year, by month, with an owner for every cost line. It sets the caps that spend requests are checked against. The rolling forecast is the best current estimate for the rest of the year (and, ideally, the next twelve months), refreshed monthly or quarterly. The budget stays fixed as the baseline so variance is honest; the forecast moves.

A useful budget is driver based: revenue from customers, users, price and churn; staff costs from a named hiring plan; marketing from target acquisitions and cost per acquisition. A budget built as "last year plus 10%" cannot be challenged or tracked.

## When to use (and when not)

Use it:

- once a year, starting about three months before year end, for the next financial year;
- monthly or quarterly for the rolling forecast, after the close;
- when a material change (a large customer, a price change, a funding round, a hiring freeze) makes the current forecast misleading.

Do not use it:

- to approve individual spend. A budget line is a cap, not an authority to commit; commitments go through the spend request and reservation (R08, CONTROL_AND_INTERFACES).
- to rebaseline silently. If the board approves a revised budget, keep the original and record the reforecast as a new version with its approval (XFI-04).

## Inputs and evidence

| Input | Source |
|---|---|
| Strategy, priorities, targets | Executive or board brief |
| Current year actuals and latest forecast | Locked management accounts |
| Revenue drivers: customers, users, plans, prices, churn, expansion | Billing system, unit economics model |
| Hiring plan with start dates and salaries | Department heads, People owner |
| Supplier contracts and renewals | Commitment register, contracts |
| Marketing plan with acquisition targets | GTM |
| Tax and statutory dates | Qualified adviser's calendar |
| Opening cash and balance sheet | Latest 13-week forecast and balance sheet |

## Template

### 1. Assumptions register

| ID | Driver | Value | Basis and source | Confidence | Owner | Sensitivity (impact of plus or minus 10%) |
|---|---|---|---|---|---|---|

### 2. Revenue build (one row per month; spreadsheet columns)

| Column | Heading | Formula |
|---|---|---|
| A | Month | |
| B | Opening MRR | First month: assumption; later: `=previous row F` |
| C | New MRR | `=new customers * average starting MRR per new customer` (from assumptions) |
| D | Churned MRR | `=B * monthly MRR churn rate` |
| E | Net contraction or expansion MRR | `=B * net expansion rate` (negative for contraction) |
| F | Closing MRR | `=B+C-D+E` |
| G | Recognised revenue | `=B` for monthly billing in advance on the month's opening base, or the billing system's recognised figure; state the method |
| H | Other revenue (services, set-up) | Separate driver |
| I | Total revenue | `=G+H` |

### 3. Cost build

| Section | Lines | Driver |
|---|---|---|
| Cost of sales | Hosting, messaging, payment fees, support and onboarding staff | Per user or percentage of revenue; staff from hiring plan |
| Staff costs by department | Salary, employer NIC, pension, benefits | Hiring plan sheet: one row per role, start month, annual cost, `monthly = annual/12` from start month, with an employer cost uplift assumption agreed with the payroll adviser |
| Marketing programmes | Paid media, events, content | Target acquisitions times target cost per acquisition |
| Property and office | Rent, service charge, utilities | Lease |
| Software and tools | Subscriptions by owner | Commitment register; each recurring tool reviewed for owner, use and cost before renewal |
| Professional fees | Accountancy, legal, audit if needed | Engagement letters |
| Other | Travel, training, insurance | Budget holder estimate |
| Depreciation | By asset class | Capex plan |

Every cost line has a named budget holder (role) who will approve spend against it.

### 4. Summary P&L by quarter

| Line | Q1 | Q2 | Q3 | Q4 | Year | Prior year forecast | Change |
|---|---|---|---|---|---|---|---|
| Revenue | | | | | | | |
| Cost of sales | | | | | | | |
| Gross profit and margin % | | | | | | | |
| Staff costs (outside cost of sales) | | | | | | | |
| Marketing programmes | | | | | | | |
| Other operating costs | | | | | | | |
| EBITDA | | | | | | | |
| Closing headcount | | | | | | | |
| Closing MRR | | | | | | | |

### 5. Cash and balance sheet bridge

| Line | Year |
|---|---|
| Opening cash | |
| EBITDA | |
| Working capital movements (debtors, creditors, deferred income) | |
| VAT and tax timing | |
| Capital expenditure | |
| Financing (only approved and signed) | |
| Closing cash | |
| Lowest month-end cash and month | |
| Headroom over cash floor at lowest point | |

### 6. Scenarios and sensitivities

| Case | Change from base | Year revenue | Year EBITDA | Lowest cash |
|---|---|---|---|---|

### 7. Rolling forecast layout

Keep three columns per month: budget (frozen), latest forecast, actual. Variance `= actual - budget` and `= forecast - budget`. Months already closed show actuals in the forecast column. Record forecast version, date and changed assumptions in a change log:

| Version | Date | Assumptions changed | Effect on year EBITDA | Effect on lowest cash | Approved by |
|---|---|---|---|---|---|

### 8. Open decisions and next actions

| ID | Decision, data request or gap | Owner | Unblocks | Due date | Status |
|---|---|---|---|---|---|

## How an agent runs it

1. **Get the brief.** Confirm the year, the board's priorities, the cash floor, the approval route and the timetable (draft, challenge, board meeting).
2. **If prerequisites are missing.** If locked actuals, the hiring plan, revenue drivers or the floor are missing, do not wait and do not invent hires, salaries or targets: use labelled assumptions or Unknown with who will supply each, mark the budget as a draft, and list each gap in section 8 with an owner and what it unblocks. A missing approval blocks adoption, not drafting.
3. **Build drivers from evidence.** Pull 12 months of actuals by driver. Propose assumptions with ranges and sources; mark each evidence or assumption.
4. **Collect plans from owners.** Ask each budget holder (through the Lead) for their hiring plan and non-staff costs against a template. Do not invent hires or salaries; use the People owner's figures.
5. **Assemble and check.** Build the revenue and cost sheets, summary and cash bridge. Check that headcount ties to the hiring plan, MRR ties to the billing system at the opening month, closing cash ties to the 13-week forecast for the overlapping months, and quarter columns add to the year.
6. **Scenarios.** Run at least a downside with lower acquisition and higher churn, and show the lowest cash point. If any case falls below the cash floor, start the [incident path](../CONTROL_AND_INTERFACES.md#incident-path).
7. **Challenge.** The DA reviews the draft for optimism (growth above history without a named cause), missing costs (recruitment, employer costs, annual renewals) and unfunded plans.
8. **Submit.** The Lead sends the decision pack to the finance owner and board with options and the recommendation.

**What the agent may do alone.** Analyse, model, draft, run scenarios and maintain the rolling forecast versions as internal work.

**What the agent may not do alone.** Approve the budget, set caps, move budget between holders, enlarge scope, approve hires, change prices, or commit spend. The board or the authorised budget owner approves the budget; budget holders spend only through the spend request route; reallocations need authenticated approval.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used, sent, filed or paid while any gate is open. A field marked Unknown, with how and from whom it will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every revenue line is driver based and the opening month ties to billing actuals, or the tie is Unknown with who will supply the billing figure.
- [ ] Every driver is marked evidence or assumption with a source and confidence.
- [ ] Hiring plan rows have role, start month and annual cost from the People owner, or Unknown; headcount ties to the summary.
- [ ] Every cost line has a budget holder.
- [ ] Recurring tool costs were reviewed for owner, use and cost; unused ones flagged to the budget holder before renewal.
- [ ] Annual and quarterly payments (insurance, renewals, rent) are in the right months in the cash bridge.
- [ ] Quarter columns add to the year column on every line.
- [ ] Cash bridge shows lowest month-end cash and headroom over the floor.
- [ ] Downside scenario is defined and shown.
- [ ] Financing is excluded unless approved and signed.
- [ ] Growth above the last 12 months' trend has a named cause and owner.
- [ ] Gaps, pending approvals and open questions are listed in section 8, each with an owner.

### Adoption gates (before the output is used)

- [ ] DA findings recorded and closed or accepted by the finance owner.
- [ ] The board or authorised budget owner has approved the budget; the original approved budget is frozen and reforecasts are versioned with approvals.

## Worked example

*Fictional example. Fernhill Software Ltd and every figure below are invented for illustration.*

**FY2028 budget (1 April 2027 to 31 March 2028), draft v0.3, prepared January 2027.**

**Key assumptions.**

| ID | Driver | Value | Basis | Type and confidence | Owner |
|---|---|---|---|---|---|
| B1 | Opening MRR April 2027 | £147,700 | October 2026 MRR £134,900 plus five months at the recent net gain of about £2,560 a month | Assumption from billing evidence, medium | Finance |
| B2 | New MRR per month | £7,200 in April rising to £9,500 by February | Current £7,000 (about 50 new customers at £140 average starting MRR) plus two inside sales hires and higher marketing | Assumption, low | Head of growth |
| B3 | Monthly MRR churn | 2.2% | Recent 2.4% less the onboarding improvements in the journey map plan | Assumption, low | CX lead |
| B4 | Net contraction | 0.5% of opening MRR a month | Last 12 months seat removals net of additions | Evidence, high | Finance |
| B5 | Prices | Unchanged at £39 (Core) and £55 (Plus) per user per month | Any price change is a separate decision; modelled only as a scenario | Fixed by decision | CEO |
| B6 | Non-staff cost of sales | 7.5% of revenue | Hosting, messaging and payment fees, FY2027 actual | Evidence, high | CTO |
| B7 | Hires | Inside sales (April, July), CX (June), two engineers (September), finance analyst (October): 16 to 22 staff; annual costs from hiring plan HP-2028-01 | Department plans, People owner | Plan, medium | People owner |
| B8 | Marketing programmes | £19,000 a month rising to £22,000 | Target acquisitions times £410 cost per best-fit customer | Assumption, medium | Head of growth |

**Summary (£, rounded).**

| Line | Q1 | Q2 | Q3 | Q4 | FY2028 |
|---|---|---|---|---|---|
| Revenue | 453,000 | 485,600 | 523,500 | 563,600 | 2,025,700 |
| Non-staff cost of sales | 34,000 | 36,400 | 39,300 | 42,300 | 152,000 |
| Staff costs (all departments) | 306,500 | 342,700 | 386,700 | 386,700 | 1,422,600 |
| Marketing programmes | 57,000 | 63,000 | 66,000 | 66,000 | 252,000 |
| Other operating costs | 36,300 | 39,000 | 41,700 | 44,400 | 161,400 |
| EBITDA | 19,200 | 4,500 | -10,200 | 24,200 | 37,700 |
| Closing headcount | 18 | 21 | 22 | 22 | 22 |
| Closing MRR | 158,000 | 170,100 | 183,400 | 196,600 | 196,600 |

Budget holders: CTO (hosting, engineering, software and tools), head of growth (sales and marketing), CX lead (support and onboarding), CEO (G&A, finance and property). Software and tools were reviewed line by line with each owner; two unused design seats were flagged to the head of growth before renewal. No financing is assumed. Revenue grows about 33% on closing MRR. EBITDA dips in Q3 as the engineers and finance analyst join before the extra sales capacity pays back, then recovers. Opening cash is forecast at about £590,000 after the March VAT payment; the lowest month-end cash in the base is October 2027 at about £560,000, well above the £250,000 floor; the cash bridge places the quarterly rent, the annual insurance and CRM renewals and the VAT quarters in their payment months.

**Downside.** New MRR held at £7,000 all year and churn at 2.6%: year revenue about £1,930,000, EBITDA about minus £60,000, lowest cash about £480,000 in March 2028. Response options for the board: pause the finance analyst and second engineer (saves about £60,000 in the year), or proceed and accept lower cash. The agent recommends a hiring checkpoint in August 2027 tied to new MRR above £8,000 for three months.

**DA findings.** F1: B2 growth is above trend; proposed for acceptance with the August checkpoint (CEO decision pending). F2: employer pension and NIC uplift was 12% for new hires but 15% for existing staff; corrected to the payroll adviser's figure. F3: no recruitment fees budgeted; £18,000 added to other operating costs (included above). **Honest gap:** the churn improvement in B3 rests on an onboarding change not yet shipped; the downside covers it.

**Open decisions and next actions.** D-BU-01 accept F1 with the August checkpoint: CEO, unblocks the board paper, due 26 February 2027, OPEN. D-BU-02 approve the FY2028 budget: board, unblocks caps for FY2028 spend requests, due 18 March 2027, OPEN.

## Common mistakes

- **Top-down revenue with bottom-up costs.** Costs are real commitments; revenue needs the same driver discipline.
- **Forgetting employer costs.** Salary is not staff cost; add NIC, pension and benefits at the adviser's rates.
- **Hiring from 1 April.** Real hires start late; use realistic start months and recruitment lead times.
- **No cash view.** A profitable budget can still run short of cash because of VAT timing, annual prepayments or debtor growth.
- **Silent rebaselining.** Replacing the budget with the forecast hides overspend; keep both.
- **Budget as permission.** A line in the budget does not authorise a contract; the spend request still applies.
