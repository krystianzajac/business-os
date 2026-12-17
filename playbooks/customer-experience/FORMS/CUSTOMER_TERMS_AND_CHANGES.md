# Customer terms and changes

Executes route R11 (customer terms, renewals and claims). Legal owns wording and lawfulness; GTM owns price and renewal offers; Finance owns credit and settlement; R7 still decides each refund or replacement.

## Purpose

Make sure customers see fair, current terms at the right moment, accept them in a way you can prove, and hear about changes in good time. It also gives two awkward requests a clear path: an account on credit, and a claim for damage to property.

## When to use (and when not)

Use it on the terms review cycle, before a price or term change, for renewals and cancellations, for a trade account application, and when a customer claims your product damaged their property.

Do not use it to interpret the law, decide fault or write final legal wording.

## Inputs and evidence

| Input | Source |
|---|---|
| Current terms, warranty, returns and privacy wording, with versions | Legal's register |
| Every place they appear | Website, checkout, app, quotation, box, manual |
| Acceptance records | Checkout, e-signature, contract register |
| Renewal dates, plans and notices sent | Billing, CRM |
| Notice periods and consumer rights per country | Legal, with date |

## Template

### 1. Where terms are shown and accepted

Legal's customer terms register holds the document, version, customers, countries and review dates. Use its IDs and do not copy those columns. If a page shows another version, tell Legal and the page owner.

| Legal's register ID | Version found on the page | Shown where | Accepted how | Page owner | Last checked |
|---|---|---|---|---|---|

### 2. Journey check

| Moment | Customer must be able to see | Seen and tested? |
|---|---|---|
| Before paying | Price with tax and delivery, main terms, warranty length, returns, renewal and how to cancel | |
| Paying | Link to the full terms; active acceptance, not a ticked box | |
| Confirmation | Copy of the accepted version | |
| Delivery and first use | Warranty start, how to claim, safe use | |
| Before renewal or end of warranty | What happens next and what they can do | |

### 3. Acceptance record

Customer or order ID, document and version, time, method, language, proof reference. A missing record is reported to Legal, never created afterwards.

### 4. Change or renewal notice

| Field | Entry |
|---|---|
| Kind: terms, price or renewal (one form for each) | |
| What changes, why, from when | |
| Who must receive this kind of notice, defined by Legal or the contract owner; count and groups | |
| Price change only: contracts whose price clause is fixed, and until when. They still get other notices, such as a renewal reminder | |
| Notice period and channel required (Legal) | |
| Customer's choices, including leaving, and how | |
| New acceptance needed? (Legal) | |
| Legal approved: lawful wording, notice period, channel | |
| CX approved: clear wording, support ready | |
| Price and renewal: GTM approved the price or offer; Finance approved the amount and billing date | |
| Sent, bounced, second attempt; support briefed, with macros | |
| Billing changed only after the date and the checks | |
| Opt-outs and objections handled; results after one cycle | |

Cancellation: as easy as joining, confirmed in writing with the end date, final bill and data handling. One honest question about the reason; it does not block leaving.

### 5. Out-of-warranty path

| Question | Yes | No |
|---|---|---|
| Is there a safety risk? | R4 now | Next |
| Do legal rights or an extended cover still apply? (qualified owner if unsure) | R7 | Next |
| Is it a known defect that Quality has accepted? | Follow Quality's decision | Next |
| Goodwill within the remedy register? | R7 | Offer paid repair, replacement or recycling advice, and explain why |

### 6. Property damage claim

| Step | Owner |
|---|---|
| Check people are safe; give approved safety advice; stop use | CX, R4 if any harm |
| Record facts: what, when, photos, product serial, installer. No view on fault | CX |
| Tell Legal, the insurance owner and Quality the same day; insurer's reporting deadline | CX lead |
| Keep the product and evidence; agree collection | Operations, Quality |
| Acknowledge: received, who handles it, next update | CX, wording from Legal |
| Cause, liability, offer, settlement | Quality; Legal and insurer; Finance |
| Link the result to product and terms improvements | Quality, Legal |

### 7. Trade or reseller account application

| Field | Entry |
|---|---|
| Company identity checked on the official register; trading history | |
| What they sell, where, to whom; fit and conflicts (GTM) | |
| Credit asked; Finance's check, limit, terms, review date | |
| Terms accepted (version); tax and delivery details verified | |
| Sales recommends, with reason | |
| Finance's check result | |
| Decided by the person named in the authority matrix; reason; told by, date | |

The owner sets the criteria for approval. The same criteria apply to everyone; refusals state what would change the answer.

### 8. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. Fill section 1 from Legal's register and walk the buying journey as a customer would, in a test account.
2. **If prerequisites are missing.** With no register ID, legal review date or notice period, show Unknown and list it in section 8. No notice goes out and no price changes on an assumption.
3. Draft notices, lists and macros; get each approval; check the exclusion list twice with a person.
4. Remind owners of reviews, renewals and warranty ends.
5. For a damage claim, start the record and alert the owners within the same working day.

**What the agent may do alone.** Compare versions, test pages, draft, count, remind, open records.

**What the agent may not do alone.** Change terms, send a notice to many customers, admit or deny fault, approve credit, make a cancellation harder, or decide what the law requires.

## Quality checklist

### Draft quality (a first draft must pass these)

- [ ] Every place that shows terms shows the same current version.
- [ ] The notice says what changes, when and what the customer can do, in plain words.
- [ ] Nothing in a damage claim record gives an opinion on fault.

### Adoption gates (before publishing, sending or deciding)

- [ ] Legal approved the wording, notice period and acceptance method.
- [ ] CX approved the clarity of the wording and support is ready.
- [ ] Price or renewal: GTM approved the price or offer, and Finance the amount and billing date.
- [ ] Legal or the contract owner defined who must receive this kind of notice.
- [ ] A test order stored the accepted version.

## Worked example

*Fictional example. Fernhill Software Ltd and all details are invented for illustration.*

Fernhill plans a price change for monthly plans. The agent finds 900 customers, of whom 85 are on invoice terms. Six of those have a fixed price until spring, so they come off the list for this price change: 894 notices. They still get their normal renewal reminder in spring. Legal sets the notice period and asks for a clear link to cancel. The test order shows that checkout stores the date but not the version of the terms. The change waits until that is fixed.

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Store the terms version at checkout | CTO | Proof of acceptance | OPEN |
| 2 | Approve the notice wording | Founder and CEO, with the solicitor | Sending the notice | PENDING approval |

## Common mistakes

- **Hiding the change in the last paragraph.**
- **Updating the website but not the box or the app.**
- **Saying "sorry, that was our fault" about damage before anyone has looked.** Show care, not conclusions.
