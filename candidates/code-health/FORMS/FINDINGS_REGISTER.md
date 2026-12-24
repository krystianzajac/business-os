# Findings register, with accepted-risk expiry

Executes R02, R03 and R04 in [ROUTES.md](../ROUTES.md). A form grants no authority.

## Purpose

Every finding, its triage and its state until a read-back closes it. An accepted finding carries an owner, evidence, the human owner's approval and an expiry date.

## Template

| ID | Repository | Type and severity | Evidence (safe pointer to redacted output; never a secret's value) | Triage: fix, route, owner action or accept | Owner | State | Due or expiry | Read-back that closes it (and deployed-version check where affected) |
|---|---|---|---|---|---|---|---|---|
| [ID] | [repo] | [type, severity and the one-line reason; confirmed or suspected] | [pointer] | [fix, route, owner action, accept] | [person; proposed or confirmed, and by whom] | [open, fixing, routed, fixed on default branch awaiting deployed-version check, accepted until, closed] | [date] | [rescan or named test] |

Accepted findings only:

| ID | Risk owner | Devil's advocate challenge | Approved by | Date approved | Expiry |
|---|---|---|---|---|---|
| [ID] | [person] | [result] | [human owner] | [date] | [date] |

For an accept, also: the risk owner, the devil's advocate's challenge and its result, who approved it and the date approved, and what makes it worse. For a vulnerability: the security owner's disposition and deadline, and the deployed-version check.

## Worked example (fictional company Hollowbrook)

| ID | Repository | Type and severity | Evidence | Triage | Owner | State | Due or expiry | Read-back |
|---|---|---|---|---|---|---|---|---|
| F-001 | hollowbrook-web | library vulnerability, critical (attacks on this flaw reported now, and the affected page is public); confirmed | scan run 2026-01-05, item 4 (redacted record) | route (changes an interface) | web agent, confirmed by the human owner | routed; security owner's deadline 2026-01-07 | 2026-01-07 | rescan clean and the deployed version checked |
| F-002 | hollowbrook-web | outdated library, low (no known vulnerability); confirmed | scan output, item 31 | fix | steward, proposed | fixing | next planned change | rescan clean |
| F-003 | hollowbrook-core | licence question, low (unclear terms, no known conflict); suspected | licence report | accept | human owner, confirmed | accepted until 2026-04-05 | 2026-04-05 | legal view recorded |

Accepted findings:

| ID | Risk owner | Devil's advocate challenge | Approved by | Date approved | Expiry |
|---|---|---|---|---|---|
| F-003 | core agent | held: expiry shortened from 6 to 3 months | the human owner (fictional) | 2026-01-05 | 2026-04-05 |

## Quality checklist

- [ ] No secret's value is written anywhere
- [ ] Every accept has evidence, a risk owner, the challenge, the human owner's named and dated approval and an expiry date
- [ ] A vulnerability has the security owner's disposition and deadline, and is not closed before the deployed version is checked where it is affected
- [ ] Nothing is closed without a read-back
