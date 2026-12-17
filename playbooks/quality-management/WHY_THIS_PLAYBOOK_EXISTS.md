# Why this playbook exists

Template: WHY_THIS_PLAYBOOK_EXISTS v1

## The problem

Quality is not an inspection department at the end of production. The objective is to prevent customer harm and recurring loss by making correct outcomes demonstrable throughout a product or service lifecycle. Use ISO 9001 principles as design inspiration (customer focus, process ownership, evidence-based decisions, improvement and risk); this package is not a certification scheme or a claim of conformity. The organisation must determine current applicable standards, market obligations, qualified roles and audit requirements before use.

A fictional manufacturer has a delivery deadline, a failed pressure test and a supplier certificate. A release decision based on the certificate or the shipping target alone would risk sending a dangerous product. A fictional software provider reports all tests green but a required negative test never ran. A service provider closes every complaint while the same service failure recurs. In all three cases, the right question is whether the output meets the actual acceptance requirements and whether the evidence is credible. Contain first, preserve evidence, determine cause, correct the system, and verify effectiveness.

## Lessons built in

- A release decision made on a certificate or a shipping target alone risks sending a dangerous product. It led to rule 2 and rule 6 in [CORE_RULES.md](CORE_RULES.md): a supplier statement is not authority, and nothing is released against missing, failed, stale or inconclusive evidence.
- A green result can hide a required test that never ran. It led to rule 6: original results are preserved and the exact test, method and equipment are bound to the decision.
- Closing every complaint does not stop the same failure recurring. It led to rule 11: no CAPA closure on task completion alone, and a check for recurrence.
- A hold is easier to place than to lift, and pressure to ship lowers severity. It led to rules 3, 4 and 5: Production, Sales, PM and Executive cannot override a hold, and lift stays with a qualified human.

## Design choices and trade-offs

- Nest Quality administratively under Operations, but protect its mandate, decision identity, hold controls, evidence and access to accountable leadership. Administrative reporting does not confer override rights. A small business can use an independent qualified human or external specialist rather than staffing a permanent department. If no independent qualified person exists, block affected release; never simulate independence with agent personas.
- Engineering owns design verification and its protected release mechanisms; Ops owns execution; CX owns customer communication. Quality owns QMS assurance, controlled specifications/procedures and dispositions. Link evidence rather than repeat tests or copy records.
- Separate immediate correction from root-cause correction and verified effectiveness. Not every isolated low-risk defect needs a formal CAPA; repeated, systemic, consequential or uncertain defects do.
- Automate detection, reconciliation, preparation, routine compliant data capture and prioritisation. A safe hold can be easier to initiate than to lift; human and qualified decision rights are deliberately asymmetric. A lost shipment is reversible compared with uncontrolled release, but overbroad holds also cost money and may harm customers. Scope and review them promptly without premature release.
- Avoid ceremony: one authoritative record for each record type, risk-based sampling and review, no duplicate dashboards, no routine approval for ordinary internal work. Measure prevention and loss avoided, not number of NCRs closed. No agent is paid to invent tasks.

Non-goals: replace ERP, MES, ticketing, source control, certification bodies, legal advice, laboratory systems, engineering gates or incident command. Universal core covers physical products, software and services; specialist procedures and regulatory rules are overlays validated locally.

## What success looks like

After three months an owner should see, on one page, the escaped defects, time to contain, recurrence and overdue actions with their sources and unknowns shown as Unknown, and every open hold with its owner and next review, without chasing anyone. The measures are in [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md). This has not been observed in a business yet.
