# Continuous security - build-time and post-release

**Applicable to every company and product.** The owning organisation sets its risk appetite, sector requirements, budgets, approved tools, incident owner and legal obligations. No company or private-repository names, secrets or internal findings belong in the distributable playbook. Use a project-specific security profile (`FORMS/SECURITY_PROFILE.md`) in the *project's* approved records. For a static site or isolated prototype, mark genuinely irrelevant categories not applicable with a reason; do not invent auth, payments, SAST or DAST requirements that do not fit.

**Security is an ongoing operational obligation, not a one-off CI checkbox.** A clean build cannot detect a vulnerability disclosed tomorrow, a stolen credential, a newly exposed endpoint, an unsafe configuration change or a package abandoned by its maintainer. Maintain a real asset/dependency inventory and a current threat model. Scan at changes and on a protected schedule, triage findings, verify fixes, monitor production exposure and revisit the profile when the attack surface changes.

## Select automated coverage by attack surface

| When | Required outcome | Candidate tooling (choose, pin and validate for the stack) |
|---|---|---|
| Every local change or PR | Detect leaked credentials and unsafe source changes; prove negative authorisation/security tests | Gitleaks/Trivy secrets; Semgrep CE or CodeQL where licenced; language lint/analyse; project-specific auth/RBAC/tenant/isolation tests |
| Every PR introducing dependencies or deploy config | Detect known vulnerable packages and unsafe infrastructure/container settings | OSV-Scanner, Dependabot alerts/updates where supported, npm/pnpm audit, pip-audit, `dart pub` advisory tooling or Trivy; Trivy config/image for Docker/IaC |
| Build/release at exact immutable revision | All required scans executed without error under protected CI; findings reviewed; dependency/image digests and deployed artefacts identified | Protected job results; lockfiles, pinned Actions and dependencies; SBOM (Syft/Trivy or equivalent) for consequential shipped products; signed image/device release where appropriate |
| After deployment - continually/event-driven, check at least daily | New CVEs and active exploitation affecting **already deployed** versions or live assets are found, even without a new commit | Provider security alerts/Dependabot, OSV feeds, CISA KEV, image/package registry advisories, asset inventory matched to deployed revisions |
| At least weekly (risk-adjusted) | Fresh full dependency/source/container/IaC scan and open-finding reconciliation, including branches/packages missed by change-only PR scans | Scheduled read-only OSV/Semgrep/Trivy or platform-native scanners; severity/exposure triage on the existing board |
| Periodic dynamic/exposure assessment | Test live application/API security, permissions, headers and externally exposed services without harming production | Authorised OWASP ZAP baseline or API scan on isolated staging; authenticated tenancy tests; least-privilege cloud posture checks; approved external attack-surface checks |
| Periodic governance, incidents and material changes | Confirm alerts have real owners, credentials/permissions are appropriate, exceptions expire, fixes deploy and recovery works | Owner access review, audit-log/anomaly checks, restore drill, incident tabletop, targeted independent penetration testing where risk/contract demands it |

## Every project keeps its own secret guard

- **Each project has two checks of its own:** a secret guard in the agent's session, and a secret scan in CI. The guard stops a key before it is written or posted. The scan catches what the guard cannot see.
- **Both are scoped to the project's own repositories.** Install the guard in project-level settings, not in the user-level settings that every project on the machine reads.
- **Never rely on another project's hook.** A machine-wide hook that happens to cover you is not your control: its owner can change, narrow or remove it without knowing that you depend on it.
- **If you find that you do rely on one,** build and prove your own first. Ask the owner to narrow theirs only after yours is live.

### What both checks must do

- **Fail closed.** An error, a timeout, a missing tool that the check requires or input it cannot read is a refusal, never a pass. Check what the scanner does when its own inputs fail: one widely used scanner exits 0 when the version-control command it calls has failed.
- **Never show the match.** Report the rule, the file and the line, not the value.
- **Use exact allowances only.** An allowance names one exact text, with its reason and who approved it. It never uses a path or pattern wildcard. Show by test that the same name with any other value is still refused. Turn off the scanner's other ways to allow a finding, such as inline comments, so that there is one list to review.
- **Treat a change to either check, or to its allowances, as a T1 change:** it is security policy.

