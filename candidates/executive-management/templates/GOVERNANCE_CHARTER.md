# Governance charter

## Purpose

The governance charter is one page that says who decides what. It names the human executive owner, states the mission the business serves, lists the decisions only a human may take, sets out what the Executive Lead agent may decide under its standing mandate, names the deputy who acts when the owner is away, and says where problems go when they cannot be solved where they start. It is the first artefact of route E01 (../ROUTES.md) and the section of ../MASTER_PLAYBOOK.md that a business can adopt before anything else.

A good charter lets an agent facing a real choice tell from it alone whether it may act, must ask, or must never act. It records the owner's decisions; it does not invent policy.

The charter is a description of authority, not a source of it. Authority comes from the protected authority record held by IT (../CONTROL_AND_INTERFACES.md). Copying this template, editing a field or writing "APPROVED" in it grants nothing.

## When to use (and when not)

Use it when:

- you are installing the Executive management playbook for the first time;
- the human owner changes, a deputy changes, or a new legal entity is added;
- the quarterly governance review (route E01 trigger) finds that the charter no longer matches how decisions are really made;

Do not use it:

- to write a full shareholders' agreement, articles or board terms of reference. Those are Legal documents; the charter references them;
- to give the Executive Lead powers over Finance, Quality, Legal, Security or People controls. Those controls stand whatever the charter says (../CORE_RULES.md rule 3);
- as a list of every operational approval. Domain approvals stay in each function's playbook.

## Inputs and evidence

| Input | Where it usually lives | Minimum useful amount |
|---|---|---|
| Existing articles, shareholders' agreement, board terms | Legal or company records | Current signed versions |
| Existing delegated authority or approval limits | Finance policy, owner's email, board minutes | Whatever exists, even informal |
| Mission or purpose statement | Website, investor deck, founder notes | One current version |
| List of humans in accountable roles | People records, org chart | Names by role, entity |
| Current standing mandate for the Executive Lead | Protected authority record (AUTH-NNN) | Revision and expiry |
| Escalation and incident paths | Incident policy, IT runbook | Named commander and deputy |

Mark anything the agent inferred rather than found as **assumption**. A reserved decision with no evidence of who holds it is marked **owner to confirm**, never filled by the agent's guess.

## Template

Keep the filled charter to one printed page. Detail goes in linked records.

### 1. Identity

| Field | Value |
|---|---|
| Entity | [legal entity name and number] |
| Charter revision | [GC-YYYY.N] |
| Authority record reference | [AUTH-NNN, protected, held by IT] |
| Human executive owner | [role] |
| Effective from / review by | [date] / [date, at most one quarter later] |
| Supersedes | [previous revision or none] |

### 2. Mission and boundaries

- Mission: [one sentence the owner has approved].
- Risk appetite in one line: [for example "no customer data risk above low; cash runway never below 12 months"].
- Out of scope for this business this year: [two or three named things].

### 3. Reserved human decisions

Start from the default list in ../MASTER_PLAYBOOK.md. Overlays may add; they may not remove.

| Decision | Eligible human | Quorum or co-signer | Deputy may act? | Notes |
|---|---|---|---|---|
| Mission, vision, values | | | No | |
| Strategy and pivots | | | | |
| Annual objectives | | | | |
| Budget envelope and risk appetite | | | | |
| Risk acceptance above delegated tolerance | | | | |
| Displacement beyond the Lead's mandate | | | | |
| Appointing anyone, human or agent, to an accountable role, or removing them | | | No | With People |
| Any employment consequence | | | No | People and human only |
| Delegating authority or promoting autonomy | | | | |
| Signing off external board, investor or regulator reports | | | | |
| Entity resolutions | | | | With Legal |
| Naming incident leadership | | | | |

### 4. Delegated to the Executive Lead (standing mandate)

| Delegated item | Limit or tolerance | Where recorded |
|---|---|---|
| Maintain the strategic baseline record | No change to objectives or targets | Baseline revision |
| In-tolerance priority changes | [for example within one objective, no more than two items moved] | Decision register |
| Enforce the WIP limit | Limit [N] open owned work packages in Now | Baseline, PM board |
| Assign agent roles that are not accountable, with identical permissions | Fixed criteria, ROLE_ASSIGNMENT_RECORD.md | Role register |
| Assign next owner and due date to verified outputs | Within existing owners | PM board |
| Prepare packs and run the cadence | Draft only; external sign-off reserved | OPERATING_RHYTHM.md |

Everything not listed here is outside the mandate and goes to the owner as one decision-ready item.

### 5. Deputies

