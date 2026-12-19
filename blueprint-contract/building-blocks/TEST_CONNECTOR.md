# Building block: test connector

**Status:** SPECIFIED. An earlier, simpler version ran in Finance's offline tests and was then removed, when the record store took its place.

A pretend business system. It lets us test writes, crashes and repeats with invented data and no way to reach anything real.

## Interface

Only the checked-actions service may call it.

| Call | Result |
|---|---|
| `read(key)` | The invented value |
| `apply(operation, attempt, target, payload)` | `applied` with a reference; `duplicate` if that operation already landed with the same content; `conflict` if the content differs; `fenced` if that attempt was closed |
| `lookup(operation)` | `applied`, `fenced` or `absent`. `absent` does not prove that nothing is on its way |
| `fence(operation, attempt)` | Closes the attempt so that it can never land, or reports that it already has |
| `count(operation)` | How many times it landed. For tests only |

Any real write connector must also offer `apply`, `lookup` and `fence`. If a business system cannot support them, it cannot be used for automatic writes.

## Faults it can be told to produce

Stop before saving; stop after saving but before replying; reply late; refuse; give an unclear reply; ignore the operation ID; fail on `lookup`; fail on `fence`.

Faults are set when it starts, by the tester. A role cannot set them.

## Guarantees

| Guarantee | State |
|---|---|
| Every read, draft and write asks the gate first | Proven offline in the earlier version |
| The caller cannot choose its role | Proven offline in the earlier version, in its service mode only |
| No network, no real data and no credential for any real system | The earlier version was built this way. A check that enforces it is missing |
| It keeps its own record of what landed, separate from the receipts, so that the two can be compared | Missing |
| It refuses to start outside a test set-up, and a real set-up refuses to list it | Missing |

## Reuse from Finance

The last version before removal: one small file with its service mode, its invented records, and one log line for every call. Keep the settings path fixed: the earlier command-line mode let the caller choose it.

## Missing

1. Operation IDs. In the earlier version a second write with the same key replaced the first and left no trace.
2. `lookup`, `fence`, `count` and all the faults.
3. Its own user account and storage, so that the service under test cannot edit the evidence.
4. The two start-up refusals above.

## Done when

- [ ] Each fault has a test that shows the result it should cause in checked actions.
- [ ] With "ignore the operation ID" on, the at-most-once test fails. This shows that the test can catch a double write.
- [ ] It cannot open a network connection beyond its one caller.
- [ ] It refuses to start without the test setting.
