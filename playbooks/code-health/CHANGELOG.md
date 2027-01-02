# Changelog

Template: CHANGELOG v1

## Changes

Version v1.2.0, 2 January 2027. It builds on 1.1.0. An owner's written start sheet that names a shared recipe now counts as the person's check for what the sheet covers, so that recipe may run inside it.

What you do: nothing. How to go back: replace the folder with 1.1.0. Scripts and example files that changed: none. The ZIP also carries the shared recipes, which are copied unchanged from `recipes/`; `SOURCE.txt` lists every file.

Version v1.1.0, 1 January 2027. It builds on 1.0.0. New rule and text changes in the shared recipes, nothing removed, so a minor version. What is new:

- `company-knowledge-pages`: before giving a view, the agent reads the earlier exchanges it may read and the reader may know about. A second check marks each cited claim against the cited passages alone.
- `work-with-other-agents`: replies and updates stay where the person chose, and a reply counts when its send is confirmed.
- `one-list-of-decisions`: an entry that changes a schedule or a limit also says what it does not change.
- `keep-every-promise`: the daily summary also lists obligations in unread and recent mail of the mailboxes you gave that fall due within 14 days.
- `copywriting`: confident copy, with nothing left to remove. Supplied text is material and is rewritten to fit, unless you want it word for word.

What you do: nothing. How to go back: replace the folder with 1.0.0. Scripts and example files that changed: none. The ZIP also carries the shared recipes, which are copied unchanged from `recipes/`; `SOURCE.txt` lists every file.

Version v1.0.0, 31 December 2026. It builds on 0.1.0. Adopters must change what they record, so a major version. What is new:

- `CONTROL_AND_INTERFACES.md`, "Consequential work": when material new evidence, changed circumstances or a serious risk goes back to the person who decided, the decision is recorded as open again (`awaiting_authority`) from that moment, so it never counts as settled while the question stands. What to decide stays with that person alone, and an agent's own idea or preference is never such a reason (rule 18 of `CORE_RULES.md`).

What gets stricter: the record of the decision. No rule, authority or check is loosened or removed. If you are on 0.1.0: replace the folder with 1.0.0, keep your own records, and record as open any decision where such a question is still waiting for its answer. How to go back: replace the folder with 0.1.0. Scripts and example files that changed: none.

Version v0.1.0, 30 December 2026. First release. The folder moves from `candidates/code-health` to `playbooks/code-health`. The download carries its own package check, `check-package.js`, with the list of its bundled recipes. The playbook now carries what the released playbooks share: the core rules "A person's decision is final", "Talk to the other agents yourself" and "Start with FOR YOU"; no questions about an agent's own work and no unrequested caveats; the shared recipes with their place on the first page and in the cookbook; the first-hour lines for the update check and for agents that work together; the four working principles; the weekly retro and the capture step for the Intangible Assets Register. The shared recipe `brief-and-scope` is an optional reference. It is not required: no extra step or gate is added. No rule, authority or check is loosened or removed. It requires the released shared contract (v0.1 as released in core 0.1.2, with its durable memory and stops and approval gates modules), compared rule by rule; what it took from the v0.2 candidate is written in its own rules, mainly rule 14 of CORE_RULES.md and, in CONTROL_AND_INTERFACES.md, the rules shared with every function and the handovers and states. What an adopter must do: to take it up, follow [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md) in shadow mode.

Version 0.1.0-rc.4, 23 December 2026. Triage gains a fourth outcome, owner action on a host setting. The rule for a mandatory scan that is not itself required is stricter and is stated once, in MASTER_PLAYBOOK.md; the inventory reads the workflow as well as the host setting, and a required check tied to no source app is an inventory finding. R02 step 1 is split into parts, scans other branches and tags, and says how to run a self-checking scan script. A hit on another branch or tag is cleared only by the security owner, with evidence that the example is inert. The owner-action task goes to the human owner in R02, R04 and the main chain. R03 and R04 count configuration files, such as a scanner's, as part of a test gate. Smaller wording changes in R05, R06, R07, the dry run and the small-estate path. No rule, authority or check was loosened. What an adopter must do: nothing; it is not released.

Version 0.1.0-rc.3, 22 December 2026. Adds one severity table in MASTER_PLAYBOOK.md, with who sets and who may lower a level and a rating rule for a missing or optional required check; R01 and the estate inventory record the required checks and whether the secret scan is among them; R01 takes the owner's scope, not every repository on the host; R02 names a minimum set of scan categories, including CI workflows and host settings, full-history scanning and a proof that a scanner can find something; one reading list for a first run and for later runs; a small-estate path for the first sweep only in START_HERE.md; a 90-day window and a run-level proxy in R06; a new owner question 11 asks which projects use each shared base repository; severity levels also cover findings that are not missing checks; scan coverage records the commits actually scanned and a positive control with the same configuration; findings carry confidence and owner status; the read-only way to record the steward identity's permissions. Removes the undefined "owner's limit" in R01 and the repeated loop column. No rule, authority or check was loosened. What an adopter must do: nothing; it is not released.

Version 0.1.0-rc.2, 16 December 2026. A refresh of wording, nothing added or removed, so the next candidate number (`core/VERSIONING.md`). AGENTS/README.md follows template v4, whose retry line says an unconfirmed warning goes to the next eligible recipient, not to the deputy. START_HERE.md names the `RECIPES/` folder of the release ZIP, not `recipes/`. Nothing else changed. What an adopter must do: nothing; it is not released.

Version 0.1.0-rc.1. First candidate. Adds the playbook: eight routes, five agent roles files and human cards, eight forms, and the standing documents on the shared templates. Why: a company's existing code needs a schedule and an owner that no single project has. What an adopter must do: nothing yet, it is not released; to try it, follow [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md) in shadow mode. No rule, authority or check was loosened, because nothing existed before.
