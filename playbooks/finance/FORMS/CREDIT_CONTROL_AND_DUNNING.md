# Credit control procedure with dunning letter set

Executes route R02 (invoicing and collections). Coordinates with CX on disputes and with Legal on any formal demand. Refunds and credit balances go to R04 via [PAYMENT_RUN_CHECKLIST.md](PAYMENT_RUN_CHECKLIST.md).

## Purpose

Credit control turns invoices into cash without damaging customer relationships or breaking contact rules. The procedure sets who is chased, when, by whom, in what words, and when chasing stops because a dispute, complaint or vulnerability makes it inappropriate. The dunning letter set gives pre-approved wording so that routine reminders can run consistently under bounded authority, and anything firmer is a human decision.

The goal is overdue undisputed debt falling, with no complaints about chasing and no unapproved discounts or threats.

## When to use (and when not)

Use it:

- for every customer on invoice terms, from invoice issue to payment or write-off decision;
- for failed card or direct debit payments on self-serve subscriptions (section 5);
- weekly, to refresh the aged debt report and action list.

Do not use it:

- for a customer with an open complaint or dispute, except as follows. An open complaint or billing dispute holds discretionary reminders and marketing. The business's own written rule may name complaints that do not hold a reminder, never a billing dispute; marketing is always held. A new offer or quote waits for the relationship owner's yes. A notice that safety, the contract or the law requires is not held and goes under its qualified owner's authority. Finance sees only that a complaint is open and since when; whether the written rule covers it is answered by Customer experience with yes or no;
- for any customer where the relationship owner has asked for a hold. A hold names a reason, who asked, a last day and a next check. On the last day the business's written rule says what happens; without a rule the finance owner's deputy is asked. No hold is open ended;
- for consumer debts or regulated credit without a separate legal review; this procedure is written for business customers.

## Inputs and evidence

| Input | Source |
|---|---|
| Aged debtors with invoice detail | Accounting system |
| Contract terms, payment terms, billing contact | Contract record, CRM |
| Open complaints, disputes and case holds | CX case system: one line, open or not and since when, never the content |
| Relationship owner and contact suppression | CRM, contact policy |
| Payment provider failed payment report | Provider |
| Previous reminders sent | Collections log |

## Template

### 1. Customer credit policy (fill once, approve, review yearly)

| Item | Policy |
|---|---|
| Who gets invoice terms | |
| Standard terms | |
| Credit check before terms | |
| Invoice delivery method and contact | |
| Reminder cadence (section 3) | |
| Who may agree a payment plan | |
| Who may decide service suspension, and under which contract clause | |
| Late payment interest or compensation policy | |
| Who may issue a formal demand or letter before action | |
| Write-off and provision approval | |

UK business-to-business late payment legislation may allow statutory interest and fixed compensation on overdue commercial debts. Whether to claim it is a commercial and legal decision for the finance owner with Legal; this procedure never claims it automatically. Check current GOV.UK guidance on late commercial payments and take advice before relying on it.

### 2. Weekly aged debt report

| Account ID | Invoice | Issue date | Due date | Amount | Days overdue | Disputed (Y/N, case ref) | Relationship owner | Last contact and stage | Next action | Due | Hold reason |
|---|---|---|---|---|---|---|---|---|---|---|---|

Spreadsheet formulas: `Days overdue = MAX(0, TODAY() - due_date)`; ageing bucket `=IF(days=0,"Not due",IF(days<=30,"1-30",IF(days<=60,"31-60",IF(days<=90,"61-90","90+"))))` (use "1 to 30" style labels in reports). Summary by bucket with `SUMIFS(amount, bucket, X, disputed, "N")`, and disputed shown separately.

Measures: overdue undisputed / total due; DSO for invoiced accounts `= (average trade debtors / invoiced sales in period) x days in period`; complaints about chasing (target zero).

### 3. Cadence and authority

| Stage | When | Channel | Letter | Who sends | Authority |
|---|---|---|---|---|---|
| S0 Pre-due courtesy | 5 days before due | Email | D0 | Agent | Standing, once R02 is promoted for this template |
| S1 Friendly reminder | 3 days overdue | Email | D1 | Agent | Standing, once promoted |
| S2 Second reminder with statement | 14 days overdue | Email | D2 | Agent | Standing, once promoted |
| S3 Account owner call | 21 days overdue | Phone | Call note | Relationship owner (human) | Human |
| S4 Final reminder | 30 days overdue | Email | D3 | Agent drafts; finance and operations manager sends | Exact approval per account |
| S5 Escalation | 45 days overdue | Letter | D4 | Human, after Legal approval of the text and finance owner decision | Exact human decision |

