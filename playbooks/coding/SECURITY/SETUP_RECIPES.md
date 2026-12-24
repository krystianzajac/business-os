# Practical scanner setup recipes (tool choices, not installed integrations)

Use the **project's actual language and threat model**. Verify current tools/flags and select a minimal, non-duplicative suite. Pin scanner binaries/actions, lock dependencies and put required checks in *protected* CI, not solely in editable app code. Never enable a paid service without the approved cost envelope and processing/privacy assessment. The commands below are examples to evaluate, **not a guarantee that a scanner is installed or catches everything**.

## 1. Build-time scans

For repositories with supported dependency lockfiles:

```sh
# OSV-Scanner v2: known vulnerabilities in supported lockfiles
osv-scanner scan source -r .

# Trivy: vulnerabilities, secrets and configuration; explicitly opt in to
# misconfiguration checks and make significant findings fail the command
trivy fs --scanners vuln,secret,misconfig --severity HIGH,CRITICAL --exit-code 1 .
```

Keep one shared scanner cache per host, not one per checkout (`OPERATIONS/DISK.md`).

A language-aware SAST step is separate: for supported sources, evaluate Semgrep CE or CodeQL (private-repo licensing must be checked). Prefer built-in language/compiler analysis and source-specific negative tests as an additional control, not a replacement for SAST. For secrets, choose a scanner with adequate Git history coverage and verified blocking behaviour; a simple filesystem scan may miss previously committed credentials. Test with disposable non-functional canary values and prove the scanner fails as expected.

A secret rule that matches commit hashes in bot text is tuned with an exact allowance (one text, one file, with its reason), never a wildcard and never by turning the rule off.

**Adversarial scan test:** change a test project so a known vulnerable fixture, fake test secret or insecure config is detected; record scanner exit status and immutable report. Do not commit real credentials or secrets as fixtures. Test that a PR cannot disable security jobs or loosen thresholds to merge itself.

## 2. Secure the continuous-integration boundary

- PR scanning: run necessary deterministic checks cheaply on each candidate; run heavyweight end-to-end/DAST only where risk or merge stage justifies it.
- Release scanning: verify the exact candidate tree and built artefacts, using a protected required check; a previous PASS from different code, dependencies or environment is not transferable.
- Third-party Actions and downloaded scanner binaries: pin reviewed immutable commits/digests when feasible, verify provenance and upgrade deliberately. Use minimum `GITHUB_TOKEN` permissions.
- Branch/merge-group protection: required checks must be registered in the provider's actual rulesets; an agent-authored YAML workflow alone does not enforce it.
- Keep build/test code executed from untrusted PRs away from production keys and signing assets, including on self-hosted runners.

## 3. Monitoring after deployment

Configure a real independent scheduler and alert destination. On a schedule (or via event-driven provider alerts), check the **versions actually deployed** and public asset inventory, not merely the repository's current `main`. Reconcile new advisories with your shipped dependency lockfiles, SBOM, images, mobile releases and firmware where applicable.

Typical split: high-priority advisory/feed check daily; full inventory scan weekly; authorised staging DAST or API test periodically according to exposure; immediate recheck after incidents or critical release changes. Keep scheduled CI job counts inside the owner-approved envelope. Use provider integrations/feeds rather than an endless LLM polling loop.

For web/API systems, consider OWASP ZAP baseline/API scanning against a disposable authorised staging target. Active scans, fuzzing or brute-force tests require a specifically authorised scope, rate limit and clean test data; do not unleash these on a live production system.

## 4. Prove that alerts and fixes really close

Send test incidents through the existing monitored alert channel. Simulate a stale scan and a newly disclosed vulnerable *deployed* dependency, and verify that they open actionable work, identify an owner, and trigger the appropriate release block/escalation. Record one successful full detection -> triage -> patch -> protected CI -> release read-back -> close cycle. Review recurring spend and overdue open findings weekly.

**Sample monitor only:** `CONTROL/scripts/security_probe.py` validates whether *supplied* snapshot records are present, within freshness windows and from the expected revision. It does not invoke the above scanners, prove their results, configure schedules or confer production authority. `CLEAR_SELF_ATTESTED` is a warning label, not proof of security.

## Sources to verify when configuring a project

- OSV Scanner v2: https://google.github.io/osv-scanner/usage/scan-source
- Trivy filesystem/secret/config scanning: https://trivy.dev/docs/latest/target/filesystem/
- Semgrep Community Edition: https://semgrep.dev/docs/
- OWASP ZAP: https://www.zaproxy.org/docs/
- GitHub secret/code security, plan restrictions: https://docs.github.com/en/get-started/learning-about-github/about-github-advanced-security
- Known exploited vulnerabilities: https://www.cisa.gov/known-exploited-vulnerabilities-catalog
