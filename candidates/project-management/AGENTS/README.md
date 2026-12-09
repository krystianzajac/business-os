# Project management agent role files

One file per logical role in MASTER_PLAYBOOK "Roles". Frontmatter follows the Coding playbook's agent files; `tools` lists the minimum runtime tools and is not a permission grant. Real permissions (board writes, connectors, reservations) are enforced outside the agent by scoped identities and the authority record (`../DEPLOYMENT.md`).

| File | Role | Install when |
|---|---|---|
| [lead.md](lead.md) | PM Lead | Always (main session) |
| [planner-controller.md](planner-controller.md) | Planner and controller | Programmes or several concurrent projects; in a small team the Lead covers it |
| [devils-advocate.md](devils-advocate.md) | Standing Devil's Advocate | Always (may be the shared independent reviewer) |
| [verifier.md](verifier.md) | Verifier | Always (may be the shared independent reviewer, never on its own challenge or drafts) |
| [executor.md](executor.md) | Executor (permitted identity) | Only for routes past their installation gate |
| [human-roles.md](human-roles.md) | Sponsor, Executive owner, acceptance and benefits owners, resource and functional owners | Human and other-function cards, never installed as PM agents |

**Small team (MASTER_PLAYBOOK).** PM Lead (with planner duties) plus one shared independent reviewer identity covering DA and verifier, with functional owners executing their own work packages. The shared reviewer never reviews its own drafts; routine low-risk checks may be combined in one fresh review, but consequential work needs separate challenge and verification, and stricter mandatory review always binds.

**Scale up** by number of concurrent projects and cross-function dependencies: add a dedicated planner and controller first, then separate DA and verifier identities, then programme coordinators per programme with one shared decision queue. No idle specialists.

All role files use the templates in `../templates/`; load only the template the task needs.
