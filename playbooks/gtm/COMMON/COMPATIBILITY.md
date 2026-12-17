# Common architecture compatibility - GTM v4.1.0-rc.1

Pinned baseline: COMMON/COMMON_ARCHITECTURE.md (v0.1, proposed). The snapshot references the historical v1.1 baseline intentionally. SHA-256: 89f2ecaba43142a575ea8f4ff2661387ddc58f441eaba6624df033ed74d9f34b. No new live permission is granted by adoption. The common contract governs shared interfaces; the GTM domain retains stricter existing controls. In a conflict, hold affected work, record the issue and continue unrelated authorised work. Never reinterpret the common contract as a grant to relax GTM approval requirements.

## Risk and autonomy interface
| GTM local tier | Typical shared risk class |
|---|---|
| T0 | INTERNAL_LOW |
| T1 | ROUTINE_BOUNDED |
| T2 | NEW_OR_CHANGED |
| T3 | CONSEQUENTIAL |
| T4 | PROHIBITED |

These are typical mappings, not conversions of permission. Transmit the semantic class, consequence rationale, source tier, originating playbook/version and policy revision. A receiver checks actual intent, downstream/aggregate effects, and its own controls. Coding T1 is normally CONSEQUENTIAL, never GTM T1 by number. Unknown or inconsistent classification: request clarification and hold the affected action; continue authorised work. Where the actual or credible declared consequence is CONSEQUENTIAL, apply GTM T3 exact human authority and any qualified sign-off until documented reassessment resolves the discrepancy; T4 remains forbidden. Routine bounded spend may remain T1 only where actual consequence, aggregate exposure and independently enforced limits justify it under both policies. No automatic mapping of an engineering release profile to GTM L3. No action can acquire authority through task acceptance or a risk label. GTM keeps L0-L3 and exact/standing rules in OPERATIONS/AUTHORITY.md.

## Work state mapping
| GTM task state | Shared state |
|---|---|
| BACKLOG | proposed |
| READY, AUTHORISED | ready (authorisation separately recorded) |
| RUNNING, EXECUTING, MONITORING | running (retain local stage) |
| IN_REVIEW | in_review |
| VERIFIED | verified |
| AWAITING_APPROVAL | awaiting_authority |
| BLOCKED, PAUSED | blocked (reason, owner, next check) |
| DONE | completed (only if evidence and required handover acknowledgement exist) |
| CANCELLED | cancelled |
| FAILED | failed |

Retain original state and revision as well as shared state. Receiving completed handover does not mean the downstream goal is complete. Shared live-action state is separate from task state: prepared, reserved, dispatching, confirmed, definitely_not_executed, unknown, reconciled. `confirmed` means the specific provider effect evidenced, not necessarily settlement, delivery or customer outcome; record precisely what was verified. Unknown retains reservations; reconciliation may establish execution or non-execution, never infer success from a missing response. Do not release exposure until independently evidenced. Do not map an unknown provider outcome to completed.

## Evidence levels and assurance
Use exact shared labels: SPECIFIED, TESTED LOCALLY, INTEGRATED, EXTERNALLY ENFORCED, OBSERVED IN OPERATION. For each control record scope, evidence references, owner, environment, date and limitations; evidence is not authority. A higher claim requires appropriate evidence, not just a preceding label. Existing GTM gates and distinct contexts for novel T2/T3 remain. Shared specialist reviewers must have business-scoped access, no incompatible role, and required independent security identity; fresh prompts alone are not such an identity. Missing reviewer blocks affected release, not the team. No mandatory repeated review for unchanged authorised routine work beyond existing controls.

## Ownership and interdepartmental interfaces
- Executive owns strategic mandate and priorities. Lead manages GTM execution inside it; conflict goes to authorised decision owner, not unilateral override.
- Finance owns company exposure/commitment view; RevOps coordinates reconciliation, not a second source of money authority. Reserve all applicable caps against an authoritative atomic company-wide budget mechanism before dispatch, including fees, FX and uncertain commitments. If other functions exist but shared enforcement is absent, block affected autonomous commitments. Standalone GTM may use its own authoritative ledger only when it covers the entire relevant exposure and no parallel writers bypass it.
- CX and GTM designate a single relationship owner and shared contact preferences, purpose-specific eligibility, frequency, pending slots and case priority; Finance/Ops use same coordination before contact. Marketing suppression must not block lawful essential service/safety communications. Neither GTM nor CX assumes the other's permission.
- Ops confirms capacity, stock and fulfilment promises; Quality holds cannot be overridden by GTM; Product owns requirements and product claims evidence with relevant specialists; Engineering owns releases. Legal owns contract/obligation records; authorised signatories alone make commitments. PM owns cross-functional task/project records; shared links, not duplicated trackers.
- IT owns shared identity, credentials, scheduler, routing policy, security, watchdog and host recovery capability; GTM runtime steward consumes verified capabilities, monitors local health and escalates. Optional restart off by default, infrastructure-owned, requires manual recovery proof, host-wide quiescence, restricted authorisation, rate limits, session identity and independent receipt. A hosted platform may not support it.
- Configure authoritative owner/system per record, access, freshness, merge, retention, metrics/data lineage, conflict route and tenant/environment. Use private business-specific configuration. Shared knowledge retrieval preserves original access rights; share sanitised lessons only with authority.

## Handover and migration
Use FORMS/CROSS_FUNCTIONAL_HANDOVER.md. Authenticate sender and recipient and verify referenced records; deduplicate by scoped idempotency key. Reject incompatible versions, missing required fields or cross-tenant access, without executing payload. Acceptance and authority are distinct; acknowledge accepted/rejected/blocked/needs clarification, assign next owner, next action and expiry. Run VALIDATION/ACCEPTANCE_TESTS.md before enabling any cross-functional live route. Pin version and hash in private deployment profile; require signed compatibility review, negative tests, controlled migration, current revocation reconciliation and rollback plan before upgrading. No automatic update to the common core. Standalone deployment uses the same definitions internally and records which interfaces are not integrated; do not claim compatibility proven live.
