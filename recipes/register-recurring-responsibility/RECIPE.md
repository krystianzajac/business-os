# Recipe: register a recurring responsibility (v0.2.0-rc.2)

| Field | Value |
|---|---|
| ID, revision, status | `register-recurring-responsibility`, v0.2.0-rc.2, candidate |
| Classification | missing |
| Classified by | missing |
| Checked by | missing |
| Record | missing |
| Status | draft-only |
| Owner, approver | The function lead agent registers; the responsibility's accountable owner approves the record; a qualified owner confirms any statutory or contractual date and applicability |
| Capabilities | `workspace.write` for the function's register; read access to native calendars, task boards, the role register and authoritative sources; `calendar.event.write` only where the mandate allows creating fallback entries |
| Policy pins | Common architecture v0.2 (GOALS, LOOPS, GRAPHS; task and action states) |

**First step: if Status says draft-only, prepare and show, and stop before any effect.**

## Outcome

Every recurring responsibility a function carries has one canonical schedule, an accountable owner and deputy, a verified source, acceptance evidence and an honest automation status, so no occurrence is silently forgotten and none is counted done without evidence.

## When to use, and not

Use at onboarding, when a function is installed, when a contract, entity or law creates a new dated duty, and when one ends. Do not use it to create a second tracker: if a reliable native recurring task or calendar already holds the schedule, point to it. Do not use it for one-off project tasks with no recurrence or external deadline (use the board), and never to assert a statutory deadline nobody has verified.

## Roles and reserved decisions

- Function lead agent: discovers, drafts records, runs checks, proposes changes.
- Accountable owner: approves the record and acceptance evidence; decides cadence for optional routines.
- Qualified owner: confirms statutory or contractual applicability, dates and counting rules.
- Reserved to humans: confirming an obligation applies; dropping, deferring or rebaselining a protected obligation; any filing, signature, payment or publication the occurrence leads to.

## Steps

1. **Discover.** Inventory what already recurs: native calendars, recurring tasks, scheduler jobs, the operating rhythm, registers (for example obligations and renewals, content calendar), contracts and the owner's own list. Ask the owner what they chase by hand. Record each as found, with its current system.
2. **Suggest.** Compare with the department's row in the [default routines](ROUTINES.md#default-routines). Offer missing items as suggestions; mark each as confirmed obligation or optional routine. Never add an obligation the business has not confirmed.
3. **Register.** Fill one [responsibility record](templates/RESPONSIBILITY_RECORD.md) per responsibility: owner and deputy from the role register, entity, jurisdiction, IANA timezone, authoritative source with retrieval date, the schedule rule or verified due date, lead time, dependencies, route and mandate, acceptance evidence, catch-up policy and protection. Unverified dates are PROVISIONAL and use the conservative earlier date.
   **Every rule names its mechanism and its trace.** A written rule such as "record lessons the same day" lapses when nothing checks it. Name what makes it happen (a scheduled routine, a required field or a reviewer's check) and the trace each run leaves, "nothing today" included. The regular review counts missing traces. Where a routine can draft the record, it drafts and the owner confirms.
4. **Choose one canonical schedule.** Keep a reliable native schedule; otherwise create one in the system the business already uses ([how to choose a scheduler](ROUTINES.md#choose-a-scheduler)). Every other view references it.
5. **Verify automation honestly.** AUTOMATED needs a scheduler reference, an independent missed-run check (watchdog, native alert to the owner or a human-started sweep) and a passed drill: let one occurrence fire, and force one missed wake. Otherwise set NOT AUTOMATED, name the human who starts it and create a fallback calendar entry with an alert to that human.
   **The first run is supervised.** Switch a timer on only after one run that a named person watched. A monitor's first run only records how things are now: it acts on nothing it finds, and the owner decides about the backlog.
6. **Run occurrences.** Each occurrence gets an [occurrence record](templates/OCCURRENCE_RECORD.md) with ID `<responsibility ID>:<nominal date>`, so duplicates are refused. Move it through the states listed in that record. Complete only on the acceptance evidence; a sent reminder or fired trigger is not completion.
   **Anything sent is a duty of its own.** Before sending, write what happens if the answer is yes, no, silence or a failed delivery, who does it, and the date to give up. Sending it again needs the same approval as the first time.
7. **Handle exceptions.** Missed: record it, keep the obligation open, alert owner then deputy by consequence and lead time. Unknown after a crash: reconcile by read-back before any retry. Owner absent: the deputy acknowledges and takes the occurrence.
   **Check from outside.** A job cannot report its own silence. Separately from the jobs, on its own schedule, run [check_routines.py](check_routines.py): it compares what was due with what ran. Each job must first write one dated line for each run, also when there was nothing to do. It reports apart: no run in the log, did not finish, and ran but delivered nothing. It also reports an input that has gone quiet, because a job that reads an empty feed looks healthy. It remembers what it has raised, so an open problem is one line and not a new alarm every day. Name the person who notices when its report does not come ([how to use it](ROUTINES.md#check-from-outside)).
8. **Review and retire.** At each record's review date, recheck source and applicability. Propose changes or retirement with evidence; protected obligations change only on a recorded decision by the owner with authority. Retired records stay readable with the reason and decision reference.

**Ad hoc commitments: register at creation.** A handoff, a question to a lead or a promise of later action ("I will check after the deploy") is a one-off responsibility. Register it in the same step that makes it, through the one helper the agent cannot skip: owner, due time, kind (handoff, question or promise), the work reference it belongs to and the evidence that closes it. It then follows steps 6 and 7 like any occurrence. A check compares live workers with open registered records, and a task the agent announced but never registered counts as dropped. An instruction to keep promises is not enough; agents can have one and register nothing. So a plain scheduled script, not a model, reads the register, finds what is past its due time and tells the owner, then the deputy, in fixed wording. Where messages can be read, it also counts promises made against promises registered: many messages and no registered promise is a fault to look into, not a good week. Draft-only does not stop writing that record in a preparation register the owner has authorised for it, used only by the owner and their agent and acted on by nothing else (no scheduler, notification or other person): write it there in the same step. Before the first write, read what the workspace says acts on the register; where it sits does not show that. Otherwise, or if you cannot tell what acts on the register, show the proposed row and wait for the owner. Draft-only still stops every external effect: sending, paying, signing, publishing, or adding an entry to anyone's calendar.

**Meetings the agent will attend.** Booking one also creates, in the same step, the action that makes the agent join at the start time. A check compares its coming meetings with its planned joins; a meeting with no join is flagged.

## Acceptance evidence

For each function: a list of responsibility records, each with owner, deputy, source, schedule and automation status; for each AUTOMATED record, a drill result showing a fired occurrence and a detected missed wake; for each NOT AUTOMATED record, the named human and fallback entry. Spot-check: pick three recent occurrences and find their evidence.

## Failure handling

Source unknown or jurisdiction unrecorded: keep PROVISIONAL, block protected status, continue preparation and ask the qualified owner. Two schedules found for one responsibility: pick the authoritative one with the owner, point the other to it or remove it. Drill fails: set NOT AUTOMATED until it passes.

## Limits

This recipe grants no authority and creates no statutory calendar. Dates, deadlines and applicability come from the authoritative source or a qualified adviser. Evidence level: SPECIFIED; not yet observed in operation.
