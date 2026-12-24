# Review

Template: REVIEW v1

## Who reviewed what

No qualified expert has reviewed this version, and no independent review of this version has been done. Version 1.1.0 changes the structure of the documents and not their rules. The 1.0.0 text was compared with version 1.1.0 rule by rule: nothing was lost outright, and six places where something was weakened or reworded are listed in the table below. The template check, validate.py, this package's own reference checks and the repository's full test suite were also run. The record of the earlier candidate's review is kept in the repository under `docs/reviews/`. It is not a review of this version.

## Findings

| Finding | Severity | What was done | Proof, and what is left |
|---|---|---|---|
| The compatibility page had dropped the exact versions of the Coding and GTM playbooks it was read against, so the reviewed versions could not be traced | Minor | Restored the exact versions, as in 1.0.0, in COMPATIBILITY.md | Text compared with 1.0.0. Nothing left |
| The risk table row C3 in the master playbook left out that sensitive read-only diagnostics may be independently scoped under approved policy, not generic writes (the sentence stood only in RECORDS_AND_CONTROLS.md) | Minor | Added the sentence to the C3 row | Text compared with 1.0.0 and RECORDS_AND_CONTROLS.md. Nothing left |
| The roles table dropped "with Legal" on the contracting owner | Minor | Restored "with Legal where terms or rights are involved" in the roles table | Text compared with 1.0.0 and human-roles.md. Nothing left |
| The devil's advocate prohibitions were reworded and narrower: "approve, execute or verify an item you challenged" and "Fix the artefact yourself" | Minor | Restored both word for word under "Also must not do here", with the other old prohibitions, and listed the mandatory challenges under "Always challenge" | Text compared with 1.0.0 and the devil's advocate template. Nothing left |
| AGENTS/README.md cited the master playbook heading "Operating model and responsibilities", which no longer exists | Minor | Now cites "Roles" | Reference checked against the headings. Nothing left |
| START_HERE said that "the text" had been reviewed without saying that this was the text of 1.0.0 | Minor | Now says the text of 1.0.0 was reviewed and names the checks version 1.1.0 has had | Text compared. Nothing left |

## Open points

The rule-by-rule comparison of the 1.0.0 text with version 1.1.0 is done, and the six findings above are closed. Central independent review remains required, owned by the maintainer who reviews the pull request, and no qualified expert has checked the content (see [KNOWN_LIMITS.md](KNOWN_LIMITS.md)).
