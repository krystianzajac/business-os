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
| Security owner's decision | [for a vulnerability: who, date, severity and deadline; or "none set"] |
| Severity and due date | [for a vulnerability, the security owner's; the profile's only where the security owner set none; for other findings, the profile's] |
| Read-back that closes it | [rescan or named test] |
| Received | [date, by whom] |
| Follow-up | [reminders sent; missed date reported to the Foreman, when] |

## Worked example (fictional company Hollowbrook)

Finding F-001 for the web project: update the authentication library, which changes how a session is stored. The security owner (fictional) decided on 2026-01-05: critical, due 2026-01-07. Read-back: rescan clean, the project's session tests passing and the web project's release record showing a deployed version that is no longer affected (the finding stays open until that check succeeds). Received 2026-01-05 by the web agent.

## Quality checklist

- [ ] It is in the project's tracker, not a second one
- [ ] For a vulnerability the due date is the security owner's; the profile's deadline is used only where the security owner set none
- [ ] A vulnerability that affects a deployed version is not closed before the release record is checked
- [ ] A missed date reaches the Foreman the same day
