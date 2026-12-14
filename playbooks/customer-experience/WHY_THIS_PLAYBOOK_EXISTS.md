# Why this playbook exists

Template: WHY_THIS_PLAYBOOK_EXISTS v1

## The problem

CX is an outcome function: people bought something to achieve a result, not to receive a fast reply. A model that closes tickets quickly while customers repeat their story, equipment stays offline or refunds go missing is destroying value. The operating objective is safe, durable customer outcomes per unit of total cost and human attention. Safety, rights, trust and factual accuracy are constraints, not weights that can be traded away for speed.

## Lessons built in

Fictional examples: an offline label printer may have lost power rather than failed; sending a replacement before checking inventory and diagnosis adds cost and delay. A customer asks support to switch off a machine's safety stop so that work can go on; switching off a safety system can put people in danger. Read-only evidence and qualified escalation are useful, even when autonomous control is forbidden. A paid subscription complaint is a CX-owned outcome, but the refund and its settlement are Finance-owned.

- A device may be offline because it lost power, and a replacement sent before diagnosis adds cost and delay. It led to rule 5 in [CORE_RULES.md](CORE_RULES.md) (diagnose with current evidence, never claim a cause without it) and to route R2.
- A customer's valid request can still be unsafe. It led to rule 6 and route R3: no hazardous or critical remote action by a generic CX agent.
- The outcome can be CX-owned while the money is Finance-owned. It led to rule 7 and routes R6 and R7: no promise of a refund or replacement without validated eligibility, authority and capacity.

## Design choices and trade-offs

- One accountable case owner until verified resolution or justified disposition, even when Engineering or Finance accepts a dependency. The owner need not perform every task. A support case is not a CRM opportunity, an engineering issue or a second ledger.
- Treat advanced technical support as hypothesis-driven investigation, not scripted reset roulette. Distinguish observed data, inference and unknown. A normal telemetry reading does not prove an installation safe. No access means no claim of diagnosis.
- Separate customer authority, company mandate and physical safety. An authenticated customer may request a command that is still hazardous or outside their permission. A valid owner approval cannot make it safe.
- Routine known answers, entitlement checks and carefully bounded service communications should become autonomous after proof, not require the CEO to approve every reply. Conversely remote physical commands, destructive resets and unbounded remedies are not ordinary customer service. Strict lanes apply even under pressure.
- Proactive detection and follow-up matter more than a chatbot. A scheduled loop is real only with an installed scheduler, verified coverage and fallback. Never infer a 24/7 service.
- Keep the logical team lean. A small service business may use one CX specialist, shared Lead and on-demand reviewer; no permanent swarm. Specialist technical, safety and security skills are optional only when the product and risk really permit it.
- Learn from repeat contacts, failure clusters, false positives and escalations; route product fixes to the actual owners. Do not quietly turn customer corrections into permanent rules.

What a small business can leave out: the permanent swarm. Use the small team in [AGENTS/README.md](AGENTS/README.md). The strict lanes cost more human work on remote, money and legal actions, and a slower start, because every route begins in SHADOW.

## What success looks like

After three months an owner should notice that customers repeat their story less, that cases are closed with proof of the outcome and not only a sent message, that reopened and repeat contacts and missed commitments are counted honestly, and that a case waiting for a decision shows who owns it and what the delay costs. The measures are in [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md). This has not been observed in a business yet.

## Non-goals

Non-goals: reinvent CRM, helpdesk, ERP, incident management, QMS or product analytics; replace qualified emergency response; provide legal determinations; run sales campaigns; deploy software or firmware; authorise financial exposure. Use jurisdiction-specific approved policies at deployment, not assumed legal deadlines or warranty terms. Universal defaults are conservative and intentionally not a bespoke SLA.
