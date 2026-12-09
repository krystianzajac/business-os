# Month-end close checklist and reconciliation pack

Executes route R07 (close, management accounts and audit), with R01 bookkeeping, R05 bank reconciliation and R06 payroll and tax as inputs. Feeds [MANAGEMENT_ACCOUNTS_BOARD_PACK.md](MANAGEMENT_ACCOUNTS_BOARD_PACK.md).

## Purpose

The month-end close turns a month of transactions into a set of books that a finance owner can sign off and lock: every balance sheet account reconciled to independent evidence, cut-off applied, accruals and prepayments posted, judgements reviewed, and the period locked so nobody can change it quietly afterwards. The reconciliation pack is the evidence: one page per balance sheet account showing the ledger balance, the independent balance, the reconciling items and who checked it.

A fast close that skips reconciliations is not a close. The measure is a locked period with no unexplained differences and no post-close surprises.

## When to use (and when not)

Use it:

- every month, to a published timetable in working days (WD) after month end;
- at year end, with the additional items marked "year end" and the external accountant's or auditor's requests added;
- after any system change, to prove balances moved correctly.

Do not use it:

- to fix errors in a closed period by editing entries. Corrections go through a linked reversing or adjusting journal in an open period, or an authorised reopen (R07);
- as a substitute for daily bank matching. The close checks the month; it should not be the first time anyone looks.

## Inputs and evidence

| Input | Source |
|---|---|
| Trial balance and general ledger detail | Accounting system |
| Bank and deposit statements, payment provider statements | Bank and provider, independently downloaded |
| Aged debtors and creditors | Accounting system subledgers |
| Payroll reports and liability statements | Payroll provider |
| VAT, PAYE, NIC and pension control accounts | Ledger plus provider and HMRC statements |
| Billing system subscription report | Billing system (for deferred income) |
| Contracts, purchase orders, supplier statements | Contract and purchase records |
| Fixed asset register | Ledger or register |
| Prior month pack | Last locked version |

## Template

### 1. Close timetable

| WD | Task | Owner (role) | Evidence | Status |
|---|---|---|---|---|
| WD-2 | Send cut-off reminders: invoices, expenses, timesheets, purchase orders | Bookkeeper agent | Reminder sent | |
| WD1 | Bank, deposit and provider statements downloaded; bank reconciliations prepared | Bookkeeper agent; reconciled by independent reconciler | Statement copies, rec sheets | |
| WD1 | Sales invoicing complete for the month; billing to ledger tie-out | Bookkeeper agent | Tie-out sheet | |
| WD2 | Purchase invoices posted; goods and services received not invoiced accrued | Bookkeeper agent; Controller review | Accruals schedule | |
| WD2 | Payroll journal posted from provider report; payroll control accounts reconciled | Tax and payroll liaison agent | Provider report, control rec | |
| WD3 | Prepayments, deferred income and accruals schedules updated and posted | Controller agent prepares; finance owner approves material items | Schedules | |
| WD3 | Fixed assets additions and depreciation | Controller agent | Register | |
| WD4 | Balance sheet reconciliations complete for every account | Preparers; independent reviewer | Pack pages | |
| WD4 | VAT, PAYE, pension control accounts agreed to returns and statements | Tax and payroll liaison agent | Control recs | |
| WD5 | Variance review: P&L against budget and prior month; flux on balance sheet | Treasury and FP&A agent; DA samples | Variance table | |
| WD5 | Qualified review of judgements (revenue, accruals, provisions, capitalisation) | External accountant or controller (human) | Review note | |
| WD6 | Finance owner sign-off; period lock applied in the accounting system | Finance owner; lock by authorised human | Lock read-back | |
| WD6 | Management accounts issued | Lead agent | Pack version | |

### 2. Balance sheet reconciliation register

| Account code | Account | Ledger balance | Independent balance | Source of independent balance | Reconciling items total | Unexplained difference | Preparer | Reviewer | Date | Status |
|---|---|---|---|---|---|---|---|---|---|---|

Spreadsheet formulas: `Unexplained difference = Ledger balance - Independent balance - Reconciling items total`. Status `=IF(ABS(K2)<=materiality_trivial,"RECONCILED","OPEN")`. A reconciliation with a non-zero unexplained difference above the trivial threshold is OPEN, however small the account.

### 3. Reconciliation page (one per account)

| Field | Entry |
|---|---|
| Account, entity, period end | |
| Balance per ledger | |
| Balance per independent source, with source reference | |
| Reconciling items (date, description, amount, expected clearance date, owner) | |
| Unexplained difference | |
| Items older than 60 days, with action | |
| Preparer, independent reviewer, dates | |

### 4. Standard accounts and what "independent" means

