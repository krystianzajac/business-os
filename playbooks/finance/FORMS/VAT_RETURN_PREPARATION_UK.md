# VAT return preparation checklist (UK)

Executes route R06 (payroll and tax coordination) for VAT, with R07 close as the input. Feeds [CASH_FLOW_13_WEEK.md](CASH_FLOW_13_WEEK.md) (VAT payment week) and [MONTH_END_CLOSE.md](MONTH_END_CLOSE.md) (VAT control account).

**Important.** This checklist supports, and does not replace, a qualified tax adviser. VAT rules, rates, thresholds, deadlines, schemes and Making Tax Digital requirements change. Before relying on anything here, check current HMRC guidance on GOV.UK (including the general VAT guide, VAT Notice 700, and the Making Tax Digital for VAT guidance) and confirm treatment with the business's adviser. Nothing in this template states a current threshold, rate or deadline as fact; it takes them from the adviser and the business's HMRC online account.

## Purpose

A VAT return reports output VAT on sales, input VAT on purchases and the net amount due to or from HMRC for a period. Preparing it well means the figures come from complete, reconciled digital records, unusual items have been reviewed by someone qualified, the return agrees to the ledger, and it is submitted and paid on time by an authorised human. This checklist gives the preparation steps, the box-by-box tie-out, the review points and the evidence to keep.

## When to use (and when not)

Use it:

- for every VAT return period, starting at the period-end close;
- when the business starts trading overseas, buys services from abroad, changes scheme or has a one-off transaction (property, asset sale, grant);
- before a voluntary disclosure or error correction, as the evidence pack for the adviser.

Do not use it:

- to decide VAT liability, place of supply, partial exemption or scheme eligibility; those are adviser judgements;
- to file. Filing is a human action by an authorised person through MTD-compatible software.

## Inputs and evidence

| Input | Source |
|---|---|
| VAT registration details, period dates, scheme | HMRC online account, adviser |
| Locked ledger for the period, VAT reports by tax code | Accounting system |
| Sales invoices and credit notes, billing system VAT report | Billing, ledger |
| Purchase invoices and receipts with valid VAT evidence | Purchase ledger, document store |
| Imports of services and goods, reverse charge items | Purchase ledger, supplier location |
| Payment provider and bank statements | For cash accounting schemes, if used |
| Prior returns and adviser notes | Tax file |
| Due date and payment method | HMRC online account |

## Template

### 1. Period header

| Field | Entry |
|---|---|
| Entity, VAT registration number (stored privately, referenced only) | |
| Period start and end | |
| Scheme(s) in use, per adviser | |
| Submission due date and payment due date, from HMRC online account | |
| Payment method (direct debit or other) | |
| Preparer, reviewer, qualified adviser, authorised submitter | |

### 2. Pre-preparation checklist

| # | Check | Done | Evidence |
|---|---|---|---|
| 1 | Period closed and locked in the ledger, or a VAT cut-off applied | | |
| 2 | Bank, provider and sales ledger reconciled for the period | | |
| 3 | All sales invoices and credit notes for the period recorded; billing system VAT agrees to ledger output VAT | | |
| 4 | Purchase invoices posted with correct tax codes; input VAT only where valid evidence exists | | |
| 5 | Overseas suppliers identified; reverse charge applied where the adviser confirms it applies | | |
| 6 | Non-recoverable items checked (for example certain entertainment or private use, per adviser) | | |
| 7 | Exempt and outside-scope items coded correctly (wages, PAYE, insurance, bank charges, per adviser) | | |
| 8 | Capital items and any special schemes reviewed with the adviser | | |
| 9 | Bad debt relief claims or repayments reviewed against the adviser's conditions | | |
| 10 | Errors found in earlier periods listed for the adviser to decide correction method | | |
| 11 | Digital links intact from source records to return (no manual re-keying between systems) | | |

### 3. Box-by-box tie-out

