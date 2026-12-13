# Customer terms lifecycle record

Executes route L01 (customer and website terms) with the review dates of L03. Positions come from [CLAUSE_POSITIONS_RECORD.md](CLAUSE_POSITIONS_RECORD.md); privacy notices are reviewed in [PRIVACY_NOTICE_AND_DPA_CHECKLIST.md](PRIVACY_NOTICE_AND_DPA_CHECKLIST.md).

**Legal status.** This record supports, and never replaces, advice from a qualified adviser. What customer terms must say, how they must be shown and when they may change differ by jurisdiction, by whether the customer is a consumer, and over time. No right, period or duty is stated here as current fact.

## Purpose

Keep the terms customers see correct, easy to find and provably accepted. For every sale the business should be able to say which version applied, when the customer saw it and how they agreed, and it should change terms only with proper notice.

## When to use (and when not)

Use it:

- when a product, price model, market, sales channel or law changes;
- yearly for every set of terms, even if nothing seems to have changed;
- when the website, app, checkout or order form is rebuilt;
- when a complaint shows that a customer did not know or understand a term.

Do not use it:

- to negotiate one customer's contract (contract review checklist);
- to write legal text without the qualified owner;
- to decide whether a term is fair or enforceable. The qualified owner does.

## Inputs and evidence

| Input | Source |
|---|---|
| Every place terms appear: website, app, checkout, quotes, order forms, invoices, packaging, marketplaces | Walk through each as a customer |
| What we really do: delivery, cancellation, refund, warranty, renewal, support | Customer experience, Operations |
| Customers and countries: consumers, businesses, or both | Sales records |
| Complaints and disputes about terms | Customer experience |
| Current duties per country | Qualified owner, with source and date |

## Template

### 1. Terms register

| ID | Document (sales, website use, app, subscription, warranty, returns, acceptable use) | Who it applies to; country; language | Live version and date | Where it is shown | Owner | Last legal review | Next review |
|---|---|---|---|---|---|---|---|

### 2. Review

| ID | Question | Answer and evidence | Change needed? |
|---|---|---|---|
| T1 | Do the terms match what we really do and what our pages promise? | | |
| T2 | Are consumers and businesses treated separately where the law differs? | | |
| T3 | Before paying, can the customer see price in full, delivery, duration, renewal, cancellation and who we are? | | |
| T4 | Are cancellation, refund and warranty rights stated correctly for each country, and easy to use? | | |
| T5 | Are surprising or heavy terms (automatic renewal, liability limits, fees) brought to the customer's attention? | | |
| T6 | Is the language plain? Was it read by someone outside Legal? | | |
| T7 | Do the documents agree with each other, and which one wins if they do not? | | |
| T8 | Is there a route for damage to a customer's property: who receives it, what evidence, when the insurer is told? | | |
| T9 | Do the terms say how they can change, and do we follow that? | | |
| T10 | What do complaints and disputes tell us to fix? | | |

### 3. Approval and publication

| Step | By | Evidence and date |
|---|---|---|
| Text approved | Qualified owner | |
| Business effect accepted (refunds, support, cost) | Business owner | |
| Placed at the right point in the journey, tested on phone and computer, links working | Customer experience, Engineering | |
| Old version archived, with the dates it applied | Legal | |
| Support, Sales and agents told what changed, in five lines | Customer experience | |

### 4. Acceptance record (test it, do not assume it)

| Channel | How the customer agrees (a clear action, not a pre-ticked box) | Version, time and customer stored? | Copy sent to the customer? | Test order reference and result |
|---|---|---|---|---|

### 5. Changing terms for existing customers

| Field | Entry |
|---|---|
| What changes and who is affected | |
| Right to change it: clause and law (qualified owner) | |
| Notice: how long, by what method, what it must say | |
| Customer's choice: accept, leave, or stay on the old terms | |
| Sent, bounced, objections, leavers | |
| Date from which the new terms apply, per customer group | |

### 6. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|


## How an agent runs it

1. **Find.** Walk each sales channel as a customer and list every document, version and link.
2. **Compare.** Fill section 2 with the words on the page and what really happens.
3. **If prerequisites are missing.** If any of these is missing (the live text, the qualified owner's review, the list of countries, a way to test an order, or the change clause), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or evidence: a missing approval blocks use, not drafting. An unproven acceptance counts as no acceptance, and new terms are not published.
4. **Draft** changes as tracked proposals, with a plain reason for each, for the qualified owner.
5. **Test** each proposed version before it is published: prepare a test order for each channel, have the channel owner place it on a test copy, and read the stored record back.
6. **Check.** After publication, read back the live version in each channel and compare it with the approved one. If it differs, tell the channel owner and the qualified owner at once.
7. **Diarise** the next review in the obligations and renewals register.

**What the agent may do alone.** Find, compare, draft proposals, prepare the channel checks and the archive entry for Legal, and remind.

**What the agent may not do alone.** Publish or change terms, promise a customer an exception, decide that a term is lawful or fair, send a notice of change, or answer a legal claim.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every place where terms appear is in the register, with its live version.
- [ ] Each answer in section 2 quotes the page or record seen, with the date.
- [ ] Consumers and businesses, and each country, are covered or marked unknown.
- [ ] How each channel stores acceptance today was tested, not described.
- [ ] Old versions and their dates can be found.
- [ ] Open decisions are listed, each with an owner.

### Adoption gates (before the output is used or published)

- [ ] The qualified owner approved the text for each country.
- [ ] The business owner accepted the effect on refunds, support and cost.
- [ ] A test order on the proposed version, in each channel, stored version, time and customer.
- [ ] The notice of change, and who sends it, is approved.

### After publication

- [ ] The live version in each channel was read back and matches the approved one.

## Worked example

*Fictional example. Fernhill Software Ltd and every detail below are invented for illustration.*

**Yearly review, subscription terms, 25 November 2026.** Extract.

| ID | Answer | Change |
|---|---|---|
| T1 | Terms say support replies "within 24 hours"; the help page says one working day | Align both; CX lead decides which is true |
| T5 | Yearly renewal appears only in clause 14 | Show it beside the price |
| T8 | No route for damage during a Setup Day | Draft one with the solicitor and the insurer's conditions |

**Acceptance test.** Website: version, time and customer stored (test order, 25 November). Phone orders: nothing stored, so acceptance is not proven for them. Proposed: send the terms by email and record the customer's confirmation before the account is opened.

**Open decisions and next actions.**

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Approve the renewal wording beside the price | External solicitor | Publication | PENDING approval |
| 2 | Agree the phone order step | CX lead | Proof of acceptance | OPEN |

## Common mistakes

- **Reviewing the document and not the journey.** Customers meet the checkout, not the file.
- **Copying another company's terms.** They describe its business and its risks.
- **Overwriting the old version.** You then cannot say what a past customer agreed.
- **Changing the terms and telling nobody in support.**
