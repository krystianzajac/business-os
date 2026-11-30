# Cross-functional handover and evidence records

Private records only; references instead of copied sensitive material. This is a specification, not an authenticated transport or permission.

## Handover envelope (schema 0.1)
Schema version | common contract version/hash | source playbook/version | task/event ID | business-scoped idempotency key | correlation/parent goal ID | source/receiver and authenticated identity references | legal entity/tenant/environment | event type | timestamp/time zone | owner | intended outcome | acceptance criteria | due/SLA | dependencies | authoritative resource reference/revision | source shared risk class/rationale/local tier/policy revision | sensitivity/minimum necessary data references | authority reference (not permission) | maximum cost/commitment and currency where applicable | evidence references | unresolved findings | original local state/shared state | required acknowledgement | expiry/escalation.

Receiver records: acknowledgement (accepted/rejected/blocked/needs clarification), authenticated receiver, independent risk class and local tier, binding policy revision and rationale, data eligibility, verified dependencies, authority status separately, next owner/action/due, evidence and expiry. Deduplicate before creating any work or commitment. No accepted handover is itself approval. Completed requires verified outcome and required acknowledgement. An unknown side effect remains unknown until reconciled.

## Control evidence register
Control ID | requirement | evidence level (SPECIFIED / TESTED LOCALLY / INTEGRATED / EXTERNALLY ENFORCED / OBSERVED IN OPERATION) | scope and version | evidence references | responsible owner | environment | date | limitations | review/expiry. Never promote an offline fixture result to live evidence.

## Authoritative record ownership and compatibility
Record type | authoritative system reference | accountable owner | read/write roles | freshness | merge/conflict rules | retention/classification | metric definitions/lineage | tenant/environment | fallback. Interface | source/receiver versions | schema version | common contract hash | live capability | tested negative cases | compatibility verdict | owner | migration and rollback references.
