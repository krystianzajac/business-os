# Routes

Template: ROUTES v1

## Rules for every route

All routes: identify person or role, owner and jurisdiction -> check policy, access, consent or lawful basis, and authority -> prepare with source pointers -> challenge early if material -> freeze the pack -> independent verification -> human decision or authorised execution -> read back -> acknowledge, monitor and learn. Apply CORE_RULES.md and CONTROL_AND_INTERFACES.md. If required evidence is missing, hold the item with owner and due date. No route is enabled by this document.

Every route starts in DISABLED/SHADOW, as in the master playbook (Risk, authority and modes).

## Route index

| ID | Route | Owner | Starting mode | Recipes | Forms |
|---|---|---|---|---|---|
| R01 | Workforce planning and role design | Role owner, Executive for headcount | DISABLED/SHADOW | none | [Role card](FORMS/ROLE_CARD.md), [skills and succession matrix](FORMS/SKILLS_AND_SUCCESSION_MATRIX.md), [management overhead log](FORMS/MANAGEMENT_OVERHEAD_LOG.md) |
| R02 | Recruitment support (human candidates) | Hiring manager | DISABLED/SHADOW | none | [Hiring scorecard and structured interview kit](FORMS/HIRING_SCORECARD_AND_INTERVIEW_KIT.md), [role card](FORMS/ROLE_CARD.md) |
| R03 | Agent performance management and role mobility | Role owner | DISABLED/SHADOW | [qualify-agent-for-role](../../recipes/qualify-agent-for-role/RECIPE.md) | [Agent qualification record](FORMS/AGENT_QUALIFICATION_RECORD.md), [management overhead log](FORMS/MANAGEMENT_OVERHEAD_LOG.md), [role card](FORMS/ROLE_CARD.md), [agent role assignment record](../executive-management/templates/ROLE_ASSIGNMENT_RECORD.md) |
| R04 | Onboarding and offboarding (humans and agents) | Manager or role owner | DISABLED/SHADOW | [onboard-agent-identity](../../recipes/onboard-agent-identity/RECIPE.md) | [Onboarding plan](FORMS/ONBOARDING_PLAN.md), [offboarding checklist with access read-back](FORMS/OFFBOARDING_CHECKLIST.md) |
| R05 | Learning, development and AI literacy | People owner | DISABLED/SHADOW | none | [Training and product knowledge plan](FORMS/TRAINING_AND_KNOWLEDGE_PLAN.md), [onboarding plan](FORMS/ONBOARDING_PLAN.md), [skills and succession matrix](FORMS/SKILLS_AND_SUCCESSION_MATRIX.md) |
| R06 | Feedback and performance support (humans) | Manager | DISABLED/SHADOW | none | [One-to-one and performance review](FORMS/ONE_TO_ONE_AND_PERFORMANCE_REVIEW.md) |
| R09 | Policy and internal communication | Policy owner | DISABLED/SHADOW | none | [Company policy pack](FORMS/COMPANY_POLICY_PACK.md) |
| R10 | Succession, continuity and knowledge transfer | People owner | DISABLED/SHADOW | none | [Skills and succession matrix](FORMS/SKILLS_AND_SUCCESSION_MATRIX.md), [offboarding checklist](FORMS/OFFBOARDING_CHECKLIST.md) |
| R11 | Team experience and culture | People owner | DISABLED/SHADOW | none | [Team experience programme](FORMS/TEAM_EXPERIENCE_PROGRAMME.md) |
| R07 | Employee relations and sensitive cases (optional) | Case handler | DISABLED/SHADOW (optional) | none | none |
| R08 | Pay, benefits and leave administration (optional) | People owner with Finance | DISABLED/SHADOW (optional) | none | [Contractor engagement checklist (UK)](FORMS/CONTRACTOR_ENGAGEMENT_CHECKLIST.md), [pay, benefits and promises review](FORMS/PAY_AND_PROMISES_REVIEW.md) |

