# Customer health score with retention handover to GTM

Executes the health monitoring part of route R5 and the CX side of the CX to GTM interface in RECORDS_AND_CONTROLS. Uses milestone evidence from the [onboarding plan](ONBOARDING_PLAN_30_DAYS.md) and case data from R1, R6 and R7. GTM owns any renewal, retention or expansion offer; CX owns the outcome evidence and the risk signal.

## Purpose

A health score is an early warning that an account is not getting the outcome it pays for, so that a person can help before the customer leaves. It combines a small number of signals that genuinely predict loss, each with a clear source and meaning, into a band that tells CX who to contact and when to hand a commercial question to GTM. It is a prompt for human judgement, not a verdict about a customer, and never a trigger for automatic penalties or sales pressure.

## When to use (and when not)

Use it:

- weekly, for every paying account with enough consented data to score;
- at onboarding close, at each health review, and before the relationship owner's monthly review;
- when GTM asks whether an account is ready for an expansion conversation (CX supplies the evidence; GTM decides).

Do not use it:

- to rank customers for marketing or to target upsell;
- to suspend service, change price or deny support;
- where data is missing or not consented; score as unknown, do not guess;
- as a replacement for listening to the customer. A green score with an open complaint is not healthy.

## Inputs and evidence

| Input | Source | Handling |
|---|---|---|
| Value events (jobs, invoices, active users) | Product analytics within approved purpose | Aggregates per account; no individual tracking beyond purpose |
| Onboarding milestone status | Onboarding plan | |
| Open cases by priority, reopen count | Helpdesk | |
| Open complaint or billing dispute | Complaint record, Finance | Blocks commercial handover; see section 5 |
| Payment status (failed payments, overdue) | Finance | Fact only; Finance owns collections |
| Survey score (recommendation score, CSAT) | Customer survey programme | Response bias noted |
| Seat changes | Billing | |
| Past churn and retention outcomes | CRM, Finance | Used to test the score, with stated basis |

## Template

### 1. Signal definitions

| Signal | Definition, window and denominator | Source | Healthy | Watch | At risk | Weight | Unknown handling |
|---|---|---|---|---|---|---|---|
| | | | | | | | Unknown, excluded from score; count shown |

Keep to four to seven signals. Each must have a stated reason it relates to the customer's outcome. Weights are a hypothesis until tested (section 4).

### 2. Score and bands

`Score = SUM(weight x signal points) / SUM(weights of known signals) x 100`, where signal points are 1 (healthy), 0.5 (watch), 0 (at risk). Show the number of unknown signals next to every score; a score with more than one unknown signal out of five is labelled LOW CONFIDENCE.

| Band | Score | Override rules | CX action | Within |
|---|---|---|---|---|
| Green | | | Routine; quarterly check-in | |
| Amber | | | Human contact to understand and help | |
| Red | | Any open P1, open complaint or unresolved remedy is red regardless of score | Case owner contact; recovery plan; relationship owner informed | |

### 3. Account health record

| Account | Score | Band | Unknown signals | Drivers (top two) | Open cases, complaints | Last human contact | Action | Owner | Due | Commercial question for GTM (Y/N, ref) |
|---|---|---|---|---|---|---|---|---|---|---|

### 4. Test before trust

Back-test on accounts that left and stayed over at least two quarters. Record: how many churned accounts were amber or red 30 days earlier (hit rate), how many red accounts stayed (false alarms), sample sizes, and the basis used (monthly logo churn or cohort retention; never mix them). If the score does not beat a simple rule (for example "no value event in 14 days"), use the simple rule.

### 5. Retention handover to GTM

Use the common handover record. CX sends evidence; GTM decides any commercial action.

| Field | Content |
|---|---|
| Account, plan, band, score, confidence | |
| Outcome evidence and what CX has already done | |
| Customer's own words on value and price, if given | |
| Open cases, complaints, disputes (each blocks discretionary commercial contact until cleared) | |
| Commercial question (renewal risk, downgrade request, expansion interest) | |
| What CX has promised (nothing commercial) | |
| Contact slot and holds checked with the relationship owner | |
| GTM acceptance, owner and due | |

Rules: no handover of a commercial question while a complaint or billing dispute is open, unless the relationship owner decides it is part of the resolution; GTM may propose concessions only through the single remedy decision pack; CX keeps the case and the customer outcome.

