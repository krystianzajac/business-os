# 13-week cash flow forecast with scenarios

Executes route R05 (cash, bank reconciliation and runway). Feeds R08 budgets, R07 board packs and R10 fundraising when it is enabled.

## Purpose

A 13-week cash flow forecast shows, week by week, what cash will actually arrive and leave each bank account over the next quarter, and how close the business comes to its approved cash floor. It is the main early warning for a cash shortfall. It answers three questions: when is our lowest cash point, how much headroom do we have over the floor at that point, and what happens if receipts slip or costs rise.

It is a direct (receipts and payments) forecast built from dated items, not a profit forecast divided into weeks. Profit and cash differ by VAT, payroll timing, payment terms, annual prepayments and capital spend; the forecast must show those differences, not smooth them away.

## When to use (and when not)

Use it:

- every week, refreshed on a fixed day after the bank reconciliation for the prior week is complete;
- immediately when a large receipt slips, a new commitment is proposed, or a payment provider changes settlement terms;
- before any decision that changes cash by more than the configured materiality (hiring, renewals, financing);
- as the cash basis for a board pack or an investor conversation.

Do not use it:

- as a budget. The budget (see [BUDGET_AND_ROLLING_FORECAST.md](BUDGET_AND_ROLLING_FORECAST.md)) is the approved plan; this is the best current estimate of cash;
- to decide which creditors to pay or defer. That is a human decision, and if solvency is in question it needs qualified advice (CORE_RULES rule 12);
- as evidence of cash. Only a reconciled bank balance is cash.

## Inputs and evidence

| Input | Source | Freshness rule |
|---|---|---|
| Opening cleared balance per account | Reconciled bank statement or feed (R05) | As at the forecast start date; state any unreconciled difference |
| Restricted or blocked cash | Bank, payment provider reserve notices, deposit terms | Current notice |
| Receipts from customers | Billing system, payment provider settlement schedule, aged debtors | Current week |
| Payroll, PAYE, NIC and pension | Payroll provider reports, People-approved changes and start dates | Latest approved run plus approved hires |
| VAT and other taxes | VAT control account, tax calendar from the qualified adviser | Latest return or control account |
| Supplier payments | Approved purchase ledger, payment run schedule, card statements | Current week |
| Commitments and reservations | Commitment register (R08), contracts, renewals | Current |
| Debt and financing | Facility agreements, signed term sheets, cleared proceeds only | Current |
| Prior forecast | Last frozen version | For variance and accuracy |

Every line carries a source pointer and a confidence label (high: contracted or scheduled; medium: based on stable history; low: estimate or assumption).

## Template

### Section 1: Header

| Field | Entry |
|---|---|
| Entity and currency | |
| Forecast ID and version | |
| Start week (week commencing) and as-of time | |
| Week convention and boundaries (for example Monday to Sunday; W1 = first to last date) | |
| Date conflicts found in inputs, reading used, decision reference | |
| Prepared by, reviewed by | |
| Approved cash floor and its source | |
| Watch threshold and its source | |
| Opening cleared cash per account | |
| Restricted or inaccessible cash excluded | |
| Unreconciled differences | |

### Section 2: Statutory and tax payments

