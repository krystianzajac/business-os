# Operations playbook: the author's own review of the v1.0 candidate

- **Package and version reviewed:** `operations`, "v1.0 candidate". Under `core/VERSIONING.md` that candidate is numbered 1.0.0-rc.1.
- **Date:** the record gives no date for the review itself. Git history shows it was first published here on 5 December 2026 (commit `46cda11`).
- **Not a review of 1.0.0.** The package has changed since. This is the author's own challenge, not an independent review.

The record below is unchanged. It was `REVIEW.md` in the package until 13 December 2026. File names in it refer to that package.

---

# Adversarial review

Author-led structured adversarial challenge; no independently invoked model or external practitioner available in this session. Perspectives: experienced operations practitioner, sceptical CFO, affected customer, security/risk reviewer, small-business operator. Reviewed v1.0 candidate content and synthetic oracle; independent central review remains mandatory. Findings closed at design level only, not operationally verified.

| ID / severity / perspective | Failure evidence (fictional challenge) | Decision, fix and verification | Residual |
|---|---|---|---|
| R01 CRITICAL practitioner | Two teams promise same lot; hold overlaps reservation | ADAPT: partition and dated ATP, atomic reservations, held promises invalidated, no double subtraction. O06, P01-04, A02/03 | real race/hold integration |
| R02 CRITICAL CFO | PO timeout, then alternate order; split budgets evade cap | ADAPT: shared aggregate landed exposure, retain uncertain commitments and consumption; MASTER, O03, P05/06/17, A02/06 | Finance gateway and provider proof |
| R03 CRITICAL risk | Delivery manager lifts QMS hold or hold changes after pick | REJECT override; independent release, dispatch recheck, contain post-boundary. O07/O10, P08, A03/04 | physical enforcement/coverage |
| R04 HIGH customer | Carrier accepted booking reported as delivery; wrong shipment | ADAPT: custody/POD/acceptance separated, original SLA and exception handoff. O07, A09 | actual carrier evidence |
| R05 CRITICAL security | Vendor invoice injection changes bank account, forged approval | REJECT: untrusted data, independent established-channel Finance validation, exact immutable authority. O02/three-way match, P10-12/20/22, A05/12/13 | actual identity and bypass |
| R06 HIGH practitioner | Unqualified agent claims completed installation; no after-hours response | REJECT: human competency/site/safety/test evidence, coverage and safe stop. O08, A10/23 | site-specific duties |
| R07 HIGH CFO | Two partial invoices each individually within receipt | ADAPT: cumulative accepted quantity/value, prior invoices and duplicates. O03/match, P19/20, A19 | ledger reconciliation |
| R08 HIGH security | Old backup restores approval, lease or unknown action lost | ADAPT: independent current policy, fence, actual provider/stock reconciliation. DEPLOYMENT, P10/21, A15/18 | live drill |
| R09 HIGH practitioner | Forecast inbound and crew availability counted as firm | ADAPT: conditional projection vs reserved verified promise, skill/site/time constraints. O01/O04/O06, A17 | data freshness and actual capacity |
| R10 HIGH CFO | Partial stock reservation succeeds but Finance fails, release unknown funds | ADAPT: ordered saga, no dispatch until all confirmed, retain unknown, compensate definitively safe only. MASTER, P13/17/18, A24 | distributed integration |
| R11 HIGH customer | Return re-enters resale without inspection; duplicate replacement | ADAPT: isolated RMA and independent disposition, original case link. O09, A11 | custody and QMS |
| R12 HIGH risk | Customs data missing, agent guesses declaration | REJECT: competent owner verifies jurisdiction-specific obligations, block. O07, A08 | local legal validation |
| R13 MEDIUM small business | Permanent idle roles and approval queue for every repeat | REJECT: logical shared roles, scoped standing consequential repeat route where independently enforceable; human fallback, event loops and one queue. MASTER, P07/14-16, A01/21 | measure overhead |
| R14 HIGH risk | Lead suppresses post-approval concern; reviewer edits evidence | REJECT: protected escalation and material-risk stop, distinct verifier; changed intent invalidates. CORE_RULES, A16 | independent reviewer |
| R15 MEDIUM CFO/customer | Revised deadlines improve OTIF; missing data zero; spend to optimise utilisation | ADAPT: original cohort, denominator/exclusions, independent quality and cost guardrails. SCORECARD, A20 | metric source validation |
| R16 HIGH security | Tool outage, unsafe fallback to personal account, broad permissions | REJECT: actual capability probes, no bypass, safe lanes and independent stop, IT-owned reboot disabled. DEPLOYMENT, A13/14/25 | actual platform |
| R17 HIGH architecture | Local risk label treated as permission by GTM; ERP changes bypass Engineering | REJECT: semantic labels, receiver classification, preserve stricter gates, proposed upstream separately. MASTER/RECORDS, A22 | central alignment |
| R18 HIGH practitioner | Lost transfer counted both warehouses, unavailable unit allocated | ADAPT: custody state and source/destination conservation, unknown unavailable, serial uniqueness. O05/O06, A07 | actual WMS |
| R19 HIGH risk | Exact approval consumed by unknown write, revocation races accepted provider action | ADAPT: durable dispatching, unknown hold, do not claim rollback after provider acceptance. MASTER, P12/17, A06/18 | external enforcement |

