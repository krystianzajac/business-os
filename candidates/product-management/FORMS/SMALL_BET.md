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
| Revision of the frozen plan | [id, date; keep the original form unchanged] |
| Result | [counts per group: assigned, observed, succeeded; breaches; missing] |
| Numbers: met or not met | [the model's arithmetic only] |
| Three further answers, each yes with its source | [stopped on the date in the plan; no harm limit reached, judged against the ORIGINAL limit; plan unchanged: the verifier compares the whole original form with the final one, line by line, and names every difference; every field frozen at the start is the same, and only the result and decision fields were filled in] |
| Decision | [advance, park, repeat as a new plan, or stop; decided by the owner, date] |

## Worked example (invented: Pennywhistle Bakery)

Revision B1. Question: does next-morning delivery raise reorders? Rival: the recipe, not the delivery, is the problem. Method: 40 buyers, 20 each way, chosen by a coin toss. Permission: the buyers agreed to the trial on the order page. Pass rule: at least 5 more reorders out of 20 than the usual delivery. Stop: fewer than that, or any complaint of a delivery fault, on 15 May; the owner decides.

Result: usual 6 of 20, next-morning 13 of 20. Difference 7, at least 5: **numbers met**. That is arithmetic, not a decision. Further answers: stopped on the planned date, yes (observations closed 15 May, order list). No harm limit reached: no, the customer service log shows 1 delivery-fault complaint and the original limit was any complaint. Plan unchanged: no, the verifier's comparison names one difference, the final form says "three complaints" where the original said "any complaint". The harm check uses the original limit, so the result is **not decided** and goes back to the owner, who may stop, or start a new bet under a new revision. Had all three answers been yes with a source, the owner would decide whether to move on to R5. The arithmetic is in [policy_model.py](../policy_model.py), which checks nothing else.

## Quality checklist

- [ ] The fields marked * were written before the first person was exposed
- [ ] Every assignment and missing outcome is counted
- [ ] The verifier recomputed the comparison and compared the whole original form with the final one, line by line
- [ ] Each of the three further answers is yes and names its source, or the result is not decided
- [ ] The owner made the decision, and it follows the frozen rule or says why not
- [ ] A disclosure or harm report stopped the test and went to its owners
