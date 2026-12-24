# Customer survey programme with close-the-loop procedure

Executes the feedback part of route R8 (knowledge, feedback and recurrent defects) and the closure-triggered survey rule in R9. Themes feed the [knowledge base](KNOWLEDGE_BASE_ARTICLE.md), Product discovery and the [health score](CUSTOMER_HEALTH_SCORE.md). Complaints raised in a survey go to the [complaint procedure](COMPLAINT_AND_SERVICE_RECOVERY.md).

## Purpose

Surveys are useful only if they change something. This programme sets two measures with clear definitions: CSAT, which asks about one support interaction, and the recommendation score, which asks about the relationship. It fixes who is asked, when and how often, so surveys respect the contact policy and do not pester. Above all it sets the close-the-loop procedure: every low score and every comment that needs action reaches a named person, who contacts the customer if they agreed to it, fixes what can be fixed and records what changed. Results are reported with response rates and their limits, never as a single number without context.

## When to use (and when not)

Use it:

- to set up or review CSAT and recommendation surveys;
- daily for the close-the-loop queue, weekly for themes, quarterly for the recommendation score report;
- before adding any new customer survey (it must fit this programme's cadence and cap).

Do not use it:

- to survey customers with an open complaint, an open P0 or P1 incident affecting them, or a billing dispute; wait until resolved;
- to ask for public reviews or referrals; that is GTM, under marketing consent, and never conditioned on a remedy;
- to set staff targets that reward score over outcome.

## Inputs and evidence

| Input | Source |
|---|---|
| Resolved cases and resolution type (verified resolution or administrative disposition) | Helpdesk |
| Account contacts, roles, survey preferences and suppression | CRM, contact policy |
| Account tenure and plan | Billing |
| Other messages sent or scheduled to the same contact | Shared send record |
| Open complaints, incidents and disputes | Complaint record, incident record, Finance |
| Survey tool configuration and consent wording | Survey tool, privacy owner |

## Template

### 1. Survey definitions

| Item | CSAT | Recommendation score |
|---|---|---|
| Question | "How satisfied were you with the help you received?" 1 to 5 | "Would you tell someone in your trade to use [product]?" 0 (never) to 10 (certainly) |
| Follow-up question | "What could we have done better?" (optional, free text) | "What is the main reason for your score?" (optional, free text) |
| Permission question | "May we contact you about your answer?" yes or no | Same |
| Who | Contact on a case with verified resolution | Account administrators and named users |
| Trigger or cadence | | |
| Exclusions | | |
| Calculation | Satisfied (4 or 5) / responses x 100 | % happy (9 to 10) minus % unhappy (0 to 6); neutral (7 to 8) counts in the total only |
| Reported with | Response rate, volume, by channel and priority | Response rate, volume, by segment, plan and tenure; margin of error at low volume |

The question and the score are our own wording, so do not compare your score with published benchmarks or with scores from another wording. If you use a survey method with a protected name instead, follow its owner's terms.

### 2. Cadence and contact limits

| Rule | Value |
|---|---|
| CSAT send delay after resolution | |
| Maximum CSAT per contact per period | |
| Recommendation survey frequency per contact | |
| No survey within N days of onboarding start | |
| No survey when open complaint, P0 or P1 incident affecting the account, or billing dispute | Always |
| Counts towards the shared contact cap | Yes |
| Reminder | None, or one at most |

### 3. Close-the-loop queue

| Trigger | Owner | First action | Within | Customer contact only if permission given | Record |
|---|---|---|---|---|---|
| CSAT 1 or 2 | Case owner's team lead (not the person who handled the case) | Read case, decide if reopen | | Call or email to understand and fix | Outcome, case reopened Y/N |
| Recommendation score, unhappy (0 to 6) | Relationship owner or delegate | Review account health and cases | | Conversation to understand | Theme, action, health record updated |
| Comment describing a complaint | Complaint handler | Open complaint record | Policy time | Complaint acknowledgement | Complaint ID |
| Comment describing harm or a safety or security issue | Per severity matrix | Escalate | Immediately | | Case and escalation refs |
| Comment requesting price, plan or commercial change | Relationship owner | Handover to GTM if appropriate, with holds checked | | | Handover ref |
| Recommendation score, happy (9 to 10) | | Thank where permission given | | No referral or review request in the same message | |

### 4. Theme report

| Theme | Count (CSAT, recommendation) | Share of comments | Example (paraphrased, no personal data) | Owner (Product, Engineering, CX, Finance) | Action and status | Measure |
|---|---|---|---|---|---|---|

Open decisions and next actions: each missing prerequisite, pending approval and open question, with owner, what it unblocks and status (OPEN, PENDING approval, DONE).

## How an agent runs it

1. **Configure.** Draft survey wording, exclusions and cadence; the privacy owner checks consent wording and retention; the contact policy owner checks cap and holds; the CX owner approves.
2. **If prerequisites are missing.** If any of these is missing (reliable case closure data distinguishing verified resolutions, contact preferences and suppression, the shared send record, privacy owner check of consent wording, contact policy owner approval of cadence, CX owner approval, R9 standing authority for sends), do not wait silently: draft the definitions, cadence and queue with labelled assumptions in their place, and list each missing prerequisite under "Open decisions and next actions" with the action, an owner and what it unblocks. If no independent reviewer is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval: a missing approval blocks use, not drafting, and no survey is sent until the gates close.
3. **Send.** For each eligible resolved case, check exclusions, cap and other scheduled messages, reserve a contact slot and send the approved CSAT through the survey tool. Closure-triggered sends are external effects and run only under R9 standing authority.
4. **Triage responses daily.** Route each low score and each actionable comment to the section 3 owner; flag complaints and harm immediately.
5. **Theme weekly.** Code comments into themes with counts; mark low-volume themes as such; suggested changes go to the backlog (common §10), a complaint or fault to its own route at once.
6. **Report quarterly.** Recommendation score and CSAT with response rate, volumes, segments, trend and the actions taken from last quarter.
7. **Check fairness.** Compare responders with all eligible customers by plan and tenure; report bias.

**What the agent may do alone.** Compute eligibility, send approved surveys under standing R9 authority within the contact policy, triage and route responses, code themes, draft reports and close-the-loop notes.

**What the agent may not do alone.** Change survey wording, cadence or exclusions; survey a customer with an open complaint, affected incident or dispute; contact a respondent who said no to contact; offer anything in return for a score; ask for a public review or referral; delete or edit responses; use scores to rate individual staff without the CX owner's approved method. The CX owner approves the programme; the privacy owner approves data use; the contact policy owner approves cadence.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Question wording, scales and calculations documented and unchanged between periods (or the change noted).
- [ ] Exclusions defined and applied to every send list: open complaint, affected incident, dispute, onboarding window.
- [ ] Surveys counted in the shared contact cap.
- [ ] Every CSAT 1 or 2 and every unhappy recommendation answer has a named owner, first action and target time, and the report shows whether each target was met.
- [ ] Customer contact is proposed only where permission was given.
- [ ] Complaints and harm in comments routed to their section 3 owner and escalated the same day.
- [ ] Reports show response rate, volumes, segments and bias, not just the score, and every figure is arithmetically consistent.
- [ ] Themes have a measure; suggested changes are in the backlog, and those marked do have owners and actions; last quarter's actions reported.
- [ ] No incentives tied to scores; no review or referral asks in survey messages.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] The CX owner approved the programme; the privacy owner approved consent wording, retention and data use; the contact policy owner approved cadence; each with a reference.
- [ ] Surveys are sent only under R9 standing authority within the contact policy.
- [ ] Every CSAT 1 or 2 and every unhappy recommendation answer had an owner action within the target, or the miss is recorded with a reason.