### 6. Loyalty proposal to GTM

| Field | Entry |
|---|---|
| Customer group, and evidence of why they stay or leave | |
| Idea: better service, recognition or reward, and what it costs per customer (Finance) | |
| Why it changes behaviour, not just rewards people who would stay anyway | |
| Test: group, comparison group, length, measure, stop point | |
| Terms, tax, privacy and fairness checked by | |
| GTM decision, owner, result after the test | |

GTM owns and runs any loyalty programme. CX proposes and supplies outcomes. Fix the main reasons customers leave before paying them to stay.

Open decisions and next actions: each missing prerequisite (data, approval, back-test), pending approval and open question, with owner, what it unblocks and status (OPEN, PENDING approval, DONE).

## How an agent runs it

1. **Define.** With the CX owner, choose signals from evidence of what predicts loss; write definitions; get Product to confirm events and the privacy owner to confirm purpose.
2. **If prerequisites are missing.** If any of these is missing (consented usage data, past churn and retention outcomes for the back-test, Product confirmation of event definitions, privacy owner confirmation of purpose, CX owner approval of the model, a relationship owner for contact checks), do not wait silently: draft the signal definitions and bands with labelled assumptions in their place, mark the model "untested" and every score "provisional", and list each missing prerequisite under "Open decisions and next actions" with the action, an owner and what it unblocks. Without outcome data, the back-test becomes a next action naming the data needed and who will supply it. If no independent reviewer is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval: a missing approval blocks use, not drafting; no score is used to contact a customer or sent to GTM until the gates close.
3. **Back-test.** Run section 4 on past data; report hit rate and false alarms with sample sizes; adjust or fall back to the simple rule.
4. **Score weekly.** Compute scores, apply overrides, list amber and red accounts with drivers and confidence.
5. **Act.** Propose human contacts for amber and red; draft recovery plans; book follow-ups. Check contact holds and the shared cap first.
6. **Hand over.** For a commercial question, prepare the section 5 record; the relationship owner checks contact rules; send to GTM and track acknowledgement.
7. **Review quarterly.** Re-run the back-test and retire signals that do not help.

**What the agent may do alone.** Compute scores, maintain the health record, propose and schedule service contacts within standing R5 authority and the contact policy, prepare handovers.

**What the agent may not do alone.** Contact a customer about price, renewal, downgrade or expansion; offer any concession; change weights or bands; add signals that need new data collection; use the score for marketing lists; trigger any automatic account restriction; send a handover that bypasses a complaint hold. The CX owner approves the model and every change; the privacy owner approves any new data use; the relationship owner decides contact conflicts; GTM owns commercial follow-up.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every signal has a definition, window, denominator, source and stated link to outcome.
- [ ] Unknowns are excluded and counted, never scored as zero or healthy; scores with more than one unknown signal are labelled LOW CONFIDENCE.
- [ ] Every score is arithmetically consistent with the formula and the signal points shown.
- [ ] Override rules put open P1, complaint and remedy cases in red.
- [ ] The back-test is either reported (hit rate, false alarms, sample size and churn basis, for the score and the simple rule) or listed as a next action naming the data needed and who will supply it, with the model marked untested.
- [ ] No marketing or punitive use is proposed.
- [ ] Every red account has a named owner, action and due date.
- [ ] Every draft GTM handover lists the open cases, complaints and disputes, and the holds to check.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] The back-test was run on past outcomes and recorded, and the score beats the simple rule, or the simple rule is used.
- [ ] The CX owner approved the model (signals, weights, bands) and every change, with a reference.
- [ ] The privacy owner approved the data use.
- [ ] Every GTM handover has holds checked by the relationship owner and GTM acknowledgement recorded.

## Worked example

*Fictional example. Fernhill Software Ltd and every figure below are invented for illustration.*

**Signals (model v1.0, approved by the founder as accountable CX owner with the CX lead, HS-2026-01; data use approved by the privacy owner, PRIV-2026-019; events confirmed by the head of product).** Unknown handling for every signal: Unknown, excluded from the score, count shown.

