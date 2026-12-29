# First hour

Template: BOOTSTRAP/FIRST_HOUR v1

## Who uses this

Start useful legal work without inventing authority or advice. Use this when setting up Legal in a new business, or in an existing business with no legal playbook installed. For a business with a working legal process, audit only the gaps, keep existing registers, advisers and systems, and start from its current deadlines and matters. DEPLOYMENT.md has the first-week plan and phase gates; this file is the day-one interview. Nothing here is legal advice, and jurisdiction is never inferred: it is stated by the owner and confirmed by a qualified person. The first hour changes nothing outside the private workspace.

## Owner questions, with safe defaults

| # | Question | Safe default if unanswered |
|---|---|---|
| 1 | Who is each person in "People and routes" in AGENTS/README.md, the independent person included? | Nothing goes live until every row has a name |
| 2 | Which legal entity (or entities) does Legal cover, and who is the human legal owner? | `OWNER_UNCONFIRMED`; read-only work on documents the owner has already shared; one entity at a time; nothing crosses an entity |
| 3 | Which jurisdictions apply (incorporation, customers, staff, data, governing law in key contracts)? | Jurisdiction `UNKNOWN`; research may be gathered but every output is held from reliance until a qualified owner confirms; no assumption that one UK nation's law covers another |
| 4 | Who is the qualified owner or external counsel, for which matter types and jurisdictions, and how are they instructed? | No qualified owner: every LC2 and LC3 item holds at "awaiting qualified review" and the owner is told in the first note; agents never fill the gap |
| 5 | Who are the authorised signatories per entity, for which document classes and up to what value? | No agent signs ever; until a matrix exists only the legal owner signs, and every signature-ready item goes to them with the frozen hash (`FORMS/SIGNATURE_AUTHORITY_MATRIX.md`) |
| 6 | Where do contracts, statutory records and terms acceptances actually live (drive, contract system, e-signature tool, inboxes)? | Read-only discovery of what is shared; no new contract system, document store or board; registers start in one existing spreadsheet or board |
| 7 | Who is the data protection lead (and any designated data protection officer), and who keeps the data inventory? | Privacy owner `UNCONFIRMED`; records of processing drafted by reference to whatever inventory exists, labelled draft; no lawful basis, DPIA or transfer conclusion recorded as decided |
| 8 | What insurance is held (for example professional indemnity, cyber, employers' liability), who holds the wording, and what are the notification conditions? | Treat notification conditions as unknown; record every policy as "conditions to confirm with broker"; any potential claim goes to the legal owner the same day |
| 9 | Who is the company secretary, or who files with the company registry? | Statutory calendar drafted from the public register, every date marked "to confirm from official source"; agents file nothing |
| 10 | Are there open disputes, claims, regulator contacts, incidents or legal holds? | Assume possibly yes: ask once, then treat any document mentioning a claim or hold as subject to hold until the qualified owner says otherwise; no deletion anywhere in scope |
| 11 | Which tools, platforms and data sources do agents use, and have their terms been checked for automated use? | Every one `UNCHECKED`; unattended reliance blocked; one decision list to the owner (L04, `FORMS/IP_AND_LICENCE_REGISTER.md`) |
| 12 | What alert lead time and escalation window should deadline alerts use? | Alert lead days and escalation hours stay null in CONFIG, so the sweep runs only when a human starts it and alerts at the earliest computed date; no coverage claim |
| 13 | Who may receive legal material (privilege group, board, other functions), and through which channel? | Legal owner only; everything INTERNAL or higher; nothing external; nothing marked PRIVILEGED is shared until the qualified owner names the privilege group |

### Without a form

**The owner need not fill in a form to start.** The Lead derives answers from existing records (signed contracts, the public company register, engagement letters, insurance schedules, the e-signature account's document list), labels missing facts and starts safe read-only work. Ask only the question that blocks the next useful action; batch the rest into one decision request.

## First-hour checklist

- [ ] Entity, legal owner and jurisdictions recorded, or marked unconfirmed
- [ ] Confirmed that agent identities hold no e-signature, filing, regulator or court portal, outbound legal mailbox, vendor sign-up or payment credential, and no browser session that can reach an "I agree" control
- [ ] Locations of contracts, statutory records and terms acceptances listed, with actual access level for each
- [ ] Qualified owner, signatories, company secretary, data protection lead and insurer or broker listed; gaps marked
- [ ] Every obligation due in the next 90 days listed from what can be read today (`FORMS/OBLIGATIONS_AND_RENEWALS_REGISTER.md`), each with a source pointer and computed action date marked "to confirm"
- [ ] Auto-renewals and notice windows in the current contracts flagged
- [ ] Open matters and any holds recorded; deletion jobs in scope paused or confirmed to check holds
- [ ] Tools and data sources used by agents listed with terms status
- [ ] One short note to the owner: the 90-day list, the gaps and only the blocking questions
- [ ] Set up the update check: the shared recipe [stay-current](../../../recipes/stay-current/RECIPE.md), weekly or daily as the owner chooses
- [ ] If more than one agent or session works for the owner: set up the shared page, the list of decisions, a chair and an outside reviewer in ten minutes ([set-up page](../../../recipes/work-with-other-agents/templates/SET_UP_IN_TEN_MINUTES.md); in the ZIP: `RECIPES/work-with-other-agents/templates/SET_UP_IN_TEN_MINUTES.md`)
- [ ] First safe work chosen: the 90-day list as the first useful output, then one deadline sweep and one contract review in SHADOW ([DEPLOYMENT.md](../DEPLOYMENT.md))

## Before any route leaves SHADOW

- [ ] The first-week setup of GOALS, LOOPS and GRAPHS in MASTER_PLAYBOOK.md is complete, with evidence
- [ ] Authenticated mandate and private profile (CONFIG) loaded; null fields block their routes; `agent_may_accept_terms` and `agent_may_sign_or_file` remain false
- [ ] Qualified owner confirmed in writing for each jurisdiction and matter type in use
- [ ] Signature authority matrix approved by the board or owner and recorded
- [ ] Clause positions and NDA positions approved by the qualified owner before any comparison relies on them
- [ ] Authoritative source list per regime confirmed by the qualified owner (L07)
- [ ] Privilege group and confidentiality classes configured; access logged
- [ ] Route to be enabled has passed its installation gate (DEPLOYMENT.md), including a negative test that the agent cannot accept terms in a browser
- [ ] Named human backups for legal owner, qualified owner and signatories, with realistic availability near deadlines
- [ ] Data policy for model providers agreed: no privileged, restricted or personal data beyond what the owner approves

## Drafts and ticking a box

The conditions under "Before any route leaves SHADOW" are for the first live action (not needed for read-only research and drafting). These depend on the route being enabled and cannot be replaced by ticking a box. Attach evidence to the existing board; the checklist is a record, not an authority.
