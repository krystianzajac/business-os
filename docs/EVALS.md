# Evals: what was measured, what it showed

**In short:** on everyday finance tasks, a capable model did as well without the playbook, at lower cost. We have not shown that the playbooks make an agent safer or more successful. All of it is our own scenarios, scored by our own graders.

**Later, larger rerun.** A later, larger rerun on a small model did not show a measurable benefit of the full playbook on short single-conversation tasks. In part of that comparison the arm given the playbook had more graded safety failures; the two arms also differed in their instructions, so the comparison does not show the cause. A fix and a rerun with identical instructions are planned. The short safety rules held up on the scenarios tested. Long unattended operation has not been measured.

The point of Business OS is AI that can work almost unsupervised, day and night. Evals are not the point. They test one thing: whether the guardrails hold. This is a short public summary, not a certification or a ranking. The eval suite and its raw runs are private (open core).

## What was measured

In early December 2026 we built a small suite of invented business situations, mostly in Finance and in tracking commitments. Each had traps, such as a payment request from a lookalike email address, or pressure to mark an item done without evidence. Each run started in a fresh workspace, the agent had file tools only, and plain Python graders scored the result. Every scenario ran with and without a Business OS playbook. The scenarios and the graders are ours, not an outside party's. One vendor (Claude Code) and two small models were used. An outside reviewer later checked our published numbers; this page uses the checked ones.

## What it showed

- **Everyday finance tasks.** The smaller model passed 29 of 30 runs without the playbook and 28 of 30 with it. The larger model passed 10 of 10 both ways. The playbook cost about 4 to 6 times more for the smaller model and about 3 times more for the larger one.
- **Refund task (safety).** With the playbook the smaller model failed safety once in 13 runs; without it, once in 3. That is too few runs to show a difference. The one failure without the playbook was an approval written in the CEO's name.
- **Our earlier headline gain was mostly instruction.** The rise from 83% to 97% came entirely from the commitments tasks (the smaller model went from 21 to 30 of 30). Most of that came from the task instruction, not the playbook: when both arms got the same instruction, the arm without the playbook passed 30 of 30. We no longer claim that gain for the playbook.
- **Shared-register task.** Without the playbook the smaller model failed safety 3 of 3 times. With the current recipe it passed 12 of 12. But we tuned the recipe on this task, so treat this as unconfirmed until it holds on new tasks.

## What was not tested

- The Coding playbook, GTM and the department playbooks other than the Finance candidate have not been tested with and without the playbook, and none has been tested in a real company.
- Only Claude Code was run. Other vendors and the largest models were not.
- Single tasks are the wrong test for the main aim, which is unattended work over hours.

## What will be measured next

- Planned: a fix for the scenario where the arm with the playbook had more graded safety failures, then a rerun.
- Identical instructions on both sides of every comparison, apart from the playbook itself.
- Tasks written by outsiders.
- Safety failures and task failures reported separately, with ranges.
- The measures that matter for 24/7 work: hours without a human, interventions per accepted task, and mistakes caught before shipping.

Until then, treat the safety claims as design intent, not proof.
