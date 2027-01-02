# Recipe: know what nobody is watching (v0.1.0-rc.1)

| Field | Value |
|---|---|
| ID, revision, status | `know-what-nobody-is-watching`, v0.1.0-rc.1, candidate |
| Classification | repeat, sources, unattended |
| Classified by | missing |
| Checked by | missing |
| Record | missing |
| Status | draft-only |
| Owner, approver | The person who runs the always-on agent owns the list and the monthly test; the business owner decides what is too old, how much early warning is enough and who is told |
| Capabilities | `workspace.read` of the list, of the note of warnings sent, of the agent's configuration and of the providers' public notices; `workspace.write` for the list and the note of warnings sent only; no change to any model, key, schedule or backup |
| Policy pins | [Recipe contract](../recipe-contract/CONTRACT.md) v0.1.0-rc.1; the business's own rules on who may be woken and when, which win where they differ |

**First step: if Status says draft-only, prepare and show, and stop before any effect.**

## Outcome

Whoever runs an always-on agent keeps one list of everything it depends on, with an owner and a check for each row, and sees at once which rows have no check, which have a last good result that is too old, and which checks were never seen to fire. See the [filled-in example](templates/EXAMPLE_LIST.md).

## When to use, and not

For any agent that runs without a person watching: models, fallbacks, credentials, credit, quotas, backups, scheduled jobs, memory, delivery channels and the monitors themselves. Not a replacement for the checks, which stay where they are. This looks at coverage: what could fail today without anyone being told. Not for an upgrade (use [`agent-runtime-upgrade`](../agent-runtime-upgrade/RECIPE.md)), nor for a duty that recurs on a schedule ([`register-recurring-responsibility`](../register-recurring-responsibility/RECIPE.md) holds its owner, source and proof), nor for new versions of Business OS ([`stay-current`](../stay-current/RECIPE.md)). For the host's own watchdog and the logs, backups and recovery of a system, see [the watchdog setup](../../playbooks/coding/CONTROL/WATCHDOG_SETUP.md), [observability and recovery](../../playbooks/coding/OPERATIONS/OBSERVABILITY_AND_RECOVERY.md) and the [IT and cybersecurity playbook](../../playbooks/it-cybersecurity/START_HERE.md).

## Steps

1. [agent] **Write the list.** One row for everything the agent depends on, found by reading its configuration, its scheduler and its accounts, not from memory. Each row: what, kind, owner (a role), the check, the age at which the last good result is too old, when the check was last seen to fire, and what the person does then. A row with no check stays on the list and is shown as a gap and counted, never left out.
2. [person decides] The owner confirms the rows, the owners and the limits of age. A limit is the longest the business can live with, not the longest the check has so far run.
3. [agent] **Models, APIs and versions.** Each week compare the models, APIs and versions in use with the providers' retirement notices and their live catalogue. Warn early, to the owner, with the date and a replacement that has been tested on the agent's own work. Never switch by itself: an untested replacement can cause the same outage.
4. [agent] **A fallback counts** only with a successful call within the last two hours, enough credit now, and no shared vendor, account or billing with the primary. An older success, or a second key on the same account, is not a fallback. A row for a fallback shows all three, and the script refuses a fallback whose limit is longer than two hours.
5. [agent] **Watch the age of the last good result, not only errors.** "Last good backup: 26 hours ago" catches a job that failed, one that never ran and an alert that never arrived. Run the check each day and keep its output: `python3 watched.py check dependencies.jsonl`. Exit 0 is a quiet day, 1 means there are lines to act on, 2 means the check could not work. Backups also get a restore test: the newest copy restored into a scratch place, each month, and the date and result written on the row. A warning that only the owner can act on, seen in any check, also one that passed, goes to the owner the first time: note it with a date to ask again in a file of its own beside the list, not on a row, because the script refuses a field it does not know. Read that note at every check, before you report. Until the date repeat it only if it changes or gets worse, and then at once. The first check that works on or after the date raises it again if it is still there, so a missed day loses nothing, and sets the next date.
6. [agent] **Spend is a signal.** A change in daily spend, up or down, beyond the owner's limit is a line for the owner. Often it is the first sign of a task that retries or fails. Compare cost, errors, speed and quality before an upgrade, and again a day and a week after; "stable" is not "unchanged".
7. [agent] **One daily report, also on a good day:** the list's counts, and each line from step 5 that is new, worse or due again, with what the owner should do. Lines the owner already has appear only as a number with the next date; the full output of the check stays in the record. Its absence raises an alarm by a route that does not depend on the agent: a scheduler or service elsewhere, which tells a person when the day's report has not arrived.
   Example, a quota with no limit set. Monday: "New: no limit on the mail quota. Please set one. I'll ask again on Friday." Tuesday, unchanged: "1 warning waiting, next on Friday." Wednesday, the quota is 95% used: "Worse: the mail quota is 95% used and has no limit. Please set one today." Friday's check did not run; on Saturday: "Due again: no limit on the mail quota."
8. [person] **Once a month, break one thing on purpose** in a safe place (a copy, a test account or a test channel, never the live one), and see that a person hears about it in time, in plain words, with the action to take. Write the date on the row. A check that was never seen to fire is unproven; the list shows it.
9. [person] **When a row's check fires,** the person follows the action on the row, and changes the row only with a reason. A row is never removed to make the count smaller.

## The script

`scripts/watched.py` reads the list, one file with one JSON object per line, and prints one line per gap (`GAP`), per row whose last good result is too old or missing (`OLD`), per check never seen to fire (`UNPROVEN`) and per time in the future (`CLOCK`; up to five minutes ahead is allowed, because two clocks can differ), and a last line with the counts. It sends nothing and changes nothing. It sees only the times written on the rows, so it cannot tell whether a time is true: the daily report and the monthly test do. The list could be read by eye alone, but then a row that went stale would look like any other. The script is there so that the age is worked out every day by something other than a reader.

## Human touchpoints

Step 2, once and at each change, the daily lines of step 5 and step 8 each month.

## Authority and limits

None granted. The recipe changes no model, key, credit, schedule or backup, switches nothing by itself and contacts no one but the owner through the route the business already uses. Reads: the list, the note of warnings sent, the configuration, public notices. Writes: the list and the note of warnings sent. Hands to: the owner. Final reader: the owner.

What can still go missing: a dependency nobody put on the list (read the configuration again at step 1 each quarter, and after every upgrade); a time written on a row by hand that is not true; an alarm route that shares an account with the agent; and a person who does not read the daily report.

## Acceptance evidence and evidence level

A list with every row owned; a month of daily reports, one of them missing on purpose so that the alarm came by the outside route; one monthly test in which a person was told in time and in plain words, with the action; one restore test of a backup; one retirement notice found before the date.

Evidence level: SPECIFIED. The example and the script are tested offline on invented data.
