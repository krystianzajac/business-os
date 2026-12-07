# Stops and approval gates - core module, common architecture v0.1.2 (proposed)

Status: shared rules for every department's agents; not an installed runtime or grant of authority. They add to `COMMON_ARCHITECTURE.md` v0.1 and change nothing in it. From adopter feedback.

## 1. A blocked path is a reported stop

When a path is blocked (a connector is missing, a limit is reached, a sign-in or bot check appears, a guard refuses a command), stop the affected action and record the block. Never reach the same effect by a quieter route: no unofficial endpoint, saved session, renamed or split command, or substitute tool. Report what was blocked and why, and continue other safe work. The only ways forward are official access, an approved alternative or a human doing it.

## 2. Approval gates are separate

Wording and risk review, publishing, and sending or spending are separate gates. Review of wording is never authority to act. Each approval request names exactly one gate, and a yes on one gate never carries over to another: approval to publish is not approval to send or spend.

## Compatibility and migration

- Additive. `COMMON_ARCHITECTURE.md` and its copies are unchanged; GTM v1.2 and the design kit v1.0 need nothing. No released package changes.
- Candidates keep their v0.2 candidate pin. To adopt this module, a candidate's own reviewed change adds it as a separate pin, reads it at start and keeps any stricter local rule. Rollback removes only that pin.

Evidence level: SPECIFIED.
