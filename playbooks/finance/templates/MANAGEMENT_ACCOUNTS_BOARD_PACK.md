# Management accounts and board finance pack

Executes route R07 (management pack) with inputs from R05, R08 and R09. Depends on [MONTH_END_CLOSE.md](MONTH_END_CLOSE.md) being complete for the period.

## Purpose

Management accounts tell the people running the business what happened last month, why, and what it means for the rest of the year. The board finance pack is the same information cut for directors: fewer lines, clear variance explanations, cash and risks up front, and the decisions the board is asked to make. Both are built from the locked ledger and reconcile to it.

Directors carry legal duties that depend on accurate information. A pack that flatters results, buries a cash problem or mixes preliminary and final numbers can mislead them. Clarity and honesty are the quality bar, not volume.

## When to use (and when not)

Use it:

- monthly after the close lock for management accounts;
- for each board meeting (monthly or quarterly), using the latest locked month;
- for lender or investor reporting where an approved distribution exists (R10, R11).

Do not use it:

- before the period is locked, unless clearly labelled PRELIMINARY with the open items listed;
- as a vehicle for decisions that have not been prepared with options and evidence; those go to the decision queue first.

## Inputs and evidence

| Input | Source |
|---|---|
| Locked trial balance and close sign-off | [MONTH_END_CLOSE.md](MONTH_END_CLOSE.md) |
| Approved budget and latest forecast | [BUDGET_AND_ROLLING_FORECAST.md](BUDGET_AND_ROLLING_FORECAST.md) |
| Cash forecast | [CASH_FLOW_13_WEEK.md](CASH_FLOW_13_WEEK.md) |
| KPI definitions and values | Scorecard in MASTER_PLAYBOOK, billing and CRM |
| Unit economics | [UNIT_ECONOMICS_AND_PRICING.md](UNIT_ECONOMICS_AND_PRICING.md) |
| Aged debtors | [CREDIT_CONTROL_AND_DUNNING.md](CREDIT_CONTROL_AND_DUNNING.md) |
| Risk register, statutory calendar, open decisions | Finance board and decision queue |

## Template

### 1. Cover

Entity, period, version, status (PRELIMINARY or FINAL), date issued, prepared by, reviewed by, approved by, distribution list (named roles), confidentiality marking.

### 2. One-page summary (board reads this first)

- Three to five sentences: performance against budget, cash position and lowest forecast point, the one or two things that matter most.
- Headline table:

| Measure | Month actual | Month budget | Variance | YTD actual | YTD budget | Variance | Full-year forecast | Full-year budget |
|---|---|---|---|---|---|---|---|---|
| Revenue | | | | | | | | |
| Gross margin % | | | | | | | | |
| EBITDA | | | | | | | | |
| Closing cash | | | | | | | | |
| Lowest forecast cash (13 weeks) and headroom | | | | | | | | |

- Decisions requested of the board, each with a reference to its decision paper.

### 3. Profit and loss

Rows: revenue by stream; cost of sales by type; gross profit and margin; operating costs by department or nature; EBITDA; depreciation; operating profit. Columns as the headline table. Variance columns use `= actual - budget` with favourable shown positive for revenue and profit, and a consistent sign rule stated in a footnote.

### 4. Variance explanations

| Line | Variance | Cause (volume, price, mix, timing, one-off, error) | Permanent or timing | Action and owner |
|---|---|---|---|---|

Explain every variance above the threshold set by the finance owner. "Timing" must name when it reverses.

### 5. Balance sheet

Summary: fixed assets; trade debtors; other debtors and prepayments; cash by account; trade creditors; accruals; deferred income; tax liabilities (VAT, PAYE and NIC, corporation tax); other liabilities; net assets; share capital and reserves. Compare to prior month end and year start.

### 6. Cash flow

Month and YTD: EBITDA, working capital movements, tax timing, capex, financing, net movement, opening and closing cash. Then the 13-week summary block from the cash forecast with lowest point and scenarios.

### 7. KPIs

| KPI | Definition and denominator | Month | Prior month | Budget | Trend (6 months) | Counter-metric |
|---|---|---|---|---|---|---|

Use only frozen definitions; any change of definition is footnoted with the restated prior figures.

### 8. Risks, compliance and statutory calendar

| Risk or obligation | Status | Next date | Owner | Cover (named deputy) | Note |
|---|---|---|---|---|---|

Include VAT, PAYE, corporation tax, confirmation statement and accounts filing dates as confirmed by the qualified adviser; covenants; material disputes; going concern indicators.