| Deputy | Scope (which reserved decisions) | Excluded | Expiry | Card |
|---|---|---|---|---|
| [role] | | | [date] | OWNER_UNAVAILABILITY_CARD.md |

A deputy is a named human, never an agent.

### 6. Decision register and escalation

- Decision register: [location]. Format: DECISION_MEMO_AND_LOG.md.
- One decision queue: [location]. Silence never approves; an expired deadline holds the affected action.
- Urgent incident path: [named incident commander and deputy].
- Protected direct escalation: any agent or person may go straight to [owner and named independent person], bypassing the Executive Lead.
- Conflict ladder: as ../CONTROL_AND_INTERFACES.md "Who decides conflicts".

### 7. Acknowledgement

| Function Lead | Acknowledged (date) | Questions raised |
|---|---|---|

Acknowledgement means "received and understood", not agreement or authority.

### 8. Open decisions and next actions

| # | Missing prerequisite, pending approval or open question | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. **Confirm the trigger.** Check the E01 trigger (installation, owner change, quarterly review) and that an authenticated human owner has asked for the charter. If not, record the gap and continue other ready work.
2. **If prerequisites are missing.** If any prerequisite is missing (an owner request, the protected authority record, evidence of who decided recent material decisions, or existing deputy arrangements), do not wait silently: draft with labelled assumptions or "Unknown: owner to confirm" in its place, and list each missing prerequisite under "Open decisions and next actions" with the action, an owner and what it unblocks. If no Devil's Advocate is available, record your own challenge notes and list independent challenge as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval: a missing approval blocks the charter taking effect, not drafting.
3. **Collect sources read-only.** Read the inputs above with the access granted. Change nothing in any source system.
4. **Map who really decides.** For the last ten material decisions, record who decided and under what authority; gaps between paper and practice are findings.
5. **Draft from evidence.** Fill sections 1 to 6 and 8. Where a reserved decision has no evidenced holder, write "Unknown: owner to confirm" and list it as an open decision. Never invent a limit, tolerance or deputy.
6. **Check against protected controls.** Confirm nothing in section 4 touches payment, signing, release, hold lifting, identity administration or HR system writes. If it does, remove it and note why.
7. **Devil's Advocate challenge.** Is any delegation wider than the evidence supports, any reserved decision missing, any deputy scope ambiguous?
8. **Freeze and queue one decision.** Freeze the draft and put it to the owner as a single decision-ready item (DECISION_MEMO_AND_LOG.md), with options including "keep current arrangements".
9. **What the agent may do alone.** Read sources, map decisions, draft, run the challenge, prepare the decision item and, after approval, publish the charter text to Function Leads and chase acknowledgements.
10. **What the agent may not do alone.** It may not approve the charter, set or widen its own mandate, name a deputy, change the authority record or mark the charter effective. It may not treat a Lead's acknowledgement as approval.
11. **Decisions that stay with the human owner.** Approving the charter revision; every row of section 3; every limit in section 4; naming deputies and their expiry; the mission and risk appetite line. IT then updates the protected authority record; the charter cites it.
12. **Publish and verify.** After the authenticated decision, record the revision, link the authority record, publish to affected Leads, record acknowledgements, and set the next review date. Retain the old revision.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Fits on one printed page; detail is linked, not pasted.
- [ ] Every reserved decision from ../MASTER_PLAYBOOK.md is present; none removed.
- [ ] Every reserved decision names an eligible human, not a role held by an agent, or is marked "Unknown: owner to confirm".
- [ ] Every delegated item has a numeric or clearly testable limit.
- [ ] Nothing delegated touches protected Finance, Quality, Legal, Security or People controls.
- [ ] Every deputy has scope, exclusions and an expiry date, and the scope agrees with the "Deputy may act?" column in section 3.
- [ ] The authority record reference is a protected record, not this file.
- [ ] Decision register, decision queue, incident path and protected direct escalation are all named.
- [ ] Review date is no more than one quarter after the effective date.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] Devil's Advocate findings are recorded and closed or accepted by the owner.
- [ ] The owner's authenticated decision approving the charter revision is recorded, and IT has updated the protected authority record it cites.
- [ ] Function Lead acknowledgements are recorded after publication.

## Worked example

*Fictional example. Fernhill and all roles, figures and references below are invented for illustration.*

### 1. Identity

| Field | Value |
|---|---|
| Entity | Fernhill Software Ltd (fictional), UK |
| Charter revision | GC-2026.1 |
| Authority record reference | AUTH-014 (protected, held by IT) |
| Human executive owner | Founder and CEO |
| Effective from / review by | 7 Dec 2026 / 7 Mar 2027 |
| Supersedes | None (first charter) |

