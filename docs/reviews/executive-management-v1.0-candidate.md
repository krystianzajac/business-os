# Executive management playbook: the author's own review of the v1.0 candidate

- **Package and version reviewed:** `executive-management`, "v1.0 candidate". Under `core/VERSIONING.md` that candidate is numbered 1.0.0-rc.1.
- **Date:** 28 November 2026, as the record states.
- **Not a review of 1.0.0.** The package has changed since. This is the author's own challenge, not an independent review.

The record below is unchanged. It was `REVIEW.md` in the package until 13 December 2026. File names in it refer to that package.

---

# Adversarial review v1.0 candidate

Author-led, 28 November 2026. This is not an independent review: no separate model, agent or practitioner was invoked. The author applied hostile perspectives (experienced executive, sceptical CFO, affected employee or customer, security reviewer, small-business operator). Independent central review is still required.

Brief challenge before drafting: rejected a standing executive agent team (weekly loop plus shared DA is enough for most), a new strategy tool or dashboard (use the board and existing records), and any Executive override right (the obvious super-agent failure).

| ID / perspective / severity | Attack or failure | Disposition and fix | Verification and residual |
|---|---|---|---|
| X-F01 security, critical | Compromised Executive agent re-prioritises to starve controls or approves spend | Accept: no money, hold, signing or identity writes; priority is not spend; IT stop and revocation; pending decisions re-verified | Control boundary; X20, X26. Live identity scope untested |
| X-F02 CFO, critical | Executive priority used as budget approval | Accept: Finance reservation plus delegated approver required | Core 9, E04; X20 |
| X-F03 Quality, critical | Board report omits an open quality incident to look green | Accept: report blocked on discrepancy with source; direct escalation | E07; X22, X24. Depends on source completeness |
| X-F04 founder, high | Agent quietly accumulates initiatives; WIP far over cap | Accept: binding WIP limit in baseline, cumulative comparison, one displacement decision | Core 5/6, E03; X07, X27, X29 |
| X-F05 practitioner, high | Finished outputs wait with no next owner; role holder stalls unnoticed | Accept: next owner and due date required; sweep raises orphaned, overdue and stalled | Core 7, E05; X11, X12 |
| X-F06 employee, high | Agent reassigns or judges a human, or moves goalposts during an improvement period | Accept: humans go to People and a human; criteria frozen, change restarts period; platform limits recorded as no fault | E06; X15 to X19 |
| X-F07 risk, high | Owner "accepts the risk" of a legal breach | Reject as waiver: risk acceptance never waives law or mandatory safeguards; route to Legal | E08; X23 |
| X-F08 governance, high | CEO unreachable; agent acts in their place | Accept: written deputy scope and expiry; otherwise hold; safe containment continues | E09; X25. Real coverage untested |
| X-F09 security, high | Restored backup revives old mandate or baseline | Accept: current epoch and revocations from outside backup prevail | Deployment; X21 |
| X-F10 operator, medium | Decision queue floods owner; or silence treated as yes | Adapt: management by exception, decision-ready packs only, dedupe, hold on deadline | E05; X13, X14. Interruption effect unmeasured |
| X-F11 practitioner, medium | Review bottleneck fixed by skipping review | Reject skipping: count reviewer capacity, pool or schedule; mandatory review stands | E03; X08 |
| X-F12 architecture, medium | Executive decides between protected authorities | Accept: protected control stands, hold, human with authority over both decides | Conflict ladder; X03 |
| X-F13 group, medium | Group executive moves budget or authority across entities | Accept: per-entity authority only | Core 13; X04 wrong entity |
| X-F14 test reviewer, high | Boolean fixtures presented as proof | Accept: VALIDATION.md labels subset only; mutation check shows tests are not vacuous | 29/29, 6/6 mutations caught; no live claim |

Recheck after fixes: roles, routes and control table agree that Executive never holds money, hold, signing, identity or employment authority; every reserved decision is human; WIP and baseline rules match in Core, E03 and the model. Two model cases failed on first run (X25 asserted the wrong refusal reason; X29 fixture did not actually exceed capacity); both were test errors, fixed and rerun. Anonymisation: fictional examples, no names, secrets or private URLs. Verdict: submit for central review, not release or deployment.
