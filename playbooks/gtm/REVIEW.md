# Review

Template: REVIEW v1

## Who reviewed what

This version, 4.0.0, has had no independent review. A review by Codex, an AI reviewer from another vendor, is requested on its pull request; when it is done, it is written here with the revision it read. Codex is an AI reviewer: its review is not the independent human review that [KNOWN_LIMITS.md](KNOWN_LIMITS.md) says the playbook needs, and nobody independent of the author has checked the content.

The version before it, 3.0.0, was reviewed by Codex in two rounds on its pull request. Round 1 requested changes, which were made. Round 2 failed on three precise points; the fixes were made and checked by the maintainer, not by a second Codex round. Neither round was by a person independent of the author.

## Findings

| Finding | Severity | What was done | Proof, and what is left |
|---|---|---|---|
| Upgrade section of 3.0.0 missed duties (inactivity window, publish-screen extras, variant exhaustion, promotion plan, steps to a fix); START_HERE linked the ZIP guide to 2.0.0 | Medium | Duties added to the upgrade section; link moved to the tag of the version | Text only; checked by reading and the template check |
| Weekly checks passed when a row was repeated; a second complaints row passed; a quote matched inside a longer word; a review follow-up date past the end of the wait; plan row 4 invited unproven claims; the advertising brake paused on a future date | High | Distinct row ids, one row per control, whole-word quotes with their sentence, a capped next-check date, approved claims only, no automatic pause on a future date | A negative test for each; the full test suite |
| A control label with a different spelling passed as a second row; a quote could sit in a fragment of a sentence | High | Labels normalised before comparing, unknown labels refused; the sentence must be one whole sentence of the saved text | A negative test for each; the full test suite |
| The checker cannot tell whether a whole sentence says the opposite, for example with a "not" | Limit | Written in FORMS/OUTBOUND_SEQUENCES.md: a person reads each sentence before a prospect counts as met | Accepted limit |

## Open points

- The independent review of 4.0.0 has not happened: Codex review requested; owner: the maintainer.
- No independent human has reviewed the playbook or checked it against live work: NOT RUN; owner: the owner who adopts it, who must name an independent reviewer.
- The weekly retro rule and recipe are proposed separately (see [KNOWN_LIMITS.md](KNOWN_LIMITS.md)).
