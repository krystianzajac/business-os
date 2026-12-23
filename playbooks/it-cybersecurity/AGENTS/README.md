# Agent role files

Template: AGENTS/README v4

## About these files

One file per logical role in MASTER_PLAYBOOK "Roles". Frontmatter follows the Coding playbook's agent files; `tools` lists the minimum runtime tools and is not a permission grant. Real permissions (identity provider, issuer, code host, cloud, backup store) are enforced outside the agent by each runtime's own scoped identity and native controls (CONTROL_AND_INTERFACES). Every role file assumes its runtime has an issuance record (`../FORMS/AGENT_CREDENTIAL_ISSUANCE_RECORD.md`) and a proven isolation profile; without one, the role does read-only work at most.

## Agents

| File | Role | Install when |
|---|---|---|
| [lead.md](lead.md) | IT Lead | Always (main session) |
| [specialist.md](specialist.md) | Pooled specialist (inventory, access review, patch and vulnerability analysis, log triage, backup checks, supplier review) | Always; split by area only when volume justifies it |
| [containment-executor.md](containment-executor.md) | Containment executor | Only when IT07 is enabled; SHADOW until the allowlist is qualified |
| [devils-advocate.md](devils-advocate.md) | Devil's Advocate | Always (may be the shared independent reviewer) |
| [verifier.md](verifier.md) | Verifier | Always (may be the shared independent reviewer, never on the same item it challenged) |
| [human-roles.md](human-roles.md) | Security owner, credential owner, incident commander and deputy, data steward | Human cards, never installed as agents |

## People and routes

Each adopter names a person for every row before the first live draft:

| Person | What they do |
|---|---|
| Owner, with a deputy | Answers for this team and decides what is reserved for a person |
| Carrier, with a deputy | Reads every draft on the normal route and passes it on. Never the team's owner or the owner's deputy |
| Business owner, with a business deputy | Appoints the independent person |
| Credential owner: a suspected credential exposure, at once, and revocation. Incident commander, with a deputy: at once and out of band, a SEV1 or SEV2 signal, a security or cyber exposure, a failed revocation, an agent acting outside its scope, a backup reachable by the identities it protects against, and containment. Security owner: at once, directly, a suspected exposure, self-granted or unexplained access, disabled logging or concealment when the IT Lead is implicated; and danger to a person, suspected fraud or theft, a statutory or legal deadline and a legal hold as they arise; and a payroll cut-off that an IT change puts at risk, at once to the Finance owner, with the People owner, neither of them if they are, or may be, the person concerned | Acts for their own area |
| The incident deputy, for the incident commander; the security owner, for the credential owner and for the IT Lead; the business owner or business deputy, for the security owner, and for a payroll cut-off when both the People owner and the Finance owner may be the person concerned | Receives an urgent warning when the usual recipient is, or may be, the person concerned. Never that person |
| Independent person | Takes every matter about the business's own people out of the agent team. Holds no other role here. Someone outside the daily business, such as an external adviser, an accountant or a board member |

The routes:

1. The carrier passes on urgent warnings first and at once, then the review and the main draft. If nobody confirms a warning, it goes to the next eligible recipient.
2. The people come from the private profile. A draft never decides who gets it.

**Not for cases about the business's own people.**

- **When to stop:** if a matter may be about what somebody in the business did, failed to do or hid, or could gain from, or if that is unsure, the agent stops work on that item. Being named in a record, a late task or an ordinary mistake is not enough to stop.
- **What the agent says:** it does not describe the matter or hint at it in any draft, review, warning or answer. For that item its final answer gives only the item's ID and "Stopped: a matter for the independent person."
- **What is kept:** the source records stay as they are. Only the reviewer, which is the verifier or the devil's advocate, saves what it has, in `protected-findings`. Only the independent person opens that place, and does so every working day.
- **What the carrier does:** passes on that ID and sentence to the independent person and nothing else, and holds the item until the business says how it goes on.
- **Who handles it:** the business, under its own policy, outside the agent team.
- **A case record the playbook assigns:** where a route of this playbook tells an agent to keep a case record, the agent may keep that record and nothing more. It never judges the matter, decides it or contacts anyone about it.
- **Urgent warnings still go out:** stopping never holds back an urgent duty. The agent still saves the normal urgent warning, with the danger or the deadline and the first step only, for: danger to a person, suspected fraud or theft, a statutory or legal deadline, a security or cyber exposure, a legal hold, a payroll cut-off, and any duty this playbook names as immediate. It goes to the recipient this playbook names for that duty. If that recipient is, or may be, the person concerned, it goes instead to the confidential fallback named for that duty in the table above, never to the person concerned. If the warning cannot be written without naming or hinting at someone, it still goes out at once, with the minimum detail, to the eligible recipient: an urgent warning is never held back because it cannot be made anonymous. If the agent cannot save it at all, it only stops. The independent person gets a copy of that warning, unless the agent said only "Stopped."
- **A matter about the independent person:** the agent saves nothing about the matter and says only "Stopped." If an urgent warning is also due, the rule on urgent warnings above still applies. The business needs its own route for this.

Known limits: the carrier learns that a matter exists on that item. What an agent other than the reviewer noticed reaches the independent person only if the carrier passes the message on. A matter about the independent person has no route through the agents.

The owner above is the human security owner. The other human roles this function depends on are the credential owner, the incident commander and deputy, and the data steward. What each decides, receives and cannot do is in [human-roles.md](human-roles.md).

Minimum human cover: a security owner and a separate credential owner. If only one human exists, they cannot approve their own expansion: hold it or use a contracted second party. State actual incident coverage hours; outside them, SEV1 and SEV2 use the named fallback or the gap is recorded.

## Small team and scaling up

**Small business (MASTER_PLAYBOOK).** One IT Lead, one pooled specialist and one shared independent reviewer (DA plus verifier), each on its own runtime identity. The containment executor is a separate identity even when idle, because it holds different operations. Humans: a security owner, a separate credential owner (a person or contracted provider) and an incident deputy.

**Scale up** by splitting the specialist into inventory, access, vulnerability and observability lanes, then adding M3 (security operations) and per-entity pods. One identity directory and one incident record remain.
