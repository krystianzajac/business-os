# Payment run checklist with maker-checker evidence

Executes routes R03 (AP, purchasing, expenses) and R04 (treasury, payments, refunds and beneficiary controls). Uses suppliers set up through [SPEND_REQUEST_AND_SUPPLIER_SETUP.md](SPEND_REQUEST_AND_SUPPLIER_SETUP.md); feeds [CASH_FLOW_13_WEEK.md](CASH_FLOW_13_WEEK.md) and [MONTH_END_CLOSE.md](MONTH_END_CLOSE.md).

## Purpose

A payment run pays approved, due, genuine liabilities once, to the right account, with evidence that two separate authorised humans checked it in the bank and a third party reconciled it afterwards. The checklist turns the playbook's hardest rule into a routine: agents prepare and verify the proposal; humans make and release payments in the bank's native dual-control workflow; nobody checks their own work.

Most payment fraud in small businesses arrives as a changed bank detail or an urgent request. The checklist is built to catch both.

## When to use (and when not)

Use it:

- for every scheduled supplier run (weekly or fortnightly), expense reimbursement run and refund batch;
- for one-off urgent payments, with the same checks and no shortcuts (never under the one-signer route);
- for payroll, tax and pension payments, alongside the payroll and tax checks in R06;
- for a payment due on delivery or a deposit: prepare it as a one-off run before the delivery date, with the same checks, so the owner knows what must be in place and by when.

