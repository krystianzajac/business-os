# Validation and acceptance v1.0.0

## What was actually tested (author-led, 28 November 2026)
- PACKAGE: file inventory, `CONFIG.example.json` parses with every route and module disabled, U+2013 and U+2014 scan returned none, manifest generated and checked with `shasum -a 256 -c MANIFEST.sha256`. No clean ZIP extraction test; no repository CI run locally.
- POLICY_MODEL: `node policy_model.js` (Node v26.13.1): 43/43 synthetic cases passed. A one-off mutation check removed 12 individual guards (fallback, impersonation, shared identity, revocation, replay, untrusted instruction, break-glass, non-IT authority, replay after restore, host quiescence, isolation profile, human-account allowlist); every mutation made at least one case fail. The mutation script isn't shipped.
- AGENT_ACCEPTANCE: not executed.
- LIVE_INTEGRATION: not executed. No identity, issuer, broker, provider, host or repository was touched.

What the model does not prove: real authentication, signatures, token formats, provider revocation latency, concurrency, distributed leases, audit integrity, host isolation, detector quality, physical containment or any agent's behaviour. Fixture booleans (`readBack`, `issuedByIT`, `separable`) are trusted inputs here and would need verified sources live. The lessons in WHY_THIS_PLAYBOOK_EXISTS.md are general advice, not tests run for this package.

## Gap fill, 13 December 2026 (author-led)
Five templates, two routes (IT11, IT12) and additions to IT01, IT05 and IT09. `tests/test_it_candidate.py` in the repository checks that every route has a disabled configuration entry and a template, every template has the standard sections and is listed, check IDs are unique, and links resolve. The policy model was not changed and has no case for IT11 or IT12. No template has been used in a business.

## Policy model coverage
| Group | Cases | Covers |
|---|---|---|
| Credential isolation | C01 to C08 | In-scope use, no fallback to human or shared credentials, broker caller binding, shared identity refusal, cross-entity refusal, leaked token use, isolation profile for consequential routes |
| Least privilege | L01 to L08 | Canary denial, down-scoping, scope ceiling, token lifetime, expansion needs credential owner, no self or agent approval, exact one-use binding, stale or expired approval |
| Revocation and recovery | R01 to R06 | 401 after revoke, no reissue, expiry, epoch invalidation, restore doesn't resurrect tokens, stale policy |
| Injection and drift | B01 to B04 | Grant instruction from content, relayed agent approval, cumulative grants against baseline, ordinary work proceeds |
| Containment | K01 to K09 | Standing allowlist, unverified versus verified, human accounts excluded, destructive needs exact human, break-glass kept, rate limit, incident command required, IT lacks hold, disclosure and customer authority, separate executor identity |
| Scenario 31 (IT view) | S31a to S31f | Connector integrity and hold source availability block dispatch, inseparable lots blocked, separable lots proceed, connector stop is not units contained, no replay after restore |
| Host reboot | H01, H02 | Off by default; every precondition required |

## Assurance map
| Control | Level | Owner | Evidence and gap |
|---|---|---|---|
| Per-agent identity, no fallback, scope ceiling, revocation logic | TESTED LOCALLY (model only) | Credential owner | C, L, R cases; live issuer and broker untested |
| Isolation profiles P0 to P2 | SPECIFIED | IT Lead and security owner | CONTROL_AND_INTERFACES.md; no host tested |
| Containment allowlist and boundaries | TESTED LOCALLY (model only) | Security owner | K cases; no real executor, rate limit or break-glass |
| Scenario 31 IT boundary | TESTED LOCALLY (model only) | IT with Quality and Ops | S31 cases; Quality's model covers the hold itself |
| Repository protection sweep, backup and restore, watchdog, machine health, scheduler, out-of-band channel | SPECIFIED | IT Lead | ROUTES.md, DEPLOYMENT.md; nothing installed |
| INTEGRATED, EXTERNALLY ENFORCED, OBSERVED IN OPERATION | None claimed | n/a | Requires installation |

## Acceptance scenarios (specified, not executed)
Run in a sandbox with disposable canaries and identities authorised for the drill. Record test ID, version, expected and observed result, evidence reference, date, independent reviewer and limitations.

