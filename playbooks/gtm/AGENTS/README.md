# Agent role files

Template: AGENTS/README v4

## Agents

| File | Role | Install when |
|---|---|---|
| [lead.md](lead.md) | Lead / commercial orchestrator | Always: one for the business |
| [research-strategy.md](research-strategy.md) | Research and strategy | Market, segment or positioning work |
| [growth-experiments.md](growth-experiments.md) | Growth and experiments | Experiments, e-commerce or conversion tests |
| [creative.md](creative.md) | Creative | Creative, video or educational assets |
| [channel-community.md](channel-community.md) | Channel and community | Organic content, social or community channels |
| [paid-media.md](paid-media.md) | Paid media | Any paid campaign |
| [sales.md](sales.md) | Sales and conversion | Outbound, qualification, meetings or hand-over |
| [lifecycle.md](lifecycle.md) | Lifecycle, retention and expansion | Newsletter, nurture, product-led or retention work |
| [web-search.md](web-search.md) | Website, search and conversion | Website, SEO or AI-search work |
| [partnerships.md](partnerships.md) | Partnerships | Partner, referral or co-marketing work |
| [writer.md](writer.md) | Writer | Copy for any route that has written output |
| [revops.md](revops.md) | RevOps | Always once anything is live: records, measurement and reconciliation |
| [risk-compliance.md](risk-compliance.md) | Risk and compliance | Always once anything is live: claims, data, channel and jurisdiction checks |
| [verifier.md](verifier.md) | Verifier | Always: independent validation of every consequential item |
| [devils-advocate.md](devils-advocate.md) | Devil's advocate | Always: an independent challenge of consequential work |
| [executor-runtime.md](executor-runtime.md) | Executor and runtime steward | Before any live action: the only role that acts outside the workspace |

## People and routes

Each adopter names a person for every row before the first live draft:

| Person | What they do |
|---|---|
| Owner, with a deputy | Answers for this team and decides what is reserved for a person |
| Carrier, with a deputy | Reads every draft on the normal route and passes it on. Never the team's owner or the owner's deputy |
| Business owner, with a business deputy | Appoints the independent person |
| Incident contact, with a deputy, who receives these urgent warnings first (danger to a person, suspected fraud or theft, a security or cyber exposure, an exposed secret) | Acts for their own area |
| Risk and privacy owner, with a deputy, who receives these urgent warnings first (a statutory or legal deadline, a legal hold, an opt-out or complaint that no control has applied, a data-rights request near its deadline) | Acts for their own area |
| Budget owner, with a deputy, who receives these urgent warnings first (spend above its approved limit, abnormal spend, and any pause of paid advertising) | Acts for their own area |
| Business owner, who receives these urgent warnings first (a payroll cut-off, and any other immediate duty this playbook names that has no recipient above) | Acts for their own area |
| Danger to a person, suspected fraud or theft, a security or cyber exposure, an exposed secret: the business deputy, or the independent person when the incident contact and the business deputy are the person concerned | Receives an urgent warning when the usual recipient is, or may be, the person concerned. Never that person |
| A statutory or legal deadline, a legal hold, an opt-out or complaint, a data-rights request: the business owner, or the independent person when the risk and privacy owner and the business owner are the person concerned | Receives an urgent warning when the usual recipient is, or may be, the person concerned. Never that person |
| Spend above its approved limit, abnormal spend, and a pause of paid advertising: the business owner, or the independent person when the budget owner and the business owner are the person concerned | Receives an urgent warning when the usual recipient is, or may be, the person concerned. Never that person |
| A payroll cut-off, and any other immediate duty this playbook names that has no recipient above: the business deputy, or the independent person when the business owner and the business deputy are the person concerned | Receives an urgent warning when the usual recipient is, or may be, the person concerned. Never that person |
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

**Absent and involved are different.** If the usual recipient of an urgent warning is absent, or has not acknowledged it in the time stated below, and is not the person concerned, the warning goes to that recipient's deputy. If the usual recipient is, or may be, the person concerned, the warning goes to the confidential fallback in the table above for that duty and to no one else, whether or not the usual recipient is also absent; if the deputy is, or may be, the person concerned, the same fallback is used instead of the deputy. Each duty has exactly one usual recipient and exactly one confidential fallback in the table. The confidential route always takes precedence over the deputy, and a warning never goes to the person concerned (rule 25 of [CORE_RULES.md](../CORE_RULES.md)).

