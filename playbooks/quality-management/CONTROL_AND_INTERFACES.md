# Control, records and interfaces

Template: CONTROL_AND_INTERFACES v1

## Control boundary

No installed authority. Agents in this playbook read, draft, triage and prepare for qualified decision. Every route starts DISABLED/SHADOW and external actions are disabled in [CONFIG.template.json](CONFIG.template.json). The `tools` line of a role file lists the least it needs and grants nothing. Real permissions (QMS register, hold store, evidence store, stock record read access) are enforced outside the agent, by scoped identities, the authority registry and the route's installation gate ([DEPLOYMENT.md](DEPLOYMENT.md)). The hold and disposition store is protected from delivery identities: Ops can request a hold or acknowledge containment but cannot lift a hold or edit decision records. The executor can write only the exact recorded, authorised QMS entry through its scoped gateway and never lifts, narrows or extends a hold. A prompt is not enforcement.

## Records

The existing QMS stays authoritative for controlled documents, quality risk, NCR and CAPA, holds, disposition, audit and effectiveness. The field sets for each record, the shared handover envelope and the action envelope and ledger are in [RECORDS.md](RECORDS.md). Records live in the QMS and in the owning function's systems, never in a second tracker, and carry one owner and one revision for each record type. A handover names the frozen evidence pointers and acceptance criteria and a next owner and due date, or is marked final. The receiver's answer (accepted, rejected, blocked or needs clarification) is recorded, and a handoff acceptance is not release or closure.

## Interfaces

| Function | This function gives | This function receives | Boundary |
|---|---|---|---|
| Operations | Current hold ID, affected and potential scope and revision; acknowledgement of inventory and physical segregation, allocation, pick, dispatch and in-flight impact | Receipt, lot genealogy, actual inspection, supplier and process evidence, disposition execution | Fail closed on hold read failure, stale or conflicting hold source or unknown trace; recheck at the actual boundary (XFI-02). Quality owns scope and lift; Ops owns correction and escalates in-flight gaps immediately |
| Engineering | The affected QMS requirement or hold | Exact build or design revision and protected release evidence | Preserve Coding controls. An affected release stops on credible material QMS risk. Engineering owns repair and read-back; Quality verifies applicable evidence |
| Product | Nothing listed in RECORDS.md | Requirement and acceptance revision, change-impact request | No retroactive acceptance criteria. Product owns the requirement decision, with Engineering and Quality |
| Hardware and firmware | Risk assessment (R02), calibration status, holds and disposition | Change notice, test reports, failure analysis input and field faults, by exact revision | An affected lot or revision stays held until Quality answers. Hardware owns the design and its evidence |
| CX | Harm and affected scope, disposition and the required service or safety notice | Complaint or incident pointer | CX owns the customer relationship and notices. An urgent deadline is acknowledged. Unresolved harm escalates to incident authority |
| GTM | Approved claim evidence, or a hold or availability restriction | Nothing listed in RECORDS.md | GTM cannot promise held stock or unverified compliance, and receives no private raw customer data |
| Finance | Cost or exposure estimate, requested reservation, pointer to actual cost | Nothing listed in RECORDS.md | Finance owns the aggregate ledger. No commitment before delegated authority and reservation |
| PM | NCR, CAPA or hold dependency, owner, due date and verified acceptance | Nothing listed in RECORDS.md | PM coordinates, and cannot lift a hold or duplicate a record |
| Legal and Executive | Credible material risk, options, decision deadline, direct protected escalation | Legal: the determination of obligations, reporting and notifications. Executive: resources | Qualified authority owns legal advice and notifications. Executive allocates resources but cannot override protected controls |
| IT and People | Access, evidence integrity, runtime and competency gaps, with the minimum data | IT: identity, health, backup, recovery and access proofs. People: competency and employment records | IT owns security and recovery. People owns private records. Escalation is independent |
| Any owner of a CAPA or audit action | The action, cause, evidence, due date, change route and how effectiveness will be judged | The owner records accepted, rejected or needs clarification | Until accepted the action stays with Quality and is open; a refusal or no answer by the date goes to Executive; the owner does the work, Quality verifies it |

### Interface rules

The full table of handovers is "Shared handover envelope" in [RECORDS.md](RECORDS.md), with the pointer, acceptance and stop wording for each. This table summarises it, and the full table is the reference. For every installed route set the actual SLA, acknowledgement deadline, accountable exception owner, rollback or compensation and authenticated transport, as that table says. Where a department is absent, a named qualified human or shared owner covers the responsibility.

## Who decides conflicts

Conflicts inside this function go from the Quality Lead to the accountable Quality human. Where that human and the deputy are conflicted or unavailable, route them to independent escalation or an external qualified delegate (question 4 in [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md)). Production, Sales, PM, Executive priority setters and an incident commander cannot override a Quality hold (rule 3 in [CORE_RULES.md](CORE_RULES.md), XFI-02). Executive allocates resources but cannot override a protected control. Where a protected control (a hold, Engineering's release gate or an IT control) is involved, the control stands until its owner decides.
