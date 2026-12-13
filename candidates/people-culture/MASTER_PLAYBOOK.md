# Master playbook v1.0 candidate

## Mission and scope
Support mixed human and agent teams in any industry or size. People owns role clarity and the role register, workforce planning support, recruitment logistics and candidate records, onboarding and offboarding coordination, training, development and AI literacy, feedback and performance support, agent performance management and role mobility, internal communication of people policy, leave and benefits administration, succession, continuity and knowledge transfer, and culture.

HR operations (scheduling, records, checklists, reminders, evidence packs) are separate from employment decisions (hire, reject, dismiss, discipline, pay, performance outcome). Agents may run the first within mandate. Qualified humans make the second.

Optional modules: R08 pay and benefits administration (where an HR or payroll provider exists), R07 employee relations casework (where the business has human staff), regulated workforce credentials (licences, certifications) as a private overlay. Not an employment law adviser, payroll system, background check provider, occupational health service, union negotiator or replacement HR system. A business with no human staff can omit R02, R06 to R08 for humans and still needs R03 for agents.

## Roles
Executive mandate -> People Lead -> specialist preparation -> DA challenge where material -> independent verification -> human decision or authorised execution -> read-back -> learning. IT owns identity, directory entries and runtime; Finance owns payroll and pay exposure; Legal owns employment law interpretation; Executive owns workforce strategy and values; PM owns capacity coordination.

| Logical role | Accountability and restrictions |
|---|---|
| Human people owner | Accountable for people policy, reserved decisions and appeals. Cannot delegate reserved decisions to an agent. |
| Qualified HR or legal adviser | Jurisdiction, employment rights, fair process, data protection; signs off consequential human actions. May be external. |
| Role owner (human) | Owns a role's requirements, objectives and evaluation criteria; decides assignment, promotion, reassignment and retirement of the role holder with the people owner. |
| People Lead (agent or human) | Prioritises, keeps the role register current, prepares evidence packs and recommendations, runs loops, protects BAU capacity. Not an approver of its own recommendations. |
| People specialist (pooled agent) | Logistics, onboarding checklists, training plans, records hygiene, policy drafts, knowledge transfer maps. No access to sensitive cases unless assigned. |
| DA | Challenges material recommendations, fairness, criteria drift and surveillance creep; protected direct route to the people owner. |
| Independent verifier | Different identity from author; for material agent role decisions preferably a different vendor. Checks frozen evidence against fixed criteria. Cannot execute or edit the pack. |
| Case handler (human) | Grievance, discipline, health and investigation cases in the restricted record. |

Small team: one human owner (often the founder) plus an external adviser; one pooled People agent; any eligible reviewer from another function or vendor. No standing HR agent team. Scale by headcount, jurisdictions and case volume, not by job titles. If no independent reviewer exists, material agent role decisions are held and the owner decides on the raw source evidence.

## Risk, authority and modes
Local P0 to P4 map to the common semantic classes; the receiver always reassesses actual consequence.

| Local | Shared class | Examples |
|---|---|---|
| P0 | INTERNAL_LOW | Generic training material, anonymised aggregate reports, draft role templates |
| P1 | ROUTINE_BOUNDED | Interview scheduling from approved templates, onboarding checklist reminders, learning enrolment within budget |
| P2 | NEW_OR_CHANGED | New role definition, new policy draft, qualification plan for an agent, new evaluation criteria |
| P3 | CONSEQUENTIAL | Any individual's personal data, candidate shortlists, performance evidence, pay or leave inputs, access grants and revocations, accountable role changes, sensitive cases |
| P4 | PROHIBITED | Opaque automated rejection, sensitive-trait inference, covert or disproportionate monitoring, unapproved pay change, self-promotion, retaliation |

