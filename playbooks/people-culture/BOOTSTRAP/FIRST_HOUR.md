# First hour

Template: BOOTSTRAP/FIRST_HOUR v1

## Who uses this

Start useful People work without inventing authority.

Use this when setting up People and culture in a new business, or in an existing business with no People playbook installed. For a business with a working HR process, audit only the gaps, keep existing systems, policies and stronger controls, and start from its current joiners, leavers and open requests. DEPLOYMENT.md has the first-week plan, capability register and phase gates; this file is the day-one interview.

## Owner questions, with safe defaults

| # | Question | Safe default if unanswered |
|---|---|---|
| 1 | Who is each person in "People and routes" in AGENTS/README.md, the independent person included? | Nothing goes live until every row has a name |
| 2 | Which legal entity and which jurisdictions does People cover, and who is the accountable people owner? | `OWNER_UNCONFIRMED`; read-only work on records the owner has shared; every human-facing route held; one entity at a time |
| 3 | Are there human staff, contractors or only agents? | Assume human staff may exist; treat every record as personal data until shown otherwise; R02, R06 to R08 stay disabled until confirmed |
| 4 | Which system is the HR record of truth, and what access does People have? | No HR system confirmed: no new HR database or spreadsheet copy; People works only from what the owner shares, read-only, and records "HR system: none confirmed" as a decision item |
| 5 | Who is the qualified HR or employment law adviser (internal, consultancy or solicitor)? | No adviser: no human-facing route leaves SHADOW; any question about contracts, status, right to work, discipline or dismissal is held with "adviser needed"; nothing is presented as legal advice |
| 6 | Which people policies exist, where is the approved version, and what is their effective date? | Treat policies as unknown; never draft from memory as if approved; list policies found with location and date, and mark gaps for the adviser |
| 7 | Who decides what: hiring, offers, pay inputs, people outcomes, accountable role assignment? | Every reserved decision goes to the people owner as a draft; nothing is decided by an agent; offers and pay wait for Finance's exposure check |
| 8 | Where is the agent directory, and who in IT owns identities and access? | Agent directory: IT's identity directory, linked to the People role register by principal ID; if none exists, IT is asked to create one before any agent role is assigned; People never holds grant rights |
| 9 | Where does the role register live? | A role register page in the existing task board or wiki, owned by People, with role ID, owner, holder principal ID, accountable flag and review date; no personal data beyond the holder reference |
| 10 | Where is the restricted case record, and who is the case handler? | No restricted record: R07 disabled; any case raised goes straight to the people owner by the urgent path; nothing written to shared records, memory or chat |
| 11 | Who runs payroll, and what is the cut-off? | People has no payroll access; starters and leavers are sent to the payroll owner as approved inputs only; cut-off marked "to confirm" and raised in the first digest |
| 12 | Which monitoring, retention and candidate data rules apply? | No individual activity metrics; no monitoring data used about anyone; candidate data kept only in the HR system or the owner's existing store, deletion date "to confirm with adviser" |
| 13 | Who can be the independent reviewer for material agent role decisions? | No independent reviewer: material agent role decisions held, the owner decides on raw source evidence; routine logistics continue |

## Answers from existing records

**The owner need not fill in a form to start.** The Lead derives answers from existing records (contracts folder, HR system, payroll reports, identity directory, task board), labels missing facts, and starts safe read-only work. Ask only the question that blocks the next useful action; batch the rest into one decision request.

## First-hour checklist

- [ ] Entity, jurisdictions and people owner recorded, or marked unconfirmed
- [ ] Authoritative systems listed (HR record, identity directory, payroll, task board, learning, restricted case record) with actual access level for each
- [ ] Confirmed that agents hold no write access to HR sensitive fields, payroll, identity grants or the case record
- [ ] Adviser named, or the gap recorded and human-facing routes held
- [ ] Role register draft started from existing records: every role, holder, owner, accountable flag ([role card](../FORMS/ROLE_CARD.md) for any role with no definition)
- [ ] Joiners and leavers for the next 30 days listed, with access requests and revocation deadlines ([onboarding plan](../FORMS/ONBOARDING_PLAN.md), [offboarding checklist](../FORMS/OFFBOARDING_CHECKLIST.md))
- [ ] Stale access check requested from IT for every leaver in the last 90 days
- [ ] Single points of knowledge and authority noted for the first [skills and succession matrix](../FORMS/SKILLS_AND_SUCCESSION_MATRIX.md)
- [ ] [Management overhead log](../FORMS/MANAGEMENT_OVERHEAD_LOG.md) started for every agent role
- [ ] Set up the update check: the shared recipe [stay-current](../../../recipes/stay-current/RECIPE.md), weekly or daily as the owner chooses
- [ ] If more than one agent or session works for the owner: set up the shared page, the list of decisions, a chair and an outside reviewer in ten minutes ([set-up page](../../../recipes/work-with-other-agents/templates/SET_UP_IN_TEN_MINUTES.md); in the ZIP: `RECIPES/work-with-other-agents/templates/SET_UP_IN_TEN_MINUTES.md`)
- [ ] Decision request sent to the owner with only the blocking questions

## Before any route leaves SHADOW

- [ ] The first-week setup of GOALS, LOOPS and GRAPHS in MASTER_PLAYBOOK.md is complete, with evidence
- [ ] Authenticated mandate and private profile (CONFIG) loaded; null fields block their routes
- [ ] Route to be enabled has passed its installation gate (DEPLOYMENT.md), tested on synthetic records only
- [ ] Adviser has confirmed jurisdiction rules for any human-facing route
- [ ] Credential isolation CI-01 to CI-10 passed for the People agent before any connector
- [ ] Recipient allowlist from the HR record, approved templates, and rate and budget caps set for P1 logistics
- [ ] Independent reviewer named (different identity; for agent role decisions preferably a different vendor)
- [ ] Urgent path and human backup named with realistic coverage hours
- [ ] Data policy for model providers agreed: no candidate, employee or case data beyond what the owner approves

## Drafts and ticking a box

The list "Before any route leaves SHADOW" is not needed for read-only work. It applies before the first live action.

These depend on the route being enabled and cannot be replaced by ticking a box. Attach evidence to the existing task board; the checklist is a record, not an authority.
