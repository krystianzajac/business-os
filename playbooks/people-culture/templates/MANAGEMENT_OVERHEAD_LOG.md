# Management overhead log

Measures management overhead as human minutes per role per week, shown in Mission Control, for route R03 (agent performance management) and R01 (role design). Feeds the "agent role fit" measure in MASTER_PLAYBOOK's scorecard, the context section of the [agent qualification record](AGENT_QUALIFICATION_RECORD.md) and the overhead budget on each [role card](ROLE_CARD.md).

## Purpose

An agent role that delivers good output but needs an hour of a founder's time every day may cost more than it saves. The scarce resource in a small business is usually human attention, especially the owner's. This log records how many human minutes each agent role takes per week, what kind of minutes they are, and how many accepted outcomes the role delivered, so the business can see whether an agent role is getting cheaper to run, which roles need redesign, and whether a reassignment actually helped.

The log measures the cost of supervising **agent roles**. It is not a timesheet and it is not about the humans who fill it in. Minutes are recorded by the humans themselves, from their own diary or calendar tags; no tool monitors anyone to produce them, and the figures are never used as evidence about the human who recorded them. Human-held roles are not logged here: time a manager spends with a person is management, not overhead to be minimised.

## When to use (and when not)

Use it:

- every week for every agent role in the role register, from the role's first shadow week;
- during qualification and evaluation periods (the weekly totals are context in the qualification record);
- before and after a role change, to see whether it reduced the load;
- in the monthly capacity review and the quarterly business review.

Do not use it:

- for human roles or to measure any person's productivity;
- as the only evidence for a role decision. Overhead is context alongside the frozen criteria, unless the role card made it a criterion before the period started;
- to compare vendors on a single week. Use trends over at least four weeks.

## Inputs and evidence

| Input | Where it usually lives | Minimum useful amount |
|---|---|---|
| Agent roles and their overhead budgets | Role register, role cards | All agent roles |
| Human minutes by role and category | Each human's own diary or calendar tags, entered weekly | Weekly total per role |
| Decision queue items per role | Decision queue | Count per week |
| Accepted outcomes per role | Task board | Count per week, by the role's definition of accepted |
| Role changes and incidents | Role register, incident record | Dates |

## Template

### 1. Categories

| Category | Counts | Does not count |
|---|---|---|
| Planned review and decision | Reading prepared items, deciding queued decisions, scheduled reviews of the role's output | Doing your own reserved job (for example releasing a payment as bank checker) |
| Unplanned interruption | Unscheduled questions, chasing a missing output, clarifying an unclear handoff, starting a session because the agent cannot wake itself | Questions the role card says the agent must ask |
| Rework | Correcting or redoing the agent's output, undoing an action | Changes because the requirement changed |
| Setup and change | Onboarding, qualification, configuration, briefing a reviewer | Routine running once live |

### 2. Weekly log

| Week starting | Role ID | Holder | Planned | Interruption | Rework | Setup | Total minutes | Accepted outcomes | Minutes per accepted outcome | Budget (role card) | Source | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|

Formulas (spreadsheet): `Total = SUM(Planned:Setup)`; `Minutes per accepted outcome = IF(Accepted=0,"n/a",Total/Accepted)`; `Over budget = IF(Total-Setup>Budget,"OVER","OK")` (setup excluded from the budget check because it is one-off). Four-week trend: `AVERAGE` of the last four totals per role.

### 3. Monthly view (to Mission Control and the scorecard)

| Role ID | Four-week average total | Four-week average excluding setup | Trend | Minutes per accepted outcome | Over budget weeks | Action |
|---|---|---|---|---|---|---|

### 4. Recording rules

- Each human records their own minutes weekly, by role and category. Rounded to 5 minutes is fine. Label figures "self-reported".
- Missing entries are "not recorded", never zero.
- A role with zero accepted outcomes shows "n/a" per outcome, and the total still counts.
- Interruptions or rework caused by a platform limit (for example a connector that reads only part of a list, so that a human checks the rest) are noted, because they point to a fit finding, not an execution shortfall.

### 5. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

List each missing entry, missing budget, pending decision and open question here, with an owner.

## How an agent runs it

1. **Send one weekly prompt** to each human who works with agent roles: a short form listing their agent roles and the four categories. No reminders beyond one follow-up.
2. **If prerequisites are missing.** If any of these is missing (the list of agent roles and their overhead budgets, a human's weekly entry, accepted outcome counts from the board, or role change dates), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. A missing entry is "not recorded", never zero and never estimated from calendars or activity; a missing budget is Unknown and goes to the role owner. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or evidence: a missing approval blocks use, not drafting.
3. **Add counts from records:** decision queue items and accepted outcomes per role from the board.
4. **Compute** totals, per-outcome figures, budget checks and four-week trends.
5. **Flag** roles over budget for two consecutive weeks, rising trends, and interruptions or rework that suggest a platform limit.
6. **Publish** the monthly view to Mission Control and the scorecard, labelled self-reported.
7. **Feed** weekly totals into the context section of open qualification records.

**What the agent may do.** Prompt for entries; add counts from records; compute and flag; publish the aggregate view; feed qualification context; propose redesign options for over-budget roles.

**What the agent may not do.** Estimate or infer a human's minutes from calendars, messages, logins or any monitoring; record minutes on anyone's behalf; report figures about the humans who recorded them; use the log about human roles; turn a high overhead figure into a role decision. Humans decide: the role owner on redesign; the role owner (founder for accountable roles) on any reassignment, using the qualification record.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every agent role in the register has a row for the week, or "not recorded"; an excerpt says which roles it leaves out.
- [ ] Minutes come from the humans' own entries, labelled self-reported.
- [ ] Categories follow the definitions; reserved work is not counted as overhead.
- [ ] Accepted outcomes come from the board's definition, not the agent's claim.
- [ ] Totals, per-outcome figures and the budget check follow the formulas, and the budget check excludes setup.
- [ ] Trends use at least four weeks.
- [ ] No human role and no individual human productivity figure appears.
- [ ] Platform-limit interruptions and rework are noted.
- [ ] Missing entries, pending decisions and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] The monthly view is published to Mission Control and the scorecard only as the aggregate, labelled self-reported.
- [ ] Any redesign or reassignment the log prompts is decided by the role owner (the founder for accountable roles), using the qualification record, never by the log alone.

