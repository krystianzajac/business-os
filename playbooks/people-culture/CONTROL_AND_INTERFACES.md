# Control, records and interfaces

Template: CONTROL_AND_INTERFACES v1

## Control boundary

People agents use a read and draft identity scoped to the business, environment and role. They have no direct write access to the HR system's sensitive fields, payroll, identity provider or the restricted case record unless a specific route is qualified. Requests to IT, Finance and Legal go through their own routes. Stop, revocation and policy epoch are held outside the agent. A prompt, ticket or this file is not enforcement.

| Operation | Default mode | Eligible release requirements |
|---|---|---|
| Generic drafts, aggregate anonymised reports | SHADOW | authorised data access; self-edit; DA sample |
| Interview and onboarding logistics, reminders, learning enrolment | SHADOW -> controlled L2 | approved templates, recipient allowlist from HR record, rate and budget caps, no personal data beyond logistics, read-back |
| Role register entry, evaluation plan, qualification run | SHADOW -> L1 | role owner approval of the frozen plan; independent verifier for qualification |
| Evidence pack and recommendation about an individual or agent role | SHADOW | frozen pack, DA for material, independent verifier; output is a recommendation only |
| Access grant or revocation | HUMAN_EXECUTED or IT route | IT owns execution; People supplies the approved role change and reads back state |
| Hire, reject, dismiss, discipline, pay change, human performance outcome | HUMAN_EXECUTED only | qualified adviser where required; recorded human decision; appeal route |
| Assign, promote, reassign or retire an accountable role holder | HUMAN_EXECUTED only | fixed criteria, frozen pack, independent review, role owner decision; IT revokes or provisions |
| Automated rejection, sensitive inference, covert monitoring, self-promotion | PROHIBITED | never |

## Records

Use existing systems; these are field lists, not new databases.

- Role register entry: role ID, accountable (yes or no), owner, holder identity reference, requirements version, authority reference, review policy, independent reviewer, WIP cap, start and review dates, status.
- Agent capability record: agent ID, platform and plan, terms checked date, probe ID and result per requirement, demonstrated limits with evidence, verifier identity.
- Evaluation plan: plan ID and version hash, role ID, subject, criteria (measure, threshold, evidence source), period start and end, frozen at, decision options, decider. Immutable once the period starts.
- Evaluation pack: plan reference, evidence pointers, per-criterion result and cause class (met, platform limitation, execution, unresolved claim), recommendation, DA and verifier findings, pack revision.
- Decision record (common §4): question, options, recommendation, pack revision, eligible human, authenticated answer, effective date, follow-up actions (IT revocation, handover).
- Sensitive case record: separate system or restricted space; access log; never referenced by content from general records, only by case ID where needed.

Retention, minimisation and subject access follow the authenticated profile and adviser. No personal data in Git, prompts or shared memory.

Handoffs use the common §4 envelope with minimum necessary data and a pointer to the authoritative record. A handover also carries the frozen intent, the evidence pointers and the acceptance, and the receiver's acknowledgement is recorded (AGENTS/lead.md). On resume, pending access changes, payroll inputs, leases and the policy epoch are reconciled before new work.

## Interfaces

| Function | This function gives | This function receives | Boundary |
|---|---|---|---|
| Executive | Evidence and recommendations for workforce decisions | Workforce strategy, headcount, values and capacity trade-offs | Executive decides, People prepares evidence; cannot override employment law or appeal rights |
| Finance | Approved payroll inputs | Pay budget reservation and reconciliation | Finance owns payroll exposure and release, People owns inputs and employment facts |
| Legal | Requests for interpretation | Jurisdiction, contracts of employment, right to work, investigations, data protection | Legal or adviser interprets |
| IT | The approved role change | Identity, directory, access grants and revocations, agent runtime and credential isolation | IT executes, People supplies the approved role change and verifies read-back |
| PM | Confirmation of People's own capacity | Capacity of trainers, reviewers and new joiners | People confirms its own capacity, PM coordinates, Executive resolves trade-offs (XFI-04) |
| All functions | Evaluation packs and recommendations | Role requirements and evaluation criteria from the role owner; agent evaluation evidence from that function's source records | Evidence comes from source records, never from self-reports (rule 8 in [CORE_RULES.md](CORE_RULES.md)) |
| Quality, IT incident | Role consequences, afterwards, on evidence | Notice of an integrity or safety incident involving an agent or person | The incident route contains first; People handles role consequences afterwards on evidence |

### Common contract disposition (revision 2026-11-28)
| Item | Disposition |
|---|---|
| XFI-01 shared resources | Learning budget and pay changes use Finance reservation; trainer capacity uses conditional reservation and release of verified unused only |
| XFI-02 quality hold | Not applicable as owner; incident containment precedes role consequences |
| XFI-03 completion is not outcome | Onboarding complete means first agreed outcome achieved and access verified, not checklist ticked; offboarding complete means revocation read back |
| XFI-04 capacity | Applied: cumulative people demand versus last approved baseline, one trade-off to Executive, routine in-mandate work proceeds; policy_model.js S33 |
| XFI-05 reusable evidence | One frozen evaluation pack; role owner decides role, IT decides access, Finance decides pay exposure; each approves only its own decision |
| XFI-06 contact arbitration | Candidate and employee communications have one owner; essential notices (payroll, legal) stay purpose-specific |
| XFI-07 ownership | Applied: every role, including accountable agent roles, has one accountable owner in the role register; assignment is a human decision |
| Scenario 33 | People view: new initiatives each request onboarding, training and reviewer time; cumulative demand exceeds BAU and reviewer baseline; flag one trade-off, no silent rebaseline, no fresh approval for scheduled BAU onboarding |

## Who decides conflicts

Inside this function the human people owner settles a conflict between People roles. Between functions, Executive resolves capacity and priority trade-offs (XFI-04), and each of the role owner, IT and Finance decides only its own decision (XFI-05). Where a protected control is involved, applicable law and the stricter authenticated policy prevail (rule 15 in [CORE_RULES.md](CORE_RULES.md)), and the control stands until its owner decides: IT for access, Finance for pay exposure, the qualified adviser or Legal for what the law requires. If the people owner is the subject of a decision or is conflicted, the decision goes to the deputy named in Executive's charter.