### 9. Appendix

Detailed P&L by month, aged debtors and creditors summary, headcount, capex, KPI definitions.

### 10. Open decisions and next actions

| ID | Decision, data request or gap | Owner | Unblocks | Due date | Status |
|---|---|---|---|---|---|

## How an agent runs it

1. **Check the lock.** Confirm the close sign-off reference. If the period is not locked, label the pack PRELIMINARY and list open items.
2. **If prerequisites are missing.** If the budget, cash forecast, KPI definitions or adviser calendar is missing, do not wait and do not fill the gap with estimates presented as fact: show the column or section as Unknown with who will supply it, keep the pack PRELIMINARY, and list each gap in section 10 with an owner and what it unblocks. A missing approval blocks issue, not preparation.
3. **Build from the ledger.** Pull the locked trial balance, map accounts to pack lines with a stored, versioned mapping, and check that pack totals equal the trial balance totals.
4. **Explain variances.** Draft explanations from evidence (volume and price from billing, cost lines from invoices). Do not guess a cause; mark "under investigation" with an owner.
5. **Write the summary last.** State bad news plainly and early. A cash, covenant or going concern risk is also raised through the [incident path](../CONTROL_AND_INTERFACES.md#incident-path); the pack does not replace it.
6. **Independent review.** The verifier ties the P&L, balance sheet and cash to the ledger and the cash forecast; the DA reads the summary for spin, omissions and unsupported claims.
7. **Issue.** The finance owner approves the pack. The agent distributes only to the approved list through the approved channel and records the version sent.

**What the agent may do alone.** Prepare the pack, explanations and KPI tables, and circulate PRELIMINARY drafts internally to the finance owner and Lead.

**What the agent may not do alone.** Approve or issue the board pack, send it to investors, lenders or anyone outside the approved list, change KPI definitions, or decide disclosures. Material external reporting is HUMAN_EXECUTED by default (CONTROL_AND_INTERFACES). The finance owner approves; the board chair or company secretary distributes board papers where that is the practice.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used, sent, filed or paid while any gate is open. A field marked Unknown, with how and from whom it will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Status (PRELIMINARY or FINAL) and close sign-off reference, or "period not locked", shown on the cover.
- [ ] P&L and balance sheet totals tie to the trial balance; the tie-out is attached.
- [ ] Closing cash ties to reconciled bank balances; the 13-week lowest point is shown with the forecast ID and as-of date.
- [ ] The variance threshold is stated, and every variance above it has a cause, a timing or permanent label and an owner.
- [ ] KPI definitions are frozen and any change is restated and footnoted.
- [ ] Bad news appears in the summary, not only the appendix.
- [ ] Statutory dates come from the qualified adviser's calendar, as absolute dates.
- [ ] Every recurring finance obligation has an owner and a named deputy for cover, or Unknown listed in section 10.
- [ ] Decisions requested are listed with references to decision papers.
- [ ] Gaps and open questions are listed in section 10, each with an owner.

### Adoption gates (before the output is used)

- [ ] The period is locked and the pack is FINAL.
- [ ] Independent review complete: the verifier's tie-out and the DA's reading of the summary are recorded.
- [ ] The finance owner has approved the pack; the distribution list is approved and the sent version is recorded.

## Worked example

*Fictional example. Fernhill Software Ltd and every figure below are invented for illustration.*

**Fernhill Software Ltd, board finance pack, October 2026 (month 7 of FY2027), FINAL v1.0**, issued 12 November 2026 after close sign-off SO-2026-10. Prepared by the Finance Lead agent; tie-out (TO-2026-10, pack totals equal the locked trial balance) checked by the independent reviewer agent; approved by the CEO. Distribution, approved by the CEO: board (CEO, CTO, investor director), finance and operations manager; v1.0 sent through the board portal on 12 November and recorded.

**Summary.** October revenue was £134,900, £3,600 (2.6%) below budget because new customers were 46 against 55 budgeted and logo churn was 2.4% against 2.0%. Costs were close to budget, so EBITDA of £14,550 was £3,750 below budget. Cash at 31 October was £541,300 (bank reconciliation for October); the 13-week forecast CF-2026-45 (as of 9 November) shows its lowest point at about £514,000 in the week before Christmas, £264,000 above the floor. The board is asked to note the churn trend and approve the paper on a churn review led by the CX lead (decision paper BP-2026-10-02).

**Profit and loss (£).**

| Line | Oct actual | Oct budget | Variance | YTD actual | YTD budget | Variance |
|---|---|---|---|---|---|---|
| Subscription revenue | 134,900 | 138,500 | -3,600 | 893,700 | 905,000 | -11,300 |
| Hosting | 6,100 | 5,800 | -300 | | | |
| Messaging (SMS) | 2,000 | 1,900 | -100 | | | |
| Payment fees | 2,150 | 2,200 | 50 | | | |
| Support and onboarding staff | 13,700 | 13,700 | 0 | | | |
| Cost of sales | 23,950 | 23,600 | -350 | 160,100 | 157,900 | -2,200 |
| Gross profit | 110,950 | 114,900 | -3,950 | 733,600 | 747,100 | -13,500 |
| Gross margin | 82.2% | 83.0% | | 82.1% | 82.6% | |
| R&D staff | 39,400 | 39,400 | 0 | | | |
| Sales and marketing staff | 16,600 | 16,600 | 0 | | | |
| Marketing programmes | 15,400 | 16,000 | 600 | | | |
| G&A staff | 13,200 | 13,200 | 0 | | | |
| Rent | 3,500 | 3,500 | 0 | | | |
| Software and tools | 3,900 | 3,600 | -300 | | | |
| Professional fees | 1,800 | 1,500 | -300 | | | |
| Other | 2,600 | 2,800 | 200 | | | |
| Operating costs | 96,400 | 96,600 | 200 | 671,300 | 676,200 | 4,900 |
| EBITDA | 14,550 | 18,300 | -3,750 | 62,300 | 70,900 | -8,600 |

Sign rule: positive variance is favourable. YTD detail by line is in the appendix.

**Variance explanations** (threshold set by the CEO: £300 and 5% of the line).

| Line | Variance | Cause | Type | Action and owner |
|---|---|---|---|---|
| Revenue | -3,600 | Volume: new customers below budget since August (about -£1,900 of MRR base) and churn above budget since July (about -£1,700) | Permanent unless acquisition and churn recover | Churn review, CX lead, paper to November board |
| Hosting | -300 | Database storage growth from photo attachments | Permanent | CTO to review storage tier, December |
| Software and tools | -300 | Two design tool seats added for the growth team | Permanent | Head of growth to confirm use before renewal |
| Professional fees | -300 | R&D tax relief claim preparation | One-off | None |

**Balance sheet at 31 October (£).** Fixed assets 9,800; trade debtors 39,600; prepayments 18,200; cash 541,300; trade creditors -14,300; accruals -21,500; deferred income -52,000; VAT -70,020; PAYE and NIC -24,800; pension -5,600. Net assets 420,680, represented by share capital and premium 1,200,000 less accumulated losses 779,320.

**KPIs.**

| KPI | Definition | Oct | Sep | Budget |
|---|---|---|---|---|
| MRR | Sum of active subscription monthly values at month end, excluding VAT | £134,900 | £132,450 | £138,500 |
| Paying customers | Accounts with an active paid subscription at month end | 900 | 875 | 910 |
| Logo churn | Customers cancelled in month / customers at start of month | 2.4% | 2.2% | 2.0% |
| Paid CAC (Q3) | Marketing programme spend / new paying customers in quarter | £308 | | £300 |
| Overdue undisputed debt over 30 days | Invoiced accounts, excluding disputed | £3,100 | £3,400 | |

**Statutory calendar (from the external accountant).** VAT return for the quarter to 31 October due 7 December 2026 per the HMRC online account, payment collected by direct debit in the week of 7 December; PAYE and NIC on the 22nd of each month; corporation tax return and statutory accounts for FY2026 filed in October. Owner for each: finance and operations manager; named deputy: external accountant. **Honest gap:** churn by segment is not yet in the pack because billing does not tag segment on cancellation; added to the CX review scope (N-BP-01, CX lead, due 10 December 2026, OPEN).

## Common mistakes

- **Numbers without reasons.** A variance column with no cause is not management information.
- **Hiding bad news in the appendix.** Directors read the summary first; put it there.
- **Mixing preliminary and final.** Label clearly and never overwrite a sent final pack; issue a new version.
- **Moving KPI goalposts.** Changing a denominator to improve a trend misleads; restate and footnote.
- **Cash only as a balance.** Show the forecast lowest point and headroom, not just today's balance.
- **Untied numbers.** A pack that does not reconcile to the ledger will eventually contradict the statutory accounts.
