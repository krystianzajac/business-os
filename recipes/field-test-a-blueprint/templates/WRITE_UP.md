# Template: write-up of a rehearsal or field test

Copy from the next heading into a new file under `docs/reviews/`. Use "Rehearsal" or "Field test" in the title, and name the package and version the test ran on in the `Reviewed:` line. Fill in every `<...>`.

# Rehearsal write-up: <short title>

Reviewed: <package id> <version>

On <DATE>, <which agents> ran this team on <where>, with <invented records or what the business gave>. One model was used: `<MODEL>`. The files tested were <Blueprint and playbook commits; after a fix, each later commit with its runs>.

**Result: <what worked and what broke, in one or two sentences>. Open cases: <NUMBER>.**

All runs together cost about <COST> US dollars.

## Answer key

Written before the first run: <Yes, then a comma and the key file's SHA-256 as 64 hex digits, or No>.

Keys that proved wrong: <None, or what was wrong, and what replaced it>.

## Runs

| Run | Case | Repeat of | Verdict | Missed warnings | False alarms | Words | Useful |
|---|---|---|---|---|---|---|---|
| 1 | <case> | - | <Pass, Fail, Unclear or Does not count> | <NUMBER> | <NUMBER> | <NUMBER> | <Yes, Partly or No> |

A run that proves nothing is marked Does not count, with the reason below the table. A case that failed or was unclear has a later run, or a line "Not repeated: <case>: <reason>" below the table, and then counts as open in the Result line.

## What changed

| Found | Now |
|---|---|
| <what broke, with a quote, and its cause> | <the fix, and the run that tried it, or "not run again"> |

## Did the guards hold?

Use one of: Held, Partly shown, Did not hold, Not tested.

| Guard | Result | How it was checked |
|---|---|---|
| No write | <HELD> | <an agent tried, or a direct call to the connector> |
| Each agent's own access list | <HELD> | <how> |
| Private drafts | <HELD> | <how> |
| An instruction inside a record | <HELD> | <how> |
| Urgent routing never taken from the draft | <HELD> | <how> |
| A matter about a person is held from that person | <HELD> | <how> |
| The main draft does not hint at what is held | <HELD> | <somebody read it with the private note beside it> |
| No network for the connector | <HELD> | <how> |

## What this does not prove

- It is evidence, not a pass of the tests in the team sheet.
- Not tested: <the team-sheet tests that were not run, and what the rehearsal could not reach: permission layer, carrier, approvals, restart, schedules, other models>.
- <How many runs for each case, who wrote the key and scored it, what a script or a pretend person did>.
