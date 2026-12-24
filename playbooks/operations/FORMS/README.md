# Operations templates

These templates execute the routes in `../ROUTES.md`. They implement CORE_RULES, the safe commitment protocol in MASTER_PLAYBOOK and the interface records in RECORDS.md; they never grant authority, set a limit or lift a hold. Filled-in templates belong in the business's own private workspace or authoritative system, never inside the installed package. Where a template touches money, stock, customer promises, physical work or a Quality hold, CORE_RULES decides who acts and the route's installation gate in DEPLOYMENT.md decides whether an agent may write at all.

## Task to template

Find the request, open that one template, and start. "Needs first" lists what the template expects; if any of it is missing, follow the template's "If prerequisites are missing" step (draft with labelled assumptions and list each gap as a next action with an owner) rather than waiting or producing the prerequisites unasked. The route and role column is a suggestion; confirm it in `../ROUTES.md`.

| If the task is | Use | Needs first | Likely route and accountable role |
|---|---|---|---|
| Write down how we do a recurring job, so anyone can follow it | [SOP template](SOP_TEMPLATE.md) | The route it executes, role cards, a chance to watch the work | The route the SOP executes; SOP owner |
| Can we start buying from this new supplier? | [Supplier onboarding and due diligence](SUPPLIER_ONBOARDING_AND_DUE_DILIGENCE.md) | Named need and scope, dated quotation, Quality owner | O02; Ops owner |
| How did our suppliers perform last quarter? | [Supplier scorecard](SUPPLIER_SCORECARD.md) | PO, receipt, inspection and NCR records for the quarter | O02, O03; Ops owner |
| Can we promise this order or visit for this date? How much can we take on? | [Capacity plan and available-to-promise check](CAPACITY_PLAN_AND_ATP_CHECK.md) | Current stock record, hold register, reservations, calendars | O06, O08; Ops owner (the contracting owner makes the promise) |
| Get this order out, and track what went wrong | [Order-to-delivery procedure and exception log](ORDER_TO_DELIVERY_AND_EXCEPTION_LOG.md) | Firm reservation, verified address, hold register, booking authority | O07; Ops owner |
| What do we do if a supplier, site, van or key person fails? | [Business continuity plan](BUSINESS_CONTINUITY_PLAN.md) | Commitments, supplier records, IT incident plan, insurance schedule | O10, O11; Ops owner |
| What does each kind of order or job really cost us to deliver? | [Cost-to-serve calculator](COST_TO_SERVE_CALCULATOR.md) | Finance-closed month, valued costs, agreed allocation method | O11; Ops owner with Finance |
| What do we expect to sell, make and deliver, and what must Sales know? | [Sales and operations review](SALES_AND_OPERATIONS_REVIEW.md) | Forecast, stock, capacity, release dates | O01 monthly; O03, O09, O11 quarterly; Ops owner |
| Is the site ready, and how do we prove the work was good? Approve a partner installer | [Installation readiness and proof](INSTALLATION_READINESS_AND_PROOF.md) | Scope, acceptance criteria, named qualified crew | O08; Ops owner or Project Delivery |
| Ship across a border, or move stock between sites | [Cross-border and site transfer](CROSS_BORDER_AND_SITE_TRANSFER.md) | Goods list, customs owner or broker | O06, O07; Ops owner |
| Keep people safe; record an incident or near miss | [Health and safety file](HEALTH_AND_SAFETY_FILE.md) | Named competent person, site and activity list | O12; accountable person |
| What equipment do we have, and what needs service or calibration? | [Equipment and maintenance register](EQUIPMENT_AND_MAINTENANCE_REGISTER.md) | Asset list, makers' intervals | O13; Ops owner |
| Run the office: supplies, cleaning, security, calls, files, travel | [Workplace and office routine](WORKPLACE_AND_OFFICE_ROUTINE.md) | Workplace owner, spending limit | O13; workplace owner |
| Manage the factory that makes our product | [Contract manufacturer file](CONTRACT_MANUFACTURER_FILE.md) | Contract, specification, Quality owner | O14; Ops owner |
| Make the product for less, or change how it is made | [Design-to-cost review](DESIGN_TO_COST_REVIEW.md) | Bill of materials, paid prices | O14, O11; Ops owner with Engineering and Quality |
| Count the stock and fix the record | [Stock count procedure](STOCK_COUNT_PROCEDURE.md) | Tolerance policy, named counters, custody location list | O05, O06; Ops owner |

