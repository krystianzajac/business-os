# Review

Template: REVIEW v1

## Who reviewed what

No independent review of this version has been done, and no qualified expert has checked the content. Version 1.1.0 changes the structure of the documents and not their rules. The 1.0.0 text was compared with version 1.1.0 sentence by sentence and cell by cell, and nothing was lost outright; the findings of that comparison are in the table below. That comparison is not an independent review and not a qualified expert's check. [VALIDATION.md](VALIDATION.md) records that the independent review of the earlier candidate was blocked pending central review.

## Findings

| Finding | Severity | What was done | Proof, and what is left |
|---|---|---|---|
| The "Not met" table on the first page had no separator row, so it did not display as a table | Minor | The separator row is added. Every condition is kept word for word | The table now displays. The preservation check finds every condition |
| In VALIDATION.md, case A09 had part of its situation in the "Required result" column | Minor | The whole old situation text is back in the "Situation" column, and the result is in its own column | Read against the 1.0.0 text. Nothing left |
| In MASTER_PLAYBOOK.md, sentences of the measures and of the roles table were split across cells | Minor | Each sentence is whole again and each cell reads on its own | Read against the 1.0.0 text. Nothing left |
| The version numbers of the Coding and GTM playbooks were dropped from UPSTREAM.md and WHY_THIS_PLAYBOOK_EXISTS.md, which lost the record of which version was relied on | Minor | The version names are restored in UPSTREAM.md, where the checker allows them | Left: WHY_THIS_PLAYBOOK_EXISTS.md keeps names without versions, as the templates require |
| The devil's advocate's old prohibitions were shortened ("approve, execute or verify the same item you challenged" and "fix the artefact yourself") | Material | Every old prohibition is back word for word under "Also must not do here", each with its rule, and the cases that must always be challenged are listed | Read against the 1.0.0 file. Nothing left |
| AGENTS/README.md cited the heading "Architecture and roles", which no longer exists | Minor | It now cites "Roles" | Every heading cited from the agent files exists |
| The first page did not say what checked the restructuring | Minor | It now names the checks run on the restructuring of version 1.1.0 | Read on the first page. Nothing left |
| The forms folder README still called the forms "templates" | Minor | The introduction now says "forms" | Left: the individual forms still use the word "template" in their own text |

## Open points

The independent review that [VALIDATION.md](VALIDATION.md) records as blocked is still open, and no qualified expert has checked the content (see [KNOWN_LIMITS.md](KNOWN_LIMITS.md)). The owner of these points is the maintainer who reviews the pull request. It closes when an independent reviewer has reviewed this version.