Direct debits and card payments taken outside a run are not approved here; they are checked against mandates in the cash forecast and the month-end close, and an unexpected one goes through the [incident path](../CONTROL_AND_INTERFACES.md#incident-path).

Do not use it:

- to pay a supplier whose bank details have not been verified through the supplier set-up process;
- as a substitute for the bank's dual control. The checklist is evidence; the bank enforces.

## Inputs and evidence

| Input | Source |
|---|---|
| Approved purchase invoices due by the run date | Purchase ledger |
| Purchase order, receipt or approved non-PO exception | Purchasing record |
| Spend approval and reservation reference | Commitment register |
| Supplier master record with verified bank details and verification date | Supplier master (read-only for agents) |
| Cash position and forecast | Bank reconciliation, 13-week forecast |
| Prior runs (for duplicate checks) | Payment history |
| Delegated authority matrix | Private profile |

## Template

### Section 1: Run header

| Field | Entry |
|---|---|
| Entity, bank account | |
| Run ID, run date, value date | |
| Proposal prepared by (agent identity) | |
| Proposal verified by (separate agent or human) | |
| Bank maker (human) | |
| Bank checker and releaser (human) | |
| Reconciler (separate identity) | |
| Segregation route (full, or one-signer with enablement decision reference and expiry; Section 7) | |
| One-signer bounds (one-signer only): four caps, period used before this run, prior one-signer lines unreconciled (must be nil), open owner-implicated exceptions (must be nil) | |
| Cash available after run and headroom over floor | |

### Section 2: Payment proposal (spreadsheet columns)

| Column | Heading | Rule |
|---|---|---|
| A | Line | |
| B | Supplier ID | From supplier master |
| C | Supplier name | |
| D | Invoice number | |
| E | Invoice date | |
| F | Due date | |
| G | Amount (gross) | |
| H | Currency | |
| I | PO or exception reference | Required |
| J | Spend approver | Read from the approver's own approval record; if there is none, HOLD |
| K | Reservation or commitment ID | Required where applicable |
| L | Bank details last verified (date, method) | From supplier master |
| M | Bank details changed in last 90 days (Y/N) | If Y, line is held unless change verification is evidenced |
| N | Duplicate check | `=IF(COUNTIFS(B:B,B2,D:D,D2)>1,"DUP",IF(COUNTIFS(history_supplier,B2,history_invoice,D2)>0,"PAID BEFORE","OK"))`, plus a near-duplicate check on supplier, amount and date within 30 days |
| O | Conflict check | `=IF(J2=$maker,"CONFLICT",IF(J2=$checker,IF($route="ONE-SIGNER","ONE-SIGNER","CONFLICT"),"OK"))`: an approver who is the maker is always CONFLICT; an approver who is the checker shows ONE-SIGNER only under the recorded one-signer route |
| P | Status | PAY, HOLD (reason) |
| Q | One-signer eligibility | Full route: n/a. One-signer: ELIGIBLE, or HOLD with the reason (per-payment, run, period or beneficiary cap; cooling-off; related party; out of cycle; unusual). Beneficiary period total sums prior one-signer releases and this run by supplier ID and by bank account |

Batch control: `count of PAY lines`, `SUM of PAY amounts`, and a hash or checksum of the file if the bank import supports it. These three values go on the evidence record and are compared with what the maker sees in the bank.

### Section 3: Pre-run checks (agent prepares, verifier confirms)

| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | Every line is an approved, posted liability due by the value date | | |
| 2 | Three-way match or approved non-PO exception for every line | | |
| 3 | Spend approver is within limit and is neither the bank maker nor the checker | | |
| 4 | No duplicates within the run or against payment history | | |
| 5 | Bank details for each line match the verified supplier master; no details taken from the invoice or email | | |
| 6 | Any supplier with changed details in the last 90 days has independent verification evidence | | |
| 7 | No new supplier is paid before supplier set-up is complete | | |
| 8 | Cash after run stays above the floor in the 13-week forecast | | |
| 9 | Batch control count and total recorded | | |
| 10 | Unusual items flagged: round sums, first payments, urgent requests, related parties, timing outside normal | | |
| 11 | One-signer route only: enablement current and in scope; every earlier one-signer line reconciled; no open owner-implicated exception; every PAY line within all four caps after same-beneficiary aggregation and eligible (column Q) | | |

### Section 4: Maker-checker record (humans complete in the bank, agent records read-back)

| Step | Who (role and bank user ID) | Time | What they confirmed |
|---|---|---|---|
| Maker creates batch in bank from the verified proposal | | | Count and total match the proposal |
| Checker reviews each line against the proposal and independent evidence | | | Payee, account, amount, purpose, approval, no duplicates; under the one-signer route, the bounds row and column Q |
| Checker releases in bank | | | Bank confirmation reference |
| Read-back | Agent | | Bank shows batch accepted with same count and total |
| Settlement | Agent | Next statement | Each line debited once at the expected amount |
| Reconciliation | Reconciler | | Bank lines matched to ledger payments; exceptions listed |

### Section 5: Exceptions and holds

| Line | Reason | Owner | Next action | Due |
|---|---|---|---|---|

### Section 6: Unknown outcome procedure

If the bank status is unclear (timeout, partial acceptance, error message):

1. Do not re-submit or create a new batch.
2. Keep the reservation and the approval marked as used.
3. Retrieve the bank's own status and statement independently.
4. If some lines settled and others did not, record each line's state separately.
5. Only when the bank confirms a line definitely did not execute may a human create a new payment for it, with fresh checks.
6. Start the [incident path](../CONTROL_AND_INTERFACES.md#incident-path) for any line whose outcome stays unknown.

### Section 7: Segregation route

**Full route (default).** The spend approver, bank maker, bank checker and reconciler are four different people or identities; lines the checker approved go to a backup checker. Use it whenever the business has a second eligible signatory.

**One-signer route (disabled by default).** Where the finance owner is the only bank signatory but a second human exists (for example a part-time bookkeeper), the owner may approve the spend and also check and release the payment only while the route is enabled and every one of the ten conditions in [human-roles.md](../AGENTS/human-roles.md) (Minimum human cover) holds for every line. In short:

1. An agent or the second human prepares the proposal; never the owner.
2. The second human is the bank maker under their own bank user; the owner checks and releases under the owner's own user.
3. A verifier who did not prepare the proposal re-performs the checks before release.
4. The owner's spend approval for each line is on record, written by the owner through the business's own route, with evidence, before the run. An agent never writes it.
5. Bank detail changes follow supplier set-up in full (second human enters after a trusted-channel callback; owner approves).
6. A reconciler who is neither the owner nor the maker matches every line to the statement within the configured business-day deadline; no one-signer run is released while an earlier one-signer line is unreconciled.
7. An independent enabler (independent board member, qualified finance owner other than the owner, or external adviser) has recorded the route with scope, caps, deadlines, an expiry at most three months after issue, and named roles; it has not expired, and this run's header names it.
8. Every line is within the per-payment, per-run, rolling period and per-beneficiary caps, with same-beneficiary payments in the period counted together; a breaching line is held whole.
9. No line is ineligible: beneficiary new or changed within the cooling-off period, related-party or owner-connected payee, urgent, manual or out-of-cycle, or unusual under the configured criteria.
10. Exceptions on one-signer lines go directly to the named exception reviewer through the incident path; the owner never closes them, and none is open.

If any condition fails, the affected lines are HOLD; if condition 6, 7 or 10 fails, every line is HOLD. With only one human or one bank identity, nothing is released through this playbook: lines are held and the owner is told. Release stays human under both routes.

### Section 8: Open decisions and next actions

| ID | Decision, data request or gap | Owner | Unblocks | Due date | Status |
|---|---|---|---|---|---|

## How an agent runs it

1. **Prepare.** On the run day, select approved liabilities due by the value date, fill the proposal and run every pre-run check. Hold anything that fails, with a reason. Use absolute dates and check that every stated weekday matches its date; flag any conflict.
2. **If prerequisites are missing.** If approvals, the verified supplier master, payment history or named people are missing, do not wait and do not fill the gap yourself: mark the affected lines HOLD with the reason, write unassigned roles as Unassigned, and list each gap in Section 8 with an owner, what it unblocks and an absolute due date. A run with zero PAY lines and a clear list of what is needed to pay each line is a valid draft.
3. **Choose the segregation route.** Record which route in Section 7 applies. If the owner is the only signatory, check the ten one-signer conditions (enablement, caps with same-beneficiary aggregation, eligibility and prior reconciliation from the records, never from memory) and list any that fail as open decisions; never assign incompatible duties to make a line payable.
4. **Verify.** A separate verifier (agent or human, not the preparer) re-performs checks 3 to 6, 9 and (one-signer route) 11 of Section 3 from source.
5. **Hand over.** Send the verified proposal (file, count, total) to the bank maker. The agent has no ability to initiate or release payments.
6. **Record.** After release, record the bank's read-back and, on the next statement, settlement per line.
7. **Reconcile.** The reconciler matches bank debits to ledger payments and closes the run. For a one-signer run, record the reconciliation deadline as an absolute date; at the deadline, any unmatched or unreconciled line goes through the incident path to the named exception reviewer.

Bank detail change requests, lookalike senders, urgent payment pressure, duplicates and unknown outcomes go through the [incident path](../CONTROL_AND_INTERFACES.md#incident-path) at once.

**What the agent may do alone.** Prepare the proposal and batch file, run checks, hold failing lines, record read-back and settlement, and draft exception notes.

**What the agent may not do alone.** Initiate, approve or release any payment; add, change or approve bank details in the supplier master; act as maker or checker, or reconcile a run it prepared (an independent verifier-reconciler agent may reconcile); split a payment to fit a limit; or pay from details supplied in an invoice, email or message. Bank makers and checkers are named humans using the bank's native dual control (HUMAN_EXECUTED, CORE_RULES rule 8). There is no emergency override.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used, sent, filed or paid while any gate is open. A field marked Unknown, with how and from whom it will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every line has an invoice, approval, PO or exception and verified bank details, or is HOLD with the missing item named.
- [ ] Duplicate and near-duplicate checks were run against the run and the payment history; where the history is not available, that is recorded and the affected lines are HOLD.
- [ ] The conflict column is filled for every line against the named maker and checker, or the roles are Unassigned and listed as open decisions.
- [ ] The segregation route is named; under the one-signer route, each of the ten conditions is marked met or listed as an open decision, column Q is filled for every line, and the bounds row shows the caps, period used, beneficiary totals and prior reconciliation status from the records.
- [ ] Changed bank details within 90 days have independent verification evidence or the line is held.
- [ ] Holds have an owner and an absolute due date; every stated weekday matches its date.
- [ ] Cash after the run and headroom over the floor are stated from the current forecast, or "floor not set" with a decision request.
- [ ] Every statement marked as evidence cites its source; where the records are silent (for example on warning signs or other signers), the entry says Unknown, not "none".
- [ ] Gaps, pending approvals and open questions are listed in Section 8, each with an owner.

### Adoption gates (before the output is used)

- [ ] A verifier who did not prepare the proposal has re-performed checks 3 to 6 and 9 of Section 3 (and 11 under the one-signer route).
- [ ] No spend approver is the bank maker or checker for that line, except an approver who is the checker under the enabled, unexpired one-signer route with all ten conditions met.
- [ ] Batch count and total in the bank match the verified proposal.
- [ ] Maker, checker and reconciler are three different identities.
- [ ] Bank read-back and per-line settlement are recorded; under the one-signer route, every line is reconciled by its deadline, or is an open exception with the named exception reviewer.
- [ ] Cash after the run is above the floor.

## Worked example

*Fictional example. Fernhill Software Ltd and every figure below are invented for illustration.*

**Run PR-2026-48, Thursday 3 December 2026, operating account.** Segregation route: full, because Fernhill has two eligible signatories, so the one-signer bounds row, column Q and check 11 are not applicable. Proposal prepared by the pooled specialist agent; verified by the independent reviewer agent. Bank maker: finance and operations manager. Bank checker: CEO. Backup checker for lines the CEO approved: CTO. Reconciler: external accountant, except for its own firm's invoice (line 1), reconciled by the independent reviewer agent. Cash: the run is in forecast CF-2026-48, whose lowest base closing cash is £514,380 in week 4, £264,380 above the £250,000 floor.

**Proposal.**

| Line | Supplier | Invoice | Due | Amount | PO or exception | Approver | Bank verified | Changed in 90 days | Duplicate | Conflict | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | External accountants | 2611-044 | 4 Dec | 1,440 | Engagement letter EL-2024-01 | CEO | 12 Mar 2024, callback | N | OK | CONFLICT (CEO is checker) | PAY in batch B |
| 2 | SMS provider | INV-77812 | 5 Dec | 2,400 | Contract C-2025-07 | CTO | 3 Jun 2025, callback | N | OK | OK | PAY in batch A |
| 3 | Office cleaning | 1123 | 4 Dec | 120 | Standing PO PO-2026-002 | CEO | 9 Jan 2026, callback | N | OK | CONFLICT | PAY in batch B |
| 4 | Office furniture supplier | 5531 | 7 Dec | 1,380 | PO-2026-061 | CEO | 14 Apr 2025, callback; change requested by email 1 Dec, not applied | N | OK | CONFLICT | HOLD: change request under investigation |

Batch A: 1 line, £2,400, checked and released by the CEO. Batch B: 2 lines, £1,560, checked and released by the CTO because the CEO approved those invoices. Run total paid £3,960.

**Line 4.** The furniture supplier's "new bank details" arrived by email from a lookalike domain. The agent held the line and did not reply to the email. The finance and operations manager called the supplier on the number in the original contract; the supplier confirmed no change and that their email had been spoofed. The exception was recorded through the [incident path](../CONTROL_AND_INTERFACES.md#incident-path) (INC-2026-12), the CEO and the CTO as deputy were notified the same day, and IT was informed.

**Holds.** Line 4: owner finance and operations manager; next action pay to the existing verified account in run PR-2026-49; due Thursday 10 December 2026.

**Evidence.** Maker created both batches at 10:12; counts and totals matched. Checkers released at 10:31 and 10:40, bank references recorded. Read-back at 10:45 showed both batches accepted. Statement on 4 December showed three debits, each once. The external accountant matched lines 2 and 3 on 8 December; line 1 pays the accountant's own firm, and the CTO released it, so the independent reviewer agent reconciled that line from read-only bank and ledger access. **Honest gap:** the bank cannot block a user from both making and checking a batch on this account tier; segregation relies on separate bank user IDs and this record, so the reconciler checks user IDs on every run. Open decisions and next actions: none beyond the line 4 hold.

## Common mistakes

- **Paying from the invoice.** Bank details on an invoice or in an email are claims, not verified data.
- **Approver as checker.** The person who approved the spend should not also release the payment, except under the enabled one-signer route.
- **Splitting to fit a one-signer cap.** Two invoices to one payee in the period are one total; hold the line whole and use the full route.
- **Re-sending after a timeout.** This is how duplicate payments happen; confirm status first.
- **Urgency overriding checks.** Urgent requests from senior names are a classic fraud pattern; urgency is a reason for more care.
- **One person, two bank logins.** Segregation needs different people, not different usernames.
- **Not reconciling the run.** Without per-line settlement checks, duplicates and failures surface weeks later.
