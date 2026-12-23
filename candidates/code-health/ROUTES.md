# Routes

Template: ROUTES v1

## Rules for every route

Every route inherits [CORE_RULES.md](CORE_RULES.md) and the safe action protocol in [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md). Every route starts DISABLED or SHADOW. A route that cannot read its source says Unknown and stops; it never reports a clean result it did not see. Each route file has the same parts: trigger, inputs, steps, accepted when, stops when, needs a person, next owner.

## Route index

| ID | Route | Owner | Starting mode | Recipes | Forms |
|---|---|---|---|---|---|
| R01 | [Estate inventory](ROUTES/R01_ESTATE_INVENTORY.md) | Code steward | SHADOW | [register-recurring-responsibility](../../recipes/register-recurring-responsibility/RECIPE.md) | [Estate inventory](FORMS/ESTATE_INVENTORY.md) |
| R02 | [Scans and triage](ROUTES/R02_SCANS_AND_TRIAGE.md) | Code steward | SHADOW | [register-recurring-responsibility](../../recipes/register-recurring-responsibility/RECIPE.md) | [Findings register](FORMS/FINDINGS_REGISTER.md) |
| R03 | [Fix-it-yourself lane](ROUTES/R03_FIX_LANE.md) | Code steward, with the fix reviewer | DISABLED | [independent-parallel-verification](../../recipes/independent-parallel-verification/RECIPE.md), [merge-verified-candidate](../../recipes/merge-verified-candidate/RECIPE.md) | [Fix log](FORMS/FIX_LOG.md) |
| R04 | [Route-it lane](ROUTES/R04_ROUTE_LANE.md) | Code steward | SHADOW | none | [Routed task](FORMS/ROUTED_TASK.md), [Findings register](FORMS/FINDINGS_REGISTER.md) |
| R05 | [Shared base repositories](ROUTES/R05_SHARED_BASE_REPOSITORIES.md) | Code steward | SHADOW | none | [Estate inventory](FORMS/ESTATE_INVENTORY.md), [Routed task](FORMS/ROUTED_TASK.md) |
| R06 | [Regression health](ROUTES/R06_REGRESSION_HEALTH.md) | Code steward | SHADOW | [kpi-dashboard-and-review](../../recipes/kpi-dashboard-and-review/RECIPE.md) | [Monthly health report](FORMS/MONTHLY_HEALTH_REPORT.md) |
| R07 | [Whole-estate review](ROUTES/R07_WHOLE_ESTATE_REVIEW.md) (optional) | Estate reviewer, challenged by the devil's advocate | DISABLED | [independent-parallel-verification](../../recipes/independent-parallel-verification/RECIPE.md) | [Estate review record](FORMS/ESTATE_REVIEW_RECORD.md) |
| R08 | [Technical debt register](ROUTES/R08_TECHNICAL_DEBT_REGISTER.md) | Code steward | SHADOW | none | [Debt register](FORMS/DEBT_REGISTER.md) |

## Routes

Each route is its own file, linked in the index above. In short: R01 lists the estate and its owners weekly; R02 scans and triages every finding as fix, route, owner action on a host setting or accept-with-evidence; R03 makes behaviour-neutral fixes that edit no test, one pull request at a time, merged by a different identity; R04 turns every other finding into a dated task for the owning project; R05 looks after the shared base repositories and warns their users; R06 keeps the test suites trustworthy; R07 reviews every repository in depth, with a challenge, and is optional; R08 keeps the debt register for the weekly planning session.
