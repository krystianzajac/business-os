# Finance set-up and control calendar

Executes routes R01 (ledger set-up), R07 and R09 (yearly and quarterly controls). Monthly close tasks stay in [MONTH_END_CLOSE.md](MONTH_END_CLOSE.md) and statutory dates in the compliance calendar of [MANAGEMENT_ACCOUNTS_BOARD_PACK.md](MANAGEMENT_ACCOUNTS_BOARD_PACK.md).

## Purpose

Set up the books once, properly, then keep the small controls that fall between monthly close and year end from being forgotten. Each row has a trigger, an owner and evidence, so a missed control is visible.

## When to use (and when not)

Use it:

- when a new entity starts, or a business changes its accounting system;
- once a quarter and once a year, to run the control calendar;
- to find which finance controls have never had an owner.

Do not use it:

- to change the chart of accounts, tax settings or opening balances without the controller's approval;
- to decide transfer pricing, tax or audit requirements. A qualified adviser decides;
- as a second task system. Put the dates on the existing board or calendar.

## Inputs and evidence

| Input | Source |
|---|---|
| Entity details, year end, currency, tax registrations | Company records, Legal |
| Closing balances and open items from the old system | Last signed accounts, old ledger export |
| Accounting policies | Controller or external accountant |
| Bank feeds and provider connections | Bank and provider portals, connected by an authorised human |
| Budget, price list, group agreements | Finance owner, GTM, Legal |

## Template

### 1. Ledger set-up (once per entity or system)

| ID | Step | Owner | Evidence |
|---|---|---|---|
| L1 | Entity, year end, currency, tax scheme and registration entered and checked | Controller | Read-back against official records |
| L2 | Chart of accounts agreed: few accounts, with departments and projects as tags, mapped to the statutory and group formats | Controller, external accountant | Approved list |
| L3 | Opening balances posted and agreed to the last signed accounts; open debtors and creditors loaded one by one | Controller; independent reviewer | Trial balance on both sides |
| L4 | Bank and provider feeds connected by an authorised human, read-only, for every account in the banking register | Finance owner | First reconciliation at nil difference |
| L5 | Users and roles: posting, approving and locking are separate; Sales and Purchasing get the views they need and are shown how to use them | Finance owner; IT | User list; training record |
| L6 | One invoice inbox per entity, with a named handler and cover; suppliers told the address; invoices sent elsewhere are forwarded there, unaltered | AP owner | Test invoice received and posted |
| L7 | Invoice numbers, templates, payment terms and tax codes set and tested with a sample, including a credit note | Controller | Sample set approved |
| L8 | First month run in both systems, or agreed to the old system, before the old one becomes read-only | Controller | Comparison with no unexplained difference |

### 2. Control calendar

| ID | Control | When | Owner | Evidence | Last done; next due |
|---|---|---|---|---|---|
| Q1 | Cost review with each department: renewals, unused services, the three largest costs, what to renegotiate | Quarterly | Finance Lead with Operations | Savings list with owners | |
| Q2 | Company briefing: the numbers everyone should know, in plain words, and what they mean. Ask for cost-saving ideas; the owner decides any reward beforehand | Quarterly | Executive with Finance | Approved figures; ideas logged and answered | |
| Q3 | List of who receives management accounts and other confidential finance data, checked against the folder and mailing lists | Quarterly | Finance owner | Read-back of access; leavers removed | |
| Q4 | Asset register, physical and intangible, agreed to the ledger: cost, depreciation, location, disposals; a sample seen | Quarterly; full check yearly | Controller; IT and Operations for the sample | Reconciliation; sample sheet | |
| Q5 | Production cost: material, labour, overhead, scrap and contract manufacturer charges compared with standard cost; stock and work in progress agreed | Each month products are made | Controller with Operations | Variances explained above the owner's threshold | |
| Q6 | Price review: cost change, margin by product and channel, intra-group margin; the reason for the decision written down, even when nothing changes | Quarterly or as the owner sets | GTM and Finance; owner decides | Dated decision with reason | |
| Y1 | Does each entity need an audit, and who is the auditor? Independence, quote, engagement letter signed by the authorised human | Yearly, before year end, and when a size limit is near | Finance owner; external accountant | Letter or recorded reason | |
| Y2 | Employees confirm personal details that affect pay, tax and benefits; People collects, Finance sees only what payroll needs | Yearly | People | Completion figure; payroll changes approved | |
| Y3 | Shared costs and intellectual property: which entity pays, how costs are split, which entity owns and registers IP, and the agreement that says so | Yearly, and when a new shared cost starts | Finance owner with Legal and a qualified tax adviser | Signed agreement; recharge reconciled | |
| Y4 | Where could automation or an agent take work? Use the shared recipe `ai-opportunity-review` ([`recipes/ai-opportunity-review/`](../../../recipes/ai-opportunity-review/RECIPE.md)) | Yearly | Finance Lead | Review record, adopted items registered | |
| Y5 | Finance skills: needed against held, including negotiation for those who buy; gaps go into People's skills matrix | Yearly | Finance owner with People | Training booked, with an owner | |

