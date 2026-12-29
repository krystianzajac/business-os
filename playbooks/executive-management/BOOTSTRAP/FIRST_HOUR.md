# First hour

Template: BOOTSTRAP/FIRST_HOUR v1

## Who uses this

Use this when installing the package or when the human owner changes. For a business that already has a charter, strategy and board, audit only the gaps and keep what works. The first hour changes nothing outside the private workspace: read access only, no live writes, all routes disabled ([DEPLOYMENT.md](../DEPLOYMENT.md)).

Set up Executive management without inventing authority.

## Owner questions, with safe defaults

| # | Question | Safe default if unanswered |
|---|---|---|
| 1 | Who is each person in "People and routes" in AGENTS/README.md, the independent person included? | Nothing goes live until every row has a name |
| 2 | Who is the accountable human executive owner, for which legal entity? | Record `OWNER_UNCONFIRMED`; drafts only; no decision is recorded as taken; one entity per installation |
| 3 | What is the mission, and is there an existing strategy or plan? | Use the existing written strategy as the baseline candidate, unchanged; if none, draft `../FORMS/STRATEGY_ONE_PAGER.md` from evidence for the owner to decide; nothing is "approved" until the owner says so through the authenticated channel |
| 4 | Which decisions are reserved to you? | The default reserved list in `../MASTER_PLAYBOOK.md` charter, in full; the owner may add, never silently remove |
| 5 | What may the Executive Lead decide alone? | Nothing beyond analysis and drafts until the charter is authenticated; then only the delegated list in the charter, in SHADOW mode |
| 6 | Who is your deputy, for which decisions, until when? | No deputy; reserved decisions wait while you are unavailable; pre-authorised safe containment still proceeds (`../FORMS/OWNER_UNAVAILABILITY_CARD.md`) |
| 7 | Where do decisions live? | The existing board or tracker, as a "Decisions" list with one item per decision (`../FORMS/DECISION_MEMO_AND_LOG.md`); no new database or tool |
| 8 | What is the portfolio WIP limit? | Count open owned work packages in Now today; propose a limit at or below that count, never above; until decided, new Now work needs the owner's explicit yes |
| 9 | What is the operating rhythm, and is a scheduler qualified? | Weekly 30-minute portfolio review plus monthly scorecard; no daily sweep; every loop marked NOT AUTOMATED until a scheduler is qualified (`../FORMS/OPERATING_RHYTHM.md`) |
| 10 | What tolerances apply (priority change, drift, stall, decision deadline)? | Zero tolerance: any priority change outside the current order is a decision; stalled work after 2 business days is an exception; default decision deadline 5 business days |
| 11 | Who receives board and investor reports, and who signs them off? | Drafts only; nothing external is sent; owner sign-off and Legal where required (`../FORMS/BOARD_AND_INVESTOR_UPDATE.md`) |

### Without a form

**The owner need not fill a form before useful work starts.** The Executive Lead derives answers from existing records (articles, shareholder agreement, board minutes, strategy decks, the board), labels missing facts and puts the charter to the owner as **one** decision. Ask only for the decision that blocks the next action.

## First-hour checklist

- [ ] Owner, entity and authenticated decision channel identified; identity of the Executive Lead runtime recorded
- [ ] Existing governance located: strategy, board or tracker, decision log, risk registers, board minutes, investor reporting
- [ ] Read-only access confirmed; credential isolation checked (each agent identity can reach only the credentials its role needs); no live writes
- [ ] Draft governance charter (`../FORMS/GOVERNANCE_CHARTER.md`) put to the owner as one decision
- [ ] Decision register location agreed; open decisions and their deadlines listed
- [ ] Current WIP counted at the agreed unit; over-limit items listed, not stopped
- [ ] Owner minutes per week baseline started (a simple diary is enough)
- [ ] Set up the update check: the shared recipe [stay-current](../../../recipes/stay-current/RECIPE.md), weekly or daily as the owner chooses
- [ ] If more than one agent or session works for the owner: set up the shared page, the list of decisions, a chair and an outside reviewer in ten minutes ([set-up page](../../../recipes/work-with-other-agents/templates/SET_UP_IN_TEN_MINUTES.md); in the ZIP: `RECIPES/work-with-other-agents/templates/SET_UP_IN_TEN_MINUTES.md`)
- [ ] First safe work chosen: usually the exception sweep in SHADOW and the first weekly owner note

## Before any route leaves SHADOW

- [ ] The first-week setup of GOALS, LOOPS and GRAPHS in MASTER_PLAYBOOK.md is complete, with evidence
- [ ] Charter revision authenticated by the owner and acknowledged by affected Leads
- [ ] Authority record held outside agent write access; revocation tested
- [ ] Board write scope limited to priority and Now, Next, Later fields, with read-back and stop
- [ ] Strategic baseline revision approved; WIP limit, tolerances and cadence set from the owner's decision
- [ ] Deputy card authenticated, or "no deputy" recorded
- [ ] Policy model passes (`node ../policy_model.js`) and agent acceptance run (`../VALIDATION.md`)
- [ ] Owner-signed, finite enablement per route; recovery drill scheduled

## Drafts and ticking a box

These conditions are not prerequisites for drafts. Ticking a box grants nothing. Evidence goes on the board; enablement stays in the protected authority record.
