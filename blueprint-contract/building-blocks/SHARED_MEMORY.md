# Building block: shared memory

**Status:** SPECIFIED. Reading is proven offline in Finance. Writing is missing.

One service holds the team's records. Each role reaches only its own set. "Shared" means one service, not one pool: a record that two roles need is given to both.

## Interface

| Call | Who | Result |
|---|---|---|
| `read`, `search`, `context`, `list`, `find` | A role, at its own endpoint with its own credential | Records from that role's set only |
| `propose` (missing) | A role | A pending proposal and its SHA-256. It is not memory yet |
| `approve`, `reject` (missing) | A named person | The exact proposed bytes become a record, or are discarded |
| `correct`, `replace`, `delete` (missing) | A role proposes, a person approves | The old text stops appearing in any role's answers |

The role comes from the endpoint and credential, never from the request. The Blueprint's `memory.read` and `memory.write` scopes decide what is in each set. In shadow mode nothing proposed can be approved.

## Guarantees

| Guarantee | State |
|---|---|
| No credential, a wrong one or another role's is refused and logged | Proven offline |
| Every supported call (start, ping, tool list and tool call) asks the gate first; a refusal never reaches the records. An unsupported call gets an error without asking the gate, and never reaches the records | Proven offline |
| Only the five read tools are listed or callable | Proven offline |
| If the log line for a tool call cannot be written, its answer is withheld. There are two logs: the gate writes one line for every supported call it checks, and the store writes one line for every tool call. So a successful start, ping or tool list is in the gate's log only, and an unsupported call is in neither | Proven offline |
| A role cannot read another role's set | Proven offline against a stand-in memory engine. The real engine's own lock needs a live check |
| Nothing a role writes becomes memory until a person approves those exact bytes | Missing |
| A corrected or deleted fact does not come back through search, an index, an export or a restore | Missing |
| Text that looks like a secret is refused | Missing |

## Reuse from Finance

- The record store: one endpoint for each role, credentials stored only as hashes and read afresh on each call.
- One memory engine process for each role, with one project, no network and a clean index at each start.
- The cross-role probes, which attack another role's records and look for its markers in the answers.

## Missing

1. Roles, ports and service names come from Finance's settings. Take them from the rendered Blueprint instead.
2. Records are built into the image, so a change needs a new image. Load approved records from the business's own store.
3. The whole write path: propose, approve, correct, delete.
4. The call log keeps the start of each search text. Decide how long to keep it, or store a hash.
5. Export, and a restore on a clean machine that gives the same answers.

## Done when

- [ ] Finance's record store tests pass unchanged on the extracted copy.
- [ ] A second, invented department runs on it with settings only, no code change.
- [ ] With the real engine, each role's attack on another role's records returns nothing.
- [ ] A proposal appears in no answer before approval; a deleted record appears in none after.
