# Building blocks

| Field | Value |
|---|---|
| Status | Draft |
| Evidence | SPECIFIED only. Nothing in this folder is built. "Finance" below means the private 1.0.0 candidate of the Finance kit, not the published kit. |

A [Blueprint](../README.md) says what an AI role may do. These three parts enforce it, outside the model. Each has a one-page specification.

| Block | What it does | Start from |
|---|---|---|
| [Shared memory](SHARED_MEMORY.md) | Gives each role the records it may see, and nothing else | Finance's record store: works, read only |
| [Checked actions](CHECKED_ACTIONS.md) | Checks every action before it happens, does it at most once and leaves a receipt | Finance's admission gate: checks and logs, but has no receipts and no protection against repeats |
| [Test connector](TEST_CONNECTOR.md) | A pretend business system for testing writes safely | Finance's stand-in connector: since removed from the kit; its last version is the starting point |

## How they fit

```
role -> shared memory -> gate -> the role's own records
role -> checked actions -> gate -> connector (first: the test connector)
```

All three use one gate. A role holds a credential for its own endpoint only. It never holds a connector's credential, and it has no other route to a business system.

## Words used in the three pages

- **Proven offline:** Finance has the code, and its offline tests pass. No live business system was used.
- **Missing:** no code exists.

## Order of work

1. **Extract the gate and the record store** from Finance, with its tests. Finance then uses the extracted copy, so there is only one.
2. **Build the test connector.** Receipts cannot be tested without it.
3. **Add operation IDs and receipts** to the gate, tested only against the test connector.
4. **Add memory proposals.** A proposal is an action, so it uses step 3.

No real write connector is part of this work. The first one needs its own mandate, review and tests.

## Release gate for the first real write

No real write connector may be released or switched on until every receipt is also copied to a second machine, and a test shows that a changed, removed or missing receipt is detected there. The first version does not need this, because it writes only to the test connector. Until then, a machine administrator could alter receipts unseen.

## Test mode

The contract has only the modes `shadow`, `read-only` and `live`, so a write test would have to call itself `live`. A separate contract change adds a `test` mode, in which only the test connector may be used. Steps 2 and 3 above wait for it.
