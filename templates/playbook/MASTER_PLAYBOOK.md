# Master playbook v[FILL: version]

Template: MASTER_PLAYBOOK v1

## Scope

> Instruction: what this function owns, which parts are optional, and what it does not do. Name the function that owns each excluded part.

[FILL: scope]

## Roles

> Instruction: one row for each role, people included. Say what it owns and what it cannot do. Then say how a small team combines roles, and which roles stay separate. Keep the devil's advocate row as it is.

| Role | Owns | Cannot do |
|---|---|---|
| [FILL: role] | [FILL: outcome or output] | [FILL: limit] |
| Devil's advocate | Challenges anything the team does, where a challenge is warranted | Approve or edit the work, or hold up sound work |

[FILL: how a small team combines roles, and which stay separate]

## Risk, authority and modes

> Instruction: this function's risk classes, with an example of each and who decides. Map each class to the common classes. Say which mode a route starts in. Where the owner must choose a limit, leave a named field in the private profile and do not suggest a policy.

[FILL: classes, who decides, modes]

## GOALS, LOOPS and GRAPHS

> Instruction: this section is how the function runs. Use the function's own work in every example, and mark examples as fictional.

### The sequence

> Instruction: the chain is the same in every playbook. Below it, name who holds each step here and what proves the result.

The Executive sets approved outcomes and limits -> the Lead turns them into GOALS and exception-driven LOOPS -> specialists plan GRAPHS -> the devil's advocate challenges material plans -> the verifier checks the frozen plan and result -> an authorised executor or person acts -> the result is read back from its source -> it is reconciled with the functions it affects -> the Lead measures, learns and adjusts the GOALS.

[FILL: who holds each step here, and what proves the result]

### GOALS

> Instruction: what each GOAL record holds and one fictional example. The owner approves goals and targets. A missing baseline is written as Unknown, with a date to measure it.

Each GOAL records: approved outcome, owner, measure, baseline, target, deadline, limits it must not break, budget and review date.

[FILL: one fictional example, and where the records live]

### LOOPS

> Instruction: list every recurring duty, the event-driven ones included. If no tested scheduler starts a loop, write NOT AUTOMATED and name the role that starts it by hand. A loop with nothing to report stays silent, but a missed run is always reported.

Each LOOP records: owner, trigger, last success, next due, time and cost limit, number of attempts, who hears about a missed run, and the fallback.

| Loop | Trigger | What it checks | Result and who gets it | Automated, or NOT AUTOMATED and who starts it |
|---|---|---|---|---|
| [FILL: loop] | [FILL: event or time] | [FILL: check] | [FILL: result] | [FILL: state] |

### GRAPHS

> Instruction: this function's main chain of work from request to accepted result, then the rules for a step. A blocked step holds only the steps that depend on it.

Each step records: owner, what must come first, how it is accepted, deadline, limits, number of attempts and next action. Steps live on the existing board.

[FILL: the function's main graph, written as steps joined by arrows]

### First-week setup

> Instruction: the five steps are the same in every playbook. Below them, say where this function starts. An adopter does them in the first week and records the evidence in their private profile, never in this file. A route stays in SHADOW until all five are done.

1. **Goals.** The Lead proposes one to three GOALS from the owner's approved outcomes. The owner approves them. Done when each has an owner, a measure, and a baseline or a date to measure one.
2. **Loops.** The Lead sets up every loop in the table above. For each automated loop, run it once on time and once as a missed run, and check that the right person hears about the miss. Mark every other loop NOT AUTOMATED and name who starts it.
3. **Graphs.** Specialists put one GRAPH for each goal on the existing board. Done when every step has an owner and a way to accept it, and no step waits on itself.
4. **Dry run.** Take one real item through the whole sequence in SHADOW, with the challenge, the check and the read-back. Change nothing outside the workspace.
5. **Review.** The Lead shows the owner the goals, the loop states, the board and the dry run. The owner decides what may start.

[FILL: the first goal area, the first loops to set up and the item to use for the dry run]

## Priorities and decision queue

> Instruction: the order in which work is chosen, then how one decision reaches the owner. Use one queue. Each entry has the question, options, a recommendation, evidence, the deadline and the effect of delay. Silence is never consent. Urgent safety matters use a separate path.

[FILL: priority order, queue and urgent path]

## Safe action protocol

> Instruction: the steps for any action that changes something outside the workspace: freeze the intent, confirm authority and limits, reserve what it uses, check again just before acting, act once, read back, reconcile and close. Say what is held while a result is unknown.

[FILL: the protocol for this function]

## Measures

> Instruction: five to ten measures. Give each a formula and a source. Include at least one that shows harm, so the others cannot be gamed. Take baselines before setting targets. Show an unknown as Unknown.

| Measure | Formula and source | What it must not hide |
|---|---|---|
| [FILL: measure] | [FILL: numerator, denominator, window, source] | [FILL: harm or limit] |

## Weekly self-improvement retro

> Instruction: follow the shared weekly retro rule and recipe. Name this function's own failure signals, at least three, separated by semicolons, and one metric. Do not copy them from another playbook.

- **Failure signals:** [FILL: at least three signals]
- **Metric:** [FILL: one metric]
