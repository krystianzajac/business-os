# Tool lifecycle record

Executes route IT09 (tool lifecycle), with help guides and training from IT11. Security questions are answered in [SUPPLIER_MODEL_PROVIDER_QUESTIONNAIRE.md](SUPPLIER_MODEL_PROVIDER_QUESTIONNAIRE.md), not repeated here; each tool keeps one row in [ASSET_AND_SAAS_REGISTER.md](ASSET_AND_SAAS_REGISTER.md).

## Purpose

One record that follows a tool from "can we use this?" to "we have switched it off": request, comparison, approval, how we use it, whether the seats are used, and a deliberate end. It applies to every tool, paid or free, because a free tool can still receive business data and bind the business to terms.

## When to use (and when not)

Use it:

- before anyone signs up to, installs or connects a tool, including a free one, a trial or a browser extension;
- to choose between technologies for a new need;
- monthly for the licence check, and at least yearly, or before renewal, for the value review;
- to retire a tool.

Do not use it:

- for software libraries inside our own products (Coding playbook, and Legal's IP and licence register);
- to approve data use by an AI tool; that is section 5 of the asset register, after the questionnaire;
- to hold up urgent work on a tool already approved for that use.

## Inputs and evidence

| Input | Source |
|---|---|
| The need, who has it, what they use today | Requester |
| Tools we already pay for that may do the job | Asset register |
| Terms, price, security evidence | Supplier documents, with date; questionnaire |
| Seats paid, seats used in the last 30 days | Tool admin console; finance subscription list |
| Help requests about the tool | Service desk log |

## Template

### 1. Request and comparison

| Field | Entry |
|---|---|
| Need, in one sentence, and who has it | |
| Existing tool that could do it, and why not | |
| Data it would hold (IT10 class) | |
| Must-haves (any "no" rules the option out) | Terms allow our use and agents' use; single sign-on, or a recorded exception; data export; price within the reservation |
| People and agents who would use it; expected seats | |
| More than one site or company: each one's named user, their needs, and agree or disagree with the reason; the tool owner decides, one tool unless a difference is recorded | |

Score each option left, including "do nothing" and the existing tool. The requester and the tool owner set the weights before scoring.

| Criterion | Weight | Option A | Option B | Do nothing | Evidence |
|---|---|---|---|---|---|
| Does the job, shown in a trial with synthetic data | | | | | |
| Total yearly cost, including set-up, training and leaving | | | | | |
| Security and data answers | | | | | |
| Works with our sign-in, records and agents | | | | | |
| Ease of use and accessibility | | | | | |
| Cost and effort of leaving | | | | | |

### 2. Approval

| Gate | Decided by | Reference and date |
|---|---|---|
| Terms read, then accepted by a named human | Contract owner, after Legal review where required | |
| Data class allowed | Security owner | |
| Spend reserved (or "free": state what we give instead) | Finance | |
| Service level, for a tier-one tool: availability, support response and credits obtained in writing, or the gap accepted | Security owner | |
| Tool owner named; register row created | IT Lead | |

### 3. How we use it (one page, kept with the tool's register row)

| Field | Entry |
|---|---|
| What it is for, and what it is not for | |
| Where to find it and how to sign in | |
| The five things people do most, with steps | |
| What must never go in it | |
| Who to ask; where faults go (service desk) | |
| Who was shown how to use it, and when | |

### 4. Communication tools: the rules people accept

Owner decisions; People publishes them in the policy pack and records acceptance. Covers human and mixed human and agent teams, in the office and remote.

| Question | Decision |
|---|---|
| Which tool for: urgent, team chat, decisions, documents, customers, suppliers | |
| What may never be sent in chat (secrets, customer data classes, approvals) | |
| Where a decision made in chat is recorded | |
| Expected reply times, quiet hours and time zones | |
| Personal accounts and apps for work: allowed or not | |
| Retention, and who may read messages and why (Legal) | |
| How agents identify themselves in channels | |

### 5. Monthly licence check

| Tool | Seats paid | Seats used in 30 days | Use within the licence terms (yes, no, unknown) | Renewal or notice date | Action |
|---|---|---|---|---|---|

### 6. Value review

| Field | Entry |
|---|---|
| Is the need still there? Did it do what section 1 promised? | |
| Cost over the last year against use | |
| Help requests and faults | |
| Overlap with another tool | |
| Decision: keep, reduce seats, renegotiate, replace, retire; by whom | |

### 7. Retirement

| Step | Owner | Evidence |
|---|---|---|
| Users told, with the replacement and the date | | |
| Data exported, checked as readable, and kept or deleted to the retention schedule (Legal holds checked) | | |
| Documents and links moved; nothing live still points to the old tool | | |
| Integrations, tokens, agent access and accounts removed; denial verified | | |
| Notice given in time; last invoice confirmed with Finance | | |
| Supplier's confirmation of data deletion | | |
| Register row set to retired | | |

### 8. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|


## How an agent runs it

1. **Look first.** Check the register for a tool that already does the job.
2. **Compare.** Fill section 1 from supplier documents and a trial the owner has approved, using synthetic data.
3. **If prerequisites are missing.** If any of these is missing (the requester's need, the supplier's terms, the questionnaire result, a spend reservation, or a tool owner), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or evidence: a missing approval blocks use, not drafting. Unknown terms are treated as not permitting our use, and no account is created on an assumption.
4. **Route for approval.** Draft one request to each decider with section 2; the tool owner sends it.
5. **Publish the guide.** After approval, draft section 3, have one real user follow it, and correct it.
6. **Check and review.** Run sections 5 and 6 on their dates; propose the seat cuts and retirements.
7. **Retire.** Prepare section 7; the steps that delete or cancel run only with the tool owner's exact approval.

**What the agent may do alone.** Search the register, compare, score with evidence, draft guides and reviews, read usage and flag unused seats or missed notice dates. A person, or an executor on a qualified route, sends every message.

**What the agent may not do alone.** Accept terms, sign up, start a trial, buy, cancel, delete data, remove a person's access, or approve a tool, a data class or an exception.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] The existing tool and "do nothing" were compared, not only new options.
- [ ] Weights were set before scores, and every score points to evidence.
- [ ] A free tool went through the same gates as a paid one.
- [ ] The how-to page names what must never go in the tool and who to ask.
- [ ] Every tier-one tool has a written service level or an accepted gap.
- [ ] Seats paid and seats used come from the console, with the date.
- [ ] Open decisions are listed, each with an owner.

### Adoption gates (before the output is used or published)

- [ ] Every section 2 gate that applies is closed by the person named.
- [ ] One real user followed the how-to page successfully.
- [ ] For retirement: the export was opened and checked, and access denial was verified, before anything was deleted.

## Worked example

*Fictional example. Fernhill Software Ltd and every detail below are invented for illustration.*

**TL-2026-04, team whiteboard, value review on 20 November 2026.** Tool owner: head of growth. Seats paid 14, used in the last 30 days 3 (admin console, 20 November). Two of the three use it only for a quarterly planning board, which the office suite also offers. No help requests. Notice date 15 December 2026.

| Field | Entry |
|---|---|
| Decision proposed | Retire; move the planning board to the office suite |
| Decided by | Head of growth, 21 November 2026 |
| Data | 9 boards exported; opened and checked by the third user, 24 November |
| Links | 2 live links found in the handbook, both replaced |
| Notice | Finance and operations manager gives it by 8 December |

**Open decisions and next actions.**

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Give notice | Finance and operations manager | End of billing | OPEN |
| 2 | Remove the single sign-on link and verify denial, after the notice date | IT support partner | Closing the register row | OPEN |

## Common mistakes

- **"It's free, so nobody needs to approve it."** The terms and the data still matter.
- **Scoring after choosing.** Set the weights first or the sheet only decorates a decision.
- **Cancelling before exporting.** Open the export and read it first.
- **A guide nobody followed.** Watch one person use it.