The session guard also sets its hook to block when the hook itself fails or times out (`CONTROL/README.md`, integration step 4).

### Prove it with a realistic fake

A check that has never refused anything is not proven. Use a made-up key in a real provider's format, which opens nothing. Put it together when the test runs, so that no file in the repository holds it. An obvious dummy such as `password123` proves little, because scanners skip low-entropy values on purpose. A random value can also be missed by a general rule, so use a provider format where the test must never fail by chance. Where a random value is planted, the helper that makes it first checks it: it puts the value on a neutral line in an otherwise empty folder, scans with the scanner's own default rules, and draws another value until the scanner reports one (at most 30 draws, then it fails loudly, since a scanner that ignores every draw is the finding). Only then is the value planted where the project's own configuration is tested, and the test requires a finding there. The helper never returns a value the default scanner ignores. Test: a fake scanner that ignores one draw makes the helper redraw; one that ignores all draws makes it fail.

**Prove the CI scan in two steps, without pushing a key-shaped text:**

1. **The scanner finds a key.** Inside the CI job, make the fake in a temporary folder, scan it with the project's own settings and fail the job if it is not found. Do this on every run.
2. **The check blocks a merge.** On a throwaway branch, make the required check fail with a harmless change, such as a missing scanner settings file. Confirm that the host refuses the merge, then delete the branch.

If the host refuses a push because it recognises a key, that refusal stands. Do not bypass it or try another format.

**Prove that failures refuse too.** For each check, at the settings really in force, cause each of these once and confirm a refusal: the scanner is missing, the check times out, and an input cannot be read. Do it for every entry point the check covers, for example the shell, file writes and file edits. Repeat it after an upgrade of the agent tool, the scanner or the check.

### If the session cannot be guarded

Some agent tools have no hook that can block a call. The CI scan does not make up for that: it never sees a post, a message or a file outside version control. Until an equivalent check before each write is proven:

- record the session route as **not qualified**, with the tools and entry points that are uncovered;
- work in **restricted mode**: the agent has no access to real credentials, and a person checks any text before it leaves the machine, including posts, messages and pushes.

### Limits of the two checks

- A session guard reads literal text. It does not see a value that a command builds or fetches as it runs, and it is not a security boundary.
- A CI scan finds a key after it was pushed. A real key found there is exposed: revoke it first, then remove it.

## Choose tools that someone looks after

**Avoid scanner cargo cult.** One high-quality SAST plus a real SCA/secret gate is more valuable than five overlapping tools with no one handling alerts. A tool may not support a language, private repository or package type. Record actual coverage gaps and choose the best complementary control. GitHub Code Security/Secret Protection can incur licensing costs for private repositories; verify plan entitlement before enabling. Open-source CLI scanners are an alternative, not an automatic promise of complete coverage. Check tool vendor terms and data-processing requirements before sending code, logs, screenshots or findings to a cloud scanner. Prefer local/self-hosted where that better matches confidentiality and cost.

## Release and monitoring behaviour

