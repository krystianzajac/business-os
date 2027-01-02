# Recipe: run a lead agent with a standing team (v0.6.0-rc.1)

| Field | Value |
|---|---|
| ID, revision, status | `agent-teams`, v0.6.0-rc.1, candidate (draft, not approved) |
| Classification | missing |
| Classified by | missing |
| Checked by | missing |
| Record | missing |
| Status | draft-only |
| Owner, approver | Engineering lead; the human decision-maker approves adoption |
| Capabilities | `tasks.write` (shared task list), `messages.send` |
| Policy pins | Common architecture v0.2 (working with humans; lead with a standing team) |

**First step: if Status says draft-only, prepare and show, and stop before any effect.**

## Purpose

Vendor neutral; a Claude Code example is at the end.

Keep delivery moving in parallel while the lead stays available to humans. A lead coordinates; teammates produce; nobody waits for the lead to finish a conversation.

## When to use

- Use a team when work has two or more independent strands, needs adversarial or UX review, or will run for more than an hour.
- Use a single agent for small, sequential or routine changes: a team costs more and adds coordination.
- Start with 3 to 5 teammates. Grow only after measuring accepted output, conflicts and cost.

## Roles

- **Lead:** owns the plan, the shared task list and all commitments; talks to humans; is the only one who commits to protected branches, merges or deploys.
- **Implementer:** writes the change on its own branch or worktree.
- **Devil's advocate:** challenges the design and the implementation while it is being built, not after.
- **Experience reviewer:** reviews screens, copy or outputs as a user would (screenshots, phone width, both themes).
- **Independent verifier:** joins late, reviews the frozen commit only, and never helped build it.
- Name teammates by role and task (for example impl-checkout, da-checkout), so messages and logs are self-explaining.

## Operating rules

