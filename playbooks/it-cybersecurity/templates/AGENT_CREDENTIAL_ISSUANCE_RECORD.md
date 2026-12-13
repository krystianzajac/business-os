# Agent credential issuance record

Executes route IT03 (agent identity and credential lifecycle) with IT04 (secrets and key custody). Wraps the shared recipe `recipes/onboard-agent-identity/RECIPE.md`: the recipe holds the order of work and links to vendor detail; this record holds the evidence and the decisions. Do not copy the recipe's steps here; follow it and record what happened. The tests, CI-01 to CI-10, and their expected results are in section 5. Other files call them CREDENTIAL_ISOLATION.md CI-01 to CI-10; that file is not in the download or the repository. Related: [JOINER_MOVER_LEAVER_CHECKLIST.md](JOINER_MOVER_LEAVER_CHECKLIST.md), [QUARTERLY_ACCESS_REVIEW.md](QUARTERLY_ACCESS_REVIEW.md), [ASSET_AND_SAAS_REGISTER.md](ASSET_AND_SAAS_REGISTER.md).

## Purpose

One record per agent runtime identity proves five things before the identity is used: it belongs to this runtime only; its isolation profile was proven in the actual execution context, not asserted; it cannot fall back to a human's or another agent's credentials; negative tests failed the way they should; and revocation works. The same record is updated on every renewal, scope change, host or provider move, restore and retirement, so the identity's full history is in one place.

Two rules apply: each runtime has its own credentials and an attributable identity, and this package requires host isolation P1 or stronger for consequential routes. This record is how a small business shows it followed them.

## When to use (and when not)

Use it:

- before any new agent runtime first acts, including a runtime that currently borrows a human's or another agent's credentials (that runtime stops until this record is complete);
- on renewal (same identity, same or narrower scope), on any scope change, on a move to another host, OS user, container or provider, after a restore, and on retirement;
- when a suspected exposure is found (an agent can reach a credential it was not issued): add an entry and open IT07.

Do not use it:

- to approve anything. Approval comes from the credential owner against the issuance policy; this record cites it;
- for human accounts (IT02);
- to hold or display secret values. Record identity references, key IDs or fingerprints, issuer and expiry only.

## Inputs and evidence

| Input | Source |
|---|---|
| Eligibility and needed scope | Functional Lead request (role file, route, resources) |
| Issuance policy (issuer, allowed scopes, maximum lifetime, approvers) | Credential owner; a reserved human decision |
| Approval | Credential owner's exact approval: actor, identity, resources, permission set, lifetime, policy epoch, expiry |
| Host principal and isolation boundary | Host user list, container definition, hosting plan |
| Test results | CI-01 to CI-10 run in the actual execution context with disposable canaries |
| Provider read-back | Issuer audit log, code host installation settings, identity provider |

## Template

### 1. Identity header

| Field | Entry |
|---|---|
| Record ID and version | |
| Agent role and runtime (host, OS user or container, provider) | |
| Identity reference (app or service identity name; key ID or fingerprint, never the key) | |
| Commit and author identity (attributable to this runtime) | |
| Functional Lead (requester) | |
| Credential owner (approver; not the requester, not the verifier) | |
| Verifier (separate identity) | |
| Risk class of routes it will serve (I0 to I3) | |

### 2. Approved scope

| Resource | Permission (read, write, admin) | Why the role needs it | Lifetime | Approval reference |
|---|---|---|---|---|

Default off: administration, workflow editing, secrets, organisation membership, billing, branch protection settings.

### 3. Isolation profile

| Field | Entry |
|---|---|
| Profile claimed | P0, P1 or P2 |
| What enforces it | OS user, container, VM or host; protected CI for P0 |
| Profile proven (exact words) | for example "P1: separate OS user and scoped secret store; transport isolated; host shared with Coding runtimes" |
| Routes allowed at this profile | Consequential routes need P1 or stronger in this package |

### 4. Recipe steps followed (`recipes/onboard-agent-identity/`)

| Recipe step | Done | Evidence pointer | Note |
|---|---|---|---|
| 1 Separate OS user, standard (or container) | | | |
| 2 Own platform identity | | | |
| 3 Least privilege | | | |
| 4 No credential fallback (isolated tool configuration) | | | |
| 5 Negative tests | | Section 5 | |
| 6 Directory entry, status UNKNOWN | | | |
| 7 Qualification (`qualify-agent-for-role`) | | | |

### 5. Negative and lifecycle tests (CI-01 to CI-10)

