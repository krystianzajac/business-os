# Post-launch review and lifecycle decision

Use when the launch cohort matures, harm changes or support obligations trigger a retirement decision. For immediate incidents, contain first. The review supports continue, change, pause, withdraw or retire.

## Inputs and evidence

Read the actual release receipt, frozen metric definitions, cohort membership, independent CX and Quality records, product telemetry, Finance actuals and support or warranty obligations. Check the observation window has matured.

## When to use another route

Use the incident path immediately for current harm. Review outcomes after containment and once the relevant cohort has matured.

## How an agent runs it

**Prerequisites.** Retrieve the release receipt, cohort definition, original measurement windows, case register and cost record. Check when access actually ended against the end of each retention window.

1. Verifier rebuilds each denominator from the original eligible unit and window. Keep jobs and people in their own measures. For retention, show how many activated users had the full return window before withdrawal and how many had only part of it. Compare results with the counterfactual and explain uncertainty.
2. Lead reconciles customer outcomes against guardrails, actual costs, incomplete cohorts and independent incident sources. Escalate a current harm signal immediately.
3. Record a lifecycle decision, owner and date. For end-of-life also inventory installed versions, affected customers, migration, accessibility, warranties, lawful notice, spare parts or data disposition and evidence of actual retirement.

## Working copy

Copy this section to the private product record. For unavailable facts or decisions, enter **Unknown**, identify what was checked and record who will obtain the evidence, the next action and its due date. Hold the affected action until its gate is met.

Review [date, owner] of [release, wave, build, scope]. Hypothesis and baseline [frozen source, unit, time]. Comparison limits [selection, missing units, attribution].

| Measure | Numerator | Eligible denominator and window | Source | Result and uncertainty |
|---|---:|---|---|---|
| User outcome | [successful jobs] | [eligible jobs] | [ref] | [rate] |
| Adoption | [activated people] | [offered people] | [ref] | [rate] |
| Retention | [returning people] | [mature activated people] | [ref] | [rate and immature count] |

Reconcile [reported harms, open cases, cost and expected benefit] with independent owner records. Recommend [continue/change/pause/retire], with [evidence that would reverse it].

| Residual duty or proposed withdrawal | Accountable owner | Due | Evidence required for closure |
|---|---|---|---|
| [case, support, migration or notice] | [role] | [date] | [read-back, accepted transfer or resolution] |

| Open decision or Unknown | Owner to resolve | Next action and due date | What waits |
|---|---|---|---|
| [specific gap] | [role or named person] | [source to check and date] | [affected decision] |

## Worked example

Fictional Merefield case.

| Field | Example |
|---|---|
| Scope and hypothesis | REL-1, W1, four weeks. 100 eligible operators offered B2. Original target 65% timely resumes, baseline 18/40 eligible jobs. No randomised live comparator. |
| Primary outcome | 52 of 80 eligible interrupted jobs resumed unaided within two minutes (65%). All 80 had outcomes recorded. Case mix differs from the baseline, so causal lift remains unknown. |
| Adoption and retention | 60 of 100 offered operators activated (60%). By verified switch-off at the start of week 10, 50 of the 60 had completed their two-week return window. Of those 50, 30 used B2 again (60%). The other ten had shorter access. Their two-week retention is unobservable for W1. |
| Harms, cost and omissions | Q3 found zero reported disclosures. Any disclosure would trigger an immediate stop and referral to Quality, IT/Security and Legal/privacy. CX-3 lists three confusion cases, one still open. F2 records 90 currency units of support. Redeployable time savings remain unverified. |
| Decision and obligations | At switch-off in week 10 Product holds expansion. CX owns the remaining case through week 11. Once residual support ends, Finance reconciles its final cost for the week 12 decision. |
| Retirement alternative | If harm or support costs warrant withdrawal, Engineering restores the standard workflow and verifies remaining exposure. CX and Legal confirm notice and continuing support duties. Track open cases until verified resolution. |

**Open decision.** CX resolves or reassigns the open case by week 11. In week 12 Product considers expansion using the fixed W1 readout, the case disposition and Finance's final support cost.

## Draft quality checklist

Score one point for each item visible in the draft and cite its row. An owner-supplied fact may be **Unknown** with a named follow-up and date. A missing calculation, decision rule or follow-up fails the relevant item. Record the score out of five separately from gate status.

- [ ] The review identifies the release receipt, product version and maturity window, or records the missing evidence and holds the outcome decision.
- [ ] Primary outcome, adoption and retention can each be recalculated from counts in their own units.
- [ ] Report missing or immature observations and explain how they limit attribution. If their counts are unavailable, record Unknown with a named follow-up and date.
- [ ] Give evidence for both reported harm and actual cost, or record Unknown with a named follow-up and date for each missing source. List each outstanding obligation or cite evidence that all are closed.
- [ ] Record the dated lifecycle decision and owners for residual support, follow-up and any withdrawal. For a pending decision or unconfirmed owner, record Unknown with a named follow-up and date.

## Adoption gates

Resource and duty owners confirm continuing cover. Before retirement, obtain the applicable withdrawal, notice, migration and support decisions and verify actual disposition. Record each gate as pending, held or met with a dated source and owner. A draft score cannot authorise execution.

Example disposition: the observed outcome reached the numerical target, but the remaining support case and uncertain economics keep wider rollout on hold.
