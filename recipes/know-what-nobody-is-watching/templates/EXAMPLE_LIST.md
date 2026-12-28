# Example Ltd, what the agent depends on. List 2027-W09

Example Ltd sells and repairs garden furniture. This list and its rows are invented. Ages are in hours, "never" means no check has been seen to fire.

Rows: 13. Without a check: 2. Too old: 1. Never seen to fire: 1.

| Depends on | Kind | Owner | Check | Too old after (hours) | Last good (hours ago) | Last seen to fire (days ago) | Now | Then the person |
|---|---|---|---|---|---|---|---|---|
| Main model | model | Operations lead | Weekly comparison of the model in use with the provider's retirement notices | 192 | 70 | 12 | ok | Read the notice, ask for a tested replacement, decide the date; nothing is switched by itself |
| First fallback model | fallback | Operations lead | Hourly test call, balance read, and a check that its vendor, account and billing differ from the main model's | 2 | 1 | 20 | ok | Top up or replace the fallback the same day |
| Second fallback model | fallback | Operations lead | Hourly test call, balance read, and a check that its vendor, account and billing differ from the main model's | 2 | 1 | 20 | ok | Top up or replace the fallback the same day |
| Credit with the model provider | credit | Finance lead | Daily balance read | 26 | 4 | 9 | ok | Top up before it reaches the lowest level the owner set |
| Model access key | credential | IT lead | Daily read of the key's end date | 26 | 4 | 40 | ok | Replace the key two weeks before its end |
| Request quota with the provider | quota | Operations lead | none | not set | not known | never | gap | Add a check of the share of the quota used, and an owner for it |
| Nightly backup | backup | IT lead | Age of the newest good copy | 26 | 8 | 3 | ok | Run the backup by hand, then find why it failed |
| Restore of the backup | backup | IT lead | Monthly restore of the newest copy into a scratch place | 800 | 300 | 15 | ok | Do the restore test, and tell the owner if it fails |
| Daily spend | cost | Finance lead | Today's spend against the seven day average, with a limit set by the owner | 26 | 2 | never | unproven | Break the check on purpose in a test account and see that the owner hears |
| Weekly invoice run | job | Finance lead | Age of the last receipt of the run | 170 | 40 | 30 | ok | Start the run by hand and tell the owner |
| Agent memory | memory | Operations lead | none | not set | not known | never | gap | Add a check that a note written today can be read back tomorrow |
| Message to customers | channel | Customer lead | Daily test message to a mailbox that a person owns | 26 | 30 | 14 | too old | Send a test message by hand and read it; tell the owner if it did not arrive |
| Daily report and its absence alarm | monitor | Business owner | A scheduler on another service tells the owner when the day's report has not arrived | 26 | 6 | 45 | ok | Read the report; if it is missing, ask the operations lead to look the same day |

## Last month's test

One thing was broken on purpose in a safe place: the test mailbox of the message to customers was closed. The owner heard in 2 hours, in plain words: "The test message to customers did not arrive. Send one by hand and read it." Written on the row.

## What the owner reads

2 rows have no check and are counted. 1 row is too old. 1 check was never seen to fire. The daily report came on every day this week.
