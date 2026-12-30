# First hour

Template: BOOTSTRAP/FIRST_HOUR v1

## Owner questions, with safe defaults

| # | Question | Safe default if unanswered |
|---|---|---|
| 1 | Who is each person in "People and routes" in AGENTS/README.md, the independent person included? | Nothing goes live until every row has a name |
| 2 | Which source-control host accounts and organisations hold the company's code? | Only those listed are inventoried; anything else found is reported, not scanned |
| 3 | Who owns each repository? | An unnamed owner is a finding routed to the human owner; no routed task is issued for that repository |
| 4 | *Owner decides:* the severity deadlines | Our starting point, not measured, is used in SHADOW only (critical 2 working days, high 10, medium 30, low next planned change or a quarter); nothing is escalated to the Foreman until the owner confirms |
| 5 | *Owner decides:* who merges fix-lane pull requests, and within what scope? | The steward never merges its own work; a person or the owning project merges, or the fix lane stays off |
| 6 | *Owner decides:* how long may an accepted risk last, and who approves it? | Nobody approves; every finding stays open |
| 7 | Which scanners are approved, and what may they cost? | Only scanners already available at no extra cost; no new spend |
| 8 | Which repositories hold customer data, money logic or production access? | All are treated as such: the fix lane stays off for them |
| 9 | Who is the Foreman, and how much project time may the fix lane use? | Missed dates go to the human owner; the fix lane uses none |
| 10 | Is a second model available for the challenge, and who is the independent person for the estate review? | R07 stays DISABLED; no estate review finding is acted on |
| 11 | Which projects use each shared base repository, and which version does each run? | Unknown until a search of the manifests finds the references; nothing is routed to its users |

## First-hour checklist

- [ ] List the repositories the steward can read and compare with the host's own list; note any with no owner
- [ ] Record which scanners run already, where their output lives and what the steward may read
- [ ] Run one inventory and one scan read-only, write the results as Unknown where a source could not be read; run the owner's own tests one at a time, after noting free disk space
- [ ] Record what the steward's identity can do, read only: its installation permissions on the host and each repository's branch protection. The denied attempt (a merge or settings change that is refused) is a later test, run once with the owner watching; until then write "denied attempt: NOT RUN"
- [ ] Set up the update check: the shared recipe [stay-current](../../../recipes/stay-current/RECIPE.md), weekly or daily as the owner chooses
- [ ] If more than one agent or session works for the owner: set up the shared page, the list of decisions, a chair and an outside reviewer in ten minutes (`RECIPES/work-with-other-agents/templates/SET_UP_IN_TEN_MINUTES.md`)
- [ ] Draft the first findings register and name the first safe piece of work: the dry-run dependency update in one low-risk repository

## Before any route leaves SHADOW

- [ ] The first-week setup of GOALS, LOOPS and GRAPHS in MASTER_PLAYBOOK.md is complete, with evidence
- [ ] Every repository has an owner or is a finding, the owner has answered or confirmed the defaults for questions 4 to 6, and the private profile exists
- [ ] The fix reviewer and the independent fallback are named and tested once
- [ ] The merger and the scope in `fix_lane_merge_scope` are recorded by the owner, and the merger is not the steward's identity, or the fix lane stays DISABLED
- [ ] The owner has named the security owner who dispositions repository vulnerabilities
- [ ] A scheduler is tested for each loop that is to be automated; the others are named NOT AUTOMATED with the person who starts them
- [ ] The emergency stop in DEPLOYMENT.md has been tested once
