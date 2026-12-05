# Skills and succession matrix

Executes route R10 (succession, continuity and knowledge transfer), with R01 (capacity gaps) and R05 (learning). Rows come from [role cards](ROLE_CARD.md); gaps feed learning plans, the [onboarding plan](ONBOARDING_PLAN.md) and, when a holder leaves, the [offboarding checklist](OFFBOARDING_CHECKLIST.md).

## Purpose

The matrix shows, for each capability and authority the business depends on, who can do it today, who is the named backup, and where the knowledge actually lives. Its main job in a small mixed team is to find single points of failure before they fail: one person who knows payroll, one human who can release payments, one agent that holds an accountable role on one vendor, or knowledge that exists only in someone's head or one agent's memory.

It is a planning tool about roles and capabilities, not a ranking of people. Skill levels describe what someone has demonstrated in their work, agreed with them, and are used to plan support and cover. They are never used as performance evidence or to compare individuals.

## When to use (and when not)

Use it:

- quarterly, as the R10 review;
- when someone gives notice, an agent is reassigned or retired, or a vendor changes terms or has an outage;
- when a new role card is approved (add its capabilities);
- before an owner's planned absence (with Executive's owner-unavailability card).

Do not use it:

- as a performance review or for any pay, promotion or selection decision about a person;
- to record health, personal circumstances or reasons for absence;
- to grant emergency cover. Emergency cover is a human decision recorded with expiry.

## Inputs and evidence

| Input | Where it usually lives | Minimum useful amount |
|---|---|---|
| Role register and role cards | People | All current roles |
| Reserved and authority roles (bank checker, incident commander, decision deputies) | Executive charter, Finance, IT | Current list |
| Demonstrated capability | Work records, review records, qualification records | Agreed with the holder |
| Where knowledge is recorded | Playbooks, runbooks, help centre, repositories | Links |
| Agent vendor and runtime | IT capability register | Per agent role |
| Planned absences and leavers | HR system (dates only) | Next quarter |

## Template

### 1. Header

| Field | Entry |
|---|---|
| Review ID, date | |
| Prepared by, reviewed with | |
| Previous review | |
| Scope | [whole business / function] |

### 2. Capability matrix

Levels: **0** cannot yet; **1** can with guidance; **2** can alone; **3** can alone and teach or review others. Levels are agreed with each person and come from demonstrated work. For agents, levels come from the qualification record.

| Capability or authority | Role ID | Accountable or reserved | Holder (level) | Backup (level) | Second backup | Knowledge recorded at | Vendor or runtime (agents) | Risk |
|---|---|---|---|---|---|---|---|---|

Risk rule:

- **Red:** no backup at level 2 or above; or the only record is one person's head or one agent's memory; or an accountable agent role with no named fallback on a different runtime or a human.
- **Amber:** backup exists but at level 1, or knowledge recorded but not tested by the backup in the last two quarters.
- **Green:** backup at level 2 or above, knowledge recorded and used by the backup in the last two quarters.

### 3. Single points of failure and actions

| # | Risk item | Why it matters | Action | Owner | Due | Status |
|---|---|---|---|---|---|---|

### 4. Succession for key roles

| Role | Ready now | Ready in 6 to 12 months | Development needed | Interim cover if vacant tomorrow (human decision) |
|---|---|---|---|---|

"Ready" names roles or opt-in development interest, not promises. Being named here is not a promotion and creates no entitlement.

### 5. Summary to Executive

Red items count, change since last review, the one decision needed (if any).

### 6. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

List each missing input, level not yet agreed, pending decision and open question here, with an owner.

## How an agent runs it

1. **Build rows** from the role register, reserved authorities and role card capabilities. Include authority roles held outside People (bank checker, incident commander, decision deputies).
2. **If prerequisites are missing.** If any of these is missing (the role register and role cards, the list of reserved and authority roles, agreed levels, knowledge locations, the IT capability register, or planned absence dates), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. A human level not yet agreed stays blank and is listed for the manager, never estimated. Never record or infer a person's health, circumstances or reasons for absence. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or evidence: a missing approval blocks use, not drafting.
3. **Pre-fill holders and knowledge locations** from records. Leave levels blank for humans; ask each manager to agree levels with the person.
4. **Pre-fill agent levels** from the latest qualification record and vendor from the IT capability register.
5. **Apply the risk rule** and list red and amber items with a proposed action.
6. **Check knowledge locations**: does the linked record exist, and has the backup used it recently? A link that does not exist is red.
7. **Check concentration**: any agent holding two or more roles, or one vendor behind every material reviewer, is flagged (CORE_RULES rule 11).
8. **Send the summary** to the people owner and Executive with one decision where needed.

**What the agent may do.** Build and maintain the matrix; pre-fill from records; apply the risk rule; test whether knowledge links exist; draft actions and the summary; track actions.

**What the agent may not do.** Set or change a human's level without the manager and person agreeing; name successors as a decision; assign emergency cover or deputies; use levels as performance evidence; record health, family or absence reasons; change agent role holders. Humans decide: managers with the person on levels; the people owner and Executive on succession and cover; the founder on deputies for reserved decisions.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every role in the register and every reserved authority has a row, or the rows left out are named with the reason and listed as a next action.
- [ ] Human levels are either agreed with the person or left blank and listed as a next action for the manager; agent levels cite a qualification record.
- [ ] Every row has a knowledge location that exists, or says none exists and is red.
- [ ] Risk follows the rule, not judgement.
- [ ] Every red item has an action, owner and due date.
- [ ] Accountable agent roles have a fallback on a different runtime or a human, or are red.
- [ ] Concentration of roles or vendors is flagged.
- [ ] No personal circumstances recorded.
- [ ] Succession entries are clearly not promises.
- [ ] Missing inputs, pending decisions and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] Every human level shown was agreed with the person by their manager.
- [ ] The matrix was reviewed with the people owner, and any succession, cover or deputy decision is recorded by the deciding human (the founder for deputies on reserved decisions), not by this matrix.

