# Over-the-air rollout plan

Use to update any group of devices outside the lab, including our own devices in use.

## Inputs and evidence

The verdict and signed digest from the firmware change record, revision map, device connection and battery state, CX's list of devices that must not be interrupted, and cover hours.

## When to use another route

Use the firmware change record for a single device. A return to an older or repaired image is a new release through H7.

## How an agent runs it

**Prerequisites.** Check that the verdict is PASS for every hardware revision targeted. Show on the rig that the rollout can be halted. If either is missing, plan only.

1. List eligible and excluded devices with counts that add up to the fleet.
2. Set stages, waiting time and stop rule before asking the owner. State what a customer will notice.
3. After each waiting time, fill the counts and apply the rule as written. Silent devices are not successes.

## Working copy

Copy this section to the private record. For unavailable facts or decisions, enter **Unknown**, identify what was checked and record who will obtain the evidence, the next action and its due date. Hold the affected action until its gate is met.

Rollout [ID]. Image [version, digest]. Verdict [reference]. Owner's decision [reference, expiry, limits]. Halt tested [date]. Person on duty [each stage].

Fleet [n] = eligible [n] + excluded [n: revision not covered, low battery, must not interrupt, silent, already updated].

Stop rule, fixed on [date]: any stranded device or safety report stops. Failed above [x] per 1,000 stops. Silent above [y] per 1,000 holds. Waiting time [hours].

| Stage | Who, includes revisions | Targeted | Confirmed | Failed, returned to old image | Stranded | Silent | After waiting: continue, hold, stop |
|---|---|---:|---:|---:|---:|---:|---|
| 1 | Own devices | [n] | [n] | [n] | [n] | [n] | [decision, time] |
| 2 | [about a tenth] | [n] | [n] | [n] | [n] | [n] | [decision] |
| 3 | [about half] | [n] | [n] | [n] | [n] | [n] | [decision] |
| 4 | [rest] | [n] | [n] | [n] | [n] | [n] | [decision] |

| Message | To | When | Sent |
|---|---|---|---|
| What changes, what may be noticed, who to call | [CX, customers as CX decides] | [before stage] | [reference] |

Close: devices not on the new version [list, owner, next step]. Revision map updated [date].

| Open decision or Unknown | Owner to resolve | Next action and due date | What waits |
|---|---|---|---|
| [specific gap] | [role or named person] | [source to check and date] | [affected decision] |

## Worked example

Fictional Merefield case: the job beacon, a small battery button that marks a job step done.

| Field | Example |
|---|---|
| Rollout | RO-6, version 1.2.4, verdict PASS on revisions B and C after the rig repair. Owner approved four stages, valid for 21 days. |
| Fleet | 610 = 578 eligible + 32 excluded (20 silent for over 30 days, 12 low battery). |
| Stop rule | Any stranded device or safety report. Failed above 20 per 1,000 stops. Silent above 50 per 1,000 holds. Wait 48 hours. |
| Stage 1 | Ten own devices: ten confirmed. Continue. |
| Stage 2 | 48 targeted: 46 confirmed, 1 returned to the old image, 1 silent. Failed 1 of 48 is 20.8 per 1,000, above 20. Stop. |
| Action | The returned device works on 1.2.3. CX told within the hour. The 56 updated devices stay as they are. 520 eligible devices are not touched. |

**Open decision.** The firmware engineer finds why one device returned to the old image. A new plan goes to the owner; the old approval does not cover a new image.

## Draft quality checklist

Score one point for each item visible in the draft and cite its row. An owner-supplied fact may be **Unknown** with a named follow-up and date. A missing calculation, decision rule or follow-up fails the relevant item. Record the score out of five separately from gate status.

- [ ] Eligible and excluded devices add up to the fleet, with reasons.
- [ ] Every targeted hardware revision has a PASS for this digest.
- [ ] Waiting time and stop rule were fixed before stage 1 and applied as written.
- [ ] Confirmed, failed, stranded and silent devices are counted separately.
- [ ] Devices not updated are listed with an owner, and CX was told before and after.

## Adoption gates

The owner's recorded decision for this image, fleet, stages and expiry; a tested halt; staffed cover; CX's acknowledgement. Record each gate as pending, held or met with a dated source and owner. A draft score cannot authorise execution.

Example disposition: stop at stage 2. One device over the line is over the line.
