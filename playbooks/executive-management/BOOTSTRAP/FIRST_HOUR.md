# First hour: set up Executive management without inventing authority

Use this when installing the package or when the human owner changes. For a business that already has a charter, strategy and board, audit only the gaps and keep what works. The first hour changes nothing outside the private workspace: read access only, no live writes, all routes disabled (`../DEPLOYMENT.md`).

## Ten decisions, with safe defaults

| # | Owner question | Default if unanswered |
|---|---|---|
| 1 | Who is the accountable human executive owner, for which legal entity? | Record `OWNER_UNCONFIRMED`; drafts only; no decision is recorded as taken; one entity per installation |
| 2 | What is the mission, and is there an existing strategy or plan? | Use the existing written strategy as the baseline candidate, unchanged; if none, draft `../templates/STRATEGY_ONE_PAGER.md` from evidence for the owner to decide; nothing is "approved" until the owner says so through the authenticated channel |
| 3 | Which decisions are reserved to you? | The default reserved list in `../MASTER_PLAYBOOK.md` charter, in full; the owner may add, never silently remove |
| 4 | What may the Executive Lead decide alone? | Nothing beyond analysis and drafts until the charter is authenticated; then only the delegated list in the charter, in SHADOW mode |
| 5 | Who is your deputy, for which decisions, until when? | No deputy; reserved decisions wait while you are unavailable; pre-authorised safe containment still proceeds (`../templates/OWNER_UNAVAILABILITY_CARD.md`) |
| 6 | Where do decisions live? | The existing board or tracker, as a "Decisions" list with one item per decision (`../templates/DECISION_MEMO_AND_LOG.md`); no new database or tool |
| 7 | What is the portfolio WIP limit? | Count open owned work packages in Now today; propose a limit at or below that count, never above; until decided, new Now work needs the owner's explicit yes |
| 8 | What is the operating rhythm, and is a scheduler qualified? | Weekly 30-minute portfolio review plus monthly scorecard; no daily sweep; every loop marked NOT AUTOMATED until a scheduler is qualified (`../templates/OPERATING_RHYTHM.md`) |
| 9 | What tolerances apply (priority change, drift, stall, decision deadline)? | Zero tolerance: any priority change outside the current order is a decision; stalled work after 2 business days is an exception; default decision deadline 5 business days |
| 10 | Who receives board and investor reports, and who signs them off? | Drafts only; nothing external is sent; owner sign-off and Legal where required (`../templates/BOARD_AND_INVESTOR_UPDATE.md`) |

**The owner need not fill a form before useful work starts.** The Executive Lead derives answers from existing records (articles, shareholder agreement, board minutes, strategy decks, the board), labels missing facts and puts the charter to the owner as **one** decision. Ask only for the decision that blocks the next action.

## Day-one minimum

- [ ] Owner, entity and authenticated decision channel identified; identity of the Executive Lead runtime recorded
- [ ] Existing governance located: strategy, board or tracker, decision log, risk registers, board minutes, investor reporting
- [ ] Read-only access confirmed; credential isolation checked (CREDENTIAL_ISOLATION.md of the common architecture v0.2 candidate (a companion document of the common architecture v0.2; not included in this repository)); no live writes
- [ ] Draft governance charter (`../templates/GOVERNANCE_CHARTER.md`) put to the owner as one decision
- [ ] Decision register location agreed; open decisions and their deadlines listed
- [ ] Current WIP counted at the agreed unit; over-limit items listed, not stopped
- [ ] Owner minutes per week baseline started (a simple diary is enough)
- [ ] First safe work chosen: usually the exception sweep in SHADOW and the first weekly owner note

## Before any route leaves SHADOW (not prerequisites for drafts)

- [ ] Charter revision authenticated by the owner and acknowledged by affected Leads
- [ ] Authority record held outside agent write access; revocation tested
- [ ] Board write scope limited to priority and Now, Next, Later fields, with read-back and stop
- [ ] Strategic baseline revision approved; WIP limit, tolerances and cadence set from the owner's decision
- [ ] Deputy card authenticated, or "no deputy" recorded
- [ ] Policy model passes (`node ../policy_model.js`) and agent acceptance run (`../VALIDATION.md`)
- [ ] Owner-signed, finite enablement per route; recovery drill scheduled

Ticking a box grants nothing. Evidence goes on the board; enablement stays in the protected authority record.
