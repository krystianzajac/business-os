# Product backlog and scoring

Use for every feature or product request, and at monthly prioritisation. It is a view of the one existing backlog, not a second list.

## Inputs and evidence

Requests from Sales, CX, Marketing, engineers and customers, with the source record. Reach from telemetry, cases or CRM with its date. Effort from Engineering, Design, Quality and CX. Weights and reserves from the Product owner.

## When to use another route

Send a fault, safety or data report to CX or the incident route at once. Use the opportunity assessment once an item is marked do and needs evidence.

## How an agent runs it

**Prerequisites.** Find the existing backlog, the published request form and the owner's scoring decision. If the method is undecided, use the default below and label the ranking provisional.

1. Record each request in the asker's words with the problem behind it. Merge duplicates, keeping every asker. Never score an idea to make it start: the owner marks do, later, merge or drop.
2. Score only items marked do. Default: reach per month × gain per use × confidence ÷ effort in days. Effort is the sum of design, user test, build, verification and support days. Any Unknown input means no score.
3. Rank, then show what the owner's reserve for defects and technical debt leaves, what each item displaces and where judgement overrides the score. Tell every asker the outcome.

## Working copy

Copy this section to the private record. For unavailable facts or decisions, enter **Unknown**, identify what was checked and record who will obtain the evidence, the next action and its due date. Hold the affected action until its gate is met.

Request form location [where askers find it]. Review [cadence, owner]. Scoring method [default or owner's rule, revision]. Confidence scale [what earns each level]. Reserve for defects and technical debt [share, decided by].

| ID and date | Asker and source | Request in their words | Problem behind it | Decision: do, later, merge, drop, with reason | Asker told |
|---|---|---|---|---|---|
| [ID] | [function, record] | [quote] | [job and who] | [decision, owner, date] | [date] |

| ID, marked do | Reach per month and source | Gain per use | Confidence and why | Effort: design + test + build + verify + support | Score | Displaces |
|---|---|---|---|---|---:|---|
| [ID] | [n, source] | [unit] | [0 to 1, evidence] | [days] | [calculated or none] | [work] |

| Override of the score | Reason | Decided by |
|---|---|---|
| [item moved] | [duty, dependency, strategy] | [owner, date] |

| Open decision or Unknown | Owner to resolve | Next action and due date | What waits |
|---|---|---|---|
| [specific gap] | [role or named person] | [source to check and date] | [affected decision] |

## Worked example

Fictional Merefield case.

| Field | Example |
|---|---|
| Intake | FR-11 from CX, "we have to start again after a call", merged with two matching Sales requests; all three askers kept. FR-12 from Sales, offline recovery. FR-14 from an engineer, dashboard polish. FR-15 from a customer, "the list shows another site's jobs": a possible disclosure, sent to the incident route the same hour and not scored. |
| Decisions | Product owner marked FR-11, FR-12 and FR-14 do for scoring in week 1. |
| FR-11 score | Reach 200 interrupted jobs a month (OBS-1). Gain 2 minutes. Confidence 0.5: the cause is observed, the fix untested. Effort 1 design + 1 user test + 3 build + 2 verification + 1 support = 8 days. 200 × 2 × 0.5 ÷ 8 = 25. |
| FR-14 score | Reach 60 views. Gain 1 minute. Confidence 0.4. Effort 1 + 0 + 2 + 1 + 0 = 4 days. 60 × 1 × 0.4 ÷ 4 = 6. |
| FR-12 | Reach Unknown: offline jobs were never observed. No score, listed below scored items, not counted as zero. |
| Order | FR-11, then FR-14, each inside what the 20% reserve leaves. No override. Askers told in week 1. |

**Open decision.** CX and the data steward find a permitted way to count offline jobs by week 6. FR-12 stays unscored until then.

## Draft quality checklist

Score one point for each item visible in the draft and cite its row. An owner-supplied fact may be **Unknown** with a named follow-up and date. A missing calculation, decision rule or follow-up fails the relevant item. Record the score out of five separately from gate status.

- [ ] Every request has an asker, source, problem and decision, or is waiting for a dated review.
- [ ] Each score can be recalculated, and effort includes design, test, verification and support.
- [ ] An item with an Unknown input shows no score and a named follow-up.
- [ ] Faults, safety and data reports went to their own route, with the reference.
- [ ] Reserved capacity, displaced work and any override are visible, with the reason.

## Adoption gates

The Product owner confirms the method, the weights and the order before capacity is committed. Record each gate as pending, held or met with a dated source and owner. A draft score cannot authorise execution.

Example disposition: FR-11 goes to discovery. A score orders questions; it does not authorise a build.
