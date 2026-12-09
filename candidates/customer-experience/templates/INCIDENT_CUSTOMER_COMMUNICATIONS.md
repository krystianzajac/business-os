# Incident customer communication templates

Executes the customer communication part of route R4 (incident, emergency and security), under XFI-02: CX owns the customer response, not the hold, custody, technical containment or disposition, and never tells customers something is contained unless the owning function's evidence confirms it. Priority and update timing come from the [severity and escalation matrix](SEVERITY_AND_ESCALATION_MATRIX.md). Any remedy after an incident goes through the [remedy decision table](REMEDY_DECISION_TABLE.md).

## Purpose

During an incident customers need to know three things quickly: whether they are affected, what to do now, and when they will hear more. They need it to be true. This template gives pre-approved message shapes for each stage, an evidence log that ties every factual claim to its source, and a sign-off rule so one approved incident communication owner speaks for the business. It prevents the failures that turn an incident into a crisis: claiming a fix before it is verified, saying "contained" on hope, blaming a supplier before the facts are in, leaking one customer's details to another, and going silent.

## When to use (and when not)

Use it:

- for every open incident at P0 or P1 that affects, or may affect, customers;
- for a security or personal data incident, together with the privacy and legal owners, who decide any regulatory or individual notification;
- for planned maintenance with customer impact (the "planned" variant of S1).

Do not use it:

- for a single customer's P2 case (use the macro library);
- to decide whether to notify a regulator or individuals about a personal data breach; that is the qualified privacy and legal owners' decision, and their wording governs;
- for product safety recalls, which follow Quality's recall procedure; CX uses Quality's approved wording.

## Inputs and evidence

| Input | Source |
|---|---|
| Incident record: ID, severity, scope, timeline, owner and deputy | Incident record (IT, Engineering or Quality) |
| Technical status and containment evidence | Incident owner, monitoring, Quality hold record |
| Affected accounts list (by ID, not shared between customers) | Incident owner, helpdesk |
| Essential-notice authority for incident updates (class ruling or exact approval) | Qualified essential-notice owner |
| Approved channels: status page, email, in-app banner | Contact policy |
| Privacy and legal instructions | Privacy and legal owners |

## Template

### 1. Communication plan

| Field | Content |
|---|---|
| Incident ID and severity | |
| Incident owner and deputy | |
| Communication owner (approves every external message) and deputy | |
| Essential-notice authority reference (class ruling or exact approval, expiry) | |
| Audience: all customers, affected accounts, named contacts | |
| Channels and order (status page first, then email to affected) | |
| Update rhythm (from matrix) and next update due | |
| Holds: marketing and discretionary messages paused for affected accounts | |
| Privacy or legal constraints on content | |

### 2. Evidence log (one row per factual claim in any message)

| Claim | Exact wording used | Evidence | Source owner | Time verified | Status: confirmed, unknown, not confirmed |
|---|---|---|---|---|---|

Containment words ("contained", "stopped", "no longer happening", "secured") need a confirmed row whose evidence comes from the owner of containment (Engineering or IT for systems, Quality and Ops for physical units) and shows prevention, not just an instruction issued. A booking, a cancellation receipt, an acknowledged hold or a deployed fix is not, by itself, evidence of containment. If transfer or exposure has already happened, or scope is unknown, say "not confirmed contained" in substance and describe what is known.

### 3. Message templates

Placeholders in square brackets. Use the customer's language and plain words. Never name other customers. Never speculate about cause or blame.

**S1 Investigating (first notice).**
Title: [Short description of what customers notice]
We're investigating reports that [symptom in customer terms] since about [time, timezone]. [Who is affected, as far as we know: "some customers using X" or "we don't yet know how many customers are affected".] [What to do now, if anything safe and approved, for example a workaround.] We'll update by [time].

**S2 Identified.**
We've found [plain description of what is wrong, without unverified cause]. [Affected scope, confirmed and unknown parts separately.] [What we're doing next.] [What you should do, if anything.] Next update by [time].

**S3 Mitigation in place, monitoring.** Use only when the evidence log has a confirmed row for the mitigation.
We've [action taken, as confirmed], and since [time] we've seen [evidence in customer terms, for example "no further texts sent with wrong times"]. We're monitoring to make sure it stays that way. [What customers should check or do, for example re-send affected items.] Next update by [time].

**S4 Resolved.** Use only after the incident owner clears the incident and recovery is verified.
This is resolved. Between [start] and [end], [what happened, in plain terms]. [Who was affected.] [What we've done to fix it and to stop it happening again, as far as confirmed.] [What customers may need to do.] If you're still seeing a problem, reply or contact [route]. [If a remedy has been approved: how it will be applied. Otherwise say nothing about compensation.]

**S5 Direct email to affected accounts.**
Subject: [Service name]: [issue] affecting your account
Hello [first name], we're writing because [your account / your customers] [was affected / may have been affected] by [issue] between [times]. [What this means for them.] [What we've done.] [What they need to do, with steps.] [Contact route.] We're sorry for the disruption this has caused.

