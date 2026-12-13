# Product routes and procedures v0.1.0-rc.1

Select by the decision due now. If harm is suspected, use the [incident procedure](DEPLOYMENT.md) first. Use one route per decision and link predecessor evidence when a case moves on. The Lead records next owner, due date and acceptance on the existing board. Each template includes a fully worked fictional example and a verifier checklist. Design work runs through the [design cookbook](cookbooks/DESIGN_AND_UX.md), D1 to D7, called from the routes below.

## R1 Choose a product outcome

Trigger: commissioned strategy review, or a repeated unmet need or pivot the owner marked do (until then captured only, common v0.2 §10). Output: [product strategy](templates/PRODUCT_STRATEGY.md).

1. Lead retrieves the last approved strategy and resource baseline. Product practitioner defines the segment, job, observed baseline and alternative of leaving the workflow alone.
2. Finance and resource owners check cost range and actual capacity, including ongoing support. Devil's advocate identifies an assumption whose failure would invalidate the bet.
3. Product chooses an in-mandate investigation. For a material strategic change Executive decides between named trade-offs. Capture the approved revision or park the proposal.

Done when the draft quality checklist passes and the decision, falsifier and next review date are recorded. A strategic bet enters R2 before a build request.

## R2 Assess an opportunity

Trigger: an idea, competitor signal, scientific finding or emerging technology the owner marked do (until then captured only, common v0.2 §10). Output: an entry in the [product backlog](templates/PRODUCT_BACKLOG.md), then an [opportunity assessment](templates/OPPORTUNITY_ASSESSMENT.md).

**Intake, for every request.** Sales, CX, Marketing, engineers and customers use one published request form. Record the request in the asker's words, the customer problem behind it and the source record. Merge duplicates and keep every asker. Review weekly and tell each asker the outcome (do, later, merged or dropped, with the reason). A fault goes to CX or the incident route at once, never to the backlog. The steps below start only on an item marked do.

1. Practitioner links the idea to the one enterprise backlog. Compare CX themes, existing GTM research and customer alternatives. For a new or existing product, record the research question, method, date and finding in the same entry, so it is not researched twice. Where technology is the choice, compare ours with what competitors use and what it costs. Distinguish verified observation, inference and supplier claim.
2. Read original evidence. For a technical paper record citation, version, method, comparator, sample, funding or other bias, replication and environment. For patent landscape work record search terms, date, jurisdictions covered, relevant publication or family and unresolved questions. Legal owns interpretation, licensing and freedom-to-operate advice.
3. Engineering checks the feasible operating range, Ops the service or physical constraints, and Finance the unit economics and downside. Compare against doing nothing. Lead chooses investigate, combine, park or stop with a trigger to revisit.

Done when a reviewer can trace the need and value range to their sources and reproduce the reason for the chosen next step.

## R3 Discover the cause

Trigger: mechanism, population or unmet need remains uncertain. Output: [discovery plan](templates/DISCOVERY_PLAN.md).

1. Practitioner defines one question and rival explanation. Choose observation, interviews or an accessible task walkthrough. Specify sample, non-response, observation window and what would change the decision.
2. Source steward and relationship owner confirm permitted access, contact, consent or other authorised basis, processing, retention and withdrawal. Pilot with synthetic material. Use desk analysis if recruitment lacks authority.
3. Practitioner records observed behaviour and conflicting accounts separately. A second reader checks coding against the rubric. Lead chooses stop, revisit sampling or test a bounded prototype.

Done when the plan and readout meet the checklist, contradictory cases remain visible and the next owner accepts the decision.

## R4 Test a hypothesis

Trigger: a mechanism is plausible and a bounded comparison can change a decision. Output: [experiment design and readout](templates/EXPERIMENT_DESIGN.md).

1. Practitioner chooses the cheapest discriminating test. Use a mock service, bench prototype or synthetic workflow when it answers the question. Freeze intervention, comparator, allocation, sensitivity or sample rationale, decision threshold and stop rules before observation.
2. Engineering defines technical feasibility and isolation. For live exposure, the actual owner verifies purpose, finite cohort, active holds, aggregate caps, harm monitor and recovery at the last reversible step. Quality and qualified specialists handle hazardous or regulated work. Never extrapolate a bench result to certification.
3. Practitioner records all allocations, missing outcomes, breaches and confounders. Verifier recomputes the frozen comparison. Stop on harm, park a failed hypothesis, repeat an inconclusive test only under a newly justified bounded design, or advance a qualifying result to the next decision.

Done when the decision is reproducible and residual uncertainty travels with the recommendation. The [model](policy_model.py) illustrates the fixed two-arm screen in the example.

## R5 Freeze requirements and assess changes

Trigger: a justified outcome needs implementation or a proposed change affects original acceptance. Output: [product requirements](templates/PRODUCT_REQUIREMENTS.md).

1. Product defines actors, preconditions, expected observable outcomes, non-goals, positive, negative and accessible cases. Add service recovery, hardware tolerance or connected-device compatibility as relevant.
2. Engineering returns feasibility constraints and an independent verification plan. Quality and Ops identify hold points, custody and support constraints. Product resolves or explicitly defers open scope.
3. Freeze the exact revision. Engineering owns implementation, build evidence and release. A later change gets its own request, impact assessment, decision and tests. Preserve the previous result.

Done when Engineering acknowledges the frozen brief and conditions, with owners for gaps. Capability verification and release state each need their own evidence.

## R6 Sequence the roadmap

Trigger: portfolio allocation or dependency changes. Output: [outcome roadmap](templates/ROADMAP.md).

