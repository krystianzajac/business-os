# Severity and escalation matrix with response targets

Executes the priority rule in MASTER_PLAYBOOK "Work engine" for routes R1 (intake and triage) and R4 (incident, emergency and security), and sets the hand-off points into R2 (advanced investigation). Customer wording for incidents is in [INCIDENT_CUSTOMER_COMMUNICATIONS.md](INCIDENT_CUSTOMER_COMMUNICATIONS.md); routine replies are in [SUPPORT_MACRO_LIBRARY.md](SUPPORT_MACRO_LIBRARY.md).

## Purpose

The matrix tells everyone, human or agent, how urgent a case is, how fast the first human response and each update should be, and who must be told. It turns "this feels urgent" into a repeatable call that two reviewers would make the same way. It also makes coverage honest: targets apply in staffed hours unless the business has real, tested out-of-hours cover, and the matrix says which.

Priority is not risk class and not approval. A P3 question can still need a C3 action (a refund, a data export), and a P0 does not let anyone skip the controls on remote changes. The matrix only decides urgency, routing and communication rhythm.

## When to use (and when not)

Use it:

- at intake for every new case, and again whenever new facts arrive (more customers affected, a deadline found, harm reported);
- when deciding whether to open an incident (R4) rather than handle cases one by one;
- when setting next-update times and checking for breaches in the daily aged-case review.

Do not use it:

- to set contractual response times. Contract, law and the approved coverage decide those; the matrix records them, it does not invent them;
- to rank feature requests or feedback; those go to R8;
- as the incident runbook. IT, Engineering and Quality own technical response; this matrix covers CX triage and customer communication.

## Inputs and evidence

| Input | Source |
|---|---|
| Contractual or published response commitments by plan | Terms of service, customer contracts, help centre |
| Staffed hours, timezone, holidays | Coverage record in the private profile |
| Out-of-hours cover, named incident owner and backup, last drill date | Incident record, on-call tool |
| Product criticality (what breaks for the customer if this fails) | Product owner, service catalogue |
| Affected scope: accounts, users, sites, customers of customers | Case data, monitoring, status of linked incidents |
| Vulnerability and accessibility needs on the case | Case record, minimised |
| Data protection and security escalation rules | Privacy and security owners |

## Template

### 1. Priority definitions

| Priority | Definition | Typical examples (replace with your own) | Unknown? |
|---|---|---|---|
| P0 | Credible immediate harm to people, suspected breach or exposure of personal data, or critical service down for most customers | Data visible to the wrong account; total outage in working hours; safety risk from product behaviour | Unknown credible harm is triaged as P0 until ruled out |
| P1 | Major impact, material exposure, or an imminent rights, contract or legal deadline | Core function failing for many customers; wrong data sent to customers' customers; a complaint near a regulatory deadline | Treat as P1 if scope unclear and impact could be major |
| P2 | Normal impaired outcome for one account or a small group, workaround may exist | One firm cannot send invoices; sync failures for one user | |
| P3 | Information, how-to, adoption, feature request | How to add an engineer; question about a plan | |

Raise priority for: vulnerable or affected third parties, many accounts, no workaround, a known deadline, repeated contact on the same issue. Never lower priority because the customer is not entitled to support; assess harm first, entitlement second (R1).

### 2. Response and update targets

Fill from approved policy only. Mark each value **contract** (binding), **published** (stated to customers) or **internal** (target, not promised).

| Priority | First human response | Next update | Target to safe resolution or agreed plan | Clock | Basis |
|---|---|---|---|---|---|
| P0 | | | | Wall clock or staffed | |
| P1 | | | | | |
| P2 | | | | | |
| P3 | | | | | |

Report median and 90th percentile against these, by priority and channel, with the clock stated. Do not pause the clock to improve the figure; show staffed and wall clock separately where both matter.

### 3. Escalation paths

| Trigger | Notify | How | Within | Backup if no acknowledgement |
|---|---|---|---|---|
| Any P0 | Incident owner; accountable CX owner | Out-of-band page or phone, not the ticket queue | | Named backup, then accountable owner |
| Suspected security or personal data issue | IT or security owner; privacy owner | Security channel | | |
| Safety concern about product behaviour | Quality or qualified owner | | | |
| P1 affecting several accounts | Incident owner (consider opening an incident) | | | |
| Complaint about CX itself or the Lead | Accountable CX owner directly | Protected route | | |
| Next-update target about to be missed | Case owner, then Lead | Board alert | Before breach | |
| Engineering defect with reproduction | Engineering intake (R2 output) | Defect tracker | | |

