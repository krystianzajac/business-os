# Review

Template: REVIEW v1

## Who reviewed what

No independent review of this revision has been done. It has been checked only by the structural checks and the offline model in [VALIDATION.md](VALIDATION.md). A review of an earlier draft asked for changes to its policy model. This revision was rebuilt and its model attacked by its author, who is not independent. No reviewer has seen it.

## Findings

| Finding | Severity | What was done | Proof, and what is left |
|---|---|---|---|
| An earlier draft's gate took a bare "PASS" tied to no file, device or revision, compared names as typed, named the file by a free label, gave the window no start, exempted rig boards, watched no supply or temperature, and allowed silent devices within a percentage | High | The gate compares the verifier's records, digests, normalised names, a full window, the readings and one silent device blocks going wider | Offline tests for each; no independent re-review yet |
| A review of the first candidate found: the first recovery test, a write, had no approval of its own; supervision did not follow the named bench person; the monitoring gap came from the caller and no reading had to fall inside the write; field updates needed IT only for a customer; one clean unit was read as more than that unit; and the bench test of the new file itself was not required | High | Each is now a field of the approval and a refusal in the model | Offline tests for each; no independent re-review yet |

## Open points

Independent review of the rules, routes, forms and model; an independent reading of the comparison with the shared contract; the owner's decisions in the private profile; a tool that enforces the form at the programmer; a second reading of the boundaries against the other playbooks' text; the acceptance scenarios in [VALIDATION.md](VALIDATION.md). Owner: the repository maintainers. What would close it: a recorded independent review of this version.
