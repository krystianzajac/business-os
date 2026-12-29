# First hour

Template: BOOTSTRAP/FIRST_HOUR v1

## Who uses this

Use this when installing the package, or when a business with operations already running adopts it. For a business with working stock, purchasing and delivery habits, audit only the gaps and keep what works and any stronger safeguard. The first hour changes nothing outside the private workspace: read access only, no live writes, every route DISABLED/SHADOW (`../CONFIG.template.json`, `../DEPLOYMENT.md`).

## Owner questions, with safe defaults

| # | Question | Safe default if unanswered |
|---|---|---|
| 1 | Who is each person in "People and routes" in AGENTS/README.md, the independent person included? | Nothing goes live until every row has a name |
| 2 | Which legal entity, and who is the accountable Ops owner? | One entity per installation; record `OWNER_UNCONFIRMED`; drafts and read-only analysis only |
| 3 | What do you sell: physical goods, on-site services, digital or remote services, or a mix? | Treat each as present only where records show it; enable no optional module (manufacturing, warehouse, international, field, returns) until the owner names it. A pure service business uses capacity units, not stock |
| 4 | What is the fulfilment model: ship from own stock, drop-ship, collect, on-site visit, made to order? | Map from the last 20 orders read-only; mark the model `ASSUMPTION` until confirmed; no promise or booking from the assumed model |
| 5 | Who are the current suppliers and carriers, and which are approved for what? | Only suppliers already in the vendor master with a current record count as approved, and only for what they already supply; every other supplier is quarantined from purchasing (`../FORMS/SUPPLIER_ONBOARDING_AND_DUE_DILIGENCE.md`) |
| 6 | Which systems are authoritative for stock, purchasing, capacity, orders and tasks? | The existing systems, unchanged; no second stock record or tracker. If stock lives only in a spreadsheet, that spreadsheet is the record, owner named, and no agent writes to it |
| 7 | What standing purchasing authority exists: who may approve which POs, to what per-PO and monthly cap, until when? | None assumed. Every PO is drafted and approved as an exact item by a named human; agents issue nothing. A routine repeat PO is still consequential |
| 8 | Who is the Quality owner for goods you sell or install, and where is the hold register? | No Quality owner assumed, and Ops is never the default (XFI-07). Until one is named, no new goods are released for sale and any suspect item is held for the owner's decision |
| 9 | Who physically holds the stock (custodian), and who may count, receive and dispatch it? | Named human custodian required before any stock route leaves SHADOW; agents record what the custodian supplies, never invent counts |
| 10 | What is the promise and buffer policy: who confirms dates to customers, and what stock or slot buffer is protected? | Ops answers ATP and CTP only; the contracting owner confirms dates on a firm reservation (XFI-01). Buffer zero is not assumed: propose one from recent demand and hold it until the owner decides (`../FORMS/CAPACITY_PLAN_AND_ATP_CHECK.md`) |
| 11 | Who covers safety, holds and incidents outside working hours? | No out-of-hours cover claimed. Record the gap; time-critical routes stay SHADOW (`../FORMS/BUSINESS_CONTINUITY_PLAN.md`) |
| 12 | Who talks to customers and suppliers? | CX for customers (XFI-06), the procurement owner for suppliers; agents send nothing externally |
| 13 | What may Ops agents write, and where? | Nothing live. Drafts, analysis and SHADOW comparisons in the private workspace only |
| 14 | Who is the competent person for health and safety, and who may stop work? | None assumed. Existing legal, contract and site rights to stop work apply until the owner records the site policy; no site visit or production work is booked by an agent until a competent person has signed the assessment (`../FORMS/HEALTH_AND_SAFETY_FILE.md`) |

### Without a form

**The owner need not fill a form before useful work starts.** The Ops Lead derives answers from the existing vendor master, stock record, recent orders, POs and board, labels missing facts, and puts only the blocking question to the owner. Usually the first blocking questions are 8 (Quality owner) for a goods business and 10 (who confirms dates) for any business that promises delivery.

## First-hour checklist

- [ ] Entity, accountable Ops owner and authenticated decision channel identified; Ops Lead identity recorded
- [ ] Read-only access to stock, purchasing, orders and board confirmed; credential isolation checked (each agent identity can reach only the credentials its role needs)
- [ ] What is sold and the fulfilment model mapped; irrelevant routes marked N/A with a reason
- [ ] Open commitments listed: orders with confirmed dates, open POs, reservations, visits booked
- [ ] Active Quality holds, open NCRs and unknown-custody items listed, with the owner of each
- [ ] Supplier list with approval status and single-source items flagged
- [ ] Exceptions listed: overdue orders, unacknowledged POs, unmatched receipts or invoices, stale counts
- [ ] One exception queue presented to the owner, most urgent first
- [ ] Set up the update check: the shared recipe [stay-current](../../../recipes/stay-current/RECIPE.md), weekly or daily as the owner chooses
- [ ] If more than one agent or session works for the owner: set up the shared page, the list of decisions, a chair and an outside reviewer in ten minutes ([set-up page](../../../recipes/work-with-other-agents/templates/SET_UP_IN_TEN_MINUTES.md); in the ZIP: `RECIPES/work-with-other-agents/templates/SET_UP_IN_TEN_MINUTES.md`)
- [ ] First safe work chosen: usually the SHADOW ATP check on today's orders and the exception sweep

## Before any route leaves SHADOW

- [ ] The first-week setup of GOALS, LOOPS and GRAPHS in MASTER_PLAYBOOK.md is complete, with evidence
- [ ] Ops owner, custodian, Quality owner and after-hours or explicit-absence cover named by authenticated decision
- [ ] Standing authority (if any) recorded outside agent write access with scope, caps, expiry and revocation tested
- [ ] Buffer, promise, count tolerance and match tolerance policies set (`../CONFIG.template.json` policies)
- [ ] SOPs written for the route's recurring work (`../FORMS/SOP_TEMPLATE.md`), walked through by a first-time performer
- [ ] Hold check at the dispatch boundary demonstrated with a synthetic hold (`../FORMS/ORDER_TO_DELIVERY_AND_EXCEPTION_LOG.md` step 9)
- [ ] Independent reviewer identity separate from the Lead
- [ ] `node ../reference_checks.js` passes and the route's negative scenarios are exercised (`../VALIDATION.md`)
- [ ] Owner-signed, finite launch record per route; recovery drill scheduled

## Drafts and ticking a box

These conditions are not prerequisites for drafts. Ticking a box grants nothing. Evidence goes on the board; enablement stays in the protected authority record.
