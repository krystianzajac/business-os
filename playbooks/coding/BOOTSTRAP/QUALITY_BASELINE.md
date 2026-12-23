# Portable quality and operations baseline

This is a **risk-proportionate checklist**, not a demand to install a feature in every product. The owning organisation's legal, safety, security and engineering policies take precedence. Start from the product's actual data, users, threat model and operational commitments.

- [ ] **Identity and authorisation:** appropriate authentication, MFA for sensitive access, clear roles, tests that unauthorised users cannot access protected actions. Test cross-tenant isolation where tenancy exists.
- [ ] **Inputs and failures:** normalise/validate data, fail safely and return actionable errors. Critical API mutations are idempotent where practical; never silently lose writes or duplicate charges.
- [ ] **Secrets and access:** no secrets in client code, commits or logs; runtime validation; service-level least privilege; tested expiry/revocation and no admin tokens in agent/dev runners.
- [ ] **Privacy and records:** appropriate consent, minimisation, retention/deletion/export and jurisdiction-specific obligations. Clear ownership of customer data and subprocessors.
- [ ] **User experience:** accessible, responsive UI, perceivable loading/success/error for state-changing actions, safe confirmation for destructive operations, localisation/RTL only as required. Keep the UI minimal: no explanatory copy beyond what validation, errors and confirmations need, nothing shown twice, and one Save per page that has a save action.
- [ ] **Financial integrity:** payment/store rules when applicable, verified signatures/idempotence/reconciliation, plus metered CI/API/hosting monitoring and provider caps.
- [ ] **Operational assurance details:** for audit logs, system logs, application error reporting and backup/restore controls follow `OPERATIONS/OBSERVABILITY_AND_RECOVERY.md`; capture negative tests and evidence independent of the agent.
- [ ] **UK personal data:** where relevant, follow `SECURITY/UK_DATA_PROTECTION.md` for accountable roles, lawful processing, AI vendors, rights, deletion and breach response.
- [ ] **Observability:** health/readiness probes, structured redacted logs, actionable incident alerts, a real operator receiving them, objective release read-back.
- [ ] **Continuity:** measured RPO/RTO, independent encrypted backups for relevant data and files, periodic restore proof, recovery key custody separate from the systems they recover.
- [ ] **Continuous cyber security:** risk-proportionate threat model, scanner coverage inventory, automated secrets/source/dependency/IaC/container/mobile/device checks as applicable, **scheduled monitoring of deployed versions** for newly disclosed/known-exploited vulnerabilities, scan-failure alerts, assigned remediation and bounded exception expiry. Read `SECURITY/CONTINUOUS_SECURITY.md`.
- [ ] **Engineering assurance:** pinned toolchains/dependencies, static checks, negative and regression tests, required protected CI on exact revision, rollback and compliance checks relevant to the product.
- [ ] **Operational ownership:** company-controlled accounts, IP/licence documentation, cancellation/exit plan and evidence that the agents can run build, tests and permitted releases unattended.

**Evidence, not presence:** a schema labelled RLS is not proof of isolation; a `backup` workflow is not proof of restoration; a green agent self-report is not proof of protected release; a local hook is not a security identity. Require executable negative demonstrations for important claims.

## Tests that meet the real thing

Use what the change needs. A small T3 change needs none of the plans below.

