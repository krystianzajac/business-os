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

## Releases that ship what was tested

- **S1. Pin a held promotion.** A promotion to production opens from a branch fixed at the tested commit, never from the moving integration branch, where every later merge joins it untested. Before merging into a branch, look for open promotions that read from it.
- **S2. Read back, then write the status.** A board status changes only after reading the thing it claims: the merge state, the deploy result, the running revision. If the read fails, the status stays as it was.
- **S3. Reachability before an exemption.** Before asking to waive a minimum package age or an advisory, record four things in order: is it a production or a development dependency; does it affect this platform; is it in the production bundle; what does waiting cost. An exemption without all four is refused. A finding that cannot be reached at run time is not hotfixed to production: it is fixed on the development branch, and the exemption record names the scan result that stays red meanwhile and the promotion that clears it. The judgement that the finding cannot be reached is accepted only through the independent, time-limited waiver of `SECURITY/CONTINUOUS_SECURITY.md` (point 3): the record names the evidence and the authorised reviewer. Until that waiver is accepted, the ordinary response and release gates stay in force. The scan is neither switched off nor loosened.
- **S4. Release-note checks.** A project's own checker fails on an empty notes folder and on a file type it does not know, and requires the publication field of `FORMS/PRODUCT_RELEASE_NOTES.md`. The playbook ships no checker.
- **S5. Built from a named commit.** Fetch first and build from the remote's commit, never from a local copy that may be behind. Every artefact names its source commit, and the release check compares that with the remote. A bench or acceptance build is built from the release-candidate commit, and its SHA equals the shipped SHA.
- **S6. Ready means run on the target.** "Release-ready" needs a run on the real target or an exact copy of it. A rehearsal that skipped steps lists each one as NOT CHECKED. A release that carries many queued migrations is first rehearsed on schema-only copies of each real environment, each shown equal to its source by a read-only fingerprint: apply all, roll back all, apply again; guards that depend on data and locks on large tables are listed NOT CHECKED. Before merging a client that deploys on merge and reads a new column or function, read the schema of every environment it reaches and record it in the merge note. When a candidate is approved, its release change and its one owner card are opened the same day, not left as a draft.
- **S7. Support sees it first.** Only where there is a support team: when a release changes what customers see or do, the person who answers them is told before rollout and can raise a concern.
- **S8. A defect from customer experience is acknowledged.** *Trigger:* customer experience hands over a defect. *Artefact:* its minimal reproduction without customer data: steps, expected and actual result, version, scope, severity, workaround and acceptance test. *Owner:* the engineering lead, who puts it on the normal task card. *Acknowledgement:* accepted with the card's link, or returned with the one thing that is missing, within the time the owner has set for its severity; silence is not acceptance. When the fix is live, the lead sends the version read back from production. Customer experience keeps the customer informed and checks the fix; a merged fix does not close the case. Holds and corrective actions stay with Quality.
- **S9. A pass names what ran.** For each suite, a report gives its scope and its exit code: "full suite through the queue: exit 0", or "full suite: refused, exit 75; one test file run directly: exit 0". A run that was refused, timed out or covered only a part is reported as that, never as a pass. A partial run is extra evidence; the change stays "not yet verified" until a full run, local or in CI, passes at the same commit.