**S6 Out-of-hours holding notice.**
We're aware of [symptom]. Our team is [actually available: "working on this now" only if true; otherwise "available from [time]"]. [Status page link.] [Approved alternative, including emergency services where relevant.]

**S7 Post-incident summary (P0 and significant P1).** Timeline, impact, cause (once confirmed), fixes and prevention, in customer terms; approved by the incident owner and communication owner.

### 4. Sign-off rule

| Message | Drafted by | Facts checked by | Approved by |
|---|---|---|---|
| S1 and S6 | Agent from template | Incident owner (or deputy) | Communication owner, under the essential-notice class ruling |
| S2, S3, S5 | Agent | Incident owner; containment owner for any containment claim | Communication owner; privacy or legal owner where personal data is involved |
| S4, S7 | Agent | Incident owner | Communication owner and accountable CX owner |

Open decisions and next actions: each missing prerequisite (for example a lapsed essential-notice authority or an unnamed deputy), pending approval and open question, with owner, what it unblocks and status (OPEN, PENDING approval, DONE).

## How an agent runs it

1. **Open the plan.** When an incident is opened, fill section 1 and check the essential-notice authority is current. Ask the relationship owner to hold marketing for affected accounts.
2. **If prerequisites are missing.** If any of these is missing (a current essential-notice authority, a named communication owner or deputy, confirmed scope or affected accounts list, containment evidence, privacy or legal instructions), do not wait silently: draft every due message with labelled assumptions and Unknown in their place (for example "we don't yet know how many customers are affected"), and list each missing prerequisite under "Open decisions and next actions" with the action, an owner and what it unblocks, escalating a missing approver to the deputy at once. If no independent reviewer is available, record your own challenge notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval: a missing approval blocks publication, not drafting, and no message goes to a customer without the section 4 sign-off.
3. **Draft S1 fast.** Within the matrix time, draft S1 with confirmed facts only and send it for approval. Silence is worse than "we don't know yet".
4. **Keep the evidence log.** For every claim, record its source and time. Before each update, re-verify each claim still holds.
5. **Update on rhythm.** Draft each update before it is due, even if nothing has changed ("still investigating; next update by").
6. **Link cases.** Link incoming cases to the incident; reply with M-11 and the current status wording.
7. **Close carefully.** Draft S4 only when the incident owner has cleared the incident and recovery is verified. Do not close linked cases automatically; check each for its own outcome.

**What the agent may do alone.** Draft every message, maintain the evidence log, link cases, schedule update reminders, and publish S1 or S6 where the communication owner has a current class ruling that allows standing publication of those templates.

**What the agent may not do alone.** Publish S2 to S5 or S7; say or imply containment, resolution or cause without a confirmed evidence row from the owning function; name or hint at other affected customers; state compensation; decide notification of a personal data breach; contact a regulator, the press or an attacker; change the incident's severity or close it. The communication owner approves external messages; the incident owner owns facts and closure; Quality, Ops, IT and Engineering own containment evidence for their areas; privacy and legal owners decide breach notifications.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] S1 drafted within the matrix time from confirmed facts only.
- [ ] Every factual claim has an evidence log row with source and time.
- [ ] No containment wording without confirmed evidence from the containment owner.
- [ ] Confirmed, unknown and not confirmed parts are stated separately.
- [ ] Every update states the next update time, within the matrix rhythm.
- [ ] No other customer is named or identifiable.
- [ ] No speculation about cause or blame; no compensation promised.
- [ ] The marketing hold for affected accounts is requested from the relationship owner, or listed as a next action.
- [ ] S4 is not drafted for publication before incident owner clearance and verified recovery.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] Every message had its facts checked and was approved under the section 4 sign-off rule (S1 and S6 under a current class ruling) before publication.
- [ ] S1 published within the matrix time, or the delay recorded with reason.
- [ ] Every stated next update time was met.
- [ ] Marketing hold confirmed by the relationship owner for affected accounts.
- [ ] S4 published only after incident owner clearance and verified recovery; linked cases checked individually.

## Worked example

*Fictional example. Fernhill Software Ltd and every figure below are invented for illustration.*

**Incident INC-2026-014, Tuesday 17 November 2026, P1.** Release 4.9.2, deployed at 07:10, saved jobs created on the mobile app with the date shifted by one day, so appointment reminder texts sent by Plus accounts told their customers the wrong day. Incident owner: CTO. Communication owner: CX lead; deputy: CEO. Essential-notice authority: class ruling ER-2026-01 (service incident status page notices S1 and S6, and direct service emails to affected accounts after approval), issued by the CEO as qualified owner, expiring 31 March 2027. Audience: all customers on the status page first, then direct email to affected accounts. Rhythm: P1, next update within 2 hours (matrix MAT-2026-02). Marketing hold: at 09:05 the CX lead, as relationship owner, held marketing to all Plus accounts until scope was known (HOLD-2026-047), narrowed to the 61 affected accounts at 12:40.

