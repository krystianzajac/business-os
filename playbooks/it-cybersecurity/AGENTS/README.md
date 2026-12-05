# IT and cybersecurity agent role files

One file per logical role in MASTER_PLAYBOOK "Roles". Frontmatter follows the Coding playbook's agent files; `tools` lists the minimum runtime tools and is not a permission grant. Real permissions (identity provider, issuer, code host, cloud, backup store) are enforced outside the agent by each runtime's own scoped identity and native controls (CONTROL_AND_INTERFACES). Every role file assumes its runtime has an issuance record (`../templates/AGENT_CREDENTIAL_ISSUANCE_RECORD.md`) and a proven isolation profile; without one, the role does read-only work at most.

| File | Role | Install when |
|---|---|---|
| [lead.md](lead.md) | IT Lead | Always (main session) |
| [specialist.md](specialist.md) | Pooled specialist (inventory, access review, patch and vulnerability analysis, log triage, backup checks, supplier review) | Always; split by area only when volume justifies it |
| [containment-executor.md](containment-executor.md) | Containment executor | Only when IT07 is enabled; SHADOW until the allowlist is qualified |
| [devils-advocate.md](devils-advocate.md) | Devil's Advocate | Always (may be the shared independent reviewer) |
| [verifier.md](verifier.md) | Verifier | Always (may be the shared independent reviewer, never on the same item it challenged) |
| [human-roles.md](human-roles.md) | Security owner, credential owner, incident commander and deputy, data steward | Human cards, never installed as agents |

**Small business (MASTER_PLAYBOOK).** One IT Lead, one pooled specialist and one shared independent reviewer (DA plus verifier), each on its own runtime identity. The containment executor is a separate identity even when idle, because it holds different operations. Humans: a security owner, a separate credential owner (a person or contracted provider) and an incident deputy.

**Scale up** by splitting the specialist into inventory, access, vulnerability and observability lanes, then adding M3 (security operations) and per-entity pods. One identity directory and one incident record remain.
