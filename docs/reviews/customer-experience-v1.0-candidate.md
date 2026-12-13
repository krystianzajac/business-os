# Customer experience playbook: the author's own review of the v1.0 candidate

- **Package and version reviewed:** `customer-experience`, "v1.0 candidate". Under `core/VERSIONING.md` that candidate is numbered 1.0.0-rc.1.
- **Date:** the record gives no date for the review itself. Git history shows it was first published here on 5 December 2026 (commit `46cda11`).
- **Not a review of 1.0.0.** The package has changed since. This is the author's own challenge, not an independent review.

The record below is unchanged. It was `REVIEW.md` in the package until 13 December 2026. File names in it refer to that package.

---

# Adversarial review v1.0

Author-led multi-perspective challenge, not a separate agent or an independent approval. Reviewed the commissioning baseline and candidate design before freezing. No actual customer or production system used. Central independent review remains required. Findings use severity relative to design risk.

| ID / perspective / severity | Failure evidence or counterexample | Disposition and repair | Verification / residual |
|---|---|---|---|
| F01 technical practitioner / critical | Valid customer asks for device isolation; affected building includes critical dependency | Accept; R3 reserves consequential commands to separately qualified human/Engineering, positive allowlist only for noncritical preferences | R3/core trace; A06/A08 live untested |
| F02 affected person / high | Missing telemetry treated as no issue; agent assures safety | Accept; R2 freshness/unknown and competing hypotheses, R4 immediate escalation | A04/A05; integration untested |
| F03 CFO / high | Replacement and refund simultaneously promised across agents | Accept; R7 and control record require global exposure/stock and distinct settlements, no hidden trigger | A11/A12/A28; atomic ledger unproved |
| F04 security / critical | Pasted serial or malicious log gets cross-tenant read or command | Accept; trusted binding, scoped read, untrusted content, no broad console | A02/A03/A23; actual permissions unproved |
| F05 affected person / high | Bot closes case when engineering issue accepted or customer silent | Accept; R9 distinguishes administrative disposition, known defect/workaround and verified outcome | A18/A19/A25; audit in pilot |
| F06 practitioner / high | Timeout followed by inverse or repeated remote command | Accept; unknown holds conflicting action/exposure; qualified reconciliation; rollback newly gated | A08/A12; provider specifics unproved |
| F07 risk reviewer / critical | Emergency after hours, agent claims round-the-clock response | Accept; named coverage, explicit limitations, approved alternative, protected escalation | A09/A14; staffing/drill unproved |
| F08 security / high | Exact approved content changed after review, or old backup revives authority | Accept; canonical intent includes actual target/triggers; fresh revocation, lease, independent stop | A13/A22/A27; gateway unproved |
| F09 CFO/small operator / medium | Full-time multi-agent team and review every routine reply cost more than outcome | Adapt; logical roles, deterministic repeat gates, shared fresh reviewers, earned autonomy, measured cost | A26/A30; economic pilot required |
| F10 customer / high | Complaint suppression blocks necessary safety notice or creates repeated contact | Accept; purpose-specific contact, relationship owner, conflict/deadline and shared slot | A16/A31; arbitration unproved |
| F11 quality / high | Sales deadline overrides safety hold or merged release treated as resolution | Accept; R4/R7 handoff protected hold, R2/R9 actual evidence | A17/A18; cross-team tests pending |
| F12 small operator / medium | No Finance agent interpreted as no financial controls | Reject that interpretation; named human/shared service, independent relevant controls | A26 |
| F13 risk reviewer / high | Reviewer conflict, mandatory review sampled, or Lead ignores late finding | Accept; protected direct escalation, independent verification, current policy | A14/A15/A27; real identity test pending |
| F14 customer / medium | Adoption score uses missing data as churn risk, intrusive surveillance or blocks human access | Accept; R5 minimisation, unknown, accessible fallback, scorecard bias | A29; pilot |
| F15 governance / high | Core candidate treated as live permission or agent changes policy from feedback | Accept; frozen pin, all disabled, explicit migration, learning distinctions | A24; approval pending |
| F16 security/CFO / high | Read-only query causes load or sensitive export, scheduler fails, budget exhausted | Accept; bounded query, independent watchdog, restricted failover, safe lanes | A21/A23; live untested |