- **T1. Real client, mocked transport.** Where a change depends on how a third-party library behaves (sign-in, storage, a device protocol), the test runs the real library over a mocked network. A hand-written fake of the library shares its author's assumptions; use one only for code you own. Your own adapters to a database or service get the same treatment: the real adapter runs against a fake transport, not against a stub of the adapter. If the real client cannot run in a test, the review record says why.
- **T2. Cleared as well as changed.** A conditional write is tested with the value unchanged, changed, cleared, and set from empty. Fixtures use the ID formats that each supported version really reports, not one invented format.
- **T3. Pin the behaviour you rely on.** Where correctness depends on one library behaviour, a small test asserts exactly that against the real library, so an upgrade that changes it fails in CI. List the security behaviours taken from a dependency (what it refuses, what it checks, how it signs) and pin each one. A dependency update that fails one of these tests is held for a person; the test is never edited to let the update through.
- **T4. State after the side effect.** A path that changes stored state and calls an outside service (mail, payment) changes the state only once the call has succeeded, or undoes it on failure. A test makes the call fail and reads the state. An endpoint that anyone can call and that spends a shared quota has its own rate limit.
- **T5. Decide, do not repair.** Start-up and recovery code decides: keep, discard, or ask the person to sign in again. It repairs state only where the review names every state it can run in, including after a deliberate act such as signing out, with a test for each.
- **T6. Control time.** A test waits for the event or uses a fake clock, never a fixed real delay, and its teardown waits for background writes. Prove a timing fix by slowing the operation on purpose: the old code fails, the new code passes.
- **T7. Performance guards use a control.** Compare the hard input with an easy input of the same length in the same run and fail above a ratio, never above a wall-clock time that a busy runner can miss.
- **T8. Absence is not an answer.** Delete a local copy, or clear a step the server is still owed, only when the server confirms that exact item. An empty, filtered or unreadable answer confirms nothing: access rules can hide the rows that still need it. Code that reads state from an outside system accepts only a shape it recognises; anything else is "unknown", never the value that looks safe. Test: a fake server that hides the row keeps the copy and the owed step, and with the row visible and confirmed both clear; a reply with a field missing, renamed or retyped gives "unknown", and a mutant that defaults the field fails.
- **T9. An override must not move credentials.** An override that changes where authenticated requests go (a base URL, proxy or host) accepts only a destination listed for that credential in the service access record (`BOOTSTRAP/SERVICE_ACCESS.md`), and only over https; both the host and the https scheme are checked before the token is read. The one exception is a loopback address, which may use http but only with a synthetic credential, never a real one; an override that names a script or file resolves to a path inside the repository. Test: with a fake server that records requests, an unlisted host, an unlisted https host included, and a listed remote host over plain http each give an error, no request and an unopened token file; a listed host over https reaches the fake; a loopback address reaches it with a synthetic credential only.
- **T10. Mask on the server.** A sensitive field is masked or left out where the server builds the response, never only in the page that shows it. Test: read the raw response and find no sensitive value; a mutant that moves the masking into the client fails.
- **T11. Lose the message, check the decision.** Where a lost, late or repeated message (a payment callback, a push, a reply, a sync) could lead the person or the system to a wrong decision, such as showing "paid" without payment, sending twice, or reading no answer as consent, the project lists that flow in its critical-journeys list (review rule R4) with one named test that injects the failure: in a browser test, at the network layer; in a client without a browser, where the message arrives. The test asserts the decision, not only that nothing crashed. A listed flow with no named test is a finding at review; if the project has no such flow, its list says so. Test: a mutant that treats a missing message as success fails the named test.
- **T12. Trace one failing seed before a failure changes a random test.** A test that uses random input prints its seed. When a change to it is made in response to a failure, the person making the change first reruns the failing seed alone and writes down what the trace shows (which input, which line). The test changes only if the trace shows that the test, not the code, is wrong, and the record says so. Dropping the seed, widening a tolerance or retrying until green is not a fix. The independent verifier asks for that trace before it accepts such a change, and rejects the change without it. A change to a passing test, such as adding seeds or printing the seed, needs no trace. Test: a mutant that breaks the code only on a rare input fails when its seed is replayed, every time.
- **T13. A promise on the screen has proof.** Text a person reads (screens, messages, emails, notices) that promises something is searched for promise words: permanently, forever, cannot be undone, erased, removed after, within N days or hours, automatically, always, never, immediately, "has been sent", "saved", "successfully", guaranteed, and their equivalents in every language the product ships. Each hit has a line on a project list: which code does this, and which test proves it. A hit with no line is a finding, and so is wording the code does not do; the text changes or the code does. The list is a starting point: a reviewer adds words it finds, and speech, images and text made in code are read by a person. Test: a project check fails on a promise word in any language file with no line on the list, and a mutant that removes the code behind a line fails its named test.

## Manual and exploratory testing

Use it for what automation cannot judge: a new journey, real hardware, print, sound, or whether an error message makes sense.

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

It applies where a slow or overloaded system would hurt a user or cost money.

1. **The owner sets the targets:** expected and peak load, the response time most users must see, and the availability the service promises. With no target there is nothing to pass; record "no target set" as an open question, never a pass.
2. **Budget and regression check.** Each important page and endpoint has a budget. CI compares the candidate with the base revision in the same run and fails above the agreed ratio.
3. **Load test before a launch and before an expected peak,** in an isolated environment with invented data: expected load, peak load, then upwards until something gives. Record what gave first and at what load. Synthetic load is a heavy job and goes through the queue. Never load-test production or another company's service without its owner's written yes.
4. **Scale plan.** One line per limit found: what gives first, at what load, the earliest signal, the next step and its cost. Review it when load reaches half the limit.
5. **Failover.** Where the service promises availability, stop one part in the isolated environment and measure how long recovery takes against the target. A design that should fail over is not evidence that it does.

## Browsers, devices and languages

- **Matrix.** The owner confirms the supported browsers, systems and screen sizes, from real use where it is known. Each row says automated, by hand or not supported. Main journeys run on every supported row before a release; a product tells people plainly when theirs is not supported.
- **Languages,** only where the product has more than one or will. Text lives outside code. Dates, numbers, currency, plurals, names and sorting use the platform's own locale functions. Tests run one longer language and, if supported, one right-to-left language, and fail on a missing translation. A person who reads the language approves legal, safety and price text.
