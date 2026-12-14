# Recipe: drafter, independent reviewer, then owner (v0.1.0-rc.1)

| Field | Value |
|---|---|
| ID, revision, status | `drafter-reviewer-owner-loop`, v0.1.0-rc.1, candidate |
| Classification | write, external, reliance, repeat, sources, waiting |
| Classified by | missing |
| Checked by | missing |
| Record | missing |
| Status | draft-only |
| Owner, approver | The team lead runs it; the human owner approves where step 6 says so |
| Capabilities | `task.write` for the review record; `message.draft` |
| Policy pins | Core module [stops and approval gates](../../core/STOPS_AND_GATES.md); [recipe contract](../recipe-contract/CONTRACT.md) v0.1 |

**First step: if Status says draft-only, prepare and show, and stop before any effect.**

## Outcome

Work that will leave the team is challenged by someone who did not write it, fixed against exact wording, and approved by the owner where that is required. A reviewer's pass is never the owner's approval.

## When to use, and not

For code at a frozen commit use [independent-parallel-verification](../independent-parallel-verification/RECIPE.md) instead. Use for public copy, proposals, plans that spend or commit, and anything prepared for an owner's decision. Not for internal notes, or for a typing error that an automatic check already covers.

## Steps

1. [agent] Run the automatic checks first: required fields, links, banned words, claims against the approved register. Fix what they find before a reviewer sees it.
2. [agent] The drafter asks for a review: the decision wanted, the exact version, what is already approved, and the deadline. The request carries the work itself, not a summary.
3. [agent] The reviewer reads the work and its sources and answers PASS, PASS WITH FIXES or FAIL. Each fix gives the old wording and the new. The reviewer never edits the work.
4. [agent] PASS WITH FIXES counts as FAIL until the drafter has applied each fix and the reviewer, or an automatic check, has confirmed it on the new version. Only the changed lines and what depends on them are reviewed again.
5. [agent] Check the form the audience will see, such as the page, the image or the email preview, not only the source.
6. [agent, person decides] The owner approves a new claim or policy, any commitment or spend, anything in a person's own name, a first outbound send, and any change to text the owner approved before. The request names exactly one thing to approve and shows the final form.
7. [agent] Record versions, verdicts, fixes and the owner's decision. After two rounds with something still open, the owner decides: make it smaller, drop it, or accept the stated gap.

## Human touchpoints

The owner decides at step 6. The owner may waive a step for one named item, in writing.

## Authority and limits

**Authority, here:** none from this recipe. Approval of wording is not approval to publish, send or spend. Last point to stop: step 6. The review covers accuracy, claims and tone; it is not legal advice.

## Chain

Reads from: the work and its sources. Writes to: the new version and the review record. Hands to: the owner, then whoever publishes. Final reader: the audience.

## Private configuration

Reviewers, the owner's approval list, the claims register, deadlines. Kept by the adopter.

## Inputs and provenance

Facts come from the live source on the day, not from memory. The reviewer names the sources they opened.

## Preflight

The version is fixed, the automatic checks pass, and the reviewer is not an author.

## Timeout and stop

No verdict by the deadline: it does not go out. Silence is not approval.

## Idempotency and reconciliation

One record per version. Any change makes a new version; approved work is never edited quietly.

## Fallback

No independent reviewer: hold, or ask the owner. Nobody reviews their own work.

## Approval before the effect, or standing mandate

This recipe sends and publishes nothing. The route that does needs its own approval.

## Person checks

For anything used in a legal, financial, safety, employment or medical decision, a qualified person checks the content before step 6.

## Acceptance evidence

Take five items: each has a version, a verdict from someone else, the old and new wording of every fix, a confirmation, and the owner's decision where step 6 asks for it; what the audience saw matches the approved version.

## Evidence level

SPECIFIED. Not yet tested in use; what it catches and what it costs are unmeasured. Two agents on the same kind of model can share a blind spot. What would show it works: the acceptance check above on five items, with a count of what the reviewer caught that the automatic checks did not.
