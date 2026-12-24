# Control, records and interfaces

Template: CONTROL_AND_INTERFACES v1

## Control boundary

No installed authority. Agents in this playbook read, draft, plan and queue decisions. Every route starts in SHADOW and live writes, the scheduler and host reboot are disabled in [CONFIG.template.json](CONFIG.template.json). Real permissions (stock record, purchasing, carrier and supplier portals, QMS read access) are enforced outside the agent, by scoped identities, the authority record and the route's installation gate ([DEPLOYMENT.md](DEPLOYMENT.md)). The `tools` line of a role file lists the least it needs and grants nothing. A prompt is not enforcement. The executor can perform only one frozen, authorised dispatch through its scoped identity, and only for a route past its installation gate. Physical custody, counting, installation, inspection, isolation, testing and site sign-off belong to named competent humans, never to an agent. No agent holds a Quality hold, changes bank details or pays.

## Records

The records are defined in [RECORDS.md](RECORDS.md), with inert examples in [RECORDS.template.json](RECORDS.template.json): the handoff envelope, task and action states, and the domain minimum for stock events, capacity, reservations and commitments, POs, receipts, shipments, service and exceptions. Task board = PM/owner, ERP purchasing/stock = Ops, QMS = Quality, ledger/exposure = Finance, CRM/contact preferences = relationship owner, support = CX, requirements/BOM = Product/Engineering, contracts = Legal, runtime = IT. Every output names its next owner and due date, or is marked final. A handover carries the frozen intent, the evidence pointers and the acceptance criteria, and the receiver's answer is recorded.

## Interfaces

| Function | This function gives | This function receives | Boundary |
|---|---|---|---|
| GTM and the contracting owner | Dated ATP or CTP with reservation, expiry and confidence | Demand, order and quote IDs | GTM controls the offer and the customer promise and rechecks the reservation; Ops owns availability and notifies changes promptly |
| Finance | PO intent, maximum exposure and currency, receipts and the receipt and invoice match | Reservation IDs, approval and acknowledgement | Finance owns the aggregate ledger, approval separate, payment and match exceptions; no payment or commitment if cap or authority is absent |
| Quality | Custody, affected queue and dispatch reconciliation, and acknowledgement | Hold and release revision with lot or serial scope | Quality owns release and holds (XFI-02); a stale or unavailable hold source fails closed; Ops notifies Quality directly |
| CX | RMA and replacement reservation, cost, POD and exceptions | Entitlement and case | CX owns communication and resolution (XFI-06); no duplicate shipment; CX and Finance own refunds |
| Product and Engineering | Test and transfer evidence and deviations | Approved BOM, specification and revision | No substitute or process change until approved; Engineering and Quality own technical disposition |
| PM | Capacity and availability including BAU and incident cover, date and risk | Dependency IDs | PM coordinates the one roadmap (XFI-04), not approval of spend or an unsafe deadline; Ops confirms its own capacity against the last approved baseline and owns resource exception; displacement is an Executive decision |
| Legal | Questions on terms and trade requirements | Approved terms, contract version and the qualified decision | No agent legal certification or signing outside delegated lawful authority |
| IT and Security | Capability and incident references, reconciliation and recovery evidence | Revoke status | IT owns identity, platform and infrastructure; Ops owns operational state; no bypass |
| Executive | Decision queue and balanced scorecard | Goals and strategic trade-offs | Priorities do not override holds or caps |
| People and the data steward | Access and retention references | Qualification and availability status only | No sensitive HR duplication; employment decisions are human |

### Interface rules

Missing department -> named human/shared service; N/A only genuinely irrelevant. Acknowledgement is not permission or fulfilment. The handoff fields and the state mapping are in [RECORDS.md](RECORDS.md).

## Who decides conflicts

Conflicts inside this function go to the Ops Lead, who brings each one to the accountable Ops owner as one decision-ready item with options, a recommendation and the effect of delay. A duplicate ID with changed intent is a conflict, never an overwrite. Conflicts between functions about priority or displacement go to the Executive as one decision with its evidence. A conflict that touches a protected control (a Quality hold or release, Finance exposure or payment, Legal, IT identity or the stop) goes to that control's owner, and the control stands until that person decides.
