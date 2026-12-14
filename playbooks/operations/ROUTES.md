# Routes

Template: ROUTES v1

## Rules for every route

All routes inherit CORE_RULES and the commitment protocol in MASTER_PLAYBOOK; below are incremental preconditions and acceptance, not separate authority. Current source, tenant, required reviews, expiry, idempotency, reservations, stop/reconcile and handoff apply to each side effect. A task or dashboard edit triggering a PO, message or shipment is classified by the downstream consequence. Route owner supplies missing SLA, bounds and fallback in private profile before activation. Every route starts in SHADOW. The commitment protocol named above is the "Safe action protocol" in [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md).

The owner column names the role whose file reads the route (see [AGENTS/README.md](AGENTS/README.md)); the named people come from the private profile.

## Route index

| ID | Route | Owner | Starting mode | Recipes | Forms |
|---|---|---|---|---|---|
| O01 | planning | Planning specialist | SHADOW | none | [capacity plan and ATP check](FORMS/CAPACITY_PLAN_AND_ATP_CHECK.md), [cost-to-serve calculator](FORMS/COST_TO_SERVE_CALCULATOR.md), [sales and operations review](FORMS/SALES_AND_OPERATIONS_REVIEW.md) |
| O02 | supplier qualification | Procurement specialist | SHADOW | none | [supplier onboarding and due diligence](FORMS/SUPPLIER_ONBOARDING_AND_DUE_DILIGENCE.md), [supplier scorecard](FORMS/SUPPLIER_SCORECARD.md) |
| O03 | PO lifecycle | Procurement specialist | SHADOW | none | [supplier onboarding and due diligence](FORMS/SUPPLIER_ONBOARDING_AND_DUE_DILIGENCE.md), [supplier scorecard](FORMS/SUPPLIER_SCORECARD.md), [sales and operations review](FORMS/SALES_AND_OPERATIONS_REVIEW.md) |
| O04 | production/capacity | Planning specialist | SHADOW | none | [capacity plan and ATP check](FORMS/CAPACITY_PLAN_AND_ATP_CHECK.md), [SOP template](FORMS/SOP_TEMPLATE.md), [equipment and maintenance register](FORMS/EQUIPMENT_AND_MAINTENANCE_REGISTER.md) |
| O05 | receipt | Inventory and fulfilment specialist | SHADOW | none | [stock count procedure](FORMS/STOCK_COUNT_PROCEDURE.md), [supplier scorecard](FORMS/SUPPLIER_SCORECARD.md), [order-to-delivery exception log](FORMS/ORDER_TO_DELIVERY_AND_EXCEPTION_LOG.md) |
| O06 | stock/ATP | Inventory and fulfilment specialist | SHADOW | none | [capacity plan and ATP check](FORMS/CAPACITY_PLAN_AND_ATP_CHECK.md), [stock count procedure](FORMS/STOCK_COUNT_PROCEDURE.md), [cross-border and site transfer](FORMS/CROSS_BORDER_AND_SITE_TRANSFER.md) |
| O07 | fulfilment/logistics | Inventory and fulfilment specialist | SHADOW | none | [order-to-delivery procedure and exception log](FORMS/ORDER_TO_DELIVERY_AND_EXCEPTION_LOG.md), [cross-border and site transfer](FORMS/CROSS_BORDER_AND_SITE_TRANSFER.md) |
| O08 | field/service | Service and field coordinator | SHADOW | none | [installation readiness and proof](FORMS/INSTALLATION_READINESS_AND_PROOF.md), [capacity plan and ATP check](FORMS/CAPACITY_PLAN_AND_ATP_CHECK.md), [order-to-delivery](FORMS/ORDER_TO_DELIVERY_AND_EXCEPTION_LOG.md), [SOP template](FORMS/SOP_TEMPLATE.md) |
| O09 | returns/repair | Inventory and fulfilment specialist | SHADOW | none | [order-to-delivery exception log](FORMS/ORDER_TO_DELIVERY_AND_EXCEPTION_LOG.md), [sales and operations review](FORMS/SALES_AND_OPERATIONS_REVIEW.md), [SOP template](FORMS/SOP_TEMPLATE.md) |
| O10 | recall/hold/continuity | Ops Lead | SHADOW | none | [business continuity plan](FORMS/BUSINESS_CONTINUITY_PLAN.md), [order-to-delivery](FORMS/ORDER_TO_DELIVERY_AND_EXCEPTION_LOG.md) |
| O11 | cost/continuity improvement | Ops Lead | SHADOW | none | [cost-to-serve calculator](FORMS/COST_TO_SERVE_CALCULATOR.md), [supplier scorecard](FORMS/SUPPLIER_SCORECARD.md), [business continuity plan](FORMS/BUSINESS_CONTINUITY_PLAN.md), [design-to-cost review](FORMS/DESIGN_TO_COST_REVIEW.md) |
| O12 | health and safety | Ops Lead, with the named competent person | SHADOW | none | [health and safety file](FORMS/HEALTH_AND_SAFETY_FILE.md) |
| O13 | equipment, workplace and office | Ops Lead | SHADOW | none | [equipment and maintenance register](FORMS/EQUIPMENT_AND_MAINTENANCE_REGISTER.md), [workplace and office routine](FORMS/WORKPLACE_AND_OFFICE_ROUTINE.md) |
| O14 | manufacturing (optional module) | Ops Lead (optional module) | SHADOW | none | [contract manufacturer file](FORMS/CONTRACT_MANUFACTURER_FILE.md), [design-to-cost review](FORMS/DESIGN_TO_COST_REVIEW.md), [equipment and maintenance register](FORMS/EQUIPMENT_AND_MAINTENANCE_REGISTER.md) |

