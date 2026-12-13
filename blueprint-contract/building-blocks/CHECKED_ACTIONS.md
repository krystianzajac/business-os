# Building block: checked actions with receipts

**Status:** SPECIFIED. The check is proven offline in Finance. Operation IDs, protection against repeats and receipts are missing.

This is the only path from a role to a change in any business system. It checks the action, does it at most once and records what happened.

## Interface

A role calls one tool, `request_action`:

| Field | Rule |
|---|---|
| `run` | The role's current run |
| `slot` | Names an operation reserved for this run in advance, in settings the role cannot change. The slot fixes the capability and the target |
| `payload`, `payload_sha256` | The content, and its hash, which must match |

It returns `refused`, `applied`, `not_applied` or `held`, with a reason and a receipt ID. Asking again returns the recorded result and sends nothing.

A named person can `list` held operations, `resolve` one with evidence, and `allow_retry`.

## What happens, in order

1. Check the credential, and that the slot is reserved.
2. Ask the gate: limits, live state, test pass, protection and halt, all read afresh.
3. **Claim or read, in one step that nothing can interrupt.** If the run and slot have no claim, write one to disk: a new operation ID, attempt, target and payload hash. If they have one, read it and create nothing. A claim is never deleted or given a new operation ID, also after a restart.
   - Only the caller that wrote the claim goes on to step 4.
   - Any other caller with the same target and payload hash gets the recorded result, or `held` if there is none yet. With a different target or hash, it is refused.
4. Check the halt again, then send to the connector with the operation ID.
5. Write the outcome, then the receipt.

If it stops between 3 and 5, the result is unknown and the operation is **held**. It is never sent again automatically. A person may allow a retry only after the connector has closed the earlier attempt for good, in one step (`fence` in the [test connector](TEST_CONNECTOR.md)). A lookup that finds nothing is not enough. The retry keeps the operation ID, target and payload hash, and gets a new attempt number.

## The receipt

Operation ID, attempt, role, run, capability, target, payload hash, limits revision, decision, outcome, the other system's own reference, time, and the hash of the previous receipt. Roles cannot write or change receipts.

## Guarantees

| Guarantee | State |
|---|---|
| Missing, stale, mismatched or unreadable evidence refuses the call | Proven offline |
| Nothing is remembered between calls, so a changed limit applies to the next one | Proven offline |
| A halt stops drafts and writes; an unknown halt state counts as a halt | Proven offline at the start of a check. The second check is missing |
| If the audit line cannot be written, the call is refused | Proven offline |
| One operation lands at most once, whatever the role repeats or rewords | Missing |
| Every request leaves a receipt, and a changed or removed receipt is detected | Missing. Removal of the newest receipts is detected only once a copy is kept elsewhere |

## Reuse from Finance

The gate, its evidence publisher, the shared contract for live state and test passes, and their tests. Finance gives every role read access only, so the gate's draft and write paths have run only in tests.

## Missing

1. The gate checks role, kind of action and service. It does not see the target or the payload.
2. Reservations, operation IDs, claims, held operations and receipts.
3. The second halt check.
4. Team, role and service names come from Finance's settings.

**Not in the first version:** schedules, stopping a run at its deadline, signed receipts. A copy of the receipts on a second machine is not in it either, but is a [release gate](README.md#release-gate-for-the-first-real-write) for the first real write.

## Done when

- [ ] Finance's gate tests pass unchanged on the extracted copy.
- [ ] With the test connector, a crash at each step leaves at most one effect, and every unknown result is held.
- [ ] Many callers use the same run and slot at the same moment, also from separate processes: there is one claim, one operation ID and at most one effect.
- [ ] The same slot with a different target or payload is refused, also when both arrive at the same moment and after a restart.
- [ ] A held operation cannot be retried after a lookup that finds nothing, only after its attempt is closed.
- [ ] A halt set between steps 2 and 4 stops the send.
- [ ] An altered receipt fails the check.
