# Project management playbook v1.2.0-rc.2: release candidate

**A release candidate for field testing. It is not a release and not certified.** This candidate builds on the one before it and changes only shared recipes, the route PM02 and the cookbook, with the version numbers; no other rule of the package changes. Scripts and example files listed at the end: 2.

## What is new
- Route PM02 (backlog grooming) names the new shared recipe `weekly-grooming`, which puts the order of work on one page of at most seven items for the owner to decide, and says what PM02 adds to it: the choice to merge, and what happens after a decision. The recipe is new in the ZIP (text only) and is in the recipe table of START_HERE and in COOKBOOK.md.
- Shared recipe `copywriting` has new rules: give the reader their reason in one line built only from given facts, and ask it as a question where the facts do not prove the link; one plain human line in a message to a person, never three; no long dashes; a shortened text is never stronger than its source (keep "can" and "may", add no "most", no time and no group that the source does not have); and after a correction, search the whole text for the old claim and tick off each requested fix.
- Shared recipes `durable-memory-and-resume` and `register-recurring-responsibility` now say that a file or register that several writers share is written only if it is unchanged since you read it; otherwise read it again, merge, and say so.
- Shared recipe `weekly-retro`: a change in the register may carry a `built` field naming the merged change, and the check fails a change that was decided in an earlier retro, is not dropped and has no `built`; the retro template says to build the change the day it is decided, or drop it with a reason.

## What gets stricter
- The check of the weekly retro (`RECIPES/weekly-retro/scripts/check_retro.py`) now fails a change that was decided in an earlier retro, is not dropped and has no `built`. A register that already holds such a change fails the check until the field is filled in or a person drops the change with a reason.
- A shared file or register is written only after a check that nobody changed it since it was read, and text written with `copywriting` is held to its new rules.

## Who should take it
Take it only if you want to field-test it. If you stay on 1.1.1 or on the earlier candidate and change nothing, nothing breaks. If you take it and keep a retro register, add `built` to each earlier change that is still open or held, or drop it with a reason.

## How to go back
To go back to 1.2.0-rc.1, use its tag `project-management-v1.2.0-rc.1` (https://github.com/krystianzajac/business-os/releases/tag/project-management-v1.2.0-rc.1). To go back to 1.1.1: download `Project-management-playbook-v1.1.1.zip` from https://github.com/krystianzajac/business-os/releases/tag/project-management-v1.1.1, check it against SHA-256 `8d77ddfb06df16e62abd4ffe0ae8f86b9370f89afb5986eb3c5065732b330736`, and replace the folder. The older check refuses a register that has `built` fields. Keep the original register and work on a copy: copy each `built` reference into `change`, the older place for it, and only then remove the field. Run the older check on the copy.

## What is not tested
No real business has run this playbook. It grants no authority, and every route starts switched off or in shadow mode. No agent acceptance test or live integration has been passed, no qualified expert has checked the content, and the package's REVIEW.md says where the review of this version stands. The offline checks pass on invented data: `node reference_checks.js` in the package folder. They show that the scripts and the wording agree, not that the playbook works in a business.

## Scripts that changed
Everything else that changed in the package is text, listed file by file in its `CHANGELOG.md`.
- `CONFIG.json`, SHA-256 `965448f7ce6554936df31ad177837d835eae7656e05ec7b5b093608df8044d1e` (an example file; only its version number changed)
- `RECIPES/weekly-retro/scripts/check_retro.py`, SHA-256 `40c4e97b440b220a4061dd4a13bd40859963718a81c80a39a962bd5f976a1b76` (the optional `built` field and the new failure; it reads one file and sends nothing); a shared recipe copied unchanged into the ZIP
