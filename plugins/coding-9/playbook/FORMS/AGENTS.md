# [Project name] - agent operating instructions

**Purpose:** [one-sentence product, users and expected value]. Keep this file concise, accurate and company-owned. Fill the placeholders, remove irrelevant sections and never store credentials here.

## Ownership and authority

- **Accountable organisation/repository:** [legal entity and repo URL]
- **Route:** [NEW_SOFT / EXISTING_SOFT / CONFIG_AS_CODE]
- **Source of truth:** [product requirements] | [existing task/incident board] | [protected mandate reference]
- **Authorised infrastructure and spend:** [project capability inventory link] | [protected spending policy reference]
- **Boundary:** do not use another company's repositories, data, account or licence without documented permission.

## Stack and pinned dependencies

- **Languages/frameworks:** [versions and project rationale; new mobile defaults to Flutter/Dart]
- **Backend/data:** [schema/contract source, migration policy, environment separation]
- **Runtime/package manager:** [exact supported versions and lockfile]
- **Shared packages:** [approved source, licence and pinned tag/SHA; update deliberately]
- **Hosting/release targets:** [staging/prod identifiers, protected deployment controller, no credentials]

## Commands (replace every placeholder before declaring ready)

| Action | Command |
|---|---|
| Install | `[exact reproducible command]` |
| Start local app | `[command]` |
| Build | `[command]` |
| Lint / typecheck / analyse | `[command]` |
| **One test** | `[fast targeted command]` |
| Affected tests and every source-guard test (run locally) | `[command]` |
| Full suite (run in CI; a release needs it on the exact commit) | `[command and trusted CI check name]` |
| Format | `[command]` |
| Security checks on PR | `[actual commands and required CI job names]` |
| Check newly disclosed vulnerabilities in deployed versions | `[scheduler/collector or provider alert reference]` |
| Staging smoke / release read-back | `[safe command or runbook reference]` |
| Safe database restore drill, if applicable | `[runbook reference]` |

## Code map and conventions

- **Entry points:** [up to 5 relevant paths]
- **Testing locations and fixtures:** [paths]
- **Style/architecture:** [only specific, enforceable rules]
- **Known gotchas:** [real pitfalls, no generic essays]
- **Security profile:** [threat model, protected scanner policy, vulnerability alerts and contact; references only]
- **Change discipline:** one logical change per commit; preserve existing behaviour unless accepted requirements say otherwise; do not silently rewrite tests or criteria to make faulty code pass.

## Hard boundaries

- No secrets in code, logs, screenshots or commits. No production credentials in the coding identity.
- Never bypass protected CI, release, security, spending or owner-access controls. Required scanner failure or stale vulnerability feed is not a PASS. Local hooks are not authority.
- Do not use the owner's personal tokens or add dependencies/services that expand scope or metered spend without a valid existing mandate.
- Use the agreed workflow: implementer writes, lead coordinates, permanent proactive DA challenges, fresh independent verification at a frozen revision, protected release controls decide deployment.
- Do not create a second task tracker. Store useful lessons in the existing incident/task board (or one project `LESSONS.md`) following the installed playbook's `OPERATIONS/LESSONS_AND_IMPROVEMENT.md`.

## Traceable acceptance

For a material feature, tag automated scenario names with `[SPEC <feature-ID> AS-<n>]` and show the independent verifier exactly which scenarios ran. Do not force tags or a new spec file for a narrow bug fix. The spec's accepted behaviour is fixed before the DA challenges its plan and is only changed through the original authorised source.

## Data handling and authority

Use only the approved data classification and provider/subprocessor routes. Never commit or disclose customer, employee, confidential company or signing data. Do not send external messages or expand spend, permissions or production scope without existing authority. Local `CLAUDE.md` or `AGENTS.md` is not an authenticated approval.

## Definition of done

Original acceptance and negative cases verified, appropriate independent DA/reviewer evidence at exact commit/tree, required tests and protected CI actually passing, deployed revision and smoke/read-back proven when claimed, costs within envelope, existing board and any material lessons updated. If a control is missing, label it `NOT ENFORCED`, not `PASS`.
