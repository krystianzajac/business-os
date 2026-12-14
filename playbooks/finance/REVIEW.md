# Review

Template: REVIEW v1

## Who reviewed what

No independent review of this version has been done. Codex, an AI reviewer from another vendor, reviewed the text of 1.0.0 while it was being prepared (13 December 2026, on the release commit named in [VALIDATION.md](VALIDATION.md)). It asked for changes to some wording and they were made. That reviewer was independent of the author as a tool, not as a qualified person, and it did not review this version. This version changes the structure of the documents and not their rules. On 14 December 2026, second readers, who were not the author, compared the 1.0.0 text with this version and found nothing lost outright. Their findings are in the table below. They are readers working from the two texts and are not a qualified expert. [VALIDATION.md](VALIDATION.md) records that the adversarial review of the earlier candidate was an author-led design pass and that the independent reviewer was blocked pending central review.

## Findings

| Finding | Severity | What was done | Proof, and what is left |
|---|---|---|---|
| The "Not met" table on the first page had no separator row, so it did not display as a table | Minor | The separator row is added. Every condition is kept word for word | The table now displays. The preservation check finds every condition |
| In VALIDATION.md, case A09 had part of its situation in the "Required result" column | Minor | The whole old situation text is back in the "Situation" column, and the result is in its own column | Read against the 1.0.0 text. Nothing left |
| In MASTER_PLAYBOOK.md, sentences of the measures and of the roles table were split across cells | Minor | Each sentence is whole again and each cell reads on its own | Read against the 1.0.0 text. Nothing left |
| The version numbers of the Coding and GTM playbooks were dropped from UPSTREAM.md and WHY_THIS_PLAYBOOK_EXISTS.md, which lost the record of which version was reviewed | Minor | The version names are restored in UPSTREAM.md, where the checker allows them | Left: WHY_THIS_PLAYBOOK_EXISTS.md keeps names without versions, as the templates require |
| The devil's advocate's old prohibitions were shortened ("approve, execute or verify the same item you challenged" and "fix the artefact yourself") | Material | Every old prohibition is back word for word under "Also must not do here", each with its rule, and the cases that must always be challenged are listed | Read against the 1.0.0 file. Nothing left |
| AGENTS/README.md cited the heading "Architecture and roles", which no longer exists | Minor | It now cites "Roles" | Every heading cited from the agent files exists |
| The first page said Codex reviewed "the previous release" without saying which version, and did not say what checked the restructuring | Minor | It now says Codex reviewed the text of 1.0.0, and names the checks run on this restructuring | Read on the first page. Nothing left |
| The forms folder README still called the forms "templates" | Minor | The introduction now says "forms" | Left: the individual forms still use the word "template" in their own text |

## Open points

The independent review that [VALIDATION.md](VALIDATION.md) records as blocked is still open, and no qualified expert has checked the content (see [KNOWN_LIMITS.md](KNOWN_LIMITS.md)). The owner of these points is the maintainer who reviews the pull request. It closes when an independent reviewer has reviewed this version.
