# First hour

Template: BOOTSTRAP/FIRST_HOUR v1

## Who uses this

Used by the owner and the Hardware Lead when installing the playbook. If the business already keeps a device register and a bench routine, audit only the gaps and keep what works. The first hour changes nothing outside the private workspace: read access only, no write to any device, every route in SHADOW. **The owner need not fill a form first.** The Lead works out answers from the existing records and asks only what blocks it, usually question 4 or 6.

## Owner questions, with safe defaults

| # | Question | Safe default if unanswered |
|---|---|---|
| 1 | Who is each person in "People and routes" in AGENTS/README.md, the independent person included? | Nothing goes live until every row has a name |
| 2 | Which devices and revisions are in scope, and which are the business's own bench boards? | One invented device type; no real device |
| 3 | Where are the register of devices, the change records and the decision queue? | The existing ones. If none, a plain list in the private workspace |
| 4 | *Owner decides:* who decides each flash approval, and who is at the bench? | Nobody who wrote the change decides it. No write until both are named |
| 5 | How is each device type recovered if a write fails, and has that been tested? | Untested means no update. The recovery test comes first, under its own approval, on a spare board of the same revision; a new revision with no known-good file has no way back |
| 6 | *Owner decides:* the supply voltage and temperature limits for each device type, and the longest time window | None assumed. Without limits no write is approved |
| 7 | *Owner decides:* which hazards the business has (mains voltage, battery, heat, movement, radio), and who is qualified for each | A hazard with no qualified person: the device is not touched |
| 8 | Does any device sit at a customer, and is there consent on record? | None are touched |
| 9 | Who owns Quality, Coding, Operations, Legal and IT for this product, and who covers absence? | Name the missing responsibility on the task and defer that handoff |
| 10 | Where do urgent matters go, and who can set the halt and cut the power? | The recipients in AGENTS/README.md. Nothing live without cover; loops NOT AUTOMATED |
| 11 | Where do the keys live, and who signs? | Not in this team. IT confirms before any signing |

## First-hour checklist

- [ ] Find the owner's device register, change records and decision queue; note which are missing
- [ ] Record what the agent may read and what it may not (rig readings, customer data)
- [ ] Count the devices and how many have a revision the business can name
- [ ] Find out, for each device type, how a failed write is recovered, and whether that was ever tested
- [ ] Set up the update check: the shared recipe [stay-current](../../../recipes/stay-current/RECIPE.md), weekly or daily as the owner chooses
- [ ] If more than one agent or session works for the owner: set up the shared page, the list of decisions, a chair and an outside reviewer in ten minutes (`RECIPES/work-with-other-agents/templates/SET_UP_IN_TEN_MINUTES.md`)
- [ ] Name the first safe piece of work: build and simulate one change, fill one flash approval and run the model on it, and write nothing

## Before any route leaves SHADOW

- [ ] The first-week setup of GOALS, LOOPS and GRAPHS in MASTER_PLAYBOOK.md is complete, with evidence
- [ ] The owner has named who decides each flash and who is at the bench, and the limits for each device type, or the routes that need them stay DISABLED
- [ ] For the recovery test only (R2 step 2): the private profile exists, a spare board of the revision and a known-good file are found, and the owner has approved that one narrow write
- [ ] The flashing tool refuses a file or device that is not on the approval, or the write stays with a person
- [ ] A verifier and the independent fallback are named and tested once
- [ ] The halt and the power stop work without the agent and have been tested once
- [ ] Each loop is NOT AUTOMATED with a named starter, or has a tested scheduler

## Before the first update

- [ ] The verifier has recorded PASS for the recovery test on this revision, and the bench test of the exact file has its own PASS (R2); until then nothing more than those two narrow writes is approved
