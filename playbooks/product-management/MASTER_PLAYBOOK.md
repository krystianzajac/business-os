# Master playbook v1.2.0

Template: MASTER_PLAYBOOK v1

## Scope

Product management owns the decisions about whose problem to solve, which outcome is worth pursuing, what to try cheaply first and what to stop, from the first idea to retiring a product. A product can be a service, software or a physical good. Optional: the roadmap ([R6](ROUTES.md)) and the launch gates ([R7](ROUTES.md)) are for a business with more ideas than time or more than one person; a one-person business may leave them out. It does not build (the Coding playbook, or the project that builds), plan delivery dates and capacity (Project management), set market claims, positioning or price (GTM), handle customer cases and complaints (Customer experience), run stock or service capacity (Operations), hold the money view (Finance), give legal advice (Legal), or lift a safety hold (Quality).

Writing for people. For anything another person will read, follow the [copywriting recipe](../../recipes/copywriting/RECIPE.md); your brand book wins where they differ.

## Roles

| Role | Owns | Cannot do |
|---|---|---|
| Product owner (a person) | What is reserved in rule 4 of [CORE_RULES.md](CORE_RULES.md): strategy, stopping a product, price, spend, a promise to a customer | Be replaced by an agent decision or by silence |
| Product Lead (agent) | Goals, customer problems, the one idea list, bets, the roadmap, recommendations and the weekly review | Start work on an idea the owner has not marked next, or approve its own work |
| Practitioner (agent) | Evidence and drafts: interviews, tests, data, the design brief and the forms | Contact anyone without the relationship owner's permission, or sign off its own design |
| Verifier (agent) | Checks the frozen revision: counts, scores recalculated, evidence found at its source | Write or change what it checks, or approve it |
| Design sign-off (a person the owner names) | Accepts a design for build | Sign off a design they drew |
| Devil's advocate | Challenges anything the team does, where a challenge is warranted | Approve or edit the work, or hold up sound work |

One person can be the owner, and one agent can be Lead and practitioner. The verifier may be a second agent identity or, where nothing consequential is at stake, the owner; the devil's advocate may be the same shared independent reviewer. Never combined: author and verifier, challenger and approver, drawer and design sign-off, and any agent with the owner's reserved decisions. A designer is a hat of the practitioner or a person; the design work is in [R5](ROUTES.md).

## Risk, authority and modes

Local classes are always written by name and map to the common classes. Risk is not authority. The highest realistic consequence wins, and an unknown is treated as OWNER_DECISION until triaged.

| Local class | Common class | Example and who decides |
|---|---|---|
| ANALYSIS | INTERNAL_LOW | Reading the owner's own records, drafting a form, scoring an idea marked next. The Lead |
| REPEAT | ROUTINE_BOUNDED | A weekly review or a cohort check already run and checked in shadow. The Lead, inside the owner's limits |
| NEW_BET | NEW_OR_CHANGED | A first test with real customers, a new survey, a new kind of experiment. The owner approves the exact plan |
| OWNER_DECISION | CONSEQUENTIAL | A change of strategy, stopping a product, price, spend, a customer promise, sensitive data, safety, a launch. The owner, with the qualified owner for law, safety or money |
| PROHIBITED | PROHIBITED | Contacting people without permission, hiding or editing a result, calling a prototype certified. Never executed |

Every route starts DISABLED or SHADOW, in which agents draft, simulate or read only. SUPERVISED means a person carries out each effect: a person sends, publishes and spends, always. No route in this playbook is proposed for unattended customer-facing use. **Owner decides**, as named fields in the private profile ([FORMS/PRIVATE_PROFILE.md](FORMS/PRIVATE_PROFILE.md)): who signs off a design, who decides each gate, the share of time for defects and technical debt, how much the owner will spend on a bet, and how long a bet may run. Until the owner answers, the starting points in [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md) are used in SHADOW only.

