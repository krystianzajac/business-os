# Obligations and renewals register

Executes route L03 (obligations, notices, renewals and terminations). Populated from executed contracts under [SIGNATURE_AUTHORITY_MATRIX.md](SIGNATURE_AUTHORITY_MATRIX.md) and [CONTRACT_REVIEW_CHECKLIST.md](CONTRACT_REVIEW_CHECKLIST.md) (hidden auto-renewals), from regulatory items in [REGULATORY_HORIZON_LOG.md](REGULATORY_HORIZON_LOG.md) and from licence re-checks in [IP_AND_LICENCE_REGISTER.md](IP_AND_LICENCE_REGISTER.md).

**Legal status.** This register supports qualified legal advice and never replaces it. How a notice period is counted, what counts as valid service and which statutory deadlines apply depend on the contract wording, the jurisdiction and current law, which changes. Read the contract itself and current official sources (for example Companies House for company filings, the ICO for data protection fee matters, legislation.gov.uk for statute) and have the qualified owner confirm computed deadlines. Never record a statutory date or threshold as fact without that confirmation.

## Purpose

Missed renewals and notice windows are among the most common and avoidable legal losses for a small business. This register holds every dated duty in one place, computes the date by which someone must act, names the owner and backup, and records evidence that the obligation was actually discharged. Its outcome measure is the scorecard's "missed obligations": an obligation that passes without discharge or a recorded human decision is an incident, not a status.

Two principles shape it:

- **Signed is not performed** (XFI-03). An obligation closes on discharge evidence (proof of service, filing receipt, payment confirmation), not because a task was ticked.
- **Silence never approves.** Unacknowledged alerts escalate; a renewal that happens because nobody decided is recorded as a missed decision.

## When to use (and when not)

Use it:

- for every executed contract with a date: term end, renewal, notice window, price review, minimum volume, reporting or audit duty;
- for statutory and regulatory duties the qualified owner has confirmed apply: company filings, data protection fee, tax and payroll dates owned by Finance (by reference), licence renewals, trade mark renewals;
- for insurance renewals and notification conditions;
- for inbound notices and their computed response deadlines;
- for court, tribunal or insurer deadlines in an open matter.

Do not use it:

- as the contract store (it points to the executed copy; it does not replace it);
- for internal project deadlines with no legal effect (use the board);
- to compute a deadline the qualified owner has not confirmed where the computation is uncertain; record it as PROVISIONAL instead.

## Inputs and evidence

| Input | Source |
|---|---|
| Executed contract (not the draft) and its hash | Contracts register, document store |
| Notice clause wording, method and address for service | Executed contract |
| Statutory and regulatory duties and dates | Qualified owner, official sources (retrieval date recorded) |
| Insurance renewal dates and notification conditions | Policy wording held by the policy owner |
| Alert lead time and escalation hours | Private profile (thresholds.alert_lead_days, escalate_unacknowledged_hours) |
| Owner and backup per obligation | Business owner, legal owner |
| Discharge evidence | Proof of service, receipt, confirmation |

## Template

### Columns (one row per obligation)

| Col | Field | Notes |
|---|---|---|
| A | Obligation ID | OB-YYYY-NNN |
| B | Entity | One entity per row |
| C | Source type | Contract, law, regulator, licence, court, insurer |
| D | Source pointer | Contract ID and clause, or official source and retrieval date |
| E | Description | What must be done |
| F | Start date | From executed copy |
| G | End date or due date | From executed copy or confirmed source; timezone if relevant |
| H | Notice period (days) | From clause; blank if not a notice item |
| I | Notice method and address | As the contract requires |
| J | Latest notice date | Formula below |
| K | Lead time (days) | From profile, may be longer per row |
| L | Action date | Formula below |
| M | Date status | CONFIRMED (qualified owner) or PROVISIONAL |
| N | Owner, backup | Humans by title |
| O | Decision needed | Renew, renegotiate, terminate, file, pay, notify |
| P | Decision record | Ref, who, date |
| Q | Status | OPEN, ALERTED, ACKNOWLEDGED, DECIDED, DISCHARGED, MISSED |
| R | Discharge evidence | Proof of service, receipt |
| S | Next occurrence | For recurring duties |

### Formulas (spreadsheet, dates as date values)