## Routes

Each route below keeps its trigger, inputs, steps, what stops it and what needs a person in one paragraph. Forms execute the routes. They grant no authority and change no rule here (index in [FORMS/README.md](FORMS/README.md)). The optional routes, R07 and R08, come last. Route IDs never change.

### R01 Workforce planning and role design

Trigger: approved goal, project charter, leaver, or capacity gap. Prepare role requirements as observable capabilities and outcomes, decision rights, interfaces, required separation of duties and whether the role is accountable. Decide human, agent or mixed by the work's consequence, legal reservations and demonstrated capability, not by cost alone. Compare cumulative demand from all initiatives against the last approved capacity baseline (XFI-04); raise one trade-off to Executive rather than silently rebaselining. Role owner approves the definition; Executive approves headcount and new accountable roles. Output: role register entry (role ID, owner, holder, accountability, required capabilities, authority reference, review policy).

**Next owner.** The role owner approves the definition. Executive approves headcount and new accountable roles.

Forms: [Role card](FORMS/ROLE_CARD.md); [skills and succession matrix](FORMS/SKILLS_AND_SUCCESSION_MATRIX.md) (capacity gaps); [management overhead log](FORMS/MANAGEMENT_OVERHEAD_LOG.md) (human, agent or mixed).

### R02 Recruitment support (human candidates)

Trigger: approved requisition. Draft job descriptions from the role definition in plain inclusive language; check with adviser for jurisdiction. Logistics may run at P1: scheduling, reminders, document collection to the HR system only. Screening is structured against job-related criteria fixed before applications open; every rejection has a human decision and a stated job-related reason available on request. No automated rejection, no inference of protected or sensitive traits, no scraping of personal social media, no use of age, photos or names as features. Candidate data is minimised, retained per policy and deleted on schedule. Offers and pay are human decisions with Finance exposure check. Stop: discriminatory pattern in a fairness sample, data sent to the wrong recipient, missing lawful basis.

**Next owner.** The hiring manager and the people owner. Offers and pay are human decisions.

Forms: [Hiring scorecard and structured interview kit](FORMS/HIRING_SCORECARD_AND_INTERVIEW_KIT.md); [role card](FORMS/ROLE_CARD.md) (source of criteria).

### R03 Agent performance management and role mobility

Applies to AI agents only. Lifecycle: recruit -> qualify -> delegate -> evaluate -> adapt. Records live in the role register and existing task board; IT owns identities.

Recruit. Role owner writes requirements as testable capabilities (for example reads a whole source list, links each statement to its source, keeps to the agreed format, works at the scheduled time, domain skill). An own attributable identity is a precondition for every role, and the rules on checking facts before answering (common architecture section 10) apply to every role. Candidates are compared on demonstrated capability from probes and prior source records. Vendor claims, assumed runtime advantages, benchmark scores outside the role, or the agent's own description of itself are hypotheses until demonstrated. Capability register entry per candidate: platform, plan, terms checked date, probe results, known limits.

Qualify. Controlled demonstration in a sandbox or shadow lane on representative tasks including negative cases (refusal, escalation, ambiguity, injection). Independent verifier records results against the requirements. A failed essential requirement blocks delegation. Credential isolation (CI-01 to CI-10) must pass before any connector access.

Delegate. Assignment record: role ID, holder identity, objectives with measures, authority reference (scope, caps, mode, expiry), review policy, WIP cap, escalation owner. Assigning an accountable role is a human decision. Start at L0 or L1; autonomy grows only through the owning function's route.

