# Small bet

Executes R3 and R4 in [ROUTES.md](../ROUTES.md). A form grants no authority.

## Purpose

To learn one thing cheaply, with the rule for what to do about the answer written before the answer is known.

## Template

Freeze every field marked * before anyone is exposed. A change after that is a new revision with its own check.

| Field | Entry |
|---|---|
| Question and rival explanation* | [question, other explanation] |
| Method* | [observation, interview, walkthrough, mock service, small comparison] |
| Who is included, who is left out, the cap* | [group, exclusions, number, time, money] |
| Permission and harm limit* | [who allowed it, what would stop it] |
| Pass rule, stop rule and stop date* | [the result that advances, the result that ends it, date, decider] |
| Revision | [id, date] |
| Result | [counts per group: assigned, observed, succeeded; breaches; missing] |
| Decision | [advance, park, repeat as a new plan, or stop; decider, date] |

## Worked example (invented: Pennywhistle Bakery)

Revision B1. Question: does next-morning delivery raise reorders? Rival: the recipe, not the delivery, is the problem. Method: 40 buyers, 20 each way, chosen by a coin toss. Permission: the buyers agreed to the trial on the order page. Pass rule: at least 5 more reorders out of 20 than the usual delivery. Stop: fewer than that, or any complaint of a delivery fault, on 15 May; the owner decides.

Result: usual 6 of 20, next-morning 13 of 20; 0 faults. Difference 7, at least 5, so advance to R5.

The same rule in code, with the counts above: see the two-arm screen in [policy_model.py](../policy_model.py).

## Quality checklist

- [ ] The fields marked * were written before the first person was exposed
- [ ] Every assignment and missing outcome is counted
- [ ] The verifier recomputed the comparison
- [ ] The decision follows the frozen rule, or says why not
- [ ] A disclosure or harm report stopped the test and went to its owners
