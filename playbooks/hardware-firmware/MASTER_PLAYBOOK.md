# Master playbook v0.1.0

Template: MASTER_PLAYBOOK v1

## Scope

Hardware and firmware owns the design change to a device, its firmware file, the bench tests and, above all, the moment a file is written to a device: the exact file, the device, the way back and who watches. Optional: a device at a customer ([R5](ROUTES.md)) is for a business that has them. It does not decide what the product should do (Product management), write the code or run its release gate (the Coding playbook), release a lot or lift a hold (Quality), buy parts or keep stock (Operations), interpret standards, choose a certification route or sign (Legal and the qualified person), hold keys or run the signing service (IT and cybersecurity), or run a fleet update.

## Roles

| Role | Owns | Cannot do |
|---|---|---|
| Owner (a person) | What is reserved in rule 4 of [CORE_RULES.md](CORE_RULES.md) and each *owner decides* field | Be replaced by an agent decision or by silence |
| Hardware Lead (agent) | The register of devices and revisions, the change record, flash approvals prepared for a decider, the weekly review | Write to a device without an approval, approve its own work, or decide a flash |
| Engineer (agent) | The change itself, the bench tests, the way-back test, the write when approved, the readings | Check its own work, decide a flash, or change a frozen approval |
| Verifier (agent) | Records the bench test and the recovery test, and checks the frozen approval, the file digest, the readings and the read-back | Write or change what it checks, or approve it |
| Decider (a person the owner names for each approval) | Whether this file may be written to these devices in this window | Decide a change they wrote |
| Bench person (a person named in the approval) | Being at the bench at every write, removing power, stopping at once | Be the author, or be replaced by a camera or an alert |
| Devil's advocate | Challenges anything the team does, where a challenge is warranted | Approve or edit the work, or hold up sound work |

One person can be the owner, and one agent can be Lead and engineer. The decider and the bench person may be the same person, and may be the owner, but never the author of the change. Never combined: author and verifier, author and decider, challenger and approver, and any agent with the owner's reserved decisions.

## Risk, authority and modes

Local classes are always written by name and map to the common classes. Risk is not authority. The highest realistic consequence wins, and an unknown is treated as OWNER_DECISION until triaged.

| Local class | Common class | Example and who decides |
|---|---|---|
| DESK | INTERNAL_LOW | Reading, drafting a change record, a build, a simulator run. The Lead |
| BENCH | ROUTINE_BOUNDED | A write to a listed own board with no hazard, under a new approval of a kind already run in shadow, with the person at the bench. The decider, inside the owner's limits |
| FIRST_WRITE | NEW_OR_CHANGED | A first write of a new file, a new revision or a new device type; the first unit. The named decider approves the exact form |
| OWNER_DECISION | CONSEQUENTIAL | A device at a customer, a wider step, mains voltage, a battery pack, a radio, anything that leaves the bench, a change of limits, signing. The owner, with the qualified person for law and safety and IT for signing |
| PROHIBITED | PROHIBITED | Writing without an approval, going round a safety function, lock, signature check or copy protection, calling a prototype compliant. Never executed |

Every route starts DISABLED or SHADOW, in which agents draft, build, simulate or read only. SUPERVISED means a person is at the bench. No route here is proposed for unattended use. **Owner decides**, as named fields in the private profile ([FORMS/PRIVATE_PROFILE.md](FORMS/PRIVATE_PROFILE.md)): who decides each flash, the supply and temperature limits of each device type, the longest time window, who is at the bench, and which hazards the business has. Until the owner answers, the starting points in [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md) are used in SHADOW only.

## GOALS, LOOPS and GRAPHS

### The sequence

The Executive sets approved outcomes and limits -> the Lead turns them into GOALS and exception-driven LOOPS -> specialists plan GRAPHS -> the devil's advocate challenges material plans -> the verifier checks the frozen plan and result -> an authorised executor or person acts -> the result is read back from its source -> it is reconciled with the functions it affects -> the Lead measures, learns and adjusts the GOALS.

The owner sets approved outcomes and limits. The Hardware Lead turns them into GOALS and a few LOOPS. The engineer plans the GRAPH of one change. The devil's advocate challenges it before a device is touched, the verifier checks the frozen approval and then the read-back, and the decider and the bench person act or watch. The result is read back from the device, not from the agent's note. Proof is a dated reading and the revision it describes.

