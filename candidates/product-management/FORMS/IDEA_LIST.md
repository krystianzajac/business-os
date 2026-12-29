# Idea list and score

Executes R2 in [ROUTES.md](../ROUTES.md). It is a view of the one existing list of ideas, never a second list. A form grants no authority.

## Purpose

To capture every idea and request, answer each asker, and rank only what the owner marked next.

## Template

Where askers find the request form: [location]. Weekly review: [day, owner]. Scoring method: [default, or the owner's rule and its revision]. Share of time for defects and technical debt: [share, decided by the owner].

| ID and date | Asker and source | Request in their words | Problem behind it | Decision: next, later, drop, leave open, with reason | Asker told |
|---|---|---|---|---|---|
| [ID] | [who, record] | [quote] | [job and who] | [decision, date] | [date] |

| ID (marked next) | Reach per month, source | Gain per use | Confidence 0 to 1, why | Effort in days: design + user test + build + verify + support | Score | Displaces |
|---|---|---|---|---|---:|---|
| [ID] | [n, source] | [unit] | [value, evidence] | [days] | [calculated, or none] | [work] |

## Worked example (invented: Pennywhistle Bakery)

| ID | Request and decision |
|---|---|
| I-1 | A buyer: "I forget to reorder." Marked next on 4 March. Asker told 5 March. |
| I-2 | The owner's idea of a loyalty card. Marked later: no evidence of the problem yet. Owner told. |
| I-3 | A buyer: "the box was crushed." A fault, sent to customer service the same day and not listed. |

I-1: reach 120 buyers a month (order records). Gain 1 reorder in 10 per buyer. Confidence 0.5, because the cause is observed and the fix untested. Effort 1 design + 0 test + 2 build + 1 verify + 0 support = 4 days. 120 × 0.1 × 0.5 ÷ 4 = 1.5. A second item whose reach nobody has counted has no score and is listed below I-1, not counted as zero.

## Quality checklist

- [ ] Every request has an asker, a problem and a decision, or a dated review
- [ ] Each score can be recalculated, and effort includes design, test, verification and support
- [ ] An item with an Unknown input shows no score
- [ ] Faults and safety reports went to their own route, with a reference
- [ ] Every asker was told the outcome
