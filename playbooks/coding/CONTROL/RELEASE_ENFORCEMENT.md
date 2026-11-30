# Release enforcement: what candidate code can and cannot control

A passing check is only useful if the candidate cannot change or suppress the check that decides its fate. Do not confuse *reading a risk policy from the merge base* with *running a workflow defined by the merge base*.

## Three patterns

1. **Strongest:** an organisation-enforced ruleset **required workflow** from a separate protected governance repository/branch, where supported by the GitHub plan and repo visibility; the status checks also use source restrictions where available. Release identities, rulesets and bypass permissions are outside the coding agent's reach. Verify with an intentional workflow-disable PR, a forged PASS attempt and revocation test. This is appropriate for `RELEASE_ENFORCED`.
2. **Base-only minimum:** `CONTROL/examples/risk-tier-base-only.yml` uses `pull_request_target` to run the *base branch* checker and inspect PR Git objects as data, never executing PR code. It needs read-only token permissions and an actual required branch/ruleset check. GitHub may restrict this event on public repositories. Never check out the PR head, use PR-controlled scripts, pass it secrets, or consume its artifacts in the privileged job. Make an installation-specific negative test first. This mitigates the example self-edit bypass but does not create a separate deployment identity.
3. **Demonstration only:** `CONTROL/examples/playbook-tier.yml` uses `pull_request`. The candidate can edit the workflow file, potentially avoiding checks. The checker/policy may come from a trusted branch, **but the job itself is not independently protected**. Do not claim `RELEASE_ENFORCED` from this sample alone. Consider it a migration/testing scaffold.

A workflow file, status name, test result and role prompt are not owner authentication. For merge queue verify that every queued PR passed a trusted tier check before allowing `merge_group` mode (which skips synthetic merges). Ruleset configuration, eligibility and vendor features may change; inspect current provider docs at installation time.

## Elevated release is not protected CI

With an authenticated owner decision, a narrow low-sensitivity project may use the opt-in `lead_held_keys_accepted` bridge in `OPERATIONS/ELEVATED_MODE.md`. It must keep the same engineering tests and base-controlled risk check, explicit data restrictions, exact-tree provenance, read-back and audit. Label `ELEVATED_ACCEPTED` and `RELEASE_NOT_ENFORCED`; do not claim the independent credential guarantees of the protected path.

## Verification checklist

- [ ] Untrusted PR cannot modify/disable the required job (prove with negative PR)
- [ ] Untrusted PR cannot write a success status or use the source identity
- [ ] A workflow missing, skipped, timed out or inconclusive produces no release PASS
- [ ] PR and merge-queue SHA/tree match independently recorded verification
- [ ] Build, security scan, production rollout and rollback use authorised identities
- [ ] Release notes match the independently confirmed deployed revision; failed and rolled-back releases carry corrections, not success claims
- [ ] Ruleset exceptions/bypass identities are audited and outside coding workers
- [ ] Autonomous release and spend authority come from an external trusted record