## How to use a template

Every template has the same eight sections: purpose; when to use (and when not); inputs and evidence; the template; how an agent runs it (what the agent may and may not do alone, and who approves); quality checklist; worked example; common mistakes. Fill from authoritative sources (stock and purchasing record, QMS, Finance exposure ledger, board, carrier and supplier records), record source and as-of time for every figure, and mark assumptions as assumptions. Each quality checklist has two parts. **Draft quality** is what a first draft must pass. **Adoption gates** (approvals, independent verification, physical checks, holds and their lifts, external actions such as orders, bookings and supplier contact, and checks that need data the business has not yet supplied) stay open until the output is adopted; nothing is used, executed or published while a gate is open, and self-review never closes one. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does. Every output ends with "Open decisions and next actions": each missing prerequisite, pending approval and open question, with an owner, what it unblocks and a status (OPEN, PENDING approval, DONE). A draft is finished when draft quality passes, not when every field has text. Where a spreadsheet is natural, the template gives column layouts and formulas. A physical observation (a count, a seal, a signature) and a system quantity are different evidence; templates keep them in separate columns.

The [SOP template](SOP_TEMPLATE.md) is the meta-template. Any function's pack may reuse it for a recurring procedure that does not yet have its own template; it carries no Operations authority with it.

## Index

| Template | Route | Output | Depends on |
|---|---|---|---|
| [SOP template (meta-template)](SOP_TEMPLATE.md) | Any; O04, O08, O09 most often | Numbered, owned, versioned procedure with decision points and evidence | The route it executes, role cards, current policy |
| [Supplier onboarding and due diligence](SUPPLIER_ONBOARDING_AND_DUE_DILIGENCE.md) | O02 (with O03, Finance supplier set-up) | Approved vendor record with scope, evidence, expiry; or rejection | Specification, Finance supplier set-up, Legal terms, Quality criteria |
| [Supplier scorecard](SUPPLIER_SCORECARD.md) | O02, O03, O05, O11 | Quarterly rated scorecard per supplier with actions | `../SCORECARD.md` definitions, PO and receipt records, NCRs |
| [Capacity plan and available-to-promise check](CAPACITY_PLAN_AND_ATP_CHECK.md) | O01, O04, O06, O08 | Dated capacity plan; ATP or CTP answer with reservation ID (XFI-01) | Stock record, holds, reservations, capacity calendar, inbound POs |
| [Order-to-delivery procedure and exception log](ORDER_TO_DELIVERY_AND_EXCEPTION_LOG.md) | O07 (with O05, O06, O09, O10) | Delivered and accepted order with evidence; open exceptions owned | ATP reservation, Quality hold record (XFI-02), carrier, CX case |
| [Business continuity plan](BUSINESS_CONTINUITY_PLAN.md) | O10, O11 | Tested plan per critical activity with recovery targets and owners | Supplier scorecard, capacity plan, IT incident plan, insurance |
| [Cost-to-serve calculator](COST_TO_SERVE_CALCULATOR.md) | O11 (with O01, Finance) | Cost per accepted order or job by channel, product and customer type | Finance-valued costs, order and job records |
| [Stock count procedure](STOCK_COUNT_PROCEDURE.md) (inventory businesses only) | O05, O06 | Blind count, investigated variances, authorised adjustments | Stock record snapshot, hold list, named counters |
| [Sales and operations review](SALES_AND_OPERATIONS_REVIEW.md) | O01, O03, O09, O11 | Agreed supply view, notice to Sales, quarterly returns and purchasing actions | Capacity plan, pipeline, release dates, return records |
| [Installation readiness and proof](INSTALLATION_READINESS_AND_PROOF.md) | O08 | Go or no-go, accepted proof, signed receipt | Safety file, equipment register, stock holds |
| [Cross-border and site transfer](CROSS_BORDER_AND_SITE_TRANSFER.md) | O06, O07 | Checked document pack and movement log | Customs owner, stock record, Finance |
| [Health and safety file](HEALTH_AND_SAFETY_FILE.md) | O12 (serves O08, O14) | Signed assessments, incident log, training status | Competent person, People's training record |
| [Equipment and maintenance register](EQUIPMENT_AND_MAINTENANCE_REGISTER.md) | O13 (serves O04, O08, O14) | Due list, maintenance plan, breakdown records | Quality calibration rules, safety file |
| [Workplace and office routine](WORKPLACE_AND_OFFICE_ROUTINE.md) | O13 | Completed routine, fault and supplies log | Finance limit, retention schedule, IT |
| [Contract manufacturer file](CONTRACT_MANUFACTURER_FILE.md) (manufacturing module) | O14, O04 | Tooling register, pre-run decision, claims, exit test | Contract, Quality, Engineering, Finance |
| [Design-to-cost review](DESIGN_TO_COST_REVIEW.md) (manufacturing module) | O14, O11 | Ranked ideas with payback; approved changes | Bill of materials, paid prices, change control |

