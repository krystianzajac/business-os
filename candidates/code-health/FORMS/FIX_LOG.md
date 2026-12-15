# Fix log

Executes R03 in [ROUTES.md](../ROUTES.md). A form grants no authority.

## Purpose

One entry for each fix-lane pull request, so that a reviewer, an owner and a later reader can see exactly what was changed and checked.

## Template

| Finding | Repository and pull request | Frozen commit | Change (one line) | Tests unchanged and passing? | Fix reviewer and result | Merged by and when | Read-back |
|---|---|---|---|---|---|---|---|
| [ID] | [repo, link] | [full commit] | [what] | [yes, no] | [reviewer, PASS or FAIL] | [merger: a person, the owning project or the separate merger identity of R03; never the steward, and date] | [rescan result] |

## Worked example (fictional company Hollowbrook)

| Finding | Repository and pull request | Frozen commit | Change | Tests unchanged? | Fix reviewer | Merged by | Read-back |
|---|---|---|---|---|---|---|---|
| F-002 | hollowbrook-web, pull request 14 | (the full commit) | patch update of one library | yes | reviewer agent, PASS | Priya, 2026-01-08 | rescan clean 2026-01-12 |

## Quality checklist

- [ ] One change per pull request
- [ ] The merger is not the steward
- [ ] The review is on the commit that was merged
- [ ] Any repair has a new review
