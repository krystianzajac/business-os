# Universal GTM Playbook v4.1.0-rc.1: release candidate

**A release candidate for field testing. It is not a release and not certified.** The text of the playbook changes. Scripts listed at the end: 2, both in shared recipes and both new in this ZIP.

## What is new
- The buyer lens: the recipe `buyer-lens-check` tests one idea against your main buyer, with matching additions to the ideal customer profile, buyer personas, pricing form and records.
- A capture step in the done step for your private Intangible Assets Register, and the recipes `stay-current` (a weekly update check that proposes an upgrade and never installs one), `copywriting` and `weekly-retro`.
- The recipe `ai-ready-website`: a dated report on how one site looks to search crawlers and to AI agents, with a read-only audit script. The brief no longer advises FAQ markup and says nobody should promise citations on the strength of markup.
- Review and research rules: a review that removes a claim sweeps every companion piece; an ideas list is not a commission; one decision owner for each tool.
- Four short sales and marketing methods and two additions, none of which adds a gate, a role or an approval: introductions and a buying-signal log, lead magnets, reading public reviews of alternatives, a webinar step and a booking-page check.
- Text-only updates to the recipes on cold-email campaigns, contact and pipeline history, follow-up routes and recurring responsibilities, and two new draft recipes, `update-local-overlay` and `screen-and-enrich-contact-list`.
- A warning that nobody confirms now goes to the next person who can act, not automatically to the deputy.
- The ZIP names its shared recipes folder `RECIPES/`, in capitals like the rest of the package.
- The recipe `edit-cms-draft-safely` is stricter: the agent writes to a shared draft only after the person confirms that it is closed and saved, or with a write the system refuses if the draft has changed. Otherwise the person gets the wording to paste.

## What gets stricter
- Nothing is drafted from an ideas list or backlog until the owner asks, or an approved plan or standing mandate names the deliverable.
- A review that removes a claim must sweep the unpublished source and every companion piece the same day, and check link descriptions against the live page.
- A research source records whose duty it describes and which buyer it applies to.

## Who should take it
Take it only if you want to field-test it. If you stay on 4.0.1 and change nothing, nothing breaks. If you take it: name an owner for the register, add its question to your done step and set up the update check.

## How to go back
Go back to 4.0.1: download `Universal-GTM-Playbook-v4.0.1.zip` from https://github.com/krystianzajac/business-os/releases/tag/gtm-v4.0.1, check it against SHA-256 `ac58a3bf7a2782b9ea30c0dfde5c44517d979fb7d1e688a38fcbca3b01f6ebe0`, and replace the folder. Then remove what you added from the new parts: the update-check job, the register question in your done step.

## What is not tested
The methods have not been used on live work and the playbook has not been field-tested. The 82 acceptance scenarios have not been run with real agents or real systems. No agent acceptance test or live integration has been passed, and no independent review of this version has been done. The offline checks (`VALIDATION/reference_checks.py` and `VALIDATION/control_plane_checks.py`) read a record; they cannot tell whether it is true.

## Scripts that changed
No script in the package folder changed; everything else that changed there is text, listed file by file in its `CHANGELOG.md`. Two shared-recipe scripts come with the ZIP:
- `RECIPES/ai-ready-website/scripts/site_audit.py`, SHA-256 `1fc781f2c1db02d337a5b393e030ae386d19e40580e2f9ffd6892019ce84f860` (new in this ZIP: a read-only audit of one site you name, at most six requests, changes nothing); a shared recipe copied unchanged into the ZIP
- `RECIPES/weekly-retro/scripts/check_retro.py`, SHA-256 `9a1d202921381d8fd527be15d8fedb90081d3a50bcb889c34ceca6b41c7b8f1e` (new in this ZIP: checks the weekly retro's register of changes, reads one file and sends nothing); a shared recipe copied unchanged into the ZIP
