# Why this playbook exists

Template: WHY_THIS_PLAYBOOK_EXISTS v1

## The problem

Operations bridges commercial intent and physical/service reality. Its leverage is not automating every click; it is spotting shortages, late suppliers, costly exceptions and idle capacity before they harm customers, and resolving routine work within proven limits. A lean business may need only a shared Lead, planning capability and human warehouse/field owners, not a standing department of agents.

## Lessons built in

- A promise made against a shared snapshot instead of a reservation collides with another one. This led to rules 5 and 6.
- Delivery pressure must never move a hold. This led to rule 7.
- A repeat purchase is still money, and a change of terms or bank details is not a repeat. This led to rules 3 and 9.
- A carrier's acceptance is not delivery, and an agent's statement is not a physical check. This led to rules 8 and 13.
- A second tracker or stock record hides the truth. This led to rule 2.

## Design choices and trade-offs

Design choices:
- Promise only against evidence and capacity, not forecast enthusiasm. Fictional example: two sales teams each see the last ten items; both promise ten. An authoritative reservation, not a shared spreadsheet snapshot, prevents the collision.
- Separate release from delivery pressure. Fictional example: a defective batch arrives on the day of an installation. Hold it, allocate a verified replacement, inform the relationship owner; never edit the hold to hit OTIF.
- Finance owns aggregate exposure, not every operational decision. A pre-authorised repeat PO with finite exposure and proven controls can proceed autonomously; a change in supplier terms or bank details is not a repeat. Avoid approvals that merely re-approve an existing mandate.
- Physical truth requires physical evidence. Carrier acceptance is not POD; a scanned box does not prove its contents; a photo alone may not establish competency or test results. Use named custodians and qualified sign-off, not agent attestations.
- One system per record type, event-driven exception management, and cheap deterministic checks for routine work; separate adversarial challenge for significant risk. Keep queues and records in existing ERP/WMS/service/PM tools.

Non-goals: design/manufacture engineering specs, legal/customs professional advice, payment execution, customer account strategy, quality release/certification, physical work, HR decisions or replacing the organisation's ERP. Quality may be organisationally nested but retains independent release and escalation. For digital/service-only models omit physical routes with rationale; capacity, supplier commitments, acceptance, continuity and financial exposure still apply. Do not buy an agent per role or build custom middleware before assessing native safeguards. A document is not an enforcement system.

## What success looks like

Nothing here has been observed in use. The aim is high, reliable fulfilment and service acceptance per unit of total cost and working capital, with safety and quality non-negotiable. An owner would look for shortages, late suppliers and costly exceptions found before they reach customers, and routine work resolved within proven limits. The measures are in "Measures" in [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) and in [SCORECARD.md](SCORECARD.md).
