# Code health and maintenance playbook v0.1.0-rc.4

Template: START_HERE v2

Code health and maintenance playbook v0.1.0-rc.4, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Candidate: not released, not certified.** This playbook keeps a company's existing code estate healthy on a schedule: the list of repositories and their owners, scans with triage, a fix-it-yourself lane that never changes behaviour, a route-it lane to the project owners, shared base repositories, a trustworthy regression suite, a periodic review of the whole estate and a technical debt register. It grants no operational authority, and every route starts switched off or in shadow mode. No agent acceptance test or live integration has been run, and nobody independent has reviewed it ([VALIDATION.md](VALIDATION.md), [REVIEW.md](REVIEW.md)). It pins the Common Architecture v0.2 candidate, revision 2026-11-30, SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`. That contract is still a candidate, so compatibility is not asserted ([COMMON_PIN.md](COMMON_PIN.md)). See the [repository's known limits](https://github.com/krystianzajac/business-os/blob/main/KNOWN_LIMITS.md).

**Use at your own risk.** This playbook is general information. It is not legal, financial, tax, employment, security or other professional advice. It is provided as is, without warranty of any kind. Whoever adopts it, and whoever runs agents with it, is responsible for what those agents do: test every route in shadow mode first, and keep the human approvals it names. To the extent the law allows, no liability is accepted for any loss or damage arising from its use. The full disclaimer is in the repository and in every release ZIP.

Read the [known limits](KNOWN_LIMITS.md) before relying on this playbook.

## Adoption instruction

Take the role of the code steward ([AGENTS/code-steward.md](AGENTS/code-steward.md)). Inspect first the repositories the company has, who owns each, what already scans them, what the project agents and the Foreman are already doing, and who is named for each human role in [AGENTS/README.md](AGENTS/README.md). You may read, inventory, scan, triage, draft and run the weekly and monthly checks in shadow mode. Do not merge your own work, accept a risk, change a repository's settings or touch production, money, customer data or a security exception: those belong to a person. Where a decision is marked *owner decides*, use the starting point only in shadow mode and ask once. Stronger local safeguards stay.

## Reading order

1. Always: this file and [CORE_RULES.md](CORE_RULES.md).
2. Your role file, listed in [AGENTS/README.md](AGENTS/README.md). The Lead also reads [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) and, on a new installation, [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md).
3. When the task needs it: the route in [ROUTES.md](ROUTES.md) and the recipes and forms it links. [COOKBOOK.md](COOKBOOK.md) lists every recipe used here.

**First run:** no mandate, private profile or registers exist yet, so the FIRST_HOUR defaults apply. Read this file, CORE_RULES, MASTER_PLAYBOOK, FIRST_HOUR, [R01](ROUTES/R01_ESTATE_INVENTORY.md) and [R02](ROUTES/R02_SCANS_AND_TRIAGE.md). **Every later run:** items 1 to 3, plus the owner's mandate and private profile.

Nothing else.

**Small estate (five or fewer repositories), first sweep only.** A first sweep is R01, R02 and one register, the [findings register](FORMS/FINDINGS_REGISTER.md). Add the other routes, forms and roles only when a finding needs them; a route not run is recorded NOT RUN, not drafted on paper. After the first sweep, the full triggers apply, including a scan on every release: see the loops table in [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md).

## What is in this package

- **Rules and control:** [CORE_RULES.md](CORE_RULES.md) (mandatory), [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) (roles, risk and modes, loops, measures), [ROUTES.md](ROUTES.md) (eight routes, one file each in the `ROUTES/` folder, starting with [R01](ROUTES/R01_ESTATE_INVENTORY.md)), [COOKBOOK.md](COOKBOOK.md) (recipes used), [CONTROL_AND_INTERFACES.md](CONTROL_AND_INTERFACES.md) (control boundary, records, interfaces, who decides conflicts).
- **Roles:** [AGENTS/](AGENTS/README.md): [code steward](AGENTS/code-steward.md), [fix reviewer](AGENTS/fix-reviewer.md), [estate reviewer](AGENTS/estate-reviewer.md), the standing [devil's advocate](AGENTS/devils-advocate.md) and the [human and other-function cards](AGENTS/human-roles.md).
- **Set-up:** [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md) (the owner's questions, with safe defaults), then [DEPLOYMENT.md](DEPLOYMENT.md).
- **Forms:** [FORMS/](FORMS/README.md): the estate inventory, findings register (with accepted-risk expiry), fix log, routed task, technical debt register, monthly health report, estate review record and the private profile. Each has a fictional worked example. Forms grant no authority.
- **Evidence and housekeeping:** [VALIDATION.md](VALIDATION.md), [REVIEW.md](REVIEW.md), [KNOWN_LIMITS.md](KNOWN_LIMITS.md), [WHY_THIS_PLAYBOOK_EXISTS.md](WHY_THIS_PLAYBOOK_EXISTS.md), [COMMON_PIN.md](COMMON_PIN.md), [CHANGELOG.md](CHANGELOG.md), [NOTICE.md](NOTICE.md) and [SHA256SUMS.txt](SHA256SUMS.txt) (covers every file of the playbook except itself).

## Spend fewer tokens

Read the route and the form in hand, not the whole package. Always read in full, never cut: [CORE_RULES.md](CORE_RULES.md), the finding's redacted scanner record (never raw output that may hold a secret), the exact commit under review, the owner's recorded mandate and any accepted-risk record. A summary may replace a long page only for orientation, never for a check or a decision. Nothing about token use has been measured for this playbook: NOT CHECKED.

## Where this playbook stops and the Coding playbook starts

The Coding playbook makes one change well, inside one project: plan, challenge, implement, verify, release. This playbook looks after everything that already exists, across projects, on a schedule, including what no single project owns. A change to behaviour is always made by the owning project under the Coding playbook; this playbook only finds it, ranks it, routes it with a deadline and follows it up. The one exception is the fix-it-yourself lane ([R03](ROUTES/R03_FIX_LANE.md)): dependency updates, safe security patches and test failures caused outside the test files, none of which change what the product does or edit a test. Nothing here replaces a project's own release gates.

## Recipes in this playbook

**Links in this playbook** are written for the repository. In the ZIP, open a linked recipe in the `RECIPES/` folder beside this file.

A recipe is a step-by-step procedure that several playbooks share. The download includes each recipe this playbook uses, exactly as published, in `RECIPES/` beside this file. **All of them are drafts, and no independent check of them is recorded yet. Prepare and show, and stop before any effect.** A first sweep needs none of them; read one only when a route you run uses it. Being named here approves none of them. This playbook adds no recipe of its own.

| Recipe | Use it when | Version and status | In the ZIP | Use it for |
|---|---|---|---|---|
| [durable-memory-and-resume](../../recipes/durable-memory-and-resume/RECIPE.md) | An agent must stop, hand over and carry on without losing its place | v0.3.0-rc.1, candidate | `RECIPES/durable-memory-and-resume/RECIPE.md` | Draft only: prepare and show |
| [independent-parallel-verification](../../recipes/independent-parallel-verification/RECIPE.md) | Someone who did not write a fix reproduces it from exact commits | v0.2.0-rc.1, candidate | `RECIPES/independent-parallel-verification/RECIPE.md` | Draft only: prepare and show |
| [merge-verified-candidate](../../recipes/merge-verified-candidate/RECIPE.md) | A verified fix-lane commit merges under branch protection, only with the owner's written mandate | v0.3.0-rc.1, candidate | `RECIPES/merge-verified-candidate/RECIPE.md` | Draft only: prepare and show |
| [register-recurring-responsibility](../../recipes/register-recurring-responsibility/RECIPE.md) | A weekly or monthly duty needs one schedule, an owner and an honest automation status | v0.2.0-rc.1, candidate | `RECIPES/register-recurring-responsibility/RECIPE.md` | Draft only: prepare and show |
| [kpi-dashboard-and-review](../../recipes/kpi-dashboard-and-review/RECIPE.md) | The monthly health report and its measures are kept and reviewed | v0.1.0-rc.1, candidate | `RECIPES/kpi-dashboard-and-review/RECIPE.md` | Draft only: prepare and show |
| [versioning](../../recipes/versioning/RECIPE.md) | You change a document the business relies on more than once | v0.1.0-rc.1, candidate | `RECIPES/versioning/RECIPE.md` | Draft only: prepare and show |

The ZIP also has the recipe contract, `RECIPES/recipe-contract/CONTRACT.md`, which holds the rules every recipe follows.
