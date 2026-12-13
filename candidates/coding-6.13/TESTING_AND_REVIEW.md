# Testing and review additions (proposed for the next Coding release)

**Candidate: not released, not certified.** It grants no authority. Each item names the released page it would join. Source: adopter feedback and a private scope analysis, both generalised. [GAPS.md](GAPS.md) says which item closes what and how it is checked.

Use what the change needs. A small T3 change needs none of the plans below.

## Tests that meet the real thing

These join `BOOTSTRAP/QUALITY_BASELINE.md`.

- **T1. Real client, mocked transport.** Where a change depends on how a third-party library behaves (sign-in, storage, a device protocol), the test runs the real library over a mocked network. A hand-written fake of the library shares its author's assumptions; use one only for code you own. If the real client cannot run in a test, the review record says why.
- **T2. Cleared as well as changed.** A conditional write is tested with the value unchanged, changed, cleared, and set from empty. Fixtures use the ID formats that each supported version really reports, not one invented format.
- **T3. Pin the behaviour you rely on.** Where correctness depends on one library behaviour, a small test asserts exactly that against the real library, so an upgrade that changes it fails in CI.
- **T4. State after the side effect.** A path that changes stored state and calls an outside service (mail, payment) changes the state only once the call has succeeded, or undoes it on failure. A test makes the call fail and reads the state. An endpoint that anyone can call and that spends a shared quota has its own rate limit.
- **T5. Decide, do not repair.** Start-up and recovery code decides: keep, discard, or ask the person to sign in again. It repairs state only where the review names every state it can run in, including after a deliberate act such as signing out, with a test for each.
- **T6. Control time.** A test waits for the event or uses a fake clock, never a fixed real delay, and its teardown waits for background writes. Prove a timing fix by slowing the operation on purpose: the old code fails, the new code passes.
- **T7. Performance guards use a control.** Compare the hard input with an easy input of the same length in the same run and fail above a ratio, never above a wall-clock time that a busy runner can miss.

## Manual and exploratory testing

This joins `BOOTSTRAP/QUALITY_BASELINE.md`. Use it for what automation cannot judge: a new journey, real hardware, print, sound, or whether an error message makes sense.

1. **Plan, before the build is frozen.** Copy the table into the task. One row per objective, taken from the accepted criteria and the main risks. If no row needs a person or a real device, say so and stop: the plan is done.
2. **Run on the frozen revision.** Record the exact revision, device, browser and test account. Use invented data.
3. **Explore in short sessions.** Each has one question ("can a person get stuck after a failed payment?") and a time limit. Note what was tried, not only what broke.
4. **Record.** Each row ends as pass, fail or not run, with a reason for not run. A failure becomes a finding through the normal route. Not run is never a pass.
5. **Automate what repeats.** A row run by hand for the third release becomes an automated test, or its row says why not.

| Objective and source criterion | Steps or session question | Revision, device and browser | Expected | Result and evidence | Who and when |
|---|---|---|---|---|---|
| | | | | | |

Evidence stays with the task. Keep the last run and anything a finding cites; the rest goes (`OPERATIONS/DISK.md`).

## Performance and scale

This joins `BOOTSTRAP/QUALITY_BASELINE.md`. It applies where a slow or overloaded system would hurt a user or cost money.

1. **The owner sets the targets:** expected and peak load, the response time most users must see, and the availability the service promises. With no target there is nothing to pass; record "no target set" as an open question, never a pass.
2. **Budget and regression check.** Each important page and endpoint has a budget. CI compares the candidate with the base revision in the same run and fails above the agreed ratio.
3. **Load test before a launch and before an expected peak,** in an isolated environment with invented data: expected load, peak load, then upwards until something gives. Record what gave first and at what load. Synthetic load is a heavy job and goes through the queue. Never load-test production or another company's service without its owner's written yes.
4. **Scale plan.** One line per limit found: what gives first, at what load, the earliest signal, the next step and its cost. Review it when load reaches half the limit.
5. **Failover.** Where the service promises availability, stop one part in the isolated environment and measure how long recovery takes against the target. A design that should fail over is not evidence that it does.

## Browsers, devices and languages

This joins `BOOTSTRAP/QUALITY_BASELINE.md`.