**Evidence log (extract).**

| ID | Claim | Evidence | Source owner | Time verified | Status |
|---|---|---|---|---|---|
| E-01 | Some reminder texts show the wrong day | Cases C-3107 and C-3108 | CX lead | 08:47 | Confirmed |
| E-02 | Number of customers affected | None yet | CTO | 08:55 | Unknown |
| E-03 | Jobs created on mobile since 07:10 saved with a one-day offset; Plus reminder texts only | Engineering investigation note | CTO | 09:40 | Confirmed |
| E-04 | Rollback to 4.9.1 complete on all servers | Read-back of deployed version | CTO | 10:42 | Confirmed |
| E-05 | Reminder sending paused; no reminder texts since 10:41 | Messaging provider log | CTO | 10:42 | Confirmed |
| E-06 | 1,284 affected jobs across 61 accounts corrected; 214 texts already sent | Correction script output and provider log | CTO | 12:20 | Confirmed |
| E-07 | Reminders sending correctly | Verified test send | CTO | 15:05 | Confirmed |

**Timeline and messages.**

| Time | Event | Message |
|---|---|---|
| 08:47 | Incident opened from cases C-3107 and C-3108 | |
| 08:58 | | S1 on status page (facts checked by the CTO, published by agent under ER-2026-01): "We're investigating reports that some appointment reminder texts are showing the wrong day, since this morning. We don't yet know how many customers are affected. If you've had a call from a customer about this, please check the job date in Fernhill before replying. We'll update by 10:00." |
| 09:40 | Engineering finds jobs created on mobile since 07:10 saved with a day offset | |
| 09:55 | | S2 (facts checked by the CTO, approved by the CX lead): identified, affects jobs created on mobile since 07:10, Plus reminder texts only (E-03); number of firms affected not yet known (E-02); next update by 11:00 |
| 10:20 | The pooled specialist's first S3 draft read "The issue is contained." The independent reviewer blocked it: the only evidence was "rollback started" in the release channel | Not sent |
| 10:42 | CTO confirms rollback to 4.9.1 read back on all servers, reminder sending paused at the messaging provider, provider log shows zero reminder texts since 10:41 | Evidence log rows E-04 and E-05 confirmed |
| 10:50 | | S3 approved: "We've paused reminder texts and rolled back the change. Since 10:41 no reminder texts have been sent. Jobs created on mobile between 07:10 and 10:40 may show the wrong date; we're working out which ones. Next update by 12:30." |
| 12:20 | Engineering identifies 1,284 affected jobs across 61 accounts and corrects dates; texts for 214 of those jobs had already gone out | |
| 12:30 | | Status page update (S3 format, approved by the CX lead): dates corrected for affected jobs, reminder texts still paused, next update by 14:30 |
| 12:30 | | S5 to the 61 accounts, each listing only its own affected jobs, facts checked by the CTO, approved by the CX lead, and checked by the privacy owner because it lists the firm's own customers; "We've corrected the dates in Fernhill. 214 reminder texts had already been sent with the wrong day; the list below shows which of your customers received one." |
| 14:25 | | Status page update (approved by the CX lead): testing a corrected reminder send before resuming; next update by 16:00 |
| 15:10 | Reminders resumed after a verified correct test send (E-07); CTO clears the incident | S4 on status page, approved by the CX lead and the CEO as accountable CX owner |

**What was not said.** S3 did not say "contained": the 214 texts already sent could not be recalled, so the message described what had stopped and what had already gone out. No message blamed the messaging provider, which had worked correctly. No compensation was mentioned; three firms later asked, and their requests went to the remedy table as goodwill cases. The 23 cases linked to the incident were answered with M-11 and each closed only after its own outcome was checked.

**Honest gap.** S1 went out 11 minutes after the incident was opened, well within the one-hour P1 target, but the status page subscriber list was eight months old, so some affected firms only learned of the incident from S5. A subscriber refresh is on the CX backlog.

**Open decisions and next actions.**

| # | Action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Refresh the status page subscriber list | CX lead | Affected firms learn of incidents from S1 | OPEN |
| 2 | S7 post-incident summary (significant P1) | Agent drafts; CTO and CX lead approve | Customer-facing summary | PENDING approval |

## Common mistakes

- **"Contained" on hope.** Saying it before the owner's evidence shows prevention is the single most damaging incident claim.
- **Going quiet.** A missed update looks like a cover-up; "no change, next update at" is a valid update.
- **Speculating about cause.** Early guesses are often wrong and hard to withdraw.
- **Naming others.** "Like several other plumbing firms in Leeds" can identify customers.
- **Auto-closing linked cases.** Each customer's outcome needs its own check.
- **Compensation in the status update.** Remedies are decided case by case under the remedy register.