Ask about every row; never assume one does not apply. Each row is Known (amount, due date and a cited source such as the HMRC online account, an adviser's letter, the council bill or the provider schedule) or Unknown with who will confirm and by when. Never state a statutory due date as fact without a source. A date derived from a standard rule (for example corporation tax for a company that is not large: nine months and one day after the accounting period end; quarterly VAT: one month and seven days after the quarter end) may be used only as PROVISIONAL, labelled derived, placed in the earlier possible week, with confirmation requested. Where an item applies or may apply and the amount is not known, use a low-confidence estimate with its basis in base if one exists; otherwise give it its own scenario line (Section 5) and a decision request.

| Payment | Applies (Y, N with source, Unknown) | Amount | Due date and week | Source | If Unknown: who confirms, by when |
|---|---|---|---|---|---|
| Corporation tax (including quarterly instalment payments if the company is large) | | | | | |
| VAT (including payments on account or annual accounting instalments) | | | | | |
| PAYE and NI (employee and employer), with student loan and apprenticeship levy | | | | | |
| Pension contributions | | | | | |
| Business rates | | | | | |
| Any other instalment regime (for example a Time to Pay arrangement, CIS, duties) | | | | | |

### Section 3: Assumptions

One row per assumption; grid cells reference these cells, with no typed numbers inside formulas.

| ID | Description | Value | Source | Confidence | Owner | Last checked |
|---|---|---|---|---|---|---|

### Section 4: Weekly grid (spreadsheet layout)

One sheet per entity. Columns B to N are weeks 1 to 13; column O is the total. Amounts in whole pounds including VAT where VAT is paid or received.

| Row | Column A label | Formula or source (week columns) |
|---|---|---|
| 4 | Opening cash | Week 1: reconciled opening balance; later weeks: `=previous column row 30` (for example `C4 = B30`) |
| 6 | Customer receipts: card and direct debit settlements | Provider settlement schedule, net of fees |
| 7 | Customer receipts: invoiced accounts | Aged debtors by expected payment week |
| 8 | Other receipts (interest, grants received, refunds) | Dated evidence only |
| 9 | Total receipts | `=SUM(B6:B8)` |
| 11 | Net pay | Payroll schedule |
| 12 | PAYE and NIC | Payroll provider liability report and due date |
| 13 | Pension contributions | Pension provider schedule |
| 14 | VAT | VAT control account and due date |
| 15 | Corporation tax and other taxes | Section 2 |
| 16 | Supplier payment runs | Purchase ledger due dates in run weeks |
| 17 | Card and direct debit settlements | Card statements, mandates |
| 18 | Rent, insurance and annual renewals | Contracts and commitment register |
| 19 | Capital expenditure | Approved purchase orders |
| 20 | Debt service | Facility schedule |
| 21 | Other committed payments | Commitment register |
| 22 | Total payments | `=SUM(B11:B21)` |
| 24 | Net cash flow | `=B9-B22` |
| 26 | Closing cash before management actions | `=B4+B24` |
| 27 | Approved management actions (only those already approved) | Decision record reference |
| 30 | Closing cash | `=B26+B27` |
| 32 | Cash floor | Fixed reference cell, for example `=$Q$2` |
| 33 | Headroom over floor | `=B30-B32` |
| 34 | Floor breach flag | `=IF(B33<0,"BREACH",IF(B33<$Q$3,"WATCH","OK"))` where `Q3` holds the watch threshold |
| 36 | Lowest closing cash in horizon | `=MIN(B30:N30)` (in column O) |
| 37 | Week of lowest point | `=INDEX(B$1:N$1,MATCH(O36,B30:N30,0))` |

Assumptions live in Section 3 (a separate sheet in a spreadsheet). If no spreadsheet is available, produce the same rows as a table, state that the values are typed, show the cross-cast (totals, and week 13 closing equal to opening plus all net flows), and list the spreadsheet build as a next action.

### Section 5: Scenario grid

| Scenario | Definition | Typical adjustments |
|---|---|---|
| Base | Most likely outcome: contracted and scheduled items, stable-history estimates, and the most likely reading of each ambiguous input | No unreceived financing; no unapproved actions |
| Downside | Plausible adverse case, taking the conservative reading of every material ambiguity | Receipts slip two weeks, churn or volume down, one cost overrun |
| Stress | Severe but possible combination, taking the conservative reading of every material ambiguity | Provider withholds settlements, receipts slip four weeks, larger volume fall |
| Upside (optional) | Plausible favourable case | Only items with a named source; never used to approve spend |
| Ambiguity (one line per material input ambiguity) | Base with one input read the other plausible way, for example a payroll figure "including employer costs" that may or may not already include the PAYE and NIC paid the following month | Only that one change. Base uses the most likely reading (the one the evidence best supports; where neither is better supported, the preparer's stated judgement of the more likely); the line shows the other reading by name; each line has its own lowest point and week and a decision request to resolve it |

Build scenarios as copies of the grid driven by a scenario selector cell, or as separate sheets referencing the base with adjustment rows. Record each adjustment as an assumption with an ID, and state whether downside and stress combine their factors. Where a combined case breaches the floor, also show the single factors that drive it, so the owner can see which one matters.

### Section 6: Summary block

| Measure | Base | Downside | Stress | Each ambiguity line |
|---|---|---|---|---|
| Lowest closing cash and week | | | | |
| Headroom over floor at lowest point | | | | |
| Closing cash week 13 | | | | |
| Items just beyond week 13 that matter (memo) | | | | |
| Financing or receipts excluded from base | | | | |

### Section 7: Variance to last week's forecast

| Line | Last forecast for this week | Actual | Variance | Cause | Timing or permanent |
|---|---|---|---|---|---|

### Section 8: Commentary, risks and proposed actions

Three to six sentences: what changed, the lowest point (stating the base and the lowest ambiguity line together), the main risks, and proposed actions with owners. Proposed actions are proposals until a human decides them.

### Section 9: Open decisions and next actions

| ID | Decision, data request or gap | Owner | Unblocks | Due date | Status |
|---|---|---|---|---|---|

## How an agent runs it

1. **Confirm scope.** Check the forecast task, entity, owner and cash floor in the private profile. If the floor is null, produce the forecast but mark headroom "floor not set" and raise one decision request.
2. **If prerequisites are missing.** If the reconciled balance, aged debtors, payroll and tax calendar or commitment register is missing, do not wait: use labelled assumptions (low confidence) or Unknown in their place, label the forecast PRELIMINARY, and list each gap in Section 9 with an owner, what it unblocks and a date. Roles not yet assigned (verifier, reviewer) are written Unassigned and listed the same way. A missing approval blocks use, not drafting.
3. **Check dates.** Fix the week convention and write each week's first and last date. Check every weekday stated in the inputs against the calendar. Where an input conflicts (a weekday that does not match its date, a due date on a non-working day), flag it in the header, state the reading used and raise a decision request; never choose silently.
4. **Start from reconciled cash.** Use the bank reconciliation for the opening date. If it is not complete, label the forecast PRELIMINARY and list the unreconciled amount; never treat ledger balance as bank balance.
5. **Build receipts from evidence.** Use provider settlement schedules and aged debtors. Apply observed payment behaviour per customer group, not contractual terms alone. Disputed debt goes to a later week or out of base, with a note.
6. **Build payments from obligations.** Fill Section 2 first, asking the owner or adviser about every row. Payroll and tax first, then contracted and committed items from the commitment register, then routine supplier runs. Include VAT at the amount in the control account and the due date from the tax calendar. An order already placed is a commitment: put it in base in its expected payment week, and if it has no approval or reservation record, report it through the [incident path](../CONTROL_AND_INTERFACES.md#incident-path) as an unrecorded commitment.
7. **Run scenarios and the summary.** Base takes the most likely reading of each ambiguous input; show each material ambiguity as its own named scenario line (Section 5), not only in notes; downside and stress take the conservative readings. Fill the summary block and variance table. Check that totals cross-cast and that week 13 closing equals opening plus all net flows.
8. **Raise breaches at once.** If any scenario or ambiguity line falls below the floor, below zero or under the watch threshold, or shows possible missed payroll or tax or a covenant risk, start the [incident path](../CONTROL_AND_INTERFACES.md#incident-path) and record the time; do not wait for review.
9. **Independent check.** The verifier compares opening cash to the bank statement, samples ten lines to source, and confirms that no unreceived financing or unapproved action sits in base.
10. **Publish the internal view.** Share the approved internal view with as-of time and unknowns to the finance owner.

**What the agent may do alone.** Read permitted sources, build and refresh the forecast, run scenarios and publish the internal view to the named finance owner. This is internal analysis (F0 or F1 in SHADOW or the mode set for R05).

**What the agent may not do alone.** Move cash between accounts, schedule or defer any payment, contact creditors, lenders or investors, treat a term sheet or claim as cash, or decide what to do about a shortfall. If any scenario shows a floor breach, possible missed payroll or tax, or a covenant risk, raise it at once through the [incident path](../CONTROL_AND_INTERFACES.md#incident-path); the finance owner, with qualified advice where solvency is in question, decides the response.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used, sent, filed or paid while any gate is open. A field marked Unknown, with how and from whom it will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Opening cash is stated per account with its source and as-of, restricted cash excluded; if the reconciliation is not complete, the forecast is PRELIMINARY and the unreconciled amount is stated.
- [ ] Every line has a source pointer and a confidence label.
- [ ] In a spreadsheet, grid cells reference assumption cells with no typed numbers inside formulas; a table-only draft says its values are typed and shows the cross-cast.
- [ ] The week convention and every week's first and last date are stated; every weekday stated matches its date; any date conflict in the inputs is flagged with the reading used and a decision request.
- [ ] Every row of Section 2 (corporation tax, VAT, PAYE and NI, pension, business rates, other instalment regimes) is Known with a cited source or Unknown with who confirms and by when; no statutory due date is stated as fact without a source, and derived dates are PROVISIONAL.
- [ ] Payroll, PAYE, NIC, pension, VAT and corporation tax appear on their due weeks.
- [ ] Annual and quarterly items (rent, insurance, renewals) are present in the right week, or marked Unknown with who will confirm them.
- [ ] Base excludes unreceived financing, unconfirmed grants or tax credits, and unapproved actions; orders already placed are in base as commitments.
- [ ] Downside and stress scenarios are defined in writing, each adjustment has an assumption ID, and the definition says whether factors are combined.
- [ ] Base uses the most likely reading of each ambiguous input; every material ambiguity is its own named scenario line with its lowest point and week and a decision request; downside and stress take the conservative readings.
- [ ] Lowest point, week and headroom are stated for every scenario, or headroom is "floor not set" with a decision request.
- [ ] Material items falling just beyond week 13 are shown as a memo.
- [ ] Variance to last week's forecast is explained line by line where above materiality, or marked not applicable for a first version.
- [ ] Any scenario below the floor, below zero or under the watch threshold is stated in the commentary and the [incident path](../CONTROL_AND_INTERFACES.md#incident-path) has been started as defined there (step 1 recorded with the time; steps 2 and 3 done or recorded with the fallback used and NOT AUTOMATED).
- [ ] Version, as-of time and preparer are recorded; gaps, decisions and unassigned roles are listed in Section 9, each with an owner.

### Adoption gates (before the output is used)

- [ ] Opening cash ties to the reconciled bank balance, per account.
- [ ] The cash floor and watch threshold are set by the finance owner and their source is recorded.
- [ ] An independent reviewer has checked opening cash, sampled lines to source and confirmed the base exclusions, and is named.
- [ ] Every breach or watch flag has been acknowledged by the finance owner or deputy, and its BNDP commitment is closed or open with a due date.

## Worked example

*Fictional example. Fernhill Software Ltd and every figure below are invented for illustration.*

**Section 1: Header.** Fernhill Software Ltd, GBP. Forecast CF-2026-48, version 1. Start week commencing 30 November 2026, as of 09:00 Monday 30 November. Weeks run Monday to Sunday: W1 is 30 November to 6 December 2026 and W13 is 22 to 28 February 2027. No date conflicts in the inputs. Prepared by the pooled specialist agent, verified by the independent reviewer agent, reviewed by the finance and operations manager. Cash floor £250,000 (board minute BM-2026-09, roughly two months of payroll and fixed costs); watch threshold: headroom below £100,000 (private profile). Values are from forecast workbook CF-2026-48, where grid cells reference the assumptions sheet. Opening cleared cash £562,400: operating account £412,400 and instant-access deposit £150,000. No restricted cash. Unreconciled difference: nil.

**Section 2: Statutory and tax payments.** Year end 31 March.

| Payment | Applies | Amount | Due date and week | Source | If Unknown |
|---|---|---|---|---|---|
| Corporation tax | Y | Nil for the year to 31 March 2026 (losses brought forward); nil instalments | 1 January 2027 (W5), nil payment | Return filed October 2026 and the external accountant's confirmation; not a large company, so no quarterly instalments | Year to 31 March 2027 re-checked at year end (A5) |
| VAT | Y | £70,020 for the quarter to 31 October | Direct debit in W2 | VAT return and HMRC online account; not in payments on account or annual accounting | Quarter to 31 January: memo beyond W13 |
| PAYE and NI | Y | £24,800 a month; the W13 payment adds the new starters (A3) | 22nd of each month (W4, W8, W13) | Payroll provider liability report; new starters from offer letters (A3) | |
| Pension contributions | Y | £5,600 a month; the W13 payment adds the new starters (A3) | Collected with PAYE on the 22nd | Pension provider schedule | |
| Business rates | N | Nil paid directly | Not applicable | Lease: the landlord pays rates within the quarterly rent (A8) | |
| Other instalment regimes | N | None | Not applicable | External accountant: no Time to Pay arrangement, CIS or duties | |

**Section 3: Assumptions.** A1 subscription settlements £29,000 a week in December rising about 1% a month, net of provider fees (settlement history, high confidence). A2 invoiced accounts (85 larger firms on 30-day terms) pay on the pattern of the last six months (medium). A3 December payroll paid early on 23 December; two engineers start 4 January, adding £7,800 net pay and £4,500 PAYE, NIC and pension a month (offer letters, high). A4 VAT for the quarter to 31 October, £70,020, collected by direct debit in week 2 (VAT return and HMRC account, high). A5 corporation tax nil in the horizon (Section 2; medium; re-check at year end). A6 CRM annual renewal £14,400 in week 11 (commitment register RES-2026-031, high). A7 annual insurance renewal £6,800 in week 7 (broker's renewal notice, high); the notice also offers ten monthly instalments of £720 from January and the CEO has not chosen (D-CF-01), so base uses the single payment, the most likely reading because Fernhill has paid this policy in one sum in each of the last three years (payment history); the instalment reading is ambiguity line A7, and downside and stress keep the single payment, which is also the conservative reading inside the horizon. A8 quarterly rent in advance £12,600 in week 4 (lease, high). A9 two laptops for the new engineers £3,600 in week 10 (approved PO-2026-070, high).

**Section 4: Base forecast (£).**

| Week | W/c | Subscriptions | Invoiced | Total receipts | Payroll and pension | VAT | Suppliers and card | Rent and other | Total payments | Net flow | Closing cash | Headroom |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| W1 | 30 Nov | 29,000 | 14,000 | 43,000 | 0 | 0 | 5,200 | 0 | 5,200 | 37,800 | 600,200 | 350,200 |
| W2 | 7 Dec | 29,000 | 6,000 | 35,000 | 0 | 70,020 | 24,400 | 0 | 94,420 | -59,420 | 540,780 | 290,780 |
| W3 | 14 Dec | 29,000 | 4,000 | 33,000 | 0 | 0 | 1,100 | 0 | 1,100 | 31,900 | 572,680 | 322,680 |
| W4 | 21 Dec | 29,000 | 9,000 | 38,000 | 82,900 | 0 | 800 | 12,600 | 96,300 | -58,300 | 514,380 | 264,380 |
| W5 | 28 Dec | 29,000 | 3,000 | 32,000 | 0 | 0 | 0 | 0 | 0 | 32,000 | 546,380 | 296,380 |
| W6 | 4 Jan | 29,300 | 18,000 | 47,300 | 0 | 0 | 29,300 | 0 | 29,300 | 18,000 | 564,380 | 314,380 |
| W7 | 11 Jan | 29,300 | 7,000 | 36,300 | 0 | 0 | 1,000 | 6,800 | 7,800 | 28,500 | 592,880 | 342,880 |
| W8 | 18 Jan | 29,300 | 4,000 | 33,300 | 30,400 | 0 | 900 | 0 | 31,300 | 2,000 | 594,880 | 344,880 |
| W9 | 25 Jan | 29,300 | 8,000 | 37,300 | 60,300 | 0 | 1,000 | 0 | 61,300 | -24,000 | 570,880 | 320,880 |
| W10 | 1 Feb | 29,600 | 16,000 | 45,600 | 0 | 0 | 29,900 | 3,600 | 33,500 | 12,100 | 582,980 | 332,980 |
| W11 | 8 Feb | 29,600 | 8,000 | 37,600 | 0 | 0 | 1,000 | 14,400 | 15,400 | 22,200 | 605,180 | 355,180 |
| W12 | 15 Feb | 29,600 | 5,000 | 34,600 | 0 | 0 | 900 | 0 | 900 | 33,700 | 638,880 | 388,880 |
| W13 | 22 Feb | 29,600 | 8,000 | 37,600 | 95,200 | 0 | 1,100 | 0 | 96,300 | -58,700 | 580,180 | 330,180 |
| Total | | 380,600 | 110,000 | 490,600 | 268,800 | 70,020 | 96,600 | 37,400 | 472,820 | 17,780 | | |

Week 1 supplier payments include £1,240 from the 26 November run that had not cleared at the opening date (see the November bank reconciliation) and the 3 December payment run of £3,960. Other supplier and card amounts are the purchase ledger's due dates in run weeks plus card and direct debit mandates, including the monthly hosting and messaging bills in weeks 2, 6 and 10 (purchase ledger and mandates, medium). Week 4 combines December net pay (£52,500), PAYE and NIC (£24,800), pension (£5,600) and the quarterly rent in advance (£12,600). Week 13 combines February net pay, PAYE and NIC on January pay, and pension. "Rent and other" also holds the annual insurance renewal (A7, week 7) and the laptops (A9, week 10).

**Sections 5 and 6: Scenario grid and summary.**

| Measure | Base | Downside | Stress | Ambiguity A7 (insurance by instalments) |
|---|---|---|---|---|
| Definition | As above | Factors combined, with the conservative reading of A7 (single payment): invoiced receipts slip two weeks; subscriptions 6% lower from January; £2,000 a week contractor cover from January | Factors combined, with the conservative reading of A7: provider withholds two weeks of settlements (weeks 5 and 6, released week 9); invoiced receipts slip four weeks; subscriptions 10% lower from January; contractor cover as downside | Base, with insurance paid as £720 instalments in weeks 7 and 11 instead of £6,800 in week 7 |
| Lowest closing cash | £514,380 (W4) | £501,380 (W4) | £470,080 (W6) | £514,380 (W4) |
| Headroom at lowest point | £264,380 | £251,380 | £220,080 | £264,380 |
| Closing cash W13 | £580,180 | £536,780 | £503,580 | £585,540 |
| Memo beyond W13 | VAT for the quarter to 31 January, estimated £74,000, due early March (week 14) | Same | Same | Same, plus eight instalments (£5,760) from March |
| Excluded from base | R&D tax relief claim of £38,000 submitted by the external accountant; timing and amount not confirmed | Same | Same | Same |

**Section 8: Commentary.** The lowest base point is £514,380 in W4, and the lowest ambiguity line (A7) is the same. Cash stays well above the £250,000 floor and the £100,000 watch threshold in every scenario and the ambiguity line, so the incident path was not started; the lowest base point is the week before Christmas when payroll, PAYE and quarterly rent fall together. Fernhill is cash generative, so a burn-based runway figure is not meaningful and is not shown. The main sensitivity is the timing of the 85 invoiced accounts (£110,000 over the quarter); the stress case shows that a two-week provider hold costs about £55,000 of headroom temporarily. Proposed action for the finance owner: none required; consider whether the £150,000 deposit balance should stay instant access over Christmas (finance owner's decision). Variance: not applicable, as this is version 1. **Honest gap:** A2 rests on six months of history from a customer group that is growing; accuracy will be measured from week 2 and the assumption revisited after four weeks.

**Section 9: Open decisions and next actions.** D-CF-01 insurance payment basis (single payment or instalments): CEO, unblocks A7, due 4 January 2027, OPEN. D-CF-02 deposit balance access over Christmas: CEO, due 18 December 2026, OPEN. N-CF-01 confirm the R&D claim timing with the external accountant: pooled specialist agent, due 11 December 2026, OPEN.

## Common mistakes

- **Starting from the ledger, not the bank.** Unreconciled ledger balances carry duplicates and missing items into every week.
- **Monthly profit divided by four.** It hides payroll weeks, quarterly VAT and annual renewals, which is exactly where shortfalls happen.
- **Contractual terms instead of behaviour.** Customers on 30-day terms often pay in 40; use observed patterns.
- **Financing in base.** A term sheet, investor interest or a submitted tax credit claim is not cash until it clears.
- **Forgetting VAT.** Receipts include VAT that belongs to HMRC; the payment must appear on its due week.
- **No memo beyond the horizon.** A large item in week 14 can make week 13 look safe.
- **Never checking accuracy.** Without a frozen prior version and a variance table, forecast error and bias stay invisible.
- **Deciding the response.** The forecast informs the finance owner; it does not choose which creditor waits.
