# Weekly self-improvement retro - core module, common architecture v0.1.3 (proposed)

Status: shared rule for every department's agents; not an installed runtime or grant of authority. It adds to `COMMON_ARCHITECTURE.md` v0.1 (section 6, "Lessons Learnt") and changes nothing in it.

## The rule

Every agent team that runs a playbook holds a self-improvement retro every week and posts it to its own status channel. A week with no failures still gets a retro that says where the team looked.

1. **Every failure becomes a row.** The week's failures come from five sources: owner corrections, missed duties, review stalls, false pass claims and incidents. Take them from the records, not from memory.
2. **Every row has four parts:**
   - the root cause and the process change made, with a link and its guard;
   - the lesson filed upstream through the feedback channel, with a link. One that may be only this owner's preference stays local until it happens twice, and is not adopted before then;
   - the metric to watch, with its figure now and the figure expected;
   - the check, at the next retro, of whether the change held.
3. **A failure with no process change and no written reason is an unfinished retro.** "We will be more careful" is not a change. "No change needed" is allowed only with the reason written down, for example a one-off outside cause, and no longer once the same class of failure comes back. A change lasts when a guard enforces it: a hook, a check, a test, a schedule, a limit or a removed step. Instructions, memory notes and lines in a brief are not guards. Every row says whether its change is guarded, has a guard on the way, or is process only. A process-only change whose failure comes back must get a guard.
4. **A lesson is quarantined until it is adopted.** Its source is recorded, and no agent recalls it or acts on it until a person or the team's lead has checked that source and adopted it, with a name and a date. Until then it stays out of shared memory, briefs and instructions, because a planted "lesson" there would steer the team before anyone had read it.
5. **Last week's rows come first.** Each gets one result: held or didn't hold, with a number and its evidence, or unproven, with the reason. A change that didn't hold comes back as a new row with a different change, in a layer where someone other than the worker can see it.
6. **Keep the running count** of held and didn't hold since the first retro. It is the playbook's evidence that its changes work.
7. **The retro is a registered weekly duty** with an owner and a deputy, so one that isn't held shows as missed. Its trigger lives outside the agent's session; without one, it is marked not automated and a named person starts it. A missed retro is itself a missed duty, and a row in the next one.

The [`weekly-retro`](../recipes/weekly-retro/RECIPE.md) recipe gives the steps, the template, the duty to install and a checker.

## Limits

A retro gives no authority. A team changes only its own reversible way of working, within its mandate. Protected policy, permissions, spending limits, evidence rules and governance change only by their owner's decision: make the smallest change you may make now, and ask for the rest. Lessons filed upstream are generic: no names, customer data, figures or private incident details.

## Compatibility and migration

- Additive. `COMMON_ARCHITECTURE.md` and its copies are unchanged. No released package changes.
- A playbook adopts this module by pinning this file's path and SHA-256 in its own text, with its own typical failure sources. It is read when the retro is due, not at every start. The common architecture v0.2 candidate pin of the department candidates is untouched, and any stricter local rule wins.
- Rollback: remove the playbook's line and its pin; nothing else depends on them.

Evidence level: SPECIFIED.