- **Matrix.** The owner confirms the supported browsers, systems and screen sizes, from real use where it is known. Each row says automated, by hand or not supported. Main journeys run on every supported row before a release; a product tells people plainly when theirs is not supported.
- **Languages,** only where the product has more than one or will. Text lives outside code. Dates, numbers, currency, plurals, names and sorting use the platform's own locale functions. Tests run one longer language and, if supported, one right-to-left language, and fail on a missing translation. A person who reads the language approves legal, safety and price text.

## Reviews that find the gaps

These join `PLAYBOOK.md` section 5 and the reviewer pages. They change review rules, so the owner approves them at release.

- **R1. At least three mutations.** A T1 or T2 review breaks the change on purpose in at least three ways and records which test went red for each. A mutation nothing caught is a finding. If the change has fewer than three behaviours to break, the review says so.
- **R2. Name the layer that enforces.** For a change that looks like a permission change, the review names where access is really enforced (server route, row rule, database function) before it judges whether access widens. A check in the browser protects nothing.
- **R3. A short recheck for a pure merge.** When a reviewed change only had its base merged in, the reviewer may recheck the output of `git show --remerge-diff <merge commit>` and CI on the new head, instead of the whole change. It applies only if every resolution is mechanical, such as two import lines kept. Anything that touches logic, or a T1 file, gets the normal recheck.
- **R4. Critical journeys.** The revenue paths (sign-up, checkout, payment, renewal, refund) and the paths that let people in are listed, each with the automated test that covers it. Before risky work on one, the DA writes three ways it could fail and how each would be noticed.
- **R5. One architecture owner.** The setup record names who decides architecture. A change to a boundary, a data store or an outside dependency gets a short decision record before code. Where rules for the sector apply, the record names them and who checked.
- **R6. A second model family for the riskiest changes.** Before a change to access, identity, inboxes, secrets or core rules is merged or deployed, a reviewer running on a different provider's model also tries to break it, because one family shares its blind spots. No provider is prescribed. Where only one is available, the review says so and the owner accepts that gap.

## Releases that ship what was tested

These join `CONTROL/RELEASE_ENFORCEMENT.md` and `SECURITY/CONTINUOUS_SECURITY.md`.

- **S1. Pin a held promotion.** A promotion to production opens from a branch fixed at the tested commit, never from the moving integration branch, where every later merge joins it untested. Before merging into a branch, look for open promotions that read from it.
- **S2. Read back, then write the status.** A board status changes only after reading the thing it claims: the merge state, the deploy result, the running revision. If the read fails, the status stays as it was.
- **S3. Reachability before an exemption.** Before asking to waive a minimum package age or an advisory, record four things in order: is it a production or a development dependency; does it affect this platform; is it in the production bundle; what does waiting cost. An exemption without all four is refused.
- **S4. Release-note checks.** A project's own checker fails on an empty notes folder and on a file type it does not know, and requires the publication field of `TEMPLATES/PRODUCT_RELEASE_NOTES.md`. The playbook ships no checker.
- **S5. Built from a named commit.** Fetch first and build from the remote's commit, never from a local copy that may be behind. Every artefact names its source commit, and the release check compares that with the remote.
- **S6. Ready means run on the target.** "Release-ready" needs a run on the real target or an exact copy of it. A rehearsal that skipped steps lists each one as NOT CHECKED. When a candidate is approved, its release change and its one owner card are opened the same day, not left as a draft.
- **S7. Support sees it first.** Where a release changes what customers see or do, the person who answers them is told before rollout and can raise a concern.
- **S8. A defect from customer experience is acknowledged.** *Trigger:* customer experience hands over a defect. *Artefact:* its minimal reproduction without customer data: steps, expected and actual result, version, scope, severity, workaround and acceptance test. *Owner:* the engineering lead, who puts it on the normal task card. *Acknowledgement:* accepted with the card's link, or returned with the one thing that is missing, within the time the owner has set for its severity; silence is not acceptance. When the fix is live, the lead sends the version read back from production. Customer experience keeps the customer informed and checks the fix; a merged fix does not close the case. Holds and corrective actions stay with Quality.
- **S9. A pass names what ran.** For each suite, a report gives its scope and its exit code: "full suite through the queue: exit 0", or "full suite: refused, exit 75; one test file run directly: exit 0". A run that was refused, timed out or covered only a part is reported as that, never as a pass. A partial run is extra evidence; the change stays "not yet verified" until a full run, local or in CI, passes at the same commit.
