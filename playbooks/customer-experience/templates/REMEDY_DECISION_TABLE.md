# Refund, credit and replacement decision table

Executes route R7 (warranty, return, refund, credit, replacement) and the remedy step of R6. The rule: post-sale remedies are granted under the business's remedy authority register within delegated limits; Finance confirms exposure; above limits the contracting owner decides. CX owns remedy intent while a case is open; GTM may propose concessions only through the single decision pack. Refunds and credit notes are executed by Finance through its own payment route; replacements and returns by Ops.

## Purpose

Customers asking for money back, a credit or a replacement deserve a fast, fair and consistent answer. The business needs that answer to be within someone's authority, costed before it is promised, and paid exactly once. This template gives three things: a remedy authority register that says who may grant what, up to which limit; a decision table that says which remedy fits which situation; and a single frozen remedy intent that Finance, Ops and Legal each approve only for their own part (XFI-05). It stops the common failures: promises nobody can keep, double refunds, remedies by whoever the customer happens to reach, and concessions agreed by two teams at once.

## When to use (and when not)

Use it:

- whenever a case could end in a refund, credit note, service credit, goodwill gesture, replacement, return or contractual relief;
- when GTM wants to offer a concession to a customer with an open case;
- when setting or reviewing remedy limits.

Do not use it:

