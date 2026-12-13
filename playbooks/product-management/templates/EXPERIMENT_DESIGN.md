# Experiment design and readout

Use to pre-register a controlled comparison before exposure, then append its readout. For an exploratory prototype define the limit on inference before interpreting outcomes.

## Inputs and evidence

Obtain the authorised protocol, Engineering feasibility and isolation evidence, affected-user permissions, Finance exposure reference where applicable, a complete measurement path and stop cover. Record planned and observed figures separately.

## When to use another route

Use discovery for an open question without a falsifiable comparator.

## How an agent runs it

**Prerequisites.** Retrieve the hypothesis, permitted setting, allocation unit, measurement path and stop cover. Record the protocol revision and freeze time. A missing freeze record limits retrospective analysis to exploration.

1. Practitioner freezes the arms, observation window, assignment unit, planned sample, decision threshold, stop/kill rules and maximum exposure. Before assignment, walk through a result exactly at the threshold, one just below it and a threshold result with a stop signal. Check each action against the prediction. State what the design can establish about cause and the wider population.
2. Executor confirms the exact mode, approved purpose and current boundaries. Stop on harm or exceeded caps. Preserve all assigned units including failures, withdrawals and missing outcomes under the data policy.
3. Verifier compares the readout with the frozen protocol, checks duplicate units and contamination, recomputes the difference and records the first applicable disposition, including a stop or hold. A new hypothesis gets a new revision.

## Working copy

Copy this section to the private product record. For unavailable facts or decisions, enter **Unknown**, identify what was checked and record who will obtain the evidence, the next action and its due date. Hold the affected action until its gate is met.

Protocol [revision], frozen [date/time] before first assignment [date/time]. Predict [signed change of at least X points] in [event within window / eligible unit] for [intervention] against [comparator]. Exclude [conditions] before assignment. Assign by [method]. Justify [n per arm] using [precision, sensitivity or exploratory cap].

| Priority, first matching condition wins | Single action | Owner and evidence |
|---|---|---|
| Harm count unavailable or invalid | Hold for harm reconciliation | [monitor, restricted evidence] |
| Reported disclosure | Stop affected exposure and refer the incident | [executor, incident reference] |
| Frozen revision or plan invalid | Hold for protocol verification | [protocol owner, original record] |
| Known allocation exceeds cap | Stop and reconcile exposure | [executor, exposure record] |
| Arm counts invalid | Hold for count reconciliation | [data steward, source counts] |
| [missing observations or short arm] | [inconclusive] | [owner, next decision] |
| [complete, at or above frozen threshold] | [advance to specified review] | [owner, date] |
| [complete, below threshold] | [park] | [owner, date] |

Cap [units, duration, cost]. Stop monitor [role and coverage]. On disclosure refer to Quality, IT/Security and Legal/privacy.

| Arm | Assigned | Observed | Successful | Missing and reason |
|---|---:|---:|---:|---|
| Comparator | [n] | [n] | [n] | [n, reason] |
| Intervention | [n] | [n] | [n] | [n, reason] |

Observed lift [calculation]. Record [harm count, competing explanation, uncertainty]. Apply the first matching rule [action, next owner and date].

| Open decision or Unknown | Owner to resolve | Next action and due date | What waits |
|---|---|---|---|
| [specific gap] | [role or named person] | [source to check and date] | [affected decision] |

## Worked example

Fictional Merefield case.

| Field | Example |
|---|---|
| Hypothesis and revision | E1-r1 froze at 09:00 UTC on the Monday of week 4, before the first assignment at 10:00. Saving the last completed step is predicted to increase timely unaided resumes by at least 20 percentage points against the current workflow in this sandbox. |
| Eligibility and allocation | An Engineering test runner plays the operator using a fresh synthetic job and reset state in each of 80 sessions, one per unit, random allocation of 40 per arm. The sandbox budget allows 80, with 2.5 percentage points per additional success in either arm. This is an exploratory screen. Exclude offline operation before assignment. No post-allocation exclusions. |
| Outcome and decision | Unaided correct resume in two minutes / all assigned sessions per arm. At least 20 percentage points improvement advances to limited readiness review. Park below threshold on a complete readout. Fixed descriptive screen, no population efficacy claim. |
| Envelope and guardrails | One week, 80 synthetic sessions, no live participants or external spend. Stop on any cross-job disclosure. Missing outcomes or a short arm make the readout inconclusive. Excess allocation stops the test for reconciliation. The executor stops and refers disclosures to Quality, IT/Security and Legal/privacy using a restricted incident reference. |
| Readout and competing explanation | E1-r1. Current workflow 40/40 observed, 18 successes. Saved step 40/40 observed, 28 successes. Zero disclosures. Reset synthetic jobs omit the workload and variation real operators face. |
| Next decision | 70% minus 45% gives +25 percentage points. An illustrative normal approximation for two independent proportions gives a 95% interval of about +4 to +46 points. It spans the 20-point threshold and excludes uncertainty about transfer to real users. Product proposes a limited readiness review in week 6. Verify offline exclusion and release evidence before any customer exposure. |

For E1-r1 apply the first matching row. Reconcile any other open issues before resuming.

| Condition in priority order | Disposition |
|---|---|
| Disclosure count unknown or invalid | Hold for harm reconciliation |
| Any reported disclosure | Stop and refer to Quality, IT/Security and Legal/privacy |
| Revision missing or mismatched | Hold for revision check |
| Invalid sample plan or threshold | Hold for protocol check |
| Either known allocation exceeds its cap | Stop and reconcile exposure |
| Invalid arm counts | Hold for count reconciliation |
| Short arm or missing outcome | Record inconclusive |
| Complete readout with lift of at least +20 points | Advance to readiness review |
| Other complete readout | Park hypothesis |

**Open decision.** Engineering checks isolation and offline exclusion before the week 6 readiness review. Product owns the decision to seek a bounded live wave.

## Draft quality checklist

Score one point for each item visible in the draft and cite its row. An owner-supplied fact may be **Unknown** with a named follow-up and date. A missing calculation, decision rule or follow-up fails the relevant item. Record the score out of five separately from gate status.

- [ ] The design states eligibility, allocation, sample rationale and outcome measure, with a planned freeze point or a dated pre-exposure freeze record for a readout.
- [ ] The ordered decision rule maps every outcome, including ties, missing data and overlapping stop conditions, to exactly one action. Its direction, threshold and comparator agree with the hypothesis.
- [ ] The readout reconciles both arms, or the unrun design provides fields for assigned, observed, successful and missing units.
- [ ] The calculation or planned formula uses the stated denominator and specifies what happens to missing observations.
- [ ] The readout or a dry-run example follows the rule, limits inference and identifies who takes the next decision.

## Adoption gates

Before exposure, the executor verifies the frozen plan, isolation or live permissions, current limits, monitor and stop cover. The verifier checks assignment records and readout against that revision before accepting a result. Record each gate as pending, held or met with a dated source and owner. A draft score cannot authorise execution.

Example disposition: advance to readiness review. The sandbox comparison alone supplies neither a public claim nor authority to launch.
