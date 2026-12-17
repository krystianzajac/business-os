# Recipe: onboard an agent identity (v0.1.0-rc.1)

| Field | Value |
|---|---|
| ID, revision, status | `onboard-agent-identity`, v0.1.0-rc.1, candidate (draft, not approved) |
| Classification | missing |
| Classified by | missing |
| Checked by | missing |
| Record | missing |
| Status | draft-only |
| Owner, approver | IT or platform owner; identity creation and access grants are reserved to a human owner |
| Capabilities | `identity.create`, `host.user.create`, `directory.write` |
| Policy pins | Common architecture v0.2, Integrated management and recipes; People and culture playbook lifecycle |

**First step: if Status says draft-only, prepare and show, and stop before any effect.**

## Outcome

An agent works under its own attributable, least-privilege identity on its own host user, with no fallback to anyone else's credentials, and is listed in the directory ready for qualification.

## When to use, and not

Use when a new agent joins or one borrows a human's credentials. This recipe holds the order of work. Do not use it as host isolation by itself.

## Sequence

The steps below apply to any vendor and platform. If you use the IT playbook, record step 5 in its template `AGENT_CREDENTIAL_ISSUANCE_RECORD.md`: section 5 lists tests CI-01 to CI-10 with their expected results.

1. Separate OS user, standard (non-admin), for the agent. Owner step.
2. Own platform identity, one per agent. For GitHub the owner does this once:
   - Create a GitHub App for the agent, with a name that shows it is an agent.
   - Give it least privilege: for example read and write on contents, issues and pull requests, and read on metadata. Leave administration, workflows and secrets off.
   - Install it on the one repository the agent works in, not on the whole account.
   - For elevated mode only: create a second App, the "decision reader" (Metadata read and Issues read, nothing else), and install it only on the owner's private decision repository; never install the working App there.
   - Generate its private key and keep it outside the repository, on the agent's host user, readable only by that user. Never put it in chat, email or version control.
3. Least privilege: only the permissions and repositories the role needs. Administration, workflows and secrets stay off.
4. No credential fallback: make the agent's `git` and `gh` use only the App.
   - Give the agent its own git configuration file and set `GIT_CONFIG_GLOBAL` to it, with `GIT_CONFIG_NOSYSTEM=1` and `GIT_TERMINAL_PROMPT=0`.
   - Set a credential helper that mints a short-lived App token from the key, and set the commit name and email to the App's own. Put the helper in the repository's own config (`git config --local`), never in the global `~/.gitconfig`: a global helper applies to every repository the computer account uses, including ones the App does not cover, and can break them.
   - Give `gh` its own config folder (`GH_CONFIG_DIR`) and the App token, so it never reads the owner's login.
   - Attributed read-back: use a designated test issue. Through the project's normal authentication route, create a harmless comment on it, read the comment back by the ID the create call returned, and require its `user.login` to equal the configured App bot login (the name ends in `[bot]`). Then delete the comment. If the login differs or cannot be read, the identity is not established: hold all authenticated work.
   - `git config user.email` is only commit metadata, not identity; do not use it as proof.
5. Negative tests with non-secret canaries: out-of-scope access is refused, a revoked credential fails, an unconfigured session is not logged in, and a post is attributed to the agent. Never exercise real unrelated credentials.
6. Directory entry with status UNKNOWN: record the agent, its role and its identity in the project's agent list, or skip this step if you keep none.
7. Qualification: run `qualify-agent-for-role`.

## Acceptance evidence

Step 5 results recorded; the directory entry exists; a read-back shows an agent-authored post; the key was never in chat, email or version control.

## Failure handling and rollback

Any negative test that does not fail as expected stops the sequence. Revoke the credential, fix the isolation, repeat from step 4. The owner can remove the identity and the host user.

## Evidence level

SPECIFIED. Not otherwise tested.

## Limits

Does not provide branch protection, a scheduler or review. Host isolation holds only if separate OS users or machines are used. No production or compliance claim.

## History

v0.1 (2026-11-29): first draft. Linked detail replaced by self-contained steps.