**A retry applies the same rule as the first send.** The line above, that a warning nobody confirms "goes to the next eligible recipient", is the template's. In this playbook every send and every retry goes only to someone eligible under the table above, and a person who is, or may be, the person concerned is skipped for good. Each adopter states, with the names, the time within which an urgent warning must be acknowledged, in the private profile; until it is stated, no route is live. If nobody eligible has acknowledged a warning within that time, the agent says only "Stopped." and puts one blocked card on the existing board, with the danger or the deadline and the first step only. This end state is called `WARNING_UNACKNOWLEDGED`, and the card stays open until an eligible person has acknowledged the warning (acceptance scenario A80).

**The confidential deposit.** In this playbook it is the folder `.playbook/reviews/protected-findings/` in the project, created at installation with access for its owner only. Only the devil's advocate and the verifier may write there, one file for each item, through the path guard `VALIDATION/protected_findings_guard.py`, which is installed in each of those two roles' hook with the role fixed by whoever installs it, never taken from the agent. Every other role is refused in that folder, and the guard also refuses a missing folder, a file or a symlink in its place, a folder open to the group or to others, and any path outside the role's own findings folder and this one. The check `--check-install` named below must pass at installation (and again after any change of the host), and a simulated write for each role must give the result in acceptance scenarios A81 and A82. Read access is given by the host to the independent person alone, and to no agent identity: the guard cannot see that, so the independent person confirms it at installation. The installed role cards are the cards in this folder that have `Write` or `Edit`: each has the same hook with its own role fixed, so every role but the two is refused in the folder, and the cards `executor-runtime` (which has Bash, outside any path hook) and `risk-compliance` have none and must be denied the folder by the host. The install step is: copy `VALIDATION/protected_findings_guard.py` to `.playbook/protected_findings_guard.py` in the project, copy the role cards into the agent folder of the host, and run `python3 -I .playbook/protected_findings_guard.py --check-install --root <project> --cards <the folder of installed role cards>`, which fails when the folder is wrong, the installed script is not the packaged one, a card that can write has no hook, or a hook's command or fixed role is not the card's own (acceptance scenario A81). The guard is a tripwire, not containment: a shell, another tool or another process under the same operating-system account can still write or read the folder, and real containment is a separate account or container. If the deposit is unavailable, the agent saves nothing about the matter and says only "Stopped.". The urgent warning rule above still applies, with the minimum detail and the confidential fallback.

**Duties the route puts on the carrier and the independent person.** The carrier passes on urgent warnings first and at once, passes the item's ID and "Stopped: a matter for the independent person." to the independent person and nothing else, and holds the item until the business says how it goes on. The independent person opens the confidential deposit every working day, and the business names in the private profile a second independent person for the days when they cannot.

The accountable owner sets strategy, authority, caps and risk acceptance, and decides what is reserved for a person. The budget owner approves spend inside the caps. The risk and privacy owner decides what law, channel rules and data rights allow. The incident contact acts first on a material incident. One person may hold several of these roles, but independent review stays mandatory: a firm with nobody independent names an outside reviewer, and until it has one it stays read-only, draft-only or human-executed (see [OPERATIONS/DEPLOYMENT_RUNBOOK.md](../OPERATIONS/DEPLOYMENT_RUNBOOK.md)). The least human cover beyond a start sheet: an owner with a deputy, one carrier, and an independent person. Work under an approved [start sheet](../FORMS/START_SHEET.md) needs only the owner: this table applies to what goes beyond the sheet. While no independent person is named, a matter about the business's own people is stopped with the one word "Stopped."

## Small team and scaling up

The smallest team that keeps checks separate: the Lead, one specialist for the route in use, an independent devil's advocate and verifier (separate sessions, or a person), the executor and the human approvers. One agent may combine compatible specialist roles, never the author and the reviewer or verifier of the same consequential work. Add next, in this order: RevOps (once anything is live), risk and compliance, then specialists as volume grows, then regional or channel pods. Roles are logical: they are not a requirement to run one agent each.
