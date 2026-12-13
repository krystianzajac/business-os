# First hour: set up project management without inventing capacity or authority

Use this when installing the package, or when a business with projects already running adopts it. For a business with a working board and delivery habits, audit only the gaps and keep what works. The first hour changes nothing outside the private workspace: read access only, no live writes, all routes in SHADOW (`../DEPLOYMENT.md`).

## Twelve decisions, with safe defaults

| # | Owner question | Default if unanswered |
|---|---|---|
| 1 | Which legal entity, and who is the sponsor of each running project? | Record `OWNER_UNCONFIRMED` per project; plans and drafts only; one entity per installation |
| 2 | Which board is the single source of work? | The existing board, unchanged; no second tracker. If none, a plain list in the private workspace with no notifications (`../templates/CAPACITY_AND_WIP_BOARD_RULES.md` section 1) |
| 3 | What does each board column mean, and which automations fire? | Map columns to record states read-only; every automation is untrusted until its effect is tested; no agent writes to items with untested triggers |
| 4 | What is the WIP limit, and who sets it? | Executive sets it (ADR-028). Until decided: count open owned work packages today and propose a limit at or below that count; no new start without the Executive owner's explicit yes |
| 5 | What is the operating rhythm, and where is each function's backlog, who decides on it and how often is it groomed? | Fit Executive's: daily exception sweep (NOT AUTOMATED until a scheduler is qualified; name who starts it), weekly status issued before the weekly portfolio review (`../templates/WEEKLY_STATUS_REPORT.md`); each function's existing backlog list, groomed weekly by its owner |
| 6 | What is the baseline policy? | Original baseline frozen at charter ratification; changed only by change request with an authenticated decision; tolerance zero business days on committed milestones until Executive sets one (`../templates/CHANGE_REQUEST.md`) |
| 7 | Who accepts outcomes, per project and deliverable? | None assumed. Without a named acceptance owner, work can reach verified but never completed; the gap is shown on the status report |
| 8 | Who confirms capacity, for which teams? | No capacity asserted. Each resource owner confirms reservations; unconfirmed work stays proposed |
| 9 | Who reviews, and how many open reviews may each reviewer hold? | Every package names a reviewer at start; review queue limit 2 per reviewer until the function owner sets one; no self-review |
| 10 | Where do decisions go? | Executive's one decision queue for anything beyond PM mandate; project decision log holds pointers only (`../templates/PROJECT_DECISION_LOG.md`) |
| 11 | Which functions exist, and who stands in for missing ones? | Named accountable human for each relevant missing function, or N/A with a reason; Legal, Finance and IT dependencies are never assumed N/A when personal data, money or systems are touched |
| 12 | What may PM agents write, and to whom may they send? | Nothing live. Drafts and internal SHADOW views only; no messages to customers, suppliers or external parties |

**The owner need not fill a form before useful work starts.** The PM Lead derives answers from the existing board, charters, Executive's baseline and decision log, labels missing facts, and puts only the blocking question to the owner. Usually the first blocking question is 4 (WIP limit) or 7 (acceptance owner).

## Day-one minimum

- [ ] Entity, Executive owner and authenticated decision channel identified; PM Lead identity recorded
- [ ] Read-only access to the board confirmed; credential isolation checked (CREDENTIAL_ISOLATION.md of the common architecture v0.2 candidate (a companion document of the common architecture v0.2; not included in this repository))
- [ ] Board columns mapped to record states; automations listed, none trusted yet
- [ ] Inventory: running projects with sponsor, acceptance owner and baseline; overdue or unowned work packages; disputed baselines; critical blockers
- [ ] WIP counted at the agreed unit; over-limit items listed, not stopped
- [ ] Finished-but-unowned check run; each item listed with a proposed next owner
- [ ] Each function's backlog located, with its owner and grooming rhythm recorded (weekly by default, common §10); ideas captured, none started
- [ ] Waiting counted by where the next step sits, including other functions
- [ ] One exception queue presented to the owner (`../START_HERE.md`)
- [ ] First safe work chosen: usually the daily sweep and the first weekly status in SHADOW

## Before any route leaves SHADOW (not prerequisites for drafts)

- [ ] WIP limit, tolerances and rhythm set by the Executive owner's authenticated decision
- [ ] Baseline policy and acceptance owners recorded for each live project
- [ ] Board write scope limited to metadata fields, automations tested in a test space, read-back and stop proven
- [ ] Authority record held outside agent write access; revocation tested
- [ ] Independent reviewer identity separate from the Lead
- [ ] `node ../reference_checks.js` passes and agent acceptance scenarios run (`../VALIDATION.md`)
- [ ] Owner-signed, finite enablement per route; recovery drill scheduled

Ticking a box grants nothing. Evidence goes on the board; enablement stays in the protected authority record.
