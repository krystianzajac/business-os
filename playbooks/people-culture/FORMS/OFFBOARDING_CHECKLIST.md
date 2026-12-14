# Offboarding checklist with access read-back

Executes route R04 (offboarding and role change), with IT's access route, Finance's payroll inputs and R10 knowledge transfer. Mirrors the access rows of the [onboarding plan](ONBOARDING_PLAN.md); feeds the [skills and succession matrix](SKILLS_AND_SUCCESSION_MATRIX.md) when a leaver held unique knowledge.

## Purpose

When someone leaves, or an agent is reassigned or retired from a role, every grant the role carried must end on time and be proven ended, open work and knowledge must pass to a named owner, and the final pay input must be right. The checklist makes those three things routine, and makes the proof explicit: a revocation is not done when it is requested, only when IT reads the state back from the system and it matches.

Stale access is an incident, not a backlog item (CORE_RULES rule 12). A leaver who can still log in, an agent whose lease survived its role, or a shared password nobody rotated are direct routes to data loss. The checklist is built to find them.

The checklist also protects the person leaving. A respectful, organised exit with a clear final pay input and an opt-in exit conversation is part of a fair culture. Dismissals and redundancies are human-led with the adviser; this checklist covers only the practical steps that follow a decision already made.

## When to use (and when not)

Use it:

- for every human leaver, whatever the reason, from the moment the leaving date is known;
- for internal moves where the old role's access is not needed in the new role;
- for every agent reassigned or retired from a role, and for any agent identity no longer needed;
- for contractors at the end of an engagement (with the [contractor engagement checklist](CONTRACTOR_ENGAGEMENT_CHECKLIST.md) exit section).

Do not use it:

- to decide or communicate a dismissal, redundancy or disciplinary outcome. Those are human decisions with qualified advice (R07);
- for emergency containment of a compromised identity. That is IT's incident route first; this checklist follows afterwards.

## Inputs and evidence

| Input | Where it usually lives | Minimum useful amount |
|---|---|---|
| Leaver or role change record with last day and revocation deadline | HR system, or assignment record for agents | Date and time |
| Every grant the holder has | Identity directory, SaaS admin consoles, shared vaults | Full list from IT, plus a check of shared accounts |
| Role card (to know what the role touched) | Role register | Current revision |
| Open work and leases | Task board, action ledger | Full list |
| Equipment issued | IT asset register | Full list |
| Final pay items | HR system, leave record | Holiday balance, notice, any approved items |
| Knowledge held | Skills and succession matrix | Rows where the holder is the only source |

## Template

### 1. Header

| Field | Entry |
|---|---|
| Subject reference, role ID | |
| Type | [human leaver / internal move / agent reassignment / agent retirement / contractor end] |
| Decision or notice reference | |
| Last working day | |
| Revocation deadline | [date and time; default end of last working day] |
| Manager or role owner | |
| IT owner | |
| Successor or interim owner for the work | |

### 2. Access revocation and read-back

| # | System or grant | Grant type | Revocation requested | Revoked by (IT) | Read-back result | Read-back time |
|---|---|---|---|---|---|---|
| 1 | Identity provider account | | | | [sign-in refused / still active], IT record ID | |
| 2 | Email (forwarding or delegation decided by manager) | | | | | |
| 3 | Each SaaS tool on the role card | | | | | |
| 4 | Shared accounts and passwords the holder knew | | | [rotated] | | |
| 5 | API keys, tokens, leases, scheduled jobs (agents) | | | | | |
| 6 | Physical access (keys, fobs, alarm codes) | | | | | |
| 7 | Personal devices with company data (per policy) | | | | | |

Read-back rule: IT pulls the state from each system after revocation and records it. "Requested" is not done. IT returns its closed access record with evidence of a refused sign-in or use; record its ID here. "Disabled" alone does not close a row. Any grant still active after the deadline opens an incident with IT at once.

### 3. Work, knowledge and records

| # | Item | Owner | Due | Done |
|---|---|---|---|---|
| 8 | Open tasks reassigned on the board to named owners | Manager | | |
| 9 | Customer, supplier or candidate contacts told who to contact (approved wording) | Manager | | |
| 10 | Knowledge transfer: rows where the holder is the only source, with the receiver and how it is recorded | Manager | | |
| 11 | Documents in personal drives moved to the authoritative record | Holder, then manager | | |
| 12 | Agents: in-flight actions reconciled (none dispatching or unknown); leases released; checkpoint archived | People Lead with IT | | |
| 13 | Role register updated: holder removed, role VACANT or successor recorded | People | | |

