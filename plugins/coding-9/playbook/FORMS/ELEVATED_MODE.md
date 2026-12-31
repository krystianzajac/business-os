# Elevated autonomy request - project-local pointer only

**NOT authorisation:** this file is not a signature. Activation requires an authenticated decision outside the agent's writable area.

- Project / owning legal entity: [ ]
- Decision identifier and read-only protected source (e.g. owner-sent email, protected own-account Git approval, non-agent-editable workspace): [ ]
- Authorised issuer and effective date: [ ]
- Date: [ ]. It is an expiry or a review date (the owner says which, in the owner's own words; unlabelled means expiry). After an expiry a new decision is needed; after a review date elevated actions pause until the owner records `REVIEWED <new date>`, which resumes this approval: [ ]
- Accepted release profile: `lead_held_keys_accepted` [ ]
- Approved environments and services (including DNS zone/record classes): [ ]
- Data classification and expressly excluded accounts/customers: [ ]
- If named production customer data is explicitly opted in: precise class, allowed customer/environment scope, protected-customer exclusions and external enforcement proof: [ ]
- Named data opt-in only: read-only production data permissions and independent verification reference: [ ]
- Named data opt-in only: off-site/lead-inaccessible backup reference and successful restore proof reference: [ ]
- Deployment credential identity (not secret) and limitations: [ ]
- Required PR checks, protected branch configuration, base-controlled risk check: [ ]
- SHA read-back, rollback/smoke and incident escalation evidence: [ ]
- Spend envelope, metered services and hard cap evidence: [ ]
- Always-ask exceptions (minimum from OPERATIONS/ELEVATED_MODE.md): [ ]
- Second switch, no permission prompts (yes or no; no is the default). If yes: the place the agent runs in, the keys it holds there, and the checks proved in that mode: [ ]
- Exit/migration task for protected CI identity: [ ]
- Revocation contact and mechanism: [ ]
- Explicit risk acceptance including credential/prompt-injection, no routine human release review, incomplete independent enforcement and billing lag: [ ]

For an eligible project, also set `release_mode: lead_held_keys_accepted`, `elevated_decision_ref` and `elevated_data_class: low_sensitivity` in the **self-attested** project setup record. For an explicitly approved ordinary customer-data exception, instead use `elevated_data_class: named_production_customer_data` with the exact named class, scoped customer/exclusion and independent access/backup/restore evidence fields described in `OPERATIONS/ELEVATED_MODE.md`. The local linter will catch missing fields but cannot authenticate the decision. The protected owner decision remains authoritative.

**One-click owner record.** Give the owner one link, with the text URL-encoded, to a pre-filled issue in the owner's decision repository, that only the owner's read-only "decision reader" App can read for the agent, never public: `https://github.com/owner/repo/issues/new?title=Elevated%20mode%3A%20owner%20decision&body=...`. Body, before encoding:

```
Project: [project]
Decision: I accept elevated mode (lead_held_keys_accepted) for this project.
No permission prompts: [no; or yes: the agent may run without the tool's permission prompts, only in this place: container, virtual machine, separate machine or separate user account, with its name].
Eligible data class: [low_sensitivity or named class, with its scope]
Approved actions: [merge, deploy, DNS edit, others named; anything not listed is not approved]
Approved environments: [for example staging, production, named services]
Effective from: [date]. Date: [date], an expiry or a review date as the owner stated (unlabelled means expiry; a passed expiry ends this approval; a passed review date pauses it until the owner records `REVIEWED <new date>`).
Risks I accept: (1) a lead-held identity may reach production and could be misused after a compromise or prompt injection; (2) separate chats are not separate operating-system identities; (3) releases may not be inspected by a person; (4) billing data can lag and is not a spending cap; (5) the base-only risk check is weaker than separate protected credentials; (6) only if I said yes to no permission prompts: most actions run unreviewed, and a mistake or a misleading text can act on everything the agent's account reaches.
Revoke by closing this issue or commenting REVOKE.
```

An owner who wants only the releases keeps "no" in the second line. An owner who wants only the second switch uses this short record instead; it gives no right to merge, deploy or change DNS:

```
Project: [project]
Decision: I do not accept elevated mode for releases. The agent may run without the tool's permission prompts in the place named below.
Eligible data class: [low_sensitivity or named class, with its scope: which data may be in that place]
Approved actions: work on this project without permission prompts; nothing else is approved by this record.
Approved environments: [only this place: container, virtual machine, separate machine or separate user account, with its name]
Keys it holds there: [names, never the keys themselves].
Effective from: [date]. Date: [date], an expiry or a review date as the owner stated (unlabelled means expiry; a passed expiry ends this approval; a passed review date pauses it until the owner records `REVIEWED <new date>`).
Risk I accept: most actions run unreviewed, and a mistake or a misleading text can act on everything the agent's account reaches.
Revoke by closing this issue or commenting REVOKE.
```

It counts only under the conditions in OPERATIONS/ELEVATED_MODE.md. Set `elevated_decision_ref` to the issue URL.

No approval means no elevated mode. When any required evidence is missing, record `ELEVATED_NOT_ACTIVE`, continue permitted non-release work and create one precise owner decision card. The lead may not edit this request and thereby create its own authorisation.