## Worked example

*Fictional example. Fernhill Software Ltd and every figure below are invented for illustration.*

**Settings (FB-2026-01, approved by the CX lead and CEO; privacy wording checked by the CEO as privacy owner with the solicitor).** CSAT sent 2 hours after a verified resolution, at most once per contact per 14 days, not for administrative dispositions. Recommendation survey quarterly to administrators and named users with at least 45 days' tenure, at most once per 90 days per contact, one reminder. Both excluded during open complaints, P0 or P1 incidents affecting the account, and billing disputes; onboarding window: no recommendation survey before 45 days' tenure. Surveys count towards the shared weekly cap and are sent under R9 standing authority. Close-the-loop targets: CSAT 1 or 2 within 2 business days; unhappy recommendation answer within 5 business days.

**October 2026 CSAT.** 1,040 cases verified resolved; 690 eligible after exclusions and cap; 201 responses (29%); 84% satisfied. By channel: phone callback 89% (n=38), chat 85% (n=112), email 80% (n=51). Responders skew towards Plus accounts (19% of responses, about 12% of users).

**Q3 2026 recommendation score.** 840 contacts surveyed, 212 responses (25%); happy 48%, neutral 35%, unhappy 17%; recommendation score +31 (48 minus 17). By plan: Core +28 (n=150), Plus +38 (n=62). Tenure split not yet available (open action 2). At this volume the 95% margin of error is about plus or minus 10 points (computed from the response split), so the 3-point rise from Q2 is reported as "no clear change".

