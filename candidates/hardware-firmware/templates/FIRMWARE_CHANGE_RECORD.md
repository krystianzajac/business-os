# Firmware change record and flash gate

Use for every firmware change: feature, fix or optimisation. One record follows the image from cause to read-back.

## Inputs and evidence

The requirement or fault, source revision, supported hardware revisions, rig record, consumers of the protocol, and the owner's decision for any device that is not a rig board.

## When to use another route

Use the OTA rollout plan (H8) to update more than one field device. Use DEPLOYMENT first when devices are failing now.

## How an agent runs it

**Prerequisites.** Confirm the rig is qualified and covers each hardware revision. If not, continue coding and mark the affected checks NOT CHECKED.

1. Fill the cause and the failing test before the fix. For optimisation, fill the baseline and target.
2. Run the eight checks on the frozen digest for each hardware revision and attach raw logs. Ask a verifier for the verdict.
3. At the gate compare target, image and revision with the decision. Claim, flash once, read back. If unsure, mark Unknown and read the device another way.

## Working copy

Copy this section to the private record. For unavailable facts or decisions, enter **Unknown**, identify what was checked and record who will obtain the evidence, the next action and its due date. Hold the affected action until its gate is met.

Change [ID]. Requirement or fault [ID]. Source [commit]. Version [old to new]. Image digest [value]. Built twice, same digest [yes/no]. Protocol changed [no, or consumers' test results].

| For a fault | Entry |
|---|---|
| Reproduced on | [unit, conditions, n of n tries] |
| Cause and evidence | [cause] |
| Test that failed before, passes now | [test ID] |

| For optimisation | Before | Target | After, same method |
|---|---:|---:|---:|
| [size, time or energy] | [n] | [n] | [n] |

| Hardware-in-the-loop check | Revision [x] | Revision [y] |
|---|---|---|
| Reproducible build | [PASS, FAIL, NOT CHECKED, log] | [state] |
| Flash | [state] | [state] |
| Start | [state] | [state] |
| The change's own tests | [state] | [state] |
| Power cut during update, at [n] points | [state] | [state] |
| Over-the-air update, and return to the last good image | [state] | [state] |
| Image below the security floor refused | [state] | [state] |
| Recovery from a bad image | [state] | [state] |

Verdict [PASS, FAIL, NOT CHECKED] by [verifier, date, digest]. Signed by [release identity, digest]. Signed image starts and updates on the rig [state].

| Flash gate | Entry |
|---|---|
| Target and kind | [rig register ID, or field device] |
| Decision | [rig board: not needed; otherwise owner's decision or delegation, expiry] |
| Halt state, checked at | [clear, time] |
| Claim, then one flash | [claim ID, time] |
| Read-back | [version and digest from the device, or Unknown: held] |

| Open decision or Unknown | Owner to resolve | Next action and due date | What waits |
|---|---|---|---|
| [specific gap] | [role or named person] | [source to check and date] | [affected decision] |

## Worked example

Fictional Merefield case: the job beacon, a small battery button that marks a job step done.

| Field | Example |
|---|---|
| Change | FW-31, fault FF-9: pairing lost after a phone change. Version 1.2.3 to 1.2.4, image img-124. |
| Cause | Reproduced 10 of 10 on rig board R-2: the old pairing record was never cleared. Test T-88 failed on 1.2.3 and passes on 1.2.4. |
| Revision C | All eight checks PASS on img-124. Power cut at 20 points; the device started every time. |
| Revision B | Seven PASS. Power cut NOT CHECKED: the power switch on that rig position is broken. |
| Verdict | NOT CHECKED for the release, because revision B is still supported. Revision C evidence stays valid for this digest. |
| Flash gate, R-2 | Rig board, no owner decision needed. Read-back 1.2.4, matches. |
| Flash gate, field unit 0117 | Refused. No pass for all supported revisions and no owner decision. |

**Open decision.** The rig owner repairs the power switch by Thursday, then the missing check runs. The field release waits.

## Draft quality checklist

Score one point for each item visible in the draft and cite its row. An owner-supplied fact may be **Unknown** with a named follow-up and date. A missing calculation, decision rule or follow-up fails the relevant item. Record the score out of five separately from gate status.

- [ ] The cause is reproduced, or the record says plainly that it is not.
- [ ] The failing test or the baseline existed before the change.
- [ ] All eight checks have a state and log for every supported hardware revision.
- [ ] The verdict comes from someone else and names the digest. Missing checks are NOT CHECKED.
- [ ] Target, decision, claim and read-back agree, or the target is held as Unknown.

## Adoption gates

The verifier's PASS, the release identity's signature and, for any device that is not a rig board, the owner's recorded decision or written delegation. Record each gate as pending, held or met with a dated source and owner. A draft score cannot authorise execution.

Example disposition: hold 1.2.4. One broken switch does not turn seven checks into eight.
