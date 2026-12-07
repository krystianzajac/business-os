# Worked example: coding variant, brief and spec

*Fictional example. Fernhill Software Ltd and every role, figure, date and reference below are invented for illustration.*

**The request, on the board as FH-412:** "Customers keep asking for reminder texts. Can we add them?" The Head of Product marked it "do" at the weekly backlog grooming on 1 December 2026.

**Read first:** the board item, the product brief (Fernhill already sends booking confirmations by email), the security profile (personal data: client phone numbers; UK only) and the SMS supplier already contracted for sign-up codes. **Skipped:** C2 (the backlog item records 23 support tickets asking for it), C6 (the product brief's standing rules name Legal for consent wording and Finance for supplier spend), C8 (the owner of the work is the Engineering lead), K1 (the request names the user: the client waiting for the engineer), K2 (answer 2 walks through the main path), K5 (the security profile and product brief set the quality bar). Seven questions asked: C1, C3, C5, C4, K3, K4, C7.

## Brief: reminder text to a client the day before a job

- Brief ID and version: FH-412 v2
- Variant: coding
- Requester: Head of Product | Owner of the work: Engineering lead
- Hands to: FH-412 task card; spec FH-412-SPEC (this project runs the Coding playbook, so the spec is copied into its `FEATURE_SPEC.md`)

### Outcome

"Our customers' clients get a text the day before a job so they're in when the engineer turns up." (answer 1)

### Why

Missed visits cost Fernhill's customers a wasted trip; 23 support tickets ask for reminders (source: FH-412). Principle: "Nobody gets a text they didn't agree to." (answer 3)

### Done when

- As a client with a job booked tomorrow, I get one text between 17:00 and 18:00 UK time today, naming the business, the date and the arrival window.
- A client who has not agreed to texts gets none.
- A text that cannot be delivered shows as "not delivered" on the job, so the office can phone instead.
- A job moved or cancelled after the text was sent gets a corrected text, never two conflicting ones.

### Scope in

- One reminder text per job, the day before, to the client's mobile number on the job.
- Customers switch reminders on or off for their account.

### Scope out

- Two-way replies ("reply C to cancel"). (answer 4)
- Email or app reminders; numbers outside the UK.

### Constraints

- Uses the SMS supplier already contracted for sign-up codes. `ASSUMPTION`: the contract covers this volume.
- Booking confirmations by email must keep working exactly as now. (answer 6)

### Stakeholders

| Who (role) | Part they play | Agreed? |
|---|---|---|
| Head of Product | Decides scope, accepts the result | Yes, 2 Dec 2026 |
| Engineering lead | Builds it | Yes, 2 Dec 2026 |
| Legal | Confirms the consent wording | Not yet asked |
| Finance | Confirms SMS cost within budget | Not yet asked |

### Deadline

Before the spring rush: 2 March 2027. (answer 7)

### Next action

Engineering lead drafts the consent wording request to Legal, 3 December 2026.

### Assumptions and unknowns

| Item | Marked | Who confirms or finds out | By when |
|---|---|---|---|
| SMS contract covers about 4,000 texts a month | ASSUMPTION | Finance | 10 Dec 2026 |
| Consent wording and lawful basis | UNKNOWN | Legal | 17 Dec 2026 |

### Spec needed?

Yes, because: many behaviours (consent, timing, moves, cancellations, failed delivery) and someone else accepts (the Head of Product, not the builder). Spec FH-412-SPEC v1 below.

### Answer log

| # | Question asked | Answer, verbatim | Who, when |
|---|---|---|---|
| 1 | When this is finished, what will be different? | Our customers' clients get a text the day before a job so they're in when the engineer turns up. | Head of Product, 2 Dec 09:12 |
| 2 | How will you know it's done? What would you look at? | If I book a test job for tomorrow I get the text, and nobody who said no gets one. | Head of Product, 2 Dec 09:14 |
| 3 | Is there anything it must not do? | Nobody gets a text they didn't agree to. | Head of Product, 2 Dec 09:15 |
| 4 | Is there anything people might expect it to include that it shouldn't? | Replies. Don't do replies yet. | Head of Product, 2 Dec 09:17 |
| 5 | What should happen if a job is moved after the text went out, or the text can't be delivered? | Send the right one. And the office needs to know if it didn't arrive. | Head of Product, 2 Dec 09:20 |
| 6 | What works today that must keep working exactly as it does? | The confirmation emails. | Head of Product, 2 Dec 09:21 |
| 7 | Does it need to be done by a date? | Before the spring rush, so start of March. | Head of Product, 2 Dec 09:22 |

### Confirmation

- Confirm, change, or not now: confirm (v1 was changed: the 17:00 to 18:00 window added at the requester's request)
- By: Head of Product | When: 2 Dec 2026 10:05 UTC | Version confirmed: v2
- How: tap

## Functional spec: reminder text to a client the day before a job

- Spec ID and version: FH-412-SPEC v1
- Source brief: FH-412 v2, confirmed
- Why a spec: many behaviours; someone else accepts
- Acceptance owner: Head of Product

### Users and situations

- Client: has a job booked tomorrow and wants to be in.
- Office staff at a Fernhill customer: needs to know when a reminder did not arrive.
- Customer account owner: switches reminders on or off.

### Requirements and acceptance

| ID | The result must | Acceptance (given, when, then) | Failure or edge case |
|---|---|---|---|
| R-01 | Send one reminder the day before each job | Given reminders are on and the client agreed to texts, when it is 17:00 UK time the day before, then one text is sent by 18:00 naming the business, date and arrival window | Job booked after 18:00 for tomorrow: no reminder; shown as "too late to remind" |
| R-02 | Never text a client who has not agreed | Given the client has not agreed, when the reminder run happens, then no text is sent and the job shows "no consent" | Consent withdrawn after sending: no further texts |
| R-03 | Correct, never contradict | Given a reminder was sent, when the job is moved or cancelled, then one corrected text is sent | Moved twice in an hour: only the latest is sent |
| R-04 | Show failed delivery | Given the supplier reports a failure, when the office opens the job, then it shows "not delivered" with the time | Supplier gives no report within 2 hours: shown as "unknown" |
| R-05 | Let the account switch it off | Given an account owner, when they switch reminders off, then no reminders go for their jobs from the next run | Switched off mid-run: texts already sent stand |

### Quality requirements

| ID | Quality | Measurable target | How it is checked |
|---|---|---|---|
| Q-01 | Privacy | Phone numbers sent only to the contracted supplier; not written to logs | Code review and a log search in the test environment |
| Q-02 | Reliability | A failed run retries and never sends a reminder twice | Test that kills the run mid-batch and restarts it |
| Q-03 | Compatibility | Booking confirmation emails unchanged | Existing email tests pass unchanged |
| - | Performance, accessibility | N/A: a background job and a plain text | - |

### Data and interfaces

In: jobs (date, window, client mobile, consent flag), account setting. Out: text to the SMS supplier; delivery reports back. Personal data: client mobile numbers.

### Out of scope

Replies, email or app reminders, non-UK numbers.

### Open questions and assumptions

| Item | Marked | Who resolves | By when |
|---|---|---|---|
| Consent wording and lawful basis | UNKNOWN | Legal | 17 Dec 2026 |
| Volume within the SMS contract | ASSUMPTION | Finance | 10 Dec 2026 |

### Trace

| Requirement | Brief done-when check it serves | Where it is built (task) | Evidence of acceptance |
|---|---|---|---|
| R-01 | Text between 17:00 and 18:00 | FH-413 | Scenario test FH-412 AS-1 |
| R-02 | No text without agreement | FH-413 | Scenario test FH-412 AS-2 |
| R-03 | Corrected, never conflicting | FH-414 | Scenario test FH-412 AS-3 |
| R-04 | "Not delivered" shown | FH-415 | Scenario test FH-412 AS-4 |
| R-05 | Scope in: switch on or off | FH-415 | Scenario test FH-412 AS-5 |