Before every send, check: no open complaint or dispute of this customer (see "Do not use it"), no relationship-owner hold, contact is the approved billing contact, the reminder is not a duplicate, the amount and invoice are correct and unpaid as of today's bank reconciliation, and the customer is within the cadence limit (no more than one finance reminder per week). While several departments have something due to this customer, follow step 7 of the recipe `one-job-several-departments` (`RECIPES/one-job-several-departments/RECIPE.md`): the relationship owner's one message goes first and a reminder that is not an essential notice waits for it. When departments disagree about the customer, the relationship owner decides (step 6).

### 4. Dunning letter set

Placeholders in square brackets. Never change bank details in a reminder; reminders refer to the bank details already on the invoice.

**D0 Pre-due courtesy.**
Subject: Invoice [number] due on [date]
Hello [first name], a quick note that invoice [number] for [amount including VAT] is due on [date]. You can view it here: [invoice link]. If it is already on its way, thank you, and please ignore this. If anything on it looks wrong, reply to this email and we will sort it out. [Sender name], Accounts, [Company].

**D1 Friendly reminder.**
Subject: Invoice [number] is now overdue
Hello [first name], our records show invoice [number] for [amount] was due on [date] and we have not yet received payment. If you have paid in the last few days, thank you; it may still be on its way. If not, could you let us know when to expect it? If there is a problem with the invoice, reply and we will put the reminder on hold while we look into it.

**D2 Second reminder with statement.**
Subject: Statement of account and overdue invoice [number]
Hello [first name], attached is your statement. Invoice [number] for [amount] is now [days] days overdue. Please arrange payment or tell us when it will be made. If you would like to discuss timing, reply to this email or call [phone]; we are happy to talk it through.

**D3 Final reminder (approval required).**
Subject: Final reminder: invoice [number], [amount]
Hello [first name], we have written about invoice [number] on [dates] and have not received payment or a reply. Please pay [amount] by [date, at least 7 days ahead] or contact [named person] on [phone] to agree a plan. [Only if approved for this account and supported by the contract: Under clause [x] of our terms, we may need to pause your account if payment is not received.] We would much rather resolve this with you directly.

**D4 Escalation letter (Legal-approved text only).**
Not drafted here. The wording of any formal demand, letter before action or notice under the contract is owned by Legal. The agent may assemble the account history, invoices, contract clause and contact log for Legal and the finance owner.

### 5. Failed card and direct debit payments (self-serve)

| Step | When | Action | Owner |
|---|---|---|---|
| 1 | Payment fails | Provider automatic retry schedule as configured | Provider settings, owned by finance owner |
| 2 | First failure | Service email asking the customer to update card details (CX-owned template) | CX |
| 3 | After final retry | Account status per published terms; any suspension rule is a CX and finance owner decision | CX |
| 4 | Month end | Unpaid self-serve balances reviewed; write-off or provision proposed | Controller agent prepares; finance owner decides |

### 6. Payment plans, credit notes and write-offs

| Item | Agent may | Human decides |
|---|---|---|
| Payment plan | Draft options within policy | Finance and operations manager or finance owner agrees |
| Credit note | Draft with reason and evidence | Controller approves; distinct accounting action |
| Refund of overpayment | Identify and prepare | R04 human payment process |
| Bad debt provision or write-off | Propose with ageing and evidence | Finance owner, with qualified adviser on tax treatment |

### 7. Open decisions and next actions

| ID | Decision, data request or gap | Owner | Unblocks | Due date | Status |
|---|---|---|---|---|---|

## How an agent runs it

