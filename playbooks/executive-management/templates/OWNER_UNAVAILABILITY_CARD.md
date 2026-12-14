# Owner-unavailability delegation card

## Purpose

When the human executive owner is on leave, ill, travelling without signal or otherwise unreachable, the business must keep moving without anyone, human or agent, quietly assuming the owner's authority. The owner-unavailability card is a short, signed record that names one human deputy, says exactly which reserved decisions they may take, which they may not, for how long, and what happens to everything else. It implements route E09 (../ROUTES.md) and one rule: reserved decisions may have a scoped, expiring, named deputy.

A good card is narrow, dated and boring. Anyone reading it, including the Executive Lead agent, can tell in under a minute whether a given decision may go to the deputy, must wait for the owner, or may proceed as pre-authorised safe containment.

The card describes a delegation; it does not create one. The delegation takes effect only when the owner has authenticated it and IT has recorded it in the protected authority record. An agent cannot write, extend or widen a card.

## When to use (and when not)

Use it when:

- the owner plans leave or travel of more than two business days;
- the owner is unexpectedly unreachable and a standing card was approved in advance for that case;
- a decision deadline will fall inside a known absence;
- the quarterly drill in ../DEPLOYMENT.md rehearses "owner unavailable".

Do not use it:

- to make an agent the deputy. Deputies are named humans (../MASTER_PLAYBOOK.md roles);
- as a general second signature or a permanent co-owner. That is a charter change (GOVERNANCE_CHARTER.md);
- to hand over incident command. The named incident commander and deputy handle incidents (common §5); this card covers reserved decisions;
- to move protected Finance, Legal, Quality, Security or People authority. Those stay with their own delegated holders.

## Inputs and evidence

| Input | Where it usually lives | Minimum useful amount |
|---|---|---|
| Dates of absence and contactability | Owner's calendar, owner note | Start, end, emergency contact window |
| Governance charter, reserved decisions and deputy column | GOVERNANCE_CHARTER.md revision | Current revision |
| Open decisions with deadlines in the window | Decision log | All OPEN and AWAITING_ANSWER items |
| Planned board, investor or regulator outputs in the window | OPERATING_RHYTHM.md calendar | Dates |
| Deputy's acceptance and conflicts of interest | Deputy's written reply | Signed acceptance |
| Pre-authorised safe containment actions | Incident policy, IT runbook | Named list |
| Current authority record | Protected authority record | Revision |

## Template

### Card

| Field | Value |
|---|---|
| Card ID | [OUC-YYYY-NN] |
| Entity | |
| Owner | [role] |
| Deputy (named human) | [role] |
| Absence window | [start date and time] to [end date and time] |
| Expiry | [no later than the end of the window plus one business day] |
| Authority record entry | [AUTH-NNN, protected] |
| Owner contactable? | [never / emergency only via (channel) / daily at (time)] |
| Charter revision | [GC-YYYY.N] |

### Scope: the deputy may decide

| Reserved decision | Limit | Must inform | Recorded in |
|---|---|---|---|
| | | | Decision log |

### Excluded: waits for the owner

| Reserved decision | Why excluded | If it cannot wait |
|---|---|---|
| | | [escalate to (named human, for example board chair), or hold] |

### Open decisions inside the window

| Decision ID | Deadline | Route (deputy / wait / re-dated) | Agreed by owner before leaving? |
|---|---|---|---|

### Pre-authorised safe containment

Actions anyone authorised may take without waiting, because they reduce harm and are reversible: [for example pause a campaign, stop an agent, hold a release, freeze a supplier payment pending Finance].

### Conflicts of interest

[Any decision where the deputy has a personal interest, and who decides that instead.]

### Return handover

| Item | Detail |
|---|---|
| Decisions the deputy took | [IDs] |
| Items held | [IDs] |
| Review by owner within | [business days] |
| Card closed | [date, by owner] |

### Signatures

Owner authenticated: [date, channel]. Deputy accepted: [date]. IT recorded in authority record: [date, AUTH ref]. Devil's Advocate findings: [reference and disposition].

### Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. **Spot the absence early.** From the calendar and cadence, flag absences of more than two business days at least ten business days ahead, as one item in the decision queue.
2. **If prerequisites are missing.** If any of these is missing (confirmed absence dates, the owner's contactability, a charter deputy column, the deputy's acceptance and conflicts, the pre-authorised containment list or the current authority record revision), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the card, with the action, an owner and what it unblocks. Never assume a deputy: without a charter deputy column, the default option is "no deputy, items wait or are re-dated". If no independent reviewer is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval: a missing approval blocks use, not drafting, and a card with any gate open gives the deputy no authority.
3. **Pull the open items.** List every decision with a deadline in the window and every planned external output.
4. **Draft the card** from the governance charter's deputy column. Propose scope no wider than the charter allows; if the charter has no deputy column, propose "no deputy, items wait or are re-dated" as the default option.
5. **Propose routes for open items.** For each, recommend deputy, wait or re-date, with consequence.
6. **Challenge.** Send to the Devil's Advocate: could any scope line be read wider than intended; is any excluded decision likely to arrive?
7. **Queue one decision** for the owner: approve the card as drafted, approve with changes, or no delegation.
8. **After approval.** Confirm the deputy's acceptance and IT's authority record entry. Until both exist, the card is not in force; treat the deputy as having no extra authority.
9. **During the window.** Route in-scope items to the deputy; hold excluded items; continue safe work. Check expiry and revocation at every use.
10. **At expiry.** The card stops on its own date. Never extend it without a new authenticated owner decision.
11. **On return.** Prepare the return handover: decisions taken, items held, anything urgent. The owner reviews and closes the card.
12. **What the agent may do alone.** Flag the absence, draft the card, list and route items, chase acceptance, hold out-of-scope items, prepare the return handover.
13. **What the agent may not do alone.** Name or change the deputy, widen scope, extend expiry, accept a relayed "the owner said yes", act as deputy itself, or decide any reserved item because nobody answered.
14. **Decisions that stay with the human owner.** Whether to delegate at all, the deputy, the scope, the exclusions, the expiry and the routing of open items. Revoking the card early is also the owner's (or IT's on the owner's instruction).

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] The deputy is a named human role, not an agent.
- [ ] Scope is a list of specific reserved decisions with limits, not "everything urgent".
- [ ] Exclusions are listed, including strategy, budget envelope, human roles and entity matters unless the charter explicitly allows.
- [ ] Expiry is a fixed date no later than end of window plus one business day.
- [ ] The authority record field holds IT's reference or is marked PENDING; the agent never fills it in.
- [ ] Every open decision in the window has a proposed route.
- [ ] Safe containment actions are listed and reversible.
- [ ] Conflicts of interest are addressed.
- [ ] A return handover with a review deadline is defined.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] Devil's Advocate findings are recorded and closed or accepted by the owner.
- [ ] The owner has authenticated the card, including the routes for open decisions.
- [ ] The deputy has accepted in writing and declared conflicts.
- [ ] IT has written the authority record entry, and its reference is on the card.
- [ ] On return, the owner has reviewed the deputy's decisions and closed the card.

## Worked example

*Fictional example. Fernhill and all roles, dates and references below are invented for illustration.*

| Field | Value |
|---|---|
| Card ID | OUC-2027-01 |
| Entity | Fernhill Software Ltd (fictional) |
| Owner | Founder and CEO |
| Deputy | Head of Product |
| Absence window | 15 Feb 2027 08:00 to 26 Feb 2027 18:00 |
| Expiry | 1 Mar 2027 18:00 |
| Authority record entry | AUTH-019 |
| Owner contactable? | Emergency only, by phone call from the deputy or the non-executive chair |
| Charter revision | GC-2026.1 |

### Scope: the deputy may decide

| Reserved decision | Limit | Must inform | Recorded in |
|---|---|---|---|
| Displacement within approved Q1 objectives | Within O1 to O3; no new objective | Founder on return | Decision log |
| Risk acceptance above Lead tolerance | Low impact only; 30-day expiry | Founder on return; Finance manager if cash-related | Decision log, RSK register |
| Monthly investor update sign-off | February update only; Verifier PASS required | Founder before sending, by message (no reply needed) | Decision log |

### Excluded: waits for the owner

| Reserved decision | Why excluded | If it cannot wait |
|---|---|---|
| Strategy, pivots, objectives | Founder only under charter | Hold |
| Budget envelope, risk appetite | Board-level | Hold; chair may convene |
| Accountable roles (human or agent), employment | People and founder | Hold |
| Entity resolutions | Board and solicitor | Chair |
| Board pack sign-off | Founder only | Re-dated to 3 Mar 2027 |

### Open decisions inside the window

| Decision ID | Deadline | Route | Agreed before leaving? |
|---|---|---|---|
| DEC-2027-008 onboarding contractor extension | 19 Feb | Re-dated to 2 Mar; Finance reservation FIN-RES-022 runs to 5 Mar | Yes |
| DEC-2027-011 pause pricing page test if trial-to-paid drops below 24% | 22 Feb | Deputy (within O1) | Yes |

### Pre-authorised safe containment

Pause any paid campaign; stop or revoke any agent (IT); hold a release (Engineering lead); hold a customer communication. All reversible, all logged.

### Conflicts of interest

DEC-2027-011 affects a test the Head of Product designed. The DA reviews the deputy's decision within one business day; if the DA disagrees, the item holds until 1 Mar.

### Signatures

Owner authenticated in the decision queue: 1 Feb 2027. Deputy accepted in writing, no conflicts beyond DEC-2027-011: 2 Feb 2027. IT recorded AUTH-019: 3 Feb 2027. Devil's Advocate review DA-2027-004: the risk acceptance line was limited to low impact with a 30-day expiry; closed.

### Return handover (completed)

| Item | Detail |
|---|---|
| Decisions the deputy took | DEC-2027-011 (test continued; trial-to-paid 27%, analytics, 21 Feb; DA reviewed 22 Feb, agreed); DEC-2027-013 (February investor update signed off after Verifier PASS, 25 Feb) |
| Items held | None; DEC-2027-008 was re-dated before the window, as agreed |
| Review by owner within | 2 business days of return |
| Card closed | 2 Mar 2027, by the founder after reviewing both decisions |

Honest gap: the February investor update went out a day late because the Verifier's frozen source export was delayed; recorded as a lesson for route E10.

Open decisions and next actions: none open; the card is closed and the lesson is owned by the Executive Lead under route E10.

## Common mistakes

- **"Deputy has full authority while I'm away."** That is a second owner, not a deputy.
- **No expiry, or "until I'm back".** Delays and forgotten cards outlive the absence.
- **An agent filling the gap** because the deputy was slow. Reserved decisions wait.
- **Forgetting decisions already in the queue** whose deadlines fall inside the window.
- **The card on a wiki page but not in the authority record.** Then it has no force.
- **Mixing incident command into the card.** Incidents have their own commander and deputy.
- **No return review.** The owner should see every decision taken in their name.