| Box | What it holds (our words; what counts: HMRC's current VAT Notice 700/12) | Ledger source | Amount | Variance to ledger | Notes |
|---|---|---|---|---|---|
| 1 | Output VAT for the period, without box 2 | Output VAT codes plus reverse charge output | | | |
| 2 | VAT owed on goods brought into Northern Ireland from the EU, including related costs we pay the supplier (where applicable) | Per adviser | | | |
| 3 | Boxes 1 and 2 together | Calculated | | | |
| 4 | Input VAT we reclaim, including on box 2 goods | Input VAT codes plus reverse charge input | | | |
| 5 | Difference between boxes 3 and 4: to pay, or to reclaim | Calculated | | | |
| 6 | Net sales and other outputs, VAT left out | Sales net amounts plus reverse charge values as advised | | | |
| 7 | Net purchases and other inputs, VAT left out | Purchase net amounts as advised | | | |
| 8 | Goods sent from Northern Ireland to the EU, with related costs, VAT left out; also in box 6 (where applicable) | Per adviser | | | |
| 9 | Goods brought into Northern Ireland from the EU, with related costs, VAT left out; also in box 7 (where applicable) | Per adviser | | | |

Spreadsheet checks: `Box 3 = Box 1 + Box 2`; `Box 5 = ABS(Box 3 - Box 4)` with the sign recorded separately; `Box 5 = VAT control account movement for the period` (difference must be explained); `Box 1 / Box 6` and `Box 4 / Box 7` ratios compared with the prior four periods, with any move of more than a few points explained.

### 4. Reasonableness review

| Test | This period | Prior period | Same period last year | Explanation |
|---|---|---|---|---|
| Net sales (Box 6) against management accounts revenue | | | | |
| Output VAT as % of Box 6 | | | | |
| Input VAT as % of Box 7 | | | | |
| Largest ten input VAT items checked to invoices | | | | |
| Any single item above the review threshold | | | | |

### 5. Review and submission record

| Step | Who | Date | Evidence |
|---|---|---|---|
| Draft return and tie-out prepared | Agent | | |
| Independent check of tie-out | Verifier | | |
| Qualified review of treatment and unusual items | Adviser | | |
| Approval to submit | Finance owner | | |
| Submission through MTD-compatible software | Authorised human | | HMRC receipt reference |
| Payment made or direct debit confirmed | Authorised human (R04) | | Bank evidence |
| VAT control account cleared on settlement | Controller | | |

### 6. Open decisions and next actions

| ID | Decision, data request or gap | Owner | Unblocks | Due date | Status |
|---|---|---|---|---|---|

## How an agent runs it

1. **Collect dates.** Read the period, due dates and payment method from the HMRC online account record or adviser calendar. If either is missing, raise it to the tax and payroll liaison owner well before the period end. Write every date in full and check any stated weekday against the calendar; flag a conflict rather than choosing.
2. **If prerequisites are missing.** If the period is not locked, the adviser is not named, or invoices, supplier locations or dates are missing, do not wait and do not guess a treatment, rate or deadline: prepare the tie-out from what exists, mark each gap Unknown with who will supply it, and list it in section 6 with an owner and what it unblocks. If the payment amount is uncertain, put a labelled estimate and its range in the cash forecast. A risk of late filing or payment goes through the [incident path](../CONTROL_AND_INTERFACES.md#incident-path).
3. **Run the pre-preparation checklist.** Flag gaps (missing invoices, unknown supplier location, unclear coding) to the bookkeeper and adviser as a list, not as guesses.
4. **Prepare the tie-out.** Pull the VAT reports, fill the box table, run the spreadsheet checks and the reasonableness review.
5. **Assemble the adviser pack.** Tie-out, exceptions, unusual items, error list and questions.
6. **Record.** After a human submits and pays, record the receipt reference and payment evidence and reconcile the control account.

**What the agent may do alone.** Read permitted records, prepare the tie-out and adviser pack, flag issues, update the forecast with the payment week and amount, and record evidence.

**What the agent may not do alone.** Decide VAT treatment, apply a scheme, correct prior period errors, submit the return, authorise or make payment, or communicate with HMRC. Filing and payment are HUMAN_EXECUTED by an authorised person after qualified review (R06, CONTROL_AND_INTERFACES).

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used, sent, filed or paid while any gate is open. A field marked Unknown, with how and from whom it will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Period dates and due dates come from the HMRC online account or adviser, not memory, or are Unknown with who will confirm them; every stated weekday matches its date.
- [ ] Ledger period locked or VAT cut-off applied before preparation, or the tie-out is labelled PRELIMINARY.
- [ ] Billing VAT agrees to ledger output VAT.
- [ ] Box 3 and Box 5 arithmetic is correct, and Box 5 agrees to the VAT control account movement or the difference is explained.
- [ ] Ratios compared with prior periods and moves explained.
- [ ] Digital links intact; no re-keyed figures.
- [ ] Payment week and amount (or a labelled estimate) in the 13-week forecast.
- [ ] Treatment questions are listed for the adviser, not answered by the agent; gaps are listed in section 6, each with an owner.

### Adoption gates (before the output is used)

- [ ] Ledger period locked or VAT cut-off applied before the return is approved.
- [ ] Reverse charge and non-recoverable items have adviser confirmation.
- [ ] Independent check of the tie-out recorded.
- [ ] Qualified review, approval and submission recorded with names (roles), dates and receipt.

## Worked example

*Fictional example. Fernhill Software Ltd and every figure below are invented for illustration. The boxes and treatment shown are as Fernhill's fictional adviser advised for its own facts; they are not guidance for any real business.*

**Quarter 1 August to 31 October 2026.** Standard accounting (invoice basis), per the external accountant. Period locked in the ledger (October close, SO-2026-10). Due date 7 December 2026 and direct debit collection in the week of 7 December, both taken from the HMRC online account. Preparer: tax and payroll liaison agent. Verifier: independent reviewer agent. Qualified review: external accountant. Approval: CEO. Submitter: finance and operations manager through the accounting system's MTD connection.

**Tie-out (£).**

| Box | Amount | Source | Note |
|---|---|---|---|
| 1 | 82,920 | Output VAT on UK subscriptions £79,620 plus reverse charge output £3,300 | Reverse charge on hosting and software services from overseas suppliers (£16,500 net), as advised |
| 2 | 0 | | Not applicable |
| 3 | 82,920 | | |
| 4 | 12,900 | Input VAT on UK purchases £9,600 plus reverse charge input £3,300 | Fernhill fully recovers input VAT per adviser |
| 5 | 70,020 | | Agrees to VAT control account movement |
| 6 | 414,600 | Net subscription sales £398,100 plus reverse charge services £16,500 | Billing VAT report agreed to ledger |
| 7 | 64,500 | Purchases £48,000 plus reverse charge services £16,500 | Excludes wages, PAYE and NIC, and exempt items per adviser |
| 8 | 0 | | Not applicable |
| 9 | 0 | | Not applicable |

**Reasonableness.** Box 6 net sales of £398,100 against management accounts subscription revenue of £397,350 for August to October; the £750 difference is the timing of mid-month upgrades between billing and recognition (see the November close deferred income item). Output VAT is 20.0% of UK net sales, which the adviser confirmed is consistent with all of Fernhill's sales being standard rated at the rate applying in the period. Input VAT ratio is in line with the prior four quarters. Digital links: billing and bank feeds post to the ledger, and the return is filed from the ledger through the MTD connection; no figures were re-keyed.

**Issues for the adviser.** I1: one overseas design tool was coded as UK standard rated with £96 input VAT on an invoice showing no VAT; recoded to reverse charge after adviser confirmation. I2: a client lunch with £38 VAT was coded recoverable; adviser confirmed it was not and it was recoded.

**Submission.** Adviser reviewed on 1 December; CEO approved on 2 December; submitted on 2 December with HMRC receipt reference recorded in the tax file; direct debit collection confirmed in the 13-week forecast for week 2. **Honest gap:** the accounting system's VAT report and the billing system use different rounding per line; differences are below £5 a quarter but the method has not been documented with the adviser (N-VAT-01, external accountant, due 15 January 2027, OPEN).

## Common mistakes

- **Dates from memory.** Deadlines and payment dates depend on the business's own HMRC account and scheme; read them from there.
- **Reclaiming VAT without a valid invoice.** Input VAT needs proper evidence.
- **Missing the reverse charge.** Services bought from overseas suppliers often need it; check with the adviser.
- **Re-keying figures.** Manual transfers break digital links and introduce errors.
- **Correcting old errors in the current return without advice.** The correction method depends on size and rules; the adviser decides.
- **Agent filing.** Submission is always by an authorised human after review.
