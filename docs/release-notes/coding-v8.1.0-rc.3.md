# Coding Playbook v8.1.0-rc.3: release candidate

**A release candidate for field testing. It is not a release and not certified.** It builds on 8.0.1 and leaves the pre-tool guard (`CONTROL/scripts/pretool_guard.py`) exactly as it is in 8.0.1. It contains everything in rc.1 and rc.2, sharpens seven existing rules and adds three small scripts with their tests. Scripts, tests and example settings files listed at the end: 7.

## What is new
- A rule that can block work (a guard, gate or filter) is replayed on recorded real inputs before it is switched on or changed: both versions are run over the inputs as text, nothing is executed, and every changed verdict is intended and explained or the rule is corrected. The new `CONTROL/scripts/replay_rule.py` lists the changes, masks secret-looking text and fails on a change with no reason. The recorded inputs are private and stay on the machine where they were recorded.
- A clean-up instruction names the exact path the worker made and printed, never "your scratch folder". The new `CONTROL/scripts/scratch_dir.py` makes that folder and refuses to remove the shared root, any parent of it, another worker's folder and any path it did not make. Nothing a running job needs lives in scratch.
- Test doubles for network code have a configurable delay (the suite runs them between 50 and 300 ms) and one scenario where no answer ever comes: the code must stop, report and not spin.
- Queued work records whom it belongs to; the owner is checked at the last point before the network, and the reviewer's first question is whether a rightful user could be stopped by that check.
- A stored time or value says how it is known: measured, estimated, moved, capped, or unknown. A value without a word is never "measured". New quality test T18.
- A retro proposal is built the same day or dropped with a dated reason; one that stays only "proposed" does not hold.
- "Finished work that waits for release" is counted from the commit history, not from board states: ancestry for merge commits, otherwise the merged change's own commit and a comparison of content. The new `CONTROL/scripts/waiting_for_release.py` does it read-only and compares the result with a board's list.

## What gets stricter
- A reviewer rejects a new or widened blocking rule that comes with no replay list, a changed verdict with no reason, and a new refusal of a routine harmless input.
- A test double with only instant answers, or a network test with no silent run, is a review finding. A stored value without an origin word is a finding.

## Who should take it
Take it only if you want to field-test it. If you stay on 8.0.1 and change nothing, nothing breaks. If you take it, set up the recording of real inputs for each guard you own (masked of secrets, kept private), put the exact-path line into your brief template and use `scratch_dir.py` for scratch folders.

## How to go back
Go back to 8.0.1: download `Coding-Playbook-v8.0.1.zip` from https://github.com/krystianzajac/business-os/releases/tag/coding-v8.0.1, check it against SHA-256 `e2b632c3d4dbb00126eddcb26978cc4c49633c60a0519ca8cf9cd549196fe298`, and replace the folder.

## What is not tested
None of the rules has been tried in a real project. The three scripts are tested offline on throwaway folders and repositories and on invented inputs; `replay_rule.py` has not been run on a real recording and its masking is a pattern list, not proof that no secret survives. `scratch_dir.py` stops a mistake, not a worker that deletes by hand. `waiting_for_release.py` narrows the squash and rebase cases by patch and by file, which can still list a change whose files a later change touched again. The review questions, the realistic delay in a project's own suite and the origin words are judged by a reviewer. This version has had no independent review.

## Scripts that changed
Coming from 8.0.1, also read the list of scripts in the notes of rc.1 (35 files): https://github.com/krystianzajac/business-os/blob/main/docs/release-notes/coding-v8.1.0-rc.1.md, and rc.2 (2 files): https://github.com/krystianzajac/business-os/blob/main/docs/release-notes/coding-v8.1.0-rc.2.md. rc.3 adds the six new files and changes one test:
- `CONTROL/scripts/replay_rule.py`, SHA-256 `d7b712ec6270686bde0a7c45cd740267da1aecfe1346b19f08c8c96fe39569cb` (new: replays recorded inputs through two versions of a rule as text and lists every changed verdict; it runs no input and masks secret-looking text)
- `CONTROL/scripts/scratch_dir.py`, SHA-256 `3553a2ea2877d20eadef1b1937cde5ad00db84e34a1ef0d2b28b6df504ba7e3d` (new: makes a worker's own scratch folder and removes only that printed path)
- `CONTROL/scripts/waiting_for_release.py`, SHA-256 `f5d800d2de9a4c77f16e97838197938318e054abffd9dbfd65bc64f3bf5948e0` (new: read-only list of finished work not yet live, from the commit history)
- `CONTROL/tests/test_replay_rule.py`, SHA-256 `55f06c5c0b3bb50142cd0cc53ee69daa66e349d49a490381fe3c85d9ca121f8c` (new test)
- `CONTROL/tests/test_scratch_dir.py`, SHA-256 `59e642b4c5051bf46011a94af853985827ef4a38541f726fe36c83cb0bb3c393` (new test)
- `CONTROL/tests/test_waiting_for_release.py`, SHA-256 `31160e4eb7bf8c899b72b25de8e5b976c49384ca5a3f66edfb7bdfa816f54a6c` (new test)
- `CONTROL/tests/test_v69_consistency.py`, SHA-256 `5ce5ea2967f7c5b46adc5f92ec0065107db0e34b87acce2e110c0683cf04acb7` (a test; it checks the version number)
