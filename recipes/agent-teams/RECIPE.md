# Recipe: run a lead agent with a standing team

| Field | Value |
|---|---|
| ID, revision, status | `agent-teams`, v0.3, candidate (draft, not approved) |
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

1. **Shared task list:** every task has an owner, a status, dependencies and acceptance criteria. Teammates claim unblocked tasks; the lead assigns the rest. A claim writes the owner and the done-marker path in the same step, so the watcher knows where to look; a claim without a marker is the classic "finished, nobody noticed" failure.
2. **Persistent teammates:** keep a teammate through every round of its task so it remembers the work; retire it when the task is accepted.
2a. **Peer talk by default:** teammates settle design and build questions directly with each other (for example implementer and devil's advocate), copying the lead. Work does not wait for the lead: a positive verdict means go; only a negative verdict waits for the lead's ruling, and the lead can overrule at any time. The lead is not a switchboard.
2b. **Verifier walled off:** the independent verifier never talks to the implementer. It reads only the frozen commit and the acceptance criteria, because an implementer can talk a reviewer round.
2c. **Files are the record, messages only notify:** write every verdict or ruling to a known file before sending the message. When messages cross, the files decide; if the files disagree, the stricter one applies until the lead rules.
3. **Done signals:** each teammate writes its result to a known place and leaves a done marker; the lead's watcher checks for markers, so a teammate that finishes quietly is never missed.
4. **Health check:** flag teammates that are stalled, idle with unread messages, or in progress after work stopped. An agent may not wake when a background job it started finishes: watch the job's output file directly and nudge the agent, rather than waiting for its message.
5. **Single writer:** one lead commits, merges and deploys; teammates propose. This keeps attribution and branch protection meaningful.
6. **Lead availability:** the lead answers humans at any time and keeps the queue moving; conversation is never a reason for the team to idle.
6a. **Answers that may not have landed:** when an agent answers a person's non-trivial question and judges the answer may not have reached them (it came slowly, they moved on or went quiet without reacting, it was long or buried, or it was a busy stretch), it logs the question in the person's own words and a short answer as one unseen-answer record (Business Connect `schema/v0.1`, `unseen-answer.schema.json`) where the person's dashboard reads it. Never log a trivial answer or one the person clearly acknowledged. When the person reacts to it, the agent records the new state.
7. **Outcomes, not activity:** report accepted results, evidence and blockers.
8. **Resume risk:** if a session is resumed or compacted, check which teammates still exist before relying on them.

## Checklist (scorable)

- [ ] Team size justified (2 or more independent strands, review need, or long run)
- [ ] Every teammate has a role name, task and acceptance criteria in the shared list
- [ ] Devil's advocate engaged during build, peer to peer; verifier only on the frozen commit and never in contact with the implementer
- [ ] Verdicts and rulings written to files before messages; claims carry done-marker paths
- [ ] Done markers and a health check in place
- [ ] Only non-trivial answers that may not have landed were logged as unseen answers; none trivial or clearly acknowledged
- [ ] Only the lead committed, merged or deployed
- [ ] Teammates retired after acceptance; cost recorded against output

## Example: Claude Code

Agent Teams is experimental and off by default. Enable it with the environment variable `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` (for example in settings `env`), optionally `"teammateMode": "auto"`, and restart the session. The lead creates a shared task list and messages teammates by name. Limits at the time of writing: one team per session, no nested teams, and resuming a session does not restore in-process teammates. Source: https://code.claude.com/docs/en/agent-teams
