# Recipe: review AI opportunities in a function (v0.1.0-rc.1)

| Field | Value |
|---|---|
| ID, revision, status | `ai-opportunity-review`, v0.1.0-rc.1, candidate |
| Classification | write, external, money, sensitive, irreversible, reliance, repeat, sources, waiting, trial |
| Classified by | missing |
| Checked by | missing |
| Record | missing |
| Status | draft-only |
| Owner, approver | The function's accountable owner runs the review; the person who holds the tool budget approves any spend; the data owner approves which data class a trial may use |
| Capabilities | `workspace.write` for the function's opportunity log; `register.read` for the approved-tool register |
| Policy pins | Common architecture v0.1 sections 1, 2 and 6 (a review PASS is not permission; bounded experiments); [recipe contract](../recipe-contract/CONTRACT.md) v0.1 |

**First step: if Status says draft-only, prepare and show, and stop before any effect.**

## Outcome

Each function regularly finds where AI could help, scores each idea for value, risk and data class, tries the best ones in small reversible trials, and records a decision with an owner. No new tool touches company data before it is in the approved-tool register for that data class.

## When to use, and not

Use on a regular cadence for each function (for example once a quarter), and when someone proposes a new AI tool or use. Not for buying or rolling out a tool across the business: that is a procurement and change decision with its own owner. Not for trials that need personal, confidential or credential data before the data owner has approved that class for that tool.

## Steps

1. [agent] Collect candidate uses: repetitive tasks, slow hand-offs, questions people answer by hand, and ideas people raise. Record each in the opportunity log with who raised it and when, marked "captured". Capturing an idea starts nothing: no scoring, register check or trial.
2. [agent] Only within a review the function owner has commissioned (recorded with its date and scope), draft a score for each candidate in scope: value (time or quality gained, with how it was estimated), risk (what goes wrong if the output is wrong, and who notices), and the highest data class it would touch. Mark guesses as guesses.
3. [agent] Check the approved-tool register for each tool the idea needs, for that data class. Not listed, or listed for a lower class: mark the idea "needs register entry" and stop there for that idea.
4. [agent, person decides] The function owner picks at most a few ideas to trial, and decides the success measure, the end date, the stop condition and the data allowed. The budget holder approves any spend; the data owner approves the data class.
5. [person] Where a tool is not yet in the register, the register's owner decides whether to add it, for which data class, after their own review. This recipe never adds it.
6. [agent] Run the trial only inside what step 4 approved and after the preflight passes; sending data to a vendor cannot be recalled, and each rerun can incur spend again: synthetic or approved data, a named small group, no change to systems others rely on, and a way back to the old method at any time.
7. [agent] At the end date, record the result against the success measure, what went wrong, and the cost.
8. [agent, person decides] The function owner decides: adopt (hand to the change owner), extend once with a new end date, or stop. Record the decision, the owner and the next review date.

## Human touchpoints

The function owner chooses trials and decides outcomes. The budget holder approves spend. The data owner approves data classes. The register owner adds or refuses tools. A trial that would affect customers, staff assessments or legal, financial or safety decisions needs that decision's owner as well.

## Authority and limits

**Authority, here:** none from this recipe. It prepares scores and runs only trials a person approved. A score or a successful trial is evidence for a decision, never permission to adopt. Exposure: data sent to an outside tool cannot be recalled. Last point to stop: before step 6 sends any data. The register is enforced only where the business blocks unlisted tools by a native control; otherwise it binds by the owner's decision, and the recipe says so in the log.

## Chain

Reads from: the opportunity log, the approved-tool register, the function's own task records. Writes to: the opportunity log and trial records. Hands to: the AI tool under trial and its vendor, and the change owner on adoption. Final reader: the function owner and anyone who relies on the trialled output.

## Private configuration

The functions, the data classes and their owners, the approved-tool register, budget holders, cadence. Kept by the adopter.

## Inputs and provenance

Ideas come from named people or records. Register entries are read from the register itself, not from a message or a vendor's claim. Value estimates say how they were made.

## Preflight

Before step 6: the function owner's commissioned review is recorded; the tool is in the register for the data class; the data owner's approval is recorded; the spend is approved and capped; the way back is written down; nobody outside the trial group relies on its output.

## Timeout and stop

Every trial has an end date and a stop condition. At the end date the trial stops unless the owner records an extension. Stop at once on any data leaving the approved class, any wrong output reaching someone outside the trial, or any unapproved spend.

## Idempotency and reconciliation

Each idea and trial has one log entry with an ID (function, short name, date). A rerun of the review updates entries rather than adding duplicates. Before restarting or repeating a stopped trial, read its record and the tool's account to confirm what ran, what data was sent and what was spent; a repeat that would send data again or spend again needs the step 4 approvals again.

## Fallback

The old method stays available during every trial. If the tool fails or is withdrawn, return to it and record why. If the owner is away, the trial pauses at its end date rather than running on.

## Person checks

A person checks each trial's data class against the register before data moves, and checks any spend against the approval. The function owner checks the result before deciding.

## Learning

Each trial records its hypothesis, measure, result and cost, kept even when the idea is stopped, so the next review does not repeat it.

## What it never does

It never puts company data into a tool that is not in the approved-tool register for that data class. It never adds a tool to the register, signs up for a paid plan, accepts vendor terms or adopts a tool across a function. It never trials on decisions about named people. It never reports a guess as a measured result.

## Acceptance evidence

How to check it: pick one function's last review. It has a dated log with scores and data classes for each idea; each trial has a recorded approval, end date, measure, result and decision with an owner; and for each tool used, the register showed it approved for that data class before the trial's start date.

## Evidence level

SPECIFIED.