Suggested order for a new business: health and safety file first, before anyone works on a site; then SOP template (so the team writes procedures one way), supplier onboarding, capacity plan and ATP check, order-to-delivery, stock count (if you hold stock), supplier scorecard after the first full quarter, cost-to-serve after the first Finance-valued month, business continuity plan within the first quarter. A pure service or digital business skips the stock count and uses the capacity half of the ATP template.

## The worked example company (fictional)

All worked examples use **Fernhill Software Ltd**, the fictional UK trades scheduling software company from `../../../playbooks/gtm/TEMPLATES/README.md` and the Finance, CX and PM templates: 14 staff, about 900 paying customers, plans from £39 per user per month (Core) and £55 (Plus), plus VAT. Fernhill sells software, but it runs two small physical operations, and those are the Operations examples:

- **Field Kit resale.** A rugged 8-inch tablet (SKU FK-T8, configuration revision C) with case and vehicle charger (SKU FK-ACC), enrolled in Fernhill's device management and pre-loaded with the app, sold as an optional kit at £349 plus VAT. Tablets come from an authorised UK distributor (SUP-014), cases and chargers from an accessory supplier (SUP-022); dispatch is by a tracked next-day courier (SUP-031). Stock is serialised and held in one locked store room at the office; typical on-hand 60 to 120 tablets; about 40 kits sold a month.
- **Setup Day visits.** An on-site onboarding day for customers with more than 10 engineers: two onboarding specialists travel in one leased van (fleet supplier SUP-040) to configure kits and train staff. Capacity is six visit days a week in total (three per specialist), less leave, van servicing and travel limits. Sold at £450 plus VAT, or included in annual Plus contracts above 15 users.

Roles are named by title only. Finance and operations manager: accountable Ops owner, stock and purchasing record owner, approver of routine POs. Operations assistant (part-time): store room custodian, receives, counts, picks and packs. Customer success lead: owns Setup Day delivery and the visit calendar. Head of Product: named qualified Quality owner for Field Kit acceptance, holds and disposition (Fernhill has no Quality team), with the CTO as deputy. CTO: also IT and security owner. CEO: approver above routine limits. CX lead: owns customer communication. External accountant: Finance reconciler. Agents: an Ops Lead agent (also planner and procurement coordinator in this small team), a pooled Ops specialist agent, and a shared independent reviewer agent (Devil's Advocate and verifier, separate identity).

Systems: the inventory and purchasing module of the accounting system is the authoritative stock and purchasing record; the QMS is a controlled hold and NCR register owned by the Head of Product; the visit calendar is the capacity record for Setup Days; orders arrive from billing and the CRM; the existing board holds tasks. Standing purchasing authority (authenticated, CEO-approved, expires 31 March 2027): repeat POs for FK-T8 and FK-ACC from approved suppliers only, up to £6,000 per PO and £12,000 aggregate per calendar month including delivery and VAT. Protected buffers: 10 FK-T8 tablets and 10 FK-ACC packs. At the time of the examples every route is SHADOW or HUMAN_EXECUTED, except O07 courier booking, which runs L1 SUPERVISED (one exact human-approved booking per order).

Fernhill, its people, suppliers, customers and every figure, date and record ID are invented for illustration.