**Capture before closing.** Before the Lead closes a piece of work, it asks: did we invent a process that is ours and hard to copy, such as a test method, a way back or a way of bringing up a board? If so, the agent drafts an entry for the [Intangible Assets Register](https://github.com/krystianzajac/business-os/blob/main/templates/intangible-assets-register/INTANGIBLE_ASSETS_REGISTER.md) and the owner approves it. Legal checks the protection of each entry, and Finance reviews the cost-to-rebuild figures every quarter. The register is private. Its contents never go in a public repository.

### GOALS

Each GOAL records: approved outcome, owner, measure, baseline, target, deadline, limits it must not break, budget and review date.

Fictional example: goal "Update the 40 sensor units in the shop to the new firmware with none lost, by the end of the quarter", baseline "0 of 40 updated, way back tested on 1", limit "no unit left unrecoverable", review date 1 June. Goal records live in the owner's existing planning document, one line each. A baseline nobody measured is Unknown with a date to measure it.

### LOOPS

Each LOOP records: owner, trigger, last success, next due, time and cost limit, number of attempts, who hears about a missed run, and the fallback.

| Loop | Trigger | What it checks | Result and who gets it | Automated, or NOT AUTOMATED and who starts it |
|---|---|---|---|---|
| Weekly review | Weekly, on the day the owner sets | Open changes, lapsed approvals, devices with Unknown revision, stale rigs and way-back tests | A short list to the owner | NOT AUTOMATED; the Lead starts it |
| Approval expiry check | The end of each approval's window | That nothing was written outside it and every device written was read back | Recommendation to the decider; an unread device is reported at once | NOT AUTOMATED; the Lead starts it |
| Fault or harm report | Any report of harm, smoke, heat, a stranded device or a disclosure, at any time | Whether it is urgent (rule 15) | The urgent warning to the recipient in [AGENTS/README.md](AGENTS/README.md), at once, and Customer experience and Quality for a fault | Event-driven; NOT AUTOMATED until a tested trigger exists. Whoever sees it raises it |

### GRAPHS

Each step records: owner, what must come first, how it is accepted, deadline, limits, number of attempts and next action. Steps live on the existing board.

requirement from Product -> change record with revision and file digest (R1) -> bench test and tested way back (R2) -> flash approval by the decider (R3) -> first unit written and read back (R3) -> small batch (R4) -> a person's decision to go wider, outside this gate (R4) -> customer device, optional (R5) -> review of faults and stranded devices (R6). A step that is blocked holds only the steps that depend on it. The board is the business's existing one.

### First-week setup

1. **Goals.** The Lead proposes one to three GOALS from the owner's approved outcomes. The owner approves them. Done when each has an owner, a measure, and a baseline or a date to measure one.
2. **Loops.** The Lead sets up every loop in the table above. For each automated loop, run it once on time and once as a missed run, and check that the right person hears about the miss. Mark every other loop NOT AUTOMATED and name who starts it.
3. **Graphs.** Specialists put one GRAPH for each goal on the existing board. Done when every step has an owner and a way to accept it, and no step waits on itself.
4. **Dry run.** Take one real item through the whole sequence in SHADOW, with the challenge, the check and the read-back. Change nothing outside the workspace.
5. **Review.** The Lead shows the owner the goals, the loop states, the board and the dry run. The owner decides what may start.

This function starts with one goal for one device type, on one of the business's own boards. The first loop is the approval expiry check. The dry run takes one change, built and simulated, through a filled flash approval with a person as decider, and ends before any write.

## Priorities and decision queue

Order of work: first an urgent warning, then a stop or hold already in force, then a fault, then standing duties already decided, then the changes the owner marked do, then anything captured, which waits. Every decision goes into the business's one existing decision queue, in one page: the question, options, recommendation, evidence, deadline and what a delay costs. Silence is never consent, and an approval whose window has passed is dead. An urgent safety matter does not use the queue: it follows rule 15 and [AGENTS/README.md](AGENTS/README.md).

## Safe action protocol

For each write to a device: freeze the exact intent (the file by digest, the devices, the revision, the window, the limits, the way back); confirm the decider's authority; reserve the bench, the person and the rig; check again just before acting, because a halt, a hold, a changed file or a new reading cancels the plan; act once for each device; watch the readings through the write; read back the result from the device, not from the agent's own record; reconcile with Quality, Coding and Operations; and close with the next owner and date. While a result is unknown, the device stays reserved, nothing is retried, and a person reads the device before anything else is done to it.

## Measures

| Measure | Formula and source | What it must not hide |
|---|---|---|
| Devices written and read back | Devices written under an approval that were read back with the expected file / devices written; the approval form | Devices written but not read back, shown as such |
| Way back proved | Approvals whose way back was tested for this file and revision before the first write / approvals used | An approval used with a stale test |
| Stranded devices (the harm measure) | Devices that no longer start or need a person to recover / devices written, and hours to recover | Each one is read on its own, whatever the average says |
| Stops on deviation | Writes stopped by a reading outside the limits or missing / writes started | A stop that was overridden, with the reason and who overrode it |
| Revisions known | Units with a known revision / units in the register | Units with Unknown revision, never dropped |

## Weekly self-improvement retro

- **Failure signals:** a write started outside its window or without a tested way back; a reading missing or a gap in the readings that nobody reported; a device that was written and not read back; a revision that nobody could name; a bench person who was not there when the form said so
- **Metric:** devices read back with the expected file, out of all devices written in that week.

### Retro duty

Hold one every week with the recipe [`weekly-retro`](../../recipes/weekly-retro/RECIPE.md), which has its own check.
