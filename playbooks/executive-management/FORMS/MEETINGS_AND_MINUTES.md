# Meetings and minutes

Executes route E05 for any meeting, and E07 for board and shareholder meetings. Company meetings stay in the [operating rhythm](OPERATING_RHYTHM.md) calendar. Legal owns notice, quorum, statutory minutes and filings.

## Purpose

Hold only meetings that decide or unblock something, and leave each one with actions people agreed before they left the room.

## When to use (and when not)

Use it for every meeting with a decision, for board minutes, and for a shareholder meeting. For a weekly support meeting use the triage agenda in the Customer experience playbook.

Do not use it for one-to-ones or personal matters (People), or to replace a short message.

Before it sends or saves any invite it follows the draft recipe [book-a-meeting](../../../recipes/book-a-meeting/RECIPE.md): a place or video link in every invite, the right people and time zones, and a read-back.

## Inputs and evidence

| Input | Source |
|---|---|
| Decision or problem | Decision queue, board |
| Last actions | Task board |
| Papers | Owners, two working days before unless the owner sets another rule |
| Board or shareholder rules | Articles, shareholder agreement, Legal |

## Template

### 1. Agenda

| Field | Entry |
|---|---|
| Purpose in one sentence: "By the end we will have decided..." | |
| Could a message or a decision memo do this? | |
| Chair, note-taker, people needed (role) | |
| Date, length, place or link, access needs, time zones | |
| Recording or AI notes: everyone told and allowed? | |
| Who may cancel or move it (role) | |

| Minutes | Topic as a question | Owner | Paper | Decision needed |
|---|---|---|---|---|

No purpose or no owner: the agent proposes to cancel or move it. The person named in the agenda decides; if nobody is named, the person who called the meeting. A board, shareholder or other formal meeting stays as called until Legal has checked the notice rules and the person whom the articles allow has decided.

### 2. Minutes

| Part | Entry |
|---|---|
| Present, absent, joined or left (when) | |
| Interests declared | |
| Last actions: done, late with new date, or dropped with reason | |
| Decisions: exact words, who decided, reason, objections | |
| Questions that belong to another function: new owner, accepted by them | |
| Put off until later: what will bring it back, and a date to look again | |

| # | Action ("[owner] to [do what]") | Owner agreed | Due | Accepted as done by | Task |
|---|---|---|---|---|---|

Read actions aloud and agree them before closing. Nobody absent gets an action without accepting it. Minutes go out within one working day, actions straight to the board. "When we grow" is not a date: name the trigger, such as a number of customers, and the next check.

### 3. Board meeting

| Step | Owner | Done |
|---|---|---|
| Notice, quorum and reserved matters checked | Legal | |
| Pack from E07 sent in time; conflicts asked for | Company secretary or owner | |
| Draft minutes: decisions, reasons, conflicts, documents relied on; no word-by-word record | Note-taker | |
| Chair corrects; directors comment by the agreed date | Chair | |
| Approved at the next meeting or by the method the articles allow; signed as they require | Directors; Legal confirms how | |
| Stored in the statutory record; resolutions and filings done | Legal | |

Minutes stay DRAFT until approved. Corrections are shown, never silently made.

### 4. Shareholder or annual meeting

| Step | Owner | Done |
|---|---|---|
| Is a meeting required or wanted, and in what form? | Legal, owner | |
| Date, notice period, recipients from the current share register, proxies | Legal | |
| Papers: accounts, resolutions, appointments | Finance, Legal | |
| Identity, quorum, votes and proxies counted by two people | Legal | |
| Minutes approved and stored; filings made; results sent | Legal | |

### 5. Yearly review of recurring meetings

For each: decisions made, hours spent (`=people*hours*times`), actions done on time. Keep, shorten, merge or stop.

### 6. Open decisions and next actions

| # | Missing prerequisite, pending approval or open question | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. Draft the agenda from the decision queue and open actions. Suggest a message instead where no decision is needed.
2. **If prerequisites are missing.** With no purpose, chair or paper, propose to cancel or move it to the person who may decide that (section 1). For a formal meeting, ask Legal first. Unknown notice or quorum goes to Legal in section 6.
3. Take notes only if allowed. Write decisions in the words used and mark anything unclear as a question.
4. Show draft actions on screen before the end. Record acceptance.
5. Send approved minutes to the people present; add actions to the board; chase before the due date.

**What the agent may do alone.** Draft, remind, calculate, create agreed tasks.

**What the agent may not do alone.** Record without agreement, decide, vote, cancel or move a meeting, approve minutes, give formal notice, or assign work nobody accepted.

## Quality checklist

### Draft quality (a first draft must pass these)

- [ ] The purpose names a decision or a problem to unblock.
- [ ] Every action has one owner who agreed, a date and someone who accepts it as done.
- [ ] Every postponed item has a trigger and a date.
- [ ] Facts, decisions and opinions are kept apart.

### Adoption gates (before minutes are final)

- [ ] The chair approved them; the board approved board minutes.
- [ ] Legal confirmed notice, quorum, resolutions and filings where they apply.

## Worked example

*Fictional example. Fernhill and every figure, record ID and date are invented for illustration.*

Purpose: "Decide whether support opens on Saturdays." Four people, 30 minutes: 4 x 0.5 = 2 hours. Decision by the Founder and CEO: a four-week trial. Action: "CX lead to publish a Saturday rota by Thursday", accepted in the room. A question about weekend pay goes to the people owner, who accepts it. "Phone support on Sundays" is put off: look again at 1,200 customers, or in June.

| # | Missing prerequisite, pending approval or open question | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Weekend pay rule | People owner | The rota | OPEN |

## Common mistakes

- **"We should look at that."** Who, by when?
- **Minutes that arrive a week later.**
- **Giving the action to the person who missed the meeting.**
