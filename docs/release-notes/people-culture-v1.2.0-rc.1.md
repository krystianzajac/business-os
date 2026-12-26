# People and culture playbook v1.2.0-rc.1: release candidate

**A release candidate for field testing. It is not a release and not certified.** The text of the playbook changes; the scripts that change are listed at the end. Scripts listed at the end: 2.

## What is new
- A capture step in the done step: before closing, the agent asks whether the work made something new and hard to copy, and drafts an entry for your private Intangible Assets Register for you to approve.
- A scheduled update check, the recipe `stay-current`: weekly by default, it reads the public release list, checks a download's SHA-256 and proposes an upgrade to you. It never installs one.
- Two more shared recipes: `copywriting` (any text another person will read stays short, true and has one action; your brand book wins where they differ) and `weekly-retro` (with its own check script; the retro section points to it).
- A warning that nobody confirms now goes to the next person who can act, not automatically to the deputy.
- Every urgent duty now has a named usual recipient: a new Legal owner row takes a statutory or legal deadline and a legal hold, and the Finance and payroll row adds suspected fraud or theft and the IT owner row a security or cyber exposure.
- The ZIP names its shared recipes folder `RECIPES/`, in capitals like the rest of the package.

## Who should take it
Take it only if you want to field-test it. If you stay on 1.1.1 and change nothing, nothing breaks. If you take it: name an owner for the register, add its question to your close step and set up the update check. Optionally name a person for a new Legal owner row (a statutory or legal deadline, a legal hold). Until you do, the team's accountable owner gets that warning.

## How to go back
Go back to 1.1.1: download `People-and-culture-playbook-v1.1.1.zip` from https://github.com/krystianzajac/business-os/releases/tag/people-culture-v1.1.1, check it against SHA-256 `d45520c309a3f5a3c9144b6699d2759aba3ba8d60601d106568afc7ecb2bafad`, and replace the folder. Then remove what you added from the new parts: the update-check job, the register question in your close step, and the person you named for the new row.

## What is not tested
No real business has run this playbook. It grants no authority, and every route starts switched off or in shadow mode. No agent acceptance test or live integration has been passed, no qualified expert has checked the content, and the package's REVIEW.md says where the review of this version stands. The offline checks pass on invented data: `node policy_model.js` in the package folder. They show that the scripts and the wording agree, not that the playbook works in a business.

## Scripts that changed
Everything else that changed in the package is text, listed file by file in its `CHANGELOG.md`.
- `policy_model.js`, SHA-256 `ab65a9801777712fe085732d4673f08bbebefe9f934de03df06d3d84ff81bbd5` (a comment line only)
- `RECIPES/weekly-retro/scripts/check_retro.py`, SHA-256 `9a1d202921381d8fd527be15d8fedb90081d3a50bcb889c34ceca6b41c7b8f1e` (new in this ZIP: checks the weekly retro's register of changes, reads one file and sends nothing); a shared recipe copied unchanged into the ZIP
