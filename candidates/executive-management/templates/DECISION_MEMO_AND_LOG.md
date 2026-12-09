# Decision memo and decision log

## Purpose

A decision memo turns a question into something a human owner can answer in minutes: the options (always including "do nothing"), a recommendation, cost, evidence, consequences, a deadline and who is eligible to decide. The decision log is the running register of those decisions and their answers. Together they implement route E05's single decision queue and route E01's decision rights (../ROUTES.md), and the decision record fields in ../CONTROL_AND_INTERFACES.md.

Two architecture decisions shape this template. ADR-026: Executive keeps the decision register, and each authority owner owns its own entries (Finance owns spend decisions, Legal owns resolutions, and so on). ADR-029: every finished output names its next owner and due date, or is explicitly marked final. A decision with no next owner is the commonest way approved work stalls.

A good memo makes the owner's job a choice, not research. A good log lets anyone, human or agent, find what was decided, by whom, under which authority, and what happens next.

## When to use (and when not)

Use a memo when:

- a decision is outside the Executive Lead's standing mandate (../MASTER_PLAYBOOK.md charter section);
- a displacement, risk acceptance, external report or role change needs a human answer;
- two functions disagree and the conflict ladder in ../CONTROL_AND_INTERFACES.md sends it upward;
- a decision near its deadline needs escalating.

Log every decision, including in-mandate decisions the Lead takes itself, so they can be audited.

Do not use it:

- for status updates. A memo with no question is noise in the queue;
- to re-open a decided pivot without new evidence (route E02);
- to split one trade-off into several small memos. One displacement covers every affected item;
- as authority. A logged answer is evidence of a decision; authority comes from the authenticated answer and the protected authority record.

## Inputs and evidence

| Input | Where it usually lives | Minimum useful amount |
|---|---|---|
| The question and who raised it | Exception sweep, escalation, Lead request | One sentence |
| Current strategic baseline revision | Baseline record | Revision ID |
| Affected work packages | PM board | IDs and owners |
| Cost and capacity evidence | Finance exposure, resource owners' confirmations | As-of dated |
| Eligible decider and quorum | Governance charter, authority record | Named human |
| Prior related decisions | Decision log | Linked IDs |
| DA findings for E2/E3 items | DA record | Findings and dispositions |

Every figure cites source, as-of and denominator. Unknown is written as unknown.

## Template

### Decision memo

| Field | Value |
|---|---|
| ID | [DEC-YYYY-NNN] |
| Entity | |
| Question (one sentence, answerable) | |
| Raised by / date | |
| Risk class | [E1, E2, E3] |
| Baseline revision compared against | [BASE-YYYY.N] |
| Affected items | [board IDs] |
| Eligible decider and quorum | [human role; co-signers] |
| Decision deadline and what holds if missed | [date; the affected action holds, the rest continues] |

**Options.**

| Option | What happens | Cost (money, capacity, owner time) | Main risk | Reversible? |
|---|---|---|---|---|
| A. Do nothing | | | | |
| B. | | | | |
| C. | | | | |

**Recommendation.** [Option, in two sentences, and the single strongest reason.]

**Evidence.** [Refs with as-of; mark any assumption.]

**Consequences if approved.** [Who must do what by when; displaced items.]

**DA challenge.** [Findings and how the recommendation responds, or "not required, E1".]

**Open decisions and next actions.** [Each missing prerequisite, pending approval or open question, with owner, what it unblocks and status (OPEN, PENDING approval, DONE); or "none open".]

**Answer** (filled only from the authenticated response):

| Field | Value |
|---|---|
| Decision | |
| Decided by (authenticated) | |
| Date / effective date | |
| Conditions | |
| Expiry or review date | |
| Next owner and due date, or FINAL | |
| Supersedes | |

### Decision log

One row per decision. Keep it in the existing decision queue; do not create a new database.

| ID | Date | Question | Class | Decider | Answer | Authority ref | Owner of entry | Next owner | Next due | Final? | Expiry or review | Supersedes | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

