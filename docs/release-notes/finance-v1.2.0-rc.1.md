# Finance and fundraising playbook v1.2.0-rc.1: release candidate

**A release candidate for field testing. It is not a release and not certified.** Only text changes in the package folder. The scripts that come with the shared recipes in the ZIP are listed at the end. Scripts listed at the end: 1.

## What is new
- A capture step in the done step: before closing, the agent asks whether the work made something new and hard to copy, and drafts an entry for your private Intangible Assets Register for you to approve.
- A scheduled update check, the recipe `stay-current`: weekly by default, it reads the public release list, checks a download's SHA-256 and proposes an upgrade to you. It never installs one.
- Two more shared recipes: `copywriting` (any text another person will read stays short, true and has one action; your brand book wins where they differ) and `weekly-retro` (with its own check script; the retro section points to it).
- A warning that nobody confirms now goes to the next person who can act, not automatically to the deputy.
- A new core rule: an agent never writes an approval record, the written sign-off that only the approver may create. A chat instruction is logged as an instruction; if the sign-off is missing, the action is held and the named approver is asked.
- Every urgent duty has a named usual recipient in the rows of the accountable finance owner, the Legal owner and the IT owner. No new row.
- The fundraising route and three shared recipes get text-only additions (message tone by relationship tier, a list of unsent drafts after a milestone, past roles read from a primary record), and a new draft recipe screens and enriches a contact list.
- The ZIP names its shared recipes folder `RECIPES/`, in capitals like the rest of the package.
- The recipe `screen-and-enrich-contact-list` merges two contact records only if neither has changed since the agent read it.

## What gets stricter
- The spend request and the payment-run checklist now ask for the approver's own approval record before the run; an agent leaves that field blank.
- A follow-up to an investor or lender opens at the relationship level the record shows, and a past role or introduction is read from a primary record before a draft names it.

## Who should take it
Take it only if you want to field-test it. If you stay on 1.1.1 and change nothing, nothing breaks. If you take it: name an owner for the register, add its question to your close step and set up the update check.

## How to go back
Go back to 1.1.1: download `Finance-and-fundraising-playbook-v1.1.1.zip` from https://github.com/krystianzajac/business-os/releases/tag/finance-v1.1.1, check it against SHA-256 `32104d4201f180b7c967d14c29bd0eb243ee0031f90b9a16c6eeccfb85397cfa`, and replace the folder. Then remove what you added from the new parts: the update-check job, the register question in your close step.

## What is not tested
No real business has run this playbook. It grants no authority, and every route starts switched off or in shadow mode. No agent acceptance test or live integration has been passed, no qualified expert has checked the content, and the package's REVIEW.md says where the review of this version stands. The offline checks pass on invented data: `node policy_model.js` in the package folder. They show that the scripts and the wording agree, not that the playbook works in a business.

## Scripts that changed
Everything else that changed in the package is text, listed file by file in its `CHANGELOG.md`.
- `RECIPES/weekly-retro/scripts/check_retro.py`, SHA-256 `9a1d202921381d8fd527be15d8fedb90081d3a50bcb889c34ceca6b41c7b8f1e` (new in this ZIP: checks the weekly retro's register of changes, reads one file and sends nothing); a shared recipe copied unchanged into the ZIP
