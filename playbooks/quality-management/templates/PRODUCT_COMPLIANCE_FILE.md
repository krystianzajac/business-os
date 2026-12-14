# Product compliance and certification file

Executes route R10 (product compliance). Design verification stays with Engineering, test equipment status with the [training and competence matrix](TRAINING_AND_COMPETENCE_MATRIX.md), and a failed or expired item opens the [NCR form](NCR_FORM.md).

## Purpose

Know, from the start of a project, what a product must meet in each market, and be able to prove it years later. One file per product holds the list of requirements, the test plan, the certificates with their renewal dates, and the technical documents.

## When to use (and when not)

Use it:

- at project start, before the design is fixed;
- before paying a test house, and when results arrive;
- on any change to design, component, supplier, factory, software, label or market;
- monthly, to check certificates and missing documents.

Do not use it:

- to decide which laws apply, or to sign a declaration. A qualified person and the authorised signatory do;
- for a service or software product with no such duty. Record that decision and stop;
- to copy text from a standard. Name it and its edition.

## Inputs and evidence

| Input | Source |
|---|---|
| Product, versions, intended use, users, markets, date of first sale | Product owner |
| Requirements per market | Qualified adviser or test house, in writing, with date |
| Design documents, parts list, software version, risk assessment | Engineering |
| Evidence from suppliers (restricted substances, component certificates) | Operations, checked under R03 |
| Budget and time for testing and renewals | Finance, project plan |

## Template

### 1. Requirements (one row per requirement and market)

Think about: electrical safety, electromagnetic compatibility, radio, machinery or pressure, restricted substances, batteries, packaging, waste electronics and producer registration, cyber security of connected products, food or water contact, labels, instructions and language.

| ID | Market | Rule or standard, with edition | Applies? Confirmed by, date | How it is proven (own test, test house, third-party body) | Owner | Status |
|---|---|---|---|---|---|---|

### 2. Test plan

| Stage | Requirement ID | Sample and version (hardware, software, configuration) | Test and limit | Where; accreditation checked | Cost and date | Result; report reference |
|---|---|---|---|---|---|---|

Stages: early bench check; **pre-compliance** on a near-final sample, done while changes are still cheap; formal test on the production version. Keep failed results: they explain the design.

| Going to formal test | Yes or no, evidence |
|---|---|
| Pre-compliance passed with a margin, or the risk is accepted by the named owner | |
| The sample is the version we will sell | |
| Documents, operating instructions and a contact for the test house are ready | |

### 3. Technical file

| Document | Version | Location | Owner | Complete? |
|---|---|---|---|---|
| Description, intended use, drawings, circuit and parts list | | | | |
| Risk assessment | | | | |
| Standards applied, with editions | | | | |
| Test reports and certificates | | | | |
| Supplier declarations, checked as genuine and covering our parts | | | | |
| Instructions, labels and marks, per language | | | | |
| Declaration, signed by the authorised person | | | | |
| How production stays the same as the tested version | | | | |

Keep the file for as long as the law in each market requires (adviser; date).

### 4. Certificate and registration register

| ID | Product and versions covered | Certificate or registration; issuer | Checked with the issuer on | Valid until; surveillance visit | Renewal starts | Cost | Who may use the mark, and where it appears |
|---|---|---|---|---|---|---|---|

Include producer registrations and certification and award marks used by Marketing. When the brand, company name or product name changes, every row is checked again before the mark is used.

### 5. Change check

| Change | Requirement IDs affected | Evidence still valid? Decided by (qualified) | Retest, update or no action, with the reason | File updated |
|---|---|---|---|---|

Nothing with an unanswered change check is released for sale.

### 6. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|


## How an agent runs it

1. **List.** Draft questions for the qualified adviser from section 1's topics and the product facts.
2. **Plan.** Build the test plan backwards from the first sale date, with time for one failure.
3. **If prerequisites are missing.** If any of these is missing (the adviser's written list, the product version, a test report, a supplier's evidence, or the authorised signatory), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or evidence: a missing approval blocks use, not drafting. A requirement without confirmed evidence counts as not met.
4. **Collect.** File each report against its requirement and check that the version tested is the version sold.
5. **Check monthly.** List documents missing, certificates within their renewal window, and standards that have changed.
6. **Check changes.** Open section 5 for every design, supplier or market change.

**What the agent may do alone.** Draft questions and plans, file and compare evidence, verify certificates with the issuer's public record, and track dates.

**What the agent may not do alone.** Decide that a rule applies or does not, judge a result against a legal duty, sign a declaration, apply a mark, instruct a test house without an approved budget, or release a product.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Each market we sell in has its own rows.
- [ ] Each "applies" or "does not apply" names who confirmed it and when.
- [ ] Each report names the exact version tested.
- [ ] Certificates were checked with the issuer, not only seen as a copy.
- [ ] Every renewal starts early enough to finish before expiry.
- [ ] Failures are kept in the file.
- [ ] Open decisions are listed, each with an owner.

### Adoption gates (before the output is used or published)

- [ ] A qualified person confirmed the requirements list.
- [ ] The Quality owner confirmed that the evidence covers the version on sale.
- [ ] The authorised person signed any declaration.
- [ ] Every open change check was answered before release.

## Worked example

*Fictional example. Fernhill Software Ltd, its people and every record below are invented for illustration.*

**PC-FK, vehicle charger pack sold with the Field Kit, 14 December 2026.** Extract. Fernhill buys the charger; the adviser is still confirming which duties fall on Fernhill as the seller.

| ID | Requirement | Status |
|---|---|---|
| 1 | Electrical safety, UK | Supplier's report covers the earlier version, not the one in the pack: not met until a report for the current version arrives |
| 2 | Electromagnetic compatibility, UK | Report matches the current version; checked with the test house on 11 December |
| 3 | Waste electronics producer registration, UK | Unknown: adviser asked on 10 December |

**Change check.** The supplier changed a component in the new lot. Row 1 is affected; the new lot stays out of sale until it is answered.

**Open decisions and next actions.**

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Obtain the safety report for the current version | Finance and operations manager, from the supplier | Row 1 | OPEN |
| 2 | Confirm seller's duties in writing | External adviser | Rows 1 and 3 | OPEN |

## Common mistakes

- **Leaving compliance until the design is finished.** The cheapest fix is the first one.
- **Testing a hand-built sample.** The report then covers a product you do not sell.
- **Filing a supplier's certificate without reading which model it names.**
- **A small component swap with no check.** That is how certificates quietly stop being true.
