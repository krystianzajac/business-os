# Functional spec: [outcome in a few words]

Only when the brief's spec rule says so. It derives from the confirmed brief and adds no scope. It says what the result must do, not how to build it. For software in a project that runs the Coding playbook, use that playbook's `TEMPLATES/FEATURE_SPEC.md` instead; the coding question bank maps these sections onto it.

- Spec ID and version: [brief ID]-SPEC v[n]
- Source brief: [brief ID and confirmed version]
- Why a spec: [many hands, many behaviours, someone else accepts, or it went wrong before]
- Acceptance owner: [role]

## Users and situations

[Who uses or is affected by the result, and in which situations. One line each.]

## Requirements and acceptance

Each requirement is necessary, unambiguous and checkable. Acceptance reads as given (the situation), when (the action), then (the observable result). Include a failure or edge case where one matters.

| ID | The result must | Acceptance (given, when, then) | Failure or edge case |
|---|---|---|---|
| R-01 | | | |

## Quality requirements

Only those that apply; write `N/A` for the rest, do not invent any. Examples: how fast, how available, who may see or change what, accessibility, compatibility with what exists, recovery when it fails, records to keep.

| ID | Quality | Measurable target | How it is checked |
|---|---|---|---|
| Q-01 | | | |

## Data and interfaces

[What information goes in and out, from and to which systems or people. Personal or confidential data named as such.]

## Out of scope

[Copied from the brief's scope out, plus anything this spec explicitly leaves for later.]

## Open questions and assumptions

| Item | Marked | Who resolves | By when |
|---|---|---|---|
| | ASSUMPTION or UNKNOWN | | |

## Trace

| Requirement | Brief done-when check it serves | Where it is built (task) | Evidence of acceptance |
|---|---|---|---|
| R-01 | | | |
