# Claude Code playbook v7.0.0 - start here

Coding playbook v7.0.0, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

Versioning: this playbook and the documents you build with it follow one scheme, MAJOR.MINOR.PATCH; see the [versioning recipe](https://github.com/krystianzajac/business-os/blob/main/recipes/versioning/RECIPE.md).

**Company-neutral, one ZIP.** Install/adapt only the relevant parts. This is an engineering operating standard and tested starter kit, not a new issue tracker, a new software framework or permission to bypass your organisation's release rules.

## How we work

These four principles apply to all work under this playbook. They never override a safety rule or an approval.

- 🐸 **Boiling Frog Protocol: stay focused.** Compare the work with the last plan the owner approved, not with last week. Report slow drift before it becomes a crisis.
- ✂️ **Ruthless Simplicity Protocol: keep it simple.** Delete or simplify before you add. Never remove a safeguard to make something simpler.
- 🏀 **Ball Non-Dropping Protocol: never drop a ball.** Give every commitment an owner and a date. Say at once when it is late or blocked.
- **Kitchen Council: decide better together.** For a decision that is hard or costly to reverse, ask for independent views before anyone sees the others, and keep the disagreements. The owner decides, not the council.

## Copy-ready adoption instruction

> Adopt this playbook v7.0.0 for the project, beginning with START_HERE.md and the existing project instructions, owner mandate, capabilities and task board. Preserve stronger working controls and recognised technical decisions. Prefer the shortest independently credible path from task to verified, authorised production release, without routine human Merge or Deploy clicks. Use the permanent Devil's Advocate, task-appropriate independent verification and measured costs. Do not treat a Markdown file as authority; distinguish externally enforced controls from local tests. For a new project use BOOTSTRAP/FIRST_HOUR.md before starting safe work; finish the relevant release prerequisites before shipping.

## First hour (the lead does this, without inventing permissions)

1. **Read existing state first.** Classify NEW_SOFT, EXISTING_SOFT or CONFIG_AS_CODE. Identify the legal owner, current brief, authoritative board, working code/branch, installed agents and CI. Don't overwrite a functioning project or duplicate its tracker.
2. **Recover delegated authority.** Consult the *trusted* owner mandate and `TEMPLATES/CAPABILITIES_TEMPLATE.md` or its existing equivalent. Before asking for GitHub, DNS, hosting, billing, database or release help, check whether access and action were already delegated. If an answer is missing, advance authorised reversible work and raise only the specific blocker.
3. **Choose the minimum installation.** For a new project use `BOOTSTRAP/FIRST_HOUR.md`, `BOOTSTRAP/PROJECT_LAUNCH.md` and appropriate stack/service files **on demand**. For existing projects audit gaps. Create a short root `TEMPLATES/CLAUDE.md` and `TEMPLATES/AGENTS.md` with exact commands; do not duplicate the whole playbook into prompts.
4. **Use the current development lane.** Read `CORE_RULES.md`, `PLAYBOOK.md` and one `ROUTES/` file. Keep the standing independent DA, T1 separate verifier, T2 combined-review fast lane and T3 deterministic checks. Specification depth follows uncertainty, not risk tier. For substantial work freeze requirements before the DA challenges the plan; use stable scenario tags in real tests.
5. **Start safe work.** Implement, test and freeze a concrete task. Store reviewer findings and resume points durably. Work only inside approved spend and company data boundaries; no extra owner approval for reversible in-mandate choices. Record blocked release capabilities without blocking unrelated coding.

## Before the first real release or 24/7 autonomy claim

- **Release profile:** default `protected_ci`, fully automatic once installed. For eligible low-sensitivity work, an owner may explicitly opt into the higher-risk `lead_held_keys_accepted` bridge under `OPERATIONS/ELEVATED_MODE.md` and `TEMPLATES/ELEVATED_MODE.md`. A file written by an agent cannot activate it. Both profiles keep independent reviews, tests, security scans, required CI, SHA read-back and rollback. See `CONTROL/RELEASE_ENFORCEMENT.md`.
- **Product release notes:** define the existing publication channel and audience at setup; generate evidence-based notes for each actual release, with rollback corrections. See `OPERATIONS/RELEASE_NOTES.md` and `TEMPLATES/PRODUCT_RELEASE_NOTES.md`.
- **Operational assurance and UK privacy:** apply `OPERATIONS/OBSERVABILITY_AND_RECOVERY.md` for audits, system logs, error reporting and recoverability, and `SECURITY/UK_DATA_PROTECTION.md` where personal data is involved. `CONTROL/scripts/operational_assurance_probe.py` checks a record only, not any externally enforced gate.
- **Security and cost:** use `SECURITY/CONTINUOUS_SECURITY.md`, `TEMPLATES/COST_ENVELOPE.md` and the existing provider policies; verify scheduled deployed-CVE monitoring, actual billing and limits, and an intentionally failed gate. All snapshots are self-attested until connected to trusted vendor evidence.
- **Host and roles:** `CONTROL/scripts/watchdog_probe.py` checks local liveness but does not schedule or restart itself. `CONTROL/WATCHDOG_SETUP.md` explains the external scheduler and single-writer recovery requirement. `CONTROL/scripts/role_write_guard.py` checks direct reviewer Write/Edit paths, **not** shell/MCP or operating-system boundaries; see `CONTROL/REVIEWER_WRITE_FENCE.md`.
- **Optional unattended host reboot:** do not enable by default. A host with RAM exhaustion may use `OPERATIONS/HOST_REBOOT_AND_RESUME.md` only after proving manual-reboot recovery, recording external owner approval, retaining appropriate disk encryption and restricting restart permission. See the approval and resume-note templates.
- **Mobile only:** follow `BOOTSTRAP/MOBILE_DELIVERY.md`. Flutter is the default new-mobile stack. Prove headless Xcode/Android SDK builds, signing, internal distribution and a clean-run recovery; store signing keys in a separately protected identity.
- **Ownership and sharing:** don't assume access to private shared libraries, companies' credentials or customer data. Approval, licensing and financial control are per owning entity. Do not send another organisation's incident logs into a public playbook.

## Validate the ZIP itself

1. Verify `MANIFEST.sha256` from the complete extracted archive; copy the **whole** package to a clean directory. Run checks from the **package root**, not from a `CONTROL/`-only copy.
2. Exact command: `python3 -I -m unittest discover -s CONTROL/tests`.
3. In a disposable repo exercise low-tier under-declarations, governance edits, a PR trying to edit its own workflow, a failing required check, reviewer attempted write outside its findings folder, stale transcript and wrong deployed revision. A green local test suite does not prove the provider release installation.
4. Record which safeguards are SPECIFIED, TESTED LOCALLY, INTEGRATED, EXTERNALLY ENFORCED and OBSERVED IN OPERATION using the **single assurance map** defined in `WHY_THIS_PLAYBOOK_EXISTS.md` section 5. Remove redundant caveats from project prompts rather than removing the evidence boundary itself.

## Durable learning and resumed work

Use `OPERATIONS/AGENT_TEAM_CONVENTIONS.md` and `OPERATIONS/DURABLE_MEMORY.md` once on team setup. Maintain a small `TEMPLATES/MEMORY_INDEX.md` and `TEMPLATES/RESUME_POINT.md`; a message is a notification, a file/board card is the record. Material lessons belong in the existing project board and the bounded loop in `OPERATIONS/LESSONS_AND_IMPROVEMENT.md`; a repeated defect becomes a test/lint/hook or contains an explicit independent reason none is suitable. Don't create an extra tracker.

## Recipes in this playbook

A recipe is a step-by-step procedure that several playbooks share. The release ZIP holds an unchanged copy of each one below, in `recipes/` beside this file. All are candidates: being in this release approves none of them. All are draft-only: prepare and show, and stop before any effect.

| Recipe | Use it when | Version and status | In the ZIP |
|---|---|---|---|
| [agent-teams](../../recipes/agent-teams/RECIPE.md) | You set up or run a lead agent with a team of agents | v0.6.0-rc.1, candidate (draft, not approved) | `recipes/agent-teams/RECIPE.md` |
| [brief-and-scope](../../recipes/brief-and-scope/RECIPE.md) | Someone commissions work and it needs a one-page brief | v0.2.0-rc.1, candidate | `recipes/brief-and-scope/RECIPE.md` |
| [durable-memory-and-resume](../../recipes/durable-memory-and-resume/RECIPE.md) | An agent must stop, hand over and carry on without losing its place | v0.3.0-rc.1, candidate | `recipes/durable-memory-and-resume/RECIPE.md` |
| [independent-parallel-verification](../../recipes/independent-parallel-verification/RECIPE.md) | Someone who did not write a change reproduces it from a frozen commit | v0.2.0-rc.1, candidate | `recipes/independent-parallel-verification/RECIPE.md` |
| [onboard-agent-identity](../../recipes/onboard-agent-identity/RECIPE.md) | A new agent joins, or an agent uses a person's login | v0.1.0-rc.1, candidate (draft, not approved) | `recipes/onboard-agent-identity/RECIPE.md` |
| [qualify-agent-for-role](../../recipes/qualify-agent-for-role/RECIPE.md) | An agent first takes a role, or its performance is in question | v0.3.0-rc.2, candidate (draft, not approved) | `recipes/qualify-agent-for-role/RECIPE.md` |
| [versioning](../../recipes/versioning/RECIPE.md) | You change a document that the business relies on more than once | v0.1.0-rc.1, candidate | `recipes/versioning/RECIPE.md` |

The ZIP also has `agent-runtime-upgrade` and `register-recurring-responsibility`, only because recipes above link to them, and the recipe contract, `recipes/recipe-contract/CONTRACT.md`, which holds the rules every recipe follows. The plugin has no skill for these three.

**Links to recipes** are written for the repository. In the ZIP, open the recipe in the `recipes/` folder beside this file.

## Why the design looks this way

Read `WHY_THIS_PLAYBOOK_EXISTS.md` once on adoption or methodology review, not on every coding task. It is background, not always-loaded instructions.
