# Deployment and recovery

Template: DEPLOYMENT v1

## First week

1. Do the first-week setup of GOALS, LOOPS and GRAPHS in MASTER_PLAYBOOK.md.
2. Fill the private profile ([FORMS/PRIVATE_PROFILE.md](FORMS/PRIVATE_PROFILE.md)) and name the people. Send one test urgent warning from the agent to its recipient and to the fallback, and have each confirm. Repeat it with the usual recipient unavailable, and once for a saved item in `protected-findings` that the independent person opens.
3. Build the register of devices and revisions, marking each unit's revision known or Unknown.
4. Run R1 and R2 in SHADOW on one real change, with a simulator and no device touched. Fill one flash approval and run the offline model on it, including a form that must be refused.
5. Test the stop on a spare board: the person at the bench removes power during a dry run that writes nothing.

## Capability register

For each system and route record: the identity in use, what it can read and write, proof of what it cannot do, the scheduler or NOT AUTOMATED, limits, how to stop it, its owner and the fallback, as observed. Limits special to this function: the agent holds no signing key and no credential that reaches a customer's device; the flashing tool accepts only a released file and the devices on the approval; the rig has a power stop and a halt the agent cannot set back; and the readings (supply voltage, temperature, time) come from instruments, never from the agent's own log.

## Phased enablement

| Phase | What is allowed | Evidence to move on | Who decides |
|---|---|---|---|
| 0 DISABLED | Nothing | Profile and people named | Owner |
| 1 SHADOW | Read, build, simulate, fill approvals and run the model with no write | The first-week setup in MASTER_PLAYBOOK.md is done with evidence | Owner |
| 2 SUPERVISED narrow writes | Two writes, each under its own small approval and the named bench person, on one spare board of the revision: the recovery test, then the bench test of the new file. Nothing else | The owner approves this phase; people, limits, a known-good file and a tested stop are in place | Owner |
| 3 SUPERVISED first unit and batch | The first unit on one own board, then a small batch, one decision between stages | The verifier's PASS for the recovery test and for the bench test of this file, and the flashing tool enforcing the approval | Owner, with the decider |
| 4 SUPERVISED customer device | One customer's device with consent, safety check and way back | Three clean small batches and an own unit read back | Owner, with the relationship owner and the qualified person |

Go back to SHADOW when a write is made outside an approval, a reading is missing, a device is stranded, the tool or rig changes, or the role, system or provider changes (qualify again). No phase gives unattended use.

## Emergency stop

The bench person removes power, and the owner or the deputy sets the halt and revokes the agents' own identities and their write access to the flashing tool. The halt is a switch outside the agents, and an agent never clears it. Test the stop once before phase 2 and then every quarter. After a stop, drafting may continue and no further write is made. Each device that was being written is read by a person with power safe, and its state recorded before it is touched again. The Lead reconciles, and the owner decides when to resume.

## Recovery and resume

After a crash, restart, restore, brown-out or outage: check the register and open approvals against their sources; check every window and way-back test; find out, from each device, whether a write began or finished, and reconcile that before anything resumes; confirm the owner's mandate is current and no new hold was added; run any missed loop. A resume note is a hint, never authority. An approval whose window has passed is dead and never replayed; a new one is asked for.
