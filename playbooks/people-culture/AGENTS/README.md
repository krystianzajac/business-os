# Agent role files

Template: AGENTS/README v4

## Agents

| File | Role | Install when |
|---|---|---|
| [lead.md](lead.md) | People Lead | Always (main session) |
| [people-specialist.md](people-specialist.md) | People specialist (pooled) | Medium or larger teams; in a small team the Lead also does this work |
| [devils-advocate.md](devils-advocate.md) | Devil's Advocate | Always (may be the shared independent reviewer) |
| [verifier.md](verifier.md) | Independent verifier | Always (may be the shared independent reviewer, never on its own challenge) |
| [human-roles.md](human-roles.md) | Human people owner; qualified HR or legal adviser; role owner; case handler | Human cards, never installed as agents |

## People and routes

Each adopter names a person for every row before the first live draft:

| Person | What they do |
|---|---|
| Owner, with a deputy | Answers for this team and decides what is reserved for a person |
| Carrier, with a deputy | Reads every draft on the normal route and passes it on. Never the team's owner or the owner's deputy |
| Business owner, with a business deputy | Appoints the independent person |
| Case handler (restricted record, safeguarding and harassment) | Acts for their own area |
| Legal owner (a statutory or legal deadline, a legal hold) | Acts for their own area |
| IT owner (access and identities; a security or cyber exposure; a leaver's access still active after the deadline) | Acts for their own area |
| Finance and payroll owner (payroll cut-off; suspected fraud or theft) | Acts for their own area |
| Human people owner (every urgent duty of this playbook: safeguarding or harassment, a leaver's access still active after the deadline, a missed payroll cut-off, data sent to the wrong recipient, a discriminatory pattern in a fairness sample; receives these urgent warnings at once through the urgent path) | Acts for their own area |
| The deputy named in Executive's charter, for every urgent duty above (the same deputy where the people owner is implicated or conflicted); the people owner where the case handler is the person concerned in a safeguarding or harassment matter | Receives an urgent warning when the usual recipient is, or may be, the person concerned. Never that person |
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

The other human roles this playbook depends on are the qualified HR or legal adviser, the role owner and the case handler. What each decides, receives and cannot do is in [human-roles.md](human-roles.md). The least human cover is at least one people owner and one adviser route before any human-facing route leaves SHADOW. If the people owner is the subject or is conflicted, the decision goes to the deputy named in Executive's charter.

The Legal owner row is new in this version. If the business names nobody for it, the accountable owner of this team counts as the named person for that row and receives the warning; the fallback row applies when that owner may be the person concerned. Every other row still needs its own named person.

## Small team and scaling up

**Small team (MASTER_PLAYBOOK).** One human people owner (often the founder) with an external adviser; one People agent loading `lead.md` and, when doing preparation tasks, `people-specialist.md`; one eligible independent reviewer from another function or vendor loading `devils-advocate.md` and `verifier.md`. The shared reviewer never verifies a pack it challenged on the same revision, and for material agent role decisions it should be a different vendor from the author and the subject. If no independent reviewer exists, material agent role decisions are held and the owner decides on raw source evidence.

**Scale up** by headcount, jurisdictions and case volume, not job titles: split the specialist out first, then separate DA and verifier identities. No standing HR agent team.

## About these files

One file per logical role in MASTER_PLAYBOOK "Roles". Frontmatter follows the Coding playbook's agent files; `tools` lists the minimum runtime tools and is not a permission grant. Real permissions (HR system, identity directory, payroll, restricted case record) are enforced outside the agent by scoped identities and native controls (CONTROL_AND_INTERFACES "Control boundary").

All role files use the templates in `../FORMS/`; load only the template the task needs. Agents prepare; humans decide hiring, rejection, dismissal, discipline, pay, human performance outcomes and any accountable role assignment (CORE_RULES rule 3).
