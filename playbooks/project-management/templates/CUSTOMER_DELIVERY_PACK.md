# Customer delivery pack

Executes the Customer delivery route. It adds the customer's side to a project that already has a [charter](PROJECT_CHARTER.md), [plan](PLAN_AND_MILESTONE_TRACKER.md) and [RAID log](RAID_LOG.md). Operations runs the physical installation under its field service route (O08), with its own forms for site survey, site readiness, proof of work and handover. This pack points to those records and does not copy them.

## Purpose

Let a customer or partner see honest progress, know who to call when something goes wrong, agree early who pays when things change, and receive work only from people who are ready to do it.

## When to use (and when not)

Use it for any project delivered to a paying customer or with an outside partner: installations, client implementations, joint projects.

Do not use it for internal projects, to send anything to a customer without the relationship owner, or to change contract terms.

## Inputs and evidence

| Input | Source |
|---|---|
| Charter, plan, RAID log | PM records |
| Signed contract: scope, acceptance, payment, delay, damage, warranty | Legal |
| Named customer contacts and deputies | Relationship owner |
| Site survey, permits, site-ready declaration, proof of work | Operations, O08 |
| Trained and certified delivery people | Operations, People |

## Template

### 1. Ready to start

| Gate | Record (pointer) | Owner | Met? |
|---|---|---|---|
| Site or customer suitable, with success criteria agreed | Operations survey or requirements | | |
| Access confirmed for this visit, and every permit granted and valid on its date, or none needed | Operations, O08 | | |
| Customer declared the site or data ready before people travel | Operations or customer record | | |
| Acceptance evidence agreed: which photos, tests or sign-off | Contract and specification | | |
| Delivery people passed section 6 | People, Operations | | |
| Section 5: emergency contacts tested, and Legal confirmed who pays | This pack | Relationship owner, Legal | |
| Overseas: function check after installation and engineering cover reserved | Operations, Engineering | | |

Ask for permits and access early: that is a task in the plan, with an owner and expiry dates. A request or a pending permit does not meet the gate, and nobody travels on one.

A gate not met blocks that work only. The customer hears early, from the relationship owner.

### 2. Who sees what

| Viewer (role) | Sees | Never sees | Access owner, end date |
|---|---|---|---|
| Customer contact | Own milestones, own actions, open decisions, accepted evidence | Other customers, cost, margin, internal notes | |
| Delivery partner | Own work packages, site facts needed, safety information | Customer contract value, other partners | |
| Internal team | Full project | Restricted people and legal records | |

A view shows only the fields on its "Sees" list; a new field stays hidden until it is added there on purpose. Test each view with a test account before sharing it. Remove access at closure.

### 3. Project measures

| Measure | Formula | Target (owner) | Now |
|---|---|---|---|
| Milestones on time | `=accepted_on_time/due` | | |
| Accepted first time | `=accepted_first_time/submitted` | | |
| Open customer actions past due | Count and oldest age | | |
| Changes: number, days, cost | From change requests | | |
| Problems after handover, first 30 days | Count by cause | | |
| Cost against budget | Finance figure only, internal | | |

If the bottom number is 0, write NO DATA and show both counts.

### 4. Customer report

| Part | Content |
|---|---|
| This period | What was finished and accepted, with evidence |
| Next | What happens, when, who comes |
| We need from you | Action, name, date, effect if late |
| Risks and changes | Plain words, with the decision needed |
| Contact | Relationship owner and emergency contact |

It can be drafted automatically from the board on the agreed day. A person checks it until the owner approves standing sending for this exact content, recipient list and schedule. Late or bad news is never left for the report.

### 5. Emergency decision tree

| Question | Yes | No |
|---|---|---|
| Is anyone hurt or in danger? | Stop, make safe, emergency services, then the safety owner | Next |
| Is property, data or supply to the customer at risk? | Stop the affected work; call the customer's named contact and our incident owner | Next |
| Would carrying on make it worse or hide evidence? | Stop; take photos; call the delivery lead | Next |
| Does the fix change scope, cost, date or safety? | Hold; [change request](CHANGE_REQUEST.md) | Delivery lead decides, log it |

