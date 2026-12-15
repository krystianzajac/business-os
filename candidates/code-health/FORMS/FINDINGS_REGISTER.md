# Findings register, with accepted-risk expiry

Executes R02, R03 and R04 in [ROUTES.md](../ROUTES.md). A form grants no authority.

## Purpose

Every finding, its triage and its state until a read-back closes it. An accepted finding carries an owner, evidence, the human owner's approval and an expiry date.

## Template

| ID | Repository | Type and severity | Evidence (pointer to original output; never a secret's value) | Triage: fix, route or accept | Owner | State | Due or expiry | Read-back that closes it |
|---|---|---|---|---|---|---|---|---|
| [ID] | [repo] | [type, severity] | [pointer] | [fix, route, accept] | [person] | [open, fixing, routed, accepted until, closed] | [date] | [rescan or named test] |

For an accept, also: who approved it, the date approved, and what makes it worse.

## Worked example (fictional company Hollowbrook)

| ID | Repository | Type and severity | Evidence | Triage | Owner | State | Due or expiry | Read-back |
|---|---|---|---|---|---|---|---|---|
| F-001 | hollowbrook-web | library vulnerability, critical | scan output 2026-01-05, item 4 | route (changes an interface) | web agent | routed | 2026-01-07 | rescan clean |
| F-002 | hollowbrook-web | outdated library, low | scan output, item 31 | fix | steward | fixing | next planned change | rescan clean |
| F-003 | hollowbrook-core | licence question, medium | licence report | accept | human owner | accepted until 2026-04-05 | 2026-04-05 | legal view recorded |

## Quality checklist

- [ ] No secret's value is written anywhere
- [ ] Every accept has evidence, an owner, the human owner's approval and an expiry date
- [ ] Nothing is closed without a read-back
