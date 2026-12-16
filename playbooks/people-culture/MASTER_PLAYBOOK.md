# Master playbook v1.2.0-rc.1

Template: MASTER_PLAYBOOK v1

## Scope

Support mixed human and agent teams in any industry or size. People owns role clarity and the role register, workforce planning support, recruitment logistics and candidate records, onboarding and offboarding coordination, training, development and AI literacy, feedback and performance support, agent performance management and role mobility, internal communication of people policy, leave and benefits administration, succession, continuity and knowledge transfer, and culture.

HR operations (scheduling, records, checklists, reminders, evidence packs) are separate from employment decisions (hire, reject, dismiss, discipline, pay, performance outcome). Agents may run the first within mandate. Qualified humans make the second.

Optional modules: R08 pay and benefits administration (where an HR or payroll provider exists), R07 employee relations casework (where the business has human staff), regulated workforce credentials (licences, certifications) as a private overlay. Not an employment law adviser, payroll system, background check provider, occupational health service, union negotiator or replacement HR system. A business with no human staff can omit R02, R06 to R08 for humans and still needs R03 for agents.

Writing for people. For anything another person will read, follow the [copywriting recipe](../../recipes/copywriting/RECIPE.md); your brand book wins where they differ.

## Roles

| Role | Owns | Cannot do |
|---|---|---|
| Human people owner | Accountable for people policy, reserved decisions and appeals. | Cannot delegate reserved decisions to an agent. |
| Qualified HR or legal adviser | Jurisdiction, employment rights, fair process, data protection; signs off consequential human actions. May be external. | A qualified owner is never an agent. |
| Role owner (human) | Owns a role's requirements, objectives and evaluation criteria; decides assignment, promotion, reassignment and retirement of the role holder with the people owner. | Cannot change criteria after a period starts for an adverse decision, decide on a pack that was not independently verified where one is required, or assign a role to an agent that recommended itself. |
| People Lead (agent or human) | Prioritises, keeps the role register current, prepares evidence packs and recommendations, runs loops, protects BAU capacity. | Not an approver of its own recommendations. |
| People specialist (pooled agent) | Logistics, onboarding checklists, training plans, records hygiene, policy drafts, knowledge transfer maps. | No access to sensitive cases unless assigned. |
| Independent verifier | Different identity from author; for material agent role decisions preferably a different vendor. Checks frozen evidence against fixed criteria. | Cannot execute or edit the pack. |
| Case handler (human) | Grievance, discipline, health and investigation cases in the restricted record. | Cannot move case content into general records, memory, analytics or shared channels. |
| Devil's advocate | Challenges anything the team does, where a challenge is warranted | Approve or edit the work, or hold up sound work |

Executive mandate -> People Lead -> specialist preparation -> DA challenge where material -> independent verification -> human decision or authorised execution -> read-back -> learning. IT owns identity, directory entries and runtime; Finance owns payroll and pay exposure; Legal owns employment law interpretation; Executive owns workforce strategy and values; PM owns capacity coordination.

DA: challenges material recommendations, fairness, criteria drift and surveillance creep; protected direct route to the people owner.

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

Who decides: the receiver always reassesses the actual consequence. A P3 item about a person or an accountable role goes to the human who owns that decision (rule 3 in [CORE_RULES.md](CORE_RULES.md), and the table of operations in [CONTROL_AND_INTERFACES.md](CONTROL_AND_INTERFACES.md)). P4 is prohibited, and nobody can approve it. Every route starts in DISABLED/SHADOW.

Limits the owner must choose are named fields in the owner's private profile ([CONFIG.example.json](CONFIG.example.json)), and this playbook suggests no policy for them: the improvement period (`improvement_period_default_days`), candidate data retention (`candidate_data_retention_days`), the minimum reporting group size (`minimum_reporting_group_size`), the learning budget (`learning_budget_ref`), the message cap (`messages_per_day`) and the capacity baseline (`capacity_baseline_ref`). A null field blocks its route.

## GOALS, LOOPS and GRAPHS

### The sequence

The Executive sets approved outcomes and limits -> the Lead turns them into GOALS and exception-driven LOOPS -> specialists plan GRAPHS -> the devil's advocate challenges material plans -> the verifier checks the frozen plan and result -> an authorised executor or person acts -> the result is read back from its source -> it is reconciled with the functions it affects -> the Lead measures, learns and adjusts the GOALS.