**Knowledge capture for a departing lead or sole expert (start at notice, finish a week before the last day):**

| Topic | What they write or show | Receiver confirmed they can do it |
|---|---|---|
| Vision: what good looks like for this service, and what they would change next | | |
| Recurring tasks: what, when, how, where the record is | | |
| People who matter: role, what they rely on us for, how to work with them (no private opinions) | | |
| Open promises and risks: to whom, by when | | |
| Decisions and the reasons behind them | | |
| The receiver does one full cycle while the leaver watches | | |

### 4. Pay, equipment and goodbye (humans)

| # | Item | Owner | Due | Done |
|---|---|---|---|---|
| 14 | Final pay input to Finance: last day, holiday balance, notice items, approved items only | People to Finance | Payroll cut-off | |
| 15 | Leaver tax documents issued by the payroll provider | Finance | | |
| 16 | Equipment returned from every site and home, and wiped, or written off with Finance; loss or damage handled only under the written policy, any deduction checked by the adviser | IT | | |
| 17 | Promise register checked: anything still owed is delivered, settled or decided by the owner | People | | |
| 18 | Exit conversation offered (opt-in, with someone other than the line manager if preferred) | People | | |
| 19 | Reference policy stated (who gives references, what is confirmed) | People | | |
| 20 | Retention and deletion dates set for the leaver's records per policy | People | | |

### 5. Close

| Field | Entry |
|---|---|
| All grants read back as revoked by the deadline | [yes / no: incident ID] |
| Open work all owned | |
| Closed by and date | |
| Verified by (different identity) | |

### 6. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

List each missing input, Unknown grant, pending approval and open question here, with an owner.

## How an agent runs it

1. **Open the checklist** when the leaver or role change record appears; set the revocation deadline from it.
2. **If prerequisites are missing.** If any of these is missing (the leaver or role change record with a last day, the full grant list from IT, the role card, the open work and lease list, the equipment list, the final pay items or the knowledge rows from the succession matrix), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. A grant not yet confirmed is listed as Unknown, never as revoked. Never invent or infer facts about the leaver (reasons for leaving, conduct or health), and no message to the leaver or their contacts rests on an assumption. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or evidence: a missing approval blocks use, not drafting.
3. **Get the full grant list from IT**, then compare it with the role card and look for what directories miss: shared accounts, tools paid on a card, personal API keys, scheduled jobs.
4. **Raise revocation requests** to IT for the deadline, through IT's route.
5. **Collect read-back** from IT after the deadline for every row; record results and times. Escalate any active grant as an incident immediately.
6. **Track work and knowledge** items with the manager, and update the succession matrix.
7. **Prepare the final pay input** from the HR record for Finance; never compute or change pay beyond approved inputs.
8. **Close** only when every grant is read back as revoked and every work item has an owner; send to a verifier.

**What the agent may do.** Open and maintain the checklist; compile grant lists; raise requests to IT; record read-backs; open incidents for stale access; chase owners; draft contact notices and the exit conversation invitation; prepare the final pay input; update the role register after the human decision.

**What the agent may not do.** Revoke or grant access itself (IT executes); decide email forwarding or monitoring of a leaver's mailbox (manager with policy and adviser); communicate a dismissal or redundancy; compute or change pay beyond approved inputs; read a leaver's personal files or mailbox; close the checklist with any grant unconfirmed. Humans decide: the manager on work and contacts; IT on revocation; Finance on pay release; the people owner on anything contested.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does.

### Draft quality (a first draft must pass these)

- [ ] Revocation deadline set from the record, before the last day.
- [ ] Grant list includes shared accounts, card-paid tools, keys, tokens and scheduled jobs, each with a revocation request.
- [ ] Every open task and contact has a named owner.
- [ ] Single-source knowledge rows are listed with a receiver and how the knowledge will be recorded.
- [ ] Final pay input contains approved items only, taken from the HR record.
- [ ] Missing inputs, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] Every row has a read-back result, time and record ID from IT, not a request date.
- [ ] Any active grant after the deadline has an incident ID.
- [ ] Single-source knowledge is transferred and the succession matrix updated.
- [ ] Final pay input sent to Finance and met the cut-off.
- [ ] Agents: no action left dispatching or unknown; leases released.
- [ ] Closed by one identity and verified by another.

## Worked example

*Fictional example. Fernhill, its people, agents and all figures below are invented for illustration.*

### Human leaver: inside sales representative, L-2026-04