### 3. Open decisions and next actions

| ID | Decision, data request or gap | Owner | Unblocks | Due date | Status |
|---|---|---|---|---|---|


## How an agent runs it

1. **Place.** Put each control on the existing calendar with an owner and deputy, using the shared recipe `register-recurring-responsibility` ([`recipes/register-recurring-responsibility/`](../../../recipes/register-recurring-responsibility/RECIPE.md)).
2. **Prepare.** Draft each control's evidence before its date.
3. **If prerequisites are missing.** If any of these is missing (signed opening balances, an approved chart of accounts, an owner for a control, the group agreement, or an independent reviewer), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or evidence: a missing approval blocks use, not drafting. A balance that does not agree is left open and shown, never forced.
4. **Set up.** For a new ledger, prepare L1 to L8 in a test copy if one exists; authorised humans connect banks and approve the live change.
5. **Report.** Each month list controls done, due and missed.

**What the agent may do alone.** Draft the chart, mapping, comparisons, calendar entries, reviews and briefing; chase owners.

**What the agent may not do alone.** Connect a bank, change live ledger settings, post opening balances without approval, appoint an auditor, set prices or recharges, or share confidential figures beyond the approved list.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used, sent, filed or paid while any gate is open. A field marked Unknown, with how and from whom it will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Opening balances agree to signed accounts, or the difference is shown with an owner.
- [ ] Posting, approving and locking belong to different people or identities.
- [ ] Every control has an owner, a next date and a named kind of evidence.
- [ ] Any control that does not apply says why.
- [ ] The briefing uses only approved figures, each labelled.
- [ ] Open decisions are listed, each with an owner and a due date.

### Adoption gates (before the output is used or published)

- [ ] The controller or external accountant approved L1 to L3 and L8.
- [ ] An independent reviewer agreed the opening balances.
- [ ] A qualified adviser confirmed Y1 and Y3.
- [ ] The finance owner approved the calendar and the distribution list.

## Worked example

*Fictional example. Fernhill Software Ltd and every figure below are invented for illustration.*

**Quarter 4 controls, 27 November 2026.** Extract.

| ID | Result | Evidence |
|---|---|---|
| Q1 | Three unused services found; £310 a month if ended at their notice dates | Cost review, 18 November |
| Q3 | One mailing list still included a former contractor; removed and read back the same day | List export, 20 November |
| Q4 | Register agrees to the ledger; 1 of 10 sampled items had moved and was corrected | Sample sheet, 24 November |
| Q5 | Does not apply: no products are made | |
| Y1 | Unknown: external accountant to confirm whether an audit is needed for this year end | N-FC-01 |

**Open decisions and next actions.**

| ID | Decision, data request or gap | Owner | Unblocks | Due date | Status |
|---|---|---|---|---|---|
| N-FC-01 | Is an audit needed this year? | External accountant | Y1 | 11 December 2026 | OPEN |
| N-FC-02 | Approve ending three services | CTO | Savings | 4 December 2026 | PENDING approval |

## Common mistakes

- **Two hundred ledger accounts.** Use tags; a long chart is coded wrongly.
- **Going live on opening balances nobody checked.** Every later report carries the error.
- **Invoices arriving in personal mailboxes.** They are found when the supplier complains.
- **A price review with no written reason.** Next year nobody knows why.
