# Service desk and awareness programme

Executes route IT11 (service desk, tools help and awareness). Access requests go to [JOINER_MOVER_LEAVER_CHECKLIST.md](JOINER_MOVER_LEAVER_CHECKLIST.md), tool requests to [TOOL_LIFECYCLE_RECORD.md](TOOL_LIFECYCLE_RECORD.md), and anything that may be an incident to [SECURITY_INCIDENT_RUNBOOK.md](SECURITY_INCIDENT_RUNBOOK.md) at once.

## Purpose

Give everyone one place to ask for IT help, with an owner and a reply time, and use what comes in to decide what to teach. The same record runs the awareness programme: a short course each quarter, on the mistakes that really happen here, with a check that people can do the safe thing and not only that they attended.

## When to use (and when not)

Use it:

- daily, for every internal IT request, whoever answers it (person, agent or outside partner);
- monthly, to look at repeats;
- quarterly, to plan and run awareness, and for each joiner in their first week.

Do not use it:

- for customer support (Customer experience owns that);
- to discuss a suspected incident in the open queue; open IT07;
- to score or shame named people.

## Inputs and evidence

| Input | Source |
|---|---|
| Requests | One intake: a form, mailbox or channel the owner chose |
| Who the requester is | Identity provider, never the message itself |
| How-to pages | Tool lifecycle record, section 3 |
| Incident and near-miss themes | Incident records, anonymised |
| Joiners and training records | People's training record |
| Data protection topics | Legal |

## Template

### 1. Service desk set-up (owner decisions)

| Field | Entry |
|---|---|
| The one intake, and what to do if it is down | |
| Cover hours, who answers, who covers absence | |
| Reply and fix targets: cannot work; work slowed; question or request | |
| What an agent may answer alone; what always goes to a person | |
| Remote help: approved tool; the user starts or accepts each session, sees it, and can end it | |

### 2. Request log

| ID | Received | Requester (verified how) | Type (fault, how-to, access, new tool, equipment, possible incident) | Impact | Owner | Reply due and sent | Fixed, confirmed by the requester | Cause |
|---|---|---|---|---|---|---|---|---|

A password or multi-factor reset needs the requester's identity checked by a second route. Urgency or seniority never replaces the check.

### 3. Monthly review

| Question | Answer |
|---|---|
| Requests, reply target met, still open past target | |
| Top three repeat causes | |
| For each: fix the cause, write or correct a how-to page, or teach it | |
| Tools with many requests: pass to the tool's value review | |

### 4. Awareness plan (one row per quarter)

| Quarter | Topic, and why now (incident, near miss, request pattern, new threat) | Audience (all, finance, admins, engineers, new joiners) | Format and length | Check that people can do it | Owner |
|---|---|---|---|---|---|

Cover at least these each year: phishing and payment fraud; passwords and multi-factor authentication; devices, screen lock and loss; data protection in daily work (with Legal); safe use of AI tools and agents; how to report, quickly and without blame; the tools people use most.

### 5. Session record

| Field | Entry |
|---|---|
| Topic, date, material version | |
| Invited, completed, outstanding (from the training record) | |
| Check used and result as a group figure | |
| Phishing simulation (optional module M2): scope agreed with People and Legal; no real credentials collected; reported, clicked and ignored as group figures | |
| What changes next quarter | |

### 6. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|


## How an agent runs it

1. **Sort.** Classify each request. A possible incident leaves the queue for IT07 immediately.
2. **Check who is asking** through the identity provider before anything touching access or data.
3. **Draft the answer** from the how-to page; if there is none, draft the solution and a new page. The person on the desk sends it.
4. **If prerequisites are missing.** If any of these is missing (a chosen intake, cover hours, a how-to page, the training record, or a person to take what the agent may not do), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or evidence: a missing approval blocks use, not drafting. An unverified requester gets general help only.
5. **Review.** Each month draft section 3 from the log. Each quarter draft sections 4 and 5 from section 3 and the incident themes.
6. **Follow up.** List people whose training is outstanding and draft the reminders; report to their manager only as the People policy allows.

**What the agent may do alone.** Classify requests, draft answers from approved pages, draft reminders, pages and courses, and prepare group figures. A person, or an executor on a qualified route, sends every message.

**What the agent may not do alone.** Send an answer, reset a credential, change access, start a remote session without the user's consent, run a phishing simulation (M2 needs its agreed scope), or report an individual's result outside the People policy.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Every request has an owner, a type and a reply time.
- [ ] Requests touching access show how the requester was verified.
- [ ] Each repeat cause has one action: fix, page or lesson.
- [ ] Each quarter's topic has a reason taken from evidence.
- [ ] Completion and results are group figures; outstanding people are named only in the People record.
- [ ] Open decisions are listed, each with an owner.

### Adoption gates (before the output is used or published)

- [ ] The security owner approved the set-up in section 1 and the year's plan.
- [ ] Legal checked the data protection material; People agreed how results are used.
- [ ] A request closed as fixed was confirmed by the requester, or the attempt to confirm is recorded.

## Worked example

*Fictional example. Fernhill Software Ltd and every detail below are invented for illustration.*

**Monthly review, November 2026.** 31 requests; 28 replied to within target; 2 still open past target. Top repeat cause: 7 requests about sharing a document with an outside accountant or customer. Action: correct the how-to page (IT pooled specialist, 4 December) and use it as the next topic.

**Awareness, quarter 4.** Topic: sharing files safely, because of the seven requests and one near miss in which a link was open to anyone. Audience: all 14 staff. Format: 20 minutes, live. Check: each person shares a test file with one named outside address, and the setting is read back. Invited 14, completed 12; 11 of 12 set it correctly the first time. Two people outstanding, due 11 December.

**Open decisions and next actions.**

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Turn off "anyone with the link" by default | CTO | Removes the cause | PENDING approval |
| 2 | Run the session for the two outstanding people | CX lead | Quarter 4 complete | OPEN |

## Common mistakes

- **Help by private message.** Nothing is learnt and nobody covers absence.
- **Resetting access because the request sounds urgent.** That is the attack.
- **Counting attendance.** Check that people can do the safe thing.
- **Teaching the same slides each year.** Use this quarter's evidence.
