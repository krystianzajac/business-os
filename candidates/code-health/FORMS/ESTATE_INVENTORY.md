# Estate inventory

Executes R01 and R05 in [ROUTES.md](../ROUTES.md). A form grants no authority.

## Purpose

One list of the company's repositories, who answers for each, what they depend on and who uses the shared ones.

## Template

| Repository | Owner (person and agent) | Languages | Main dependencies | Shared base? Used by | Default branch protected? Required checks and their source app; secret scan among them? | Tests? | Last seen |
|---|---|---|---|---|---|---|---|
| [name] | [named person] | [list] | [list] | [no, or the projects] | [yes, no, Unknown; list with source apps; yes, no] | [yes, no, Unknown] | [date] |

Weekly diff: new, changed, archived, no owner.

## Worked example (fictional company Hollowbrook)

| Repository | Owner | Languages | Main dependencies | Shared base? Used by | Branch protected? Required checks; secret scan? | Tests? | Last seen |
|---|---|---|---|---|---|---|---|
| hollowbrook-web | Priya (fictional), web agent | TypeScript | framework, auth library | no | yes: `build`, `test` (Actions app); no | yes | 2026-01-05 |
| hollowbrook-core | Unknown | Python | data library | yes: web, billing | Unknown; Unknown | yes | 2026-01-05 |

hollowbrook-core has no owner: it is a finding, sent to the human owner the same day.

## Quality checklist

- [ ] Every repository in the owner's scope is listed, and the required checks and their source apps are listed, not only "protected"
- [ ] Every row has an owner or is marked as a finding
- [ ] Unknown is written where a source could not be read
