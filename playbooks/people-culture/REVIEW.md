# Review

Template: REVIEW v1

## Who reviewed what

Codex, an AI reviewer from another vendor, reviewed the text of 1.0.0 while it was being prepared (13 December 2026, on the release commit named in [VALIDATION.md](VALIDATION.md)). It asked for changes to some wording and they were made. The reviewer was independent of the author as a tool, not as a qualified person. Codex has not reviewed this version.

On 14 December 2026, second readers who were not the author compared the 1.0.0 text with this version. They found nothing lost outright. Their findings are in the table below, with the severity as rated by the author. This version has also had the template check, validate.py, the package's own reference checks and the repository's full test suite (14 December 2026). The author's own review of the earlier candidate is kept in the repository under `docs/reviews/`. It is not a review of this version.

## Findings

| Finding | Severity | What was done | Proof, and what is left |
|---|---|---|---|
| The first-hour list "Before the first live action (not needed for read-only work)" lost its read-only carve-out | Minor | The carve-out is restored in a line under "Before any route leaves SHADOW" | Text only. Left: nothing |
| DEPLOYMENT said a change of role, system or provider means qualifying again "(rule 10)", but rule 10 covers only reassignment | Minor | The claim is narrowed to rule 10's reach, and the wider requirement is stated as coming from the shared template | Text only. Left: nothing |
| The devil's advocate had two owners of the same step: the retained text said the owner records each finding, and the handover said the Lead did | Material | The handover names the owner of the item as the one who records the outcome, with the Lead told through the board | Text only. Left: nothing |
| The devil's advocate description and "where warranted" rule hid the 1.0.0 duty to challenge material recommendations (MASTER_PLAYBOOK, R03) | Material | A new "Always challenge" section lists the mandatory cases with their rules | Text only. Left: nothing |
| The limit "must not read sensitive case content unless assigned" sat beside a "read any work" permission | Material | The limit is under "Also must not do here", with every other 1.0.0 prohibition, and the permission excludes it | Text only. Left: nothing |
| Rule 17 said it "adds no other limit", but it adds a stop duty and a "human" qualifier, and the change log said no rule was reworded | Material | The rule's last sentence now says it is new and stricter, and the change log says so | Text only. Left: nothing |
| The stop rule for cases about the business's own people conflicted with R07 (agents keep a restricted case record) and rule 17 | Material | R07 and rule 17 now follow the shared text: an agent keeps a case record a route assigns and nothing more, and urgent warnings still go out | Text only. Not tried with a real case. Left: a qualified adviser should read the combined rule |
| The role file template's word range is exceeded by some files | Minor | Not changed: the template now treats the range as a guide only | Left: nothing |

## Open points

A review of this version by an independent reviewer such as Codex. It is owned by the maintainer who reviews the pull request. A qualified expert has also not checked the content (see [KNOWN_LIMITS.md](KNOWN_LIMITS.md)).
