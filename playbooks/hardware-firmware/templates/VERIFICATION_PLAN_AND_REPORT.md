# Verification plan and report

Use to prove one hardware revision against its specification: function, environment, stress, life, battery and destructive tests.

## Inputs and evidence

The frozen specification, failure analysis, standards list with editions, production-equivalent units, equipment or laboratory quotes.

## When to use another route

Use the certification file for tests a certifier must witness. Use a prototype record for early questions.

## How an agent runs it

**Prerequisites.** Confirm that the units are the exact revision and built the way production will build them. If not, results are development evidence only.

1. Write method, sample, limits and pass rule for each test. Decide in-house or outside.
2. Freeze the plan, then test. Photograph the set-up and keep raw data. Never replace a failed unit quietly.
3. Report every unit. Give failures to Quality. Let the verifier read raw data and set the state per requirement.

## Working copy

Copy this section to the private record. For unavailable facts or decisions, enter **Unknown**, identify what was checked and record who will obtain the evidence, the next action and its due date. Hold the affected action until its gate is met.

Product and revision [rev, build lot]. Specification [revision]. Plan frozen [date, by]. Units [n, serials, production-equivalent yes/no].

| Test | Requirement | Method or standard, edition | Units | Pass rule | In-house or outside, why |
|---|---|---|---:|---|---|
| [function, climate, vibration, drop, ingress, electrical stress, life, battery, abuse, destructive] | [ID] | [method] | [n] | [rule] | [choice] |

| Not applicable | Reason | Agreed by |
|---|---|---|
| [test] | [reason] | [role] |

| Outside laboratory | Accredited for | Quote and lead time |
|---|---|---|
| [reference] | [scope, checked on] | [n, weeks] |

| Test | Units started / passed / failed / excluded with reason | Lowest margin | State: pass, fail, NOT CHECKED | Raw data |
|---|---|---|---|---|
| [test] | [n / n / n / n] | [value] | [state] | [pointer] |

Failures sent to Quality [references]. Verified by [person, date]. Valid for [revision only].

| Open decision or Unknown | Owner to resolve | Next action and due date | What waits |
|---|---|---|---|
| [specific gap] | [role or named person] | [source to check and date] | [affected decision] |

## Worked example

Fictional Merefield case: the job beacon, a small battery button that marks a job step done.

| Field | Example |
|---|---|
| Plan | VP-4, revision C, build lot L-7, 30 production-equivalent units. Frozen before the first test. |
| T-2 button life | Ten units, 43,200 presses each. Pass rule: 10 of 10 work. In-house: a simple fixture, used for every revision. |
| T-5 drop | Ten units, 1.5 metres, six faces. Pass rule: 10 of 10 work, no open battery door. In-house. |
| T-7 battery abuse | Outside: needs accreditation and a protected chamber. |
| Results | T-2: 10 started, 10 passed. T-5: 10 started, 9 passed, 1 failed (door opened). Fail. T-7: waiting for the laboratory, NOT CHECKED. |
| Failure | Unit 18 sent to Quality as a non-conformance. It was not replaced and retested. |

**Open decision.** The hardware engineer and Quality find the cause of the open door by week 27. Any change makes revision D, and T-5 repeats.

## Draft quality checklist

Score one point for each item visible in the draft and cite its row. An owner-supplied fact may be **Unknown** with a named follow-up and date. A missing calculation, decision rule or follow-up fails the relevant item. Record the score out of five separately from gate status.

- [ ] Method, sample, limits and pass rule were frozen before testing.
- [ ] Every test is listed, or not applicable with a reason and a name.
- [ ] Started units equal passed, failed and excluded units, with reasons.
- [ ] In-house or outside is decided with a reason, and accreditation is checked.
- [ ] Results name the exact revision, and waiting tests read NOT CHECKED.

## Adoption gates

The verifier signs after reading raw data. Quality closes each failure. Finance approves outside spend. Record each gate as pending, held or met with a dated source and owner. A draft score cannot authorise execution.

Example disposition: revision C is not verified. Nine of ten is a fail when the rule was ten of ten.