### 4. Out-of-hours statement

Write what is actually true and test it each quarter.

| Item | Value |
|---|---|
| Out-of-hours cover exists for | |
| Who is paged and how | |
| Last tested (date, result, evidence) | |
| What customers are told out of hours | |
| What happens if no one answers | |

If no out-of-hours cover exists, say so on the help centre and in the auto-reply, give the approved alternative (status page, emergency services where relevant), and record missing cover as a governance issue.

### 5. Case fields set by the matrix

Priority, rationale, affected scope, clock type, first response due, next update due, escalation owner and escalation sent (to whom, when, acknowledged), linked incident ID. Also on every case, whatever the channel it arrived through: case type (request, complaint, incident report, defect, praise, suggestion), category from the approved list, first response sent at, and resolved at (verified or customer-confirmed). Measures in section 2 use these actual times, not the due times.

### 6. Approval and open decisions

Matrix version, approval reference (accountable CX owner; incident owner for P0 and P1 rows; Legal where contract terms are cited), effective date, next review date. Open decisions and next actions: each missing prerequisite, pending approval and open question, with owner, what it unblocks and status (OPEN, PENDING approval, DONE).

## How an agent runs it

1. **Classify at intake.** Read the case and linked context, apply section 1, write a one-line rationale and the evidence used. If two priorities fit, take the higher and say why.
2. **If prerequisites are missing.** When drafting or revising the matrix, if any of these is missing (contract and published response commitments, the coverage record with staffed hours, timezone and holidays, the named incident owner and backup, the last out-of-hours drill, product criticality, data protection and security escalation rules), do not wait silently: draft with labelled assumptions in their place (an unknown commitment is marked internal target, never contract or published; untested cover is stated as none), and list each missing prerequisite under "Open decisions and next actions" with the action, an owner and what it unblocks. Triage of a live case never waits for a missing prerequisite: take the higher priority and escalate. If no independent reviewer is available, record your own challenge notes and list the two-reviewer test and independent review as next actions with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval: a missing approval blocks use, not drafting, and no target is told to customers.
3. **Check for a pattern.** Search for open cases with the same symptom in the last few hours. Three or more on the same function is a signal to propose an incident to the incident owner.
4. **Set the clocks.** Fill first response and next update from section 2. Use staffed clock only where policy says so.
5. **Escalate.** For P0 and P1, send the section 3 notification through the out-of-band route and record acknowledgement. Missing acknowledgement within the stated time goes to the backup automatically; do not wait.
6. **Re-triage.** On any new fact, rerun steps 1 and 3 to 5 and log the change with reason.
7. **Daily review.** List cases breaching or about to breach targets, with owner and next action, in the Lead's digest.

**What the agent may do alone.** Classify, set due times, raise priority, propose an incident, send internal escalations and pages through the configured route, and draft customer acknowledgements from approved macros.

**What the agent may not do alone.** Lower a P0 or P1 without the incident owner's or case owner's recorded agreement; declare an incident closed; promise a response or fix time not in section 2; tell a customer cover exists when it does not; contact emergency services on a customer's behalf; change the matrix. The accountable CX owner approves the matrix and every change to it, with the incident owner for P0 and P1 rows and Legal where contract terms are cited.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every target is labelled contract, published or internal, with a source.
- [ ] Clock type stated for every row; holidays and timezone recorded.
- [ ] Out-of-hours statement claims only what was tested, with date and evidence, or states that no tested cover exists.
- [ ] Every escalation path has a named role, a backup and an acknowledgement time.
- [ ] Unknown credible harm maps to P0 triage.
- [ ] Entitlement disputes never lower priority of a harm report.
- [ ] Case fields give every case one type and category and actual first-response and resolution times, so complaints, defects and praise can be counted apart.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] Matrix approved by the accountable CX owner, with the incident owner for P0 and P1 rows and Legal where contract terms are cited; approval reference recorded.
- [ ] Two reviewers given the same five sample cases reach the same priorities.
- [ ] Out-of-hours cover retested each quarter and the statement updated to match.
- [ ] Once case data exists: measures report median and 90th percentile with volumes, not averages alone, and recurring themes are sent to Product or Quality.

## Worked example

*Fictional example. Fernhill Software Ltd and every figure below are invented for illustration.*

**Context.** Fernhill sells software only; there is no physical safety risk from the product, but wrong appointment times sent to its customers' customers can leave households without a booked engineer, and a data exposure would be serious. Self-serve terms promise reasonable efforts and no contractual response time; the 85 invoiced firms have the same. Targets are published on the help centre as targets, not guarantees.

