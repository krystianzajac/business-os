# Agent role files

Template: AGENTS/README v4

## Agents

| File | Role | Install when |
|---|---|---|
| [lead.md](lead.md) | Product Lead: goals, problems, idea list, bets, roadmap, reviews | Always (main session) |
| [practitioner.md](practitioner.md) | Practitioner: interviews, tests, data, drafts, design brief | When R3 or R4 runs, or the Lead needs evidence prepared. May be the Lead in a small team |
| [verifier.md](verifier.md) | Verifier: independent check of a frozen plan and its result | Before any real test, gate or launch. Never the author |
| [devils-advocate.md](devils-advocate.md) | Standing devil's advocate | Always (may be the shared independent reviewer) |
| [human-roles.md](human-roles.md) | Owner, design sign-off, the relationship owner, Engineering, GTM, CX, Quality, Legal, Finance | Cards for people and other functions, never installed as agents of this team |

## People and routes

Each adopter names a person for every row before the first live draft:

| Person | What they do |
|---|---|
| Owner, with a deputy | Answers for this team and decides what is reserved for a person |
| Carrier, with a deputy | Reads every draft on the normal route and passes it on. Never the team's owner or the owner's deputy |
| Business owner, with a business deputy | Appoints the independent person |
| Product owner, with a deputy (danger to a person from a product, any other urgent product matter) | Acts for their own area |
| Quality owner (a product safety hold, a harm report from a test or from use) | Acts for their own area |
| Security owner, or IT (a security or cyber exposure, a disclosure of data in a product, a test or research data) | Acts for their own area |
| Legal owner (a statutory or legal deadline, a legal hold, a recall or notice duty, a privacy report) | Acts for their own area |
| Finance owner (suspected fraud or theft, and a payroll cut-off if one is seen) | Acts for their own area |
| Independent fallback for each urgent duty above: the business owner or business deputy, or an external adviser the business names, when the usual recipient is, or may be, the person concerned or cannot be reached | Receives an urgent warning when the usual recipient is, or may be, the person concerned. Never that person |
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

The other roles this playbook depends on are the person who signs off a design, the relationship owner, the building project (Engineering or the Coding playbook), GTM, Customer experience, Quality, Legal and Finance. What each decides, receives and cannot do is in [human-roles.md](human-roles.md). Least human cover: a named owner, a named deputy, and for every urgent duty a named recipient. If any is missing, the routes that depend on it stay SHADOW.

## Small team and scaling up

**Small team.** In a small business the owner may hold several of these duties, but the independent person is always somebody else. One owner, one agent as Product Lead and practitioner, and one shared independent reviewer identity that is both verifier and devil's advocate, never on its own work. In a one-person business the owner is also the product owner and business owner, and names an outside adviser or friend as the independent person. If no independent reviewer is available, nothing is tested on real customers, gated or launched, and drafting carries on.

**Scale up** in this order: a separate practitioner, then a separate verifier, then a devil's advocate on another model, then a second Lead for a second product.