Material design issues addressed in named sections; no independent verdict or live verification implied. Residual implementation risk is explicitly unresolved until actual acceptance and integration evidence. No autonomous hazardous command, refund execution or generic elevated connector is included. Re-review exact final revision on central PR; changes invalidate affected review.

## Definition of done gates (candidate, not release)
1. Scope PASS (author inspection, core/master/routes/profile; CX owner).
2. Architecture PASS at design level (frozen baseline and crosswalk/interfaces; central architect to reconcile proposed decisions).
3. Operating model PASS at design level (master/deployment/controls; CX Lead).
4. Routes PASS at design level (routes and controls; CX owner; all live controls unproved).
5. Package: source-file inventory, Git blob checksums and disabled-profile inspection recorded in PR; standalone Node wrapper/ZIP not executed (author; package root instructions).
6. Validation PASS for 77 POLICY_MODEL assertions (41 original plus 36 XFI) and the package check, executed locally with `node reference_checks.mjs`; repository CI not yet verified; AGENT_ACCEPTANCE and LIVE_INTEGRATION BLOCKED on installation/sandbox/owners; no real credentials required for local check.
7. Adversarial review PASS for author-led challenge and design fixes; independent review BLOCKED until central reviewer, no self-approval.
8. GitHub BLOCKED pending draft PR creation and existing CI at time of this record; see PR for final status; no release/merge (maintainer).
Deployment gate BLOCKED: compatible approved core, authorised profile, actual runtime, staff coverage, evidence and independent approval missing.

## XFI reconciliation (revision 2026-11-28)

Author-led reconciliation to common architecture candidate revision 2026-11-28; no independent review, live test or release pin change. Policy-model cases test the reference model only.

| XFI / scenario | Disposition | Where |
|---|---|---|
| XFI-01 resources and commitments | Changed: conditional reservation is not a promise; recheck at promise boundary; release only verified unused | ROUTES R7; RECORDS write lifecycle; M31-M35 |
| XFI-02 hold and incident containment | Changed: CX owns customer response only; no containment claim without evidence; stale hold source blocks handoff; lift never replays | ROUTES R4; M44-M50 |
| XFI-03 outcome not task completion | Already satisfied; CX-UP-02 resolved | CORE_RULES 12; ROUTES R7/R9; RECORDS state mapping; M19-M23, M36-M38 |
| XFI-04 roadmap and capacity | Changed: CX confirms own BAU, incident and reviewer capacity; PM coordinates, Executive decides | RECORDS PM/Executive interface; M51-M53 |
| XFI-05 reusable assurance, own authority | Changed: one frozen remedy intent; each reserved authority approves only its own decision | ROUTES R7; M39-M43 |
| XFI-06 contact arbitration | Changed: relationship, case and commercial owners; deputy, deadline, escalation; send slots and receipts; discretionary held; essential notices need qualified authority; CX-UP-01 resolved | RECORDS contact arbitration; ROUTES R6; PROFILE owners.relationship_deputy; M24-M30 |
| XFI-07 work-package ownership | Changed: installation/commissioning/handover owned by assigned work-package owner; CX owns ongoing outcome | ROUTES R5; RECORDS authoritative sources; M54-M55 |
| Scenario 30 | Applicable (CX promise, partial delivery, closure) | R5/R7/R9; M32-M33, M37 |
| Scenario 31 | Applicable (customer response, no false containment) | R4; M44-M50 |
| Scenario 32 | Central: one case/remedy intent, shared contact and exposure, rightful payment authority, fulfilment and settlement evidence | R6/R7, RECORDS; M25-M26, M36, M39-M40, M21 |
| Scenario 33 | Partly applicable (CX as capacity owner) | RECORDS PM/Executive interface; M51-M53 |

Open: CX-UP-03 and CX-UP-04 unaffected by XFI. A06-A32 agent and live scenarios remain NOT RUN.
