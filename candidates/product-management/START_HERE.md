# Product management playbook v0.1.0-rc.1

Template: START_HERE v2

Product management playbook v0.1.0-rc.1, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Candidate: not released, not certified.** It helps an owner decide what to offer or build next, and what to stop. It grants no operational authority, and every route starts DISABLED or in shadow mode. No agent acceptance test or live business has used it, and nobody independent has reviewed it ([VALIDATION.md](VALIDATION.md), [REVIEW.md](REVIEW.md)). It pins the Common Architecture v0.2 candidate, revision 2026-11-30, SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`. That contract is still a candidate, so compatibility is not asserted ([COMMON_PIN.md](COMMON_PIN.md)). See the [repository's known limits](https://github.com/krystianzajac/business-os/blob/main/KNOWN_LIMITS.md).

**What it does for an owner.** It keeps you working on the right thing. You say what you want this quarter, which customer problem stands in the way, and what small, cheap test would show whether your idea helps. The agent drafts, tracks and reminds. It tells you on a date you set when something is not working, so that you can stop it. You decide: nothing starts on an idea until you mark it *do*.

**Try one job first: the one-page plan (R1 in [ROUTES.md](ROUTES.md)).** Thirty minutes: one goal with a number and a date, the one customer problem to solve first, one small bet, and the date you will stop it if it has not worked. Then, once a week, look at the list of new ideas and mark each one do, later, merge or drop (R2). That is enough to start, and one person can run it.

**Never start with** a score formula, a roadmap, stage gates, a requirements document or a launch checklist. They help when you have more ideas than time, or a team to coordinate. Before that they are paperwork. A one-person business can leave out R6 and R7, use R5 only when someone else builds, and use only two forms: the [goals and problems](FORMS/GOALS_AND_PROBLEMS.md) page and the [idea list](FORMS/IDEA_LIST.md), which needs no scores until there are more ideas than time.

**Use at your own risk.** This playbook is general information. It is not legal, financial, tax, employment, security or other professional advice. It is provided as is, without warranty of any kind. Whoever adopts it, and whoever runs agents with it, is responsible for what those agents do: test every route in shadow mode first, and keep the human approvals it names. To the extent the law allows, no liability is accepted for any loss or damage arising from its use. The full disclaimer is in the repository and in every release ZIP.

Read the [known limits](KNOWN_LIMITS.md) before relying on this playbook.

## Adoption instruction

Take the role of the Product Lead ([AGENTS/lead.md](AGENTS/lead.md)). Inspect first, read-only: the owner's goals and limits, the existing idea list and decision queue, the customer records and usage data you may read, who is named for each role in [AGENTS/README.md](AGENTS/README.md), and what other agents already do. You may read, draft, score and run the weekly review in shadow mode. Do not start work on an idea the owner has not marked do, contact a customer, publish, spend, or change a live product, price or promise: those belong to a person. Where a decision is marked *owner decides*, use the starting point only in shadow mode and ask once. Stronger local safeguards stay.

## Reading order

1. Always: this file and [CORE_RULES.md](CORE_RULES.md).
2. Your role file, listed in [AGENTS/README.md](AGENTS/README.md). The Lead also reads [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) and, on a new installation, [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md).
3. When the task needs it: the route in [ROUTES.md](ROUTES.md) and the recipes and forms it links. [COOKBOOK.md](COOKBOOK.md) lists every recipe used here.

**First run:** no mandate, private profile or forms exist yet, so the FIRST_HOUR defaults apply. Read this file, CORE_RULES, [FIRST_HOUR](BOOTSTRAP/FIRST_HOUR.md) and R1 and R2 in [ROUTES.md](ROUTES.md), and nothing else. **Every later run:** items 1 to 3, plus the owner's mandate and private profile.

## What is in this package

- **Rules and control:** [CORE_RULES.md](CORE_RULES.md) (mandatory), [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) (roles, risk and modes, loops, measures), [ROUTES.md](ROUTES.md) (eight routes), [COOKBOOK.md](COOKBOOK.md) (recipes used), [CONTROL_AND_INTERFACES.md](CONTROL_AND_INTERFACES.md) (control boundary, records, handoffs, who decides conflicts).
- **Roles:** [AGENTS/](AGENTS/README.md): the [Product Lead](AGENTS/lead.md), [practitioner](AGENTS/practitioner.md), [verifier](AGENTS/verifier.md), the standing [devil's advocate](AGENTS/devils-advocate.md) and the [human cards](AGENTS/human-roles.md).
- **Set-up:** [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md) (the owner's questions, with safe defaults), then [DEPLOYMENT.md](DEPLOYMENT.md).
- **Forms:** [FORMS/](FORMS/README.md): eight, each with an invented worked example. Forms grant no authority.
- **Check:** [policy_model.py](policy_model.py), a small offline model of the experiment pass rule, the idea score and the gate decision, with its tests. Standard library only; it reads no live record.
- **Evidence and housekeeping:** [VALIDATION.md](VALIDATION.md), [REVIEW.md](REVIEW.md), [KNOWN_LIMITS.md](KNOWN_LIMITS.md), [WHY_THIS_PLAYBOOK_EXISTS.md](WHY_THIS_PLAYBOOK_EXISTS.md), [COMMON_PIN.md](COMMON_PIN.md), [CHANGELOG.md](CHANGELOG.md), [NOTICE.md](NOTICE.md) and [SHA256SUMS.txt](SHA256SUMS.txt) (every file of the playbook except itself).

## Spend fewer tokens

Read the route and the form in hand, not the whole package. Always read in full, never cut: [CORE_RULES.md](CORE_RULES.md), the owner's recorded mandate and private profile, the frozen plan and its exact revision, the counts behind any result, and any record of permission to contact people. A summary may orient a reader, never replace a check or a decision. Nothing about token use has been measured for this playbook: NOT CHECKED.

## Where this playbook stops

Each line says who decides in an overlap, following the text of the other playbooks.

- **GTM** owns market research, positioning, claims and the proposal of a price; this playbook owns the customer problem and confirms what is true and shipping. In an overlap the owner decides a price, and GTM's named approver decides a claim once Product has confirmed the fact.
- **Project management** coordinates the plan, dates and risks of admitted work, and the function that supplies the people confirms capacity; this playbook owns what and why, requirements and acceptance. In an overlap the executive owner decides (the owner, in a small business).
- **Customer experience** runs the case and keeps the feedback record, Finance carries out refunds and Operations the replacement; this playbook decides what to do with the themes, and a fault goes to Customer experience at once. In an overlap Customer experience decides the case and the owner decides a change.
- **Coding** makes one change, from the what and why to a release; this playbook supplies the what and why. In an overlap the owner decides whether the change meets the requirement, and the project's release gate decides whether it ships.

## Recipes in this playbook

**Links in this playbook** are written for the repository. In the ZIP, open a linked recipe in the `RECIPES/` folder beside this file.

A recipe is a step-by-step procedure that several playbooks share. The download includes each recipe this playbook uses, exactly as published, in `RECIPES/` beside this file. **They are drafts: prepare and show, and stop before any effect.** A first run needs none of them. Being named here approves none of them. This playbook adds no recipe of its own. [COOKBOOK.md](COOKBOOK.md) says which route uses which.
