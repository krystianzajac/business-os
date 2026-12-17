# Estate inventory

Executes R01 and R05 in [ROUTES.md](../ROUTES.md). A form grants no authority.

## Purpose

One list of the company's repositories, who answers for each, what they depend on and who uses the shared ones.

## Template

| Repository | Owner (person and agent) | Languages | Main dependencies | Shared base? Used by | Default branch protected? | Tests? | Last seen |
|---|---|---|---|---|---|---|---|
| [name] | [named person] | [list] | [list] | [no, or the projects] | [yes, no, Unknown] | [yes, no, Unknown] | [date] |

Weekly diff: new, changed, archived, no owner.

## Worked example (fictional company Hollowbrook)

| Repository | Owner | Languages | Main dependencies | Shared base? Used by | Branch protected? | Tests? | Last seen |
|---|---|---|---|---|---|---|---|
| hollowbrook-web | Priya (fictional), web agent | TypeScript | framework, auth library | no | yes | yes | 2026-01-05 |
| hollowbrook-core | Unknown | Python | data library | yes: web, billing | Unknown | yes | 2026-01-05 |

hollowbrook-core has no owner: it is a finding, sent to the human owner the same day.

## Quality checklist

- [ ] Every repository on the host is listed
- [ ] Every row has an owner or is marked as a finding
- [ ] Unknown is written where a source could not be read
