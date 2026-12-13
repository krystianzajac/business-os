# Weekly status report

Executes the Monitor/unblock route in `../ROUTES.md` and feeds Executive's Monday portfolio review (`../../executive-management/templates/OPERATING_RHYTHM.md`). Reads [PLAN_AND_MILESTONE_TRACKER.md](PLAN_AND_MILESTONE_TRACKER.md), [RAID_LOG.md](RAID_LOG.md), [DEPENDENCY_MAP.md](DEPENDENCY_MAP.md) and the counts from [CAPACITY_AND_WIP_BOARD_RULES.md](CAPACITY_AND_WIP_BOARD_RULES.md). Decisions it needs go to [PROJECT_DECISION_LOG.md](PROJECT_DECISION_LOG.md) or Executive's queue.

## Purpose

The status report tells the sponsor and Executive, in one page, whether the project will deliver its accepted outcome by the current approved baseline, what is in the way, and what decision is needed from them. Its colour is **computed from evidence by a fixed rule**, not chosen. It also reports the two things programme evidence shows status pages hide: work that is waiting on someone else, and finished work that nobody owns the next step of.

A green status means "on evidence, this will land". It never means "nobody has told me otherwise". Unknown is not green (`../CORE_RULES.md` rule 2), and nobody can improve a computed colour by commentary. They can add context, or make it worse.

## When to use (and when not)

Use it:

- weekly for every RATIFIED project, issued before Executive's weekly review;
- on demand when the sponsor asks, using the same rule;
- as the portfolio roll-up: one line per project with its computed colour.

Do not use it:

- as a meeting. It is a written input; the meeting decides only what the report asks it to decide;
- for detailed task lists. Link to the board;
- externally. Customer or investor updates go through their owners' routes, with their approvals;
- to report a function's BAU health. That is the function's scorecard.

## Inputs and evidence

| Input | Where it usually lives | Minimum useful amount |
|---|---|---|
| Milestone tracker | Plan tracker | Current revision, as-of within 2 business days |
| Critical path and float | Plan tracker | Current revision |
| RAID entries | RAID log | All OPEN, ESCALATED |
| Dependencies | Dependency map | All not MET |
| WIP, waiting, review queue, finished-but-unowned counts | Board, WIP rules | As of report date |
| Decisions pending | Project and Executive decision logs | Open items with deadlines |
| Holds | Quality hold record | Current state |

## Template

### 1. RAG rule (computed; worst condition wins)

**UNKNOWN (grey)** if any of:

- critical-path forecast evidence is older than 7 days, or missing;
- a critical-path step has no owner;
- the hold source for any affected step is stale, missing or conflicting.

**RED** if any of:

- a committed milestone's forecast is later than the current approved baseline by more than the tolerance, with no in-mandate recovery that brings it back;
- a required decision has passed its deadline (HELD_EXPIRED);
- a protected hold or incident blocks a critical-path step;
- a critical-path dependency is REJECTED or BLOCKED with no alternative;
- a RAID entry with impact 4 is OPEN with no agreed response.

**AMBER** if any of:

- any committed milestone's forecast is later than the current approved baseline, but within tolerance or with an in-mandate recovery adopted;
- any finished output (verified or delivered) has had no next owner and due date, and is not marked final, for more than 1 business day;
- any work package or dependency has been waiting (next step with someone other than its execution owner) for longer than 3 business days past its need-by or SLA;
- open WIP for the teams this project uses is over the Executive limit, or a named reviewer is over their review queue limit;
- a critical-path capacity reservation is conditional within 10 business days of need, or expires before use;
- forecast confidence on the end milestone is LOW.

**GREEN** only if none of the above holds.

Overrides: a human may set a worse colour with a reason. No one may set a better colour than the rule computes; to change the colour, change the evidence (deliver, decide, re-plan through a change request).

### 2. Report

| Field | Value |
|---|---|
| Project and week ending | |
| Computed status | [GREEN, AMBER, RED, UNKNOWN] and the rule lines that set it |
| Previous week | |
| Current approved baseline | [BL ID]; original [BL ID] |
| Report as-of and plan revision | |

**Milestones.**