1. **Protect the scanner policy, not just the scanner command.** A PR must not quietly remove scan targets, change severity thresholds, alter exclusions, disable checks, grant itself a waiver or forge a PASS. Required job definitions and waiver authority belong in a protected branch/ruleset/trusted CI context. Third-party actions and scanner versions should be pinned to reviewed versions/digests; upgrade deliberately. A failed, stale, timed-out or skipped *required* scan is `NOT_VERIFIED`, never green. Scanner scope must include the exact artefact/tree and all relevant lockfiles or images.
2. **Use the existing T1/T2/T3 risk system.** T1 includes authentication, payments, tenancy, exposed APIs, secrets, vulnerabilities, CI/security policy, production or cyber-physical controls. T1 keeps DA + separate independent verifier, negative tests, and full relevant security gates. Do not lower tier because a vulnerability fix is short or needs urgent release. Routine low-risk changes need the standard baseline, not a full penetration test on every commit.
3. **Triage, do not bury.** Record affected asset/version/exposure, finding/CVE, proof, exploit-in-the-wild status, severity, owner, mitigation/fix, deadline and exact retest. Prioritise known-exploited issues on reachable high-impact assets over a bare numerical CVSS ordering. A false positive or risk acceptance needs a time-limited independently authorised waiver and evidence; the implementer cannot exempt their own PR. Reopen overdue/expired exceptions. When a later review overturns an acknowledgement or approval, update or remove the exception record in the same change; a periodic check, run by the security owner or the scheduler against the authoritative review history (not the writer's copy), refuses an entry whose cited decision has a later contrary review. It requires installation until demonstrated. Test: an active waiver passes; then record a later decision overturning that same waiver and the check refuses it. Before asking for one, record the four answers of S3 in `CONTROL/RELEASE_ENFORCEMENT.md`. Aggregate open items in the *existing* security/incident board, not another ticket system. A security report is closed together with its repair, and a regular check counts the reports still open after a few days.
4. **Escalate meaningfully.** New exposed secrets: revoke/rotate and investigate use, not just delete source text. Known exploitation or critical unauthenticated exposure: invoke the project's security incident path promptly (including out-of-hours if required), assess compromise and contain. Non-emergency findings enter bounded remediation tasks with a deadline appropriate to exposure and risk. Security fixes inside standing repair authority can progress automatically through full independent checks.
5. **Monitor even when code is unchanged.** The deployed software bill of materials / lockfile/image digest and public endpoint inventory must be discoverable, and scheduled scans must include them. A previously passing PR report does not clear a newly disclosed CVE. Alerts must be routed to an actual monitored channel, with acknowledgement and verification of fix deployment.
6. **Keep spending bounded without creating a bypass.** Budget scanners, scheduled jobs, API quotas, hosted browser minutes and report retention within the protected spend envelope. Deduplicate overlapping jobs and exploit feed alerts before repeatedly calling an LLM. If billing or scanning visibility fails, alert, block the affected high-risk release, advance other authorised work and use the scoped emergency procedure; NEVER switch off a required security gate to save CI minutes.
7. **Test the monitor.** Intentionally simulate (in an isolated environment) a missing scanner report, stale advisory feed, new exploitable CVE, leaked test secret, unexpected cloud permission expansion, expired waiver and broken alert destination. Require a real alert and correct blocking outcome, not merely a green workflow in the repository.

## Specialised products (enable only when applicable)

- **Mobile:** Flutter/Dart tests and dependency checks, secure local storage, deep links, WebView and session boundaries, platform entitlement checks, release signing, SAST of platform plugins and OWASP MASVS-guided verification. iOS/Android signing material stays outside coding agents.
- **Multi-tenant SaaS:** negative cross-tenant reads/writes, RLS/ORM isolation, auth bypass, IDOR/BOLA, password resets, 2FA, webhook verification, payment idempotency and privileged service-to-service boundaries. Re-run targeted negative tests after relevant changes.
- **Infrastructure/configuration-as-code:** drift detection, narrowly authorised plan/apply, IaC scanner, cloud IAM/public-exposure review and audit trail. No unsupervised aggressive network scanning or privilege escalation.
- **IoT/firmware/cyber-physical:** firmware and third-party component inventory, static/binary checks where supported, device identity, secure boot and signed OTA verification, downgrade prevention, key extraction/rotation tests, local/cloud network boundary, command authorisation and fail-safe physical behaviour. These checks are additional to ordinary web API security; never treat a generic web scanner as device security certification.

## A practical deployment pattern (NOT installed by this ZIP)

The lead configures existing protected CI to run selected deterministic source/secret/dependency checks on PRs, extended checks for T1, and risk-appropriate scans for release artefacts. A read-only scheduled security job checks advisory sources against *deployed* versions daily and runs the full chosen scanner set weekly. A separate controlled staging job runs DAST at a cadence matched to risk. Findings flow into the existing board with a responsible human escalation path; urgent authorised fixes use the normal protected release gate.

Keep protected CI logic and credentials outside an editable implementer workspace. The security scanner tools, vendor billing integration, actual scheduled jobs, incident pager and policy enforcement are **NOT installed** merely by reading this playbook. The optional `CONTROL/scripts/security_probe.py` checks imported snapshot completeness and freshness, not the provenance or truth of the scan, the existence of a real scheduler, or provider-level release authority. It cannot be the only release gate. See `SECURITY/SETUP_RECIPES.md` for practical candidate commands and `CONTROL/examples/security_policy.json` and `security_snapshot.json` for illustrative schemas.