Resigned 20 Nov 2026; notice served; last working day Friday 18 Dec 2026; revocation deadline 18 Dec, 17:30. Manager: Head of Growth. IT owner: CTO. Interim owner for accounts: Head of Growth until a replacement is decided (open action 1).

| # | Grant | Read-back | Time |
|---|---|---|---|
| 1 | Identity provider | Sign-in refused; IT record IT-2026-219 | 18 Dec 17:34 |
| 2 | Email | Sign-in refused; IT record IT-2026-219; auto-reply approved by Head of Growth; forwarding to Head of Growth for 30 days per policy | 18 Dec 17:34 |
| 3 | CRM, phone tool, calendar booking, case system (read) | Sign-in to each refused after single sign-on was revoked; IT record IT-2026-219 | 18 Dec 17:36 |
| 4 | Shared webinar account (shared password) | **Still usable at 17:45**; after rotation, old password refused | 18 Dec 17:45; 18 Dec 18:10 |
| 5 | API keys and tokens | None found in the IT grant list or the CRM and webinar admin consoles | 18 Dec 17:40 |
| 6 | Office fob | Returned; deactivated | 18 Dec 16:50 |
| 7 | Phone with company email | Work profile removed | 18 Dec 16:55 |

Row 4: the webinar tool was paid on a company card and not in the identity provider, so single sign-on revocation missed it. The agent found it by comparing the role card's tool list with the directory. Incident INC-2026-031 opened at 17:47; the CTO rotated the password at 18:05 and moved the tool behind single sign-on the following week. No login after 17:30 appeared in the tool's log. Lesson recorded: every tool on a role card must be in the identity provider or on the shared-accounts list.

Work: 14 open opportunities reassigned to the Head of Growth on the CRM; 9 prospects sent the approved "new contact" note. Knowledge: the representative was the only person who had run the landlord partner demo; recorded a walkthrough on 16 Dec, stored in the sales playbook; succession matrix row updated the same day. Final pay input sent 7 Dec for the December cut-off: last day, 2.5 days untaken holiday per the HR record, no other items. Leaver tax documents issued by the payroll provider with the December payroll. Laptop returned and wiped. Reference policy stated in the leaving letter (the finance and operations manager confirms dates and role only). Retention and deletion dates set for the leaver's records per policy. Exit conversation offered; taken with the CX lead at the representative's request; themes summarised without attribution in the quarterly feedback report. Closed by the People Lead agent 21 Dec; verified by the shared independent reviewer on 21 Dec, with row 4 shown as an incident, not as "done".

### Agent role change: Runtime A leaves the daily figures checker role

Type: agent reassignment (RAR-2026-007). Runtime A leaves the role completely and does not stay as reviewer. Revocation deadline 4 Dec, 12:00. IT revoked its read access to the four source lists and its write scope on difference notes; read-back at 11:20 showed no remaining scope for this role, and a test read of the open invoices list was refused. Scheduled job: the 07:00 run was removed, and the 7 Dec run did not start. In-flight: one open difference on the support cases figure from 3 Dec, handed to Runtime B with its source rows. Role register: ROLE-EX-04 holder Runtime B from 7 Dec. Runtime A is proposed for drafting meeting notes, a different role that needs its own card and qualification; it holds no access until then. Closed by the People Lead agent on 7 Dec; verified by the shared independent reviewer on 7 Dec.

**Honest gap.** The shared webinar account shows that this checklist depends on the grant list being complete. Until IT finishes the SaaS register, card-paid tools are found by comparison and memory, which is not a control.

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Decide whether and when to replace the inside sales role | Founder and CEO | End of interim account ownership | OPEN |
| 2 | Finish the SaaS register so every card-paid tool is in the identity provider or on the shared-accounts list | CTO | A complete grant list | OPEN |
| 3 | Qualify Runtime A for drafting meeting notes, or retire it | People Lead agent prepares; founder decides | Runtime A's next role | OPEN |

## Common mistakes

- **Requested equals done.** Only read-back counts.
- **Forgetting shared accounts** and tools bought on a card.
- **Agents forgotten.** Leases, tokens and scheduled jobs outlive roles unless revoked.
- **Revoking late to be kind.** Plan the goodbye around the deadline, not the other way round.
- **Leaving work unowned.** Customers and candidates notice before the board does.
- **Reading a leaver's mailbox without policy.** Forwarding and access follow written policy and advice.
- **Pay surprises.** Holiday balance and notice items checked against the HR record before the cut-off.
