# Coding Playbook v8.1.0-rc.5: release candidate

**A release candidate for field testing. It is not a release and not certified.** It builds on 8.0.1 and leaves the pre-tool guard (`CONTROL/scripts/pretool_guard.py`) exactly as it is in 8.0.1. It contains everything in rc.1 to rc.4 and adds one optional check by script for the rule "design before code". Scripts, tests and example settings files listed at the end: 4.

## What is new
- **An optional design check in the builder gate.** In rc.4 nothing but the lead and the reviewer checked that a design was agreed. Now `CONTROL/scripts/review_gate.py` can refuse to start or message a builder unless the plan says where the agreed design is. The plan must hold exactly one line: `Design: none, REASON` (nothing a person will see, or an agreed design used unchanged; at least 8 characters of reason) `Design: mock-up, WHAT` (versions with invented data for the owner to choose from, in their own branch), or `Design: .playbook/designs/NAME.json`, the committed record of the agreed design. The record names the design (a path in the repository or an https link), its version, the sha256 of the committed design file, who agreed it, when, where the yes can be read, and who wrote the record. The owner may well have drawn the design; the person who agreed it must not be the person who wrote the record.
- The check refuses a plan with no `Design:` line or two, a record or a design that is not a regular committed file (a link is named as a link), a record with a missing field, a record in which the same person agreed and wrote, and a design file that changed after it was agreed. It runs for plans of every tier, before the tier check, and never replaces the challenge of a T1 plan. It also runs from the command line: `review_gate.py builder --plan FILE --settings FILE`.
- **How to switch it on.** Add `"design_gate": true` to `.claude/settings.review_gate.json`. The example settings file in `CONTROL/examples/` has it, so a new installation set up from that file has the check on. Switch it on wherever agents build anything a person will see. A missing key changes nothing: an installation that does not add it behaves exactly as under rc.4.

## What gets stricter
A settings file that cannot be read (missing, not JSON, the wrong shape, or a `design_gate` value that is not `true` or `false`) now stops every builder, even one whose plan is good. Nobody can tell whether the design check is meant to be on, so it is never read as off. Fix the file and the builder starts.

## Who should take it
Take it only if you want to field-test it. If you stay on 8.0.1 or rc.4 and change nothing, nothing breaks. If you take it and want the check, add the key, keep design records under `.playbook/designs/`, and protect that folder with an owners file or signed commits, because the name of the person who agreed is otherwise only typed text.

## How to go back
Remove the `design_gate` key and the check is off. To go back to rc.4 or to 8.0.1, replace the folder. For 8.0.1: download `Coding-Playbook-v8.0.1.zip` from https://github.com/krystianzajac/business-os/releases/tag/coding-v8.0.1, check it against SHA-256 `e2b632c3d4dbb00126eddcb26978cc4c49633c60a0519ca8cf9cd549196fe298`, and replace the folder.

## What is not tested
- The check is tested offline on invented repositories only. It has not run in a real project or against the hook calls of a real host. None of the rules has been tried in a real business. This version has had no independent review.
- Honest limits of the check itself:
  - It checks that a record of the yes exists and fits the design, not that the person really said yes. The name of who agreed is typed text unless the record is protected (an owners file on `.playbook/designs/`) or signed.
  - It cannot see whether a task is visible when the plan says `Design: none`. The reviewer reads that reason.
  - A plan for a mock-up is refused at the merge only when the merge gate gets the plan (`--plan`, required for T1). For T2 and T3 the reviewer looks at the plan's `Design:` line.
  - An https link is accepted as written; the content behind it is not read.
  - With the switch off, the rule is checked by the lead and the reviewer only, as in rc.4.

## Scripts that changed
Coming from 8.0.1, also read the lists of scripts in the notes of rc.1 (35 files): https://github.com/krystianzajac/business-os/blob/main/docs/release-notes/coding-v8.1.0-rc.1.md, rc.2 (2 files): https://github.com/krystianzajac/business-os/blob/main/docs/release-notes/coding-v8.1.0-rc.2.md, rc.3 (5 files): https://github.com/krystianzajac/business-os/blob/main/docs/release-notes/coding-v8.1.0-rc.3.md and rc.4 (3 files): https://github.com/krystianzajac/business-os/blob/main/docs/release-notes/coding-v8.1.0-rc.4.md. rc.5 changes four files:
- `CONTROL/scripts/review_gate.py`, SHA-256 `f20ecd67e673ee974bbd75d86e70d32aca38e47960d1e53affc22f3edd73ff8c` (the optional design check and the stop on unreadable settings)
- `CONTROL/tests/test_review_gate.py`, SHA-256 `1cbeb368ced9485aea3ef7823658f9ae3a094b2ae7907f62cc4d12c389bb2c81` (a test; 31 tests added, none removed)
- `CONTROL/tests/test_v69_consistency.py`, SHA-256 `ac60e53b2a481453337f6d55705347624edf420a91c47588e2757a9f350ce223` (a test; it checks the version number)
- `CONTROL/examples/review_gate_settings.json`, SHA-256 `4e33e0c8ec06e892d64548fb16987d6b1376e8a36509c05d4e6f4b6adb453ac8` (example settings; it now has `"design_gate": true`)
