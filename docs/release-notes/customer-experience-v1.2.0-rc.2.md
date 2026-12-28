# Customer experience playbook v1.2.0-rc.2: release candidate

**A release candidate for field testing. It is not a release and not certified.** This candidate builds on the one before it and changes only shared recipes, the support specialist's page and route R1, with the version numbers; no other rule of the package changes. Scripts and example files listed at the end: 2.

## What is new
- When the knowledge base has no answer, "I could not find it in the knowledge base" is a required answer, never a guess and never a reply from memory (`AGENTS/support-specialist.md`, new section "When the KB has no answer", and route R1). The question goes to a named person, the customer is told that and, only where the business has set that time, when to expect an answer, and the gap is recorded for R8 so that the knowledge base can be completed.
- Shared recipe `copywriting` has new rules: give the reader their reason in one line built only from given facts, and ask it as a question where the facts do not prove the link; one plain human line in a message to a person, never three; no long dashes; a shortened text is never stronger than its source (keep "can" and "may", add no "most", no time and no group that the source does not have); and after a correction, search the whole text for the old claim and tick off each requested fix.
- Shared recipes `durable-memory-and-resume` and `register-recurring-responsibility` now say that a file or register that several writers share is written only if it is unchanged since you read it; otherwise read it again, merge, and say so.
- Shared recipe `weekly-retro`: a change in the register may carry a `built` field naming the merged change, and the check fails a change that was decided in an earlier retro, is not dropped and has no `built`; the retro template says to build the change the day it is decided, or drop it with a reason.

## What gets stricter
- An agent never answers from memory when the knowledge base has nothing: the question goes to a named person and the gap is recorded.
- The check of the weekly retro (`RECIPES/weekly-retro/scripts/check_retro.py`) now fails a change that was decided in an earlier retro, is not dropped and has no `built`. A register that already holds such a change fails the check until the field is filled in or a person drops the change with a reason.
- A shared file or register is written only after a check that nobody changed it since it was read, and text written with `copywriting` is held to its new rules.

## Who should take it
Take it only if you want to field-test it. If you stay on 1.1.1 or on the earlier candidate and change nothing, nothing breaks. If you take it and keep a retro register, add `built` to each earlier change that is still open or held, or drop it with a reason.

## How to go back
To go back to 1.2.0-rc.1, use its tag `customer-experience-v1.2.0-rc.1` (https://github.com/krystianzajac/business-os/releases/tag/customer-experience-v1.2.0-rc.1). To go back to 1.1.1: download `Customer-experience-playbook-v1.1.1.zip` from https://github.com/krystianzajac/business-os/releases/tag/customer-experience-v1.1.1, check it against SHA-256 `b53a92f1259d27b3955cb0b296300df74bfc1ec99505e18039507e97e569c8a8`, and replace the folder. The older check refuses a register that has `built` fields. Keep the original register and work on a copy: copy each `built` reference into `change`, the older place for it, and only then remove the field. Run the older check on the copy.

## What is not tested
No real business has run this playbook. It grants no authority, and every route starts switched off or in shadow mode. No agent acceptance test or live integration has been passed, no qualified expert has checked the content, and the package's REVIEW.md says where the review of this version stands. The offline checks pass on invented data: `node reference_checks.mjs` and `node reference_checks.mjs --package` in the package folder. They show that the scripts and the wording agree, not that the playbook works in a business.

## Scripts that changed
Everything else that changed in the package is text, listed file by file in its `CHANGELOG.md`.
- `PROFILE.template.json`, SHA-256 `40bb55e98ad855e8c5347f5e77479b82884775fcb4b1029f29a21cbc44b8824b` (an example file; only its version number changed)
- `RECIPES/weekly-retro/scripts/check_retro.py`, SHA-256 `40c4e97b440b220a4061dd4a13bd40859963718a81c80a39a962bd5f976a1b76` (the optional `built` field and the new failure; it reads one file and sends nothing); a shared recipe copied unchanged into the ZIP
