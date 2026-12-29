# First hour

Template: BOOTSTRAP/FIRST_HOUR v1

## Who uses this

First hour: start useful CX work without inventing authority. Use this when setting up Customer experience in a new business, or in an existing business with no CX playbook installed. For a business with a working support operation, audit only the gaps, keep existing tools and stronger controls, and start from its current queue. DEPLOYMENT.md has the first-week plan and phases; this file is the day-one interview. Record answers in the private profile (PROFILE.template.json copy), never in the package.

Question 1 is the shared question about people. Questions 2 to 13 are specific to customer experience.

## Owner questions, with safe defaults

| # | Question | Safe default if unanswered |
|---|---|---|
| 1 | Who is each person in "People and routes" in AGENTS/README.md, the independent person included? | Nothing goes live until every row has a name |
| 2 | Which entity, products and customers does CX cover, and who is the accountable CX owner? | `OWNER_UNCONFIRMED`; read-only work on records already shared; no customer contact by agents; one entity and tenant at a time |
| 3 | Which channels do customers use today (email, chat, phone, portal, social), and which system is the case record? | Existing helpdesk is the record; no new tracker; agents read and draft only; channels not listed stay out of scope |
| 4 | What are the staffed hours, timezone and holidays, and is there any tested out-of-hours cover? | Assume no out-of-hours cover (`coverage.verified: false`); auto-replies and drafts state staffed hours only; never imply 24/7 |
| 5 | What response times are promised in contracts or published, and which are internal targets? | None promised; draft the [severity matrix](../FORMS/SEVERITY_AND_ESCALATION_MATRIX.md) with every target labelled internal and PROVISIONAL; no times quoted to customers |
| 6 | Who is the incident owner and backup for service, security and product safety incidents, and how are they paged? | Unknown credible harm goes to the accountable CX owner by phone; CX drafts only; no status page or incident email until a communication owner is named |
| 7 | Who may grant refunds, credits, goodwill and replacements, up to what limits (remedy authority register)? | No delegated remedies: every remedy is a draft intent for the contracting owner, with Finance confirming exposure; agents never promise money or replacements |
| 8 | Who owns the contact policy, and who is the relationship owner and deputy (XFI-06)? | CX owns the contact policy by default, with the accountable CX owner as relationship owner until a deputy is named; GTM owns marketing consent within it; discretionary contact by agents disabled |
| 9 | Who is the qualified essential-notice owner, and are there any class rulings for routine service notices? | No class rulings: every essential notice needs that owner's exact approval; if no owner is named, essential notices stay with the existing human process and nothing is sent by agents |
| 10 | What tools and access exist (helpdesk, CRM, KB, status page, telemetry, billing view, survey tool), and with what permissions? | Read-only, least privilege, tenant-scoped; no write connectors; no telemetry or billing access beyond what the owner names |
| 11 | What is the complaint policy (definition, acknowledgement and final response times, escalation route) and any sector rules? | Treat any dissatisfaction as a possible complaint; record date first expressed; acknowledge within 2 business days as an internal target; ask the owner and Legal for binding times |
| 12 | What customer data may reach model providers, and for what purpose? | Minimised, redacted case text only, for drafting; no attachments, telemetry, payment or special category data; privacy owner to confirm |
| 13 | Which known answers may agents send without a human (macro IDs), if any? | None: every reply queued for a human to send; R1 stays DISABLED/SHADOW until the evidence in DEPLOYMENT.md exists |

### Without a form

**The owner need not fill in a form to start.** The Lead derives answers from existing records (terms, help centre, helpdesk configuration, on-call tool, contracts), labels missing facts, and starts safe read-only work. Ask only the question that blocks the next useful action; batch the rest into one decision request.

## First-hour checklist

- [ ] Entity, accountable CX owner, relationship owner and deputy recorded, or marked unconfirmed
- [ ] Case system, channels and staffed hours listed, with actual access level for each tool
- [ ] Confirmed that agents hold no write, send, refund, billing or remote command credentials
- [ ] Open cases inventoried: P0 and P1, cases past any due time, complaints, open remedies and any action with unknown outcome
- [ ] Incident owner and backup named, or the gap raised to the accountable owner the same day
- [ ] Draft severity matrix with all targets marked internal and PROVISIONAL
- [ ] Top contact reasons for the last 90 days pulled from helpdesk tags, as input to the macro library and KB
- [ ] Existing contact rules found (holds, frequency caps, consent) and the owner of each recorded
- [ ] Risk list started: no out-of-hours cover, no named incident owner, remedies granted with no register, surveys or marketing sent during complaints
- [ ] Set up the update check: the shared recipe [stay-current](../../../recipes/stay-current/RECIPE.md), weekly or daily as the owner chooses
- [ ] If more than one agent or session works for the owner: set up the shared page, the list of decisions, a chair and an outside reviewer in ten minutes ([set-up page](../../../recipes/work-with-other-agents/templates/SET_UP_IN_TEN_MINUTES.md); in the ZIP: `RECIPES/work-with-other-agents/templates/SET_UP_IN_TEN_MINUTES.md`)
- [ ] Decision request sent to the owner with only the blocking questions

## Before any route leaves SHADOW

- [ ] The first-week setup of GOALS, LOOPS and GRAPHS in MASTER_PLAYBOOK.md is complete, with evidence
- [ ] Authenticated mandate and private profile loaded; null fields block their routes
- [ ] Severity matrix and macro library approved, with standing-send macro IDs listed in the R1 authority record
- [ ] Remedy authority register approved by the contracting owner; Finance exposure confirmation route tested
- [ ] Contact policy owner, relationship owner, deputy and essential-notice owner named; hold mechanism tested on a synthetic case
- [ ] Coverage tested: page sent to the incident owner and backup out of hours, acknowledgement recorded
- [ ] Route to be enabled has passed its installation gate (DEPLOYMENT.md): scoped identity, limits, stop, revocation, deduplication, read-back and reconciliation tested on sandbox or synthetic data
- [ ] Data policy for model providers agreed with the privacy owner
- [ ] For closure-triggered surveys only: exclusions for complaints, incidents and disputes tested
- [ ] For incident publishing only: communication owner named and class ruling, if any, recorded with expiry

## Recording the checklist

These depend on the route being enabled and cannot be replaced by ticking a box. Attach evidence to the existing CX board; the checklist is a record, not an authority. The conditions under "Before any route leaves SHADOW" are not needed for read-only analysis.
