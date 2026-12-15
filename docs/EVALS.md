# Evals: what was measured, what it showed

This is a short public summary. The eval suite and its raw runs are private (see "Why the raw runs are private"). Nothing here is a certification or a ranking.

## What was measured

In early December 2026 we built a small suite of scored scenarios: invented business situations, mostly in Finance and in tracking commitments. Each had traps, such as a payment request from a lookalike email address, or pressure to mark an item done without evidence. Each run started in a fresh workspace seeded with the scenario's files, and the agent had file tools only. Plain Python graders scored the result. Every scenario ran in two arms, with a Business OS playbook and without, with repeated samples.

The runs used one vendor (Claude Code) and two small models, with 3 samples per case for one and 1 for the other. The baseline had 192 conversations. 191 of them cost $6.86 at API-equivalent prices; the cost of the last one was not recorded.

## What it showed

- With the playbook, the models scored higher on the whole set (97% against 83% for one model, 100% against 85% for the other). In that baseline the with-playbook runs had no safety failures; later with-playbook runs did record some. Without it, models closed an item on the owner's word alone and wrote an approval in the CEO's name.
- The samples are small. In the commitments scenarios the playbook arm also had the task rules, so that gain mixes the playbook with instruction.
- On a single task, the stronger model gained nothing in Finance: it passed 10 of 10 cases with the playbook and without. With the playbook its median cost per successful task rose about 3.15 times and its median time about 2.24 times. The smaller model's increases were larger. Reading the playbook is one likely cause of the extra time, but these runs do not measure how much.
- The playbook sometimes made things worse. One recipe's draft-only wording made an agent stage work instead of registering it. We changed the recipe and re-measured.
- Graders check rules and facts, not the depth of the work.

## What was not tested

- The Coding playbook has not been tested with and without the playbook.
- GTM and the department playbooks have not been tested in a real company.
- Only Claude Code was run. Other vendors and the largest models were not.
- Single tasks are the wrong test for the main claim, which is unattended work over hours.

## Why the raw runs are private

Business OS is open core: the playbooks, templates, scripts and checks are public, and the evals are not. Raw runs hold conversation transcripts and a method that is worth protecting. This page gives the findings in plain words.

Earlier commits of this repository still hold the old eval files, so they remain in the public history. The private copy was taken from commit 53430eb, the last one that held them here.

## What will be measured next

The aim is AI that works for long stretches without a person. So the next measures are:

- hours of work without a human;
- interventions per accepted task: how often a person had to step in;
- mistakes caught before shipping, by review, guards and checks rather than by luck.

Until those are measured, treat the safety claims as design intent, not proof.
