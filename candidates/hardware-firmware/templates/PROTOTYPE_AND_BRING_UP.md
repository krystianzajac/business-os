# Prototype and bring-up record

Use for every prototype build, from a breadboard to a pre-production unit, and for first integration of hardware and firmware.

## Inputs and evidence

The questions to settle, the design file revision, parts list, safety assessment, bring-up equipment and a spending authority.

## When to use another route

Use verification (H6) to prove a revision. A prototype that works once proves one thing about one unit.

## How an agent runs it

**Prerequisites.** Confirm the safety assessment covers the work and who must be present. Without it, do desk checks only.

1. Write each question with the result that means go on, change or stop, before ordering.
2. Bring up in the order shown. Stop at the first unexpected reading and find out why before applying more power.
3. Log every change to each unit, answer the questions from measurements, and record where each unit goes next.

## Working copy

Copy this section to the private record. For unavailable facts or decisions, enter **Unknown**, identify what was checked and record who will obtain the evidence, the next action and its due date. Hold the affected action until its gate is met.

Build [ID]. Files [revision]. Quantity and cost [n, authority]. Safety assessment [reference, qualified person].

| Question | Go on if | Change if | Stop if | Result and evidence | Decision |
|---|---|---|---|---|---|
| PQ-[n] | [result] | [result] | [result] | [measurement] | [decision, owner] |

| Unit serial | Built as drawn? | Modifications since | Where it is now |
|---|---|---|---|
| [serial] | [yes, differences] | [list, date] | [rig, store, scrap] |

| Bring-up step | Expected | Measured | Continue? |
|---|---|---|---|
| Visual and polarity | [expected] | [result] | [yes/no] |
| Resistance, supply to ground | [ohms] | [value] | [yes/no] |
| First power, current limited at [value] | [current] | [value] | [yes/no] |
| Rails, then clocks | [values] | [values] | [yes/no] |
| Programming and start, development key | [result] | [result] | [yes/no] |
| Each interface with firmware [version] | [result] | [result] | [yes/no] |

| Open decision or Unknown | Owner to resolve | Next action and due date | What waits |
|---|---|---|---|
| [specific gap] | [role or named person] | [source to check and date] | [affected decision] |

## Worked example

Fictional Merefield case: the job beacon, a small battery button that marks a job step done.

| Field | Example |
|---|---|
| Build | PB-3, files revision B, eight units. |
| PQ-1 | Does the battery start the radio at 0 degrees? Go on if the supply stays above 2.4 volts in 8 of 8 units. Change if 1 to 3 fail. Stop if more fail. |
| Bring-up, unit 1 | Resistance 14 kilohms as expected. First power limited at 50 milliamps: drew 50, expected 8. Stopped. A capacitor was fitted the wrong way round. All eight inspected, two corrected. |
| Result | 6 of 8 stayed above 2.4 volts; two fell to 2.2. Decision: change. Add a capacitor, revision C. |
| Units | 1 to 6 to the rig store. 7 and 8, modified by hand with the new capacitor, passed. They are marked "B modified" and do not count as revision C evidence. |

**Open decision.** The hardware engineer repeats PQ-1 on eight drawn revision C units by week 20. The battery requirement stays unproved until then.

## Draft quality checklist

Score one point for each item visible in the draft and cite its row. An owner-supplied fact may be **Unknown** with a named follow-up and date. A missing calculation, decision rule or follow-up fails the relevant item. Record the score out of five separately from gate status.

- [ ] Each question had its go on, change and stop results before the build was ordered.
- [ ] Expected and measured values are shown for each bring-up step.
- [ ] Unexpected readings stopped the work and have a cause.
- [ ] Every modified unit is marked and not counted as the drawn revision.
- [ ] Each question has a decision, and each unit a place.

## Adoption gates

The safety owner clears hazardous work and the budget holder clears the order before either starts. Record each gate as pending, held or met with a dated source and owner. A draft score cannot authorise execution.

Example disposition: change the design. Two hand-modified units are a good sign, not proof.