## Worked example

*Fictional example. Fernhill, its people, agents and all figures below are invented for illustration.*

**Review SSM-2026-Q4, 22 Dec 2026.** Prepared by the People Lead agent; reviewed with the founder and function leads. Previous review: none (first run). Every human level shown was agreed with the person by their manager in December; engineering rows are left out (see honest gap).

| Capability or authority | Role ID | Reserved | Holder (level) | Backup (level) | Knowledge at | Vendor | Risk |
|---|---|---|---|---|---|---|---|
| Payroll inputs and HR administration | ROLE-FO-01 | Inputs only | Finance and operations manager (3) | None | Payroll calendar in finance board; no written procedure | | **Red** |
| Bank checker and release | Finance (no role ID yet) | Reserved | Founder (3) | CTO (2) | Payment run checklist, used by the CTO in October 2026 | | Green |
| Incident commander | ROLE-IT-02 | Reserved | Engineering lead (3) | Customer success lead (1) | Incident runbook (draft) | | Amber |
| Guided import knowledge | ROLE-PR-02 | No | Head of Product (2) | Contractor until Feb 2027 (2) | Not yet written | | **Red** |
| Landlord partner demo | ROLE-GR-04 | No | Head of Growth (1, after leaver handover) | None | Recorded walkthrough, 16 Dec | | **Red** |
| Exception sweep | ROLE-EX-04 | No | Runtime B (2, PQR-2026-012) | Runtime A (2, PQR-2026-011; ran the sweep until 4 Dec), now reviewer; Executive Lead manual | Role card, sweep spec | Vendor 2 | Green |
| People Lead | ROLE-PC-01 | Prepares only | People Lead agent (2) | Founder manual process (1, not rehearsed) | This playbook; role register | Vendor 1 | Amber |
| Independent reviewer (all functions) | ROLE-XF-01 | Material reviews | Shared reviewer agent (2) | None | Review records | Vendor 3 | **Red** |
| Support and onboarding | ROLE-CX-03 | No | Two advisers (2, 3) | Customer success lead (2) | Help centre, macros | | Green |

Single points of failure and actions:

| # | Item | Action | Owner | Due | Status |
|---|---|---|---|---|---|
| 1 | Payroll inputs held by one person with no written procedure | Write the monthly payroll input procedure; train the founder as backup to level 1 and test in the February cut-off | Finance and operations manager | 31 Jan 2027 | OPEN |
| 2 | Guided import knowledge leaves with the contractor | Contractor deliverables include a handover guide and one recorded walkthrough (contractor checklist CE-2026-02) | Head of Product | 26 Feb 2027 | OPEN |
| 3 | One reviewer identity for all material reviews in every function, with no fallback if it is unavailable | Qualify a second reviewer identity, preferably on a fourth vendor; until then, if the reviewer is unavailable, material agent role decisions are held and the founder decides on raw source evidence (MASTER_PLAYBOOK small team rule) | People Lead agent to prepare; founder decides | 31 Mar 2027 | OPEN |
| 4 | Incident commander backup at level 1 | Customer success lead runs the next drill as commander with the engineering lead observing | Engineering lead | 28 Feb 2027 | OPEN |
| 5 | Landlord partner demo held by one person at level 1, with no backup | Head of Growth runs the demo from the walkthrough twice and teaches one inside sales colleague to level 2 | Head of Growth | 31 Mar 2027 | OPEN |

Succession (excerpt): Engineering lead: ready now, none; ready in 6 to 12 months, the senior engineer has said they are interested, development in incident command and planning; interim cover if vacant tomorrow, CTO (founder to confirm). Being named is not a promotion.

Summary to Executive: four red items, all with actions; one decision requested: approve budget to qualify a second-vendor reviewer (item 3), with Finance to confirm cost.

**Honest gap.** Human levels for engineering were not yet agreed with each person by the review date, so engineering rows were left out of this run and are due by 15 Jan 2027. The People Lead agent itself is an amber row: if its vendor is down, People work falls back to the founder's manual process, which has not been rehearsed.

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Agree engineering levels with each engineer | Engineering lead | Engineering rows in the matrix | OPEN (due 15 Jan 2027) |
| 2 | Confirm the CTO as interim cover for the engineering lead | Founder and CEO | Succession entry | OPEN |
| 3 | Approve budget to qualify a second-vendor reviewer | Executive, with Finance confirming cost | Item 3 | PENDING approval |
| 4 | Rehearse the founder's manual People process once | Founder and CEO, with the People Lead agent | People Lead row to green | OPEN |

## Common mistakes

- **A skills ranking in disguise.** Levels plan cover; they do not grade people.
- **Levels set without the person.** Agree them, with examples.
- **"It's in the wiki."** Check the link exists and the backup has used it.
- **Forgetting authority roles.** Bank checker, incident commander and decision deputies are single points too.
- **One vendor everywhere.** Independent review on the same vendor as the author is weaker than it looks.
- **Succession as promise.** Naming someone creates expectation; say plainly that it is not a promotion.
