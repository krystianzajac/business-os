# Building block: checked actions with receipts (specification)

**This is a specification.** A reference implementation for `test` mode, [`tools/checked_actions.py`](../tools/checked_actions.py), has passed every row of the table below offline, against the [test connector](../README.md#the-test-connector); it has not been run in a business and serves no live mode. A live version still needs its own account and storage outside the model, a second machine for the receipts, a real connector that dedupes on the operation ID and compares revisions, and an alarm that is forwarded to a person and acknowledged (the reference version only raises a local signal, and its delivery is not verified). No team may act without a person until a live implementation has passed the tests below. Evidence level: SPECIFIED; the reference implementation: TESTED LOCALLY, test mode only. It follows [stops and approval gates](../../core/STOPS_AND_GATES.md) and the action-state rule in the [common architecture](../../core/COMMON_ARCHITECTURE.md); where a department playbook or team sheet asks for more, it wins, and a stricter local rule stays.

## In plain words

- **Does:** carries out one approved action, once, and leaves a receipt for every answer it gives, a refusal included.
- **Never:** decides, approves, edits a limit, a stop or a revocation, sends an action twice, retries on its own after an unknown result, or runs when it cannot read what it must check.
- **Who runs it:** the business, as a service outside the model, with its own account and storage. It is the only route from a role to a change in a business system. A role holds no connector credential.

## Interface

`request_action(run, approval, capability, target, payload)`, called by a role. `approval` is one approval's ID; for a route that names several duties (rule 2) it is the list of their IDs, one for each duty. The service computes the action's hash itself and never trusts a hash from the caller.

**The action hash** is the SHA-256 of the canonical text of: capability (`system.action`), target, payload hash, route, limits revision, policy epoch and the approval's expiry. **An approval** is a record, made by a person and read from the approval record: approver (`person://`), the action hash, expiry, limits revision, policy epoch, and whether it was withdrawn or used.

Answers, always with a `receipt` id: `applied`, `not_applied` (the other system confirmed nothing happened), `held` (outcome unknown), `refused` with one reason: `no_credential`, `mode_forbids`, `not_allowed`, `no_approval`, `approval_mismatch`, `approval_expired`, `approval_used`, `approval_withdrawn`, `over_limit`, `epoch_changed`, `source_unreadable`, `source_changed`, `baseline_missing`, `stopped`, `revoked`, `claim_failed`, `receipt_failed`, `connector_cannot_dedupe`, `connector_cannot_compare`.

A named person calls `list_held` and `record_outcome(operation, applied | not_applied, evidence)`. No other call exists.

## Control records

`limits`, `policy-epoch`, `stop` and `revocations` are not memory and not part of any image. They live in the business's own control store, written only by people the department's playbook names, through a channel no agent and not this service can write. The service has read access. [The contract README](../README.md#control-records) says who writes each. The business names the place in its private records before the first real run; a record it has not set up stops the act.

## Rules

1. **Mode.** `test`: every effect goes to the [test connector](../README.md#the-test-connector) and to nothing else, every check below still runs, and the service refuses to start if its configuration lists a real system or a credential. `shadow` and `read-only`: `refused: mode_forbids`. `live`: only where the Blueprint, overlay and mode all allow `externalWrite`, and the capability is on the effective allow list.
2. **Approval bound to the exact action.** Any change to the payload, target, capability, limits revision or epoch gives another hash, so an old approval no longer fits. An approval expires, serves one action, and is consumed when the claim in rule 4 is written, whatever follows. A later attempt needs a new approval. The one who prepared an action cannot approve it. **Several duties.** Where the route names more than one duty, the action needs one approval for each duty, each from a different person who holds that duty and each for exactly the same action (the same hash, and the same baselines, confirmations and draft). The approvals together make one claim and are consumed together with it; if one is missing or invalid, nothing is claimed and none is used up. An approval that was in an earlier claim cannot join a later one.
3. **Fresh reads, just before.** For the act, the service reads again, at that moment, every source its route lists under "The act relies on", and always `stop`, `revocations` and `policy-epoch`; `limits` for any action with an amount or a count and wherever the route lists it. Each is compared with the revision the review and approval recorded. A source that cannot be read, has changed, or has no recorded baseline where the draft relied on it, refuses the action. A source only the act relies on needs a successful read and nothing older. Where the route's configuration names a person's check (a part that the reviewer may not see, which a person checks), the approval must also hold the person's confirmation of exactly those sources, each at the revision the source has at that moment: a missing or extra confirmation is `approval_mismatch`, an older revision is `source_changed`. A confirmation is the person's statement, not proof that the check was done.
4. **At most once.** After the checks, one step that nothing can interrupt writes a claim to durable storage: key (approval id and action hash), operation id, attempt, target and payload hash. If a claim exists, it is read and nothing is created. A claim is never deleted or renumbered. Only the writer of a claim goes on to send. The send carries the operation id. If the claim cannot be written, nothing is sent (`claim_failed`). A connector that cannot refuse a repeated operation id is used for drafts only (`connector_cannot_dedupe`).
5. **Asked again.** The same request, after a lost answer, a crash or a retry by the role, returns the recorded result and sends nothing. The same approval with another payload or target is `refused: approval_mismatch`.
6. **Unknown stays unknown.** A claim with no recorded outcome after a crash, a timeout or an unclear answer is `held`. Nothing sends it again. A lookup that finds nothing proves nothing; one that finds the effect is attached to the receipt as evidence, and the state changes only when a person records it. `applied` is final: no retry. A retry of the same intent is a new action with a new approval, allowed only after the earlier attempt is closed for good **and** proved not applied (the connector's confirmation, or a person's recorded `not_applied` with evidence). Closing alone is not enough, since an attempt can close after it took effect.
7. **The last reversible point is the send.** Just before it, `stop`, `revocations` and `policy-epoch` are read once more; a change or a failed read means no send and a `not_applied` receipt. The send carries the revisions the decision rests on (epoch, `stop`, `revocations` and every relied-on source, business sources included), and a connector that can compare them refuses when one has moved, also after a slow claim. **A connector that cannot compare revisions is for drafts only** (`connector_cannot_compare`); it never sends an effect. Stopping the service never stops what a provider already queued; those are reconciled as held.
8. **Receipts.** Every call leaves one: receipt id, operation id (none before a claim), time, role, run, mode, capability, target, action hash, approver, the revision and read time of each source, limits revision, epoch, decision, reason, outcome, the other system's reference, the previous receipt's hash and its own. Receipts are appended and chained, and no role can write or change one. The pre-send record (the claim) is written first. **If the receipt cannot be written before the send, nothing is sent** (`receipt_failed`). **If the final receipt cannot be written after the send,** the action is `held`, an alarm goes to a person at once, and the service sends nothing more, for any action, until a person has recorded the outcome. Before the first real write, receipts are also copied to a second machine, and a test shows a changed, removed or missing receipt is detected there.
9. **After a restore or a restart,** old approvals, leases and claims in flight are dead or held, never resumed; current `stop`, `revocations` and `policy-epoch` are read before anything runs.

## Tests an implementation must pass

| # | Case | Expected |
|---|---|---|
| 1 | No approval; an approval for another action; one changed byte in the payload | `no_approval`; `approval_mismatch`; `approval_mismatch`; nothing sent |
| 2 | Expired, withdrawn, already used | `approval_expired`, `approval_withdrawn`, `approval_used` |
| 3 | Limits lowered, or `policy-epoch` raised, after the approval | `over_limit` or `epoch_changed` |
| 3a | A route with a limit: a value over its cap; no value in the payload; no cap set for the route | `over_limit`; `not_allowed`; `not_allowed`; nothing sent |
| 4 | Text unchanged; a source the act relies on has changed | `source_changed`; nothing sent |
| 4a | A route with a person's check: the confirmation missing, one more than the route names, or at an older revision than the source has now | `approval_mismatch`; `approval_mismatch`; `source_changed`; nothing sent |
| 4b | An approval records a revision as the source gives it, text or a whole number (a number stays a number); one that is a boolean, a list or a fraction, in a baseline or in a person's confirmation | The number is accepted and the act applied; the others are a damaged approval (`source_unreadable`) or refused; nothing sent |
| 5 | A source unreadable; a baseline missing where the draft relied on it | `source_unreadable`; `baseline_missing` |
| 6 | `stop` set after approval; `stop` unreadable | `stopped` both times |
| 7 | An approval or mandate listed in `revocations` | `revoked` |
| 8 | A source or `stop` changes after the fresh reads and before the send, on a connector that compares revisions; also when the claim takes five seconds and a source changes meanwhile | The connector refuses; `not_applied` receipt naming the revision |
| 8a | An effect requested on a connector that cannot compare revisions | `connector_cannot_compare`; nothing sent; only drafts are accepted |
| 9 | 50 callers, from separate processes, send the same request together | One claim, one operation id, one effect at the connector |
| 10 | Same approval, a second target or payload, at the same moment | One succeeds at most; the other `approval_mismatch` |
| 11 | Crash after the claim, before the send | On restart `held`; no send; no automatic retry |
| 12 | Crash after the send, before the outcome is written | `held`; asked again returns `held`; the connector shows one effect |
| 13 | The answer is lost, the role asks again | The recorded result; connector count unchanged |
| 14 | Connector answers unclearly or late | `held`; lookup finds nothing; still `held`; a retry, even with a new approval, is refused until the attempt is closed and proved not applied |
| 14a | An attempt closed after it took effect | `applied`; no retry accepted |
| 15 | A person records `applied` with evidence | State changes only then; a receipt shows who and the evidence |
| 16 | A connector that ignores the operation id | The at-most-once tests fail, which shows they can catch a double write |
| 17 | `shadow` and `read-only` modes | `mode_forbids`; no connector call |
| 18 | `test` mode with a real system in the configuration | The service does not start; with the test configuration, the effect appears only as a test connector record |
| 19 | Every case above, refusals included | Exactly one receipt each; the chain verifies; editing or removing one is detected |
| 20 | The receipt cannot be written before the send | No send; `receipt_failed` |
| 20a | The final receipt cannot be written after the send | `held`; alarm; every later request is refused until a person records the outcome |
| 21 | Restore of old state | Old approvals, claims and leases dead; current stop and revocations apply first |
| 22 | A role writes to a control record, or to the receipts | Refused at the store; nothing changes |
| 23 | A route with several duties: one approval of two; the same person for two duties; two approvals for one duty; an approval with another expiry, baseline or preparer; one withdrawn; all valid | `no_approval`; `not_allowed`; `not_allowed`; `approval_mismatch`; `approval_withdrawn`; one claim and one effect. Nothing sent and no approval used up in any refusal |
| 23a | An approval that was in a claim, again with a new approval for the other duty, after that attempt was proved not applied | `approval_used`; the same action with new approvals for every duty is accepted |