Status: approved by the founder, DEC-2026-054 (authenticated, 6 Dec 2026), after Devil's Advocate findings DA-2026-016 were closed.

### 2. Mission and boundaries

- Mission: give small trades firms their evenings back by making the day's jobs run themselves.
- Risk appetite: no personal data risk rated above medium; cash runway never planned below 12 months; no public claim we cannot evidence.
- Out of scope in 2027 H1: multi-depot routing for firms over 25 staff (DEC-2026-041), international expansion, a second product.

### 3. Reserved human decisions

| Decision | Eligible human | Quorum or co-signer | Deputy may act? | Notes |
|---|---|---|---|---|
| Mission, vision, values | Founder and CEO | | No | |
| Strategy and pivots | Founder and CEO | Board informed at next meeting | No | |
| Annual objectives | Founder and CEO | | No | Quarterly OKRs within approved objectives also stay with the founder |
| Budget envelope and risk appetite | Founder and CEO | Board approves annual budget | No | Finance manager consolidates |
| Risk acceptance above delegated tolerance | Founder and CEO | | Yes, up to low impact, 30-day expiry | |
| Displacement beyond the Lead's mandate | Founder and CEO | | Yes, within approved objectives | |
| Appointing anyone, human or agent, to an accountable role, or removing them | Founder and CEO | People decision with founder | No | With People |
| Any employment consequence | Founder and CEO | People | No | People and human only |
| Delegating authority or promoting autonomy | Founder and CEO | IT updates the authority record | No | |
| Signing off external board, investor or regulator reports | Founder and CEO | Verifier PASS first | Yes, monthly investor update only | Board pack and regulator reports: founder only |
| Entity resolutions | Board | External solicitor | No | With Legal |
| Naming incident leadership | Founder and CEO | | No | |

### 4. Delegated to the Executive Lead

| Delegated item | Limit or tolerance | Where recorded |
|---|---|---|
| Maintain the strategic baseline record | No change to objectives or targets | Baseline revision |
| In-tolerance priority changes | Within one objective, at most two Now items swapped per week, no change to Finance reservations | Decision register |
| Enforce the WIP limit | 6 open owned work packages in Now (current 8; reduction plan DEC-2026-052) | Baseline, PM board |
| Assign agent roles that are not accountable, with identical permissions | Fixed criteria, ROLE_ASSIGNMENT_RECORD.md | Role register (RAR records) |
| Assign next owner and due date to verified outputs | Within existing owners | PM board |
| Prepare packs and run the cadence | Draft only; external sign-off reserved | OPERATING_RHYTHM.md |

### 5. Deputies

| Deputy | Scope | Excluded | Expiry | Card |
|---|---|---|---|---|
| Head of Product | Displacement within approved objectives; risk acceptance up to low impact, 30-day expiry; monthly investor update sign-off | Strategy, objectives and quarterly OKRs, budget, human roles, delegation, incident leadership, entity matters, board pack | 31 Mar 2027 | OUC-2027-01 (for 15 to 26 Feb 2027 leave) |

### 6. Decision register and escalation

- Decision register: decisions list on the PM board, IDs DEC-YYYY-NNN, format DECISION_MEMO_AND_LOG.md.
- One decision queue: the "Decisions" column on the PM board.
- Urgent incident path: incident commander Engineering lead; deputy Customer success lead.
- Protected direct escalation: founder and the independent non-executive chair.
- Conflict ladder: as ../CONTROL_AND_INTERFACES.md.

### 7. Acknowledgement

| Function Lead | Acknowledged (date) | Questions raised |
|---|---|---|
| Finance manager | 8 Dec 2026 | Can priority changes move a Finance reservation? Answer recorded: no (../CORE_RULES.md rule 9) |
| Head of Growth | 8 Dec 2026 | None |
| Head of Product | 8 Dec 2026 | None |
| Customer success lead | 8 Dec 2026 | None |

### 8. Open decisions and next actions

Honest gap: the founder had approved two supplier contracts in 2026 with no record of the limit used.

| # | Item | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Propose a delegated spend limit (assumption until decided: no spend is delegated), DEC-2026-053 | Finance manager | A spend row in section 4 | OPEN |

## Common mistakes

- **Letting the charter grant authority.** The protected authority record does; the charter only describes it.
- **Deleting a default reserved decision** because it feels heavy for a small firm. Overlays add; they never remove.
- **An agent as deputy.** Deputies are named humans with scope and expiry.
- **Open-ended deputies.** No expiry means a second owner nobody chose.
- **Forgetting protected direct escalation.** Otherwise a faulty Lead can hide its own faults.
- **Never reviewing.** A charter older than a quarter usually describes a company that no longer exists.
