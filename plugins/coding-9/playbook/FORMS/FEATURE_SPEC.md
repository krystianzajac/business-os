# Feature specification - [feature / stable board ID]

**Use only when needed:** material new behaviour, ambiguous requirements, multiple interacting components, or repeatedly missed acceptance. For a narrow fix, use the existing task card instead. This is a derived feature record, NOT a new mandate or task tracker.

**Source of intent:** [ratified product brief / authenticated owner decision / existing contract and version]
**Status:** DRAFT / READY_FOR_BUILD / CHANGED_WITH_AUTHORITY
**Requirements frozen before DA plan challenge at:** [version/commit and immutable board revision]
**Changed after freeze?** [scope/authority/DA recheck reference; no silent rewrite after failure]
**Risk tier:** [T1/T2/T3 as separately classified; specification depth is NOT the risk tier]

## Outcome and boundary (WHAT / WHY, not implementation)

- User or operator and real problem: [...]
- Observable benefit and success measure: [...]
- Explicit non-goals and behaviours that must remain unchanged: [...]
- Existing product contracts, compatibility and constraints: [...]

## Behavioural requirements and acceptance

Use stable IDs only where they help track several requirements. Each material requirement must have a falsifiable outcome, including negative, failure or boundary behaviour where relevant. Mark `N/A` when a case genuinely does not apply. Keep the table short.

| ID | Observable behaviour / invariant | Positive and negative examples | Acceptance evidence expected |
|---|---|---|---|
| R-01 | [...] | works when [...] / refuses or recovers when [...] | `[SPEC <feature-ID> AS-1]` test or independent scenario link |
| R-02 | [...] | [...] | [...] |

## Design of what people see

**Design:** [link and version / none: nothing visible]
**Shows:** [journey; phone and computer; empty, loading, failed, not allowed, long text; wording; keyboard and screen reader]
**Agreed by:** [the owner or the person the owner named for design; date; where the yes can be read / NOT AGREED: the visible part is not built]

## Clarification and assumptions

| Question / ambiguity | Evidence or permitted assumption | Decision owner | Resolution and source |
|---|---|---|---|
| [...] | [...] | Lead within standing mandate / owner only if material product direction | [...] |

Record unknowns explicitly. An unproven assumption is not a fact. Resolve material ambiguity before implementing the affected branch, without halting unrelated tasks.

## Implementation plan and dependency links

**Keep technical HOW separate from the requirements above.** Link an existing ADR/design note if present; otherwise summarise the minimum architecture decision here. Link work items in the project's *existing* authoritative tracker; do not clone them into a second tasks.md.

| Requirement ID | Existing task / dependency | Evidence location / CI check | State |
|---|---|---|---|
| R-01 | [...] | [...] | OPEN / VERIFIED / GAP |

## Pre-code consistency check (DA for T1 or material architecture)

**Sequencing:** first freeze the accepted requirements under their legitimate authority. Then the DA reads the frozen spec and challenges the plan; revisions must be explicitly versioned and re-challenged as appropriate. The DA cannot bless a moving target simply because the implementer already built it.

- [ ] Requirements agree with the authorised product brief and unchanged behaviour.
- [ ] Every requirement has at least one responsible task and intended evidence; no orphan tasks or invented features.
- [ ] Everything a person will see has a design that the owner, or the person the owner named for design, has agreed at this version.
- [ ] Plan and dependencies can implement the intent, including error, permission, data, rollback and boundary behaviour as applicable.
- [ ] Contradictions, circular dependencies and risky assumptions are resolved or routed to the right decision-maker.

This is **requirements quality**, not proof that implementation works. `READY_FOR_BUILD` is not `VERIFIED`, permission to merge, or authority to deploy.

## Convergence and revision record

After a frozen implementation: compare delivered behaviour and independent evidence against each requirement. Record only real gaps; create bounded repair tasks on the existing board. Do not edit a failing requirement to match deficient code. A legitimate in-mandate clarification is versioned; a material product change requires authenticated owner authority. Re-run affected acceptance and independent checks whenever a changed requirement invalidates earlier evidence.

**Gap / disposition:** [requirement ID, observed mismatch, independently verified evidence, smallest repair, next check, retry/budget]
**Scenario trace:** [requirement -> `[SPEC <feature-ID> AS-n]` test case -> actual result at frozen SHA/tree]
**Final evidence:** [exact SHA/tree, test/CI links, reviewer finding, real deployed revision or NOT RELEASED]
**Status:** [GAPS_OPEN / REQUIREMENTS_COVERED / LIMIT_REACHED / BLOCKED]; this is NOT the release gate.
