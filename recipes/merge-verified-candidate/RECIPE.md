# Recipe: merge an independently verified frozen commit (v0.3.0-rc.1)

| Field | Value |
|---|---|
| ID, revision, status | `merge-verified-candidate`, v0.3.0-rc.1, candidate |
| Classification | write, external, sensitive, irreversible, control, unattended, repeat, sources, waiting |
| Classified by | the recipe author |
| Checked by | missing |
| Record | missing |
| Status | draft-only |
| Owner, approver | Domain owner of the repository; merging needs their recorded written mandate. Adoption and release stay human decisions |
| Capabilities | `repo.read`, `repo.pr.update-branch`, `repo.pr.merge`, `ci.status.read` |
| Policy pins | Common architecture v0.2 section 10; [recipe contract](../recipe-contract/CONTRACT.md) v0.1 |

**First step: if Status says draft-only, prepare and show, and stop before any effect.**

**Merging follows each owner's own recorded rules.** This recipe grants no authority to merge, disclose, release or deploy. Stop here until a person has checked this classification for the adopter's setting. Do not merge until the repository's owner has recorded a written mandate, someone who did not write it has verified the frozen commit, and no reserved owner decision is open.

## Outcome

One frozen commit, verified by someone who did not write it, is merged without bypass, and the merged content is provably the content that was verified.

## When to use, and not

Use for a pull request under branch protection. Not while a reserved owner decision on it is open (caps, dates, owner time, public claims, protected controls), not for adoption or release, and not when the merge would deploy, publish or enable something consequential: use the release process for that. Without branch protection, keep every step and report the missing protection to the owner.

## Steps

1. [agent] Freeze: record the exact head SHA. From here, any new commit returns to this step.
2. [agent] Export that SHA to a clean directory (`git archive`). Run manifests, tests, validator, private-data scan and house style there. Record each exit code. Any failure: stop and report.
3. [agent] List the reserved owner decisions that touch this change, with their state. Any open one: stop here. None: say so.
4. [agent] Ask for verification of that SHA (`independent-parallel-verification`). The verifier did not write the change and is not the merger.
5. [agent, person decides any dispute] Read the verdict. It must name the same SHA and be a pass with every material finding closed. A fix makes a new head: return to step 1. No verdict: wait, chase, escalate; silence is not a pass.
6. [agent] If protection requires an up-to-date branch, update it. That is a new head: return to step 1, and have the verifier confirm the new SHA against the old one (same tree for the changed paths, and what came from the base).
7. [agent] Wait for every required check on that SHA.
8. [agent] Merge with a head guard (`--match-head-commit <sha>`), under the owner's recorded written mandate only.
9. [agent] Compare trees (acceptance evidence) and label the merge as candidate. Never say adopted or released.

## Human touchpoints

**Authority, here:** only what the repository owner's recorded written mandate grants. It covers nothing else: not other work or repositories, releasing, deploying or enabling. Reserved owner decisions are a person's. Nobody disables or bypasses protection but a person with that authority.

## Authority and limits

Exposure: the target branch of one repository, by one merge, seen by everyone who reads it, and by anything that reads the branch on a schedule. One merge per mandate use is kept by the head guard, a native control. Last point to stop: step 8. Afterwards a revert is possible, but what others have already read or copied is not undone. No bypass, force push, release, deployment, tag or protection change.

## Chain

Reads from: the pull request, its checks, the verifier's verdict. Writes to: the target branch. Hands to: everyone and everything that reads that branch, scheduled jobs included. Final reader: whatever those jobs publish to.

## Private configuration

Repository, required checks, who verifies, the mandate. Kept by the adopter.

## Inputs and provenance

The frozen SHA; the verifier's identity and verdict, read from the place they post under their own identity and not from a relayed copy; the required checks, read from the platform.

## Preflight

Show, do not assume: nothing deploys, publishes or copies from the target branch on merge, **scheduled jobs outside the repository included**; live routes in the content are off by default; the executor holds no bypass or does not use it.

## Timeout and stop

The verification request carries a due date. Past it: escalate to the owner and stay stopped. Stop on any unexpected head, failed or missing check, or open decision.

## Idempotency and reconciliation

Before any retry, read the pull request's state from the platform. Merged: go to step 9, do not merge again. Unknown: stop and ask. The head guard makes a repeat of the same merge refuse.

## Fallback

A guard refusal means someone pushed: step 1. Faulty content found later: revert by a new pull request through this recipe; never rewrite the protected branch. If it reached a running system, use that system's own stop first.

## Acceptance evidence

On the pull request, before the merge: the frozen SHA, each check with its exit code and who ran it, the verifier's verdict on that SHA, the state of reserved decisions. After it: the merge commit's tree equals the verified head's tree (`git rev-parse <merge>^{tree}` and `<head>^{tree}`); commit SHAs differ by design. For a rebase merge compare the final tree. No bypass event in the audit log. The owner accepts.

## Evidence level

SPECIFIED.

## Pitfalls

`test; git commit` or a pipeline can succeed when the test failed: gate each step on its own exit code. Read a whole command before relying on it. Merging can publish through a job that nobody listed.

## History

- v0.3 (2026-11-30): recipe contract v0.1. Independent verification now comes before the merge and gates it, and an open reserved decision stops it: v0.2 said verification "does not gate this merge", which contradicted core section 10. A branch update needs the verifier again.
- v0.2 (2026-11-29). v0.1 (2026-11-29): first version.
