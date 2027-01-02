# Hardware and firmware playbook v0.3.0

Template: START_HERE v2

Hardware and firmware playbook v0.3.0, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Version 0.3.0, release tag `hardware-firmware-v0.3.0`.** It helps a small company that builds or changes devices keep a record of what it changed and, above all, keep control of the moment a file is written to a device. Every route starts DISABLED or in shadow mode, and the playbook grants no authority by itself: a person switches on what the agents may do. It is not certified, and no agent acceptance test has been run on it. What is new is in [CHANGELOG.md](CHANGELOG.md), what was checked is in [VALIDATION.md](VALIDATION.md) and [REVIEW.md](REVIEW.md), and what to watch for is in [KNOWN_LIMITS.md](KNOWN_LIMITS.md). It requires the Common Architecture v0.1 as released in core 0.1.2, SHA-256 `89f2ecaba43142a575ea8f4ff2661387ddc58f441eaba6624df033ed74d9f34b`, with its two modules; [COMMON_PIN.md](COMMON_PIN.md) names all three. The contract is a separate page: [read it in the repository](https://github.com/krystianzajac/business-os/blob/main/core/COMMON_ARCHITECTURE.md).

**What it does for an owner.** An agent can prepare a firmware change, check it and write it to a device, and a wrong write can leave a device that will not start. So the agent writes nothing until a person has approved one exact file (by its digest), for one device or a named small batch, in one time window, with the limits written down. It stops on any reading outside the limits you set. A named person who did not write the change is at the bench for every write. For an update, the way back was also tested beforehand on that revision, and a verifier has passed both the recovery test and, after it, the bench test of that file; a recovery test and a bench test, which are themselves small writes on a spare board, need fewer records: a recovery test none, and a bench test the recovery test first. After the first unit comes a small batch, and then a person decides whether to go wider. A device at a customer is a matter of its own: consent, safety and a way back first.

**Try one job first: one change, one of your own boards (R1 to R3 in [ROUTES.md](ROUTES.md)).** Write down what the change must do, simulate it, then prove the way back and test the new file on a spare board, each write under its own small approval. Only then fill in one [flash approval](FORMS/FLASH_APPROVAL.md) and have a named person at the bench watch the agent write the change to one board of yours and read it back.

**Never start with** a device at a customer, an update of many devices, an over-the-air rollout, anything with mains voltage or a battery pack that nobody qualified has assessed, a production line, or a certificate file.

**Links in this playbook** are written for the repository. In the ZIP, open a linked recipe in the `RECIPES/` folder beside this file. Any other link that leaves this playbook opens only in the [repository](https://github.com/krystianzajac/business-os/tree/main), on its main branch, which can be newer than this version.

**Use at your own risk.** This playbook is general information. It is not legal, financial, tax, employment, security or other professional advice. It is provided as is, without warranty of any kind. Whoever adopts it, and whoever runs agents with it, is responsible for what those agents do: test every route in shadow mode first, and keep the human approvals it names. To the extent the law allows, no liability is accepted for any loss or damage arising from its use. The full disclaimer is in the repository and in every release ZIP.

Read the [known limits](KNOWN_LIMITS.md) before relying on this playbook.

## How we work

These four principles apply to all work under this playbook. They never override a safety rule or an approval.

- 🐸 **Boiling Frog Protocol: stay focused.** Compare the work with the last plan the owner approved, not with last week. Report slow drift before it becomes a crisis.
- ✂️ **Ruthless Simplicity Protocol: keep it simple.** Delete or simplify before you add. Never remove a safeguard to make something simpler.
- 🏀 **Ball Non-Dropping Protocol: never drop a ball.** Give every commitment an owner and a date. Say at once when it is late or blocked.
- **Kitchen Council: decide better together.** For a decision that is hard or costly to reverse, ask for independent views before anyone sees the others, and keep the disagreements. The owner decides, not the council.

## Adoption instruction

Take the role of the Hardware Lead ([AGENTS/lead.md](AGENTS/lead.md)). Inspect first, read-only: the owner's mandate and limits, the devices and revisions the business has, the bench and the way each device can be recovered, what other agents already do, and who is named for each role in [AGENTS/README.md](AGENTS/README.md). You may read, draft, build, test in a simulator and prepare approvals in shadow mode. Write nothing to a device, contact no customer, sign nothing and spend nothing: those belong to a person, and rule 9 of [CORE_RULES.md](CORE_RULES.md) decides when an agent may write at all. Where a decision is marked *owner decides*, use the starting point only in shadow mode and ask once. Stronger local safeguards stay.

## Reading order

1. Always: this file and [CORE_RULES.md](CORE_RULES.md).
2. Your role file, listed in [AGENTS/README.md](AGENTS/README.md). The Lead also reads [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) and, on a new installation, [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md).
3. When the task needs it: the route in [ROUTES.md](ROUTES.md) and the recipes and forms it links. [COOKBOOK.md](COOKBOOK.md) lists every recipe used here.

**Also always:** the [rules shared with every function](CONTROL_AND_INTERFACES.md#rules-shared-with-every-function).

**First run:** no mandate, private profile or forms exist yet, so the FIRST_HOUR defaults apply. Read this file, CORE_RULES, the shared rules, [FIRST_HOUR](BOOTSTRAP/FIRST_HOUR.md) and R1 and R2 in [ROUTES.md](ROUTES.md), and nothing else; nothing is written to a device on a first run. **Every later run:** items 1 to 3, plus the owner's mandate and private profile.

Before any write to a device, also read the flash approval in hand.

## What is in this package

- **Rules and control:** [CORE_RULES.md](CORE_RULES.md) (mandatory), [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md), [ROUTES.md](ROUTES.md) (six routes), [COOKBOOK.md](COOKBOOK.md), [CONTROL_AND_INTERFACES.md](CONTROL_AND_INTERFACES.md).
- **Roles:** [AGENTS/](AGENTS/README.md): the [Hardware Lead](AGENTS/lead.md), [engineer](AGENTS/engineer.md), [verifier](AGENTS/verifier.md), the standing [devil's advocate](AGENTS/devils-advocate.md) and the [human cards](AGENTS/human-roles.md).
- **Set-up:** [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md), then [DEPLOYMENT.md](DEPLOYMENT.md).
- **Forms:** the [flash approval](FORMS/FLASH_APPROVAL.md), with an invented worked example, and the [private profile](FORMS/PRIVATE_PROFILE.md). Forms grant no authority.
- **Check:** [policy_model.py](policy_model.py), a small offline model of the flash gate, the watch during a write and the decision to go wider, with its tests. It reads no device and no record. `python3 -I -B policy_model.py --package` in this folder checks its files against the checksum lists.
- **Evidence and housekeeping:** [VALIDATION.md](VALIDATION.md), [REVIEW.md](REVIEW.md), [KNOWN_LIMITS.md](KNOWN_LIMITS.md), [WHY_THIS_PLAYBOOK_EXISTS.md](WHY_THIS_PLAYBOOK_EXISTS.md), [COMMON_PIN.md](COMMON_PIN.md), [CHANGELOG.md](CHANGELOG.md), [NOTICE.md](NOTICE.md), the list of bundled recipes [RECIPES.sha256](RECIPES.sha256) and [SHA256SUMS.txt](SHA256SUMS.txt) (every file of the playbook except itself).

## Spend fewer tokens

Read the route and the form in hand, not the whole package. Always read in full, never cut: [CORE_RULES.md](CORE_RULES.md), the owner's recorded mandate and private profile, the flash approval and the exact file digest it names, the record of the tested way back, and the readings behind any result. A summary may orient a reader, never replace a check or a decision. Token use is not measured: NOT CHECKED.

## Where this playbook stops

Each line says who decides in an overlap, following the text of the other playbooks.

- **Quality** decides the release, holds and the risk assessment, and keeps one technical file and one certificate list per product; this playbook keeps none and links to them. An affected revision stays held until Quality answers.
- **Coding** makes the code change and owns its release gate and its signed-update checks; this playbook owns only the moment a file is written to a device. In an overlap the owner decides, and the release gate decides whether code ships.
- **Operations** decides purchasing, stock, suppliers and the line; this playbook owns the specification, the part list revision and the technical change. A part change is a change notice from here and a purchasing decision there.
- **Legal** decides the standards interpretation, the certification route, who may sign and the notification duties. A qualified person signs; shipment to a market waits for the answer, and no agent here states that a product is compliant.
- **Product management** supplies what the device must do and why; this playbook returns what is feasible and how it will be checked on a real device. In an overlap the owner decides whether the change meets the requirement.
- **IT and cybersecurity** decides who holds the keys and runs the signing service and the test-rig network, and confirms before any signing and before any update of a device in the field, the business's own included. **Customer experience** never writes firmware or runs a hazardous command; it sends a device fault here at once.

## Recipes in this playbook

A recipe is a step-by-step procedure, usually for one department, that other playbooks can include where it fits. The download includes each recipe this playbook uses, exactly as published, in `RECIPES/` beside this file. **All of them are drafts, and no independent check of them is recorded yet. Prepare and show, and stop before any effect.** Writing and sending are two jobs: under an approved start sheet that names `copywriting` and allows sending, the sheet is the approval, the verifier checks each message against it and the run sends; otherwise the message owner approves and sends. Three recipes, `work-with-other-agents`, `one-task-list` and `one-list-of-decisions`, say in their own first step what this stops and what goes on, such as asking another agent; there, that first step counts. Being in this release approves none of them. A first run needs none of them. This playbook adds no recipe of its own. [COOKBOOK.md](COOKBOOK.md) says which route uses which.

| Recipe | Use it when | Version and status | In the ZIP | Use it for |
|---|---|---|---|---|
| [brief-and-scope](../../recipes/brief-and-scope/RECIPE.md) | Someone commissions work and it needs a one-page brief | v0.2.0-rc.1, candidate | `RECIPES/brief-and-scope/RECIPE.md` | Draft only: prepare and show |
| [durable-memory-and-resume](../../recipes/durable-memory-and-resume/RECIPE.md) | An agent must stop, hand over and carry on without losing its place | v0.3.0-rc.1, candidate | `RECIPES/durable-memory-and-resume/RECIPE.md` | Draft only: prepare and show |
| [independent-parallel-verification](../../recipes/independent-parallel-verification/RECIPE.md) | A frozen commit, file or form needs a check by someone who did not make it | v0.2.0-rc.1, candidate | `RECIPES/independent-parallel-verification/RECIPE.md` | Draft only: prepare and show |
| [versioning](../../recipes/versioning/RECIPE.md) | You change a document that the business relies on more than once | v0.1.0-rc.1, candidate | `RECIPES/versioning/RECIPE.md` | Draft only: prepare and show |
| [stay-current](../../recipes/stay-current/RECIPE.md) | You set up the playbook and want to hear when a newer version is published | v0.1.0-rc.1, candidate | `RECIPES/stay-current/RECIPE.md` | Draft only: prepare and show |
| [copywriting](../../recipes/copywriting/RECIPE.md) | You write anything another person will read | v0.1.0-rc.1, candidate | `RECIPES/copywriting/RECIPE.md` | Draft only: prepare and show |
| [weekly-retro](../../recipes/weekly-retro/RECIPE.md) | You hold the weekly retro | v0.1.0-rc.1, candidate | `RECIPES/weekly-retro/RECIPE.md` | Draft only: prepare and show |
| [one-list-of-decisions](../../recipes/one-list-of-decisions/RECIPE.md) | More than one agent works for a person | v0.1.0-rc.1, candidate | `RECIPES/one-list-of-decisions/RECIPE.md` | Draft only: prepare and show |
| [work-with-other-agents](../../recipes/work-with-other-agents/RECIPE.md) | More than one agent works for a person or on one result | v0.1.0-rc.1, candidate | `RECIPES/work-with-other-agents/RECIPE.md` | Draft only: prepare and show |
| [one-task-list](../../recipes/one-task-list/RECIPE.md) | More than one worker, person or agent, can pick up the same work | v0.1.0-rc.1, candidate | `RECIPES/one-task-list/RECIPE.md` | Draft only: prepare and show |
| [company-knowledge-pages](../../recipes/company-knowledge-pages/RECIPE.md) | More than one person or agent relies on the same facts, such as prices or opening times | v0.1.0-rc.1, candidate | `RECIPES/company-knowledge-pages/RECIPE.md` | Draft only: prepare and show |
| [register-recurring-responsibility](../../recipes/register-recurring-responsibility/RECIPE.md) | A duty comes back on a schedule and must not be forgotten | v0.2.0-rc.1, candidate | `RECIPES/register-recurring-responsibility/RECIPE.md` | Draft only: prepare and show |

**Check for a newer version by hand:** open the [published release list](https://raw.githubusercontent.com/krystianzajac/business-os/main/releases.json), find this playbook's entry, take its published version (the entry's own `version` when `published` is true, otherwise `last_published.version`; an entry for a candidate keeps the last published version there), and compare it with the number in the first line of this file. If the list shows a newer one, read that version's change log, section "If you are on", before you change anything. The shared recipe `stay-current` does this check on a schedule and asks the owner before any upgrade. Nothing here installs a version by itself.

The ZIP also has `agent-runtime-upgrade`, `agent-teams`, `keep-every-promise`, `research-notebook` and `trade-secret-capture` (named by a recipe above; draft only: prepare and show) and the recipe contract, `RECIPES/recipe-contract/CONTRACT.md`, which holds the rules every recipe follows. `register-recurring-responsibility` names a Scheduler candidate and a defaults catalogue that are not published; the states that its step 6 needs are in its `templates/OCCURRENCE_RECORD.md`.

**Durable memory and resume:** keep a short memory index and resume point with the shared recipe `durable-memory-and-resume` ([`recipes/durable-memory-and-resume/`](../../recipes/durable-memory-and-resume/RECIPE.md)). Memory is a hint, never authority.

**Briefs and scoping (optional reference):** where it helps, the shared recipe `brief-and-scope` ([`recipes/brief-and-scope/`](../../recipes/brief-and-scope/RECIPE.md)) turns a commissioned request into a one-page brief, and a functional spec only where the work needs one. It adds no gate, step or requirement to this playbook and grants no authority.

**Versioning:** this playbook and the documents you build with it (SOPs, processes, policies, templates) follow one scheme, MAJOR.MINOR.PATCH, with drafts marked `-rc.N`; see the shared [versioning recipe](../../recipes/versioning/RECIPE.md) and [`core/VERSIONING.md`](https://github.com/krystianzajac/business-os/blob/main/core/VERSIONING.md).
