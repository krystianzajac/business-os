# Coding Playbook v8.1.0-rc.6: release candidate

**A release candidate for field testing. It is not a release and not certified.** It builds on 8.0.1 and leaves the pre-tool guard (`CONTROL/scripts/pretool_guard.py`) and the builder gate exactly as they are in rc.5. It contains everything in rc.1 to rc.5. It changes text, one test file for the version number, and one script of a shared recipe. Scripts and tests listed at the end: 2.

## What is new
- **Look for a design before making one.** Before the agent makes a design for anything a person will see, it looks for one that already exists or is being made: in this product, and in the business's other products, teams and design systems. It also asks the owner, in one line, whether there is one or a designer who has it. If there is, the agent uses or extends that one and makes no second design. The task card has a place to say where it looked and what the owner answered.
- **A decided change in the weekly retro names its built change.** The register of the shared recipe `weekly-retro` can carry a `built` field: the merged change, test, hook or checklist that carries the decision out. The retro duty in the master playbook and in `OPERATIONS/LESSONS_AND_IMPROVEMENT.md` says the same, and the retro template tells you to build the change the day it is decided.
- **One writer at a time on a shared file.** The shared recipes `durable-memory-and-resume` and `register-recurring-responsibility` say: write a file or register that several writers share only if it is unchanged since you read it; otherwise read it again, merge, and say so.

## What gets stricter
- The check of the weekly retro (`RECIPES/weekly-retro/scripts/check_retro.py`) now fails a change that was decided in an earlier retro, is not dropped and has no `built`. A register that already holds such a change fails the check until the field is filled in or a person drops the change with a reason.
- The design step asks for a search and a question to the owner before a new design is made.

## Who should take it
Take it only if you want to field-test it. If you stay on 8.0.1, rc.4 or rc.5 and change nothing, nothing breaks. If you take it and keep a retro register, add `built` to each earlier change that is still open or held, or drop it with a reason.

## How to go back
To go back to rc.5 or to 8.0.1, replace the folder. The older check refuses a register that has `built` fields. Keep the original register and work on a copy: copy each `built` reference into `change`, the older place for it, and only then remove the field. Run the older check on the copy. For 8.0.1: download `Coding-Playbook-v8.0.1.zip` from https://github.com/krystianzajac/business-os/releases/tag/coding-v8.0.1, check it against SHA-256 `e2b632c3d4dbb00126eddcb26978cc4c49633c60a0519ca8cf9cd549196fe298`, and replace the folder.

## What is not tested
The check and the rules are tested offline on invented data only. None of the rules has been tried in a real business. This version has had no independent review.

## Scripts that changed
Coming from 8.0.1, also read the lists of scripts in the notes of rc.1 (35 files): https://github.com/krystianzajac/business-os/blob/main/docs/release-notes/coding-v8.1.0-rc.1.md, rc.2 (2 files): https://github.com/krystianzajac/business-os/blob/main/docs/release-notes/coding-v8.1.0-rc.2.md, rc.3 (5 files): https://github.com/krystianzajac/business-os/blob/main/docs/release-notes/coding-v8.1.0-rc.3.md, rc.4 (3 files): https://github.com/krystianzajac/business-os/blob/main/docs/release-notes/coding-v8.1.0-rc.4.md and rc.5 (4 files): https://github.com/krystianzajac/business-os/blob/main/docs/release-notes/coding-v8.1.0-rc.5.md. rc.6 changes two files:
- `CONTROL/tests/test_v69_consistency.py`, SHA-256 `cd4f44417c10c0724bacf3722a3e97f104e12fb8713ba33ad990e873f5965237` (a test; it checks the version number)
- `RECIPES/weekly-retro/scripts/check_retro.py`, SHA-256 `40c4e97b440b220a4061dd4a13bd40859963718a81c80a39a962bd5f976a1b76` (the optional `built` field and the new failure; it reads one file and sends nothing); a shared recipe copied unchanged into the ZIP
