# Routes

Template: ROUTES v1

## Rules for every route

Every route starts DISABLED or SHADOW and follows [CORE_RULES.md](CORE_RULES.md) and the safe action protocol in [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md). Choose a route by the decision due now, and use one route per decision. Nothing starts on an idea until the owner marks it do (rule 17). A fault, harm or disclosure goes to Customer experience, Quality or the urgent route at once (rule 15). No route writes to a device except through the flash gate (rule 9). Each route ends with a next owner and a date. A form grants no authority.

## Route index

| ID | Route | Owner | Starting mode | Recipes | Forms |
|---|---|---|---|---|---|
| R1 | Write down the change | Hardware Lead | SHADOW | [brief-and-scope](../../recipes/brief-and-scope/RECIPE.md), [versioning](../../recipes/versioning/RECIPE.md) | [Flash approval](FORMS/FLASH_APPROVAL.md) |
| R2 | Test on the bench and prove the way back | Engineer | SHADOW | [independent-parallel-verification](../../recipes/independent-parallel-verification/RECIPE.md) | [Flash approval](FORMS/FLASH_APPROVAL.md) |
| R3 | Flash the first unit | Engineer | DISABLED until the decider and the bench person are named | none | [Flash approval](FORMS/FLASH_APPROVAL.md) |
| R4 | Flash a small batch, and decide whether to go wider | Engineer | DISABLED until R3 has read back clean | none | [Flash approval](FORMS/FLASH_APPROVAL.md) |
| R5 | A device at a customer (optional) | Hardware Lead | DISABLED until the owner names the safety check | none | [Flash approval](FORMS/FLASH_APPROVAL.md) |
| R6 | Review faults and stranded devices | Hardware Lead | SHADOW | none | none |

## Routes

Six routes. Each says its trigger, inputs, steps, what counts as accepted, what stops it, what needs a person and who is next.

### R1 Write down the change

**Trigger:** a requirement from Product that needs a design or firmware change, or a fault from R6. **Inputs:** the requirement, the device register and the current revision.

1. The Lead writes what the change must do, the hardware revision and what it must not break, in the owner's records. If the requirement is unclear, it returns to Product; nobody guesses.
2. The engineer builds the file. The Lead records its SHA-256 digest, the file it replaces and the devices. A new file is a new digest and record.
3. If the change touches a radio, a power part, a safety function or the enclosure, or firmware that controls one, it goes to Quality and to the qualified person for the certificate question (rule 18) before R3. A supplier or part change goes to Operations as a change notice.

**Accepted** when a reader can name the requirement, the revision, the digest and the devices. **Stops** if the revision is Unknown or the certificate question is unanswered. **Needs a person:** the owner marks the change do. **Next:** R2.

### R2 Test on the bench and prove the way back

**Trigger:** a recorded change, or a revision that changed. **Inputs:** the file, the rig register, a spare bench board of this revision and a known-good file for it.

1. In SHADOW only read: simulate, fill the approvals and run the model. The way back is a known-good file for this hardware revision (the last released one, or the factory image). A new revision with none has no way back and no update: record it as Unknown and return to R1.
2. First, the recovery test. It is a write, so it has its own small approval on the form (purpose: recovery test): one spare board the business can afford to lose, the known-good file, a named bench person and no device in the field. The owner moves the route out of SHADOW for this write only. The board may hold a deliberately broken file; the test shows that the known-good file brings it back and it starts and works. The verifier records PASS, FAIL or NOT CHECKED with the digest, the revision, the date and time and who tested. A record for another file or revision does not count, and the file is never its own way back.
3. Then, with that PASS, the bench test of the new file. It is a write too, with its own approval (purpose: bench test) on the same kind of spare board. The verifier repeats the digest, reads the raw readings and records PASS, FAIL or NOT CHECKED for this exact digest and revision, with date, time and tester. A changed file needs its own bench PASS. Where mains voltage, a battery, heat, movement or radio is involved, a risk assessment and a tested stop that works without the agent come first.

