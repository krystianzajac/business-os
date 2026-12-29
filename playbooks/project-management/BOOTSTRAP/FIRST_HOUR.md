# First hour

Template: BOOTSTRAP/FIRST_HOUR v1

## Who uses this

Set up project management without inventing capacity or authority. Use this when installing the package, or when a business with projects already running adopts it. For a business with a working board and delivery habits, audit only the gaps and keep what works. The first hour changes nothing outside the private workspace: read access only, no live writes, all routes in SHADOW (`../DEPLOYMENT.md`).

## Owner questions, with safe defaults

| # | Question | Safe default if unanswered |
|---|---|---|
| 1 | Who is each person in "People and routes" in AGENTS/README.md, the independent person included? | Nothing goes live until every row has a name |
| 2 | Which legal entity, and who is the sponsor of each running project? | Record `OWNER_UNCONFIRMED` per project; plans and drafts only; one entity per installation |
| 3 | Which board is the single source of work? | The existing board, unchanged; no second tracker. If none, a plain list in the private workspace with no notifications (`../FORMS/CAPACITY_AND_WIP_BOARD_RULES.md` section 1) |
| 4 | What does each board column mean, and which automations fire? | Map columns to record states read-only; every automation is untrusted until its effect is tested; no agent writes to items with untested triggers |
| 5 | What is the WIP limit, and who sets it? | Executive sets it. Until decided: count open owned work packages today and propose a limit at or below that count; no new start without the Executive owner's explicit yes |
| 6 | What is the operating rhythm, and where is each function's backlog, who decides on it and how often is it groomed? | Fit Executive's: daily exception sweep (NOT AUTOMATED until a scheduler is qualified; name who starts it), weekly status issued before the weekly portfolio review (`../FORMS/WEEKLY_STATUS_REPORT.md`); each function's existing backlog list, groomed weekly by its owner |
| 7 | What is the baseline policy? | Original baseline frozen at charter ratification; changed only by change request with an authenticated decision; tolerance zero business days on committed milestones until Executive sets one (`../FORMS/CHANGE_REQUEST.md`) |
| 8 | Who accepts outcomes, per project and deliverable? | None assumed. Without a named acceptance owner, work can reach verified but never completed; the gap is shown on the status report |
| 9 | Who confirms capacity, for which teams? | No capacity asserted. Each resource owner confirms reservations; unconfirmed work stays proposed |
| 10 | Who reviews, and how many open reviews may each reviewer hold? | Every package names a reviewer at start; review queue limit 2 per reviewer until the function owner sets one; no self-review |
| 11 | Where do decisions go? | Executive's one decision queue for anything beyond PM mandate; project decision log holds pointers only (`../FORMS/PROJECT_DECISION_LOG.md`) |
| 12 | Which functions exist, and who stands in for missing ones? | Named accountable human for each relevant missing function, or N/A with a reason; Legal, Finance and IT dependencies are never assumed N/A when personal data, money or systems are touched |
| 13 | What may PM agents write, and to whom may they send? | Nothing live. Drafts and internal SHADOW views only; no messages to customers, suppliers or external parties |

### Without a form

**The owner need not fill a form before useful work starts.** The PM Lead derives answers from the existing board, charters, Executive's baseline and decision log, labels missing facts, and puts only the blocking question to the owner. Usually the first blocking question is 5 (WIP limit) or 8 (acceptance owner).

## First-hour checklist

- [ ] Entity, Executive owner and authenticated decision channel identified; PM Lead identity recorded
- [ ] Read-only access to the board confirmed; credential isolation checked (each agent identity can reach only the credentials its role needs)
- [ ] Board columns mapped to record states; automations listed, none trusted yet
- [ ] Inventory: running projects with sponsor, acceptance owner and baseline; overdue or unowned work packages; disputed baselines; critical blockers
- [ ] WIP counted at the agreed unit; over-limit items listed, not stopped
- [ ] Finished-but-unowned check run; each item listed with a proposed next owner
- [ ] Each function's backlog located, with its owner and grooming rhythm recorded (weekly by default, common §10); ideas captured, none started
- [ ] Waiting counted by where the next step sits, including other functions
- [ ] One exception queue presented to the owner (`../START_HERE.md`)
- [ ] Set up the update check: the shared recipe [stay-current](../../../recipes/stay-current/RECIPE.md), weekly or daily as the owner chooses
- [ ] If more than one agent or session works for the owner: set up the shared page, the list of decisions, a chair and an outside reviewer in ten minutes ([set-up page](../../../recipes/work-with-other-agents/templates/SET_UP_IN_TEN_MINUTES.md); in the ZIP: `RECIPES/work-with-other-agents/templates/SET_UP_IN_TEN_MINUTES.md`)
- [ ] First safe work chosen: usually the daily sweep and the first weekly status in SHADOW

## Before any route leaves SHADOW

- [ ] The first-week setup of GOALS, LOOPS and GRAPHS in MASTER_PLAYBOOK.md is complete, with evidence
- [ ] WIP limit, tolerances and rhythm set by the Executive owner's authenticated decision
- [ ] Baseline policy and acceptance owners recorded for each live project
- [ ] Board write scope limited to metadata fields, automations tested in a test space, read-back and stop proven
- [ ] Authority record held outside agent write access; revocation tested
- [ ] Independent reviewer identity separate from the Lead
- [ ] `node ../reference_checks.js` passes and agent acceptance scenarios run (`../VALIDATION.md`)
- [ ] Owner-signed, finite enablement per route; recovery drill scheduled

## Drafts and ticking a box

These conditions are not prerequisites for drafts. Ticking a box grants nothing. Evidence goes on the board; enablement stays in the protected authority record.
