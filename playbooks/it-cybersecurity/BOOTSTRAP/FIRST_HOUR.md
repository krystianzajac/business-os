# First hour

Template: BOOTSTRAP/FIRST_HOUR v1

## Who uses this

Use this when setting up IT and cybersecurity in a new business, or in an existing business with no IT playbook installed. For a business with working IT, audit only the gaps and keep existing stronger controls and systems. The first hour changes nothing outside the private workspace: read access only, no live writes, every route DISABLED/SHADOW. `../DEPLOYMENT.md` has the first week, capability register and phased enablement; this file is the day-one interview.

## Owner questions, with safe defaults

| # | Question | Safe default if unanswered |
|---|---|---|
| 1 | Who is each person in "People and routes" in AGENTS/README.md, the independent person included? | Nothing goes live until every row has a name |
| 2 | Which legal entity (or entities), and who is the security owner? | `OWNER_UNCONFIRMED`; read-only inventory and gap work only; no route enabled; one entity per installation, never aggregated |
| 3 | Who is the credential owner (a person or contracted provider, not the security owner's own requests)? | No agent identity is issued, widened or reissued. Existing agent runtimes keep their current access until reviewed, but any found on a human or shared credential stop consequential work and are raised the same day |
| 4 | Which identity provider is authoritative for people, and is multi-factor authentication enforced? | Treat the office suite or main sign-in system as the directory, read-only; MFA status "unknown" until read back; no second directory built |
| 5 | Who issues agent credentials, and can agents modify the issuer? | No issuer assumed. No new tokens; renewal only at the same scope by the credential owner by hand; record "issuer not established" as a blocker for IT03 |
| 6 | What isolation is actually available for agents (shared OS account, separate OS user or container, separate host)? | Assume P0 at best until proven by CI-01 to CI-10 in the actual execution context. P0 runtimes do non-consequential work only; consequential routes need P1 or stronger |
| 7 | Is the code host protected (required review, required checks, no force push to protected branches, restricted workflow permissions, environment protection)? | Unknown until read back from the provider. No route may cite protection as a boundary until it is read back; missing protection is a finding, not a fix agents make |
| 8 | What is backed up, who can delete backups, and when was the last successful restore? | Every system "not tested". No restore of any kind without exact human authority; schedule a restore drill of the top system (`../FORMS/BACKUP_RESTORE_TEST_RECORD.md`) |
| 9 | Who is incident commander and deputy, what are actual human cover hours, and what is the out-of-band channel? | Security owner as commander; deputy "unassigned" is recorded as a gap; coverage stated as business hours only; high-risk routes stay held until a deputy and tested channel exist |
| 10 | Which model providers and agent platforms are in use, on which plans, and do their terms permit automated use? | Only providers already in use stay in use, for data they already receive; no new provider and no higher data class until IT09 is done (`../FORMS/SUPPLIER_MODEL_PROVIDER_QUESTIONNAIRE.md`); agents never accept terms |
| 11 | What data classes exist, and who is the data steward? | Treat customer, employee and financial data as confidential; no knowledge-search index across sources until access is enforced at query time (IT10) |
| 12 | Which recovery objectives and risk thresholds apply? | None assumed; report actuals and label objectives "not set"; raise one decision |
| 13 | Is any security testing, phishing simulation or host reboot wanted? | No. Testing needs exact written scope; M1 and M2 stay disabled |

### Without a form

**The owner need not fill in a form to start.** The IT Lead derives answers from existing records (identity provider, device management, code host settings, cloud console, finance subscriptions, contracts), labels missing facts and starts safe read-only work. Ask only the question that blocks the next useful action; usually the first is 3 (credential owner) or 9 (deputy and channel). Batch the rest into one decision request.

## First-hour checklist

- [ ] Own effective identity probed: which account, scopes and host principal you actually run as, and which other credentials are reachable. Anything reachable that is not yours is reported as a suspected exposure, untouched
- [ ] Confirmed no live writes; every route DISABLED/SHADOW; null config fields block their routes
- [ ] Entity, security owner, credential owner, commander and deputy recorded, or marked unconfirmed
- [ ] First asset and SaaS register sync started, including every agent runtime and model provider (`../FORMS/ASSET_AND_SAAS_REGISTER.md`)
- [ ] Identity census: each agent runtime's identity, credential source and isolation profile, in exact words; human or shared credentials listed as the first fix
- [ ] Code host and CI protection read back from the provider for every repository an agent can write to
- [ ] Every machine agents run on listed, with who is told when its disk or memory runs low, or `NOT_AUTOMATED` as a gap (IT06, machine health)
- [ ] Backup inventory: systems, deletion rights, last restore, or "not tested"
- [ ] Out-of-band channel identified and a test alert planned
- [ ] Risk list started: agents on human credentials, admin accounts without MFA, untested backups, unknown model provider terms, missing protection
- [ ] Set up the update check: the shared recipe [stay-current](../../../recipes/stay-current/RECIPE.md), weekly or daily as the owner chooses
- [ ] If more than one agent or session works for the owner: set up the shared page, the list of decisions, a chair and an outside reviewer in ten minutes ([set-up page](../../../recipes/work-with-other-agents/templates/SET_UP_IN_TEN_MINUTES.md); in the ZIP: `RECIPES/work-with-other-agents/templates/SET_UP_IN_TEN_MINUTES.md`)
- [ ] Decision request sent to the security owner with only the blocking questions

## Before any route leaves SHADOW

- [ ] The first-week setup of GOALS, LOOPS and GRAPHS in MASTER_PLAYBOOK.md is complete, with evidence
- [ ] Authenticated mandate and private profile (CONFIG) loaded; policy epoch and revocation list references set
- [ ] Credential owner and issuer established; issuance policy (issuer, scopes, lifetimes, approvers) decided by humans
- [ ] Each acting runtime has its own identity and a complete issuance record with CI-01 to CI-10 observed, revocation tested and profile proven (`../FORMS/AGENT_CREDENTIAL_ISSUANCE_RECORD.md`)
- [ ] Code host protection read back and present wherever a route cites it
- [ ] Audit logs flow to a store agents can append to but not alter
- [ ] Watchdog outside the agents it watches; schedulers real or loops marked NOT AUTOMATED
- [ ] Machine health (IT06) on every machine an acting runtime uses: floors and fastest fall set for disk and memory; a low, a fast-falling and a missing reading each shown to reach the owner; heavy work shown to stop itself
- [ ] Native provider spend caps set where available
- [ ] Emergency stop tested: security owner and deputy can revoke route authority at the issuer with read-back
- [ ] For containment: allowlist rate limit, break-glass reference and false-positive reversal tested in SHADOW
- [ ] For restores: one drill passed with "data, never old authority" checks
- [ ] Route to be enabled has passed its installation gate (`../DEPLOYMENT.md`)

## Drafts and ticking a box

The first-hour checklist is the day-one minimum: safe work can begin once it is done. The checks under "Before any route leaves SHADOW" are not needed for read-only work. These depend on the route being enabled and cannot be replaced by ticking a box. Attach evidence to the existing board; the checklist is a record, not an authority.
