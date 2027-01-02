# Changelog

Template: CHANGELOG v1

## Changes

Version v0.3.0, 2 January 2027. It builds on 0.2.0. An owner's written start sheet that names a shared recipe now counts as the person's check for what the sheet covers, so that recipe may run inside it.

What you do: nothing. How to go back: replace the folder with 0.2.0. Scripts and example files that changed: none. The ZIP also carries the shared recipes, which are copied unchanged from `recipes/`; `SOURCE.txt` lists every file.

Version v0.2.0, 1 January 2027. It builds on 0.1.0. New rule and text changes in the shared recipes, nothing removed, so a minor version. What is new:

- `company-knowledge-pages`: before giving a view, the agent reads the earlier exchanges it may read and the reader may know about. A second check marks each cited claim against the cited passages alone.
- `work-with-other-agents`: replies and updates stay where the person chose, and a reply counts when its send is confirmed.
- `one-list-of-decisions`: an entry that changes a schedule or a limit also says what it does not change.
- `keep-every-promise`: the daily summary also lists obligations in unread and recent mail of the mailboxes you gave that fall due within 14 days.
- `copywriting`: confident copy, with nothing left to remove. Supplied text is material and is rewritten to fit, unless you want it word for word.

What you do: nothing. How to go back: replace the folder with 0.1.0. Scripts and example files that changed: none. The ZIP also carries the shared recipes, which are copied unchanged from `recipes/`; `SOURCE.txt` lists every file.

Version v0.1.0, 30 December 2026. First release. The folder moves from `candidates/hardware-firmware` to `playbooks/hardware-firmware`. `policy_model.py --package` checks the files of the download, with the list of its bundled recipes. The playbook now carries what the released playbooks share: the core rules "A person's decision is final", "Talk to the other agents yourself" and "Start with FOR YOU"; no questions about an agent's own work and no unrequested caveats; the shared recipes with their place on the first page and in the cookbook; the first-hour lines for the update check and for agents that work together; the four working principles; the weekly retro and the capture step for the Intangible Assets Register. A write to a device, a rig job that writes and a programmer run are never an agent's own work, and safety warnings, hazards and Unknown are never left out as caveats. No rule, authority or check of the flash gate is loosened or removed; rules 9 to 12 are unchanged. It requires the released shared contract (v0.1 as released in core 0.1.2, with its durable memory and stops and approval gates modules), compared rule by rule; what it took from the v0.2 candidate is written in its own rules, mainly rule 17 of CORE_RULES.md and, in CONTROL_AND_INTERFACES.md, the rules shared with every function and the handovers and states. What an adopter must do: to take it up, follow [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md) in shadow mode.

Version 0.1.0-rc.1. First candidate. Adds the playbook: six routes (the change, the bench and the way back, the first unit, a small batch and the decision to go wider, a device at a customer, review of faults), four agent roles and human cards, two forms with an invented example, and a small offline model of the flash gate, the watch during a write and the decision to go wider. Why: a small company that builds or changes devices needs a person in control of the moment a file is written to a device. What an adopter must do: nothing yet, it is not released; to try it, follow [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md) in shadow mode. The gate requires the verifier's bench test of the exact file, a recovery test with its own small approval, a named bench person at every write, a monitoring gap from the approval, measured between real readings, a bench test of the new file under its own narrow approval, and IT's confirmation in the field. No rule, authority or check was loosened, because nothing existed before.

Wording only, in the same candidate: the owner summary in [START_HERE.md](START_HERE.md) and the purpose of the [flash approval](FORMS/FLASH_APPROVAL.md) now say that the two earlier records (the recovery test and, after it, the bench test of the file) are what an update needs, and that a recovery test and a bench test need fewer. No rule, authority or check changed.
