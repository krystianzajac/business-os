# Coding Playbook v8.1.0-rc.2: release candidate

**A release candidate for field testing. It is not a release and not certified.** It builds on 8.0.1 and leaves the pre-tool guard (`CONTROL/scripts/pretool_guard.py`) exactly as it is in 8.0.1. It contains everything in rc.1 and sharpens seven existing rules. No script changed; one test was added. Scripts, tests and example settings files listed at the end: 2.

## What is new
- One limit on running agents, set by each team from its model's usage limit and its machine. It counts builders, reviewers, verifiers, scouts, the devil's advocate and any helper a helper starts. Only the lead starts or wakes an agent, and only below the limit, with one exception: the scheduled patrol of the Devil's Advocate has one reserved place, which the scheduler fills without asking the lead and the lead cannot refuse, delay or use up. The starting figure of two or three writers is gone: each team sets and records its own limit, and until it has done so the limit is three running agents, reviewers and verifiers included.
- Every money figure in a report names its source and its kind: measured, estimated, limit or requested. A limit or a request is never reported as spend, and a figure that could not be read is "not read", never zero.
- A gate is tested with the inputs in each form the CI platform gives them: an output nobody set is an empty string in an `env` line and absent when the whole object is read. Missing, empty and absent are three spellings of "unknown", and the gate fails on each, for every input. The new test `CONTROL/tests/test_ci_gate_example.py` runs both example gates that way.
- A required job that cannot do its real step (missing configuration, secret or access) fails; "skipped" is allowed only for a truly optional step and is never counted as a pass. Monitors and backup reports read the step that does the work, not the job's colour. "Verified" names the full commit and what ran on it.
- A correction of a correction gets the same look in the real interface, and test doubles answer after a realistic delay, with one test of a second press before the answer arrives.
- A release tied to a date is rehearsed with the clock set to that day and across the nightly boundary, in test containers only.
- A merge plan of dependent bundles either passes every gate check at each intermediate state or merges the tested end state directly.

## What gets stricter
- A reviewer rejects a green required job that did not do its real step, a "verified" that names only the nearest tests, and "the budget is used up" when only a limit or a request is cited.
- A test double with an instant answer in a flow that confirms, saves, sends or pays is a review finding.

## Who should take it
Take it only if you want to field-test it. If you stay on 8.0.1 and change nothing, nothing breaks. If you take it, set the limit on running agents in your setup record, add the one brief line to your brief template, and check that each required job in your workflows fails when its configuration is missing.

## How to go back
Go back to 8.0.1: download `Coding-Playbook-v8.0.1.zip` from https://github.com/krystianzajac/business-os/releases/tag/coding-v8.0.1, check it against SHA-256 `e2b632c3d4dbb00126eddcb26978cc4c49633c60a0519ca8cf9cd549196fe298`, and replace the folder.

## What is not tested
None of the rules has been tried in a real project. The new test checks the wording and runs the two steps of the example gate in a shell, one reading its inputs from `env` and one reading the whole `needs` object; it does not show how GitHub hands over an unset output. The limit on running agents, the kinds of money figure, the realistic delay, the rehearsal with a shifted clock and the merge plan are judged by the lead or a reviewer. This version has had no independent review.

## Scripts that changed
Coming from 8.0.1, also read the list of scripts in the notes of rc.1 (35 files): https://github.com/krystianzajac/business-os/blob/main/docs/release-notes/coding-v8.1.0-rc.1.md. rc.2 adds only the two below.

No script changed in rc.2. Everything else that changed in the package is text, listed in its `CHANGELOG.md`.
- `CONTROL/tests/test_ci_gate_example.py`, SHA-256 `37cc3a0ef39bca4bbf470f50a499b2f287b79fe327062b77a43a5dd6a365847b` (new: runs the two example gates of `OPERATIONS/GITHUB.md` in `/bin/bash` with made-up inputs; it needs `jq`)
- `CONTROL/tests/test_v69_consistency.py`, SHA-256 `526a93c33652710453a38644ab70b833d819e0ec7bbb0fe8ba2e47b0343f1d1b` (a test; it checks the version number)
