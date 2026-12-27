# Coding Playbook v8.1.0-rc.3: release candidate

**A release candidate for field testing. It is not a release and not certified.** It builds on 8.0.1 and leaves the pre-tool guard (`CONTROL/scripts/pretool_guard.py`) exactly as it is in 8.0.1. It contains everything in rc.1 and rc.2, sharpens seven existing rules and adds three small scripts with their tests. Scripts, tests and example settings files listed at the end: 7.

## What is new
- A rule that can block work (a guard, gate or filter) is replayed on recorded real inputs before it is switched on or changed: both versions are run over the inputs as text, nothing is executed, and every changed verdict is intended and explained or the rule is corrected. The new `CONTROL/scripts/replay_rule.py` lists the changes by line number, id and verdict only (no recorded text, so the report can be attached) and fails on a change with no reason that fits that input and those two verdicts. The recorded inputs are private and stay on the machine where they were recorded.
- A clean-up instruction names the exact path the lead made for the worker and put into its brief, never "your scratch folder". The new `CONTROL/scripts/scratch_dir.py` refuses to remove the shared root, any parent of it, another worker's folder and any path it did not make, and removes only the folder it checked, also if the folder is swapped meanwhile. Nothing a running job needs lives in scratch.
- Test doubles for network code have a configurable delay (the suite runs them between 50 and 300 ms) and one scenario where no answer ever comes: the code must stop, report and not spin.
- Queued work records whom it belongs to; the owner is checked at the last point before the network, and the reviewer's first question is whether a rightful user could be stopped by that check.
- A stored time or value says how it is known: measured, estimated, moved, capped, or unknown (a stored cap is `limit` or `requested`). A value without a word is never "measured". New quality test T18.
- A retro proposal is built the same day and stays `open` in the register, with a link to the merged change, until the next retro has seen that it held; otherwise a person drops it with a dated reason. One that stays only "proposed" does not hold.
- "Finished work that waits for release" is counted from the commit history, not from board states: ancestry for merge commits, otherwise the merged change's own commit and a comparison of content. The new `CONTROL/scripts/waiting_for_release.py` lets the content decide: a revert on production makes a change or a file "uncertain", never "nothing waits", and any uncertain or unexplained file exits 1. It is read-only and compares the result with a board's list.

## What gets stricter
- A reviewer rejects a new or widened blocking rule that comes with no replay list, a changed verdict with no reason, and a new refusal of a routine harmless input.
- A test double with only instant answers, or a network test with no silent run, is a review finding. A stored value without an origin word is a finding.

## Who should take it
Take it only if you want to field-test it. If you stay on 8.0.1 and change nothing, nothing breaks. If you take it, set up the recording of real inputs for each guard you own (masked of secrets when recorded, kept private), put the exact-path line into your brief template and have the lead make each scratch folder with `scratch_dir.py`.

## How to go back
Go back to 8.0.1: download `Coding-Playbook-v8.0.1.zip` from https://github.com/krystianzajac/business-os/releases/tag/coding-v8.0.1, check it against SHA-256 `e2b632c3d4dbb00126eddcb26978cc4c49633c60a0519ca8cf9cd549196fe298`, and replace the folder.

## What is not tested
None of the rules has been tried in a real project. The three scripts are tested offline on throwaway folders and repositories and on invented inputs; `replay_rule.py` has not been run on a real recording. `scratch_dir.py` stops a mistake, not a worker that deletes by hand, and its working-folder check sees only its own process. `waiting_for_release.py` is strict on purpose: any file that production changed itself, such as a version bump, is reported as uncertain, so a release line with its own commits needs a person to read the report. The review questions, the realistic delay in a project's own suite and the origin words are judged by a reviewer. This version has had no independent review.

## Scripts that changed
Coming from 8.0.1, also read the list of scripts in the notes of rc.1 (35 files): https://github.com/krystianzajac/business-os/blob/main/docs/release-notes/coding-v8.1.0-rc.1.md, and rc.2 (2 files): https://github.com/krystianzajac/business-os/blob/main/docs/release-notes/coding-v8.1.0-rc.2.md. rc.3 adds the six new files and changes one test:
- `CONTROL/scripts/replay_rule.py`, SHA-256 `7a2f2c21fa15d36237b17960106bf2054de1d4256bc94d171313f66e6ee67c6f` (new: replays recorded inputs through two versions of a rule as text and lists every changed verdict by line number, id and verdict only; it runs no input and holds no recorded text in its report)
- `CONTROL/scripts/scratch_dir.py`, SHA-256 `fb7c2db68084d403811b39cdf1a5294f2cb516ae10c6b9cd7148a3b7131ad867` (new: removes only the scratch folder the lead made and printed, checked and removed by identity)
- `CONTROL/scripts/waiting_for_release.py`, SHA-256 `446e1fb68bb6ea3677d3944d55464d595dd0c6946861fbda716328a748f2173e` (new: read-only list of finished work not yet live, from the commit history and the content; any revert or unexplained file is reported as uncertain and exits 1)
- `CONTROL/tests/test_replay_rule.py`, SHA-256 `9f19b89afc3fb76bf425a88805cc22ce68edbd222c255ed4ce5834ff18b87ea2` (new test)
- `CONTROL/tests/test_scratch_dir.py`, SHA-256 `99846cfd11b0838455eb57ef3c43a73c764c54bfbf5dc3a2ae52590e20655116` (new test)
- `CONTROL/tests/test_waiting_for_release.py`, SHA-256 `e39930ad5eb4b904aa89e6b51865e8519701cf1210d26de22d34ae645a0a9860` (new test)
- `CONTROL/tests/test_v69_consistency.py`, SHA-256 `5ce5ea2967f7c5b46adc5f92ec0065107db0e34b87acce2e110c0683cf04acb7` (a test; it checks the version number)
