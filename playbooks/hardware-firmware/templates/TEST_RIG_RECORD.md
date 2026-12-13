# Test rig record

Use to design, qualify, register and look after a rig, including rigs handed to a production line.

## Inputs and evidence

The requirement list the rig must prove, boards, fixtures, instruments with calibration state from Quality, rig software version and the safety assessment.

## When to use another route

Quality's route R08 covers calibration. Operations owns a rig once it is accepted on the production line.

## How an agent runs it

**Prerequisites.** Find a known good unit and one unit for each fault the rig should detect. If no bad unit exists, make one safely or mark that detection unproved.

1. List what the rig detects and what it does not.
2. Run the known good and known bad units, then repeat. A rig that cannot fail a bad unit is not qualified.
3. Register the boards that may be flashed, set the health check and stop test dates, and keep a fault log.

## Working copy

Copy this section to the private record. For unavailable facts or decisions, enter **Unknown**, identify what was checked and record who will obtain the evidence, the next action and its due date. Hold the affected action until its gate is met.

Rig [ID, location, owner, deputy]. Rig software and fixture [versions]. State [ready, offline, not qualified]. Network [separated from]. Keys [development only].

| Rig board: may be flashed by agents | Serial | Hardware revision | Added by, date |
|---|---|---|---|
| [ID] | [serial] | [rev] | [owner's record] |

| Detects | Known bad unit used | Caught in n of n runs | Known good passed n of n |
|---|---|---|---|
| [fault] | [unit] | [n/n] | [n/n] |

Does not detect: [list].

| Care | Last | Next | Owner |
|---|---|---|---|
| Health check before each run | [result] | [each run] | [role] |
| Calibration [instrument, certificate] | [date] | [date] | [Quality] |
| Physical stop, with network and computer off | [result, date] | [date] | [safety owner] |
| Spare parts and fixture wear | [state] | [date] | [role] |

| Fault log: date | What failed | Results affected, now NOT CHECKED | Repaired and qualified again |
|---|---|---|---|
| [date] | [fault] | [run IDs] | [date, evidence] |

| Open decision or Unknown | Owner to resolve | Next action and due date | What waits |
|---|---|---|---|
| [specific gap] | [role or named person] | [source to check and date] | [affected decision] |

## Worked example

Fictional Merefield case: the job beacon, a small battery button that marks a job step done.

| Field | Example |
|---|---|
| Rig | RG-1, software 0.9, state: ready for revision C, offline for revision B. |
| Boards | R-1 and R-2, revision C. R-3, revision B. Nothing else may be flashed here. |
| Detection | Dead button: caught 10 of 10. Low battery start: caught 10 of 10. Weak radio: caught 6 of 10, so not claimed. Good unit passed 10 of 10. |
| Does not detect | Weak radio, moisture damage. |
| Stop | Tested in week 22 with the network cable out: power off in under one second. |
| Fault log | Week 24: power switch on R-3 stuck closed. The last three power cut runs on R-3 never cut power. Those three results changed from PASS to NOT CHECKED. |

**Open decision.** The rig owner fits a new switch and adds a check that power really went off, by Thursday.

## Draft quality checklist

Score one point for each item visible in the draft and cite its row. An owner-supplied fact may be **Unknown** with a named follow-up and date. A missing calculation, decision rule or follow-up fails the relevant item. Record the score out of five separately from gate status.

- [ ] The record says what the rig detects, with counts, and what it does not.
- [ ] Known good and known bad units were both used.
- [ ] Boards that may be flashed are listed by serial; the rig holds no production key.
- [ ] Calibration, health check and physical stop each have a last and next date.
- [ ] A rig fault changes the affected past results to NOT CHECKED.

## Adoption gates

The safety owner accepts the stop test, and Quality the calibration. The owner, or a named delegate, approves the list of boards. Record each gate as pending, held or met with a dated source and owner. A draft score cannot authorise execution.

Example disposition: use the rig for revision C only, and review every earlier revision B power cut result.
