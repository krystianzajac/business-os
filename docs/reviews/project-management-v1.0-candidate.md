# Project management playbook: the author's own review of the v1.0 candidate

- **Package and version reviewed:** `project-management`, "v1.0 candidate". Under `core/VERSIONING.md` that candidate is numbered 1.0.0-rc.1.
- **Date:** the record gives no date for the review itself. Git history shows it was first published here on 5 December 2026 (commit `46cda11`).
- **Not a review of 1.0.0.** The package has changed since. This is the author's own challenge, not an independent review.

The record below is unchanged. It was `REVIEW.md` in the package until 13 December 2026. File names in it refer to that package.

---

# Adversarial review v1.0 candidate
Author-led five perspectives: experienced PM, sceptical CFO, customer, security/risk and small-business operator. No independent reviewer invoked. Findings incorporated into candidate; independent review remains required.
| Finding | Severity | Disposition / fix | Verification and residual |
|---|---|---|---|
| Assignment implies spend/release/safety authority | Critical | Accept: reserved domain rights and downstream trigger classification | CORE 3/5; dispatch denies reservedDomain/hold/unknown trigger; live pending |
| Parallel teams overbook engineer or spend | High | Accept: resource owner reservations, aggregate exposure, atomic or proven exclusive serial | reserve fixture and limit/serial tests; real races untested |
| Stale green status and rebaselining hide delay | High | Accept: original baseline, forecast separate, exact evidence | stale forecast/false progress tests; live evidence pending |
| Acknowledgement treated as resolution | High | Accept: verified domain acceptance plus ack | ack alone and ack not resolution tests |
| Sponsor scope change bypasses contractual/quality gates | Critical | Accept: freeze change, domain approvals, revision check | revision/hold tests; actual owner verification pending |
| Injection, wrong tenant, replay, unknown write | Critical | Accept: untrusted content, tenant/policy checks, dedup/reconcile | tenant/policy/consumed/unknown tests; real authentication pending |
| Review suppression or excessive bureaucracy | High | Adapt: material-risk stop/direct escalation and proportional checks, mandatory policy binds | review test; actual protected escalation pending |
| Overload stalls entire organisation or orphan task | High | Accept: WIP, BAU capacity and unaffected work | ready/deps tests; actual scheduler pending |
| Small business duplicates systems or idle roles | Medium | Reject new hierarchy; shared capabilities and existing board | text inspection; overhead measurement pending |
| KPI gaming drives premature closure | High | Accept original cohorts, quality, benefit and intervention metrics | complete/false progress tests; scorecard audit pending |
| Outage restores stale authority, duplicate effect | Critical | Accept current revocation/fence, retain exposure, read-back | revoked/unknown/stop/readback tests; recovery drill pending |
| Missing after-hours coverage | High | Accept actual named coverage and authorised containment only | deployment inspection; coverage drill pending |
No known material design contradiction after author challenge; no independent assurance or operational effectiveness claimed. Central reviewer should attack trigger map, cross-tool capacity reservations, acceptance disputes, user burden and exception coverage.
