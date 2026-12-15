# Routed task

Executes R04 and R05 in [ROUTES.md](../ROUTES.md). A form grants no authority.

## Purpose

The task a project receives when a finding changes behaviour, or a shared repository changes. It lives in the project's own tracker.

## Template

| Field | Value |
|---|---|
| Finding or change | [ID, link] |
| Owning project and person | [name] |
| Problem and evidence | [one paragraph and a pointer] |
| Severity and due date | [from the profile] |
| Read-back that closes it | [rescan or named test] |
| Received | [date, by whom] |
| Follow-up | [reminders sent; missed date reported to the Foreman, when] |

## Worked example (fictional company Hollowbrook)

Finding F-001 for the web project: update the authentication library, which changes how a session is stored. Severity critical, due 2026-01-07. Read-back: rescan clean and the project's session tests passing. Received 2026-01-05 by the web agent.

## Quality checklist

- [ ] It is in the project's tracker, not a second one
- [ ] The due date comes from the owner's deadlines
- [ ] A missed date reaches the Foreman the same day
