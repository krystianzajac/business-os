# Universal GTM Playbook v4.1.0-rc.2: release candidate

**A release candidate for field testing. It is not a release and not certified.** This candidate builds on the one before it and changes only shared recipes, with the version numbers; no other rule of the package changes. Scripts and example files listed at the end: 1.

## What is new
- Shared recipe `copywriting` has new rules: give the reader their reason in one line built only from given facts, and ask it as a question where the facts do not prove the link; one plain human line in a message to a person, never three; no long dashes; a shortened text is never stronger than its source (keep "can" and "may", add no "most", no time and no group that the source does not have); and after a correction, search the whole text for the old claim and tick off each requested fix.
- Shared recipes `durable-memory-and-resume` and `register-recurring-responsibility` now say that a file or register that several writers share is written only if it is unchanged since you read it; otherwise read it again, merge, and say so.
- Shared recipe `cold-email-send-watch-and-resume` says the same for a shared campaign or record.
- Shared recipe `weekly-retro`: a change in the register may carry a `built` field naming the merged change, and the check fails a change that was decided in an earlier retro, is not dropped and has no `built`; the retro template says to build the change the day it is decided, or drop it with a reason.

## What gets stricter
- The check of the weekly retro (`RECIPES/weekly-retro/scripts/check_retro.py`) now fails a change that was decided in an earlier retro, is not dropped and has no `built`. A register that already holds such a change fails the check until the field is filled in or a person drops the change with a reason.
- A shared file or register is written only after a check that nobody changed it since it was read, and text written with `copywriting` is held to its new rules.

## Who should take it
Take it only if you want to field-test it. If you stay on 4.0.1 or on the earlier candidate and change nothing, nothing breaks. If you take it and keep a retro register, add `built` to each earlier change that is still open or held, or drop it with a reason.

## How to go back
To go back to 4.1.0-rc.1, use its tag `gtm-v4.1.0-rc.1` (https://github.com/krystianzajac/business-os/releases/tag/gtm-v4.1.0-rc.1). To go back to 4.0.1: download `Universal-GTM-Playbook-v4.0.1.zip` from https://github.com/krystianzajac/business-os/releases/tag/gtm-v4.0.1, check it against SHA-256 `ac58a3bf7a2782b9ea30c0dfde5c44517d979fb7d1e688a38fcbca3b01f6ebe0`, and replace the folder. The older check refuses a register that has `built` fields. Keep the original register and work on a copy: copy each `built` reference into `change`, the older place for it, and only then remove the field. Run the older check on the copy.

## What is not tested
The methods have not been used on live work and the playbook has not been field-tested. The 82 acceptance scenarios have not been run with real agents or real systems. No agent acceptance test or live integration has been passed, and no independent review of this version has been done. The offline checks (`VALIDATION/reference_checks.py` and `VALIDATION/control_plane_checks.py`) read a record; they cannot tell whether it is true.

## Scripts that changed
Everything else that changed in the package is text, listed file by file in its `CHANGELOG.md`.
- `RECIPES/weekly-retro/scripts/check_retro.py`, SHA-256 `40c4e97b440b220a4061dd4a13bd40859963718a81c80a39a962bd5f976a1b76` (the optional `built` field and the new failure; it reads one file and sends nothing); a shared recipe copied unchanged into the ZIP
