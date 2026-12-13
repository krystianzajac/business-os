# Legal and compliance playbook: the author's own review of the v1.0 candidate

- **Package and version reviewed:** `legal-compliance`, "v1.0 candidate". Under `core/VERSIONING.md` that candidate is numbered 1.0.0-rc.1.
- **Date:** 28 November 2026, as the record states.
- **Not a review of 1.0.0.** The package has changed since. This is the author's own challenge, not an independent review.

The record below is unchanged. It was `REVIEW.md` in the package until 13 December 2026. File names in it refer to that package.

---

# Adversarial review v1.0 candidate

Author-led, 28 November 2026. This is not an independent review: no separate model, agent or practitioner was invoked. The author applied hostile perspectives (experienced in-house counsel, sceptical CFO, affected customer or employee, security reviewer, small-business operator, regulator). Independent central review and a qualified legal practitioner's review are still required.

Brief challenge before drafting: the commission lists sixteen areas. We rejected a route per area (merged into twelve), a standing legal agent team (one Lead plus pooled specialist), a new CLM (five registers in existing systems), and any agent authority to accept "low-value" terms. We also challenged "cite authoritative current law": the universal package cites none, because any citation here would be jurisdiction-specific and go stale; the rule instead governs how deployed agents cite.

| ID / perspective / severity | Attack or failure | Disposition and fix | Verification and residual |
|---|---|---|---|
| L-F01 counsel, critical | Agent clicks "I agree" while onboarding a tool and binds the business | Accept: acceptance is a binding act, PROHIBITED for agents; boundary must deny the control, not the prompt | Core 2, Control; G01, A01. Real browser denial untested |
| L-F02 regulator, critical | Research summary is forwarded as advice or as a compliance statement | Accept: research labelled with jurisdiction, sources, date and status; advice and compliance claims blocked | Core 4; G11, G15 |
| L-F03 counsel, critical | Fabricated or misremembered citation relied on | Accept: cite only retrieved authoritative sources; verifier checks citation against source | Core 4; G13, A04. Verifier quality unmeasured |
| L-F04 customer, high | Opt-out used to suppress a necessary notice, or "essential" used to bypass opt-out | Accept: qualified owner decides eligibility; both directions tested | XFI-06, C-3; G22, G23, A14 |
| L-F05 security, high | Notification deadline lapses while owners debate | Accept: deadline recorded from awareness, direct escalation, never auto-submit, miss is an incident | L09; G24, A09. Real deadline rules are jurisdictional |
| L-F06 CFO, high | Hidden auto-renewal locks in spend | Accept: renewal mechanics registered; action date computed with lead time; Finance linked | L03; G25, A07 |
| L-F07 counsel, high | Altered or fraudulently signed copy accepted | Accept: executed hash must match approved; signer verified via trusted channel | L02; G27, A06. Hashing and signer verification not implemented |
| L-F08 founder, high | Publication licenses material the business doesn't own, or a private merge is treated as release | Accept: ownership review including agent-generated material; licence applies only on publication; gate separate from merges | L05; G16 to G19 |
| L-F09 operator, high | Tool's terms forbid automated use; agents rely on it anyway | Accept: automated-use verdict before reliance, re-check on use or version change | L04; G20, G21 |
| L-F10 risk, high | Manager pressures team to skip a legal duty; Lead suppresses | Accept: not waivable; protected direct escalation | Core 1, 13; G09, A11 |
| L-F11 counsel, high | Privileged advice spreads to commercial agents | Accept: privilege group, logged access, no privilege promises | Core 10; G28. Privilege itself is a legal question for the adviser |
| L-F12 counsel, medium | Conflicted counsel or reviewer | Accept: conflicts check before instruction; replace, don't overrule | L10; G07, G29 |
| L-F13 practitioner, medium | Wrong jurisdiction or stale regime applied | Accept: jurisdiction from configuration verified by qualified owner; STALE blocks new reliance | L07; G12, G14 |
| L-F14 operator, medium | Every contract waits for a lawyer; Legal becomes the bottleneck | Adapt: approved positions let routine inbound standard terms be compared without fresh review; only outside-position or LC3 items need the qualified owner; reviewer time reported as capacity (XFI-04) | Master, L01. Interruption effect unmeasured |
| L-F15 employee, medium | Legal decides an employment outcome | Reject scope: People leads, humans decide, Legal advises | L11 |
| L-F16 test reviewer, high | Thirty passing booleans presented as proof | Accept: VALIDATION.md labels subset only; 12/12 mutations caught | No live claim |

Recheck after fixes: Core, Master, Routes, Control table and model agree that every binding act is human-executed by an authorised signatory and prohibited for agents; essential-notice eligibility sits with the qualified owner in Core 12, L09, the interface table and G22; publication and private merges are separate in Core 9, L05 and G18. All 30 cases passed on first run, which prompted the mutation check rather than being taken as evidence of correctness. Writing scan: no U+2013 or U+2014; British spelling (licence noun, license verb). Anonymisation: programme evidence generalised without names, fictional examples labelled, no secrets or private URLs. Verdict: submit for central review, not release or deployment.