## Routes

Forms execute the routes; they grant no authority and change no rule above (index in [FORMS/README.md](FORMS/README.md)). Any route may use the [SOP template](FORMS/SOP_TEMPLATE.md) for recurring work without its own form.

### O01 planning

**Trigger and work.** Demand/order events and weekly cycle; actual orders, forecast confidence, backlog, lead times, seasonality, yield, capacity calendars and supplier constraints. Separate committed demand from probabilities; reconcile same demand IDs across channels; scenario ranges and horizon by replenishment lead time. Calculate safety stock/reorder by policy, not arbitrary service targets.

**Acceptance and exceptions.** Dated plan with source freshness, uncertainty, demand vs supply gaps, cost/working-capital impact; shortages and obsolete excess assigned. No commitment from forecast.

Forms: [capacity plan and ATP check](FORMS/CAPACITY_PLAN_AND_ATP_CHECK.md); [cost-to-serve calculator](FORMS/COST_TO_SERVE_CALCULATOR.md) (working-capital trade-offs); [sales and operations review](FORMS/SALES_AND_OPERATIONS_REVIEW.md) (monthly, and slip notices to Sales).

### O02 supplier qualification

**Trigger and work.** New vendor, contract expiry, performance drift; approved specs, capacity, financial/continuity, quality/compliance and lawful due diligence; independent identity/contact verification, conflicts/sanctions/jurisdiction checks as applicable by qualified owner; RFQ against versioned scope and terms. Compare landed cost, quality, resilience and lead-time ranges; alternate supplier needs approval and technical qualification.

**Acceptance and exceptions.** Approved vendor + revision/scope in authoritative vendor master; evidence and expiry, no self-certified compliance. Bank changes routed to Finance independently using established contact, not supplied new number. Unverified vendor quarantined from purchasing.

Forms: [supplier onboarding and due diligence](FORMS/SUPPLIER_ONBOARDING_AND_DUE_DILIGENCE.md); [supplier scorecard](FORMS/SUPPLIER_SCORECARD.md) (performance drift).

### O03 PO lifecycle

**Trigger and work.** Approved need, vendor/catalogue/terms, quotation, quantities, delivery window, cancellation/renewal terms, total landed exposure. Deduplicate demand and open POs; compare substitutions and alternatives; Finance reservation incl. taxes, FX, freight, duties, fees, recurring/minimum order liabilities. Freeze issue/amend/cancel intent; compare delta plus unavoidable original exposure, not only net. Dispatch eligible PO; require supplier acknowledgement of exact terms; monitor ETA and partials.

**Acceptance and exceptions.** PO revision, provider/supplier acceptance evidence, exposure state, no double order. Different acknowledgement, price, quantity or date -> exception/new revision; cancellation not effective until verified. Missing cap/terms or unknown outcome blocks repeat.