| Account | Independent evidence | Common reconciling items |
|---|---|---|
| Bank and deposit | Bank statement | Unpresented payments, receipts in transit |
| Payment provider clearing | Provider settlement report | Captured but unsettled payments, fees, refunds, chargebacks, reserves |
| Trade debtors | Aged debtors report agreed to control account | Unallocated cash, credit notes not matched |
| Trade creditors | Aged creditors agreed to control; supplier statements sampled | Invoices in dispute, payments in transit |
| Accruals | Schedule with evidence per line | Reversal of prior month accruals |
| Prepayments | Schedule: invoice, period covered, monthly release | Annual renewals |
| Deferred income | Billing system unearned revenue report | Annual plans, mid-month billing anniversaries |
| VAT control | VAT return and HMRC account | Current period movement |
| PAYE and NIC | Payroll provider liability report and HMRC statement | Month's liability not yet paid |
| Pension | Pension provider schedule | Contributions not yet collected |
| Fixed assets | Register | Disposals, additions not tagged |
| Share capital and reserves | Share register (Legal) | None expected without a share event |
| Suspense | Should be nil | Every item has an owner and deadline |

### 5. Journal log

| Journal ID | Type (routine, accrual, adjustment, reversal) | Description | Amount | Prepared by | Approved by | Evidence | Posted read-back |
|---|---|---|---|---|---|---|---|

### 6. Close sign-off

| Item | Answer |
|---|---|
| All reconciliations RECONCILED or open items listed with approval to carry | |
| Qualified judgements reviewed, by whom | |
| Post-close adjustments from last month and their cause | |
| Period lock applied, by whom, read-back time | |
| Finance owner sign-off reference | |

### 7. Small team or one signer

Segregation is never waived. In a small team, the person who posted an entry never reconciles that account, and the person who made or released a payment never reconciles that bank line. Where the finance owner is the only signatory and a second human (for example a part-time bookkeeper) posts the entries, the bank and payment reconciliations are done by a reconciler who is neither of them (the external accountant with read-only access, or the verifier-reconciler agent), and payment lines follow the one-signer route in [human-roles.md](../AGENTS/human-roles.md) (Minimum human cover) only while it is enabled. Every one-signer line released in the period is reconciled within the route's business-day deadline; a line still unmatched at the deadline is an exception sent through the incident path to the named exception reviewer, and the close lists it as OPEN. The owner never closes such an exception or reviews its reconciliation. The owner may sign off the close and apply the lock, but never reviews a reconciliation of entries they posted. With one human only, the close is prepared and listed as unreviewed, and independent review stays an open decision.

### 8. Open decisions and next actions

| ID | Decision, data request or gap | Owner | Unblocks | Due date | Status |
|---|---|---|---|---|---|

## How an agent runs it

