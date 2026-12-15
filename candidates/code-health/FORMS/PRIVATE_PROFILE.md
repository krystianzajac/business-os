# Private profile

Executes every route in [ROUTES.md](../ROUTES.md). A form grants no authority.

## Purpose

The owner's choices, kept in a private system and never committed with real values. A missing field disables the routes that depend on it.

## Template

| Field | Meaning | Our starting point, not measured |
|---|---|---|
| `owner`, `deputy`, `foreman`, `fix_reviewer`, `independent_fallback` | Named people and agents | none: must be named |
| `steward_merge_scope` | What the steward may merge. *Owner decides* | empty: the steward merges nothing; or only fix-lane pull requests after a reviewer PASS |
| `merge_per_day` | Daily number of fix-lane merges | owner sets |
| `deadline_critical`, `deadline_high`, `deadline_medium`, `deadline_low` | Severity deadlines. *Owner decides* | 2 working days, 10 working days, 30 days, next planned change or a quarter |
| `accepted_risk_max_days` | Longest an accepted risk may last. *Owner decides* | 90 days, shorter for critical and high |
| `estate_review_cadence`, `second_model` | R07 schedule and the challenger | off until named |
| `fix_lane_time_share` | Share of project time the fix lane may use (the Foreman agrees) | none |
| `no_fix_lane_repositories` | Repositories with money logic, customer data or production access | all, until the owner narrows it |

## Worked example (fictional company Hollowbrook)

Hollowbrook (fictional) leaves `steward_merge_scope` empty for the first month, sets the four deadlines to the starting point and names a second model only after the first quarter's baseline.

## Quality checklist

- [ ] No real value is committed to a public repository
- [ ] Each *owner decides* field was set by the owner, not copied from this table