1. **Shared task list:** every task has an owner, a status, dependencies and acceptance criteria. Teammates claim unblocked tasks; the lead assigns the rest. A claim writes the owner and the done-marker path in the same step, so the watcher knows where to look; a claim without a marker is the classic "finished, nobody noticed" failure. An ask to a person is a task too: see [Owner attention](#owner-attention).
2. **Persistent teammates:** keep a teammate through every round of its task so it remembers the work; retire it when the task is accepted.
2a. **Peer talk by default:** teammates settle design and build questions directly with each other (for example implementer and devil's advocate), copying the lead. Work does not wait for the lead: a positive verdict means go; only a negative verdict waits for the lead's ruling, and the lead can overrule at any time. The lead is not a switchboard.
2b. **Verifier walled off:** the independent verifier never talks to the implementer. It reads only the frozen commit and the acceptance criteria, because an implementer can talk a reviewer round.
2c. **Files are the record, messages only notify:** write every verdict or ruling to a known file before sending the message. When messages cross, the files decide; if the files disagree, the stricter one applies until the lead rules.
2d. **Messages land at idle points:** a busy teammate reads a message only at its next idle point (Coding [convention 4](../../playbooks/coding/OPERATIONS/AGENT_TEAM_CONVENTIONS.md)). A ruling that must land before a freeze is given before the teammate starts, or the freeze waits for the teammate's written acknowledgement in a file.
3. **Done signals:** each teammate writes its result to a known place and leaves a done marker; the lead's watcher checks for markers, so a teammate that finishes quietly is never missed.
3a. **Register at creation:** spawning a teammate, handing work back and writing a question file each add a watch entry in the same step, as in [register at creation](../register-recurring-responsibility/RECIPE.md) (ad hoc commitments). A check compares the live teammates with the watch list and flags any difference.
4. **Health check:** flag teammates that are stalled, idle with unread messages, or in progress after work stopped. "Running" alone is never healthy: each check reads the teammate's last write (transcript or log time) and alerts past a set gap, as [`watchdog_probe.py`](../../playbooks/coding/CONTROL/scripts/watchdog_probe.py) does for a live process with a stale transcript ([setup](../../playbooks/coding/CONTROL/WATCHDOG_SETUP.md)). An agent may not wake when a background job it started finishes: watch the job's output file directly and nudge the agent within minutes if it wrote nothing new, rather than waiting for its message (Coding convention 9).
4a. **The watcher is watched:** the watcher writes a heartbeat each run, and a separate scheduled check, never the watcher itself, alerts when it is stale ([`health_probe.py`](../../playbooks/coding/CONTROL/scripts/health_probe.py), `WATCHER_STALE`).
5. **Single writer:** one lead commits, merges and deploys; teammates propose. This keeps attribution and branch protection meaningful.
6. **Lead availability:** the lead answers humans at any time and keeps the queue moving; conversation is never a reason for the team to idle.
6a. **Answers that may not have landed:** when an agent answers a person's non-trivial question and judges the answer may not have reached them (it came slowly, they moved on or went quiet without reacting, it was long or buried, or it was a busy stretch), it logs the question in the person's own words and a short answer as one unseen-answer record (a line of structured text in a file or issue the person reads) where the person will see it. Never log a trivial answer or one the person clearly acknowledged. When the person reacts to it, the agent records the new state.
6b. **Never idle on one blocker:** the lead keeps a written queue of work that nothing blocks. When it waits on a person, the next routine check starts the next item, within the session and spending limits. Accepted feedback is in that queue: each item is built or declined with a reason.
6c. **Ask for a review, do not mention it:** a change that waits for a reviewer has a live request of the kind that reviewer acts on, for its current revision. A status note is not a request.
6d. **A question to many goes to each:** post it where each recipient already looks, usually its own thread, and record for each one that it arrived. No sign by the next check means not delivered; send it another way.
7. **Outcomes, not activity:** report accepted results, evidence and blockers. A claim that something passed names the evidence file and the step in it; a step that did not run is written NOT CHECKED, never PASS. A readiness claim ("checked", "ready") says what it covered: the sources compared, the kinds of error looked for and what was left out. A further pass takes a different brief; the same brief again widens nothing.
7a. **Resolve a thread when its ask is done:** do what the comment asked, reply with what changed and where, then resolve it. A thread that still waits for an answer from anyone stays open.
8. **Resume risk:** if a session is resumed or compacted, check which teammates still exist before relying on them.

## Shared channels

For any agent connected to a busy shared room (a team chat, a group thread, a shared inbox's chat view). A message an agent can see is not a request to it.

1. **Observation is not instruction:** before any session is touched, each event is classified as a direct request, a mention, an approval, a correction, an observation or noise. Only the first four can become a turn, and only where the surface's policy names them. An observation may go to a separate context store if the policy allows, and only from an authenticated, authorised sender and channel on a surface the policy names, with declared metadata; anything else is silence with nothing kept; it never steers, interrupts or queues anything in a live session, and starts no typing indicator.
2. **Silence is decided before the model:** when the policy says no reply, the event is dropped before any model call, with a typed silent outcome and a reason in the operator log. Never ask the model to answer with a no-reply token: that still spends a call, shows the event to tools and failure handlers, and can leak wrapper text.
3. **The order:** authenticate the event (only an explicit, verified yes counts; a malformed or missing value is unauthenticated), decide whether it is eligible, authorise the sender and the channel, and only then allow anything visible: a typing indicator, a busy notice, a refusal or an error. Before that point a failure goes only to protected operator logs or alerts.
4. **Explicit per surface:** the policy names the triggers for each surface and can be read without reading any message. Safe default: in a direct message, direct requests, approvals and corrections; in a shared space, an explicit mention only. Deciding "relevance" by sending every group message to a model is not a trigger. A configured trigger can only narrow which of the four request kinds are eligible: observation and noise are never a trigger, and a policy that names them is refused.
5. **Adapter metadata has a declared contract:** platform metadata a local integration adds is declared; an undeclared field fails the integration's contract test before deployment, against the installed gateway version (see [agent-runtime-upgrade](../agent-runtime-upgrade/RECIPE.md), step 4).
6. **Public failure wording is designed:** for an ineligible event the only public outcome is silence. For an eligible one, each known failure class maps to a short, stable, approved message; an internal exception, its terms or a pointer to logs never reaches the room.

[`ingress_policy.py`](ingress_policy.py) is a reference implementation of rules 1 to 4 and 6, with offline tests on synthetic events: an ordinary group comment makes no model call and posts nothing; the same text is eligible in a direct message; an unauthorised comment with malformed metadata posts nothing; a failure after eligibility posts only approved wording. It shows the order; it is not the platform's enforcement.

## Owner attention

For an owner who is often away from the machine and reads on a phone. The lead keeps these; teammates who talk to the owner keep them too. Items 4, 4a and 11 to 13 apply to any person the agent works for.

1. **Every ask is a card:** anything asked of the owner becomes a blocked card on the shared task list or board, with a one-line ask and the owner named as its owner, in the same turn the ask is made. An ask made only in chat is lost when the conversation moves on. A blocked card with no human owner, or an in-progress card with no update for a set time, is flagged by the health check.
2. **The answer goes last:** the answer to the owner is the final message of the turn, short and plain. Text written earlier in a turn may be collapsed and never read. Its first sentence answers the exact question asked, with any figures read at that moment and the time they were read.
2a. **Mark what is for the owner:** every message meant for the owner starts with `FOR YOU:`, or the same two words in the owner's language, whoever writes it: mostly the lead, but also a reviewer or helper who goes to the owner directly with a serious concern. A message to another agent never carries the mark.
3. **No announced-but-unrun actions:** never end a turn announcing an action that has not run ("I will now merge it"). Do it before the turn ends, or register it with a date ([register at creation](../register-recurring-responsibility/RECIPE.md)) so a check reads it back.
4. **No local paths:** never send a remote owner to a local path or localhost. Deliver each file through a route the person who asked can open (attachment, shared drive, the board) and say which route was used. Before sharing a file, check the intended recipient and the route against the approved audience: the person who asks may be asking for somebody else, for a group, or be an agent, and asking puts nobody inside the audience. Share only inside it; anyone else needs the usual approval. Before calling a file ready, confirm that the person who asked can open it, or say in the same message what is missing.
4a. **Give the link:** when the next step is the person's, look up the direct link to the setting, page or document and give it with the shortest concrete action. A menu path may accompany the link, never replace it. "I have no link" comes only after looking, with what was searched and the next best route.
5. **One ask at a time:** a message that asks for something holds one ask, says the context first and can be understood alone. Other open asks stay on their cards. Keep one approval link live at a time, and do not replace it while the person may be using it.
6. **Interrupt for three things:** a result, a decision or a fault. Anything else, and "nothing new" above all, goes to a log. The owner may narrow or widen this. Anything with a time limit is told at once, with what to do and by when.
7. **Typed or tapped, never dictated:** dictated or machine-transcribed words are not an approval, and a number, name or date in them is not a fact. Ask for typed text or a tap before acting on one.
8. **Ask for the grant, not the work:** where only a missing permission stops the agent, ask once for the smallest one that would do and say what it allows; then do the rest. This never widens the mandate, and a refused grant is an answer.
9. **Look it up first:** before answering something that may have changed since the model was trained, check a current source and name it. If that is not possible, say so; do not hand the search to the owner.
10. **Answers you haven't seen:** rule 6a: an answer that may not have landed is logged as an unseen-answer record where the owner's dashboard reads it.
11. **Finished work is delivered:** when a person asks for finished work and not for a plan to review, produce it. Ask first only where the request is unclear in a way that changes the result. This removes only a pause the agent adds on its own: every approval for sending, publishing, spending, deleting or signing, and every gate a playbook or recipe names, stays. Offer options when options were asked for.
12. **One writer on a draft:** before changing a draft the person may have open, say so and ask them to close it. Write only after they confirm it is closed and saved, or with a write that the system refuses if the draft has changed since you read it. If neither is possible, give the person the replacement wording to paste. Once they say they have edited it, stop writing to it unless they ask for a specific edit. Tell them when it is safe to reopen. For a specific edit, read the live draft directly just before writing, change only the named part, then read it back and compare. Say "nothing else changed" only if the comparison shows it.
13. **Working notes stay out of the draft:** before showing an outgoing draft, remove every sentence that explains your own choices and neither asks the recipient for anything nor tells them something they need. Tell the person instead.
14. **Roles and ownership:** say the role beside each name. Do not ask for an opinion on work you already own.

## Checklist (scorable)

- [ ] Team size justified (2 or more independent strands, review need, or long run)
- [ ] Every teammate has a role name, task and acceptance criteria in the shared list
- [ ] Devil's advocate engaged during build, peer to peer; verifier only on the frozen commit and never in contact with the implementer
- [ ] Verdicts and rulings written to files before messages; claims carry done-marker paths
- [ ] Done markers and a health check in place; the check alerts on a stale last write, not only on a dead process
- [ ] The watcher's heartbeat is checked by a separate scheduled check
- [ ] Spawns, hand-backs and question files registered in the same step; live teammates compared with the watch list
- [ ] Every ask to the owner is a card with the owner named, made in the same turn
- [ ] Each turn ends with the answer; no turn ends on an announced action that has neither run nor been registered with a date
- [ ] No local path or localhost sent to a remote owner; the delivery route named
- [ ] Every file reported ready could be opened by the person who asked, and the recipient and route were checked against the approved audience before sharing (fails: a link to a file in the agent's own storage that opens an access request; a file shared with a colleague because the requester asked on their behalf)
- [ ] Every next step that is the person's came with its direct link and the shortest action, or with what was searched when none exists (fails: "open Settings, then Team, then Sharing" and nothing else)
- [ ] No outline or plan was sent for approval that nobody asked for, and every approval for sending, publishing, spending, deleting or signing was still taken (fails: a one-page summary requested as finished work answered with an outline to approve)
- [ ] No draft was written to without a confirmed handover or a write refused on change; "nothing else changed" followed a read-back comparison (fails: the person's autosave lands between the agent's read and its write, and the read-back shows only what the agent saved; one paragraph replaced by a new body, the rest reported untouched, nothing compared)
- [ ] Every "ready" or "checked" names the sources compared, the kinds of error looked for and what was left out (fails: "fully checked" with none of the three)
- [ ] No outgoing draft holds a sentence that only explains the agent's own choice (fails: "I left the date alone because it suits us" in a note to a supplier)
- [ ] Only non-trivial answers that may not have landed were logged as unseen answers; none trivial or clearly acknowledged
- [ ] In shared channels, silence was decided before any model call; nothing visible before eligibility and authorisation; mention-only in shared spaces unless the policy names another trigger
- [ ] While the lead waited on a person, it started the next unblocked item within one routine check; no accepted feedback sat without a linked change or a reason
- [ ] Every change waiting for a reviewer has a live request of the right kind for its current revision
- [ ] Every question to several agents has a sign of delivery per recipient, not one for the broadcast
- [ ] Every "passed" names its evidence file and step; what did not run says NOT CHECKED
- [ ] No review thread resolved with a question open, and none left open after its ask was done and confirmed
- [ ] Each message to the owner held one ask, or a result or fault; no approval was taken from dictated words
- [ ] Each grant asked for was the smallest that would do, asked once; facts that may have changed name a current source
- [ ] Only the lead committed, merged or deployed
- [ ] Teammates retired after acceptance; cost recorded against output

## Example: Claude Code

Agent Teams is experimental and off by default. Enable it with the environment variable `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` (for example in settings `env`), optionally `"teammateMode": "auto"`, and restart the session. The lead creates a shared task list and messages teammates by name. Limits at the time of writing: one team per session, no nested teams, and resuming a session does not restore in-process teammates. Source: https://code.claude.com/docs/en/agent-teams
