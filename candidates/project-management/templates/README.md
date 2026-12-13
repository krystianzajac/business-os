# Project management templates

These templates are the working artefacts that execute the routes in `../ROUTES.md`. They implement the package's rules, risk classes and records (`../CORE_RULES.md`, `../MASTER_PLAYBOOK.md`, `../RECORDS.json`); they never grant authority. A filled template, an "approved" field or an agent's note is not approval: decisions take effect only through the authenticated answer of the rightful owner. Filled copies belong in the business's own board and workspace, never inside the installed package, and never as a second tracker beside the board.

## Task to template

Find the request, open that one template, and start. "Needs first" lists what the template expects; if any of it is missing, follow the template's "If prerequisites are missing" step (draft with labelled assumptions and list each gap as a next action with an owner) rather than producing the prerequisites unasked or waiting. Drafting never needs an approval; using, sending or publishing the output does.

| If the owner asks | Use | Needs first | Route |
|---|---|---|---|
| Start a new project: what is it, who owns it, when is it done? | [Project charter](PROJECT_CHARTER.md) | Executive objective; Finance estimate; acceptance owner | Intake/charter |
| When will it be finished, and what is on the critical path? | [Plan and milestone tracker](PLAN_AND_MILESTONE_TRACKER.md) | Charter; capacity reservations; dependency map | Plan/reserve (Monitor) |
| Are we taking on too much at once? Can this work start? | [Capacity and WIP board rules](CAPACITY_AND_WIP_BOARD_RULES.md) | Executive WIP limit; resource owners | Plan/reserve, Portfolio |
| What do we need from other teams, and by when? | [Dependency map across functions](DEPENDENCY_MAP.md) | Plan; function owners | Plan/reserve, Monitor/unblock |
| What could go wrong, what are we assuming, what is blocked? | [RAID log](RAID_LOG.md) | Charter; plan; dependency map | Monitor/unblock (all routes) |
| How is the project going this week? | [Weekly status report](WEEKLY_STATUS_REPORT.md) | Plan; RAID log; board; WIP rules | Monitor/unblock |
| We need to change scope, dates or budget | [Change request](CHANGE_REQUEST.md) | Charter; plan; decision log | Change/rebaseline |
| Record a project decision | [Project decision log](PROJECT_DECISION_LOG.md) | Executive decision log | All routes |
| Deliver to a customer or with a partner: what do they see, who do we call, who pays? | [Customer delivery pack](CUSTOMER_DELIVERY_PACK.md) | Charter; plan; signed contract; Operations O08 records | Customer delivery |
| The work is done: hand it over and close the project | [Closure and handover record](CLOSURE_AND_HANDOVER.md) | Charter; plan; RAID log; receiving owners | Accept/handover, Close/benefits |
| What did we learn, and what will we change? | [Lessons learned record](LESSONS_LEARNED.md) | Closure record; incidents; status history | Close/benefits, Incident/recover |

## How to use a template

Every template has the same sections: purpose; when to use (and when not); inputs and evidence; the template; how an agent runs it (including what the agent may and may not do alone, and who approves); quality checklist; worked example; common mistakes. Fill it from authoritative records (the board, functional systems, Finance, the Executive decision log), cite source and as-of for every date and figure, and mark each statement as evidence or assumption. Each quality checklist has two parts. **Draft quality** is what a first draft must pass; a field marked Unknown, with how and from whom the answer will be obtained, passes it, and an invented value never does. **Adoption gates** (approvals, independent review, acknowledgements, external actions and checks that need data the business has not yet supplied) stay open until the output is adopted, and nothing is used, sent or published while a gate is open. A draft is finished when draft quality passes, not when every field has text. The worked example in each template shows a draft that passes its own checklist: copy its patterns, not its figures.

Four lessons from programme evidence run through every template:

1. **Finished but unowned.** Finished work packages waited in draft because no one owned the next step. Every finished output names its next owner and due date, or is marked final (ADR-029). The status report, the closure record and the board rules all check for it.
2. **WIP far over its cap.** Work in progress is counted as owned work packages in an open state; Executive sets the limit and PM enforces it when work starts (ADR-028). Starting is the control point, not reporting.
3. **Review as a sequential bottleneck.** One reviewer for everything turns a plan into a queue. Review capacity is planned and counted like any other capacity, with a review queue limit.
4. **A status page that hid waiting.** Work waiting on another function was shown as in progress, so the page stayed green. Waiting is counted by where the next step sits, not by the board column, and RAG is computed from evidence (`WEEKLY_STATUS_REPORT.md`).

