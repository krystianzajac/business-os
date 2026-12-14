# Review

Template: REVIEW v1

## Who reviewed what

No independent review of this version has been done. Codex, an AI reviewer from another vendor, reviewed the content, disclosure and licensing of the previous release while it was being prepared (13 December 2026, on the release commit named in [VALIDATION.md](VALIDATION.md)). It asked for changes to some wording and they were made. The reviewer was independent of the author as a tool, not as a qualified person. This version changes the structure of the documents and not their rules. On 14 December 2026, second readers, not the author, compared the 1.0.0 text with this version. They found nothing lost outright; what they found weakened or unreconciled is in the table below. The second readers were AI agents, and their comparison is not an independent review by a qualified person. The author's own review of the earlier candidate is kept in the repository under `docs/reviews/`. It is not a review of this version.

## Findings

| Finding | Severity | What was done | Proof, and what is left |
|---|---|---|---|
| A second reader found that the devil's advocate wording "explicit no material findings with what you checked" had become "which revision was read" (14 December 2026) | Minor | The 1.0.0 wording is back in the reading list of the devil's advocate file, next to the revision to be named | Restored in this version; no rule left open |
| A second reader found that the project management row of CONTROL_AND_INTERFACES.md had lost "against the last approved baseline" and "owns resource exception", and the Finance row had lost "approval separate" | Minor | All three phrases are restored from RECORDS.md and the 1.0.0 text | Restored in this version; no rule left open |
| The devil's advocate file of the first 1.1.0 text did not list all the old prohibitions (found while checking this version) | Minor | They are listed under "Also must not do here", with the cases that must always be challenged | Restored in this version; no rule left open |
| A second reader found a leftover row "DA (earlier wording, kept)" and a second devil's advocate row in the MASTER_PLAYBOOK.md roles table | Minor, untidy | One devil's advocate row is left; the old wording of the role moved into the small-team paragraph | Done in this version |
| A second reader found that proposal 5 in UPSTREAM.md had lost the version numbers of the GTM and Coding playbooks | Minor | The version numbers are restored in UPSTREAM.md | Restored in this version |
| A second reader found that the stop rule for cases about the business's own people could override urgent routes, and kept an exception only for danger to a person | Material | The stop rule now lets an urgent warning through for danger to a person, a statutory or legal deadline, a security or cyber exposure, a legal hold and a payroll cut-off, and lets an agent keep a case record that a route assigns, and nothing more | Fixed text of the common template; not tested with an agent (NOT RUN) |
| Wording changes asked for in the review of the previous release | Not recorded | Made before that release | The comparison of old and new text for this version is the open point below |
| Check P37 and the equipment register status formula disagreed on a last check recorded as Unknown (13 December 2026) | Not recorded | P37 now treats it as out of use, the same as the status formula. No rule or form changed | P37 passes in `node reference_checks.js`, run again on 14 December 2026. No independent reviewer has looked at it |
| The label of check P39 in [VALIDATION.md](VALIDATION.md) differs from the label that `node reference_checks.js` prints for it (found while preparing this version) | Not rated | Not changed. The line in VALIDATION.md is kept word for word, and the reference checks are not edited in this refresh | Open: the owner of this playbook decides which label stands |

## Open points

The second readers' comparison is done (above), but it was not by a qualified person, and the maintainer who reviews the pull request may repeat it. The label of check P39 (above) is also open. A qualified expert has not checked the content, and an independent disclosure review is still pending (see [KNOWN_LIMITS.md](KNOWN_LIMITS.md)).
