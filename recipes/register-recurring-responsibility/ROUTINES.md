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

Export three things to one file: the schedule, the run log and what you have already raised. Run `python3 check_routines.py FILE.json`. It needs no network and changes nothing. Run it from another scheduler than the jobs, or by hand; if the same one stops, both fall silent. The [example file](examples/ROUTINES.json) shows every field.

- Only a run whose time window has closed counts as missed.
- Each run ends as `delivered` with its evidence, `nothing today`, or `failed`. `nothing today` is an honest result. `delivered` without evidence is "ran but delivered nothing".
- Each input has the longest time it may stay quiet. The owner sets it.
- Keep the last line, `REMEMBER`, as `raised` in the next file. An open problem is raised again only after `remind_after_days`. A solved one leaves the list, so it counts as new if it returns.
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
