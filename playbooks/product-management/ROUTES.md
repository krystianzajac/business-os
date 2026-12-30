# Routes

Template: ROUTES v1

## Rules for every route

Every route starts DISABLED or SHADOW and follows [CORE_RULES.md](CORE_RULES.md) and the safe action protocol in [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md). Choose a route by the decision due now, and use one route per decision. Nothing starts on an idea until the owner marks it next (rule 14). A fault, harm or disclosure goes to CX or the urgent route at once (rule 12). Each route ends with a next owner and a date. A form grants no authority.

## Route index

| ID | Route | Owner | Starting mode | Recipes | Forms |
|---|---|---|---|---|---|
| R1 | Set a goal and choose the problems | Product Lead | SHADOW | [brief-and-scope](../../recipes/brief-and-scope/RECIPE.md) | [Goals and problems](FORMS/GOALS_AND_PROBLEMS.md) |
| R2 | Take in an idea and score it | Product Lead | SHADOW | none | [Idea list](FORMS/IDEA_LIST.md) |
| R3 | Learn about the problem | Practitioner | SHADOW | none | [Small bet](FORMS/SMALL_BET.md) |
| R4 | Run a small bet | Practitioner | DISABLED until the plan is frozen | none | [Small bet](FORMS/SMALL_BET.md) |
| R5 | Say what must be true | Product Lead | SHADOW | [brief-and-scope](../../recipes/brief-and-scope/RECIPE.md) | [Requirements](FORMS/REQUIREMENTS.md) |
| R6 | Plan the next stretch (optional) | Product Lead | SHADOW | none | [Roadmap](FORMS/ROADMAP.md) |
| R7 | Decide readiness to launch (optional) | Product Lead | DISABLED until the owner names the deciders | none | [Gates and launch](FORMS/GATES_AND_LAUNCH.md) |
| R8 | Review what works and stop what does not | Product Lead | SHADOW | [kpi-dashboard-and-review](../../recipes/kpi-dashboard-and-review/RECIPE.md) | [Product review](FORMS/PRODUCT_REVIEW.md) |

## Routes

Eight routes. Each says its trigger, inputs, steps, what counts as accepted, what stops it, what needs a person and who is next.

### R1 Set a goal and choose the problems

**Trigger:** first use, the quarterly review, or a repeated unmet need the owner marked next. **Inputs:** the owner's goals and limits, customer evidence already held (CX themes, GTM research, usage data) and how much time and money can be spared.

1. The Lead writes one goal: a number, a date, the baseline (or Unknown with the date it will be measured) and what it must not break.
2. The Lead lists the customer problems the evidence shows: who has it, the job they are doing and what they do today. It picks one to solve first and records "do nothing" as an option.
3. The devil's advocate names the one assumption whose failure would end the plan. The Lead proposes one small bet with its stop rule and date.

**Accepted** when the owner approves the page. **Stops** if the goal has no owner or the baseline needs customer data nobody has permission to read. **Needs a person:** the owner approves the goal and any change of strategy. **Next:** R4, or R2 for ideas already waiting.

### R2 Take in an idea and score it

**Trigger:** any idea or request, from a customer, Sales, CX, a colleague or the owner. **Inputs:** the one idea list.

1. **Capture, every request.** Record it in the asker's words, the problem behind it and the source record. Merge duplicates and keep every asker. At the weekly review the owner marks each next, later, drop or leave open, and every asker is told the outcome with the reason. A fault goes to CX or the urgent route, never to the list. Steps 2 and 3 start only on an item marked next.
2. For each item marked next, compare it with CX themes, GTM research and the alternatives, including doing nothing. Record the research question, method, date and finding in the same entry, so it is not researched twice. Then score it: reach per month × gain per use × confidence ÷ effort in days, where effort adds design, user test, build, verification and support. An Unknown input means no score (rule 17). Check any new scoring method with [policy_model.py](policy_model.py).
3. Rank. Show what the owner's share for defects and technical debt leaves, what each item displaces and where judgement overrides the score. A short list may be ranked by the owner's judgement, with the reason written.

**Accepted** when a reader can recalculate each score and trace each request to its asker. **Needs a person:** the owner marks every item and decides every override. **Next:** R3 or R4 for the top item.

### R3 Learn about the problem

**Trigger:** the cause or the need is uncertain and the owner marked it next. **Inputs:** the problem from R1 or R2.

1. The practitioner writes one question and one rival explanation, and picks observation, interviews or a task walkthrough. It sets who is asked, who is missing, the window and what result would change the decision.
2. The relationship owner confirms permission, data use, retention and withdrawal. Pilot with invented material. If there is no permission to recruit, use desk research.
3. The practitioner records what people did and what they said separately, and keeps conflicting accounts visible. A second reader checks the coding. The Lead chooses to stop, widen the sample or run a small bet (R4). For a user test of a design, the pass rule is set before the test.