Nothing here limits a right to stop work that people already have by law, contract or site rules.

| Contact | Name held in the private copy | Phone tested on | Deputy | Hours |
|---|---|---|---|---|
| Customer decision maker | | | | |
| Our incident owner | | | | |
| Safety owner | | | | |
| Relationship owner | | | | |

**Who pays?** Agree before the start, from the contract:

| Event | Contract clause | Who pays and who decides | Insurer told? |
|---|---|---|---|
| Equipment damaged or destroyed before handover | | | |
| Damaged or stolen on the customer's site | | | |
| Long delay caused by the customer, by us, by neither | | | |
| Wasted visit | | | |

An empty clause goes to Legal before work starts. Nobody on site promises payment or accepts blame.

### 6. Ready to deliver (people)

| Item | Evidence | Expires |
|---|---|---|
| Knows the method file, current version (Quality controls changes) | Read and shown | |
| Did one full job with an experienced person | Accepted work | |
| Product tasks, site safety and customer manners | Check passed | |
| Knows section 5 and the limits of their authority | Short practice | |
| Required certificates | Copy checked by the owner | |

### 7. Problems we have had before

| Problem and sign | Likely cause | First safe step | Who to call | Count | Fix owner |
|---|---|---|---|---|---|

Read it before planning a similar job. Add to it at closure. Repeated problems go to [lessons learned](LESSONS_LEARNED.md) and Quality.

### 8. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. Open the pack when a customer project gets its charter, and link the Operations records.
2. **If prerequisites are missing.** Mark the clause, contact or gate Unknown and list it in section 8. Plan unaffected work; nobody travels and nothing is sent on an assumption.
3. Build the views, test them with a person and record the result.
4. Draft the report from accepted evidence only. Compare it with the RAID log, so nothing serious is missing.
5. Test the emergency contacts before the start and whenever one changes.
6. At closure, remove access, update section 7 and send the numbers to the lessons record.

**What the agent may do alone.** Link, calculate, draft, remind, flag a gate not met.

**What the agent may not do alone.** Contact the customer, share a view, decide who pays, accept work, certify a person or restart stopped work.

## Quality checklist

### Draft quality (a first draft must pass these)

- [ ] Every finished item in the report has acceptance evidence.
- [ ] Every serious open risk is in the report or has a recorded reason why not.
- [ ] Each "who pays" row cites a clause or is marked Unknown.
- [ ] No view shows another customer, cost or margin.
- [ ] Each permit is marked granted, pending or not needed. Only granted or not needed meets the gate.

### Adoption gates (before use)

- [ ] Relationship owner approved the report, recipients and contacts.
- [ ] Legal confirmed section 5's clauses; Finance confirmed any cost.
- [ ] Access was tested with a test account by a person.
- [ ] The safety owner approved the first two rows of the decision tree.

## Worked example

*Fictional example. Fernhill and all roles, figures, dates and references below are invented for illustration.*

Fernhill moves a larger customer's job records into its software, with an outside data partner. Two of three milestones due were accepted on time: 2 / 3 = 67%. The test account for the partner's view shows the contract value, so the view is not shared until it is fixed. The report says: "We need your customer list by Friday. If it comes later, the go-live moves by the same number of days." The contract does not say who pays for a delay caused by the customer.

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Confirm who pays for a customer delay | Founder and CEO, with the solicitor | Section 5 complete | OPEN |
| 2 | Hide the contract value in the partner view | PM Lead | Sharing the view | OPEN |

## Common mistakes

- **Giving the customer the internal dashboard.** Build their view from nothing, not by hiding fields.
- **Finding the emergency number during the emergency.**
- **Agreeing who pays after the damage.**