Evaluate. Before the period starts, freeze an evaluation plan: criteria, measure, threshold, evidence source, period end, decision options and who decides. Hash or version it. Evidence comes from source records: accepted outcomes, escaped defects, review findings, missed commitments, acknowledgement times, cost and human interruption minutes. Self-reports are context, not evidence. For each unmet criterion classify the cause:
- platform limitation: demonstrated by reproducible probe or provider documentation; record as a fit finding, not a performance failure;
- execution: capability was present and demonstrated, the agent did not apply it;
- unresolved claim: the agent says it can or will overcome a limit but has not demonstrated it; treated as not met, never as excused.
A criteria change after the period starts voids the evaluation for adverse decisions; start a new period with the revised plan. Don't end a period early for an adverse decision unless a safety, security or integrity incident requires containment, which follows the incident route, not this one.

Adapt. Options: improve (bounded improvement period with fixed criteria), keep, promote (wider role or authority), reassign, retire from role. People Lead prepares one frozen pack and recommendation; DA challenges material ones; an independent verifier (different identity, preferably different vendor) checks the pack; the role owner decides. Never automatic. The subject agent and the recommender cannot decide. On reassignment or retirement: revoke identities and leases via IT, reconcile open work, hand over knowledge, requalify the new holder. A retired holder may continue as independent reviewer where eligible. Concentration check: if one agent now holds several roles or the role makes material decisions, name the independent reviewer before the change takes effect.

The whole path: fix the criteria and the period in advance; evaluate from records; find the cause of each unmet criterion; the role owner decides on the evidence whether the agent stays, improves, moves or retires from the role; promote another agent only on demonstrated delivery; keep an independent reviewer with a different identity. policy_model.js L22 tests one such path, ending in retirement, with synthetic data.

**Next owner.** The role owner decides on the frozen pack, with the people owner. IT revokes or provisions.

Forms: [Agent qualification record](FORMS/AGENT_QUALIFICATION_RECORD.md) (wraps `recipes/qualify-agent-for-role/`); [management overhead log](FORMS/MANAGEMENT_OVERHEAD_LOG.md); [role card](FORMS/ROLE_CARD.md); the decision is recorded on Executive's [agent role assignment record](../executive-management/templates/ROLE_ASSIGNMENT_RECORD.md).

### R04 Onboarding and offboarding (humans and agents)

Trigger: HR record start, leaver or role change; for agents, an assignment or retirement record. Onboarding: mission, vision and values first (OS culture; the proposed founding values Own It, Out-Innovate, Build a Can-Do Team, Be a Critical Thinker and Deliver WOW where the business has adopted them), role, objectives, buddy or reviewer, policies, training, IT access request for exactly the approved role. Offboarding: revoke all access and credentials by the deadline via IT, recover equipment, transfer knowledge and open work, final payroll input to Finance, exit feedback opt-in. Read back access state from IT; an open grant after the deadline is an incident. Agent offboarding also revokes leases and reconciles in-flight actions.

**Next owner.** The manager or role owner. IT executes access and reads the state back.

Forms: [Onboarding plan](FORMS/ONBOARDING_PLAN.md) (30/60/90 for humans, first-week checklist for agents); [offboarding checklist with access read-back](FORMS/OFFBOARDING_CHECKLIST.md).

### R05 Learning, development and AI literacy

Trigger: role requirement, skill gap, new tool or policy. Plans link to role capabilities; measure demonstrated skill, not attendance. AI literacy for humans covers what agents can and cannot do, how to give bounded instructions, how to challenge agent output and how to report problems. Budget through Finance; no spend commitment without reservation.

**Next owner.** The people owner. Budget goes through Finance.

Forms: [Training and product knowledge plan](FORMS/TRAINING_AND_KNOWLEDGE_PLAN.md) (required training, product pack, mentoring); learning items in the [onboarding plan](FORMS/ONBOARDING_PLAN.md) and gaps in the [skills and succession matrix](FORMS/SKILLS_AND_SUCCESSION_MATRIX.md).

### R06 Feedback and performance support (humans)

Agents prepare: objective summaries from records the person can see, meeting logistics, development options. Agents never rate, rank or score a person, never infer wellbeing or burnout from monitoring, and never prepare covert evidence. Burnout or overload signals come only from lawful, proportionate sources (workload against agreed capacity, opt-in feedback, leave patterns in aggregate) and go to the human manager as a prompt to talk, not a judgement. Formal performance processes are human-led with the adviser; the person sees the evidence and can respond and appeal.

