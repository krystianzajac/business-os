# Review

Template: REVIEW v1

## Who reviewed what

No independent review of this revision has been done. It has been checked only by the structural checks and the offline model in [VALIDATION.md](VALIDATION.md). A review of an earlier draft asked for changes to its policy model. This revision was rebuilt and its model attacked by its author, who is not independent. No reviewer has seen it.

## Findings

| Finding | Severity | What was done | Proof, and what is left |
|---|---|---|---|
| In an earlier draft the gate took a bare "PASS" for the way back and the tests, tied to no file, device or revision, and checked no way back | High | The gate takes the way-back record with its file digest and revision and compares both with the approval | Offline tests for a stale, foreign, missing and self-referring way back; no independent re-review yet |
| Names were compared as typed, so an invisible character or another case gave another device, or a decider who was also the author | High | Names must be visible, normalised and unpadded; a device differing only in case is refused; decider and author are compared without case | Offline tests with names that hold something unseen |
| The file was a free label, the window had no start, a rig board was exempt, nothing watched supply or temperature, and a silent device in a batch was allowed within a percentage | High | A digest, a window with a start, no exemption, a watch that stops on a missing reading or a gap, and one silent device blocks going wider | Offline tests, including a brown-out that also silences the logger |

## Open points

Independent review; the owner's decisions in the private profile; a tool that enforces the form at the programmer; a second reading of the boundaries against the other playbooks' text; the acceptance scenarios in [VALIDATION.md](VALIDATION.md). Owner: the repository maintainers. What would close it: a recorded independent review of this candidate.
