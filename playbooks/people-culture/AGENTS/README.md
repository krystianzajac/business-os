# People and culture agent role files

One file per logical role in MASTER_PLAYBOOK "Roles". Frontmatter follows the Coding playbook's agent files; `tools` lists the minimum runtime tools and is not a permission grant. Real permissions (HR system, identity directory, payroll, restricted case record) are enforced outside the agent by scoped identities and native controls (CONTROL_AND_INTERFACES "Control boundary").

| File | Role | Install when |
|---|---|---|
| [lead.md](lead.md) | People Lead | Always (main session) |
| [people-specialist.md](people-specialist.md) | People specialist (pooled) | Medium or larger teams; in a small team the Lead also does this work |
| [devils-advocate.md](devils-advocate.md) | Devil's Advocate | Always (may be the shared independent reviewer) |
| [verifier.md](verifier.md) | Independent verifier | Always (may be the shared independent reviewer, never on its own challenge) |
| [human-roles.md](human-roles.md) | Human people owner; qualified HR or legal adviser; role owner; case handler | Human cards, never installed as agents |

**Small team (MASTER_PLAYBOOK).** One human people owner (often the founder) with an external adviser; one People agent loading `lead.md` and, when doing preparation tasks, `people-specialist.md`; one eligible independent reviewer from another function or vendor loading `devils-advocate.md` and `verifier.md`. The shared reviewer never verifies a pack it challenged on the same revision, and for material agent role decisions it should be a different vendor from the author and the subject. If no independent reviewer exists, material agent role decisions are held and the owner decides on raw source evidence.

**Scale up** by headcount, jurisdictions and case volume, not job titles: split the specialist out first, then separate DA and verifier identities. No standing HR agent team.

All role files use the templates in `../templates/`; load only the template the task needs. Agents prepare; humans decide hiring, rejection, dismissal, discipline, pay, human performance outcomes and any accountable role assignment (CORE_RULES rule 3).
