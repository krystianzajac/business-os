# Executive routes v1.0.0-rc.1 (candidate)

Every route: verify identity, epoch, baseline revision and authority -> read authoritative sources -> classify against the baseline -> prepare -> DA challenge if E2/E3 -> freeze the pack -> rightful decision -> write the decision record -> handoff with acknowledgement -> verify downstream effect. All routes are disabled by this document. Missing evidence holds the affected item with owner and due date.

## E01 Governance charter and decision rights
Trigger: installation, owner change, quarterly review. Draft the charter (MASTER_PLAYBOOK.md) from existing policies; never invent approved policy. Map each reserved decision to an eligible human, quorum and deputy; map each domain decision to its owner (CONTROL_AND_INTERFACES.md). Acceptance: owner-authenticated charter revision, published to affected Leads with acknowledgement.

Templates: [governance charter](templates/GOVERNANCE_CHARTER.md), [decision memo and log](templates/DECISION_MEMO_AND_LOG.md).

## E02 Strategy, objectives and BAU definitions
Trigger: annual or quarterly cycle, or a pivot the owner marked do (before that captured, common §10). Prepare current versus proposed direction, evidence, alternatives, opportunity cost, displaced commitments, capacity and budget, risks, transition and rollback (Boiling Frog Protocol §5). Functions propose OKRs; Executive reconciles to one set with no double counting; BAU scorecards stay with their functions and are referenced. Acceptance: authenticated owner decision, new baseline revision, old revision retained, affected functions acknowledge. After a decided pivot, stop reopening it without new evidence.

Templates: [strategy one-pager](templates/STRATEGY_ONE_PAGER.md), [quarterly OKRs](templates/QUARTERLY_OKRS.md), [decision memo and log](templates/DECISION_MEMO_AND_LOG.md).

## E03 Portfolio prioritisation and WIP (XFI-04)
Trigger: initiative the owner marked do (before that captured, common §10), weekly review, overload. Read the PM board and resource owners' confirmed capacity. Sum planned and actual demand on build, BAU, incident cover and scarce reviewers and approvers against the last approved baseline. If the item fits capacity, WIP limit and tolerance, proceed without approval. Otherwise prepare one displacement decision covering every affected item, never piecemeal. Now needs approved commitment and confirmed capacity; Next is planned; Later is conditional. Acceptance: board updated by PM from the decision record; resource owners reallocate; cancelled and displaced items keep history.

Templates: [operating rhythm](templates/OPERATING_RHYTHM.md), [decision memo and log](templates/DECISION_MEMO_AND_LOG.md).

## E04 Capacity and budget allocation
Trigger: planning cycle, displacement decision. Propose allocation by objective; Finance consolidates exposure and cash capacity; the delegated budget approver approves envelopes; resource owners confirm capacity. Executive priority never reserves or releases money. Acceptance: Finance reservation IDs and owner confirmations referenced, not copied.

Templates: [decision memo and log](templates/DECISION_MEMO_AND_LOG.md), [strategy one-pager](templates/STRATEGY_ONE_PAGER.md).

## E05 Management by exception and the decision queue
Trigger: exception sweep, escalation, tolerance breach. Exceptions: stalled role, verified output with no next owner or overdue next step, WIP over limit, review queue over limit, missed commitment, decision near deadline, drift beyond tolerance. Resolve inside mandate where possible (reassign next owner, re-sequence). Otherwise queue one decision-ready item. On deadline with no authenticated answer, hold the affected action and continue the rest. Deduplicate: one item per decision across channels. Meetings exist only to make or unblock decisions; every commitment made goes on the board with owner and due date, or it was not made.

Templates: [operating rhythm](templates/OPERATING_RHYTHM.md), [decision memo and log](templates/DECISION_MEMO_AND_LOG.md), [meetings and minutes](templates/MEETINGS_AND_MINUTES.md) (any meeting, board and shareholder minutes), [founder diary and brief](templates/FOUNDER_DIARY_AND_BRIEF.md). Weekly and monthly measures: shared recipe [`kpi-dashboard-and-review`](../../recipes/kpi-dashboard-and-review/RECIPE.md).

