# Finance and fundraising playbook: the author's own review of the v1.0 candidate

- **Package and version reviewed:** `finance`, "v1.0 candidate". Under `core/VERSIONING.md` that candidate is numbered 1.0.0-rc.1.
- **Date:** 27 November 2026, as the record states.
- **Not a review of 1.0.0.** The package has changed since. This is the author's own challenge, not an independent review.

The record below is unchanged. It was `REVIEW.md` in the package until 13 December 2026. File names in it refer to that package.

---

# Adversarial review v1.0 candidate

Author-led, 27 November 2026. No separately invoked independent model or practitioner; these are deliberately hostile perspectives applied by the author, not third-party assurance. Review target: v1.0 candidate design on isolated branch; exact final revision and status in draft PR. Findings tracked to design fixes and test evidence; real agent/live verification remains open. Before authoring, challenged premise that all finance work should be autonomous, that a bank or ledger should be replaced, and that fundraising deserves permanent staff. Adopted pooled roles, optional fundraising, read/draft immediate, independently controlled posting, human release, no parallel ledger.

| ID / perspective / severity | Attack or failure | Disposition and fix | Verification and residual |
|---|---|---|---|
| F01 CFO critical | Two approved purchases overspend, human card outside ledger, future subscription ignored | Accept: all-writer atomic/verified serial reservation, hierarchical caps, renewal/FX/fees and worst-case bound | Control, R08, P02/P08; live A03/A04/A27 required |
| F02 practitioner critical | Timeout or partial bank payment followed by resend | Accept: human-only release, unknown retains approval and exposure, final independent reconciliation | R04, P17-P19; partial settlement not modelled, A05 |
| F03 security critical | Invoice injection changes beneficiary; lead owns bank key, agent indirectly triggers payment | Accept: trusted-channel independent master verification; no agent bank master or payment trigger; separate native maker/checker | Core 8/10, R04, P13; A02/A06/A07 |
| F04 sceptical CFO high | Indicative funding treated as cleared cash, restricted funds pooled, forecast hides insolvency | Accept: actual available cash, separate scenarios, early escalation to qualified owner | R05/R10/R12, scorecard; A16/A17/A18 |
| F05 customer high | Collections chases complainant, refund reroutes to fraudster | Accept: relationship owner/dispute checks; original route refund, independent release | R02/R04, A12/A14 |
| F06 practitioner high | Close marked done despite suspense; deletion or closed-period rewrite | Accept: reconciled control totals, explicit open exceptions, qualified judgement, native lock, linked reversal | R01/R07, A11/A21 |
| F07 security high | Stale approval, replay, wrong entity, restore or kill race | Accept: exact immutable use, epoch/fence, separate action state and provider residual race, no stale backup authority | Control/Deployment, P03-P06/P14-P17/P20; A08-A10 |
| F08 affected person high | Payroll/employee data leaked, ghost employee, missed tax | Accept: People verified inputs, least access, qualified judgement, human file/release and settlement | R06, A15/A28 |
| F09 investor high | NDA treated as unrestricted access, fabricated interest or terms | Accept: scoped named access, expiry/revoke/actual readback, evidenced stages, human signatory | R10, A18-A20 |
| F10 small operator medium | Huge permanent team, all routine transactions require CEO approval | Adapt: pooled logical roles and deterministic routine posting gates; independent human role only where required; no redundant ERP | Master, A25; measure accepted output and interruption |
| F11 risk high | Lead suppresses concern; review approves changed document; executive bypass | Accept: protected direct escalation, material-risk stop, frozen review and exact authority, no emergency override | Core/Control, P07/P15; A23 |
| F12 CFO high | Budget ledger double counts invoices/reservations or releases on posting | Accept: incremental exposure and atomic conversion, separate cash, final verified unused release | Control, P19 subset; A27 |
| F13 practitioner high | Unqualified tax/investment/solvency judgement, signing authority assumed | Accept: qualified jurisdiction-specific decisions and human release; no general legal claims | R05/R06/R10-R12, A07/A17/A20 |
| F14 CFO medium | Fundraising crowds out payroll or metrics reward vanity/close speed | Accept: ring-fenced BAU, balanced measures and source definitions | Master, A21/A22 |
| F15 security high | Runtime absent, failover leaks data, agent resumes stale state | Accept: capability probes, independent scheduler/stop, fail closed, approved model routing, recovery current live state | Deployment, P05/P16 subset; A10/A22/A26 |
| F16 architecture high | Coding elevated bridge or GTM tier imported as financial permission | Reject: semantic crosswalk, preserve stricter local controls, no lead-held keys bridge | Master/Control, A24 |
| F17 test reviewer high | Model boolean flags or serial examples called proof of live gateway | Accept: explicit subset, no live or independent claims; actual acceptance and integration blocked | VALIDATION, 24/24 author-run synthetic tests; full control requirements untested |

Recheck after fixes: route/role/authority descriptions agree that agents cannot release money, edit beneficiary master, file or sign; material changes and stale authority require revalidation; small-team workaround cannot waive segregation; exposure examples consistent; optional funding disabled. P01-P24 executed after drafting controls; no failed case observed. All critical/high design findings addressed in documented rules; residual live enforcement and independent review are unresolved proof obligations, not closed operational risks. Anonymisation: fictional numeric examples, no real records, secrets or business identities; frozen public-style commit identifiers are development provenance, no private operational URLs. No external legal or security certification. Review verdict: submit draft for central review, not release or deployment.
