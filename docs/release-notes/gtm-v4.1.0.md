# Universal GTM playbook v4.1.0

A minor release: new capability, nothing removed. It builds on 4.0.1. Scripts and example files that changed: 2, listed at the end.

## What is new
- **An agent never asks about its own work.** Tidying away what it made itself, running a check, fixing its own mistake: it makes sure that it is its own and nobody is using it, does it, and mentions it afterwards at most. It asks only where an approval is named, or where money, someone else's work, data or access, a promise or a publication is touched.
- **Agents don't play compliance police.** They deliver what was asked for, finished, without disclaimers, caveats, safety notes or labels that nobody asked for. A real risk goes to the owner once, in one line, outside the work. The shared recipe `copywriting` has the same rule.
- The buyer lens: the recipe `buyer-lens-check` tests one idea against your main buyer, with matching additions to the ideal customer profile, buyer personas, pricing form and records.
- The recipe `ai-ready-website`: a dated report on how one site looks to search crawlers and to AI agents, with a read-only audit script. The brief no longer advises FAQ markup and says nobody should promise citations on the strength of markup.
- Review and research rules: a review that removes a claim sweeps every companion piece; an ideas list is not a commission; one decision owner for each tool.
- Four short sales and marketing methods and two additions, none of which adds a gate, a role or an approval: introductions and a buying-signal log, lead magnets, reading public reviews of alternatives, a webinar step and a booking-page check.
- Text-only updates to the recipes on cold-email campaigns, contact and pipeline history, follow-up routes and recurring responsibilities, and two new draft recipes, `update-local-overlay` and `screen-and-enrich-contact-list`. The recipe `edit-cms-draft-safely` is stricter: the agent writes to a shared draft only after the person confirms that it is closed and saved, or with a write the system refuses if the draft has changed. Otherwise the person gets the wording to paste.
- A warning that nobody confirms now goes to the next person who can act, not automatically to the deputy.
- A capture step in the done step: before closing, the agent asks whether the work made something new and hard to copy, and drafts an entry for your private Intangible Assets Register for you to approve.
- The recipe `stay-current`, a scheduled update check: weekly by default, it reads the public release list, checks a download's SHA-256 and proposes an upgrade to you. It never installs one.
- The recipe `copywriting`: any text another person will read stays short, true and has one action, and your brand book wins where they differ. Its rules: give the reader their reason in one line built only from given facts (as a question where the facts do not prove the link); one plain human line in a message to a person, never three; no long dashes; a shortened text is never stronger than its source (keep "can" and "may", add no "most", no time and no group that the source does not have); after a correction, search the whole text for the old claim and tick off each requested fix.
- The recipe `weekly-retro`, with its own check script (`RECIPES/weekly-retro/scripts/check_retro.py`); the retro section points to it. A change in the register may carry a `built` field naming the merged change, and the retro template says to build the change the day it is decided, or drop it with a reason.
- The recipes `durable-memory-and-resume` and `register-recurring-responsibility` say that a file or register that several writers share is written only if it is unchanged since you read it; otherwise read it again, merge, and say so. The recipe `cold-email-send-watch-and-resume` says the same for a shared campaign or record.
- The ZIP names its shared recipes folder `RECIPES/`, in capitals like the rest of the package.

## What changes for you
If you stay on 4.0.1 and change nothing, nothing breaks. To use the new parts: name an owner for the register, add its question to your done step and set up the update check. If you keep a retro register, add `built` to each earlier change that is still open or held, or drop it with a reason.

What gets stricter:
- Nothing is drafted from an ideas list or backlog until the owner asks, or an approved plan or standing mandate names the deliverable.
- A review that removes a claim must sweep the unpublished source and every companion piece the same day, and check link descriptions against the live page.
- A research source records whose duty it describes and which buyer it applies to.
- The check of the weekly retro now fails a change that was decided in an earlier retro, is not dropped and has no `built`. A register that already holds such a change fails the check until the field is filled in or a person drops the change with a reason.
- A shared file or register is written only after a check that nobody changed it since it was read, and text written with `copywriting` is held to its rules.

## How to go back
Go back to 4.0.1: download `Universal-GTM-Playbook-v4.0.1.zip` from https://github.com/krystianzajac/business-os/releases/tag/gtm-v4.0.1, check it against SHA-256 `ac58a3bf7a2782b9ea30c0dfde5c44517d979fb7d1e688a38fcbca3b01f6ebe0`, and replace the folder. Then remove what you added from the new parts: the update-check job, the register question in your done step. Keep a retro register and its history, never remove it. The earlier release has no retro recipe and no check for the register, so copy the folder `RECIPES/weekly-retro` of this version to a place of its own before you replace the playbook: it works alone, with the register as it is. Only if you use an older version of that recipe that you installed separately: work on a copy of the register, copy each `built` reference into `change`, the older place for it, remove the `built` field in the copy, and run that older check on the copy.

## Scripts that changed
Everything else that changed in the package is text, listed file by file in its `CHANGELOG.md`.
- `RECIPES/ai-ready-website/scripts/site_audit.py`, SHA-256 `1fc781f2c1db02d337a5b393e030ae386d19e40580e2f9ffd6892019ce84f860` (new in this ZIP: a read-only audit of one site you name, at most six requests, changes nothing); a shared recipe copied unchanged into the ZIP
- `RECIPES/weekly-retro/scripts/check_retro.py`, SHA-256 `40c4e97b440b220a4061dd4a13bd40859963718a81c80a39a962bd5f976a1b76` (the optional `built` field and the new failure; it reads one file and sends nothing); a shared recipe copied unchanged into the ZIP