The Executive sets workforce strategy, headcount, values and capacity limits. The People Lead turns them into GOALS and LOOPS, and keeps the one decision queue. The pooled People specialist, or the Lead in a small team, prepares the GRAPHS and the packs. The devil's advocate challenges material recommendations. The independent verifier, a different identity from the author, checks the frozen pack and result. A human decision-maker decides every reserved decision, and IT or another authorised executor acts on access. The result is read back from its source: IT's record of the access state, Finance's record of the payroll input, the recorded human decision. It is reconciled with IT, Finance, Legal, Executive and PM, and the Lead measures, learns and adjusts the GOALS. What proves the result is the read-back and the verification record, never a ticked checklist (XFI-03).

**Capture before closing.** Before the Lead closes a piece of work, it asks: did we invent a process that is ours and hard to copy, such as an onboarding sequence or a skills framework (an entry never holds personal data)? If so, the agent drafts an entry for the [Intangible Assets Register](https://github.com/krystianzajac/business-os/blob/main/templates/intangible-assets-register/INTANGIBLE_ASSETS_REGISTER.md) and the owner approves it. Legal checks the protection of each entry, and Finance reviews the cost-to-rebuild figures every quarter. The register is private. Its contents never go in a public repository.

### GOALS

Each GOAL records: approved outcome, owner, measure, baseline, target, deadline, limits it must not break, budget and review date.

GOALS: outcome, baseline, measure, target, owner, deadline; fictional example: reduce median time to productive first contribution for new specialists from baseline without raising early attrition.

Fictional example (Fernhill): the goal above, with the baseline Unknown until the People Lead measures it from the HR records of the last new specialists, by the end of the first week. Owner: the people owner. Limits: no access check skipped, and no rise in early attrition. Review: monthly. A goal with no measured baseline is written as Unknown, with the date to measure it. Records live on the existing task board. HR record states stay in the HR system.

### LOOPS

Each LOOP records: owner, trigger, last success, next due, time and cost limit, number of attempts, who hears about a missed run, and the fallback.

| Loop | Trigger | What it checks | Result and who gets it | Automated, or NOT AUTOMATED and who starts it |
|---|---|---|---|---|
| HR record event loop | HR record event (start, leaver, role change) | Checklist, IT access request or revocation, payroll input to Finance, knowledge transfer plan; read-back of access state | The People Lead gets the read-back. A leaver's access still open after the deadline goes to the people owner at once, by the urgent path | NOT AUTOMATED until a tested trigger exists. The People Lead starts it |
| Weekly loop | Weekly | Onboarding progress, open requisitions, overdue training, open cases ageing (counts only), role register gaps, agent evaluation periods due | The weekly digest goes to the people owner | NOT AUTOMATED. The People Lead starts it |
| Monthly loop | Monthly | Access review with IT, payroll input reconciliation with Finance, capacity versus last approved baseline, fairness sample of recruitment and evaluation records | Findings go to the people owner, with IT and Finance for their parts | NOT AUTOMATED. The People Lead starts it |
| Quarterly loop | Quarterly | Succession and single-point-of-knowledge review, policy currency check with adviser, engagement or feedback cycle where adopted, recovery drill | Findings go to the people owner and the adviser | NOT AUTOMATED. The People Lead starts it |
| Evaluation loop | End of agent evaluation period | Evaluate against frozen criteria, prepare pack, independent verification, human decision | The frozen pack goes to the role owner to decide | NOT AUTOMATED. The People Lead starts it |
| Weekly self-improvement retro | Weekly, once the shared rule and recipe are approved | The failure signals and the metric named below | The people owner | Does not start until the shared rule and recipe are approved. Then the People Lead starts it |

### BAU rhythms (suggested; configure actual triggers)

LOOPS: trigger ID, owner, last success, next due, bounds, escalation.

The table above holds the suggested rhythms. No idle polling where events exist; manual checklist NOT AUTOMATED where no scheduler. Missing data is not zero.

### GRAPHS

Each step records: owner, what must come first, how it is accepted, deadline, limits, number of attempts and next action. Steps live on the existing board.

GRAPHS: dependencies (offer accepted -> IT access request -> equipment -> first-week plan), acceptance, owner, due.

Each hire or agent assignment runs: approved role definition (R01) -> role register entry -> hiring or assignment decision by the human owner (R02 or R03) -> IT access request for exactly the approved role -> equipment -> onboarding plan and first-week plan -> first agreed outcome achieved and access verified -> reviews and development (R05, R06) -> offboarding with the access read-back (R04). Each leaver runs: leaver or role change recorded -> access revoked by IT and read back -> equipment recovered -> knowledge and open work transferred -> final payroll input to Finance.

### First-week setup

1. **Goals.** The Lead proposes one to three GOALS from the owner's approved outcomes. The owner approves them. Done when each has an owner, a measure, and a baseline or a date to measure one.
2. **Loops.** The Lead sets up every loop in the table above. For each automated loop, run it once on time and once as a missed run, and check that the right person hears about the miss. Mark every other loop NOT AUTOMATED and name who starts it.
3. **Graphs.** Specialists put one GRAPH for each goal on the existing board. Done when every step has an owner and a way to accept it, and no step waits on itself.
4. **Dry run.** Take one real item through the whole sequence in SHADOW, with the challenge, the check and the read-back. Change nothing outside the workspace.
5. **Review.** The Lead shows the owner the goals, the loop states, the board and the dry run. The owner decides what may start.

The first goal area is onboarding and offboarding access, taken from the joiners and leavers for the next 30 days found in the first hour ([BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md)). The first loops to set up are the HR record event loop and the weekly loop. The item for the dry run is one synthetic joiner record in SHADOW, with the challenge, the check and the read-back. It is synthetic because this playbook allows no candidate or employee data in tests ([DEPLOYMENT.md](DEPLOYMENT.md)).

## Priorities and decision queue

Priority: safety and safeguarding, legal deadlines (right to work, notice periods, payroll cut-off), stale access, BAU onboarding and offboarding, then development and strategic work. Never starve offboarding or cases for initiatives.

Common task states; HR record states stay in the HR system. One decision queue (options, recommendation, evidence, deadline, consequence of delay); urgent path for safeguarding, harassment, stale privileged access and missed payroll inputs.

## Safe action protocol

For any action that changes something outside the workspace, such as an access grant or revocation, a payroll input, an offer, or a role assignment: freeze the intent, which is the evidence pack and the recommendation; confirm authority and limits, meaning the policy, access, consent or lawful basis, and the human decision where one is reserved; reserve what it uses, which is Finance's reservation for budget and a conditional reservation for trainer capacity (XFI-01); check again just before acting that the pack revision, the policy and the revocations are current; act once, through IT, Finance or the human decision-maker, never through the People agent's own write access; read the result back from its source; reconcile with the functions it affects, and close. While a result is unknown, the affected people action is held, nothing is retried blindly, and unrelated safe work continues. Access changes use the IT route and are not executed by People.

## Measures

| Measure | Formula and source | What it must not hide |
|---|---|---|
| Onboarding effectiveness | Time from start to agreed first outcome; onboarding steps completed by due date / steps due; new-joiner feedback. Source: the onboarding plan and the HR record | Not speed by skipping access checks. |
| Timely offboarding | Leavers with all access revoked and verified by deadline / leavers. Target is 100 percent; any miss is an incident. Source: IT's read-back of the access state | A leaver whose access is still open. Any miss is an incident (the measure that shows harm) |
| Skills growth | Demonstrated capability against role requirements before and after, from assessed work, not course completions alone. Source: assessed work against the role card | Course completions standing in for skill. |
| Retention and feedback | Voluntary leavers by cohort; response rate and themes from opt-in feedback; reported anonymously above a minimum group size. Source: the HR record and opt-in feedback | Individuals, since small groups are not reported. |
| Agent role fit | Outcomes accepted, escaped defects, reliability (missed commitments, acknowledgement against SLA), management overhead (human interruption minutes per accepted outcome) and cost, per role, from source records. Source: the task board, review findings and the cost record | Self-reports counted as evidence, and a platform limit counted as poor execution. |
| Fairness and oversight | Selection and evaluation outcomes by stage with adverse-impact review where lawful; appeals raised and upheld; reserved decisions with recorded human decision / total. Source: recruitment and evaluation records and the decision record | A decision made by an agent, and an adverse pattern in a small sample. |
| Service quality | People requests resolved by due date; errors in payroll inputs; repeat requests. Source: the task board and Finance's reconciliation of payroll inputs | Fast closure that hides repeat requests. |

### Baseline before targets, and counter-metrics

Take a baseline before setting any target. An unknown is shown as Unknown. Counter-metrics: no ranking of humans by activity, no individual productivity scores from monitoring, no reward for fast closure of cases. Lead proposes autonomy changes with evidence; owner decides. Lessons go in the existing incident or lesson record.

## Weekly self-improvement retro

- **Failure signals:** late joiner or leaver steps; overdue training; agent evaluations not held on time; role register gaps; drafts the people owner had to correct. Use counts only, never details of a person or case.
- **Metric:** joiner and leaver steps due that week that were not done by their due date, out of all joiner and leaver steps due that week. Share it only above the minimum group size; below that, only the people owner sees it.

### Retro duty

Hold one every week under the shared core rule `core/WEEKLY_RETRO.md`, with the shared recipe `weekly-retro`. Both are proposed separately. This duty starts when they are approved; the links and the rule's SHA-256 are added here then.
