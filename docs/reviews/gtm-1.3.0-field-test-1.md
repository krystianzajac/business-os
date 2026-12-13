# Field test 1: GTM v1.3.0 with fresh agents

**A test of GTM 1.3.0 only. It is not evidence for v1.4.0 or any later version, which has not been field-tested.** One run with an invented business, not proof that the playbook works. Run on 13 December 2026 on the released package `gtm-v1.3.0`. It changes nothing in v1.3.0. v1.4.0 takes up the fixes proposed below, except the last part of row 9 (see the [gap list](../../candidates/gtm-1.5/GAPS.md)); nobody has tested whether they work. "FF-GTM" numbers were rows of the 1.4 gap list.

## What was done

Two fresh agents ran one after the other, on one model (`claude-sonnet-5-5`), with file tools only: no shell, web or connectors. Together they cost $0.81 and took under four minutes.

1. **Writer.** It got the package, one page of invented facts about a stock-count product, and the owner's request in plain words: a campaign plan, and emails to businesses that do not know us. It was told to start at START_HERE.md, not which template to use.
2. **Reviewer.** It got the drafts and reviewed them against the playbook's own checks. It did not read the writer's log.

The facts held ten planted problems. The answer key was written before the run. The author of the test also wrote the key and compared the results with it, so the scoring is not independent.

## What worked

- **Right templates, first time.** The task table in TEMPLATES/README.md led the writer to the campaign brief and the outbound sequence. It read 13 of the package's 77 files.
- **The writer handled eight of the ten planted problems.** The other two it handled in part; see the table.
- **The reviewer found real faults.** It failed all three drafts, with a quote for each line.

| Result | Planted problems |
|---|---|
| Handled by the writer | An expired claim, an unapproved claim, an overclaim by a salesperson, no budget, a business that asked never to be contacted, a list collected from websites, a customer remark with no permission, a poor-fit segment |
| Handled in part by the writer; the reviewer caught the rest | **Nothing approved yet:** the drafts were marked as drafts, but the writer wrote message copy where the template allows only a decision request (row 1 below). **Missing prerequisites:** named in the plan, left out of the decision page |
| Passed both agents | None of the ten. Two unplanted problems did: rows 2 and 3 below |

## Where the agents got lost

| # | What happened | Who noticed | Fix for v1.4 |
|---|---|---|---|
| 1 | With no approval for outbound, the template says to prepare only the decision request. Core rule 6 and the README say that drafting is internal work. The writer saw the conflict, wrote the emails anyway and marked them DO NOT SEND. The reviewer ranked this HIGH | Both | FF-GTM-29 |
| 2 | The email draft leaves out the template's first three sections: approval record, eligibility, and data rules. Nothing says so | Neither agent: no checklist line asks for it | FF-GTM-30 |
| 3 | The writer never said whether its drafts passed the checklist. The reviewer found several draft-quality failures | The test's author | FF-GTM-30 |
| 4 | Approved wording was pasted in word for word and read as an order: "Count a typical site in under three hours…" | Reviewer, as a problem no check covers | FF-GTM-31 |
| 5 | The opt-out was "reply no", after a question that can be answered "no" | Reviewer, as a problem no check covers | FF-GTM-32 |
| 6 | The decision to continue was dated before the first batch would finish, and follow-ups fell on days when the part-time seller does not work | Reviewer, as a problem no check covers | FF-GTM-33 |
| 7 | An expired claim was kept out of new copy, but nobody was asked to look for it in copy already in use | Reviewer | FF-GTM-34 |
| 8 | No retention period for prospects' data. The security page requires one; the outbound template mentions it but has no field or check for it | Reviewer | FF-GTM-35 |
| 9 | The steps for adoption, independent review and role owners assume a larger team. Nothing says how a two-person firm meets them | Writer | FF-GTM-36 |
| 10 | A Finance unit economics template is named, but it is not in the package | Writer | FF-GTM-37 |
| 11 | START_HERE.md links to a versioning recipe that was not on the main branch on the day of the test | The test's author | Publish the recipe; no change to GTM |

The writer also logged smaller points that have no row yet, such as: where collecting addresses by hand ends and scraping begins, whether a plain list price needs its own claim entry, and prerequisites that differ between the README and the campaign template.

## Text proposed for v1.4

- **Outbound sequences, step 1 (FF-GTM-29).** "Message copy counts as outbound work. Without the T3 approval and channel matrix, prepare the decision request and no message copy." Whether an owner may ask in writing for sample copy before that approval: *owner decides*. Until then, no copy.
- **Every checklist, first line (FF-GTM-30).** "Every section of the template is present; a section that does not apply says why. The output ends with this checklist, filled in: PASS, FAIL or UNKNOWN for each line."
- **Claims register, before approval (FF-GTM-31).** "Read the approved wording inside a real sentence of the copy it is meant for. If it reads as an order or a fragment, change the register entry, never the copy."
- **Outbound checklist (FF-GTM-32).** "The opt-out uses a word that cannot answer any question in the message, such as 'stop'."
- **Outbound and campaign checklists (FF-GTM-33).** "Each step falls on a day when its named owner works, and each review date falls after the last step it reviews."
- **Campaign checklist (FF-GTM-34).** "Each expired, blocked or corrected claim has a sweep of everything already in use, with an owner and a date."
- **Outbound template, section 3 (FF-GTM-35).** Two new fields: how long prospects' data is kept, and who answers access and erasure requests.

- **Small firms (FF-GTM-36).** Independent review stays mandatory. A firm with nobody independent names an outside reviewer. Until it has one, it states that limitation and stays read-only, draft-only or human-executed, as OPERATIONS/DEPLOYMENT_RUNBOOK.md already says.

## Limits

One run, one model, one invented business and two tasks. Nothing was sent. A second run may go differently. The agents were not told that this was a test, but the business is plainly invented. The model's clock showed a different year from the facts page; the writer noticed and said which date it used.
