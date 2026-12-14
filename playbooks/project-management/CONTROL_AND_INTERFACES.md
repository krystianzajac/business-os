# Control, records and interfaces

Template: CONTROL_AND_INTERFACES v1

## Control boundary

No installed authority. Agents in this playbook read, draft and queue decisions. Every route starts in SHADOW and live writes are disabled in [CONFIG.json](CONFIG.json). Real permissions (board writes, connectors, reservations) are enforced outside the agent, by scoped identities and the authority record ([DEPLOYMENT.md](DEPLOYMENT.md)); the `tools` line of a role file lists the least it needs and grants nothing. A prompt is not enforcement. The executor can only write board metadata through its scoped identity, and only for an enabled route; it cannot message, purchase, dispatch or release. Nothing in this playbook lets an agent assert or reserve capacity, change a baseline, or accept domain work.

## Records

The records are mapped in [RECORDS.json](RECORDS.json): goal, loop, graph node, charter, RAID, capacity reservation, decision, change, handoff, receiver acknowledgement, task states, action and its states, assurance and test. They live in the existing board and in the owning function's systems, never in a second tracker. A handover carries a next owner and due date, or is marked final, and names the frozen intent, the evidence pointers and the acceptance criteria. The receiver's answer is recorded on the board.

## Interfaces

| Function | This function gives | This function receives | Boundary |
|---|---|---|---|
| Executive | Weekly status roll-up and decision memos | Objectives, portfolio priority, the WIP limit and tolerances | Owns portfolio trade-offs. PM never re-prioritises over it |
| Product | Requirement and criteria questions | Requirements | Owns requirements and their acceptance |
| Engineering | Dates and dependencies to coordinate | Code and releases | Owns the protected release |
| Operations | Dependencies on stock, purchasing and delivery | Stock, purchasing and delivery records | Owns them; installation sign-off by a qualified owner |
| Quality | Evidence for acceptance | Quality system, non-conformances, corrective actions and holds | Owns holds (XFI-02). PM blocks and records |
| Finance | Requests for exposure and estimates | Ledger, exposure and actuals | Owns money. No shadow spend |
| Legal | Contract questions | Contract terms and obligations | Owns contract wording and clauses |
| GTM and CX | Dates and status for customer-facing work | Customer records, relationship ownership and suppression | The relationship or case owner contacts the customer (XFI-06). PM never sends |
| IT | Runtime and access needs | Runtime and security | Owns identities, the runtime and the stop |
| People | Capacity questions | Employment and capacity privacy | PM sees capacity only, never employment records |

### Interface rules

Interfaces: Executive objectives/portfolio; Product requirements; Engineering code/releases; Ops stock/purchasing/delivery; Quality QMS/NCR/CAPA/holds; Finance ledger/exposure/actuals; Legal contracts; GTM/CX customer records and relationship/suppression; IT runtime/security; People employment and capacity privacy; steward access/retention. Each sends authoritative pointer/revision, outcome/criteria, due/SLA, semantic risk, authority reference not permission, acknowledgement, next owner, exception/rollback. PM owns coordination only; one accountable execution owner per work package (XFI-07). Customer contact follows XFI-06 via relationship/case owner. Missing function assigns named accountable equivalent, genuinely irrelevant N/A with rationale.

## Who decides conflicts

Conflicts inside this function go to the PM Lead, who sends them to the owner of the record concerned. Disputes to record owner, not last writer wins. Conflicts between functions about priority or capacity go to Executive as one decision with its evidence and the effect of delay. A conflict that touches a protected control (Finance, Quality, Legal, Engineering or IT) goes to that control's owner, and the control stands until that person decides.