- for invoice disputes with no open CX case and no customer dissatisfaction (Finance's credit control route);
- for legal claims, statutory rights questions or regulator complaints; the qualified owner decides, the table can supply facts;
- for discount or pricing decisions in a sale; that is GTM pricing policy.

## Inputs and evidence

| Input | Source |
|---|---|
| Terms, policy version accepted by the customer, plan and price | Contract, billing |
| Transaction, invoice and payment history | Finance |
| Verified facts of the case (what failed, when, for how long) | Case, incident record |
| Previous remedies on the account (last 12 months) | Remedy log |
| Open reservations, holds, Quality status (physical goods) | Finance, Ops, Quality |
| Remedy authority register | This template, section 1, approved by the contracting owner |
| Aggregate remedy budget and amount used | Finance |

## Template

### 1. Remedy authority register (approved by the contracting owner)

| Remedy type | Per-case limit | Per-account limit (12 months) | Holder (human role) | Deputy | Finance confirms exposure before promise | Above limit |
|---|---|---|---|---|---|---|
| Correction of a verified billing error | | | | | Yes | Contracting owner |
| Goodwill credit | | | | | Yes | Contracting owner |
| Service credit under contract | | | | | Yes | Contracting owner, with Legal on terms |
| Refund outside terms | | | | | Yes | Contracting owner |
| Replacement (physical goods) | | | | | Yes, with Ops stock and Quality hold check | Contracting owner |
| Contractual relief (term change, waiver) | Not delegated | | Contracting owner | | Yes | Contracting owner with Legal |
| Aggregate monthly remedy budget | | | Finance reserves against it | | | Contracting owner |

Rules: agents are never holders; a holder may not approve a remedy on their own case or their own error; the register records version, approval reference, effective date and review date; a remedy above any limit, or that would exceed the account or aggregate limit, goes to the contracting owner with the full pack.

### 2. Decision table

| Situation (verified) | Default remedy | Eligibility checks | Not eligible if | Authority |
|---|---|---|---|---|
| Charged for users removed on a verified request | Credit or refund of the overcharge | Request date and requester authority; billing history | Request not from an authorised contact | Billing error row |
| Duplicate payment | Refund of duplicate | Both payments settled | Already refunded or credited | Billing error row |
| Service unavailable beyond the published or contracted level | Service credit per contract, or goodwill where none | Incident record, affected period, account affected | Not affected; already credited for the same incident | Service credit or goodwill row |
| Our error caused inconvenience, no financial loss | Apology; small goodwill credit where proportionate | Complaint upheld | | Goodwill row |
| Cancellation outside terms with refund request | Usually no refund; exceptions for hardship or our error | Terms version; usage after renewal; reason | | Refund outside terms row |
| Faulty physical item within warranty | Repair, replacement or refund per terms and law | Serial, purchase date, Quality hold status, stock | Item under Quality hold: no replacement or return until hold source is current and lifted | Replacement row |
| Customer claims a statutory right or legal loss | No CX decision | | | Qualified owner |

### 3. Frozen remedy intent (one per case)

| Field | Content |
|---|---|
| Intent ID, case, complaint, account | |
| Verified facts and evidence references | |
| Remedy type, amount (with VAT treatment), currency | |
| How it will reach the customer (credit note, refund to original method, replacement) | |
| Worst-case exposure including overlap (replacement plus refund, fees) | |
| Register row and holder | |
| Approvals: holder (remedy decision); Finance (exposure, reservation, execution); Ops (stock, dispatch); Legal (terms, rights), each for its own decision only, each against this intent digest | |
| Customer wording, sent only after approvals | |
| Settlement or delivery confirmation and reference | |
| Status: proposed, approved, reserved, executed, confirmed, unknown, cancelled | |
| Open decisions and next actions: each missing prerequisite, pending approval and open question, with owner, what it unblocks and status (OPEN, PENDING approval, DONE) | |

Any material change to amount, recipient or type makes a new intent and invalidates prior approvals.

## How an agent runs it

1. **Verify.** Collect terms version, invoices, payments, case facts and previous remedies. Check identity and authority of the requester.
2. **If prerequisites are missing.** If any of these is missing (an approved remedy authority register, the terms version the customer accepted, invoice and payment history, verified case facts, previous remedies, the aggregate budget figure from Finance), do not wait silently: draft the intent with labelled assumptions in their place, and list each missing prerequisite under "Open decisions and next actions" with the action, an owner and what it unblocks. Without an approved register, every remedy goes to the contracting owner. If no independent reviewer is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval: a missing approval blocks use, not drafting, and no remedy or amount is mentioned to the customer.
3. **Find the row.** Use section 2. If no row fits, or the customer raises a legal right, route to the qualified owner.
4. **Size the exposure.** Ask Finance for the confirmed amount and VAT treatment, and include overlaps and fees.
5. **Freeze the intent.** Fill section 3 and compute its digest.
6. **Route for approval.** Send to the register holder; Finance confirms and reserves exposure; Ops and Legal only where their decisions are needed. Check aggregate and account limits.
7. **Tell the customer.** Only after approvals and Finance reservation, draft wording that states actual status ("we have issued", not "you will receive", until Finance confirms).
8. **Confirm.** Record Finance's settlement confirmation or Ops delivery proof. If outcome is unknown, keep exposure reserved and investigate; never re-issue.

**What the agent may do alone.** Gather evidence, select the row, draft and freeze the intent, request approvals, track status, draft customer wording.

**What the agent may not do alone.** Grant, promise or hint at any remedy; tell a customer an amount before Finance confirms it; issue a credit note or refund (Finance only); trigger a replacement or return (Ops only); split a remedy to stay under a limit; approve a remedy for a case it handled as the only reviewer; accept a GTM concession outside the single decision pack; re-send a remedy whose first execution is unknown. The holder decides within the register; Finance confirms exposure and executes; the contracting owner decides above limits; Legal decides rights and terms.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Register has version, effective date, holders, deputies and review date, and an approval reference or "PENDING approval".
- [ ] Remedy fits a decision table row, or was routed to the qualified owner.
- [ ] Account and aggregate limits checked against the latest Finance figure (or marked Unknown with the request to Finance); no splitting.
- [ ] The named holder is not the person whose error caused the case.
- [ ] Draft customer wording states actual status, not provider acceptance, and gives no amount Finance has not confirmed.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] Register approved by the contracting owner, with the approval reference recorded.
- [ ] Finance confirmed the amount and VAT treatment before any customer wording is sent.
- [ ] Each approval is for its owner's own decision against the same intent digest.
- [ ] Settlement or delivery confirmed and recorded; unknowns held, not retried.
- [ ] Remedy log updated for the account.

