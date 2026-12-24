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
| Revision and fingerprint of the frozen plan | [id, date, fingerprint of the fields above] |
| Result | [counts per group: assigned, observed, succeeded; breaches; missing] |
| Numbers: met or not met | [the model's arithmetic only] |
| Three further answers, each yes with its source | [stopped on the date in the plan; no harm limit reached; plan unchanged since the start (same fingerprint)] |
| Decision | [advance, park, repeat as a new plan, or stop; decided by the owner, date] |

## Worked example (invented: Pennywhistle Bakery)

Revision B1. Question: does next-morning delivery raise reorders? Rival: the recipe, not the delivery, is the problem. Method: 40 buyers, 20 each way, chosen by a coin toss. Permission: the buyers agreed to the trial on the order page. Pass rule: at least 5 more reorders out of 20 than the usual delivery. Stop: fewer than that, or any complaint of a delivery fault, on 15 May; the owner decides.

Fingerprint of the frozen plan: written on 1 April and recomputed on 16 May; it matches.

Result: usual 6 of 20, next-morning 13 of 20. Difference 7, at least 5: **numbers met**. That is arithmetic, not a decision. Further answers: stopped on the planned date, yes (observations closed 15 May, order list); no harm limit reached, yes (0 delivery-fault complaints, customer service log); plan unchanged, yes (same fingerprint). All three are yes with a source, so the result is "numbers met, checks yes: the owner decides". The owner decides to move on to R5 on 17 May. If any answer were missing, the result would be "not decided". The model is in [policy_model.py](../policy_model.py).

## Quality checklist

- [ ] The fields marked * were written before the first person was exposed
- [ ] Every assignment and missing outcome is counted
- [ ] The verifier recomputed the comparison
- [ ] Each of the three further answers is yes and names its source, or the result is not decided
- [ ] The owner made the decision, and it follows the frozen rule or says why not
- [ ] A disclosure or harm report stopped the test and went to its owners