| Milestone | Original baseline | Current baseline | Forecast | Variance | Confidence |
|---|---|---|---|---|---|

**Waiting and ownership.**

| Measure | This week | Last week | Rule threshold |
|---|---|---|---|
| Packages and dependencies waiting (next step not with execution owner) | | | |
| Of which waiting on another function | | | |
| Oldest wait (business days) | | | 3 past need-by or SLA |
| Finished but unowned (no next owner, not final) | | | 0 after 1 business day |
| Open WIP / limit (teams used) | | | Executive limit |
| Review queue / limit (each named reviewer) | | | Function limit |

**What changed this week** (evidence only, three lines or fewer).

**Top risks and issues** (from RAID, rating 9 or above, or on critical path).

**Decisions needed** (one line each: question, decider, deadline, effect of delay, link).

**Next week** (what will be evidenced by next report).

**Open decisions and next actions** (missing sources or prerequisites, pending approvals and open questions about the report itself: owner, what it unblocks, status OPEN, PENDING approval, DONE).

**Distribution** (internal recipients only).

### 3. Portfolio roll-up line

| Project | Status | Driving rule | End milestone variance | Waiting | Unowned | Decision needed |
|---|---|---|---|---|---|---|

## How an agent runs it

1. **Refresh sources** first: plan revision, RAID, dependency map, board counts, decision logs and holds. Record as-of for each.
2. **If prerequisites are missing.** If any of these is missing (a current plan revision, the RAID log, the dependency map, board counts, the decision logs, the hold record, or the tolerances and thresholds Executive sets at installation), do not wait silently: proceed with labelled assumptions in their place (use the template's default thresholds, marked as defaults; missing critical-path evidence makes the colour UNKNOWN, never green), and list each missing prerequisite under "Open decisions and next actions", with the action, an owner and what it unblocks. If no independent reviewer is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval: a missing approval blocks use, not drafting.
3. **Compute the colour** by applying the rule line by line. Record every line that fires.
4. **Fill the waiting table** from the "next step with" field and the dependency map, not from board columns.
5. **Run the finished-but-unowned check.** For each verified or delivered output without a next owner and due date and not marked final, name a next owner from existing owners within mandate, or list it under decisions needed.
6. **Write the narrative** in three lines or fewer, from evidence. No adjectives that the evidence does not support.
7. **List decisions needed**, each already in the project decision log or Executive's queue, with deadline and effect of delay.
8. **Issue** to the sponsor and the Executive Lead before the weekly review. Add the roll-up line to the portfolio view.
9. **What the agent may do alone.** Gather evidence, compute and publish the colour internally, name next owners within mandate, queue decisions, set a worse colour with a reason.
10. **What the agent may not do alone.** Set a better colour than computed; omit a firing rule line; send the report outside the company; change tolerances or thresholds; describe a forecast as a commitment.
11. **Decisions that stay with humans.** Tolerances and thresholds (Executive, at installation); every decision the report asks for (sponsor or Executive).

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] The colour follows the rule, and every firing line is listed.
- [ ] Every source has an as-of; critical-path evidence is no older than 7 days, or the colour is UNKNOWN.
- [ ] Original baseline, current baseline and forecast are shown for every milestone, and confidence follows the plan tracker's definitions.
- [ ] Waiting is counted by where the next step sits, including other functions, in business days.
- [ ] The finished-but-unowned count is present, and each item is resolved or queued.
- [ ] WIP and review queue are shown against their limits.
- [ ] Every decision needed has decider, deadline and effect of delay, and is in a decision log.
- [ ] No colour was improved by commentary.
- [ ] Tolerances and thresholds not yet set by Executive are marked as defaults.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] Distribution is internal only: the sponsor and the Executive Lead, and the portfolio view.
- [ ] Tolerances and thresholds are the ones Executive set at installation, not template defaults.

## Worked example

*Fictional example. Fernhill and all roles, figures, dates and references below are invented for illustration.*

### Report, PRJ-2026-07 Guided onboarding, week ending 27 Nov 2026 (issued Mon 30 Nov, 08:30)

