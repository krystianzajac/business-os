# Lessons learnt and continuous improvement

**Purpose:** improve independently accepted delivery, product quality, autonomy, resilience and cost over time. This is a bounded feedback mechanism, not a new project manager, a standing LLM conversation, or permission to rewrite the playbook's safeguards.

## Record one lesson, not every observation

Use the existing authoritative task/incident board for lessons. If no suitable record exists, keep one small project `LESSONS.md`. Link to source incidents and task IDs instead of duplicating their content. Use `FORMS/LESSON_ENTRY.md` only for a meaningful, reusable finding.

Capture a lesson after a production incident, a DA-discovered failure, an escaped defect, a repeated flaky test, a costly/failed CI run pattern, a stalled autonomous agent, a customer complaint, an unexpected manual intervention, a security near miss or a demonstrable productivity improvement. Do **not** force a lesson entry on every successful task or wake-up. A lesson may be `NO_PROCESS_CHANGE_NEEDED` when existing controls worked.

Each entry must identify observable evidence, impact, root-cause hypothesis versus confirmed cause, the smallest plausible change, a falsifiable success measure, owner, scope, risk tier, cost limit, rollback and follow-up date. Distinguish product defect, agent-process flaw, vendor/tool limitation, missing infrastructure and one-off incident. Repeated incidents with the same underlying failure are grouped.

## The improvement loop

1. **Observe:** gather original failure/output, accepted requirement, exact revisions, test and CI logs, cost records and customer impact. If evidence is missing, state `UNVERIFIED` rather than inventing a root cause.
2. **Analyse:** distinguish symptom from root cause; look for systemic recurrence or a common-mode failure. The Devil's Advocate independently tries to disprove the diagnosis and challenges whether the remedy introduces new security, quality, expense or complexity risks.
3. **Prioritise:** prefer the smallest reversible improvement with clear expected value. Assign its actual risk tier and cost. In-scope low-risk changes can proceed under standing authority; protected rules, credentials, company boundaries and new financial commitments require the existing trusted change process.
4. **Experiment:** run a bounded trial (smallest affected workflow or two representative tasks), preserving a baseline and negative tests. Set a time/cost/attempt limit before starting; do not use an endless self-modification loop.
5. **Verify:** an independent reviewer compares objective before/after evidence against the agreed measure and tests for regressions. A clean self-report or a change in wording is not proof of improvement.
6. **Keep or revert:** adopt, revert or queue more evidence. Record what actually happened and update only the appropriate approved source: project instruction, test, runbook, task template, platform component or playbook. Do not edit the governance rule merely to remove the failure.
7. **Propagate selectively:** share generic, sanitised insights across projects after checking ownership, privacy, licence and commercial confidentiality. Never paste another company's source, customer information, credentials, incidents, financial figures or internal URLs into a shared playbook.

## Cadence without constant token burn

- **Event-driven:** capture a short lesson immediately for material incidents and repeated failures; triage it alongside the associated task.
- **Weekly per active project:** the lead spends one bounded review of new lessons and metrics. Select at most the top one or two high-value experiments; defer the rest. The standing DA performs a concise independent challenge of those selected changes. Use the existing scheduling/board system and batch messages; no separate agent must run continuously.
- **Monthly or at a release milestone:** the engineering owner reviews repeated patterns across the project (quality, escaped defects, repeat manual actions, test minutes/cost, quota interruptions, downtime, recovery, rework and accepted work per day). Compare trends rather than chasing an arbitrary token count. The playbook maintainer separately reviews candidates for company-wide or public methodology changes.
- **Quarterly or after a major incident:** reconsider the architecture of the operating system itself. Retire checks with no demonstrated value **only through the protected governance process** and with replacement evidence where needed. The DA challenges what should be stopped, not just added.

If no durable scheduler exists, label the cadence `NOT AUTOMATED` and add it to the existing board. Do not assert that a Markdown file schedules anything.

## Authority and safety boundaries

- The implementation agent can propose lessons and run authorised, reversible trials. It must not approve its own promotion into protected CI, release policy, spending budgets, secret access, production permissions or the organisation's baseline instructions.
- Changes to protected checks, agent privileges, cost policy, cross-organisation access and release governance are **T1** even when described as a documentation or learning update. Require the already-established independent owner/control-plane path; do not add routine owner approvals for ordinary product work.
- Preserve the verified baseline and rollback. If a trial reduces test coverage, independent scrutiny or deployment safety, reject it regardless of claimed speed. If it increases metered spend, use the approved envelope first.
- Evidence from another company may inspire a generic recommendation but never grants cross-entity licence, data access or tool permissions.

## Convert recurring failures into guards

For a repeated escaped defect, flaky-process failure or repeated false PASS, include a path to a new regression test, lint rule, hook or monitoring threshold that fails on the old problem, plus a successful control case. If no machine-checkable guard is appropriate, record the DA-reviewed justification and evidence for a human process alternative. A repeated failure without a guard or justified exception is an unresolved process lesson, not an improvement. Do not let agents modify protected governance without the existing trusted authority.

**At the second fault of one kind,** write the rule, sweep the whole codebase for the same kind, and keep a stored checklist of the gaps found, not a count (counts clash across parallel branches). Test: a new instance that breaks the rule fails a test, or, where no machine-checkable guard is appropriate, an independently reviewed written justification stands in the acceptance check.

## Debt has a share

The owner sets what share of each cycle goes to bugs and technical debt. The cycle summary shows planned against done. No share set is an open question, not zero.

## Weekly self-improvement retro

Hold one every week with the recipe [`weekly-retro`](../../../recipes/weekly-retro/RECIPE.md), which has its own check.

This is the "Weekly per active project" review above, not a second one. It is the team's retro that every agent's start-up instructions cover, and it follows the recipe.

- **A proposal is built or dropped.** A measure that exists only as "proposed" does not hold. Each change the retro decides is built the same day, as a test, hook or checklist. Its register entry then stays `open`, with the merged change named in its `built` field, until the next retro has seen whether it held and sets it `held` with evidence. Otherwise only a person drops it: `dropped`, with the reason and the role that dropped it, and the date of that retro as `looked_at`. The recipe's check fails an earlier change that has no `built` and was not dropped. Check: list last week's proposals; each is an `open` or `held` entry whose text links a merged change, or a `dropped` entry with a reason, and none is only "proposed".
- **Failure signals:** "tests pass" claims the verifier could not reproduce; reviews waiting too long; defects that reached users; rollbacks; a broken main branch; corrections the owner had to repeat.
- **Metric:** pass claims checked that week that the verifier could not reproduce, out of all pass claims checked that week.

## What to measure

Choose at most three metrics per experiment. Common ones: independently accepted outcomes per week, time from ready task to verified release, escaped defects, repeat CI failures/flakiness, redundant paid job-minutes, human interruptions, mean time to recover, quota stops and rework cycles. Include the cost of extra review/measurement itself. If an improvement cannot be measured safely, record an explicit qualitative acceptance criterion and reviewer; do not invent numeric savings.

**The loop is successful when the improvement becomes a verified new default or is deliberately rejected, not when an agent writes a longer retrospective.**