## Index

| Template | Route | Output | Depends on |
|---|---|---|---|
| [Project charter](PROJECT_CHARTER.md) | Intake/charter | Ratified charter and original baseline | Executive objective; Finance estimate; acceptance owner |
| [Plan and milestone tracker](PLAN_AND_MILESTONE_TRACKER.md) | Plan/reserve (Monitor) | Dependency graph, critical path, float, forecast against baseline | Charter; capacity reservations; dependency map |
| [Capacity and WIP board rules](CAPACITY_AND_WIP_BOARD_RULES.md) | Plan/reserve, Portfolio | Counting rules, start gate, reservations, review queue limit | Executive WIP limit; resource owners |
| [Dependency map across functions](DEPENDENCY_MAP.md) | Plan/reserve, Monitor/unblock | Cross-function dependencies with provider, receiver, need-by and acknowledgement | Plan; function owners |
| [RAID log](RAID_LOG.md) | Monitor/unblock (all routes) | Risks, assumptions, issues and dependency pointers with owner and due date | Charter; plan; dependency map |
| [Weekly status report](WEEKLY_STATUS_REPORT.md) | Monitor/unblock | Evidence-based RAG, waiting count, finished-but-unowned check, decisions needed | Plan; RAID; board; WIP rules |
| [Change request](CHANGE_REQUEST.md) | Change/rebaseline | Frozen change, impact, decision, new baseline revision with original preserved | Charter; plan; decision log |
| [Project decision log](PROJECT_DECISION_LOG.md) | All routes | Project-level decisions and pointers to Executive's register | Executive `DECISION_MEMO_AND_LOG.md` |
| [Customer delivery pack](CUSTOMER_DELIVERY_PACK.md) | Customer delivery | Start gates, role-based views, measures, customer report, emergency tree, delivery people ready | Charter; plan; contract; Operations O08 records |
| [Closure and handover record](CLOSURE_AND_HANDOVER.md) | Accept/handover, Close/benefits | Acceptance evidence, handover with next owner and due date or final, benefits window | Charter; plan; RAID; receiving owners |
| [Lessons learned record](LESSONS_LEARNED.md) | Close/benefits, Incident/recover | One lesson, smallest fix, owner, measure | Closure; incidents; status history |

Suggested order at installation: capacity and WIP board rules (they govern the existing board), project charter, plan and milestone tracker, dependency map, RAID log, then the weekly status report from the first week. Customer delivery pack, change request, decision log, closure and lessons are used on their triggers.

## Interfaces with Executive management

- The WIP limit, tolerances and portfolio priority come from Executive's strategic baseline and operating rhythm (`../../executive-management/templates/OPERATING_RHYTHM.md`). PM enforces them; it never changes them.
- Decisions beyond PM mandate go to Executive's one decision queue (`../../executive-management/templates/DECISION_MEMO_AND_LOG.md`). The project decision log points to those entries; it never copies or restates them.
- Project outcomes link to company key results (`../../executive-management/templates/QUARTERLY_OKRS.md`) by ID, counted once.
- The weekly status report is an input to Executive's Monday review, not a separate meeting.

## The worked example company (fictional)

All worked examples use **Fernhill**, the fictional UK trades scheduling software company from `../../../playbooks/gtm/TEMPLATES/README.md` and the Executive and Finance templates: 14 staff, about 900 paying customers, founder-led. Roles are named by title only: Founder and CEO, Head of Product, Head of Growth, Engineering lead, CTO, CX lead, Customer success lead, Finance and operations manager. Agents: a PM Lead agent (also planner in this small team), a shared independent reviewer agent (Devil's Advocate and verifier, separate identity), and the Coding and other functions' agents that execute work packages.

The main example is project **PRJ-2026-07 Guided onboarding**, which delivers the Product and Engineering contribution to company key result O2.KR1 (median days from sign-up to first scheduled job, 6 to 2): guided import live for 100% of new sign-ups by 31 January 2027. Its work packages are WP-135 guided import engine, WP-136 spreadsheet import templates, WP-137 help articles and macros, WP-138 onboarding email sequence and WP-139 staged rollout. Portfolio WIP limit 6 (BASE-2026.3); the Executive displacement decision DEC-2026-052 brought WIP from 8 to 6 on 30 November 2026. Fernhill, its people and every figure, date and record ID are invented for illustration.
