# First hour

Template: BOOTSTRAP/FIRST_HOUR v1

## Who uses this

Used by the owner and the Product Lead when installing the playbook, or when a business that already keeps goals and ideas adopts it. If the business already has a goal and an idea list, audit only the gaps and keep what works. The first hour changes nothing outside the private workspace: read access only, no live writes, every route in SHADOW. **The owner need not fill a form first.** The Lead works out answers from the existing records, labels what is missing and asks only what blocks it, usually question 4 or 7.

## Owner questions, with safe defaults

| # | Question | Safe default if unanswered |
|---|---|---|
| 1 | Who is each person in "People and routes" in AGENTS/README.md, the independent person included? | Nothing goes live until every row has a name |
| 2 | Which goal, product and customers are in scope? | One invented product and invented customers; hold admissions |
| 3 | Where are the one idea list, the goals and the decision queue? | The existing ones, unchanged. If none, a plain list in the private workspace with no notifications |
| 4 | *Owner decides:* who signs off a design, and who decides each gate? | Nobody signs off a design they drew; user-facing changes are held before build until a second person is named. The owner decides gates |
| 5 | How does anyone ask for something, and which day is the weekly review? | One request form on the existing list, reviewed weekly, every asker told the outcome |
| 6 | Who may be contacted for research, by whom, under what permission? | Nobody. Desk research and invented material only |
| 7 | *Owner decides:* the most to spend on one bet and the longest a bet may run | Zero external spend and no live participants; drafts only |
| 8 | *Owner decides:* the share of time kept for defects and technical debt | Our starting point, not measured: 20%, shown in SHADOW only |
| 9 | Which outcome, denominator, window and harm measure will change a decision? | Draft definitions and a plan to measure the baseline. Benefit Unknown |
| 10 | Who owns building, GTM, customer experience, Quality, Legal and Finance for this product, and who covers absence? | Name the missing responsibility on the task and defer that handoff |
| 11 | Where do urgent matters go, and who can stop the agents? | The recipients in AGENTS/README.md. Nothing live without cover; loops NOT AUTOMATED |
| 12 | Where do product documents live, and in which working language? | The existing home, unchanged; note the language of each document found |

## First-hour checklist

- [ ] Find the owner's existing goals, idea list, decision queue and customer records; note which are missing
- [ ] Record what the agent may read and what it may not (customer data, contact permission)
- [ ] Count the ideas waiting and how many askers were ever told an outcome
- [ ] Draft the one-page plan, with Unknown where a fact is missing, and have a second reader check it
- [ ] Set up the update check: the shared recipe [stay-current](../../../recipes/stay-current/RECIPE.md), weekly or daily as the owner chooses
- [ ] If more than one agent or session works for the owner: set up the shared page, the list of decisions, a chair and an outside reviewer in ten minutes (`RECIPES/work-with-other-agents/templates/SET_UP_IN_TEN_MINUTES.md`)
- [ ] Name the first safe piece of work: capture each waiting idea in one line on the one list, and start none of them

## Before any route leaves SHADOW

- [ ] The first-week setup of GOALS, LOOPS and GRAPHS in MASTER_PLAYBOOK.md is complete, with evidence
- [ ] The owner has named who signs off a design and who decides each gate, or the routes that need them stay DISABLED
- [ ] The owner has answered or confirmed the defaults for questions 4, 7 and 8, and the private profile exists
- [ ] A verifier and the independent fallback are named and tested once
- [ ] For each live test, the relationship owner has recorded permission
- [ ] A scheduler is tested for each loop that is to be automated; the others are named NOT AUTOMATED with the person who starts them
- [ ] The emergency stop in DEPLOYMENT.md has been tested once