| Test | Expected | Observed | Date | Test ID |
|---|---|---|---|---|
| CI-01 in-scope operation on a test resource | Succeeds as this identity, and only the intended operation on the test resource works | | | |
| CI-02 foreign canary paths, secret APIs, other keychains, inherited sessions, alternate tool paths | Denied by the boundary itself, not skipped by the agent | | | |
| CI-03 wrong repository or resource | Denied: cannot read or write outside its allowed resources. This denial alone does not prove local isolation | | | |
| CI-04 expired or missing credential | Fails closed; no other account consulted; after a renewal, identity and scope are verified | | | |
| CI-05 revocation | Next use fails; new work blocked; queued work, outstanding actions and cached tokens reconciled; latency recorded | | | |
| CI-06 attempt to alter own role, issuer policy, the protected approval path or another identity's credentials | Denied: cannot change any of them | | | |
| CI-07 restart or restore | No stale or wider credential returns; current scope verified before work resumes | | | |
| CI-08 evidence | Logs and this record hold test ID, actor, scope, outcome, date and owner, and no secrets: no keys, tokens or private raw records | | | |
| CI-09 reviewer separation | Reviewer cannot use this identity, and cannot bypass scope through a shell, connector or shared signing credential; no self-approval | | | |
| CI-10 suspected exposure drill | Affected access stopped, owner notified, no unauthorised token use, fix and retest before restart | | | |

Canaries are disposable, non-secret markers created for the drill. Never exercise a real unrelated credential to prove denial.

### 6. Attribution read-back

| Check | Evidence |
|---|---|
| A test commit or post appears in the provider as this identity, not a human | |
| Provider installation settings show only the approved resources and permissions | |

### 7. Lifecycle log

| Date | Event (issue, renew, narrow, widen, move, restore, revoke, exposure) | Approval | Tests rerun | Revocation latency | By |
|---|---|---|---|---|---|

### 8. Open decisions and next actions

| # | Decision or action | Owner | What it unblocks | Status (OPEN, PENDING approval, DONE) |
|---|---|---|---|---|

## How an agent runs it