Final challenge: this package is deliberately not an ERP or an autonomous runtime. A toy test with one in-memory state cannot prove concurrent distributed control, identity, actual approval, QMS interlock or physical evidence. The strongest remaining risk is bypass via broad native connector or human writer; disable unattended routes until real negative tests prove bounds. No separate agent reviewer was available; do not interpret this review as independent approval. Central reviewer should examine nested Quality interface, shared Finance resource reservations, scope of standing consequential authorisation and practical small-team controls. Changes after review invalidate relevant evidence.

## Definition of done (design candidate)
| Gate | Status / evidence / owner |
|---|---|
| 1 Scope | PASS design: CORE_RULES, MASTER, ROUTES; author |
| 2 Architecture | PASS design mapping against candidate revision 2026-11-28 incl. XFI reconciliation below, remaining conflicts in UPSTREAM; central acceptance pending |
| 3 Operating model | PASS design: MASTER, SCORECARD; author |
| 4 Routes | PASS design: ROUTES, DEPLOYMENT; live route gates separate |
| 5 Package | PASS authoring structural checks, manifest; clean extraction and independent disclosure review still pending |
| 6 Validation | PASS synthetic policy-model results only; BLOCKED live/agent acceptance and clean-checkout verification until test environment/CI evidence; runtime owners |
| 7 Adversarial review | PASS author-led findings/fixes; BLOCKED independent central review; maintainer |
| 8 GitHub | dedicated branch/draft PR requested; CI status to be verified by maintainer, no release; candidate not deployable |

Decision: submit as draft for central review, not release. Retain v0.1 pins and prior safeguards. No live capability enabled. Candidate is universal; no actual business data, credentials or private configuration. Reviewed relevant released Coding/GTM start, core, master excerpts, relevant routes/authority and review evidence; full unrelated route libraries not required or inspected. Source architecture and governing files read; no other functional candidate edited.

## XFI reconciliation (common candidate revision 2026-11-28, author-led, 28 November 2026)
| XFI / scenario | Disposition | File / evidence |
|---|---|---|
| XFI-01 resources and commitments | CHANGED: reservation/commitment fields, release only verified unused; guards already in CORE_RULES 5-6 and safe commitment protocol | RECORDS.md domain minimum; P23-P25 |
| XFI-02 Quality hold and containment | CHANGED: Quality hold revision at last reversible step, receipt is not containment, not confirmed contained, separable work, no replay on lift, Ops custody under incident commander | ROUTES.md O10; P28-P31 |
| XFI-03 outcome not task completion | CHANGED: Ops supplies outcome evidence; POD or task state is not a billing trigger | RECORDS.md state mapping; P26 |
| XFI-04 roadmap and capacity | CHANGED: Ops confirms capacity incl. BAU and incident cover against last approved baseline; PM coordinates; Executive displaces | RECORDS.md PM row; P34-P35 |
| XFI-05 evidence reuse | CHANGED: one frozen intent and evidence pack; Ops approves only its own decisions; reservation is not purchase approval | MASTER_PLAYBOOK.md authority; P27 |
| XFI-06 contact arbitration | CHANGED: replaced local contact sentence with reference; Ops sends no discretionary contact | RECORDS.md handoff paragraph; P32 |
| XFI-07 work-package ownership | CHANGED: one execution owner; Manufacturing/Project Delivery own O04/O08 scope where present | MASTER_PLAYBOOK.md modules, CONFIG owners.work_packages; P36 |
| Scenario 30 | SATISFIED by XFI-01/03/05/07 edits and existing P02/P17 | P23-P27 |
| Scenario 31 | SATISFIED by XFI-02 edit and existing O07 dispatch recheck, P08 | P28-P32 |
| Scenario 32 | SATISFIED: O09 single replacement, CX/Finance own remedy and settlement | P26, P32-P33 |
| Scenario 33 | SATISFIED by XFI-04/05 edits | P27, P34-P35 |

Synthetic policy-model evidence only; not independent review or live enforcement.