Forms: [supplier onboarding and due diligence](FORMS/SUPPLIER_ONBOARDING_AND_DUE_DILIGENCE.md) (approved vendor and scope); [supplier scorecard](FORMS/SUPPLIER_SCORECARD.md) (acknowledgement and ETA); Finance's spend request and supplier set-up for bank details; [sales and operations review](FORMS/SALES_AND_OPERATIONS_REVIEW.md) section 5 (quarterly look at buying outside the process). Keep requests for quotation, bids, negotiation record, order and changes together under the PO ID.

### O04 production/capacity

**Trigger and work.** Approved BOM/spec/revision, routings, available parts, qualified resources, maintenance/downtime/yield and capacity slots; schedule finite jobs; contract manufacturer control and material traceability; no substitute, rework or process change without approved engineering/Quality decision. Service/digital equivalent reserves person-hours, licence slots and dependency dates, not just headcount.

**Acceptance and exceptions.** Accepted work order and capacity reservation; actual output/scrap/yield recorded by custodian, Quality disposition; no auto-production commands. Resource conflict replan and inform PM/GTM.

Forms: [capacity plan and ATP check](FORMS/CAPACITY_PLAN_AND_ATP_CHECK.md) (CTP half); [SOP template](FORMS/SOP_TEMPLATE.md); [equipment and maintenance register](FORMS/EQUIPMENT_AND_MAINTENANCE_REGISTER.md).

### O05 receipt

**Trigger and work.** ASN/PO and carrier custody; named receiving human checks quantity, SKU/revision/lot/serial, condition, location, date, evidence and discrepancies. Record partial/over/short/damaged separately; initial pending/hold if Quality acceptance required, no ATP before eligibility. Match receipt to PO line/version; send receipt and disposition refs to Finance.

**Acceptance and exceptions.** Verified custody and accepted/rejected units separately, traceability and quality reference; discrepancies investigated, no blind receive or auto-pay. Receipt event duplicate deduped; unknown location unavailable.

Forms: [stock count procedure](FORMS/STOCK_COUNT_PROCEDURE.md) (blind count at goods-in); [supplier scorecard](FORMS/SUPPLIER_SCORECARD.md) (receipt evidence); [order-to-delivery exception log](FORMS/ORDER_TO_DELIVERY_AND_EXCEPTION_LOG.md).

### O06 stock/ATP

**Trigger and work.** Order/cycle count/transfer/hold event. Authoritative WMS states and quantity conservation below. Reserve at order line, SKU/revision/location/date + lot/serial when required; atomic resource reservation, expiry and fulfilment state. Transfer source -> in transit -> destination verified receipt, not double counted. Count blind against snapshot by named custodian; investigate variance with independent evidence; material correction authorised and Finance notified.

**Acceptance and exceptions.** Current reservation ID or explicit no availability; count discrepancy unresolved stays restricted. No fictitious adjustment to satisfy promise. Transfers require destination receipt, unknown custody blocks.

Forms: [capacity plan and ATP check](FORMS/CAPACITY_PLAN_AND_ATP_CHECK.md); [stock count procedure](FORMS/STOCK_COUNT_PROCEDURE.md); [cross-border and site transfer](FORMS/CROSS_BORDER_AND_SITE_TRANSFER.md).

### O07 fulfilment/logistics

**Trigger and work.** Eligible order and reservation, verified address/service constraints, approved carrier, packed quantities/serials, Quality release/hold revision, trade requirements; pick/pack by custodian, scan and reconcile, recheck hold at actual dispatch/handoff, verify carrier quote/cost and authorisation. International: verified destination, classification/origin/valuation, licences, duties, Incoterms/responsibility, broker and documentation reviewed by competent owner before dispatch.

**Acceptance and exceptions.** Shipment ID and handover evidence; carrier booking is not pickup/POD. Track delivery, partial/wrong/damaged/lost/late -> incident, notify relationship owner, retain original until custody resolved; authorised compensation only. Missing customs data blocks international shipment.

Forms: [order-to-delivery procedure and exception log](FORMS/ORDER_TO_DELIVERY_AND_EXCEPTION_LOG.md); [cross-border and site transfer](FORMS/CROSS_BORDER_AND_SITE_TRANSFER.md).

