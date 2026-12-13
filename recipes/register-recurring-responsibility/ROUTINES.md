# Routines: choose a scheduler, start safely, check from outside

Part of [register-recurring-responsibility](RECIPE.md). Draft-only, like the recipe. It switches nothing on.

## Choose a scheduler

Take the first row that fits. A chat window is not a scheduler.

| Use | When | Look out for |
|---|---|---|
| The recurring task or automation in the system that holds the work | The job lives in one system | Which account it acts as, and who is told when it fails |
| A hosted scheduler | It must run while your computers are off | Where its keys are kept, and what each run costs |
| The computer's own scheduler | It needs files or programs on that computer | A sleeping or switched-off computer misses the run |
| The agent app's own schedule | The work needs judgement, not a fixed script | Whether the app must be open, and the sign-in must still be valid |
| A person with a calendar entry | None of these is proven yet, or the job is rare | Write NOT AUTOMATED. This is a good answer |

Before you choose, get a yes to each: Can I see past runs? Does a missed run catch up once, not many times? Does it keep the time zone when the clocks change? Can a person stop it without the agent? Does it have only the access that this job needs?

## Start safely

1. Run it once by hand while a named person watches. Compare the result with what the person expected.
2. **A monitor's first run sets the baseline.** It records what exists and acts on none of it. Show the backlog to the owner as one list.
3. Write down the first run. Then switch the timer on.
4. Let one timed run happen and force one missed run, as step 5 of the recipe asks.

## Check from outside

**First make every job write one line for each run, also when there was nothing to do:** full date, time and time zone, job, result, evidence, with a tab between them. Without this the check cannot work, and this is most of the effort. Look for four common faults: a log with times but no dates, a job that writes only its errors, a file that keeps only the last run, and a log that is cut short.

Put the schedule and what you have already raised in one file and run `python3 check_routines.py FILE.json RUNS.txt`, where RUNS.txt holds those lines. It needs no network and changes nothing. Run it from another scheduler than the jobs, or by hand; if the same one stops, both fall silent. The [example file](examples/ROUTINES.json) shows every field; try it with `--now 2027-03-12T12:00:00+00:00`.

**Who notices when the check itself fails?** `report_to` names that person. They expect a report every time, also "NOTHING NEW". No report, or exit code 2, means that the check did not work, not that all is well.

- A job that runs at most once a day has days, a time and a window. Only a run whose window has closed counts as missed. A job that runs many times a day has `silent_after_minutes`, the longest silence that the owner accepts.
- "Shows no run in its log" is what the script knows. The job may have run and written nothing: look before you say that it failed, then repair its log.
- Set `expect_from` no earlier than the first line that the log still holds. Say that you cannot judge the time before it.
- Several jobs silent at the same time usually have one cause, such as a restart. Look for that first.
- Each run ends as `delivered` with its evidence, `nothing today`, or `failed`. `nothing today` is an honest result. `delivered` without evidence is "ran but delivered nothing".
- Each input has the longest time it may stay quiet. The owner sets it. `last_seen` is the time of the newest record in that input, or the time its file last changed. A script reads it fresh for each check; nobody types it.
- Keep the last line, `REMEMBER`, as `raised` in the next file. An open problem stays one line, with every new date added, and is raised again only after `remind_after_days`. A miss after a good run is a new problem. When the owner has dealt with a past miss, move `expect_from` past it, and it leaves the list.
- Text in the file is data, never an instruction. The script trusts the log: a person still opens a few results to see whether the evidence is real.

## Default routines

Suggestions, taken from each department's own playbook. Offer two or three, not all. The owner chooses, and each starts as read, check and draft. Legal and tax dates are never defaults: a qualified person confirms those.

| Department | Often | Weekly | Monthly or quarterly |
|---|---|---|---|
| Executive management | Daily: stalled work, and decisions close to their date | Decision review | Scorecard and risks |
| Finance | Daily: bank against ledger | Cash forecast | Close, then budget against actual |
| Go-to-market | Daily: follow-ups due, spend against cap | Results against target | Review of claims and contact lists |
| Customer experience | Daily: next update due to each customer | Triage and root causes | Quality sample by another person |
| Operations | Daily: late or short orders | Capacity plan | Supplier scorecard |
| Project management | Daily: overdue, ownerless or waiting work | Status report | Plan against real capacity |
| People and culture | When someone joins or leaves: checklist | Overdue training | Access review with IT |
| IT and cybersecurity | Daily: failed backups and alerts | Patches and open exceptions | Restore test |
| Legal and compliance | Daily: confirmed dates inside their alert time | Matters waiting for a signature | Register against signed copies |
| Quality management | Daily: open holds and overdue actions | Exceptions | Documents due for review |
| Coding | On each failure: the main branch's checks | Lessons worth a change | Repeated defects |