Status values: OPEN, AWAITING_ANSWER, DECIDED, HELD_EXPIRED, SUPERSEDED, CLOSED. "Owner of entry" follows ADR-026: the authority owner of that kind of decision, for example Finance for a reservation, Executive for priority.

## How an agent runs it

1. **Deduplicate.** Search the log for an open item on the same question across channels. One item per decision.
2. **If prerequisites are missing.** If any prerequisite is missing (an approved governance charter naming the eligible decider, the current baseline revision, authoritative evidence for a figure, or a Devil's Advocate for an E2 or E3 item), do not wait silently: draft with labelled assumptions or Unknown in its place, and list each missing prerequisite under "Open decisions and next actions" with the action, an owner and what it unblocks. If no Devil's Advocate is available, record your own challenge notes and list independent challenge as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval: a missing answer blocks the action, not the drafting.
3. **Check the mandate.** If the question is within the Lead's standing mandate and tolerance, decide it, log it with the authority reference and stop. Otherwise continue.
4. **Classify.** Recalculate the risk class on receipt; an aggregate takes the stricter class.
5. **Gather evidence read-only** from authoritative sources, with source, as-of and denominator.
6. **Write options.** Always include "do nothing". For displacement, list every affected item in one memo.
7. **Challenge.** For E2 and E3 items, send to the Devil's Advocate; record findings.
8. **Freeze and queue.** Freeze the memo and place it in the one decision queue with a deadline.
9. **Wait without blocking.** Continue unrelated safe work. At the deadline with no authenticated answer, set HELD_EXPIRED, hold the affected action and tell the owner once.
10. **Record the answer** only from an authenticated response that resolves to the decider. A relayed "yes" in chat is not an answer.
11. **Set the next step.** Fill next owner and due date, or mark FINAL with a reason (ADR-029). Put every resulting commitment on the PM board.
12. **Verify downstream.** At the next due date, check the effect happened; if not, it becomes an exception.
13. **What the agent may do alone.** Draft, deduplicate, gather evidence, queue, chase once, log, decide in-mandate items, set HELD_EXPIRED and assign next owners within existing owners.
14. **What the agent may not do alone.** Answer a reserved decision, treat silence as approval, edit an answer after it is recorded, change the eligible decider, or write an entry another authority owner owns.
15. **Decisions that stay with the human owner.** Every reserved decision in the charter, every displacement beyond mandate, and any reversal or supersession of a human decision.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] The question is one sentence that can be answered yes, no or with an option letter.
- [ ] "Do nothing" is an option with its real cost.
- [ ] Every figure has source, as-of and denominator, or is marked Unknown with how and from whom it will be obtained.
- [ ] Deadline and what holds if it passes are stated.
- [ ] The eligible decider matches the governance charter.
- [ ] Entry owner follows ADR-026.
- [ ] No duplicate open item exists for the same question.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] E2/E3 memos carry Devil's Advocate findings, closed or accepted by the decider.
- [ ] The answer cites an authenticated response, not a relay.
- [ ] Next owner and due date are set, or FINAL is stated with a reason.

## Worked example

*Fictional example. Fernhill and all roles, figures and references below are invented for illustration.*

### Decision memo DEC-2026-052

| Field | Value |
|---|---|
| ID | DEC-2026-052 |
| Entity | Fernhill Software Ltd (fictional) |
| Question | Which option (A, B or C) should bring portfolio WIP back to the limit of 6? |
| Raised by / date | Executive Lead agent, exception sweep, 30 Nov 2026 |
| Risk class | E3 (displacement beyond mandate: affects two objectives) |
| Baseline revision | BASE-2026.3 |
| Affected items | WP-112 onboarding checklist, WP-118 landlord bundle, WP-121 invoice export, WP-124 referral scheme, WP-127 mobile offline sync, WP-130 pricing page test, WP-131 support macros, WP-133 annual service reminders |
| Eligible decider and quorum | Founder and CEO (charter GC-2026.1, reserved decision); no co-signer needed |
| Deadline | 4 Dec 2026, 17:00. If missed: no new Now items start; the eight continue |

