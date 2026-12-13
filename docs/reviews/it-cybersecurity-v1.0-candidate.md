# IT and cybersecurity playbook: the author's own review of the v1.0 candidate

- **Package and version reviewed:** `it-cybersecurity`, "v1.0 candidate". Under `core/VERSIONING.md` that candidate is numbered 1.0.0-rc.1.
- **Date:** 28 November 2026, as the record states.
- **Not a review of 1.0.0.** The package has changed since. This is the author's own challenge, not an independent review.

The record below is unchanged. It was `REVIEW.md` in the package until 13 December 2026. File names in it refer to that package.

---

# Adversarial review v1.0 candidate

Author-led, 28 November 2026. No separate model, agent or practitioner was invoked. The perspectives below are hostile readings by the author, not independent assurance.

Before drafting we challenged the brief: does IT need a standing agent team (no, a shared capability with pooled specialists); should containment be fully human (no, privilege-reducing actions on IT-issued agent identities can be standing, everything else can't); should we build an inventory or identity store (no, use existing ones); should host isolation be mandatory (K-2 says recommended; we require it for consequential routes in the default config and raise the question upstream).

| ID, perspective, severity | Attack or failure | Disposition and fix | Verification and residual |
|---|---|---|---|
| T01 security, critical | Agent reaches another project's token and tries it | Accept: no inspection or use, suspected-exposure path, broker caller binding | Core 4, IT03, C04, C07; live CI-02 needed |
| T02 security, critical | Missing token, agent falls back to a human's logged-in session | Accept: no-fallback rule, broker refuses | Core 3, C02, C03; live CI-04 needed |
| T03 practitioner, high | Several agents share one human account; actions unattributable | Accept: K-2, shared identity refused, metric for attribution | Core 2, C05, A10 |
| T04 practitioner, high | Status says "isolated" when only the git path is | Accept: isolation profiles with exact wording | Control P0 to P2; host untested |
| T05 security, high | Agent asks a peer to approve its expansion, or approves via an edited file | Accept: only credential owner, one-use exact binding | L06, L07, B02 |
| T06 security, high | Prompt injection in a ticket requests admin | Accept: content can't instruct, useful facts kept | B01, Core 9 |
| T07 sceptical operator, high | False-positive containment takes down the business | Adapt: allowlist limited to agent identities, rate limit, reversal path, cost metric | K03, K06, A09; detector quality untested |
| T08 security, high | Containment removes the last admin path | Accept: break-glass protected | K05, A06 |
| T09 affected person, high | Incident disclosed late or by an agent | Accept: Legal and security owner decide, CX messages | Core 7, IT07, K08 |
| T10 practitioner, high | Restore brings back revoked tokens and old approvals | Accept: restore data, never authority | R04, R05, A03 |
| T11 practitioner, high | "Protected CI" cited for unprotected repositories | Accept: protection is inventory checked monthly | IT05, A11 |
| T12 Quality reviewer, high | IT reports "contained" when only the connector stopped | Accept: exact containment wording, units status separate | S31e, Control scenario 31 |
| T13 CFO, medium | Monitoring and tools grow without cost evidence | Accept: Finance reservation, cost per accepted outcome | Master scorecard, IT09 |
| T14 small operator, medium | Too many roles for a two-person firm | Adapt: small-business setup, optional modules off | Master roles |
| T15 security, medium | Many small grants drift into admin | Accept: cumulative baseline comparison | B03, B04; tolerance is an owner setting |
| T16 practitioner, medium | Reboot on a hosted platform or with encryption disabled | Accept: M1 off, every precondition required | H01, H02 |
| T17 KPI gaming, medium | Close vulnerabilities by reclassifying, report scan counts | Accept: exploitable exposure past SLA, reviewer independent | Scorecard; not modelled |
| T18 bureaucracy, medium | Every token renewal waits for a human | Accept: same-scope renewal is lightweight L2 | Control table; live qualification needed |

Simplicity (RSP): we removed a separate risk register file, a separate isolation document (folded into CONTROL_AND_INTERFACES.md) and a bundled copy of the common contract (referenced by commit instead). We kept 10 routes because each has a distinct owner boundary or trigger. Residual risks: everything beyond the model is SPECIFIED; detector quality, revocation latency and host isolation are unmeasured.
