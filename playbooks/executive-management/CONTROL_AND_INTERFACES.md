# Control, records and interfaces

Template: CONTROL_AND_INTERFACES v1

## Control boundary

The Executive Lead has read access to authoritative records it needs (minimum necessary, per entity) and write access only to the strategic baseline, decision log and board priority fields, scoped by IT. It holds no payment, signing, release, hold-lift, identity-admin or HR-system write. Its decisions take effect through the owning system, so a compromised Executive agent cannot move money, lift a hold or change permissions. Independent stop and revocation sit with IT and the human owner (common §2.1, §6). A prompt, ticket or memory entry is not enforcement.

| Operation | Default mode | Release requirement |
|---|---|---|
| Analysis, drafts, packs, sweeps | SHADOW | authorised read access |
| In-tolerance re-ordering, WIP enforcement, next-owner assignment | SHADOW -> CONTROLLED_AUTONOMOUS | qualified board write scope, tolerances, read-back, stop |
| Agent role swap, role not accountable, identical permissions | SHADOW -> CONTROLLED_AUTONOMOUS | E06 criteria record, IT provisioning and revocation drill |
| Strategy, displacement beyond mandate, budget envelope, risk acceptance, external reports, delegation, human roles, accountable roles | HUMAN_EXECUTED decision | decision-ready pack, DA challenge, authenticated owner answer |
| Overriding protected controls, concealment, self-authorisation | PROHIBITED | never |

## Records

Use the existing decision queue and authority source; Executive does not create a new database. Decision record: ID, entity, question, options (including do nothing), recommendation, cost, evidence refs and as-of, consequences and deadline, baseline revision, affected items, eligible decider and quorum, authenticated answer, effective date, expiry, supersession. Authority record (protected, not agent-editable): issuer, scope, EXACT or STANDING, entity, expiry, revocation, policy epoch. Revocation is checked at every use. Relayed approvals must resolve to the authenticated record (common §2.1). For cross-functional decisions reuse one frozen pack; Executive approves only its own priority decision (XFI-05).

A handover carries the frozen revision, the evidence it cites, a named next owner and a due date (rule 7 in CORE_RULES.md), written on the board and not in chat. The handoff record is the common §4 record.

## Interfaces

| Function | This function gives | This function receives | Boundary |
|---|---|---|---|
| PM | priorities, Now/Next/Later, WIP limit, displacement decisions | board state, forecasts, capacity evidence | PM coordinates delivery; Executive does not edit plans |
| Finance | objective priorities, allocation proposals | exposure, cash capacity, forecasts | priority is not spend; Finance segregation stands |
| Quality | escalation path, capacity for CAPA | holds, incidents, QMS evidence | holds cannot be lifted or hidden by Executive |
| Legal | decisions needing resolutions or signatures | statutory duties, contract obligations, waiver advice | risk acceptance is not legal waiver |
| IT and Security | role assignments needing provisioning | identities, capability register, stop, incidents | IT owns runtime, identity and directory |
| People | human role needs, capacity concerns | approved org changes, capacity privacy | employment decisions are human; minimum data |
| Product, GTM, CX, Ops, Engineering | objectives, priorities, trade-offs | proposals, scorecards, capacity confirmations | functions own execution and domain approvals |

### Interface rules

One accountable execution owner per work package (XFI-07); where ownership is absent or disputed, Executive assigns it within mandate. Handoffs use the common §4 record; acknowledgement is not acceptance or authority. Standalone deployment: if a function is absent, name the accountable human for its responsibilities; N/A only when genuinely irrelevant.

## Ownership conflicts (explicit)
- Decision and authority ledger: common §5 names no owner. Default here: Executive owns decision content, IT custody of the authority source, Legal owns statutory minutes and resolutions. See UPSTREAM.md Q1.
- Agent role assignment. Default here: Executive decides within mandate, IT provisions. See Q2.
- WIP limit: Executive sets it in the baseline; PM board applies the start gate. See Q3.

## Who decides conflicts

1. Within one function: that function's Lead.
2. Between functions, inside the Lead's mandate and tolerance: Executive Lead re-sequences and records it.
3. Beyond mandate, or a trade-off between company outcomes: the human executive owner, one displacement decision.
4. Involving a protected control: the control stands; hold the affected action; the human with authority over both sides decides, and law and qualified determinations still bind.
5. Between legal entities: each entity's own authorised owner; no group-level override.

## Ownership conflicts (explicit)
- Decision and authority ledger: common §5 names no owner. Default here: Executive owns decision content, IT custody of the authority source, Legal owns statutory minutes and resolutions. See UPSTREAM.md Q1.
- Agent role assignment. Default here: Executive decides within mandate, IT provisions. See Q2.
- WIP limit: Executive sets it in the baseline; PM board applies the start gate. See Q3.