| Field | Value |
|---|---|
| Computed status | **AMBER**: (a) M1 to M4 forecasts later than baseline but within the 5-day tolerance set in BASE-2026.3 (M1 +5, M4 +2); (b) one finished output unowned for 7 business days during the week (18 to 27 Nov), resolved 27 Nov; (c) open WIP 8 over limit 6; (d) Engineering lead review queue 3 over limit 2; (e) critical-path reservation CAP-2026-031 conditional within 10 business days of need |
| Previous week | GREEN (old status page) |
| Baselines | Current BL-07.1; original BL-07.1 |
| As-of | Plan PLAN-07 rev 2, 27 Nov 17:00; board, RAID log, dependency map and decision logs 30 Nov 08:00; hold record 30 Nov 08:00 (no holds) |

| Milestone | Original | Current | Forecast | Variance | Confidence |
|---|---|---|---|---|---|
| M1 Import design agreed | 4 Dec | 4 Dec | 11 Dec | +5 | MEDIUM (CAP-2026-031 conditional) |
| M2 Engine verified | 8 Jan | 8 Jan | 15 Jan | +5 | MEDIUM |
| M3 Help and macros accepted | 15 Jan | 15 Jan | 22 Jan | +5 | MEDIUM |
| M4 Live for 100% of new sign-ups | 29 Jan | 29 Jan | 2 Feb | +2 | MEDIUM |

| Measure | This week | Last week | Threshold |
|---|---|---|---|
| Waiting | 3 (DEP-07-03, DEP-07-04, WP-135 start) | not counted | |
| Of which on another function | 3 (IT DEP-07-03; Legal DEP-07-04; Executive DEC-2026-052 for WP-135) | not counted | |
| Oldest wait | 6 business days (DEP-07-04 since 20 Nov; need-by 18 Dec, so not past need-by) | | 3 past need-by or SLA |
| Finished but unowned | 0 (was 1: import research summary, 18 to 27 Nov) | 1 | 0 after 1 business day |
| Open WIP / limit | 8 / 6 | 8 / 6 | 6 |
| Review queue, Engineering lead | 3 / 2 | 3 / 2 | 2 |

What changed: research summary given an owner; DEC-2026-052 queued to bring WIP to 6; second reviewer proposed.

Decisions needed: DEC-2026-052 (Founder, today, Executive decision queue) to free a WIP slot; without it WP-135 cannot start and M4 slips further.

Next week: WP-131 acceptance (frees the slot); CAP-2026-031 firm; IT answer on DEP-07-03.

Open decisions and next actions: (1) Executive to confirm the evidence-freshness, waiting and capacity thresholds used here, which are template defaults; the tolerance is already set in BASE-2026.3 (Executive Lead; unblocks the second adoption gate; OPEN).

Distribution: Head of Product (sponsor) and Executive Lead; portfolio view. Internal only.

**Why the colour changed.** The old status page showed GREEN for three weeks. It counted only the project's own packages in "in progress", so the Legal and IT waits did not appear, the research summary sitting unowned since 18 November was invisible, and WIP over the limit was a portfolio fact nobody connected to this project's start date. Applied to the same evidence, the rule gives AMBER on five lines. Nothing about the project changed; the report started telling the truth.

### Portfolio roll-up line

| Project | Status | Driving rule | End variance | Waiting | Unowned | Decision |
|---|---|---|---|---|---|---|
| PRJ-2026-07 | AMBER | Slip within tolerance; WIP over limit; review queue; conditional capacity | +2 | 3 | 0 | DEC-2026-052 |

Honest gap: the 7-day evidence freshness limit and the other rule thresholds are starting defaults, not derived from Fernhill's history; Executive may tighten them after a quarter of reports (open action 1).

## Common mistakes

- **Choosing the colour.** The rule computes it; people change evidence, not colours.
- **Counting only the project's own work.** Waiting on Legal, IT or a reviewer is the project's delay.
- **Green by default.** Missing evidence is UNKNOWN.
- **Hiding unowned finished work.** It is the cheapest delay to fix and the easiest to miss.
- **Reporting forecast as baseline.** Show both; the gap is the news.
- **Long narratives.** Three lines of evidence beat a page of reassurance.
- **Decisions buried in prose.** Each needs decider, deadline and effect of delay.