## Worked example

*Fictional example. Fernhill, its agents and all figures below are invented for illustration. Minutes are self-reported by the humans named by title.*

| Week | Role ID | Holder | Planned | Interrupt | Rework | Setup | Total | Accepted | Per outcome | Budget | Source and note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 23 Nov | ROLE-EX-01 | Executive Lead agent | 95 | 30 | 10 | 0 | 135 | 6 | 22.5 | 120 | Founder |
| 23 Nov | ROLE-EX-04 | Runtime A | 10 | 5 | 30 | 0 | 45 | 3 | 15.0 | 10 | Finance and operations manager; long lists checked again by hand (platform limit) |
| 23 Nov | ROLE-PC-01 | People Lead agent | 35 | 10 | 20 | 0 | 65 | 3 | 21.7 | 60 | Founder, late entry; rework on a role card draft |
| 23 Nov | ROLE-CX-01 | CX Lead agent | 60 | 45 | 20 | 0 | 125 | 9 | 13.9 | 120 | CX lead, late entry |
| 23 Nov | ROLE-XF-01 | Shared reviewer agent | Not recorded | | | | Not recorded | 7 | n/a | Unknown | No entry; follow-up sent; budget not yet set on the role card |
| 30 Nov | ROLE-EX-01 | Executive Lead agent | 90 | 25 | 10 | 0 | 125 | 6 | 20.8 | 120 | Founder; DEC-2026-052 week |
| 30 Nov | ROLE-EX-04 | Runtime A, Runtime B shadow | 10 | 5 | 25 | 28 | 68 | 4 | 17.0 | 10 | Finance and operations manager; setup: reading Runtime B shadow reports |
| 30 Nov | ROLE-PC-01 | People Lead agent | 40 | 10 | 15 | 0 | 65 | 4 | 16.3 | 60 | Founder |
| 30 Nov | ROLE-CX-01 | CX Lead agent | 60 | 40 | 20 | 0 | 120 | 9 | 13.3 | 120 | CX lead |
| 30 Nov | ROLE-XF-01 | Shared reviewer agent | Not recorded | | | | Not recorded | 6 | n/a | Unknown | No entry after one follow-up |
| 7 Dec | ROLE-EX-04 | Runtime B | 10 | 2 | 4 | 18 | 34 | 5 | 6.8 | 10 | First live week; setup is onboarding checks |

Formula check, ROLE-EX-04 on 7 Dec: Total minus setup is 16, against a budget of 10: OVER, as expected in a first live week; review again after four weeks. Runtime A's weeks were over budget because a human had to check the long lists again, which the log notes as a platform limit, consistent with PQR-2026-011.

Excerpt: People, Executive, CX and shared reviewer roles; other functions' agent rows are omitted here. For the week of 7 Dec only ROLE-EX-04 is shown.

**Monthly view, November (the four weeks starting 9 Nov to 30 Nov; the last two shown above).**

| Role | Four-week average | Excluding setup | Trend | Per outcome | Over-budget weeks | Action |
|---|---|---|---|---|---|---|
| Executive Lead agent | 132 | 132 | Flat | 21.5 | 4 of 4 | Founder to try a single daily decision batch (proposal from the Executive Lead) |
| Daily figures check | 51 | 44 | Flat until the change; Runtime B live from 9 Dec | 17.0 | 4 of 4 | Reassigned (RAR-2026-007); recheck in January |
| People Lead agent | 70 | 70 | Falling | 19.5 | 3 of 4 | Rework fell after role card examples were added |
| CX Lead agent | 124 | 124 | Flat | 13.8 | 2 of 4 | Interruptions mostly remedy questions: propose a clearer remedy table |
| Shared reviewer | Not recorded | Not recorded | n/a | n/a | n/a | Set an overhead budget and ask reviewers of its output to log time |

Shown in Mission Control as "human minutes per agent role per week (self-reported)". The ROLE-EX-01 figures and the owner-time figure in Executive's board update come from the same self-reported diary and agree.

**Honest gap.** The figures depend on humans remembering to log. Two entries in the week of 23 Nov were reconstructed from memory on the Monday; they are kept but marked "late entry". No figure here should be compared across functions without the same categories applied.

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Set an overhead budget on the shared reviewer role card | Founder and CEO, as role owner | Budget check for ROLE-XF-01 | OPEN |
| 2 | Decide whether to try a single daily decision batch for ROLE-EX-01 | Founder and CEO | Executive Lead overhead | OPEN |
| 3 | Recheck ROLE-EX-04 after four live weeks | People Lead agent prepares; founder decides | Daily figures check budget | OPEN (January 2027) |

## Common mistakes

- **Monitoring humans to get minutes.** The log is self-reported; anything else is surveillance.
- **Counting reserved work as overhead.** Releasing a payment is the human's own job.
- **Zero for missing.** Missing is "not recorded".
- **One-week judgements.** Look at four-week trends.
- **Ignoring setup.** Exclude it from the budget check, but keep it visible: it is a real cost of a change.
- **Using overhead alone to decide.** It is context unless frozen as a criterion before the period.
