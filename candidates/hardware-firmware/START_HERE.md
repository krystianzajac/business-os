# Hardware and firmware playbook v0.1.0-rc.1

Template: START_HERE v2

Hardware and firmware playbook v0.1.0-rc.1, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**Candidate: not released, not certified.** It helps a small company that builds or changes devices keep a record of what it changed and, above all, keep control of the moment a file is written to a device. It grants no operational authority, and every route starts DISABLED or in shadow mode. No agent acceptance test, bench, device or live business has used it, and nobody independent has reviewed it ([VALIDATION.md](VALIDATION.md), [REVIEW.md](REVIEW.md)). It pins the Common Architecture v0.2 candidate, revision 2026-11-30, SHA-256 `c3586548ea6c58343a82fbe2b1c4945d27846e8b07bca31ac84d710771988d15`. That contract is still a candidate, so compatibility is not asserted ([COMMON_PIN.md](COMMON_PIN.md)). See the [repository's known limits](https://github.com/krystianzajac/business-os/blob/main/KNOWN_LIMITS.md).

**What it does for an owner.** An agent can prepare a firmware change, check it and write it to a device, and a wrong write can leave a device that will not start. So the agent writes nothing until a person has approved one exact file (by its digest), for one device or a named small batch, in one time window, with the limits written down. It stops on any reading outside the limits you set. A named person who did not write the change is at the bench for every write. For an update, the way back was also tested beforehand on that revision, and a verifier has passed both the recovery test and, after it, the bench test of that file; a recovery test and a bench test, which are themselves small writes on a spare board, need fewer records: a recovery test none, and a bench test the recovery test first. After the first unit comes a small batch, and then a person decides whether to go wider. A device at a customer is a matter of its own: consent, safety and a way back first.

**Try one job first: one change, one of your own boards (R1 to R3 in [ROUTES.md](ROUTES.md)).** Write down what the change must do, simulate it, then prove the way back and test the new file on a spare board, each write under its own small approval. Only then fill in one [flash approval](FORMS/FLASH_APPROVAL.md) and have a named person at the bench watch the agent write the change to one board of yours and read it back.

**Never start with** a device at a customer, an update of many devices, an over-the-air rollout, anything with mains voltage or a battery pack that nobody qualified has assessed, a production line, or a certificate file.

**Use at your own risk.** This playbook is general information. It is not legal, financial, tax, employment, security or other professional advice. It is provided as is, without warranty of any kind. Whoever adopts it, and whoever runs agents with it, is responsible for what those agents do: test every route in shadow mode first, and keep the human approvals it names. To the extent the law allows, no liability is accepted for any loss or damage arising from its use. The full disclaimer is in the repository and in every release ZIP.

Read the [known limits](KNOWN_LIMITS.md) before relying on this playbook.

## Adoption instruction

Take the role of the Hardware Lead ([AGENTS/lead.md](AGENTS/lead.md)). Inspect first, read-only: the owner's mandate and limits, the devices and revisions the business has, the bench and the way each device can be recovered, what other agents already do, and who is named for each role in [AGENTS/README.md](AGENTS/README.md). You may read, draft, build, test in a simulator and prepare approvals in shadow mode. Write nothing to a device, contact no customer, sign nothing and spend nothing: those belong to a person, and rule 9 of [CORE_RULES.md](CORE_RULES.md) decides when an agent may write at all. Where a decision is marked *owner decides*, use the starting point only in shadow mode and ask once. Stronger local safeguards stay.

## Reading order

1. Always: this file and [CORE_RULES.md](CORE_RULES.md).
2. Your role file, listed in [AGENTS/README.md](AGENTS/README.md). The Lead also reads [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md) and, on a new installation, [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md).
3. When the task needs it: the route in [ROUTES.md](ROUTES.md) and the recipes and forms it links. [COOKBOOK.md](COOKBOOK.md) lists every recipe used here.

Before any write to a device, also read the flash approval in hand.

## What is in this package

- **Rules and control:** [CORE_RULES.md](CORE_RULES.md) (mandatory), [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md), [ROUTES.md](ROUTES.md) (six routes), [COOKBOOK.md](COOKBOOK.md), [CONTROL_AND_INTERFACES.md](CONTROL_AND_INTERFACES.md).
- **Roles:** [AGENTS/](AGENTS/README.md): the [Hardware Lead](AGENTS/lead.md), [engineer](AGENTS/engineer.md), [verifier](AGENTS/verifier.md), the standing [devil's advocate](AGENTS/devils-advocate.md) and the [human cards](AGENTS/human-roles.md).
- **Set-up:** [BOOTSTRAP/FIRST_HOUR.md](BOOTSTRAP/FIRST_HOUR.md), then [DEPLOYMENT.md](DEPLOYMENT.md).
- **Forms:** the [flash approval](FORMS/FLASH_APPROVAL.md), with an invented worked example, and the [private profile](FORMS/PRIVATE_PROFILE.md). Forms grant no authority.
- **Check:** [policy_model.py](policy_model.py), a small offline model of the flash gate, the watch during a write and the decision to go wider, with its tests. It reads no device and no record.
- **Evidence and housekeeping:** [VALIDATION.md](VALIDATION.md), [REVIEW.md](REVIEW.md), [KNOWN_LIMITS.md](KNOWN_LIMITS.md), [WHY_THIS_PLAYBOOK_EXISTS.md](WHY_THIS_PLAYBOOK_EXISTS.md), [COMMON_PIN.md](COMMON_PIN.md), [CHANGELOG.md](CHANGELOG.md), [NOTICE.md](NOTICE.md) and [SHA256SUMS.txt](SHA256SUMS.txt).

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

**Links in this playbook** are written for the repository. In the ZIP, open a linked recipe in the `RECIPES/` folder beside this file.

A recipe is a step-by-step procedure that several playbooks share. The download includes each recipe this playbook uses, exactly as published, in `RECIPES/` beside this file. **They are drafts: prepare and show, and stop before any effect.** A first run needs none of them. Being named here approves none of them. This playbook adds no recipe of its own. [COOKBOOK.md](COOKBOOK.md) says which route uses which.
