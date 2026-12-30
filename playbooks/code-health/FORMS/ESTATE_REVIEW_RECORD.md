# Estate review record

Executes R07 in [ROUTES.md](../ROUTES.md). A form grants no authority.

## Purpose

The deep review of one repository, with its challenge, so that nobody acts on an unchallenged finding.

## Template

| Field | Value |
|---|---|
| Repository and commit read | [repo, full commit] |
| What was read | [files, tests, build, ownership] |
| Findings | [ID, evidence, severity, the question the owner must answer], or "no material finding" |
| Status | UNCHALLENGED until the devil's advocate answers |
| Challenge: reviewer's model and the challenger's model | [two different models] |
| Challenge result | [held, failed, unclear, with reasons] |
| Proposed debt items | [IDs] |

## Worked example (fictional company Hollowbrook)

hollowbrook-core, commit as read. Finding: no tests cover the date handling used by two projects (evidence: coverage report). Challenge by another model: held; severity lowered from high to medium because both users have their own tests. Proposed debt item D-001.

## Quality checklist

- [ ] The two models are different and named
- [ ] Nothing was routed from an UNCHALLENGED record
- [ ] Unclear findings went back with a named question