**Priority definitions (extract).** P0: any account able to see another firm's jobs or customer details; app unavailable for most firms during staffed hours. P1: reminder texts sending wrong times; invoices failing for many firms; any case where a household reports a vulnerable person waiting for an engineer who has not been booked. P2: one firm cannot sync; one user locked out with an admin available. P3: how-to and plan questions.

**Targets (matrix MAT-2026-02, approved by the CEO as accountable CX owner, with the CTO as incident owner for the P0 and P1 rows, 2 November 2026; next review 2 May 2027).** Times are UK time; staffed clocks stop outside the staffed hours in the README and on UK bank holidays.

| Priority | First human response | Next update | Plan or resolution target | Clock | Basis |
|---|---|---|---|---|---|
| P0 | 15 minutes | 30 minutes | Plan within 2 hours | Staffed; out of hours via CTO page, best efforts | Internal |
| P1 | 1 hour | 2 hours | Plan within 1 business day | Staffed | Internal |
| P2 | 2 hours | End of next business day or on change | 3 business days | Staffed | Published ("we aim to reply within 2 working hours") |
| P3 | 1 business day | On change | 5 business days | Staffed | Published |

**Escalation paths (extract).**

| Trigger | Notify | How | Within | Backup if no acknowledgement |
|---|---|---|---|---|
| Any P0 | CTO (incident owner); CEO (accountable CX owner) | On-call page, then phone | Acknowledge in 15 minutes | Senior engineer, then CEO |
| Suspected personal data issue | CTO (security); CEO (privacy owner) | Security channel and phone | Acknowledge in 15 minutes | Senior engineer, then external solicitor via CEO |
| P1 affecting several accounts | CTO (consider an incident) | On-call page in staffed hours | Acknowledge in 30 minutes | Head of product |
| Next-update target about to be missed | Case owner, then CX lead | Board alert | Before breach | CEO |

**Out-of-hours statement.** CTO paged by the on-call tool for P0 and P1 service incidents; deputy: senior engineer. Drill on 14 October 2026 (on-call tool log): page acknowledged in 9 minutes. Saturday afternoon cover was not tested, so it is stated as best efforts only. Customers out of hours see: "Our team is available Monday to Friday 7:30 to 18:00 and Saturday 8:00 to 12:00. For service status see our status page. We aim to reply when we reopen." No promise of overnight replies.

**Triage of three cases on a Tuesday morning.**

| Case | Type and category | Facts | Priority and rationale | Action |
|---|---|---|---|---|
| C-3104 | Defect; sync | Office manager says engineers' phones show yesterday's jobs | P2: one firm, sync issue, workaround (refresh) | Known how-to macro M-04 (refresh the job list) drafted by the pooled specialist and sent by an adviser, since only M-04a and M-04b have standing send; next update tomorrow |
| C-3107 | Incident report; reminders | Two Plus firms say households got reminder texts for the wrong day | P1 raised from P2 on second report: customers of customers affected, pattern | Incident proposed to CTO at 08:41; acknowledged 08:47; INC-2026-014 opened |
| C-3110 | Incident report; data exposure | Firm says they can see a job list that is not theirs | P0: possible cross-account exposure | CTO paged 09:02, privacy owner (CEO) notified; agent sends only the approved holding reply and asks the customer not to share screenshots in the chat |

**Open decisions and next actions.**

| # | Action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Two-reviewer test on five sample cases | CX lead with the independent reviewer | Gate: consistent priorities | OPEN |
| 2 | Saturday afternoon out-of-hours drill | CTO | Out-of-hours statement beyond best efforts | OPEN, booked January 2027 |
| 3 | First median and 90th percentile report by priority and channel | CX Lead agent | Gate: measures | OPEN, after one full month of case data |

**Honest gap.** Saturday mornings have chat and email only, and the out-of-hours drill has not been repeated for Saturday afternoon; the next drill is booked for January.

## Common mistakes

- **Targets that become promises.** A number on a help page is read as a guarantee. Label it and keep it achievable in staffed hours.
- **Priority by customer size.** Size changes commercial attention, not harm. A household waiting for a heating engineer matters regardless of plan.
- **No out-of-hours truth.** An auto-reply that implies someone is watching when no one is.
- **Escalating into the queue.** A P0 posted as a ticket comment waits behind P3s. Use the out-of-band route.
- **Quietly lowering priority.** Downgrades need a reason and an owner, or the matrix stops meaning anything.
- **Averages only.** A good average hides the long waits the customers remember.
