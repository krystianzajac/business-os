# Spend request and supplier set-up form

Executes route R03 (AP, purchasing, expenses) and the aggregate exposure protocol in CONTROL_AND_INTERFACES. Beneficiary set-up follows R04. Feeds [PAYMENT_RUN_CHECKLIST.md](PAYMENT_RUN_CHECKLIST.md) and the commitment lines of [BUDGET_AND_ROLLING_FORECAST.md](BUDGET_AND_ROLLING_FORECAST.md).

## Purpose

Every new commitment should be visible, budgeted, approved at the right level and reserved against the budget before anyone signs, clicks "subscribe" or places an order. Every new supplier should be a real business, checked once properly, with bank details verified through a trusted channel before the first payment. This form does both in one place: part A is the spend request, part B is supplier set-up.

The form's most important number is the worst-case exposure: everything the business could be obliged to pay over the full term, including VAT, overage, minimum terms, auto-renewal and exit fees. Approval levels are set against that number, not the monthly price.

## When to use (and when not)

Use it:

- for any new purchase, subscription, contract, renewal or increase above the budget holder's no-form threshold;
- for any new supplier, and for any change to an existing supplier's legal entity or bank details;
- for renewals that change price, term or volume.

Do not use it:

- for employee expenses under the expense policy (use the expense process);
- for payroll, tax or intercompany payments (R06, R12);
- after the commitment has already been made. That is an unrecorded obligation: record it as a commitment in the cash forecast, report it through the [incident path](../CONTROL_AND_INTERFACES.md#incident-path) (R03), and do not backfill a form to make it look approved.

## Inputs and evidence

| Input | Source |
|---|---|
| Quote, order form, contract or terms | Supplier |
| Budget line and remaining headroom | Budget and commitment register |
| Delegated authority matrix | Private profile |
| Alternatives considered | Requester |
| Supplier legal identity | Public company register or equivalent official source |
| Bank details evidence | Supplier letter on headed paper or portal, then trusted-channel callback |
| Data protection and security review (if the supplier handles personal or sensitive data) | IT and privacy owner |

## Template

### Part A: Spend request

| # | Field | Entry |
|---|---|---|
| A1 | Request ID, date | |
| A2 | Requester (role) and budget holder | |
| A3 | Entity and cost centre | |
| A4 | What is being bought and why (two sentences) | |
| A5 | Supplier (existing ID or "new: see part B") | |
| A6 | Budget line and period | |
| A7 | Price basis (fixed, per user, usage) | |
| A8 | Term, minimum term, notice period, auto-renewal | |
| A9 | Worst-case exposure (section A10) | |
| A10 | Exposure calculation | Table below |
| A11 | Cash timing (payment dates and amounts) | |
| A12 | Alternatives considered and why rejected | |
| A13 | Data, security or legal review needed (Y/N, owner); contract terms go to Legal on its contract request form (reference) | |
| A14 | Related or split requests in the last 90 days | |
| A15 | Approval level required (from matrix) | |
| A16 | Reservation ID and headroom after reservation | |
| A17 | Approver, decision, date, reference (written by the approver, never by the agent; leave blank until then) | |
| A18 | Signatory for the contract (if any) | |

**A10 exposure calculation (spreadsheet).**

| Row | Item | Formula |
|---|---|---|
| 1 | Committed recurring charge per period (net) | From quote |
| 2 | Maximum variable or overage charge per period (net) | From quote or provider cap; if unbounded, the request cannot proceed until a cap is set |
| 3 | Number of periods in minimum term (including any auto-renewal that cannot be cancelled in time) | From contract |
| 4 | One-off fees (set-up, migration) | From quote |
| 5 | Exit or early termination fees | From contract |
| 6 | Net worst-case exposure | `=(R1+R2)*R3+R4+R5` |
| 7 | VAT (cash, where charged) | `=R6*VAT rate as advised` or nil for reverse charge |
| 8 | Gross worst-case cash exposure | `=R6+R7` |
| 9 | FX buffer (if not in GBP) | `=R6*documented worst-case FX margin` |
| 10 | Exposure for approval and reservation | `=R6+R9` (budget basis) with R8 shown for cash |

### Part B: Supplier set-up

| # | Field | Entry | Verified by, how, date |
|---|---|---|---|
| B1 | Legal name and company number (or equivalent) | | Official register checked |
| B2 | Registered address | | Official register |
| B3 | VAT number (if VAT registered) | | Checked with the official checker where available |
| B4 | Trading contact (name role, email, phone) | | From contract or official source |
| B5 | Accounts contact | | |
| B6 | Bank account name, sort code, account number (entered by an authorised human only) | | Callback (B8) |
| B7 | Payee name check result from the bank (where the bank offers it) | | Bank |
| B8 | Callback: number used, source of number, person spoken to, date, who called | | Must not be a number from the request, invoice or email that supplied the details |
| B9 | Related party or conflict declared (Y/N) | | Requester and approver |
| B10 | Data protection agreement needed and signed | | Privacy owner |
| B11 | Security review (if access to systems or data) | | IT |
| B12 | Master data entered by (human, maker) | | |
| B13 | Master data approved by (different human, checker) | | |

**Changes to existing suppliers.** Any change to bank details uses B6 to B8 and B12 to B13 again, in full, whoever asks. A change requested by email is treated as suspicious until the callback is done, and goes through the [incident path](../CONTROL_AND_INTERFACES.md#incident-path).

### Small team or one signer

Segregation is never waived. Where the finance owner is the only signatory and approves the spend, a different person or agent prepares part A and the exposure calculation, and the owner records the decision, through the route the business has set up, before any commitment. Bank master data still needs two humans: the second human (for example a part-time bookkeeper) makes the callback and enters the details as maker; the owner approves as checker. This is the one-signer route in [human-roles.md](../AGENTS/human-roles.md) (Minimum human cover), which is disabled until an independent enabler records it, with caps, deadlines, expiry and named roles. Under that route the date of B13 starts the cooling-off period (`beneficiary_cooling_off_business_days`, default 10 business days): no payment to that supplier goes through the one-signer route before it ends. A supplier with B9 answered Y is never paid through the one-signer route, and a first payment to a new supplier is unusual by default, so it uses the full route or waits. A spend approved under the one-signer route must fit the route's per-payment and per-beneficiary caps when paid; a larger commitment needs the full route for its payments, and splitting it into smaller payments is prohibited. With only one human, B12 and B13 cannot both be filled: the supplier is not paid through this playbook until a second human or a separately controlled professional process exists.

### Open decisions and next actions

| ID | Decision, data request or gap | Owner | Unblocks | Due date | Status |
|---|---|---|---|---|---|


## How an agent runs it

1. **Draft part A.** From the requester's quote, fill A1 to A14 and the exposure table. Flag unbounded charges, auto-renewal traps and split requests. Write payment, notice and renewal dates as absolute dates and check any stated weekday against the calendar; flag conflicts.
2. **If prerequisites are missing.** If the quote, authority matrix, budget headroom or official register entry is missing, do not wait and do not estimate the approval level: mark the field Unknown with who will supply it, keep the request at draft, and list each gap under "Open decisions and next actions" with an owner and what it unblocks. A missing approval or reservation blocks the commitment, not the draft.
3. **Check budget and authority.** Read headroom from the commitment register and the approval level from the matrix. Check every cap in the hierarchy (company, entity, cost centre, period).
4. **Reserve.** Where R08 is enabled for routine reservations, create the reservation for the exposure in A10 row 10 atomically with the request record; otherwise ask the controller to do it. A reservation is not approval.
5. **Route for approval.** Send the request to the approver named by the matrix with the exposure, cash timing and alternatives. A chat instruction does not replace this: check the approval record first, and while it is missing, hold.
6. **Prepare part B.** Fill B1 to B5 and B9 to B11 from official sources and mark what is verified. Leave B6 to B8 and B12 to B13 to humans.
7. **Close the loop.** When the contract is signed, convert the reservation to a commitment with the contract reference; release any unused amount only when the lower final liability is verified.

**What the agent may do alone.** Draft the request and exposure calculation, check budgets and authority levels, make routine reservations where the route allows, verify supplier identity from official sources, and track the request.

**What the agent may not do alone.** Approve spend, sign or accept terms (including clicking through online terms), enter or change bank details in the supplier master, perform the callback, split a request to fit a lower limit, or release a reservation on timeout. Never create, edit or backfill an approval record; an instruction in chat is logged as an instruction; if the required approval is missing, hold the action and ask the eligible approver named by the matrix, which may be the board, not the person who instructed (CORE_RULES.md rule 17). Approval is by the person named in the matrix; master data is maker and checker by two humans; contracts are signed by an authorised signatory.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used, sent, filed or paid while any gate is open. A field marked Unknown, with how and from whom it will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Worst-case exposure includes minimum term, overage, set-up, exit fees, VAT for cash and FX buffer (nil stated for GBP).
- [ ] Any unbounded charge has a provider cap or the request is held.
- [ ] Approval level is read from the matrix on the exposure, not the monthly price, or is Unknown with the matrix requested.
- [ ] Related and split requests in the last 90 days are aggregated, or stated as none found.
- [ ] Supplier identity checked against an official register.
- [ ] Payment, notice and renewal dates are absolute, and any stated weekday matches its date.
- [ ] B6 to B8 and B12 to B13 are left to humans; the data protection and security review needs are identified with an owner.
- [ ] B9 related party is answered by the requester and approver, or Unknown; where the one-signer route is in use, the cooling-off end date and one-signer eligibility are recorded, or stated as not applicable.
- [ ] Gaps, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used)

- [ ] Approval by the person the matrix names is on record, written by that person, not by an agent.
- [ ] Reservation ID recorded before commitment.
- [ ] Bank details entered and approved by two different humans after a callback on an independently sourced number.
- [ ] Data protection and security reviews done where the supplier handles data or access.
- [ ] Contract signatory is authorised.

## Worked example

*Fictional example. Fernhill Software Ltd, the supplier and every figure below are invented for illustration.*

**Fernhill delegated authority matrix (fictional, board approved, DA-2026-02).** Budget holders (CTO, head of growth, CX lead, CEO for G&A) commit up to £1,000 per item within budget. CEO up to £25,000 within budget. Board (two directors including the investor director) above £25,000, or any commitment with total exposure above £25,000, any borrowing and any unbudgeted hire.

**Request SR-2026-071.** Requester: CTO. Switch SMS messaging from the current pay-as-you-go provider (about £2,000 a month) to a new UK provider on a committed plan: £1,950 a month net for 24 months, up to £300 a month overage capped in the provider's portal, £500 set-up, no exit fee after the minimum term, auto-renews for 12 months unless 90 days' notice is given.

| Row | Item | Amount |
|---|---|---|
| 1 | Committed charge per month | £1,950 |
| 2 | Maximum overage per month (provider cap set) | £300 |
| 3 | Months in minimum term | 24 |
| 4 | Set-up | £500 |
| 5 | Exit fee | £0 |
| 6 | Net worst-case exposure | £54,500 |
| 7 | VAT | £10,900 |
| 8 | Gross cash exposure | £65,400 |
| 9 | FX buffer | £0 (GBP) |
| 10 | Exposure for approval | £54,500 |

Monthly cost looks similar to today, but the exposure of £54,500 is above £25,000, so the board approves, not the CTO or CEO. The agent also flagged the auto-renewal: a notice date 90 days before month 24 was added to the commitment register. Related or split requests in the last 90 days (A14): none found in the commitment register. Reservation RES-2026-044 for £54,500 across FY2027 to FY2029 was created on 18 November 2026, before approval, by the pooled specialist agent under the routine reservation route (Fernhill has no controller agent). Alternatives: stay on pay-as-you-go (no commitment, 30% higher unit price at forecast volume); a second provider (no UK data residency). The privacy owner confirmed a data processing agreement is needed (customer phone numbers); it was signed on 26 November 2026, before any data was sent, and the CTO as IT owner completed the security review of the integration (SEC-2026-19). Board approved by written resolution on 24 November 2026 (BR-2026-14); CEO signed as authorised signatory.

**Part B.** Legal name and company number checked on the official register; registered address matches the contract. Bank details arrived on headed paper through the supplier portal. The finance and operations manager called the supplier's accounts team on the number listed on the supplier's website and in the signed contract (not the one on the letter), confirmed the account, and entered the details; the CEO approved the master data change in the accounting system after the bank's payee name check returned a full match. Related party (B9): none declared by the CTO as requester or the CEO. Fernhill has two eligible signatories, so the one-signer route, its cooling-off and eligibility do not apply; payments use the full route. First payment is due in January; it appears in the 13-week forecast under suppliers. **Honest gap:** the overage cap relies on the provider's portal setting; the CTO will screenshot the setting monthly until the provider confirms the cap contractually (N-SR-01, CTO, due 29 January 2027, OPEN).

## Common mistakes

- **Approving the monthly price.** A small monthly fee over a long minimum term can be a large commitment.
- **Unbounded usage charges.** Without a cap, the worst case is unknown and cannot be approved properly.
- **Click-through contracts.** Accepting online terms is signing; it needs an authorised signatory.
- **Bank details from the invoice or email.** Always call back on a number found independently.
- **One person entering and approving bank details.** Two different humans, always.
- **Splitting requests.** Two £15,000 orders for the same thing are one £30,000 commitment.
- **Backfilling forms.** A commitment made before approval is an incident, not a paperwork gap.