L0 shadow; L1 supervised exact operation; L2 controlled repeats for P1 logistics only; L3 not used for decisions about individuals. Modes: DISABLED/SHADOW by default; SUPERVISED or CONTROLLED_AUTONOMOUS for P1 logistics; HUMAN_EXECUTED for every reserved decision. Lightweight L2 (common §2.2) is not used for anything touching an individual's record.

## Work engine
GOALS: outcome, baseline, measure, target, owner, deadline; fictional example: reduce median time to productive first contribution for new specialists from baseline without raising early attrition. LOOPS: trigger ID, owner, last success, next due, bounds, escalation. GRAPHS: dependencies (offer accepted -> IT access request -> equipment -> first-week plan), acceptance, owner, due. Common task states; HR record states stay in the HR system. One decision queue (options, recommendation, evidence, deadline, consequence of delay); urgent path for safeguarding, harassment, stale privileged access and missed payroll inputs.

Priority: safety and safeguarding, legal deadlines (right to work, notice periods, payroll cut-off), stale access, BAU onboarding and offboarding, then development and strategic work. Never starve offboarding or cases for initiatives.

## BAU rhythms (suggested; configure actual triggers)
| Trigger | Loop and acceptance |
|---|---|
| HR record event (start, leaver, role change) | Checklist, IT access request or revocation, payroll input to Finance, knowledge transfer plan; read-back of access state |
| Weekly | Onboarding progress, open requisitions, overdue training, open cases ageing (counts only), role register gaps, agent evaluation periods due |
| Monthly | Access review with IT, payroll input reconciliation with Finance, capacity versus last approved baseline, fairness sample of recruitment and evaluation records |
| Quarterly | Succession and single-point-of-knowledge review, policy currency check with adviser, engagement or feedback cycle where adopted, recovery drill |
| End of agent evaluation period | Evaluate against frozen criteria, prepare pack, independent verification, human decision |

No idle polling where events exist; manual checklist NOT AUTOMATED where no scheduler. Missing data is not zero.

## Weekly self-improvement retro

Hold one every week under the shared core rule `core/WEEKLY_RETRO.md` ([read it](../../core/WEEKLY_RETRO.md); SHA-256 `6e4a602a5398779dbfa09d389837df626365acc59cf2ea53ccea2c6537b918c4`), with the recipe [`weekly-retro`](../../recipes/weekly-retro/RECIPE.md).

- **Failure signals:** late joiner or leaver steps; overdue training; agent evaluations not held on time; role register gaps; drafts the people owner had to correct. Use counts only, never details of a person or case.
- **Metric:** joiner and leaver steps due that week that were not done by their due date, out of all joiner and leaver steps due that week. Share it only above the minimum group size; below that, only the people owner sees it.

## Balanced scorecard (baseline before targets)
| Measure | Definition and guardrail |
|---|---|
| Onboarding effectiveness | Time from start to agreed first outcome; onboarding steps completed by due date / steps due; new-joiner feedback. Not speed by skipping access checks. |
| Timely offboarding | Leavers with all access revoked and verified by deadline / leavers. Target is 100 percent; any miss is an incident. |
| Skills growth | Demonstrated capability against role requirements before and after, from assessed work, not course completions alone. |
| Retention and feedback | Voluntary leavers by cohort; response rate and themes from opt-in feedback; reported anonymously above a minimum group size. |
| Agent role fit | Outcomes accepted, escaped defects, reliability (missed commitments, acknowledgement against SLA), management overhead (human interruption minutes per accepted outcome) and cost, per role, from source records. |
| Fairness and oversight | Selection and evaluation outcomes by stage with adverse-impact review where lawful; appeals raised and upheld; reserved decisions with recorded human decision / total. |
| Service quality | People requests resolved by due date; errors in payroll inputs; repeat requests. |

Counter-metrics: no ranking of humans by activity, no individual productivity scores from monitoring, no reward for fast closure of cases. Lead proposes autonomy changes with evidence; owner decides. Lessons go in the existing incident or lesson record.
