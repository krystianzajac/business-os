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

Use when a new agent joins or one borrows a human's credentials. This is a pointer recipe: it holds the order of work and links to the detail. Do not use it as host isolation by itself.

## Sequence

Vendor-specific detail is kept in the Business Connect repository and is not included here: [`agent-github-app-auth`](https://github.com/krystianzajac/business-os-connect/blob/main/recipes/agent-github-app-auth/RECIPE.md) and [`onboard-codex-agent`](https://github.com/krystianzajac/business-os-connect/blob/main/recipes/onboard-codex-agent/RECIPE.md). They name one vendor and one platform; the steps and rules on this page apply to any vendor. If you use the IT playbook, record step 5 in its template `AGENT_CREDENTIAL_ISSUANCE_RECORD.md`: section 5 lists tests CI-01 to CI-10 with their expected results.

1. Separate OS user, standard (non-admin). Owner step. See `onboard-codex-agent`, Isolation.
2. Own platform identity, one per agent (for GitHub, a separate App). Owner registers it. See `agent-github-app-auth`, Owner steps.
3. Least privilege: only the permissions and repositories the role needs. Administration, workflows and secrets stay off.
4. No credential fallback: isolate the tool configuration so no human or other project credential is consulted. See `agent-github-app-auth`, Isolated git config.
5. Negative tests with non-secret canaries: out-of-scope access is refused, a revoked credential fails, an unconfigured session is not logged in, and a post is attributed to the agent. Never exercise real unrelated credentials. See the validation checklist in `agent-github-app-auth`.
6. Directory entry with status UNKNOWN. See `onboard-codex-agent`, step 5 of Agent steps.
7. Qualification: run `qualify-agent-for-role`.

## Acceptance evidence

Step 5 results recorded; the directory entry exists; a read-back shows an agent-authored post; the key was never in chat, email or version control.

## Failure handling and rollback

Any negative test that does not fail as expected stops the sequence. Revoke the credential, fix the isolation, repeat from step 4. The owner can remove the identity and the host user.

## Evidence level

The two linked recipes carry their own evidence levels. This composition: SPECIFIED. Not otherwise tested.

## Limits

Does not provide branch protection, a scheduler or review. Host isolation holds only if separate OS users or machines are used. No production or compliance claim.

## History

v0.1 (2026-11-29): composed from the two linked recipes.