1. **Publish the timetable.** At WD-2 confirm owners, the lock date and the materiality thresholds from the private profile. Write each working day as an absolute date and check every stated weekday against the calendar, skipping bank holidays; flag any conflict.
2. **If prerequisites are missing.** If a statement, provider report, payroll report or named reviewer is missing, do not wait: prepare every reconciliation you can, mark the missing independent balance Unknown with who will supply it and by when, keep that account OPEN, and list each gap in section 8 with an owner and what it unblocks. A missing reviewer or approval blocks the lock, not preparation.
3. **Download independent evidence.** Use the agent's read access to statements. Never use a figure supplied by the person who posted the entries as the independent balance.
4. **Prepare reconciliations.** Fill one page per account. Separate timing items (clear next month) from errors (need a correcting journal).
5. **Prepare journals.** Draft accruals, prepayments, deferred income and payroll journals with evidence. Routine journals may post under the standing route scope if R01 or R07 is enabled for them; anything novel, material, related-party or manual needs exact approval and, where a judgement is involved, qualified review.
6. **Independent review.** A reviewer who did not post the entries reviews each reconciliation. The controller never reconciles its own postings; the person who made a payment never reconciles that bank line. In a small team, use section 7.
7. **Variance review.** Explain movements above the threshold; the DA samples the explanations for plausibility. Signs of duplicate or fictitious entries go through the [incident path](../CONTROL_AND_INTERFACES.md#incident-path) at once.
8. **Lock.** The finance owner signs off; an authorised human applies the lock in the native system. The agent records the read-back.

**What the agent may do alone.** Download permitted statements, prepare reconciliations, schedules and draft journals, post routine journals only where a tested route grants standing scope, and issue the close status.

**What the agent may not do alone.** Post to a closed period, delete or overwrite posted entries, post novel or material journals without exact approval, apply or lift a period lock, reconcile its own postings, or decide an accounting judgement (revenue recognition, provisions, capitalisation, going concern). Those go to the controller, the qualified adviser and the finance owner.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used, sent, filed or paid while any gate is open. A field marked Unknown, with how and from whom it will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every balance sheet account has a reconciliation page, including those with nil balances.
- [ ] Independent balances come from a source the preparer did not create, or are Unknown with who will supply them and the account is OPEN.
- [ ] Unexplained differences are nil or within the trivial threshold and listed; anything else is OPEN.
- [ ] Reconciling items older than 60 days have an owner and action.
- [ ] Suspense is nil or every item has an owner and deadline.
- [ ] Deferred income agrees to the billing system's unearned revenue report.
- [ ] VAT, PAYE, NIC and pension control accounts agree to returns or provider statements.
- [ ] Journal log shows preparer, approver and evidence for every manual journal.
- [ ] Each reconciliation names its preparer and reviewer, and no preparer is named as reviewer of their own reconciliation; no payment maker or checker is named as reconciler of that payment.
- [ ] The timetable uses absolute dates; every stated weekday matches its date.
- [ ] Post-close adjustments from the previous month are explained, or stated as none.
- [ ] Where the one-signer route was used in the period, every one-signer payment line is reconciled by its deadline, or is an OPEN exception with the named exception reviewer; otherwise the close states that the route was not used.
- [ ] Gaps, pending approvals and open questions are listed in section 8, each with an owner.

### Adoption gates (before the output is used)

- [ ] Independent review of every reconciliation is complete and recorded.
- [ ] Qualified judgements are documented with reviewer name (role) and date.
- [ ] Finance owner sign-off reference recorded; period lock read-back recorded.

## Worked example

*Fictional example. Fernhill Software Ltd and every figure below are invented for illustration.*

**November 2026 close, Fernhill Software Ltd.** WD1 is Tuesday 1 December; lock target WD6, Tuesday 8 December. Materiality: trivial £50, review threshold £2,000 or 10% of the line. Preparer: pooled specialist agent, with the Finance Lead agent coordinating. Independent reconciler: the external accountant (read-only bank feed). Finance owner: the CEO. One-signer route: not used in the period (Fernhill has two eligible signatories).

**Reconciliation register (extract).**

| Account | Ledger | Independent | Source | Reconciling items | Unexplained | Status |
|---|---|---|---|---|---|---|
| 1200 Operating account | 411,160 | 412,400 | Bank statement 30 Nov | -1,240 unpresented supplier payment (26 Nov run) | 0 | RECONCILED |
| 1210 Deposit account | 150,000 | 150,000 | Bank statement | 0 | 0 | RECONCILED |
| 1220 Provider clearing | 8,620 | 8,620 | Provider settlement report: captured 29 to 30 Nov, settled 1 to 2 Dec | 0 | 0 | RECONCILED |
| 1100 Trade debtors | 41,800 | 41,800 | Aged debtors | 0 | 0 | RECONCILED |
| 2300 Deferred income | -53,900 | -53,140 | Billing unearned revenue report | 0 | -760 | OPEN |
| 2201 VAT control | -94,580 | -94,580 | Return for the quarter to 31 Oct (£70,020, collected by direct debit in week of 7 Dec) plus November movement (£24,560) | 0 | 0 | RECONCILED |
| 2210 PAYE and NIC | -24,800 | -24,800 | Payroll provider liability report | 0 | 0 | RECONCILED |
| 2220 Pension | -5,600 | -5,600 | Pension provider schedule | 0 | 0 | RECONCILED |
| 9999 Suspense | 320 | 0 | Should be nil | 320 unidentified receipt 27 Nov | 0 | OPEN (owner: bookkeeper, due WD3) |

Every line was prepared by the pooled specialist agent; bank and provider lines were reviewed by the external accountant and the rest by the independent reviewer agent, none of whom posted the entries they reviewed. The bank reconciliation reads: balance per statement £412,400, less unpresented payment £1,240, equals balance per ledger £411,160. The deferred income difference of £760 traced on WD3 to three upgrades from Core to Plus mid-month that the billing report treated as new periods; a correcting journal was drafted, approved by the CEO as finance owner (Fernhill has no controller; the Lead and the external accountant cover controller review) and posted, and the billing export rule was logged as a lesson. The £320 suspense receipt was identified on WD3 as a customer paying an invoice twice; allocated as a credit on account and referred to the CX lead before any refund (R04).

**Journals (extract).** J-2611-07 accrual for the external accountant's November fee £1,200 (routine, standing scope). J-2611-09 prepayment release for annual insurance £570 (routine). J-2611-12 deferred income correction £760 (adjustment, prepared by the pooled specialist agent, exact approval by the CEO, evidence attached).

**Sign-off.** The two open items above cleared on WD3 and were re-reviewed, so all accounts were reconciled by WD4 (Friday 4 December). The external accountant reviewed the deferred income method on WD5, Monday 7 December (no change to policy). Post-close adjustments to October: none. The CEO signed off on WD6 (SO-2026-11) and the finance and operations manager applied the lock in the accounting system; read-back confirmed November closed at 16:40. **Honest gap:** supplier statements were sampled for three of eleven suppliers only; full statement reconciliation is planned at year end (N-CL-01, finance and operations manager, due 9 April 2027, OPEN).

## Common mistakes

- **Reconciling to yourself.** Using a schedule the preparer built as the "independent" balance proves nothing.
- **Plugging differences.** Small unexplained differences hide duplicates and fraud; investigate, do not write off.
- **Ignoring the payment provider.** Card and direct debit clearing accounts hold fees, refunds and reserves that never show on the bank statement directly.
- **Deferred income by hand.** Subscription businesses billing on anniversaries need the billing system's unearned revenue report, not a percentage.
- **Editing closed periods.** Always correct through a linked journal in an open period.
- **No lock.** A period that stays open invites late changes that silently alter reported results.
- **Treating speed as the goal.** Close days fall naturally when reconciliations are done daily; cutting steps only moves errors to next month.
