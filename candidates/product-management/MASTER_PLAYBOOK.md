# Master playbook v0.1.0-rc.1

## From mandate to decision

Executive supplies the approved strategy and constraints. The Product Lead owns the product outcome and backlog. A practitioner gathers evidence and prepares the decision. A devil's advocate challenges material assumptions before resources are committed. A verifier inspects the frozen deliverable. The relevant domain owner decides and executes any release, contact, spend or other reserved act. One person can cover analysis and drafting. Use a shared independent reviewer for bounded changes and separate early challenge and final verification for consequential work. Stricter local review policy takes precedence.

A designer owns journeys, interface and physical design, using the [design cookbook](cookbooks/DESIGN_AND_UX.md). In a small team the practitioner covers it, but the person who drew a design never signs it off. R&D answers whether something can work and Engineering builds it; Product decides whether it is worth having.

A product can be a service journey, hardware range, connected device or software capability. Define the unit that actually receives value. For a service, observe completion and queue capacity. For hardware, unit, lot, test conditions, repair stock and physical custody matter. For connected products, pair hardware and firmware versions, connectivity assumptions and recovery paths. For enterprise products distinguish buyer, administrator and end user. For consumer research check eligibility and accessibility. Activate specialist input only where a decision depends on it.

## Work in the existing records

| Record | Minimum content | How the Lead uses it |
|---|---|---|
| Goal | Customer outcome, owner, approved baseline, measure and denominator, target, deadline, constraints | Reconcile strategy and customer evidence before choosing work. |
| Loop | Trigger or schedule ID, owner/deputy, last verified outcome, next due, maximum duration, cost and attempts, missed-run recipient | Register commitments when made. Use manual review with named coverage until a wake and independent missed-run check are demonstrated. |
| Graph on the existing board | Parent goal, route, dependencies, owners, acceptance, deadlines and remaining capacity | Mark a node ready only once its dependencies and resource owners agree. Reserve time for BAU, incidents and reviewers. |
| Decision or exception | Immutable revision, evidence, alternatives, finding severity, decision owner, scope, expiry, next check | Send one question with recommendation, deadline and consequence of delay to the business decision queue. Urgent incidents use the tested incident path. |

Keep product documents in one named home, in the working language the owner sets, with one index entry each. A document found elsewhere is moved or linked, not copied.

Move work from proposed to ready, running, in review and verified. If a separate authority is due, mark awaiting authority. Record blocked, cancelled or failed explicitly. Complete after the actual deliverable meets its criteria and the next owner acknowledges where needed. Link subsequent business outcomes to the original decision. Use the existing enterprise ideas backlog for intake and the product roadmap for admitted work.

## Rhythm and measures

On a new credible harm signal, use the incident procedure immediately. At weekly triage (configurable), deduplicate ideas, show cost, value and displaced work, and review unknown effects and expiring decisions; the owner marks each do, later, merge or drop. Choose the cheapest next piece of evidence only for what is marked do; a later item stays captured. At monthly prioritisation, compare every active bet with the baseline and work it displaces, and run the [product health review](templates/PRODUCT_HEALTH_REVIEW.md). At the end of each delivery cycle, report the customer or business value delivered, not the count of items closed. At each cohort's maturity date, review adoption, harm and economics. Quarterly or at material change, review the roadmap against market readiness, the journeys and the [design register](templates/DESIGN_REGISTER.md), and reconsider strategy, support obligations, access, controls and whether to retire a product. The Lead records the next dated commitment at each decision.

| Measure | Source and calculation | Interpretation |
|---|---|---|
| Customer outcome | Product research or telemetry: eligible jobs reaching the agreed outcome within the frozen window / all eligible jobs | State unit, cohort, baseline and missing outcomes. Split relevant accessibility and service segments. |
| Adoption and retention | Eligible units first using the capability / eligible units offered it. Of a frozen activated cohort, units still using it at the agreed interval / all activated units whose interval matured | Distinguish enrolment, activation and mature retention. Show dropouts and sample size. |
| Opportunity value and investment efficiency | Finance-verified incremental contribution or avoided cost less incremental delivery and support costs, per period. Compare realised value with total discovery and delivery investment | Show range, displaced work and sensitivity. Leave benefit unknown where attribution is weak. |
| Time to learn | Median days from frozen hypothesis to decision for completed tests, with count and age of still-open tests | Count inconclusive and stopped tests. Include agent cost and human review minutes per accepted decision. |
| Escaped unmet requirements and harm | Accepted requirements later disproved / accepted requirements assessed, with absolute counts and severity. CX incidents per exposed unit and time to contain | Preserve original criteria. Review safety incidents individually regardless of aggregate. |

Set private targets only after measuring comparable baselines. Keep metric version, source owner, exclusions, observation date and changes in coverage. Never use shipped features or velocity alone to reward a team. Reuse a verified evidence pack across functions when revision, scope, freshness and reviewer independence still match.
