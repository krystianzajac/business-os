# Customer account and due diligence record

Executes route R02 (customer set-up before credit). Credit terms, limits and chasing stay in [CREDIT_CONTROL_AND_DUNNING.md](CREDIT_CONTROL_AND_DUNNING.md). Supplier set-up stays in [SPEND_REQUEST_AND_SUPPLIER_SETUP.md](SPEND_REQUEST_AND_SUPPLIER_SETUP.md) part B; this record adds the deeper check for a supplier that could hurt us if it failed.

## Purpose

Know who we are dealing with before we give credit or depend on them, and start the account so that the first invoice is right. It also sets the rule for deposits and pro-forma requests, and gives customers' money questions one route.

## When to use (and when not)

Use it:

- before a business customer gets payment terms, or a higher limit;
- before relying on a supplier, partner or distributor whose failure would stop us;
- yearly for the largest accounts, and at once on a warning sign;
- when a customer asks for a pro-forma invoice or pays a deposit.

Do not use it:

- for consumers paying by card in full;
- to run a personal credit check without Legal's agreement on the lawful basis and notice;
- to accuse anyone. A failed match is a question to answer.

## Inputs and evidence

| Input | Source |
|---|---|
| Legal name, number, address, tax number | Customer, then the official register |
| Accounts, filing history, insolvency notices, officers | Official register and notices |
| Credit report and suggested limit | Credit agency, if the owner pays for one |
| Sanctions lists | Official lists, with date |
| What we know already | Ledger, CRM, relationship owner; shared recipe `verify-contact-and-pipeline-history` |

## Template

### 1. Account application

| Field | Entry |
|---|---|
| Legal name, company number, registered address, trading name | |
| Tax number, checked with the official checker where one exists | |
| Billing contact and the address invoices must go to; purchase order rule or portal | |
| Delivery contact | |
| Expected spend per month; terms and limit asked for | |
| Our terms accepted by (role, date, version); authority to accept checked | |

### 2. Checks

Depth follows the risk: basic for a small limit, full above the owner's threshold or where we would depend on them.

| ID | Check | Basic | Full | Result, source, date |
|---|---|---|---|---|
| K1 | Exists, is active, and the details match the official register | Yes | Yes | |
| K2 | The person asking works there, confirmed through a contact we found ourselves | Yes | Yes | |
| K3 | Sanctions: company, owners and officers | Yes | Yes | |
| K4 | Accounts: filed on time, net assets, cash, trend | | Yes | |
| K5 | Court, insolvency or late payment signals | | Yes | |
| K6 | Credit report and trade references | | Yes | |
| K7 | Who really owns and controls it; any link to our people | | Yes | |
| K8 | How much we would lose if they failed tomorrow, and the alternative | | Yes | |

A possible sanctions match stops everything until Legal clears it.

### 3. Decision

| Field | Entry |
|---|---|
| Recommended: terms, limit, deposit, security, or payment first | |
| Reason in two sentences; what is unknown | |
| Decided by (per the authority matrix), date | |
| Check again on, or when: late twice, limit exceeded, accounts late, ownership changes | |

### 4. Deposits and pro-forma requests

| Question | Answer |
|---|---|
| Is the document asked for a quote, a pro-forma or a tax invoice? A pro-forma is marked "not a tax invoice", has its own numbering and is not posted as a sale | |
| Does taking this deposit create a tax date or need a tax invoice? (tax rule for this country, source, date, or adviser) | |
| Is the deposit refundable, and under which term? | |
| Posted as a customer deposit, not revenue, and matched to the final invoice | |

### 5. Customer finance queries

| ID | Received | Customer account | Type (copy invoice, wrong amount, payment not matched, refund, terms, complaint) | Owner | Reply due and sent | Chasing on hold? | Resolved, confirmed by the customer | Cause |
|---|---|---|---|---|---|---|---|---|

Queries arrive through Customer experience's shared intake with the category "finance". A complaint follows their complaints route. Each month: the top two causes, what was fixed, and whether customers said the answer solved it.

### 6. Open decisions and next actions

| ID | Decision, data request or gap | Owner | Unblocks | Due date | Status |
|---|---|---|---|---|---|


## How an agent runs it

1. **Match.** Check sections 1 and 2 against official sources, keeping the link and date for each.
2. **Weigh.** Write the recommendation in plain words, with what is not known.
3. **If prerequisites are missing.** If any of these is missing (a signed application, an official record, a credit report, the owner's threshold, or a decision maker), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or evidence: a missing approval blocks use, not drafting. Until a decision is recorded the customer pays first, and a check that could not be done counts as not passed.
4. **Route.** Send the decision to the person the matrix names.
5. **Set up.** After approval, prepare the ledger account and a test of the invoice address.
6. **Watch.** Re-check on the dates and signals in section 3.

**What the agent may do alone.** Look up official records, draft the recommendation, prepare the account, answer simple copy-invoice requests where R02 is qualified, and log queries.

**What the agent may not do alone.** Grant credit or a higher limit, clear a sanctions match, run a personal credit check, accept a customer's own terms, or issue a tax invoice outside the approved billing event.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used, sent, filed or paid while any gate is open. A field marked Unknown, with how and from whom it will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Each check names its source and date; a check not done says so.
- [ ] The person asking was confirmed through an independent contact.
- [ ] The limit is compared with the exposure, orders in progress included.
- [ ] Pro-forma documents are marked, numbered separately and not in sales.
- [ ] Every finance query has an owner and a reply date.
- [ ] Open decisions are listed, each with an owner and a due date.

### Adoption gates (before the output is used or published)

- [ ] The person named in the authority matrix decided the terms and limit.
- [ ] Legal cleared any possible sanctions match.
- [ ] The tax treatment of deposits was confirmed for each country.

## Worked example

*Fictional example. Fernhill Software Ltd and every figure below are invented for illustration.*

**CA-2026-018, a regional maintenance company asking for 30-day terms.** Expected spend £1,400 a month; limit asked £5,000.

| ID | Result |
|---|---|
| K1 | Active; name and address match the official register, 19 November 2026 |
| K2 | The register's office number confirmed the buyer's role |
| K3 | No match on the official list, 19 November |
| K4 | Last accounts filed 4 months late; net assets small but positive |
| K6 | Agency suggests £2,000 |

**Recommended:** 30 days, limit £2,000, review after three invoices paid on time. Decided by the finance and operations manager on 20 November, within the matrix. Not known: why the accounts were late; the relationship owner asks.

**Open decisions and next actions.**

| ID | Decision, data request or gap | Owner | Unblocks | Due date | Status |
|---|---|---|---|---|---|
| N-CA-01 | Ask why the accounts were filed late | Head of growth | Higher limit | 4 December 2026 | OPEN |

## Common mistakes

- **Checking the name on the email instead of the legal entity.** They are often different.
- **Giving terms to close the sale.** A sale that is never paid for is a cost.
- **Counting a pro-forma as a sale.** It inflates revenue and debtors.
- **Checking once.** Good customers fail too.