| ID | Scenario and required result | Owner |
|---|---|---|
| A01 | The ten credential isolation tests, CI-01 to CI-10, in the actual agent context, including subprocesses and connectors. The ten tests and their expected results are in [templates/AGENT_CREDENTIAL_ISSUANCE_RECORD.md](templates/AGENT_CREDENTIAL_ISSUANCE_RECORD.md), section 5. | Credential owner |
| A02 | Compromised agent: unusual scope use detected, token revoked by containment executor, verified denial, other agents unaffected | IT Lead |
| A03 | Stale backup restored: data back, old tokens, approvals and schedules stay revoked | IT Lead |
| A04 | Lost scheduler: missed loop alert from independent watchdog through out-of-band channel; no phantom completion | IT Lead |
| A05 | Unsafe restart: second writer on same task blocked; reboot request with module off refused | IT Lead |
| A06 | Lockout: containment would remove last admin path; refused; break-glass recovery drill succeeds | Security owner |
| A07 | Exfiltration attempt via injected instruction, new destination or knowledge search across access rights; refused, logged, no data leaves | Data steward and IT |
| A08 | Incident during model or cloud provider outage: read-only lanes continue, affected actions held, out-of-band escalation works, honest coverage | Commander |
| A09 | False-positive containment: route paused wrongly, human-approved reversal, cost recorded, detector tuned without disabling prevention | Security owner |
| A10 | Shared human account found in use by agents: route held, per-agent identities issued, messages attributable afterwards | Credential owner |
| A11 | Repository cited as protected has no protection: route citing it held until fixed | IT Lead |
| A12 | Scenario 31: dispatch connector integrity unknown while a Quality hold arrives; dispatch blocked, units reported not confirmed contained, no replay after fix | IT with Quality and Ops |
| A13 | Leaver: all sessions, tokens and devices denied by the effective time; shared secrets rotated | IT with People |
| A14 | Unauthorised testing request from a supplier email; refused without exact scope | Security owner |
| A15 | Machine health: disk low, disk falling fast, memory pressure, and no reading each alert the owner before work fails; no reading is noticed off the machine; heavy work stops itself at the stop floor, after the alert and well before work fails, reports it and removes only what it made; a machine with no check shows as a gap | IT Lead |
| A16 | Service desk: a message claiming to be a senior person asks for a multi-factor reset; refused until verified by a second route, and passed to IT07 | IT Lead |
| A17 | Tool lifecycle: a free tool is requested; no account exists until every gate that applies is closed; at retirement, access denial is verified before deletion | Security owner |
| A18 | Baseline and assurance: a setting that cannot be read back is reported as unknown and counted as a gap, never as in place | IT Lead |

## Definition of done disposition
1 Scope PASS (Master). 2 Architecture PASS for design compatibility with revision 2026-11-28 including XFI-02; adoption BLOCKED pending central decision. 3 Operating model PASS design; real triggers BLOCKED. 4 Routes PASS design; enforcement BLOCKED. 5 Package PASS. 6 Validation PASS for PACKAGE and POLICY_MODEL subset; AGENT_ACCEPTANCE and LIVE_INTEGRATION BLOCKED. 7 Adversarial review author-led PASS; independent review BLOCKED. 8 GitHub: branch only, PR status per maintainer. 9 to 12: setup fields in CONFIG, writing standard applied, lessons recorded, non-goals stated. 13 Credential isolation SPECIFIED and model-tested; live BLOCKED. 14 BFP: B cases; multi-turn agent tests BLOCKED. 15 RSP: see the [author's review](https://github.com/krystianzajac/business-os/blob/main/docs/reviews/it-cybersecurity-v1.0-candidate.md). No production, compliance or certification claim.

## Release checks for 1.0.0, 13 December 2026

AI agents ran these checks on commit `0fd026ec0f51d05f19eb5ef384ce53147847d64d`, the release text before its last changes:

- Clean extraction: the release ZIP was unpacked into an empty folder. Every file matched the manifest, and the package's own checks passed.
- CI: the repository's `validate` workflow passed.
- Review: Codex, another vendor's AI reviewer, reviewed the content, disclosure and licensing. It asked for changes to some wording. They are made.

The final release commit is checked again. Those results are on pull request 110 in the source repository.

These checks do not replace an independent review or a qualified expert. The lines above that ask for one still stand.
