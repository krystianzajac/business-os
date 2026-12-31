# Elevated mode - opt-in unattended release with explicit risk acceptance

**Purpose.** A functioning small team should not spend every day asking its owner to click Merge, Deploy or create an already-delegated DNS record. The standard mode already supports automatic delivery when an independently protected release identity has been proved. Elevated mode is a *second, owner-opted-in* path where some release authority remains in the lead's operational identity. It preserves engineering gates but has weaker credential and workflow isolation.

## Two release assurance profiles

| Profile | Release authority | Default | Evidence status |
|---|---|---|---|
| `protected_ci` | Protected release service identity, required checks and governance outside candidate control | **Default**, also available to autonomous teams | `RELEASE_ENFORCED` only after an external negative-test drill proves it |
| `lead_held_keys_accepted` | Owner has explicitly authorised a lead-held deployment identity for narrowly bounded services | **Opt in** only, not inferred from a local file or chat assertion | `RELEASE_NOT_ENFORCED` plus independently recorded `ELEVATED_ACCEPTED`, never mislabelled protected |

Both profiles can **merge and ship unattended**. Standard mode is not manual-release mode. Where the protected release service is installed, it should run without human clicks. Elevated mode is the temporary, higher-risk bridge, not the preferred final architecture.

## Eligibility and non-negotiable prerequisites

- An authenticated project owner or authorised company officer records the decision **outside agent-writable materials**, with project identity, effective date, expiry/review date, acceptable data classes and revocation. **The first acceptable form is a one-click GitHub record** (below). Other examples of acceptable evidence include an email sent from the owner's own authenticated mailbox to a project mailbox the lead cannot send as or alter; a commit or PR approval from the owner's own Git identity on a protected branch/path with lead bypass rights removed; or a decision page in a workspace the lead's integration cannot edit. Confirm effective access, not merely the name of the account or workspace. A project file named `ELEVATED_MODE.md` is a pointer to that decision, not proof of it.
- Quote the approval in the owner's own words. "Review in 30 days" is not "expires in 30 days": when the decision is recorded the owner says whether its date is a review or an expiry; an unlabelled date is an expiry. A passed expiry ends the approval, and a new decision is needed. A passed review date pauses elevated actions (standard mode applies) until the owner records the review with its new date, which resumes the same approval. Missing evidence denies. The lead adds each approval date to the routine health check and to the release plan: a date within three days raises a flag, and the release plan shows each beside the planned release date.
- Suitable only for the owner-approved low-sensitivity, low-blast-radius project scope. **No default eligibility** for regulated health data, payment-card handling beyond a hosted checkout, children's data, critical infrastructure, important production customer data or contracts requiring separation of duties. **An authenticated owner can exceptionally opt in a specifically named class of ordinary production customer data** (not the other excluded classes), only with an externally recorded scope and explicit risk acceptance; this is not blanket production eligibility. The minimum is: an exact class and allowed customers/environments; named protected customers/accounts expressly excluded and enforced outside agent control; least-privilege **read-only production data access** for the lead (release credentials must not grant general data writes); backups outside lead-writable infrastructure with a recent evidenced restore drill; a trusted owner-held decision, expiry/revocation and independent checks of these restrictions. Any data mutation or schema/cutover outside the mandate still needs separate approval. If any condition cannot be proven, or a contract requires separation of duties, use protected CI or refuse elevated release for that scope. In uncertain cases, do not use elevated release for that environment.
- The same DA, separate T1 verifier, bounded T2 combined review, acceptance proof, negative tests, relevant security scanners, required CI and provenance checks remain mandatory. Do not add a human approval for routine tasks.
- Merge only through a PR with required checks actually passing for the exact candidate/merge revision; never push directly to the protected branch, bypass checks as admin, ignore a failing check, or waive a DA critical issue.
- Deploy only an approved target/default-branch revision; read back the actual deployed revision and run smoke/health checks. Maintain rollback and an audit log.
- At least an externally administered branch/ruleset restriction and a base-controlled risk check are required before using the lead's merge rights. A candidate-owned `pull_request` workflow cannot be the sole high-risk gate. See `CONTROL/RELEASE_ENFORCEMENT.md`.
- An owner-controlled spend envelope and service boundaries remain in force. No new billable plan or expanded rights without authorisation.

## Second switch: no permission prompts

Your approvals and the tool's own permission prompts are two different things. The release profiles above are about approvals: who may merge and deploy. This switch is about the tool asking "may I run this?" before a command. The owner turns each one on separately, neither brings the other, and this one works with either release profile.

| Step | What happens before an action (Claude Code) | Who switches it on |
|---|---|---|
| Auto mode, the starting point | A second model checks actions in place of most prompts | Nobody has to: use it where the tool offers it |
| No permission prompts (`--dangerously-skip-permissions`) | Most actions run at once: no prompt and no second model. A few still ask, and deny rules and hooks still block | The owner, in the record below |