## Worked example

*Fictional example. Fernhill Software Ltd and every figure below are invented for illustration.*

**Register (REG-REM-2026-01, version 1, approved by the CEO as contracting owner, approval reference DEC-CX-2026-014, effective 1 November 2026, review 1 May 2027).** Finance confirms exposure before any promise on every row.

| Remedy | Per case | Per account, 12 months | Holder | Deputy | Above limit |
|---|---|---|---|---|---|
| Verified billing error correction | £1,000 incl. VAT | £1,000 | CX lead | CEO | CEO |
| Goodwill credit | £50 (advisers); £250 (CX lead) | £250 | Support advisers; CX lead | CX lead; CEO | CEO |
| Service credit under contract | None in current terms | | | | CEO with solicitor |
| Refund outside terms | Not delegated | | CEO | CTO | CEO |
| Replacement | Not applicable: Fernhill sells software only | | | | |
| Contractual relief | Not delegated | | CEO | | CEO with solicitor |
| Aggregate goodwill budget | £1,500 per month | | Finance reserves | | CEO |

The £1,000 limit matches the CX lead's budget-holder limit in the Finance delegated authority matrix.

**Case C-2291 (see the complaint procedure).** Intent RI-2026-061: billing error correction £400 including VAT by credit note, plus goodwill £46.80 by credit note. Exposure confirmed by the finance and operations manager (FIN-CONF-2026-088); aggregate goodwill used in November before this case: £612. Holder: CX lead, who was not the adviser who made the error; the CX lead and Finance approved against the same intent digest. Finance issued the credit notes and confirmed them on the account on 25 November (credit notes CN-2026-0412 and CN-2026-0413); only then did CL3 say "we have issued". Status: confirmed; remedy log updated for FH-A-0297 on 25 November.

**A request that went above the limit.** Account FH-A-0731 cancelled on 3 November, two days after the monthly renewal, and asked for a full refund of £1,029.60 (22 Core users including VAT), saying they had stopped using Fernhill in October. Product analytics (1 to 3 November, as of 4 November) showed 140 completed jobs after renewal. Not a billing error; refund outside terms is not delegated. The finance and operations manager confirmed the invoice amount and VAT and sized the part-refund option (FIN-CONF-2026-091). The pooled specialist prepared the pack for the CEO with the facts and two options (no refund, with the account kept open to month end; or a part refund for unused days, at the Finance-confirmed amount). Meanwhile the head of growth wanted to offer three months at half price to keep them; that went into the same decision pack, because there is only one, rather than into a separate offer. The CEO chose no refund (decision DEC-CX-2026-019) and the account kept access to month end; growth's offer was declined by the customer. The CX lead sent the response; no second approval path existed.

**Open decisions and next actions.**

| # | Action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Live reservation against the aggregate goodwill budget, replacing the weekly export | Finance and operations manager | Removes the same-day check below | OPEN |

**Honest gap.** The aggregate goodwill figure comes from a weekly Finance export, so two advisers granting goodwill on the same day could exceed the budget before the export updates. Until a live reservation exists, every goodwill credit needs a same-day check with Finance against the aggregate budget, in addition to the per-case exposure confirmation.

## Common mistakes

- **Remedy by whoever answers.** Without a register, the most generous person sets policy.
- **Promise before cost.** "We'll refund you" before Finance confirms the amount and VAT creates a second dispute.
- **Two approval paths.** CX credits and GTM discounts the same customer in the same week.
- **Splitting to fit a limit.** Two £200 credits are a £400 decision.
- **Approving your own error.** The person who caused the problem should not decide its cost.
- **Retrying an unknown refund.** If the first one's status is unknown, find out; do not pay twice.
- **Treating provider acceptance as payment.** "Refund submitted" is not "refund received".
