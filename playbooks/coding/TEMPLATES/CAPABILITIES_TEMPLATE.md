# Delegated capabilities (no secrets)

**Project:** [name] | **Source:** [protected mandate] | **Last checked:** [date]

| System | Purpose | Allowed action without asking owner | Credential identity (NOT secret) | Evidence/read-back | Limit/exception |
|---|---|---|---|---|---|
| GitHub | PRs, CI | [e.g. queue auto-merge after checks] | [role] | [checks/ruleset link] | [no bypass] |
| Hosting | deploy and monitor | [exact tasks] | [CI role] | [deployment ID] | [no prod keys for workers] |
| DNS | approved records | [exact domain/record scope] | [delegated service identity] | [DNS query] | [no unapproved domain acquisition] |
| Task tracker | ready/blocked/shipped | [what may be changed] | [service role] | [record link] | [owner decisions protected] |
| Billing / finance | budget read and warnings | [read-only usage] | [billing reader] | [vendor usage ID] | [no self-increase] |
| Apple / Google distribution | signed builds and internal release | [approved track only] | [scoped signing identity] | [build ID] | [no unapproved production track] |
| Secrets / password manager | no direct coding-agent access | [none by default] | [separate admin identity] | [denial-test reference] | [never print secrets] |
| Agent host (optional) | request supervised reboot after checkpoint and host-wide quiet check | [DISABLED by default; only exact approved host/action] | [non-admin agent; externally controlled supervisor] | [manual-boot drill, reboot receipt, recovery logs] | [protected approval, encrypted storage, cooldown, single writer, owner revocation] |
| Production data | read-only diagnosis | [no write without runbook] | [scoped operator] | [audit event] | [protected customers excluded] |

Lead loads a concise form of this register every session and checks it before requesting routine owner action. A delegated reversible DNS record update can proceed within named zone/type limits after before/after capture and rollback; a registrar transfer or irreversible cutover is not implied. The table is descriptive only, not a substitute for external permissions.

## Metered resource visibility

- Billing account and read-only usage source: [link, no credentials]
- Who controls hard caps and spend envelopes: [trusted owner/finance role]
- Approved recurring-spend policy: [protected reference]
- CI runner inventory / self-hosted isolation evidence: [link]
- If billing is inaccessible: mark SPEND_VISIBILITY_LOST. This does not imply zero cost.