It is for agents that work for hours or through the night with nobody there to answer. For most work auto mode is enough. The tool's documentation has the details, and it changes: [permission modes](https://code.claude.com/docs/en/permission-modes). For another agent, use its equivalent.

**What must be in place first:**

- **A place of its own.** A container, a virtual machine or a separate machine, with outgoing connections only to the services the work needs. The tool's documentation asks for an isolated place without internet access; every open connection is a way out for what the agent can read. If the owner accepts less, the minimum is a separate user account without administrator rights that holds no personal files and no logins of a person. That is weaker, because the agent shares the machine: the record names it. Never as root.
- **Only the keys it needs.** Each with the smallest rights that do the job, and none of the owner's own. The canary test in [MASTER_PLAYBOOK.md](../MASTER_PLAYBOOK.md) shows what the agent cannot reach. What its account can reach, count as reachable by a mistake or by a text that misleads it.
- **Checks that can still block.** At least a hook that stops a key from leaving, set so that a crash or a timeout blocks too, and deny rules for what must never run. Keep them where the agent's account cannot write (in Claude Code: managed settings), because in this mode the agent can change the settings in its own project. Prove each with a harmless fake in a new session that was started in this mode. They catch mistakes; the place and the keys are the boundary.
- **The owner's record,** in the same issue as elevated mode, on a line of its own that names the place ([FORMS/ELEVATED_MODE.md](../FORMS/ELEVATED_MODE.md)). An earlier record without this line does not include it. An owner who wants only this switch uses the short record in the form; it gives no release rights. The same limits on data apply, and so does the check under "The one-click GitHub record".

**What does not change:** the "Always ask first" list above, tests, separate review, and the rule that a refusal by a check is a stop. Without prompts the agent asks less often, not about less important things.

**How to switch it off.** The owner revokes the record. The mode stays for as long as a session runs, so also end the running sessions and start them again in a mode named at the start (in Claude Code `--permission-mode auto`). Leaving the flag out is not enough: a saved user setting can bring the mode back, so take it out there too (`permissions.defaultMode`). Then look at the mode that the new session shows. Whoever starts a session, a person or a script, checks the record first. When it is missing, revoked or cannot be read, the session starts in auto mode, or with the normal prompts where the tool has no auto mode, and the start names that mode. The playbook brings no start script of its own.

## Operational authority in this mode

Read `CAPABILITIES.md` on each session start and before every owner request. Within recorded limits, the lead may choose reversible technical implementations, queue and merge PRs that passed the gates, deploy authorised revisions, make narrowly delegated non-destructive DNS edits with before/after read-back, inspect production read-only and repair verified defects. It reports significant choices after the fact on the existing board. New product ideas go to the backlog unless explicitly urgent.

**Always ask first unless standing authority expressly already covers it:** any new paid meter, plans or capacity above budget; irreversible data/deletion/cutovers; new credential privileges; contact with real people or external contractual commitments; changing protected customer accounts; signing agreements; sending customer information or protected data to external AI tools; disabling gates or altering the risk-acceptance terms. A reversible DNS change inside pre-authorised zone/record scope is **not** a new question.

Treat the owner's product/design/marketing direction as the intent, not as a topic for recurring debate. The DA still challenges technical feasibility, security, user harm, acceptance coverage and contradictory evidence. It may provide one concise decision-relevant concern. It must not silently weaken the implementation to satisfy a preference.

## The one-click GitHub record

A chat message alone does not switch elevated mode on: text in a chat can be injected or misread, and a later session cannot prove who wrote it.

