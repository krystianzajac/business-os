# Review

Template: REVIEW v1

## Who reviewed what

No independent review of this revision has been done. It has been checked only by the structural checks and the offline model in [VALIDATION.md](VALIDATION.md). A finding recorded against an earlier draft of this package is listed below, with what was done about it. No reviewer has seen this revision.

## Findings

| Finding | Severity | What was done | Proof, and what is left |
|---|---|---|---|
| A backlog score could come out as a number that is not finite, even though every input was finite (a very large reach times gain, or a very small effort) | Medium | The score is refused when the result is not finite or the calculation overflows | Offline tests for large, tiny and very large integer inputs in [policy_model.py](policy_model.py); no independent re-review yet |

## Open points

Independent review of the rules, routes and forms; an independent reading of the comparison with the shared contract; the owner's decisions in the private profile; a second reading of the four boundaries against the other playbooks' own text; the first acceptance scenarios in [VALIDATION.md](VALIDATION.md). Owner: the repository maintainers. What would close it: a recorded independent review of this version.
