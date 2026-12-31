# Configuration-as-code route - operational systems and live ERP

Use this route for Odoo configuration, Terraform, Kubernetes, cloud settings, workflow configuration and any system where 'apply' mutates a live external environment. Production data and operational impact may be much more important than a Git diff.

**Do not discard an existing real harness.** If the repo already has `plan`, `apply --expect-hash`, deletion refusal, secrets blocking and an append-only apply log, these are stronger practical controls than a generic PR gate. Keep and exercise them. The v5 risk tiers and review roles supplement that system; they do not replace its command boundary.

## Minimum safe cycle

1. Establish authorised target system, environment, scope and credentials through a protected mandate/capabilities source. State the intended *observable target configuration*, invariants, prohibited changes and expected read-back, referencing existing ADR/policy. This desired-state contract is the specification; do not add a generic feature spec or new board by default. Never infer live apply permission from a chat prompt alone.
2. Generate a read-only plan/diff against the actual target state. Freeze the hash of the plan and its expected target state. Confirm target identity and expected state/version so drift is visible.
3. Independent reviewer checks the plan against ratified policy/ADR and scope, looking particularly for deletions, changed identity, privilege expansion, downtime, secret values and unexpected side effects. For consequential changes use separate DA and verifier. For narrow, reversible changes reuse the existing fast lane.
4. Execute only via the trusted apply tool enforcing exact expected hash and the project's allowed operation classes. If state changes, the plan must be regenerated and re-reviewed; do not 'force' apply to bypass drift.
5. Read back the actual changed settings or API state, compare to the authorised desired-state contract and approved plan, record immutable/append-only audit entry and verify rollback where possible. If actual state differs, record the discrepancy and re-plan under the existing hash guard; do not endlessly retry apply or rewrite desired state to match an unintended mutation.
6. Apply automatic continuation only where the existing protected operator already supports it. If live apply is not authorised or cannot be guarded, continue analysis/plan work and flag `APPLY_NOT_ENFORCED` for that task.

## Distinctions from application CI/CD

- A GitHub PASS may verify source, but may not prove a live ERP change is appropriate or actually applied. Require plan/hash and target-state proofs.
- The runtime apply identity must be separated from the coding or read-only analysis identity wherever possible.
- A change to the plan/apply guard itself is Tier 1 governance change, never treated as ordinary config.
- Don't install a second task board, PR workflow or release service merely to conform to a universal diagram.

## Cost of live operational changes

Treat cloud infrastructure upgrades, recurring vendor/licence fees, storage, automation intervals, provider API metering and expanded environments as resource mutations. The protected `plan` should include cost deltas against the owner-approved spend envelope when available; the deploy/apply command must never turn a 'free' draft into an unbounded recurring invoice. Do not fake IAM permission or billing visibility, and do not weaken expected-hash apply protections to save money.