## E06 Role assignment and performance
Trigger: setup, vacancy, stall, missed criteria. Define the role: outcomes, criteria, evidence window, required capabilities (wake mode, connectors, persistence) and permissions. Assign only to a runtime whose verified capability fits. On shortfall: diagnose cause first. Platform limit -> fix capability with IT, or reassign to an eligible runtime and record no fault. Execution shortfall -> improvement period with criteria frozen at its start, interim cover to protect delivery, then retain or reassign on the evidence. Changing criteria restarts the period. Outgoing identity, leases and pending work are revoked and reconciled; the new assignee gets provisioned authority, not inherited authority. Accountable roles, for an agent or a person: only a human appoints; the Executive Lead may propose. Other agent roles with identical permissions: Executive Lead under mandate. Roles that widen permissions: owner decision plus IT. Any human's role or employment: People and a human, never an agent. Acceptance: decision record with criteria revision, evidence and DA challenge.

Templates: [agent role assignment record](templates/ROLE_ASSIGNMENT_RECORD.md).

## E07 Management and board reporting
Trigger: cadence or request. Build from authoritative records: outcomes, scorecard, cash and exposure from Finance, holds and incidents from Quality and IT, legal matters from Legal. Every figure cites source, as-of and denominator; unknowns stay unknown. Verifier reconciles against frozen sources. A report that omits an open material incident present in the source record is blocked. External distribution needs owner sign-off and Legal where required. Acceptance: verified pack revision and authenticated recipient list.

Templates: [board and investor update](templates/BOARD_AND_INVESTOR_UPDATE.md), [quarterly business review pack](templates/QUARTERLY_BUSINESS_REVIEW.md), [monthly function report](templates/MONTHLY_FUNCTION_REPORT.md) (one page per function, and the quarterly company briefing).

## E08 Corporate risk, risk acceptance and governance
Trigger: risk register review, new material risk. Maintain the corporate risk view by reference to owning functions' registers. The owner may accept business risk within appetite, with scope, expiry and review date. Risk acceptance never waives a legal obligation, mandatory safeguard or qualified determination; contractual or statutory waivers go to Legal and the authorised signatory. Acceptance: decision record, owner, expiry.

Templates: [corporate risk register](templates/CORPORATE_RISK_REGISTER.md), [decision memo and log](templates/DECISION_MEMO_AND_LOG.md).

## E09 Escalation, incidents and owner unavailability
Trigger: material incident, protected escalation, owner unreachable. Executive does not command incidents by default; the named incident commander and deputy do (common §5). Executive keeps the decision queue, informs the owner and protects capacity. If the owner is unavailable, the deputy acts within written scope and expiry; otherwise reserved decisions wait and pre-authorised safe containment proceeds. No agent assumes the owner's authority.

Templates: [owner-unavailability delegation card](templates/OWNER_UNAVAILABILITY_CARD.md), [decision memo and log](templates/DECISION_MEMO_AND_LOG.md).

## E10 Retrospectives, organisational design and AI effectiveness
Trigger: quarterly, repeated failure, missing process. Review accepted outcomes, cost per accepted outcome, interruptions, escaped failures and ceremony cost. Propose the smallest fix (RSP): remove a step, merge roles, add a check. Missing process: name an owner and a minimum route, or assign to an existing function. Acceptance: one lesson record, owner decision where protected, measured effect next cycle.

Templates: [quarterly business review pack](templates/QUARTERLY_BUSINESS_REVIEW.md), [operating rhythm](templates/OPERATING_RHYTHM.md). Looking for work AI could do: shared recipe [`ai-opportunity-review`](../../recipes/ai-opportunity-review/RECIPE.md).

## E11 Sustainability review
Trigger: quarterly with the function reports, yearly report, or a proposed environmental claim. Find the areas with the largest effect; the owner picks at most three for the year; each function owns its actions. Numbers show period, source, method and limits; unknown stays unknown. Legal or the adviser confirms duties. No public claim without dated evidence and approval from the evidence owner, GTM and Legal. Safety and legal duties are never traded. Acceptance: reviewed actions with measures, and an owner-approved yearly report.

Templates: [sustainability review](templates/SUSTAINABILITY_REVIEW.md).
