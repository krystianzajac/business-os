# Customer experience playbook v1.2.0

A minor release: new capability, nothing removed. It builds on 1.1.1. Scripts and example files that changed: 3, listed at the end.

## What is new
- **An agent never asks about its own work.** Tidying away what it made itself, running a check, fixing its own mistake: it makes sure that it is its own and nobody is using it, does it, and mentions it afterwards at most. It asks only where an approval is named, or where money, someone else's work, data or access, a promise or a publication is touched.
- **Agents don't play compliance police.** They deliver what was asked for, finished, without disclaimers, caveats, safety notes or labels that nobody asked for. A real risk goes to the owner once, in one line, outside the work. The shared recipe `copywriting` has the same rule.
- When the knowledge base has no answer, "I could not find it in the knowledge base" is a required answer, never a guess and never a reply from memory (`AGENTS/support-specialist.md`, new section "When the KB has no answer", and route R1). The question goes to a named person, the customer is told that and, only where the business has set that time, when to expect an answer, and the gap is recorded for R8 so that the knowledge base can be completed.
- Every urgent duty now has a named usual recipient: a new Finance owner row in "People and routes" takes suspected fraud or theft and a payroll cut-off, which had none.
- A warning that nobody confirms now goes to the next person who can act, not automatically to the deputy.
- A capture step in the done step: before closing, the agent asks whether the work made something new and hard to copy, and drafts an entry for your private Intangible Assets Register for you to approve.
- The recipe `stay-current`, a scheduled update check: weekly by default, it reads the public release list, checks a download's SHA-256 and proposes an upgrade to you. It never installs one.
- The recipe `copywriting`: any text another person will read stays short, true and has one action, and your brand book wins where they differ. Its rules: give the reader their reason in one line built only from given facts (as a question where the facts do not prove the link); one plain human line in a message to a person, never three; no long dashes; a shortened text is never stronger than its source (keep "can" and "may", add no "most", no time and no group that the source does not have); after a correction, search the whole text for the old claim and tick off each requested fix.
- The recipe `weekly-retro`, with its own check script (`RECIPES/weekly-retro/scripts/check_retro.py`); the retro section points to it. A change in the register may carry a `built` field naming the merged change, and the retro template says to build the change the day it is decided, or drop it with a reason.
- The recipes `durable-memory-and-resume` and `register-recurring-responsibility` say that a file or register that several writers share is written only if it is unchanged since you read it; otherwise read it again, merge, and say so.
- The ZIP names its shared recipes folder `RECIPES/`, in capitals like the rest of the package.

## What changes for you
If you stay on 1.1.1 and change nothing, nothing breaks. To use the new parts: name an owner for the register, add its question to your close step and set up the update check. Optionally name a person for a new Finance owner row (suspected fraud or theft, a payroll cut-off). Until you do, the team's accountable owner gets that warning. If you keep a retro register, add `built` to each earlier change that is still open or held, or drop it with a reason: the check of the weekly retro fails one that has neither.

What gets stricter:
- An agent never answers from memory when the knowledge base has nothing: the question goes to a named person and the gap is recorded.
- The check of the weekly retro now fails a change that was decided in an earlier retro, is not dropped and has no `built`. A register that already holds such a change fails the check until the field is filled in or a person drops the change with a reason.
- A shared file or register is written only after a check that nobody changed it since it was read, and text written with `copywriting` is held to its rules.

## How to go back
Go back to 1.1.1: download `Customer-experience-playbook-v1.1.1.zip` from https://github.com/krystianzajac/business-os/releases/tag/customer-experience-v1.1.1, check it against SHA-256 `b53a92f1259d27b3955cb0b296300df74bfc1ec99505e18039507e97e569c8a8`, and replace the folder. Then remove what you added from the new parts: the update-check job, the register question in your close step, and the person you named for the new row. Keep a retro register and its history, never remove it. The earlier release has no retro recipe and no check for the register, so copy the folder `RECIPES/weekly-retro` of this version to a place of its own before you replace the playbook: it works alone, with the register as it is. Only if you use an older version of that recipe that you installed separately: work on a copy of the register, copy each `built` reference into `change`, the older place for it, remove the `built` field in the copy, and run that older check on the copy.

## Scripts that changed
Everything else that changed in the package is text, listed file by file in its `CHANGELOG.md`.
- `PROFILE.template.json`, SHA-256 `d5b9c8a7025ff2cb8f6238ad3cff1ee92fd2a180e9118b901dda9303fdf21141` (an example file; only its version number changed)
- `reference_checks.mjs`, SHA-256 `ef71e0598e9e1bc53ec60e23664e827036c41105bed0c64e753c1966234428f8` (the check reads the ZIP's `RECIPES/` folder; the repository still names it `recipes/`)
- `RECIPES/weekly-retro/scripts/check_retro.py`, SHA-256 `40c4e97b440b220a4061dd4a13bd40859963718a81c80a39a962bd5f976a1b76` (the optional `built` field and the new failure; it reads one file and sends nothing); a shared recipe copied unchanged into the ZIP