1. Lead compares admitted bets with the last approved baseline, available funding, specialist, review, BAU and incident capacity. Ask PM and resource owners to resolve conflicting windows.
2. Score admitted items with the method in the [product backlog](templates/PRODUCT_BACKLOG.md), then rank by plausible outcome, opportunity cost, cost of delay and evidence that can change the next decision. An item with an Unknown input has no score and does not outrank a scored one. Estimates include design, user testing, build, verification and support; the design contact agrees the design part (D1). Reserve the share the owner set for defects and technical debt. Time-box uncertain options and name the work each would displace.
3. Record now, conditional next and deferred decisions, with confidence and dates. Escalate cumulative material drift to Executive. Return unadmitted ideas to the backlog.

Done when scoped allocations fit confirmed capacity or the exception has a decision owner, deadline and hold. GTM receives forecast limitations with the roadmap. Each roadmap risk has an owner. When a release slips, the Lead tells Sales, CX and Marketing the same day, with the new forecast and its confidence. Customer demand that Sales reports for a future product enters R2 as a request, not the roadmap.

## R7 Decide readiness for a wave

Trigger: a release candidate, staged service change or new exposure cohort. Output: [launch readiness and rollback](templates/LAUNCH_READINESS.md).

1. Confirm the product has passed the launch gate in R9 and that its readiness rows are met. Product joins verification results to the exact requirements, build, audience, claim and proposed wave. Collect the applicable domain receipts in the [interface table](INTERFACES.md).
2. Record the risk class and scoped authority. Obtain the named human's go or no-go, with Legal, privacy and IT/Security receipts or an owned hold. Verifier checks evidence, support capacity and actual stop or compensation plan. Keep the affected wave on hold until the verifier completes the checks and the authorised human records go. A partial approval only covers its specific units or audience.
3. Product records its recommendation. At enablement, transfer or send, each execution owner rechecks their conditions and Quality disposition, then records actual destination read-back. On unknown outcome reconcile before another attempt.

Done when readiness or hold is explicit for the exact scope and has a named next owner. Start the R8 observation clock from actual exposure.

## R8 Review outcomes and retire responsibly

Trigger: the monthly product review, cohort maturity, missed guardrail, changed economics, obsolescence or end-of-support request. Output: monthly, a [product health review](templates/PRODUCT_HEALTH_REVIEW.md); per cohort or lifecycle decision, a [post-launch review](templates/POST_LAUNCH_REVIEW.md).

1. Practitioner compares actual outcome, adoption and retention with frozen definitions. Verify eligibility, affected units, sample loss, support impact, costs and cohort maturity.
2. Lead proposes continue, change, pause or retire. For retirement Legal checks obligations, Ops identifies inventory, spares and support, Engineering verifies migration and rollback, CX and GTM coordinate affected users and notices, Finance checks residual exposure. Executive decides a material portfolio change.
3. Execution owners report actual withdrawal, migration failures, open cases, retention or deletion and continuing obligations. Product measures user outcomes after migration. Capture a lesson or reason none.

Done when the decision and remaining obligations have owners and dates. Close retirement only after verified withdrawal and evidence that each obligation was fulfilled, transferred with acknowledgement or formally retained by its owner.

## R9 Take a product through its lifecycle gates

Trigger: an admitted product or major change, at each gate it reaches. Output: [lifecycle gates](templates/LIFECYCLE_GATES.md). The same gates cover software, hardware and services; mark a row not applicable only with a reason.

1. Lead opens the record at admission. The owner sets who decides each gate, what evidence it needs and the point at which CX, Sales, Marketing and Design are told. Write the stop condition for the next stage before the stage starts.
2. At the gate, the practitioner links evidence for the exact revision. A separate reader checks it. Missing evidence means hold, not a pass with a note.
3. The named decider records continue, change, hold or stop. Money or effort already spent is not a reason to continue. The Lead tells the functions listed for that gate and records their acknowledgement.

Done when the decision, decider, evidence revision and next gate date are recorded. Delivery runs in Project management; software in Coding; hardware in Hardware and firmware engineering.

## R10 Run a beta programme

Trigger: a product has passed verification and needs real use before launch. Output: [beta programme](templates/BETA_PROGRAMME.md).

1. Practitioner states the questions the beta must answer, who may join, the limit on numbers and the exit criteria, all before recruiting. Legal, privacy and the relationship owner confirm the terms, data use and contact. The owner decides any reward or compensation.
2. Run R7 for the beta as a wave. Give testers one feedback channel, known limits, a way to leave and the support hours that really exist. Triage feedback at the interval stated. A safety or data report stops the affected units and takes the incident route.
3. At the end date, compare results with the exit criteria, close every tester's open case, recover or convert units and accounts, and tell testers what changed because of them.

Done when the exit decision is recorded and no tester holds an unsupported unit or account.

## R11 Write and maintain product manuals

Trigger: a new product, or a change to how a product is installed, used, maintained or disposed of. Output: [product manual](templates/PRODUCT_MANUAL.md).

1. Practitioner lists the tasks and the readers, then drafts from the frozen requirements and verified behaviour, never from intention. Qualified owners supply safety and regulatory text; Legal decides which texts and languages each market needs.
2. Someone who has not seen the product follows the draft on the exact revision. Every point where they stop or guess is a defect in the manual or the product.
3. Publish under the document control the business already uses, with the product revisions it covers. CX links its help articles to it. A product change cannot pass its launch gate while the manual describes the old behaviour.

Done when the published revision matches the shipped revision and the superseded one is withdrawn, including printed stock.