1. The agent gives the owner ONE link that opens a pre-filled issue in the owner's decision repository (template in [FORMS/ELEVATED_MODE.md](../FORMS/ELEVATED_MODE.md)). The owner submits it from their OWN GitHub account. Record the issue URL in the setup record as `elevated_decision_ref`.
2. The decision issue lives in an owner-controlled repository (for example `OWNER/decisions`, private) that the agent can only read. App permissions apply to every repository of an installation, so one App cannot be write on the project and read-only here. The owner therefore creates a second GitHub App, the "decision reader", with Metadata read and Issues read only, and installs it on the decision repository alone; its token is used only for this check, and one reader App can serve several agents of the same owner. The agent's working App must NOT be installed on the decision repository. This is required, because an App that can write issues could edit or delete a `REVOKE` comment. The repository must never be public, because the risk terms would be public. The decision counts only if ALL of these hold, read through the API:
   - (a) the issue author (`gh api repos/OWNER/REPO/issues/N --jq .user.login`) is the owner account recorded in setup, and the agent acts under a DIFFERENT identity (its App);
   - (b) the body was never edited by anyone but the owner: in GraphQL, every `issue.userContentEdits` node has the owner as `editor`;
   - (c) the issue is open, and every closed or reopened event in the timeline has the owner as its `actor`; a closure by anyone counts as revoked, and a reopen by anyone but the owner voids the decision;
   - (d) there is no `REVOKE` comment by the owner;
   - (e) the terms in the body match what the agent is about to do: the project, the approved actions and environments, the data class and scope, and today is within the effective date and the date the owner labelled: past an expiry, or past an unlabelled date, the approval has ended and DENY applies; past a review date DENY applies until the owner's comment `REVIEWED <new date>` is on the issue and today is within that new date, which resumes the same approval; a date or label that cannot be read means DENY;
   - (f) the installation records show all of these, read through the API (`GET /app/installations/{id}` and the installation's repository list, not the token's own scope, because a token can be narrower than its installation); any failure means DENY:
     - the reader installation's permissions are EXACTLY `{metadata: read, issues: read}`; anything more (for example contents read) is a denial;
     - the reader installation has `repository_selection` "selected", and its repository list, read across ALL pages, is exactly the one intended decision repository;
     - that repository is private, read now;
     - the working App's installation does not include it: `repository_selection` "all" is a denial, otherwise read its repository list across ALL pages and confirm the decision repository is absent;
   - (g) all of this could be read. An API error, rate limit or missing field means DENY.
3. Run this check at session start and before EVERY elevated action (any merge, deploy or other use of the elevated authority). Deny, and use the standard mode, in these cases: amended terms (edited by another account), revoked (closed, or a `REVOKE` comment), expired, project or scope mismatch, evidence unavailable, and owner and agent on the same identity.

This does not replace the eligibility rules or technical prerequisites on this page (data class, branch ruleset, required CI, base-controlled risk check, rollback).

## The risk record the owner must actually accept

1. A lead-held service identity may reach production, and a compromise or prompt injection may misuse it.
2. Separate agent chats are independent in reasoning, **not** in operating-system identity. A hook cannot stop a Bash subprocess, MCP server or privileged process from using the same credentials.
3. A human might not inspect each release. Automation may create regressions between deploys, so monitored smoke/rollback is essential.
4. Vendor billing and quota data can lag. A scheduled read is not a spending cap.
5. A base-only tier checker is better than a candidate-editable workflow, but **not** equivalent to separate protected service credentials and a governance repository.
6. Only with the second switch: without permission prompts most actions run unreviewed. A wrong command, or a text that misleads the agent, can act on everything its account reaches.

Never treat acceptance of these risks as a blanket security waiver. Ineligible data, protected checks, T1 findings and out-of-mandate work remain blocked.

## Activation and operation

1. Populate `FORMS/ELEVATED_MODE.md` as a request, with the owner-controlled approval reference (not a fabricated signature). No approval means `protected_ci` and *no elevated release*.
2. Verify the defined capabilities, least-privilege credential access, exact permitted environments, CI and security gates, DNS boundaries, rollback and spend. Run denial tests: unapproved deployment, failed CI, wrong SHA, unauthorised DNS change, forged decision and separate reviewer attempting to read a signing key.
3. Record the remaining assurance gaps as `RELEASE_NOT_ENFORCED (ELEVATED_ACCEPTED: <trusted decision reference>)`; report successful releases with exact SHA, deployed build ID, smoke result and cost impact.
4. Create a migration task **on day one** to move deployment keys into a protected release identity; review the mode monthly. Continue work while migration is underway, within accepted scope.
5. An owner revocation immediately stops future elevated releases. An agent-editable file cannot override it. Rotate compromised credentials as required. Ordinary read-only and already approved tasks may continue.

**Never automatically enter elevated mode because a project lacks CI, a budget or service access.** No setup record, owner request or local test can self-authorise it. The goal is delivery without repetitive human clicks, not release without evidence.

## Elevated mode: mechanisms that exist

This makes the prerequisites clearer; it removes none of them.

- **Protected accounts.** "Excluded outside agent control" must name a mechanism that the provider's own documentation shows, with its link. Payment providers commonly limit a key by type of resource, not by customer, so a key that "cannot write to those customers" may not exist. **Where it does not exist, the condition is not proven, and elevated mode is refused for that scope,** as today. A read-only key for the lead, with the write key held only in the hosting environment, reduces the risk and is worth doing. It does not meet the condition for a lead that can deploy code or read that environment. Record it as a remaining gap.
- **Backups.** The lock period is not shorter than the time before the backup expires, or there is a window in which it can be deleted. No storage credential within an agent's reach can delete backups or change the lock. "Recent" restore drill means within its period in the drill log.
- **Only the owner can do these; ask for them together:** create restricted keys, set lock periods, issue storage credentials limited to one bucket.
