# Private profile

Executes every route in [ROUTES.md](../ROUTES.md). A form grants no authority.

## Purpose

The owner's choices, kept in a private system and never committed with real values. A missing field disables the routes that depend on it.

## Template

| Field | Meaning | Our starting point, not measured |
|---|---|---|
| `owner`, `deputy`, `foreman`, `security_owner`, `fix_reviewer`, `independent_fallback` | Named people and agents | none: must be named |
| `fix_lane_merge_scope` | Who merges fix-lane pull requests, what they may merge, how many and until when. Never the steward's identity. *Owner decides* | empty: nothing is merged by an agent; a person or the owning project merges |
| `merge_per_day` | Daily number of fix-lane merges by the merger identity | owner sets |
| `deadline_critical`, `deadline_high`, `deadline_medium`, `deadline_low` | Severity deadlines for routed findings; the security owner's deadline wins for a vulnerability. *Owner decides* | 2 working days, 10 working days, 30 days, next planned change or a quarter |
| `accepted_risk_max_days` | Longest an accepted risk may last. *Owner decides* | 90 days, shorter for critical and high |
| `estate_review_cadence`, `second_model` | R07 schedule and the challenger | off until named |
| `fix_lane_time_share` | Share of project time the fix lane may use (the Foreman agrees) | none |
| `no_fix_lane_repositories` | Repositories with money logic, customer data or production access | all, until the owner narrows it |

## Worked example (fictional company Hollowbrook)

Hollowbrook (fictional) leaves `fix_lane_merge_scope` empty for the first month, sets the four deadlines to the starting point and names a second model only after the first quarter's baseline.

## Quality checklist

- [ ] No real value is committed to a public repository
- [ ] Each *owner decides* field was set by the owner, not copied from this table