**Options.**

| Option | What happens | Cost | Main risk | Reversible? |
|---|---|---|---|---|
| A. Do nothing | WIP stays 8 | Median verified-output wait keeps rising (4.5 days, median of the 23 outputs verified in November, PM board, 30 Nov) | Engineering lead covers incident rota and two reviews; slips likely | Yes |
| B. Move WP-124 and WP-130 to Next | WIP 6 | Referral scheme starts January; no money cost | Head of Growth loses a Q4 test | Yes |
| C. Move WP-133 and WP-131 to Next | WIP 6 | Service reminders delayed; no money cost | Assumption A3 (reminders protect revenue; GTM evidence register) stays untested | Yes |

**Recommendation.** Option B. Both items serve O1, which already has two other Now items; option C delays O2 work that the Q1 draft depends on.

**Evidence.** PM board WIP count 8 against limit 6, 30 Nov 2026; output wait as in option A; WP-130 progress two of five steps (PM board, 30 Nov 2026).

**Consequences if approved.** Head of Growth re-plans WP-124 and WP-130 for January by 9 December 2026; the PM board moves both to Next the same day.

**DA challenge.** "Is WP-130 already 80% done?" Checked: two of five steps complete (board, 30 Nov). Finding closed.

**Open decisions and next actions.** None open: answered and next owner set.

**Answer** (from the authenticated response):

| Field | Value |
|---|---|
| Decision | Option B |
| Decided by (authenticated) | Founder and CEO, in the decision queue at the weekly review |
| Date / effective date | 30 Nov 2026 / immediately |
| Conditions | None |
| Expiry or review date | Reviewed at the January 2027 QBR |
| Next owner and due date, or FINAL | Head of Growth, re-plan WP-124 and WP-130 for January, due 9 Dec 2026 |
| Supersedes | None |

### Decision log (extract)

| ID | Date | Question | Class | Decider | Answer | Authority ref | Owner of entry | Next owner | Next due | Final? | Expiry or review | Supersedes | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| DEC-2026-041 | 3 Nov 2026 | Build multi-depot routing in 2027 H1? | E3 | Founder | No | AUTH-014 | Executive | none | none | FINAL: revisit only on new evidence | Review at 2027 H2 planning | None | DECIDED |
| DEC-2026-049 | 24 Nov 2026 | Swap WP-131 and WP-133 order within O2 | E1 | Executive Lead | Swapped | AUTH-014 mandate | Executive | Customer success lead | 1 Dec 2026 | No | None | None | CLOSED |
| DEC-2026-050 | 25 Nov 2026 | Reserve £6,000 for onboarding contractor | E3 | Finance manager and Founder | Approved, FIN-RES-022 | Finance policy FP-03 | Finance | Head of Product | 15 Dec 2026 | No | Expires 31 Mar 2027 | None | DECIDED |
| DEC-2026-052 | 30 Nov 2026 | Return WIP to 6 | E3 | Founder | Option B | AUTH-014 | Executive | Head of Growth | 9 Dec 2026 | No | January 2027 QBR | None | DECIDED |

Honest gap: DEC-2026-050 was approved by email before the log existed; it was recorded from the email as "relay, authenticated copy requested" and moved to DECIDED only when the Finance manager and the founder both confirmed in the queue on 2 Dec 2026.

## Common mistakes

- **A memo without a question.** If the owner cannot answer it, it is a report.
- **Leaving out "do nothing".** Without it the owner cannot see the cost of acting.
- **Piecemeal displacement.** Three small memos hide one big trade-off.
- **Silence as consent.** An expired deadline holds the action; it never approves it.
- **No next owner.** Decided work then waits in drafts (ADR-029).
- **Executive writing Finance's entries.** Each authority owner owns its entries (ADR-026).
- **Editing answers after the fact.** Supersede with a new entry; keep history.
