# Technical debt register

Executes R08 in [ROUTES.md](../ROUTES.md). A form grants no authority.

## Purpose

The debt worth planning, each item with an owner, the cost of leaving it and a proposed date, for the weekly planning session.

## Template

| ID | Item | Repository | Owner | Cost of leaving it | Proposed date | Decision at planning | Closed on read-back |
|---|---|---|---|---|---|---|---|
| [ID] | [item] | [repo] | [person] | [time, risk or money, with source] | [date] | [decision, date] | [yes, no] |

## Worked example (fictional company Hollowbrook)

| ID | Item | Repository | Owner | Cost of leaving it | Proposed date | Decision | Closed |
|---|---|---|---|---|---|---|---|
| D-001 | replace the home-grown date handling | hollowbrook-core | core agent | three bug reports a quarter, about two days each | 2026-02-15 | planned, 2026-01-12 | no |

## Quality checklist

- [ ] No item without an owner, a cost and a date
- [ ] Costs say where the figure came from, or Unknown
- [ ] Conflicts with features went to the Foreman