| Cell | Formula | Meaning |
|---|---|---|
| G (fixed term from start) | `=EDATE(F2, term_months) - 1` | Last day of term |
| J | `=G2 - H2` | Latest notice date on a simple day count; qualified owner confirms how the clause counts days |
| J (business days, if the clause says so) | `=WORKDAY(G2, -H2, holidays)` | Uses a holiday list for the relevant part of the UK |
| L | `=J2 - K2` | Action date: alert the owner and backup |
| Alert flag | `=IF(AND(Q2<>"DISCHARGED", TODAY()>=L2), "ALERT", "")` | Feeds the sweep |
| Overdue flag | `=IF(AND(Q2<>"DISCHARGED", Q2<>"DECIDED", TODAY()>J2), "INCIDENT", "")` | A passed latest date is an incident |

Formulas are aids. Where wording is "at least N days", "not less than N days" or "clear days", or service is deemed on a later day than sending, the agent marks the row PROVISIONAL and asks the qualified owner, then uses the conservative (earlier) date until answered.

### Sweep output (one note to owners; silent when clean)

| Obligation | Action date | Latest date | Owner | Status | Hours since alert |
|---|---|---|---|---|---|

### Open decisions and next actions

| # | Decision, question or missing input | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. **If prerequisites are missing.** If any of these is missing (the executed copy of a contract, the notice clause wording or address for service, a statutory or regulatory date from the official source, the insurance policy schedule, the profile's lead time and escalation hours, a named owner and backup, or a qualified owner to confirm counts), do not wait silently: proceed with labelled assumptions in its place (a row built from a draft is marked PROVISIONAL and "from draft"; an unconfirmed date is Unknown or PROVISIONAL, using the earlier date), and list each missing prerequisite under "Open decisions and next actions" with the action, an owner and what it unblocks. If no independent reviewer is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or legal advice: a missing approval blocks use, not drafting.
2. **Populate.** From each executed contract, extract dated duties and notice clauses, quoting the clause. Hidden auto-renewals found after signature are registered immediately with the earliest available notice date (L03).
3. **Compute.** Apply the formulas, mark uncertain counts PROVISIONAL, use the earlier date while uncertain, and queue the question for the qualified owner.
4. **Sweep.** On each configured run (daily on business days only if a scheduler is qualified; otherwise when a human starts it), list rows at or past action date. Alert owner and backup; escalate unacknowledged alerts after the configured hours to the legal owner.
5. **Inbound notices.** Log receipt time, route the same day, compute a provisional response deadline and ask the qualified owner to confirm.
6. **Close.** Mark DISCHARGED only with evidence. If a latest date passes without discharge or decision, set MISSED, open an incident and tell the legal owner.
7. **Reconcile monthly.** Check rows against the document store and executed copies; flag differences.

**What the agent may do alone.** Legal administration and research only: extract and register obligations, compute provisional dates, run sweeps, send internal reminders and escalations, log inbound notices, reconcile against source documents and report.

**What the agent may not do.** Decide to renew, renegotiate or terminate (business owner); confirm how a notice period counts or that a statutory duty applies (qualified owner); issue, sign or serve any notice, filing or payment (authorised signatory through the native process); contact a counterparty; mark an obligation discharged without evidence; or let a deadline pass unrecorded.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every row points to the executed copy or a confirmed official source with retrieval date; a date not yet obtained is marked Unknown or PROVISIONAL with who will obtain it and from which source.
- [ ] Every notice row has its notice period and the method and address for service from the contract.
- [ ] Action date computed; PROVISIONAL rows have an open question to the qualified owner and use the earlier date; no row is marked CONFIRMED without a recorded confirmation by the qualified owner.
- [ ] Every row has a human owner and backup.
- [ ] Sweep coverage matches the actual trigger; "not automated" stated where no scheduler is qualified.
- [ ] DISCHARGED rows have evidence; DECIDED rows have a decision record.
- [ ] No passed latest date without an incident.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] The qualified owner has answered each open question on a PROVISIONAL count, or the sweep note states which deadlines the register cannot yet claim to cover.
- [ ] Monthly reconciliation against the document store and executed copies done and dated.

## Worked example

*Fictional example. Fernhill Software Ltd, its people, contracts and every figure and date below are invented for illustration.*

Fernhill keeps the register as a tab in its legal registers spreadsheet. Lead time is 30 days; unacknowledged alerts escalate to the founder and CEO after 48 hours. No scheduler is qualified, so the finance and operations manager starts the sweep every Monday; the register says "weekly, human-started" and claims no daily coverage.

**Row OB-2026-041: SMS provider (contract SR-2026-071).**

