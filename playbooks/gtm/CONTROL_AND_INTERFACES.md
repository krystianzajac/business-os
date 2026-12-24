# Control, records and interfaces

Template: CONTROL_AND_INTERFACES v1

## Control boundary

Agents here have read and draft capability, and may update the team's own board where the update has no material downstream effect: an update that can change something outside (a stage that can message a customer, an automation, a webhook, lead routing or a bulk update) is an external action with the usual checks. They cannot technically write to any external system: every live effect goes through the controlled boundary of [OPERATIONS/CONTROL_PLANE.md](OPERATIONS/CONTROL_PLANE.md). There an independent gateway holds authority, reservations, contact slots, fencing and policy state, and external providers enforce limits on continuing exposure. Role instructions are not enforcement, and a prompt, a fresh chat or a model switch is not a security boundary. No browser, shell, connector or API bypass is allowed, including actions triggered indirectly by CRM automations. If the control plane cannot be shown, the route stays draft-only or human-executed.

## Records

Durable records live in the business's existing systems: the task board, the CRM and customer events, the artifact version store, the approval ledger, the claims register, suppression lists, budget and audit logs. Stable IDs and scoped links; no private data in public templates. The forms are in [FORMS/RECORDS.md](FORMS/RECORDS.md). A hand-over starts with `Lessons checked:` and `Principles used:` and states evidence, verdict, the decision needed, the next owner and the due date, using [FORMS/CROSS_FUNCTIONAL_HANDOVER.md](FORMS/CROSS_FUNCTIONAL_HANDOVER.md) between functions.

## Interfaces

| Function | This function gives | This function receives | Boundary |
|---|---|---|---|
| Executive | Priorities, approved goals and exceptions for the owner | Mandate, strategy and the decision queue | Executive does not override stricter GTM controls; a hand-off is not an approval |
| Finance | Spend requests, forecasts and reconciled figures | Costs and the company exposure view | Finance owns the exposure view, not an automatic authorisation of any spend |
| Customer experience | Hand-over of new customers; shared suppression | Customer outcomes, complaints and opt-outs | GTM and Customer experience share relationship ownership and suppression: one record of who may be contacted |
| Operations and Quality | Promises to be kept, claims about delivery | Fulfilment validation and holds | Nothing is promised that fulfilment has not confirmed |
| Legal and compliance | Claims, consent and jurisdiction questions | Reviewed wording, contract positions | Legal advice stays with a qualified person |
| IT and cybersecurity | Requests for access and recovery | Infrastructure, credentials, the watchdog and routing policy | GTM monitors and asks for recovery within its mandate; it never holds the keys |
| Project management | Tasks and dependencies on the shared board | Board state, capacity and deadlines | The authoritative board is the source of truth; accepting a task is not authority |

## Who decides conflicts

Inside GTM, the Lead settles a conflict between roles, within policy; a serious review finding that is rejected goes to the accountable owner. Between functions, the owners of both functions decide through the shared board and the executive mandate; the Lead does not override another function. Where a protected control is involved (suppression, a spend cap, the stop control, an approval requirement), the control stands until its owner decides. See [COMMON/COMPATIBILITY.md](COMMON/COMPATIBILITY.md).