**Accepted** when a reader can see how each finding follows from what was observed. **Needs a person:** the relationship owner's permission. **Next:** R4 or R5.

### R4 Run a small bet

**Trigger:** a plausible cause and a cheap comparison that could change a decision. **Inputs:** the question from R3.

1. Pick the cheapest test that tells the options apart: a mock service, a paper or bench prototype, a hand-run version of the service. Freeze the change, the comparison, who is included, the pass rule, the cap on time and money, the stop rule and the date, before anyone is exposed. The two-arm numbers in [policy_model.py](policy_model.py) show one fixed pass rule.
2. For real exposure, whoever runs it checks rule 9 and again at the last reversible step.
3. Record every assignment, missing outcome, breach and confounder. The verifier recomputes the frozen comparison. Stop on harm, park a failed bet, repeat an inconclusive one only as a new bounded plan. The model only calculates (met, not met or cannot be calculated); the form holds three checks, each yes with its source: stopped on the planned date, no harm limit reached (against the original limit), and the plan unchanged: the verifier compares the whole original form with the final one, names every difference, and every field frozen at the start is the same (the result and the decision are filled in later and may differ). The owner decides.

**Accepted** when the decision can be reproduced and the leftover doubt travels with it. **Stops** on harm, a breach of the cap or a stale plan. **Needs a person:** the owner approves each live bet. **Next:** R5, or back to R2.

### R5 Say what must be true

**Trigger:** a justified outcome needs building, or a proposed change touches the original acceptance. **Inputs:** the result of R3 or R4.

1. Write the actors, the starting state, the result a person can observe, the non-goals and the positive, negative and accessible cases. Plan the design and the user test as work (rule 15): who draws, who signs off.
2. The builder returns what is feasible and how it will be verified independently. Quality and Operations name any hold or support limit. Resolve open scope or defer it explicitly.
3. Freeze the revision. A later change gets its own request, impact, decision and tests; the old result is kept.

**Accepted** when the builder acknowledges the frozen brief. Verified capability and release state each need their own evidence. **Next:** R6 or the builder.

### R6 Plan the next stretch (optional)

**Trigger:** the quarterly review, or a change in capacity or dependencies. **Inputs:** items ranked in R2.

1. Compare the admitted items with real capacity, including time for faults and the owner's share for defects and debt.
2. Order by score, cost of delay and what the next piece of evidence could change. Record now, next and later with confidence and dates, and name the work each would displace.
3. A person tells GTM and CX the same day a date slips, with the new forecast. Send dates to Project management to coordinate the plan; the function supplying the people confirms capacity. Escalate a drift in the sum of commitments to the owner.

**Accepted** when the plan fits confirmed capacity or the exception has an owner and a deadline. **Next:** R7 or Project management.

### R7 Decide readiness to launch (optional)

**Trigger:** a change reaches a gate the owner set. **Inputs:** the frozen requirements and their evidence.

1. At admission the owner sets who decides each gate, the evidence it needs and who is told at it (CX, GTM, anyone supporting the product). The stop condition for the next stage is written before the stage starts.
2. At the gate the practitioner links evidence for the exact revision and a separate reader checks it. Missing evidence is a hold, not a pass with a note. The named decider (the one frozen at admission, with the frozen list of required rows) records continue, change, hold or stop.
3. For launch, the owner's go or no-go comes with Legal, privacy and IT receipts or an owned hold. The builder rechecks at release. Start the R8 clock from actual exposure.

**Accepted** when the decision, decider, evidence revision and next gate date are recorded and those told have acknowledged. **Needs a person:** the named decider and the owner's go. **Next:** R8.

### R8 Review what works and stop what does not

**Trigger:** the monthly review, a cohort reaching its maturity date, a missed guardrail, a change in cost or an end-of-support request. **Inputs:** the goal from R1 and the measures in [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md).

1. Compare the actual outcome, adoption and keeping with the frozen definitions. Check who was counted, who was lost and what support cost.
2. The Lead proposes continue, change, pause or retire. For retiring, Legal checks obligations, Operations the stock and support, the builder the migration and rollback, CX and GTM the notice to users, Finance what is still owed.
3. Execution owners report the actual withdrawal, failed migrations and open cases. Product measures the customer's outcome afterwards. Record a lesson, or the reason there is none.

**Accepted** when the decision and every remaining obligation have an owner and a date. Retirement closes only after verified withdrawal and evidence that each obligation was met, passed on with acknowledgement or kept by its owner. **Needs a person:** the owner decides to stop or retire. **Next:** R1 at the next quarter.