| Field | Entry |
|---|---|
| Source | Contract SR-2026-071, renewal clause |
| Start | 1 December 2026 |
| Term | 24 months; auto-renews for 12 months unless notice of at least 90 days before the end of the term |
| Notice period | 90 days ("at least"; counting method PROVISIONAL, see below) |
| End date | `=EDATE(1 Dec 2026, 24) - 1` = 30 November 2028 |
| Latest notice date (simple count) | 30 November 2028 minus 90 days = 1 September 2028 |
| Lead time | 30 days (profile default) |
| Action date | 1 September 2028 minus 30 days = 2 August 2028 |
| Method and address | Written notice by email to the provider's contracts address in the clause |
| Date status | PROVISIONAL (question LQ-2026-07) |
| Status | OPEN |
| Owner, backup | CTO; founder and CEO |
| Decision needed | Renew, renegotiate or terminate |
| Decision record | None yet (decision due before the action date) |

The specialist agent marked the row PROVISIONAL because "at least 90 days before the end of the term" could require 90 clear days, which would move the latest date to 31 August 2028, and the clause does not say when an email notice is deemed received. Question LQ-2026-07 went to the external solicitor. Until answered, the register uses 31 August 2028 as the latest date and 1 August 2028 as the action date. The CTO's decision will be informed by Finance's usage data; any notice will be signed and sent by the CEO, with proof of sending and the provider's acknowledgement attached as discharge evidence.

**Other rows (extract).**

| ID | Obligation | Due | Date status | Owner, backup | Note |
|---|---|---|---|---|---|
| OB-2026-012 | Company annual confirmation filing | Unknown: finance and operations manager to pull from the Companies House record | PROVISIONAL | Finance and operations manager; founder and CEO | Finance and operations manager prepares; CEO files |
| OB-2026-013 | Annual accounts filing | Unknown: finance and operations manager to pull from the Companies House record and confirm with the external accountant | PROVISIONAL | Finance and operations manager; founder and CEO | With external accountant |
| OB-2026-019 | Data protection fee renewal, if payable | Unknown: privacy owner to confirm from the ICO register whether a fee is payable and when | PROVISIONAL | Privacy owner; founder and CEO | |
| OB-2026-022 | Professional indemnity and cyber insurance renewal | Unknown: finance and operations manager to take from the policy schedule held by the broker | PROVISIONAL | Finance and operations manager; founder and CEO | Claims notification conditions recorded as separate rows |
| OB-2026-030 | Hosting provider annual commitment renewal | 31 March 2027, from executed order form HO-2026-004 | CONFIRMED (external solicitor, 12 October 2026, simple day count in the order form) | CTO; founder and CEO | |

**Incident.** In October 2026 the reconciliation found a design tool subscription that had renewed for a year on 1 October because nobody had registered its auto-renewal. It was recorded as MISSED with the cost, a lesson was logged, and "tool sign-ups" were added to the intake check so click-through renewals reach the register.

**Honest gap.** The statutory rows are PROVISIONAL because nobody has yet pulled the dates from the official register and the policy schedule; until the finance and operations manager does, the register cannot claim coverage of statutory deadlines, and the weekly note says so.

**Open decisions and next actions.**

| # | Decision, question or missing input | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | LQ-2026-07: how the 90-day notice counts and when email notice is deemed received | External solicitor | OB-2026-041 confirmed latest and action dates | OPEN |
| 2 | Pull filing dates for OB-2026-012 and OB-2026-013 from Companies House | Finance and operations manager | Statutory filing coverage | OPEN |
| 3 | Confirm whether a data protection fee is payable and its renewal date (OB-2026-019) | Privacy owner | Data protection fee coverage | OPEN |
| 4 | Take the insurance renewal date and notification conditions from the policy schedule (OB-2026-022) | Finance and operations manager | Insurance rows | OPEN |
| 5 | Renew, renegotiate or terminate the SMS provider contract (OB-2026-041) | CTO | Notice or renewal; due by the action date | OPEN |

## Common mistakes

- **Registering the end date, not the action date.** The notice must be given well before the end.
- **Trusting a simple day count.** "At least", "clear days" and deemed service change the date; ask and use the earlier date meanwhile.
- **Populating from the draft.** Dates change between draft and signature; use the executed copy.
- **Closing on a ticked task.** Discharge needs proof of service or a receipt.
- **Claiming daily coverage without a scheduler.** State the real trigger.
- **No backup owner.** Holidays and leavers are when deadlines are missed.
- **Treating a missed date as a status.** It is an incident with a lesson.
