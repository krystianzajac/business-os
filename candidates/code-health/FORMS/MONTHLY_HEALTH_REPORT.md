# Monthly health report

Executes R06 and the measures in the master playbook in [ROUTES.md](../ROUTES.md). A form grants no authority.

## Purpose

One page for the human owner and the Foreman: the measures, what changed, what is late and what is Unknown.

## Template

| Measure | This month | Last month | Note |
|---|---|---|---|
| Open critical and high findings by age | [numbers] | [numbers] | [overdue, accepted] |
| Median time to fix | [days] | [days] | |
| Flaky test count | [n] | [n] | [quarantined with expiry] |
| Dependency age | [median, oldest] | [median, oldest] | |
| Repositories with no owner (target zero) | [n] | [n] | |
| Fix-lane changes that changed behaviour | [n of m] | [n of m] | |
| Accepted risks past expiry (target zero) | [n] | [n] | |

Late routed tasks, decisions needed, and anything Unknown, with the date it will be measured.

## Worked example (fictional company Hollowbrook)

Open critical and high findings: 2 critical (1 overdue), 5 high; the first baseline. Median time to fix: Unknown (the first scan was this month, so nothing has closed). Repositories with no owner: 1 of 9 (hollowbrook-core). Decisions needed: the human owner to name an owner for hollowbrook-core.

## Quality checklist

- [ ] Every number has its source
- [ ] Unknown is shown as Unknown
- [ ] The harm measures are in the same table as the others