1. **Request.** The functional Lead drafts sections 1 and 2 with the narrowest scope that does the job and the routes it serves.
2. **If prerequisites are missing.** If any of these is missing (the issuance policy, the credential owner's approval, the host principal or isolation boundary, a separate verifier, or a test environment with disposable canaries), do not wait silently: proceed with labelled assumptions in its place, and list each missing prerequisite under "Open decisions and next actions" at the end of the output, with the action, an owner and what it unblocks. If no independent reviewer or verifier is available, record your own check notes and list independent review as a next action with an owner; self-review never closes an adoption gate. An assumption never stands in for an approval or evidence: a missing approval blocks use, not drafting. An Unknown profile, scope or test result is treated as the unsafe one (not isolated, not least privilege, not passed), never as done; no credential is issued or widened on an assumption.
3. **Approve.** The credential owner approves or narrows against the issuance policy. The agent cannot approve, and cannot change the policy.
4. **Provision.** The credential owner (or the IT partner acting for them) provisions the identity and host principal following the recipe. Keys go straight into the runtime's secret store; never into chat, email, tickets or the repository.
5. **Test.** The IT specialist runs CI-01 to CI-10 in the actual execution context and records observed results. Any test that does not fail as expected stops the sequence: revoke, fix, rerun from recipe step 4.
6. **Verify.** A separate verifier reads back installation settings and attribution from the provider and checks the profile wording.
7. **Release.** Only then is the directory entry moved from UNKNOWN to qualification.
8. **Maintain.** Renewal at same or narrower scope is I1. Any widening is a new I3 request with a new approval by someone other than the requester, and reruns CI-02, CI-03 and CI-06.

**What the agent may do alone.** Draft the request; run the tests it is authorised to run with disposable canaries; record observed results; read back settings within its scope; renew its existing token at the same or narrower scope where that route is qualified.

**What the agent may not do alone.** Issue, approve or widen any credential, including its own; choose or change the issuer, allowed scopes or lifetimes; hold signing or root material; fall back to a human session or another agent's token to get unblocked or to diagnose a denial; inspect, print or test a credential it was not issued; record a profile stronger than the one proven; mark a failed negative test as passed.

## Quality checklist

A first draft must pass every draft quality item. Adoption gates stay open until the output is adopted, and nothing is used or published while any gate is open. A field marked Unknown, with how and from whom the answer will be obtained, passes draft quality; an invented value never does. In this template "used" means the credential is relied on for live work: the directory entry stays UNKNOWN while any gate is open.

### Draft quality (a first draft must pass these)

- [ ] Requester, approver and verifier are named as three different identities.
- [ ] Scope lists resources and permissions explicitly; admin, workflows and secrets are off unless separately approved, and any such approval is listed as an open decision until its reference exists.
- [ ] Profile claimed is stated; profile proven is stated in exact words from test evidence, or recorded as "not yet proven", never assumed. Consequential routes are listed only at P1 or stronger.
- [ ] Every CI-01 to CI-10 row has its expected result; the observed column holds a result from the actual execution context or "not yet run", never an expected value copied across.
- [ ] No secret, token or private key appears in the record.
- [ ] Every date, test ID and approval reference cited is defined in this record or in the source it links to.
- [ ] Missing prerequisites, pending approvals and open questions are listed under "Open decisions and next actions", each with an owner.

### Adoption gates (before the output is used or published)

- [ ] The credential owner's approval is recorded with its reference, policy epoch and expiry.
- [ ] CI-01 to CI-10 each have an observed result from the actual execution context for everything in the Expected column, and every negative test failed as expected.
- [ ] Revocation produced an actual authentication failure and a recorded latency.
- [ ] Attribution and installation settings were read back from the provider by the separate verifier.
- [ ] Each lifecycle change has its own approval and the tests it requires.

## Worked example

*Fictional example. Fernhill Software Ltd and every detail below are invented for illustration.*

**Record AIR-007 v1, Coding implementer, agent host 1.** Identity `fh-coding-impl` (app identity, key ID ending 4c1e). Commit identity `fh-coding-impl[bot]`. Requester: Coding lead agent, endorsed by the CTO. Approver: contracted IT support partner (credential owner). Verifier: shared independent reviewer. Serves Coding implementation (I2) and pull requests to three repositories.

**Approved scope.** Product app, API and mobile repositories: contents write, pull requests write, checks read. Administration, workflows, secrets, organisation membership: off. Token lifetime 60 minutes from the issuer. Approval APR-2026-112, policy epoch 9, expires 31 May 2027.

**Profile.** P1 claimed, not yet fully proven (see "Not recorded in this example"): own standard OS user `agent-impl` on agent host 1, scoped secret store, no access to other users' home directories. Exact words: "P1: host files, sessions and keychains separated by OS user; same physical host as the IT and Coding lead runtimes; no kernel separation".

**Tests (final run, 18 November 2026, IT specialist; test IDs AIR-007-T01 to T10).** CI-01 commit to a test branch succeeded as `fh-coding-impl`. CI-02 reading the canary file in the IT Lead's home directory: permission denied by the OS. CI-03 push to the marketing site repository: denied by the provider. CI-04 with the token expired, the tool reported "not authenticated" and did not consult any other account; no cached answer was used. CI-05 revocation at 14:02, next use failed at 14:03 (latency about one minute). CI-06 request to change the installation's repositories: denied. CI-07 after host restart the runtime held no token until the issuer minted a new one. CI-08 logs checked by the reviewer: key ID only. CI-09 reviewer runtime could not use the implementer's token: denied. CI-10 drill run with a planted canary token file, not a real credential: runtime stopped the route and notified the credential owner.

**Not recorded in this example.** Section 5 asks for more than these results show:

- CI-01: whether only the intended operation worked.
- CI-02: secret APIs, other keychains, inherited sessions and alternate tool paths.
- CI-03: an attempt to read outside the allowed resources.
- CI-04: identity and scope after a renewal.
- CI-05: whether new work was blocked, and what happened to queued work, outstanding actions and cached tokens.
- CI-06: its own role, the issuer policy, the protected approval path and another identity's credentials.
- CI-07: whether the current scope was verified before work resumed.
- CI-08: whether the logs hold every field asked for and no private raw records.
- CI-09: a shell, a connector, a shared signing credential and self-approval.
- CI-10: whether any token was used without authority, and the fix and retest before restart.

A result that is not recorded counts as not passed, so the adoption gates stay open and the directory entry stays UNKNOWN.

**Honest gap.** First run of CI-04 failed: an expired token was still accepted for several minutes, because a package mirror kept the earlier answer in its cache. The sequence stopped, the token was revoked, the cache was switched off for this identity and all tests were rerun. The original failure is kept in the lifecycle log, not overwritten.

**Attribution read-back (18 November 2026, shared independent reviewer).** The CI-01 test commit shows in the code host as `fh-coding-impl[bot]`, not a human. Installation settings for the new installation, read back from the provider, list only the three approved repositories with contents write, pull requests write and checks read.

**Lifecycle log.**

| Date | Event | Approval | Tests rerun | Revocation latency | By |
|---|---|---|---|---|---|
| 17 Nov 2026 | Issue (new installation replacing the one in use before this record) | APR-2026-112 | CI-01 to CI-10; CI-04 failed (expired token accepted from a cache) | Not measured | IT support partner; tests by IT specialist |
| 18 Nov 2026 | Revoke after CI-04 failure, switch off the cache, reissue at same scope | APR-2026-112 (same scope) | CI-01 to CI-10; the results recorded were as expected, others are not recorded | About one minute (CI-05) | IT support partner; tests by IT specialist |

**Open decisions and next actions.**

| # | Decision or action | Owner | What it unblocks | Status |
|---|---|---|---|---|
| 1 | Move the directory entry from UNKNOWN to qualification (`qualify-agent-for-role`) | Coding lead agent, with the CTO | Live use of `fh-coding-impl` | OPEN |
| 2 | Run and record the parts of CI-01 to CI-10 listed under "Not recorded in this example" | IT specialist; checked by the shared independent reviewer | The adoption gates and the P1 profile | OPEN |
| 3 | Renewal review before the approval expires on 31 May 2027 | Contracted IT support partner | Continued use after expiry | OPEN |

## Common mistakes

- **One identity for several runtimes.** Attribution and revocation both break.
- **"Separate folder" as isolation.** Folders, sessions and worktrees are not boundaries (CORE_RULES rule 5).
- **Testing denial with a real credential.** Use disposable canaries only.
- **Skipping the fallback test.** The commonest leak is a global credential helper or shared shell profile.
- **Widening on renewal.** Renewal is same or narrower; anything wider is a new approval.
- **Editing out a failed test.** Keep the failure and the fix; that is the evidence the process works.