| Signal | Definition, window and denominator | Source | Link to outcome | Healthy | Watch | At risk | Weight |
|---|---|---|---|---|---|---|---|
| Active engineers | Users with a completed job in last 14 days / paid users | Product analytics (consented) | Firms whose engineers stop using the app stop getting value | 70% or more | 40% to 69% | Under 40% | 3 |
| Invoicing | Invoices sent from completed jobs, last 30 days / completed jobs | Product analytics (consented) | Invoicing is the outcome most firms buy for | 60% or more | 30% to 59% | Under 30% | 2 |
| Support friction | Reopened or P1 cases in last 30 days, count per account | Helpdesk | Repeated problems precede cancellation reasons in exit notes | 0 | 1 | 2 or more | 2 |
| Payment | Failed payment or overdue invoice in last 30 days | Finance | Unrecovered failures end in involuntary churn | None | Failed once, recovered | Unrecovered | 1 |
| Seat trend | Paid users now / paid users 60 days ago | Billing | Removing users usually comes before cancelling | 95% or more | 80% to 94% | Under 80% | 2 |

Bands: green 70 or more; amber 45 to 69; red under 45 or any override. Weights sum to 10.

**Back-test (May to October 2026, monthly logo churn basis; billing cancellations and model scores rebuilt from analytics, run 6 November 2026).** 112 firms cancelled; 71 (63%) had been amber or red 30 days before. Of 140 firms red in July, 98 were still paying in October (false alarm rate 70% at red; red is a prompt to talk, not a forecast). The simple rule "no completed job in 14 days" caught 52 of the 112 (46%); of 95 firms it flagged in July, 70 were still paying in October (false alarm rate 74%). The score was kept because it caught more with fewer false alarms, with the weakness recorded.

**This week (week to 20 November).** 900 paying firms: 861 scored, 39 not scored (new or no consented analytics). Green 612, amber 171, red 78 (612 + 171 + 78 = 861), of which 23 red by override.

**Two accounts.**

| Account | Score | Unknown signals | Drivers | Action | Owner | Due |
|---|---|---|---|---|---|---|
| FH-A-0297 | Red (override) | 0 | Open complaint CMP-2026-031 (case C-2291); seat trend 75% | Complaint handled under R6; no GTM handover while open | CX lead (complaint handler) | Final response by 10 December |
| FH-A-0655 | 40, red | 0 | Active engineers 35% (at risk, 0 of 3); seat trend 78% (at risk, 0 of 2); invoicing 64% (healthy, 2); one reopened case (watch, 1); payment fine (1): 4 of 10 = 40. Owner told adviser "might go back to paper over winter" | Adviser call booked; recovery plan: engineer app session. After the call the owner asked about a cheaper plan: handover HO-2026-231 to head of growth with holds checked by the CX lead; growth accepted on 20 November and owns any offer | Support and onboarding adviser; head of growth for the commercial question | Call 18 November (done); app session 24 November |

FH-A-0912 (onboarding example, close on 5 February 2027) scored 100 with one unknown signal: active engineers 75% (9 of 12), invoicing 89%, no friction and payment fine are all healthy (8 of 8 known points); seat trend is Unknown because the account is under 60 days old, so it is excluded and counted.

**Honest gaps.** The 2.4% monthly logo churn and GTM's cohort retention figures use different bases; this back-test uses the monthly basis only and is not comparable with the ICP cohort figures. Segment is not tagged on cancellation, so the score cannot yet be tested by segment.

**Open decisions and next actions.**

| # | Action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Tag segment on every cancellation | Head of growth, with the CX lead | Back-test by segment | OPEN |
| 2 | Agree one churn basis with Finance and GTM | Finance and operations manager | Comparison with the ICP cohort figures | OPEN |
| 3 | Re-run the back-test at the quarterly review | CX lead agent, reviewed by the independent reviewer | Model v1.1 decision by the CX owner | OPEN, due February 2027 |

## Common mistakes

- **Too many signals.** Fifteen inputs with arbitrary weights produce a number nobody trusts.
- **Unknown as healthy.** An account sending no data is not fine; it is unknown.
- **Score as sales list.** Using green accounts as an upsell list turns a care tool into pressure.
- **Never tested.** Without a back-test, weights are opinion.
- **Mixing churn bases.** Cohort retention and monthly logo churn answer different questions.
- **Handover during a complaint.** A retention offer landing in an open complaint feels like being sold to while upset.