**Close-the-loop, week to 20 November.**

| Response | Owner | Action | Target met |
|---|---|---|---|
| CSAT 2, "took three emails to get an answer" | CX lead (not the adviser on the case) | Case read: the first reply missed the question; customer (permission given) agreed to a call; macro M-03 reworded to ask for one item at a time | Yes, next business day |
| Recommendation 3, "callback came while I was under a sink" | CX lead as relationship owner | Account health and cases reviewed; customer (permission given) agreed to a call; callback time slots offered; one more comment for the Q3 theme "callback timing" | Yes, 3 business days |
| Recommendation 6, "would be a 9 if invoices were easier" | Pooled specialist, as the CX lead's delegate | Account health and cases reviewed; no contact (permission not given); theme "invoice template"; KB-031 update and Product ticket linked | Yes, 2 business days |
| Recommendation 10, "saves my evenings" | Pooled specialist | Thank-you note (permission given); no review request | Not applicable |

No comment this week described a complaint, harm or a safety or security issue.

**Theme report extract (Q3, 118 recommendation survey comments).**

| Theme | Count | Share | Owner | Action and status | Measure |
|---|---|---|---|---|---|
| Invoice template set-up | 31 | 26% | Product | Pre-filled template, in discovery | Comments on this theme per quarter |
| Callback timing | 14 | 12% | CX | Customer-chosen slots, live December | Callback CSAT |
| Price per user unclear with VAT | 9 | 8% | GTM | Pricing page change, in test | Pricing questions in chat |

Q2 action reported: M-03 wording review (CX, done August); "had to explain twice" comments fell from 22 in Q2 to 12 in Q3. The callback theme matches the journey map's support friction point.

**Honest gap.** The recommendation survey is sent only to contacts with email consent for service messages; firms who only use the phone are under-represented, and a phone sample of 20 firms is planned for Q1.

**Open decisions and next actions.**

| # | Action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Phone sample of 20 firms | CX lead | Bias estimate for phone-only firms | OPEN, Q1 2027 |
| 2 | Add tenure to the recommendation score export | Head of growth | Recommendation score by tenure | OPEN |

## Common mistakes

- **Surveying the angry.** A survey during an open complaint is insulting and spoils the data.
- **The score as the goal.** Staff begging for 5s or skipping hard cases inflates CSAT and hides problems.
- **No loop.** Collecting unhappy scores and doing nothing teaches customers not to answer.
- **Reading noise as change.** Small samples move by several points with no real change.
- **Review asks in surveys.** Asking happy customers for public reviews in the same message mixes service with marketing.
- **Survey spam.** Every case, every week, from every team. Use the cap.
