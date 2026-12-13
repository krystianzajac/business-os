# Recipe: independent verification of a frozen commit (v0.2.0-rc.1)

| Field | Value |
|---|---|
| ID, revision, status | `independent-parallel-verification`, v0.2.0-rc.1, candidate |
| Classification | external, sensitive, irreversible, repeat, sources, waiting |
| Classified by | the recipe author |
| Checked by | missing |
| Record | missing |
| Status | draft-only |
| Owner, approver | Domain owner of the work under review; a person approves who may receive it. The reviewer never approves their own scope |
| Capabilities | `repo.read`, `repo.clone`, `message.post` |
| Policy pins | Common architecture v0.2 section 10 and recipes (no self-approval); [recipe contract](../recipe-contract/CONTRACT.md) v0.1 |

**First step: if Status says draft-only, prepare and show, and stop before any effect.**

**Merging follows each owner's own recorded rules.** This recipe grants no authority to merge, disclose, release or deploy. Stop here until a person has checked this classification for the adopter's setting. Do not merge until the repository's owner has recorded a written mandate, someone who did not write it has verified the frozen commit, and no reserved owner decision is open.

## Outcome

Someone who did not write the work reproduces its claims from an exact SHA and says pass or fail, while other delivery continues. That verdict gates the merge, any pin and any consequential enablement.

## When to use, and not

Use for every commit that is to be merged, pinned or enabled. Not for your own work, and not as a substitute for a professional audit.

## Steps

1. [agent] Freeze the work: exact SHAs, nothing uncommitted. One request per batch.
2. [agent, person decides] Decide what may be sent, and to whom: no secrets, no personal or customer data, no confidential material the reviewer's vendor is not approved for. Unsure: do not send.
3. [agent] Send the SHAs, the commands that prove each claim, priorities (safety-critical first), the due date and what counts as material.
4. [agent] The reviewer, under their own identity and with read access only, reproduces from clean checkouts of those SHAs, not the requester's environment or conclusions, and adds attacks of their own.
5. [agent] The reviewer replies once per batch: verdict and SHA for each, findings with severity, what was not run, and whether they share a vendor or operator with the author.
6. [agent] Record each finding as fixed, disputed with reasons, or put to the owner. A fix is a new commit: back to step 1.
7. [person] Decide what is material when the parties disagree, and any release pin.

## Human touchpoints

**Authority, here:** none from this recipe. Step 2 still decides what may be sent and to whom, and pins stay a person's.

A person approves, before step 3, which reviewers may receive which data (a standing mandate with that list as its limit). A person decides disputes on materiality, and pins.

## Authority and limits

Exposure: the content of the named SHAs leaves the author's hands, possibly to another vendor, and cannot be recalled. The reviewer gets read access only. Last point to stop: step 3. The verdict is evidence for a merge, never permission for one.

## Chain

Reads from: the repository at the named SHAs. Writes to: the request and reply threads. Hands to: the reviewer, their vendor's model and tools. Final reader: whoever merges or pins on the verdict.

## Private configuration

Reviewers, their vendors and operators, what data each may receive. Kept by the adopter.

## Inputs and provenance

SHAs read from the repository, not from a message. The verdict is read where the reviewer posts it under their own identity.

## Preflight

The reviewer is not an author of the change and not its merger. Each SHA resolves in a clean checkout. The content was scanned for private data.

## Timeout and stop

Each request has a due date. No reply by then: escalate to the owner; silence is not a pass, and merge, pin and enablement stay blocked. Stop if the frozen SHA changes.

## Idempotency and reconciliation

One request id per batch and SHA. Before sending again, look for a reply or an earlier request with that id; a repeat says that it is one.

## Fallback

The reviewer is unavailable: ask another approved one, or the owner; never review your own work instead. They cannot reproduce: a finding until resolved. A finding after a pin: unpin or supersede by the normal route.

## Acceptance evidence

Request and reply on record; the SHAs match; limits and shared vendor or operator stated; every finding has a disposition. The owner accepts.

## Evidence level

SPECIFIED.

## Known limits

A clean reproduction shows that the stated checks pass, not that the work is right. Same-vendor and same-operator review is weaker.

## History

- v0.2 (2026-11-30): recipe contract v0.1. The verdict gates merging: v0.1 said it did not, against core section 10. Sending content to a reviewer is treated as an external effect.
- v0.1 (2026-11-29): first version.
