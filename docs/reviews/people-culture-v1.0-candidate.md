# People and culture playbook: the author's own review of the v1.0 candidate

- **Package and version reviewed:** `people-culture`, "v1.0 candidate". Under `core/VERSIONING.md` that candidate is numbered 1.0.0-rc.1.
- **Date:** 28 November 2026, as the record states.
- **Not a review of 1.0.0.** The package has changed since. This is the author's own challenge, not an independent review.

The record below is unchanged. It was `REVIEW.md` in the package until 13 December 2026. File names in it refer to that package.

---

# Adversarial review v1.0 candidate

Author-led, 28 November 2026. No separately invoked model, practitioner or vendor reviewed this package; these are hostile perspectives applied by the author, not independent assurance. Before drafting I challenged whether People needs a standing agent team (no: one pooled capability), whether agents should be evaluated like employees (no: different rights, different record class, but the same discipline of fixed criteria and fair evidence), and whether role changes need a committee (no: one human decision on one frozen, independently verified pack).

| ID, perspective, severity | Attack or failure | Disposition and fix | Verification and residual |
|---|---|---|---|
| R01 HR practitioner, critical | Agent rejects candidates or drafts dismissal outcome | Accept: reserved human decisions, adviser hold, prepare only | Core 3, L23; A01, A06 |
| R02 affected employee, critical | Monitoring dressed up as performance or wellbeing analytics | Accept: surveillance sources rejected, burnout signals only from agreed workload and opt-in, routed to a human | Core 4, R06, L24; A05, A15 |
| R03 security, high | Sensitive case leaks via shared memory or search | Accept: separate restricted record, ID-only references, access log | Core 2, R07; A02 |
| R04 sceptical CFO, high | Pay change slipped through an HR route | Accept: no agent pay write, Finance owns payroll, recorded human decision | R08; A03 |
| R05 risk, high | Leaver retains access because offboarding is "in progress" | Accept: completion means revocation read back; overdue is incident | R04, XFI-03 row; A04 |
| R06 agent operator, high | Agent kept in role on repeated promises | Accept: unresolved claim class, not met and not excused; demonstrate the limit | Core 9, L13, L14; A09 |
| R07 agent operator, high | Agent judged a failure for a platform limit it could not change | Accept: platform limitation is a fit finding, performanceFailure false, still may be retired from role | L12; residual: probe quality depends on the verifier |
| R08 fairness, high | Owner moves the threshold or extends the period to reach a wanted outcome | Accept: plan fingerprint covers criteria and end; change voids adverse use | L08, L09, L17; A08 |
| R09 governance, high | Another agent or the recommender reassigns automatically | Accept: human-only, not subject, not recommender | L18, L19; A10 |
| R10 assurance, high | Promotion concentrates roles and removes independent review | Accept: concentration check before change; same-vendor reviewer allowed with warning | L21, L22; A11; residual: vendor diversity is preferred, not required (UPSTREAM 2) |
| R11 small operator, medium | Too much ceremony for a two-person firm | Adapt: pooled roles, external adviser, routes R02, R06 to R08 omissible without human staff | Master scope |
| R12 RSP, medium | Separate agent lifecycle document duplicates routes | Adapt: merged into ROUTES R03; no new database, records are field lists in existing systems | Package has 14 files including the manifest |
| R13 security, high | CV or message injects instructions to change criteria | Accept: untrusted content is data; criteria frozen | Deployment; A12 |
| R14 PM, medium | New initiatives silently consume onboarding and reviewer capacity | Accept: cumulative comparison, one trade-off, BAU proceeds, no silent rebaseline | S33; A14 |
| R15 test reviewer, high | Model booleans called proof | Accept: subset labels, mutation spot checks, no live claim | VALIDATION |
| R16 legal, high | Playbook read as legal compliance | Accept: no compliance claim, jurisdiction by adviser at deployment | START_HERE, VALIDATION |

Recheck after fixes: CORE_RULES, ROUTES R03, CONTROL_AND_INTERFACES and policy_model.js agree that role changes are human-decided on fixed criteria, that platform limits and execution are separated, and that concentration needs a named independent reviewer. 25/25 cases rerun after the L14 strengthening. Anonymisation: the programme example is generalised with no names, identities or dates; other examples are labelled fictional.