**Next owner.** The human manager. Formal processes are human-led with the adviser.

Forms: [One-to-one and performance review](FORMS/ONE_TO_ONE_AND_PERFORMANCE_REVIEW.md).

### R09 Policy and internal communication

Draft policies and announcements to the writing standard; adviser reviews legal content; people owner approves; publish only the approved version with effective date and supersession. Sensitive announcements (restructuring, redundancy) are human-led and timed with the adviser.

**Next owner.** The people owner approves. The adviser reviews legal content.

Forms: [Company policy pack](FORMS/COMPANY_POLICY_PACK.md) (register, decisions each policy needs, acceptance, employment law risk list).

### R10 Succession, continuity and knowledge transfer

Quarterly: map single points of knowledge or authority (one human or one agent), name a deputy or backup, check that knowledge lives in the authoritative record not in one agent's memory or one person's head. For agents, a vendor outage must not remove the only holder of an accountable role without a named fallback. Emergency cover is a human decision recorded with expiry.

**Next owner.** The people owner. Emergency cover is a human decision recorded with expiry.

Forms: [Skills and succession matrix](FORMS/SKILLS_AND_SUCCESSION_MATRIX.md); [offboarding checklist](FORMS/OFFBOARDING_CHECKLIST.md) (knowledge transfer rows).

### R11 Team experience and culture

Trigger: yearly plan, monthly recognition and events, quarterly people measures, half-yearly retention review, survey close. Review values with staff; the owner decides. Recognition and personal dates are opt-in. Events are open to everyone, safe, inside a reserved budget and never compulsory in a person's own time. Report totals above the minimum group size only. Never infer mood, health or intent to leave, and never rank people. Tell staff what changed after each survey and set the date to ask again. Employer brand claims need proof; staff stories need written consent. Anything about one person's case goes to R06 or R07.

**Next owner.** The people owner decides after the values review. One person's case goes to R06 or R07.

Forms: [Team experience programme](FORMS/TEAM_EXPERIENCE_PROGRAMME.md).

### R07 Employee relations and sensitive cases (optional)

Grievance, discipline, harassment, health, investigation. Human case handler owns. An agent keeps a case record only where this route assigns it, and nothing more: it schedules, keeps the restricted record tidy and tracks deadlines, and never judges the matter, decides it or contacts anyone about it. No access without assignment. The stop rule on cases about the business's own people in AGENTS/README.md applies. Never mix case data into general records, memory or analytics. Safeguarding or harassment goes to the urgent path immediately, and urgent warnings still go out under that rule.

Personal data requests from staff. This part applies even where the rest of R07 is not adopted. Trigger: a current, former or prospective member of staff asks to see, correct or delete their personal data, in any words and through any channel. Log it the same day, name a human owner, and ask Legal for the deadline and exemptions (its route L08). The owner checks identity, approves what is sent or changed, and records the answer. An agent never answers, refuses or deletes.

**Next owner.** The human case handler. Safeguarding or harassment goes to the urgent path at once.

Forms: none by design; case records stay in the restricted case record, never in shared templates.

### R08 Pay, benefits and leave administration (optional)

Agents prepare approved inputs (starters, leavers, approved changes, leave balances) and reconcile with Finance and the payroll provider. Any pay, bonus or benefit change needs a recorded human decision within an approved budget. Agents never change pay data directly. Missed cut-off goes to the urgent path.

**Next owner.** The people owner with Finance. Any pay change needs a recorded human decision.

Forms: [Contractor engagement checklist (UK)](FORMS/CONTRACTOR_ENGAGEMENT_CHECKLIST.md) (non-employee engagements); [pay, benefits and promises review](FORMS/PAY_AND_PROMISES_REVIEW.md) (market evidence, yearly review, promise register, leave check).
