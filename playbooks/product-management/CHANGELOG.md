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

Version v0.1.0, 30 December 2026. First release. The folder moves from `candidates/product-management` to `playbooks/product-management`. `policy_model.py --package` checks the files of the download, with the list of its bundled recipes. The playbook now carries what the released playbooks share: the core rules "A person's decision is final", "Talk to the other agents yourself" and "Start with FOR YOU"; no questions about an agent's own work and no unrequested caveats; the shared recipes with their place on the first page and in the cookbook; the first-hour lines for the update check and for agents that work together; the four working principles; the weekly retro and the capture step for the Intangible Assets Register. The shared recipe `brief-and-scope` is an optional reference. It is not required: no extra step or gate is added. No rule, authority or check is loosened or removed. It requires the released shared contract (v0.1 as released in core 0.1.2, with its durable memory and stops and approval gates modules), compared rule by rule; what it took from the v0.2 candidate is written in its own rules, mainly rule 14 of CORE_RULES.md and, in CONTROL_AND_INTERFACES.md, the rules shared with every function and the handovers and states. What an adopter must do: to take it up, follow [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md) in shadow mode.

Version 0.1.0-rc.1. First candidate. Adds the playbook: eight routes (a goal and the customer problems, ideas and their score, learning, small bets, requirements, roadmap, launch gates, review and stopping), four agent roles and human cards, eight forms with invented examples, and a small offline model of the experiment pass rule, the idea score and the gate decision. Why: a business, including a one-person business, needs a way to decide what to offer next and to stop what does not work, with nothing started on an idea the owner has not chosen. The idea score is refused when the calculation does not give a finite number, even from finite inputs. What an adopter must do: nothing yet, it is not released; to try it, follow [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md) in shadow mode. No rule, authority or check was loosened, because nothing existed before.


Weekly retro: the retro section now says to hold one every week with the shared recipe `weekly-retro`, which has its own check, and the recipe is in the recipe table and the registry list. The reference to "proposed separately" is removed.