### O08 field/service

**Trigger and work.** Valid scope and capacity, confirmed access, site authority, competent insured/qualified crew as applicable, approved method/risk assessment, permits, equipment/revision, dependencies, client contact and safe abort. Preflight before work and changed site conditions. Human performs physical acts, inspections, isolation and tests; record signed evidence, deviations and remaining scope. Agents coordinate only.

**Acceptance and exceptions.** Acceptance/test record from named qualified human, customer acknowledgement as required, asset/serial/location handover, open snag owner and due. No close from scheduled visit or unsupported photo; unsafe/missing access -> stop, safe site containment by authorised person, reschedule via verified capacity.

Forms: [installation readiness and proof](FORMS/INSTALLATION_READINESS_AND_PROOF.md); [capacity plan and ATP check](FORMS/CAPACITY_PLAN_AND_ATP_CHECK.md) (CTP); service variant in [order-to-delivery](FORMS/ORDER_TO_DELIVERY_AND_EXCEPTION_LOG.md); [SOP template](FORMS/SOP_TEMPLATE.md).

### O09 returns/repair

**Trigger and work.** CX case/entitlement and serial/lot, existing replacement/return IDs, custody and condition; reserve only eligible replacement, cost/authority, return label and safe packaging instructions via qualified owner if needed. Returned goods isolated until Quality disposition; repair by competent staff to approved instructions; update lineage and warranty; Finance handles credit/refund.

**Acceptance and exceptions.** RMA linked to original order and case, received and disposition recorded, replacement POD and CX acknowledgement; no automatic resale or duplicate replacement/refund, no assumed credit for return in transit.

Forms: [order-to-delivery exception log](FORMS/ORDER_TO_DELIVERY_AND_EXCEPTION_LOG.md) (return rows and section 6, grading); [sales and operations review](FORMS/SALES_AND_OPERATIONS_REVIEW.md) section 4 (quarterly return reasons); [SOP template](FORMS/SOP_TEMPLATE.md).

### O10 recall/hold/continuity

**Trigger and work.** Quality hold, suspected unsafe item, supplier failure, disruption or missing custody. Ops initiate eligible containment: stop allocation/pick/dispatch, isolate affected and uncertain genealogy, identify in-transit/delivered/service locations, urgently notify Quality, CX and accountable humans through defined coverage. Quality defines affected scope/release/recall decisions; Legal/qualified owner assesses notices. Approved alternate supply/capacity, tested contingency, safe communication and reconciliation.

**Acceptance and exceptions.** Hold applied across relevant stock, queues and fulfilment, independent proof; impacted units accounted for (including unknown), assigned escalation deadlines. No silent hold expiry, no Ops release, no substitution without qualification. Per XFI-02 use Quality's current hold revision/epoch and enforce it at the named last reversible step; a booking, cancellation receipt or acknowledged hold is not containment. Transferred or unknown-custody units are recorded not confirmed contained; separable out-of-scope work continues, inseparable shared bookings block. Ops owns custody under the named incident commander. Qualified lift restores normal checks; blocked work is never replayed automatically.

Forms: [business continuity plan](FORMS/BUSINESS_CONTINUITY_PLAN.md); dispatch boundary check and exception log in [order-to-delivery](FORMS/ORDER_TO_DELIVERY_AND_EXCEPTION_LOG.md).

### O11 cost/continuity improvement

**Trigger and work.** Monthly/quarterly and incident trigger. Review total cost-to-serve, aged/obsolete stock, supplier terms, alternate sources, minimum order, inventory turns, lead time and capacity. Model trade-offs and downside; no automatic contract renewal or disposal.

**Acceptance and exceptions.** Evidence-backed bounded experiment, Finance and Quality/Engineering/Legal consultation if relevant; approved decision and observed outcome. Write-off/disposal and contract changes consequential, custody/disposition evidence required.

Forms: [cost-to-serve calculator](FORMS/COST_TO_SERVE_CALCULATOR.md); [supplier scorecard](FORMS/SUPPLIER_SCORECARD.md); [business continuity plan](FORMS/BUSINESS_CONTINUITY_PLAN.md) (review); [design-to-cost review](FORMS/DESIGN_TO_COST_REVIEW.md).