1. **Refresh weekly.** After bank reconciliation, update the aged debt report and allocate receipts. Never chase an invoice that has been paid but not yet allocated. Compute days overdue from absolute due dates and check any stated weekday against the calendar.
2. **If prerequisites are missing.** If the aged debtors, CX case status, relationship owner or contact policy is missing, do not wait and do not send: build the report, mark the missing screen fields Unknown with who will supply them, hold every reminder whose screen is incomplete, and list each gap in section 7 with the source, its last good check, the next try, who repairs it and what it unblocks.
3. **Screen each account.** Check dispute, complaint, relationship hold, contact suppression and last contact. Record the screening result.
4. **Send or hold.** Send D0 to D2 only where R02 has been promoted to standing authority for those templates and the screen is clean; otherwise queue them for one human approval batch.
5. **Escalate.** Prepare D3 for exact approval and the S3 call list for relationship owners; assemble S5 packs for Legal.
6. **Log everything.** Record sends, replies, promises to pay and holds in the collections log, linked to the invoice. A request to change payment details, or a reply from a lookalike domain, goes through the [incident path](../CONTROL_AND_INTERFACES.md#incident-path).

**What the agent may do alone.** Build the aged debt report, allocate receipts, screen accounts, and send D0 to D2 under standing authority once that route is promoted; until then, draft only.

**What the agent may not do alone.** Send D3 or D4, threaten suspension or legal action, claim statutory interest, offer discounts or settlements, change payment instructions, refer debt to a collection agency, suspend a service, issue a credit note or write off debt. Those need the named human decision, and Legal for any formal demand.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used, sent, filed or paid while any gate is open. A field marked Unknown, with how and from whom it will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Aged debt report reconciles to the trade debtors control account, or the difference is listed.
- [ ] Disputed debt is separated and every disputed item has a CX case reference.
- [ ] Every account proposed for a send has a recorded screen for dispute, complaint, hold, suppression and duplicates; an incomplete screen means hold.
- [ ] Only approved templates are used, unchanged except for placeholders.
- [ ] No reminder changes or adds bank details.
- [ ] Cadence limit respected (no more than one finance reminder per account per week).
- [ ] Days overdue are computed from absolute due dates consistent with the stated terms; every stated weekday matches its date.
- [ ] Promises to pay have follow-up dates.
- [ ] Records hold only the minimum personal data; no health or other sensitive details about customers' staff.
- [ ] Provision and write-off proposals have evidence and a named approver.
- [ ] Gaps and open questions are listed in section 7, each with an owner.

### Adoption gates (before the output is used)

- [ ] D3 sends have an exact approval reference; D4 has Legal and finance owner approval.
- [ ] D0 to D2 are sent by the agent only where R02 is promoted for them; otherwise a human approved the batch.
- [ ] Provisions and write-offs are decided by the finance owner.

## Worked example

*Fictional example. Fernhill Software Ltd and every figure below are invented for illustration.*

**Policy.** Firms over 10 staff that buy through inside sales may pay by invoice, monthly in advance on each account's billing anniversary, 30-day terms, after a credit check; 85 accounts are on terms. Everyone else pays by card or direct debit. Payment plans: finance and operations manager up to three months. Suspension: CX lead and CEO, only under the terms of service clause on non-payment. Formal demands: Legal text, CEO decision. Statutory late payment interest: not claimed as policy (CEO decision, reviewed yearly).

**Aged debt at 30 November 2026 (£, including VAT).**

| Bucket | Undisputed | Disputed | Total |
|---|---|---|---|
| Not due | 29,900 | 0 | 29,900 |
| 1 to 30 days | 8,600 | 0 | 8,600 |
| 31 to 60 days | 2,200 | 0 | 2,200 |
| 61 to 90 days | 700 | 0 | 700 |
| Over 90 days | 0 | 400 | 400 |
| Total | 41,400 | 400 | 41,800 |

The total agrees to trade debtors control account 1100 (£41,800, November close). Overdue undisputed £11,500, 27.8% of total undisputed debt. DSO for invoiced accounts over the quarter: 33 days.

**Actions this week.**

| Account | Amount | Days overdue | Screen | Action |
|---|---|---|---|---|
| FH-A-0412 | 1,416 | 3 | Clean | D1 sent (standing authority, R02 promoted for D0 to D2 in October, AUTH-R02-003) |
| FH-A-0388 | 2,200 | 34 | Clean; promise to pay on 20 Nov broken | D3 drafted; approved and sent by the finance and operations manager (APR-2026-118); pay-by date 9 December, follow-up 10 December |
| FH-A-0451 | 700 | 64 | Relationship owner hold: the customer asked inside sales for a call in December | Held; hold reviewed 14 December |
| FH-A-0297 | 400 | 98 | Disputed: says three users were removed in August (CX case C-2291) | No chasing; CX investigating; credit note to be drafted for the CEO's approval if CX upholds (Fernhill has no controller) |

**Result tracked.** Six weeks after the D0 to D2 promotion, overdue undisputed over 30 days fell from £3,400 (end of September) to £2,900 (end of November) with no chasing complaints. **Honest gap:** promise-to-pay data was in email threads until November; reliability of promises is not yet measurable (N-CC-01, measure from the collections log: pooled specialist agent, due 26 February 2027, OPEN).

## Common mistakes

- **Chasing disputed debt.** It damages the relationship and often breaches complaint handling rules; hold and fix the dispute.
- **Chasing paid invoices.** Allocate receipts before sending anything.
- **Escalating by template.** Firm wording and consequences need a human decision for that account.
- **Changing payment details in a reminder.** This is how invoice fraud spreads; never do it.
- **Measuring only DSO.** Also track complaints and disputed debt, or chasing gets aggressive.
- **Automatic statutory interest.** Claiming it can be lawful but is a relationship and legal decision.
