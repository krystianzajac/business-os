# Product requirements and acceptance

Use before implementation or a material change to an accepted requirement. Product specifies outcomes and limits. Engineering chooses the design and owns verification of the implementation.

## Inputs and evidence

Read the opportunity decision, experience research, experiment conditions, approved strategy, constraints, feasibility record and any current Quality or privacy decision. Keep the original revision available to the verifier.

## When to use another route

Use opportunity assessment while the target outcome is still undecided.

## How an agent runs it

**Prerequisites.** Identify the accepted problem, evidence revision and user, and retrieve the last frozen acceptance cases if this is a change.

1. Translate the desired outcome into observable positive and negative cases. Include accessibility, errors, privacy, operational limits and safe fallback where relevant.
2. Ask Engineering and relevant domain owners to identify feasibility gaps and legitimate implementation choices. Freeze case IDs and non-goals before build work.
3. For each frozen case, the verifier records the tested build, observed result and evidence reference. Mark untested cases as pending. Record unmet requirements and residual conditions. New acceptance criteria get a new revision and impact review.

## Working copy

Copy this section to the private product record. For unavailable facts or decisions, enter **Unknown**, identify what was checked and record who will obtain the evidence, the next action and its due date. Hold the affected action until its gate is met.

Requirement [ID and revision] for [actor and starting conditions]. Achieve [observable outcome]. Exclude [scope]. Applicable feasibility, privacy and cost bounds [refs or owned gaps]. Design [brief reference or reason for none]. Devices only: expected field life [duration and use assumed], target markets [list].

| Case | Given state | Action | Observable result | Verification method, build and evidence state |
|---|---|---|---|---|
| Positive | [eligible user and job] | [operation] | [required result] | [test and revision] |
| Boundary or withdrawal | [ineligible state] | [operation] | [safe response] | [test and revision] |
| Accessibility | [access mode] | [task] | [observable completion] | [test and revision] |

Freeze [revision/date]. For a change, retain [original case and result], link [request], describe [effect on users, costs and acceptance] and record [decision owner, revision and date].

| Open decision or Unknown | Owner to resolve | Next action and due date | What waits |
|---|---|---|---|
| [specific gap] | [role or named person] | [source to check and date] | [affected decision] |

## Worked example

Fictional Merefield case.

| Field | Example |
|---|---|
| Scope and revision | PRD-1 revision 1, eligible online service operators returning to an interrupted job. Recover the last completed step. Exclude offline use, other jobs and reminders. |
| Positive acceptance | A1: given eligible job J1 stopped after step 3, reopen J1. The next outstanding step is 4 and prior completed work remains intact. |
| Negative and accessible cases | A2: reopen different job J2: no J1 details. A3: after withdrawal no saved state is offered. A4: given J1 reopened after step 3, use keyboard navigation to reach step 4 with a visible focus indicator. EV-4 covers the keyboard walkthrough and the isolation and withdrawal cases on B1. |
| Constraints and economics | Use permitted test fixtures. On any cross-job disclosure, stop the affected route and refer it to Quality, IT/Security and Legal/privacy. Finance to verify the support-cost allowance before wider adoption. |
| Evidence and ownership | Product freezes PRD-1. Engineering supplies EV-4 for sandbox build B1 covering A1 to A4. An independently verified release-build and cohort record is still required for launch. |
| Change record | Offline recovery request CR-2 changes persistence and population. Keep A1 to A4 intact. Open a separate assessment with Product and privacy owner. |

**Open decision.** Product and the privacy owner assess CR-2 before the week 6 review. Engineering verifies release build B2 before any exposure.

## Draft quality checklist

Score one point for each item visible in the draft and cite its row. An owner-supplied fact may be **Unknown** with a named follow-up and date. A missing calculation, decision rule or follow-up fails the relevant item. Record the score out of five separately from gate status.

- [ ] Identify the user, outcome, draft revision and at least one proposed exclusion. For scope awaiting an owner's decision, record Unknown with a named follow-up and date.
- [ ] Each acceptance case has a starting condition, action and observable expected result.
- [ ] Give boundary and accessibility cases a verification method. If feasibility is Unknown, give a named follow-up and date for checking it.
- [ ] Every claimed capability links to an exact build and verification scope.
- [ ] A later change is traceable to its own decision and leaves the original acceptance visible.

## Adoption gates

Product freezes the brief and Engineering acknowledges feasibility and the verification plan before implementation. Release needs evidence for its own build and scope. Record each gate as pending, held or met with a dated source and owner. A draft score cannot authorise execution.

Example disposition: accept the sandbox evidence for B1. Engineering still owes release-build evidence before readiness can cover real operators.
