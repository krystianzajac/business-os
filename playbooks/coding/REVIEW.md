# Review

Template: REVIEW v1

## Who reviewed what

Reviewed: coding 8.0.1-rc.1

No independent review of this version has been done. This version changes one script, the guard `CONTROL/scripts/pretool_guard.py`, and its tests (see the change log); it removes and weakens no rule. The findings below are those of the 8.0.0 review of the structure change, and are kept as they were. 8.0.0 changed the structure of the documents and adds the duties listed in the change log; it removes and weakens no rule. The 7.0.0 text was compared with this version sentence by sentence by its author, who also wrote the move; that is not an independent review. The findings of that comparison are in the table below. Rejected points are kept.

## Findings

| Finding | Severity | What was done | Proof, and what is left |
|---|---|---|---|
| The lead's role file had no front matter, and no role file had the template's fixed `Model:` line | Minor | Front matter added to the lead's file and the fixed line added to every role file, in the body, with no `model` key (templates v4) | The template check passes; the repository's model-choice tests accept the fixed line |
| The devil's advocate's `###` sections and its own description do not fit the shared definition | Minor | The sections became bold lead-ins inside "Always challenge" and "Also must not do here", and the old one-line description is replaced by the shared one | Read against 7.0.0. Left: the file's front matter name is now `coding-devils-advocate` (the template requires it) |
| Tests named headings that the templates rename | Minor | The tests name the new headings and keep their assertions | The repository tests and the package tests pass |
| The first-hour decisions are renumbered 2 to 11 | Minor | Question 1 is the shared one; the old questions follow in order | Read against 7.0.0. Nothing cites the old numbers |

## Open points

The independent review of this version is still open, and no qualified expert has checked the content. The owner of this point is the maintainer who reviews the pull request. It closes when an independent reviewer has reviewed this version.