## GOALS, LOOPS and GRAPHS

### The sequence

The Executive sets approved outcomes and limits -> the Lead turns them into GOALS and exception-driven LOOPS -> specialists plan GRAPHS -> the devil's advocate challenges material plans -> the verifier checks the frozen plan and result -> an authorised executor or person acts -> the result is read back from its source -> it is reconciled with the functions it affects -> the Lead measures, learns and adjusts the GOALS.

The Executive (the owner, in a small business) sets approved outcomes and limits. The Product Lead turns them into GOALS and a few LOOPS. The practitioner plans the GRAPH of one bet. The devil's advocate challenges the bet before money or customers are involved, the verifier checks the frozen plan and then the result, and the owner or the named qualified owner acts or decides. The result is read back from its source (the customer records or usage data, not the agent's note), reconciled with Engineering, GTM, CX, Finance and Operations, and the Lead adjusts the GOALS. Proof is a dated source and the revision it describes.

**Capture before closing.** Before the Lead closes a piece of work, it asks: did we invent a process that is ours and hard to copy, such as a way of testing demand, a scoring rule or a research script? If so, the agent drafts an entry for the [Intangible Assets Register](https://github.com/krystianzajac/business-os/blob/main/templates/intangible-assets-register/INTANGIBLE_ASSETS_REGISTER.md) and the owner approves it. Legal checks the protection of each entry, and Finance reviews the cost-to-rebuild figures every quarter. The register is private. Its contents never go in a public repository.

### GOALS

Each GOAL records: approved outcome, owner, measure, baseline, target, deadline, limits it must not break, budget and review date.

Fictional example: goal "Cut the share of new customers who stop within 30 days of signing up, from 30% to 20% by the end of the quarter", the owner as goal owner, baseline measured from the sign-up records on 3 March, limit "no change to the price", budget "two days a week", review date 1 June. Goal records live in the owner's existing planning document ([FORMS/GOALS_AND_PROBLEMS.md](FORMS/GOALS_AND_PROBLEMS.md)), one line each. An unmeasured baseline is Unknown with a date to measure it.

### LOOPS

Each LOOP records: owner, trigger, last success, next due, time and cost limit, number of attempts, who hears about a missed run, and the fallback.

| Loop | Trigger | What it checks | Result and who gets it | Automated, or NOT AUTOMATED and who starts it |
|---|---|---|---|---|
| Weekly idea review | Weekly, on the day the owner sets | New ideas are merged and shown with cost, value and what each would displace | A short list to the owner, who marks each next, later, drop or leave open; every asker is told | NOT AUTOMATED; the Lead starts it |
| Stop-date check | The stop date of each running bet | The frozen stop rule against the actual result | Recommendation to continue, change or stop, to the owner. A missed date is reported to the owner at once | NOT AUTOMATED; the Lead starts it |
| Monthly product review | Monthly, and at each cohort's maturity date | Each product's outcome, adoption, harm and cost against the goal (R8) | Keep, change or stop, to the owner | NOT AUTOMATED; the Lead starts it |
| Quarterly goals and roadmap | Quarterly, or on a material change | Goals, customer problems and the roadmap against capacity (R1, R6) | A proposal to the owner. A slip is told to GTM and CX the same day | NOT AUTOMATED; the Lead starts it |
| Harm or fault report | Any report of harm, a fault or a disclosure, at any time | Whether it is urgent (rule 12) | The urgent warning to the recipient in [AGENTS/README.md](AGENTS/README.md), at once, or CX for a fault | Event-driven; NOT AUTOMATED until a tested trigger exists. Whoever sees it raises it |

### GRAPHS

Each step records: owner, what must come first, how it is accepted, deadline, limits, number of attempts and next action. Steps live on the existing board.

idea captured -> owner marks it next -> assess and score it (R2) -> learn about the problem (R3) -> frozen small bet with a stop rule (R4) -> what must be true (R5) -> roadmap slot (R6) -> readiness and told-at-gate (R7) -> review, then continue, change or stop (R8). A step that is blocked holds only the steps that depend on it. The board is the business's existing one.

### First-week setup

1. **Goals.** The Lead proposes one to three GOALS from the owner's approved outcomes. The owner approves them. Done when each has an owner, a measure, and a baseline or a date to measure one.
2. **Loops.** The Lead sets up every loop in the table above. For each automated loop, run it once on time and once as a missed run, and check that the right person hears about the miss. Mark every other loop NOT AUTOMATED and name who starts it.
3. **Graphs.** Specialists put one GRAPH for each goal on the existing board. Done when every step has an owner and a way to accept it, and no step waits on itself.
4. **Dry run.** Take one real item through the whole sequence in SHADOW, with the challenge, the check and the read-back. Change nothing outside the workspace.
5. **Review.** The Lead shows the owner the goals, the loop states, the board and the dry run. The owner decides what may start.

This function starts with one goal for one product. The first loops are the weekly idea review and the stop-date check. The dry run takes one idea that is already on the owner's list, marked next by the owner, through R2 and R3 in SHADOW.

## Priorities and decision queue

Order of work: first an urgent warning or a fault, then standing duties already decided (the weekly review, a stop-date check), then items the owner marked next in the order of their score, then anything captured, which waits. Every decision goes into the business's one existing decision queue. An entry has the question, the options, the Lead's recommendation, the evidence, the deadline and what a delay costs, in one page. Silence is never consent; a lapsed deadline is reported again, not treated as a yes. An urgent safety matter does not use the queue: it follows rule 12 and [AGENTS/README.md](AGENTS/README.md).

## Safe action protocol

For each action outside the workspace: freeze the exact intent (what, to whom, which revision, what limit); confirm the owner's authority and the limits that apply; reserve what it uses (time, spend, the customers to be asked); check again just before acting, because a hold, a revoked permission or a changed revision cancels the plan; act once; read back the result from the destination, not from the agent's own record; reconcile with the functions it affects; and close with the next owner and date. While a result is unknown, the reservation and the exposure stay, nothing is retried, and the affected customers or units are counted from the source before another try.

## Measures

| Measure | Formula and source | What it must not hide |
|---|---|---|
| Customer outcome | Eligible customers who reach the agreed outcome within the frozen window / all eligible customers; usage data or research notes | Customers with no recorded outcome (show them, never drop them) and the groups left out |
| Bets decided on time | Bets with a recorded decision by their stop date / bets whose stop date has passed; the idea list | Open bets past their date and their age; stopped and inconclusive bets count |
| Adoption and keeping | Eligible customers who first used it / those offered it; of a frozen group, those still using it at the agreed interval / all whose interval has matured | Dropouts and the sample size |
| Value against cost | Finance's incremental contribution or avoided cost, less delivery and support cost, per period; compared with total investment | A range, not one number; benefit stays Unknown where attribution is weak |
| Harm and escaped misses (the harm measure) | Accepted requirements later disproved / requirements assessed; incidents per exposed unit and hours to contain | Each safety incident is read on its own, whatever the average says |
| Ideas answered | Ideas marked next, later, drop or leave open within a week of capture / ideas captured; every asker told | Ideas dropped with no reason given |
| Things stopped | Bets or products stopped or changed because the stop rule was met / those that met the rule | A stop that was overridden, with the reason and who overrode it |

## Weekly self-improvement retro

- **Failure signals:** missed stop dates; an idea started before the owner marked it next; a score shown with an Unknown input; an asker never told the outcome; a launch that surprised customer experience or GTM; a review that could not say what would change the decision
- **Metric:** bets with a recorded decision by their stop date, out of all bets whose stop date fell in that week.

### Retro duty

Hold one every week with the recipe [`weekly-retro`](../../recipes/weekly-retro/RECIPE.md), which has its own check.