**Accepted** only when the verifier has recorded PASS for the recovery test and for the bench test of this file and revision; only these open the way to an update. FAIL or NOT CHECKED goes back to R1 or R2, and R3 does not start. **Stops** on a missing reading or a stale revision. **Needs a person:** the bench person at every write. **Next:** R3.

### R3 Flash the first unit

**Trigger:** R2 is accepted with the verifier's PASS, and the owner has named the decider, the verifier and the bench person, none of them the author. **Inputs:** the [flash approval](FORMS/FLASH_APPROVAL.md), filled and frozen.

1. The decider is a person who did not write the change. They read the form (one file by digest, one device, one window, the limits, the verifier's recovery record and the later bench record, the hazards, and for a device in the field, the business's own included, IT's confirmation of the digest) and sign it or send it back.
2. Just before acting the agent checks the form again against the file in hand, the device read, the time and the readings, and runs [policy_model.py](policy_model.py)'s gate. A refusal ends the route. "Conditions met: a person decides" is not permission by itself: the decider's signature on this form is.
3. The bench person named on the form is at the bench. The agent writes once and the readings are watched: one before, one inside, one after, and no gap over the form's limit. Any reading outside the limits, a missing one, a different file, device or revision, or a halt stops the write. The bench person removes power if the form says so.
4. The device is read back and the digest compared. The verifier records the result. An unknown result keeps the device reserved and is reconciled before anything else is done (rule 9).

**Accepted** when the device is read back with the expected file and the record names the next owner and date. **Stops** on any deviation. **Needs a person:** the decider and the bench person, always. **Next:** R4, or R1 after a failure.

### R4 Flash a small batch, and decide whether to go wider

**Trigger:** R3 read back clean. **Inputs:** a new approval naming at most five devices and the counts from R3 on the [flash approval](FORMS/FLASH_APPROVAL.md).

1. The batch has its own approval, naming each device, with the first unit already confirmed. A device is written only when the one before it is confirmed. The named bench person is present at every unit, and IT confirms for each device in the field.
2. After the batch, count from the devices, not the logs: written, read back clean, failed and silent. A silent device is not a success, and a failed one is stranded until recovered (R6).
3. Only when the first unit and every device of the batch came back clean may the named decider, a person who did not write the change, be asked whether to go wider. A wider step is a new decision with its own size and window, carried out under the business's own release control, not this playbook's gate.

**Accepted** when the counts are on the form and the decision is recorded. **Stops** on any failed or silent device. **Needs a person:** the decider, for each approval and for the wider step. **Next:** R6, or the business's release control.

### R5 A device at a customer (optional)

**Trigger:** the owner wants to update a device that a customer holds. **Inputs:** the customer's recorded consent, the way back and an own unit of the same revision.

1. The relationship owner records that the customer consented to this change on this device, and how they can refuse. An agent never writes this record.
2. The qualified person checks how and where the device is used. A person must be present with the device, and if nobody can be, nothing is written. IT confirms the digest, as for every device in the field.
3. An own unit of the same revision has been updated and read back, and the way back works without the customer's help. The approval names the device and the consent record.

**Accepted** when consent, safety check, way back and own unit are each recorded. **Stops** if any is missing or the customer withdraws. **Needs a person:** the decider, the relationship owner and the qualified person. **Next:** R3 for this device, then R6.

### R6 Review faults and stranded devices

**Trigger:** the weekly review, a fault report, a device that did not answer, or a stop on deviation. **Inputs:** the register, the approvals and the readings.

1. List each device that failed, stayed silent or stopped the write, with its revision, file and readings. A stranded device is never dropped from the count.
2. Quality gets the affected revision, Customer experience the fault and the customers who hold the same revision, the engineer the readings, the same hour (rule 15).
3. The Lead proposes one change to the way of working for each cause and checks last week's.

**Accepted** when each stranded device has an owner and a date, and the cause is recorded or marked Unknown. **Needs a person:** the owner decides to resume a halted route. **Next:** R1 at the next change.
