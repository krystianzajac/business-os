# Review

Template: REVIEW v1

## Who reviewed what

Codex, an AI reviewer from another vendor, reviewed the text of 1.0.0 while it was being prepared (13 December 2026, on the release commit named in [VALIDATION.md](VALIDATION.md)). It asked for changes to some wording and they were made. The reviewer was independent of the author as a tool, not as a qualified person. The author's own review of the earlier candidate is kept in the repository under `docs/reviews/`. It is not a review of this version.

On 14 December 2026 second readers, who were not the author, compared the 1.0.0 text with this version, sentence by sentence and cell by cell, and read the changed files by hand. They found nothing lost outright. They found some things weakened and some template wording that clashed with this playbook's rules; those findings are in the table. No independent reviewer has reviewed this version as a whole, and no qualified expert has checked the content.

## Findings

| Finding | Severity | What was done | Proof, and what is left |
|---|---|---|---|
| The devil's advocate no longer barred "challenge your own drafts or a revision you verified" | Material | The prohibition is back, word for word, under "Also must not do here" in AGENTS/devils-advocate.md | Present in that file. Nothing left |
| "Downgrade a finding because the Lead disagrees" became the narrower "drop a serious concern because someone senior disagrees" | Material | The old prohibition is back under "Also must not do here"; the shared one stays beside it | Present in that file. Nothing left |
| "Let style preference block work (advisory only)" and "edit the artefact or any record" were not in the new devil's advocate file | Material | Both are back under "Also must not do here" | Present in that file. Nothing left |
| "Hold a blocking finding open until dispositioned" survived only for the six listed examples | Material | It is now stated for every blocking finding, in the finding record paragraph under "Read at start" | Present in that file. Nothing left |
| "Challenge at least: NEW_OR_CHANGED and CONSEQUENTIAL charters and change requests; first plan of each project; any closure with partial delivery; a weekly sample" sat beside the shared line "challenge only where it is warranted" | Material | Moved to the new "Always challenge" section, with the rules that require it | Present in that file. The shared default for everything else is unchanged |
| The handover of findings (to the Lead, with next owner and due date per finding) sat in Escalation and clashed with the shared Handover section | Material | Handover now names the Lead as the role that records the outcome, and the next owner (the author) and a due date for each finding | Present in that file. Nothing left |
| Route PM02 said "the table above", and no table exists there now | Advisory | It points to the trigger and work text above it | Corrected in ROUTES.md |
| The CHANGELOG said "nine conditions" on the first page, and there are fourteen | Advisory | Corrected to fourteen; the 1.0.0 entries are not rewritten | Corrected in CHANGELOG.md |

## Open points

A qualified expert has not checked the content, and a manual disclosure review is still pending (see [KNOWN_LIMITS.md](KNOWN_LIMITS.md)). No independent reviewer has reviewed this version as a whole. The maintainer who reviews the pull request owns that, and it closes when such a review is recorded here.
