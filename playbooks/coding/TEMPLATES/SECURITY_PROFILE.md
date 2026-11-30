# [Project] - security profile (project-specific, do not publish with the playbook)

*Use the existing company security register or board where possible; do not create a competing ticket system. This template is optional for a simple prototype but required content must be recorded before releasing exposed services or customer data.*

## Identity and exposure

- **Legal owner and responsible security contact:** [entity, team, monitored escalation channel]
- **Asset scope:** [repos, deployed revisions/images, domains/APIs, DBs, mobile releases, devices if any]
- **Trust boundaries and threat model:** [what is public, sensitive, multi-tenant, payment, operational or safety-critical]
- **Data and regulatory classification:** [what is stored; residency, retention and compliance obligations]
- **Protected security policy and exception approver:** [external references, no credentials]
- **Budget and scan data processor:** [approved spend, provider terms and destination]

## Sensitive-path and change-risk inventory

- **Critical entrypoints and files:** [auth/permissions/tenant, money, database, signing, deploy, physical controls and policy paths, including innocently named files]
- **Protected policy location and tested patterns:** [ref to actual base-branch risk policy and negative test output]
- **Adversarial samples:** [one deliberate under-declared T2 sensitive change rejected; one genuine T3 documentation change accepted]
- **Semantic escalation owner:** [who classifies a sensitive change outside the filename map; this cannot be delegated to the regex alone]

## Automated assurance inventory

| Control | Where it runs | Tool + pinned version | What it covers | Trigger/cadence | Evidence and latest passing run | Trusted owner |
|---|---|---|---|---|---|---|
| Secrets and push protection | [PR] | [ ] | [ ] | [ ] | [ ] | [ ] |
| SAST/code rules | [PR] | [ ] | [ ] | [ ] | [ ] | [ ] |
| Dependency/SCA/advisories | [PR + scheduled] | [ ] | [ ] | [ ] | [ ] | [ ] |
| Infrastructure/container (if present) | [PR + scheduled] | [ ] | [ ] | [ ] | [ ] | [ ] |
| Security regression tests (auth/tenant/payment/API) | [PR + release] | [ ] | [ ] | [ ] | [ ] | [ ] |
| Dynamic/API/exposure tests (where authorised) | [staging] | [ ] | [ ] | [ ] | [ ] | [ ] |
| Deployed asset/CVE monitoring | [scheduled] | [ ] | [ ] | [ ] | [ ] | [ ] |
| Runtime detections and incident alerts | [production] | [ ] | [ ] | [ ] | [ ] | [ ] |
| Mobile/IoT-specific security (if present) | [platform CI/staging] | [ ] | [ ] | [ ] | [ ] | [ ] |

For a non-applicable control, record the *specific reason* and accountable acceptance. For a coverage gap, label `NOT ENFORCED` and link the remedy; do not tick PASS because a scanner exists in a README.

## Triage and recovery

- **Critical/exploited issue escalation:** [who is paged and how fast; containment authority]
- **Risk-based remediation objectives:** [exposed KEV / critical / high / other deadlines]
- **Existing finding queue:** [link, includes affected deployed revision, owner and retest]
- **Exception register:** [independent protected approver, expiry and compensating measures]
- **Recovery:** [rollback/rotation/audit review/restore runbooks]
- **Security drill evidence:** [failing PR check, stale scheduled check, new advisory and alert route]

This record is project data, NOT standing authorisation, a penetration-test certificate or a substitute for protected CI. See `SECURITY/CONTINUOUS_SECURITY.md`.
