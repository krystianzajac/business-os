# Known limits

Template: KNOWN_LIMITS v2

## What this playbook does not do

Not for use on cases about the business's own people. The agents stop, apart from urgent warnings, and the business handles the matter under its own policy. [AGENTS/README.md](AGENTS/README.md) says how.

- It is not a universal application framework, another issue tracker, a secret manager, a replacement for cloud governance, an App Store review bypass, a guaranteed 24/7 agent-hosting service or a promise that autonomous coding is risk-free.
- Unpacking it creates no independently protected CI pipeline, corporate licence, billing cap, durable supervisor, scanning subscription or distribution certificate. Automatic merge, protected deployment and the release approver are not supplied; a 24/7 restart supervisor and multi-provider failover are not supplied either.
- The supplied scripts are local tripwires and validators. They are not a semantic security reviewer, a billing collector or an operating-system boundary.
- Kimi Code is not to be used as an autonomous failover engine under its current terms, and native Claude fallback is not cross-provider failover (MASTER_PLAYBOOK.md section 9).

## What is not proven

Where this playbook lists a check as "Not run", there is no recorded result for that check on this version. It does not mean that nobody uses the playbooks.

- No live secret guard, CI secret scan, machine-wide hook, container VM clean-up, load test, failover, on-call page or hosted agent was run. The tests check the scripts and the wording ([VALIDATION.md](VALIDATION.md)).
- Whether scouting, the short rules or the reused reviewers save anything is not measured. NOT CHECKED.
- The assurance of every control beyond SPECIFIED or TESTED LOCALLY depends on each project's own installation.
- This version has had no independent review (see [REVIEW.md](REVIEW.md)).
- The guard is a best-effort tripwire. A multi-line call whose heredoc body contains punctuation, followed by a pipe in the same call, can be refused although harmless; send the file write and the command as separate calls. The refusal message does not name which rule fired; naming it is an open improvement, not made in this release.
- 8.0.1 has no independent review yet ([VALIDATION.md](VALIDATION.md)).

## What must be in place before live use

- An owner who issues the standing mandate in a protected record, and a named person for every row of "People and routes" in [AGENTS/README.md](AGENTS/README.md).
- For development and tests: the project's own secret guard and CI secret scan, proved before work starts, and a measured disk budget ([BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md)).
- Before the first protected release: protected CI with required checks, a release controller and release credentials that coding agents cannot reach, proved with a negative test ([CONTROL/RELEASE_ENFORCEMENT.md](CONTROL/RELEASE_ENFORCEMENT.md)); a billing owner with provider evidence and caps for any recurring spend; a security incident owner with scheduled monitoring of deployed versions. Without them a release stays blocked, and development goes on. An owner who has opted in to the elevated profile ([OPERATIONS/ELEVATED_MODE.md](OPERATIONS/ELEVATED_MODE.md)) keeps its own, narrower conditions.
- Only for 24/7 or unattended operation: an external scheduler and restart manager for the watchdog. Without them, say `WATCHDOG_NOT_AUTOMATED` and do not claim continuous recovery.
- For mobile work, headless signing and distribution proved on the host; for personal data, advice under UK data protection law; for on call, a named person and a back-up.

## Open proposals

- The shared recipe `weekly-retro` and its check are specified and tested offline only ([OPERATIONS/LESSONS_AND_IMPROVEMENT.md](OPERATIONS/LESSONS_AND_IMPROVEMENT.md)).
- Migration to the common contract is a separate task, owned by the repository maintainer. Its open findings (C-1 to C-4) are in the repository's compatibility matrix.