### O12 health and safety

**Trigger and work.** New or changed site, activity, machine or substance; review cycle; incident or near miss. List hazards, controls, training and permits for offices, home working, field work, labs and production; competent person assesses; incidents made safe first, then logged.

**Acceptance and exceptions.** In-date assessment signed by the named competent person, permits confirmed, required training complete before work starts. Emergency action comes first, and stopping unsafe work follows the site policy and the rights people already have; agents never rate risk, clear a person or decide that an incident is not reportable.

Forms: [health and safety file](FORMS/HEALTH_AND_SAFETY_FILE.md).

### O13 equipment, workplace and office

**Trigger and work.** Weekly due list, breakdown, site opening or closing, daily and weekly office routine, travel request. Register equipment with custodian and checks; plan maintenance with planning; run supplies, cleaning, closing check, calls, files and paper from one routine.

**Acceptance and exceptions.** Evidence filed and next date set. An item overdue for a required safety or calibration check is out of use and out of the plan; Quality decides on product already checked with it. No record destroyed without the records owner and the retention schedule.

Forms: [equipment and maintenance register](FORMS/EQUIPMENT_AND_MAINTENANCE_REGISTER.md); [workplace and office routine](FORMS/WORKPLACE_AND_OFFICE_ROUTINE.md).

### O14 manufacturing (optional module)

**Trigger and work.** New or existing outside manufacturer, production run, design change into production, method change, half-yearly cost review, yearly choice review. Keep tooling register, contract position, production data pack, run measures, reaction guide, warranty claims and exit test. Adds to O04; Quality and Engineering keep their decisions.

**Acceptance and exceptions.** Pre-run checks all passed by their owners, balance agreed by Finance, yield and failures recorded per run. Unknown revision, tooling ownership or substances evidence blocks the run. No agent approves a run, part, price, claim or move.

Forms: [contract manufacturer file](FORMS/CONTRACT_MANUFACTURER_FILE.md); [design-to-cost review](FORMS/DESIGN_TO_COST_REVIEW.md); [equipment and maintenance register](FORMS/EQUIPMENT_AND_MAINTENANCE_REGISTER.md).

## Inventory and capacity invariants
Partition by entity, SKU/revision, location and lot/serial (where relevant), unit of measure. On-hand physically received and custody verified includes eligible and restricted stock; restricted = distinct union of quarantine, hold, expired, damaged, inspection pending, unknown eligibility; never subtract overlap twice. Reserved is a commitment against eligible stock, not a second quantity category; when reserved stock becomes held, invalidate/flag promise, retain obligation for reallocation, do not subtract twice or treat it as free. ATP now = max(0, eligible on-hand minus active eligible reservations minus protected unallocated buffer); if inconsistent/negative or stale, block new promises, reconcile. In-transit distinct from source and destination on-hand; supplier orders not stock. Picked/packed reserved remains unavailable; dispatch removes custody only with evidence, unknown custody unavailable. Serial uniqueness and lot genealogy across receipt, build, transfer, dispatch, return and repair; split/merge lineage recorded, quantity conservation and unit conversions verified. Future ATP = dated projection with confirmed eligible receipts, lead time buffers, committed demand and capacity, explicitly conditional until verified; firm promise only under authenticated dated promise policy with reserved reliable supply and capacity, otherwise communicate estimate, not commitment. CTP = free qualified capacity after existing bookings, maintenance, travel, skill, site constraints and buffer; reserve resource/time exclusively. Do not allocate held/unknown stock even if projected delivery appears feasible.

## PO/receipt/invoice matching
Three-way match by supplier, entity, PO revision/line, SKU/unit/currency, price/tax/freight terms, actual accepted quantity and invoice number; partial invoices bounded by cumulative received/accepted and already invoiced amounts, not each invoice in isolation. Service milestone uses approved acceptance instead of goods receipt. Duplicate invoices/credits, variance above authenticated tolerance, unknown receipt, unapproved bank/terms changes -> Finance exception, retain exposure. Finance controls ledger/payment and independent bank verification; Ops cannot mark as paid or suppress discrepancies. Cancellation/returns/credit reconciled separately. No legal/customs threshold claimed universal.
