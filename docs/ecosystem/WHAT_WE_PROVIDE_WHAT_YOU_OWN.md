# What Business OS provides, and what each business owns

One line decides everything: **Business OS ships reusable, generic material. Each business owns its own setup, data and decisions.** We give you the parts and the instructions. We never run, read or change your deployment.

## What is usable today

Available now: the [Coding v6.11](https://github.com/krystianzajac/business-os/releases/tag/coding-v6.11) playbook and the [design kit v1.0](https://github.com/krystianzajac/business-os/releases/tag/design-kit-v1.0) (released 5 December 2026), the [GTM v1.3.0](https://github.com/krystianzajac/business-os/releases/tag/gtm-v1.3.0) playbook (released 13 December 2026), the shared recipes (all draft-only until independently checked), the Connect v0.1 message tools and the Mission Control dashboard and Agent Chat code. In development, not yet released: Blueprints, the message service contract, the qualification test suite and the engine and memory evaluations as a maintained set. The table below describes what each kind of material is for, whatever its current status.

## The line

| Business OS provides (public, generic, versioned) | Each business owns (private, specific, live) |
|---|---|
| **Playbooks**: how a function runs | Its mandate, mission, values and risk appetite |
| **Recipes**: one repeatable procedure each | Its own procedures, where stricter, which always win |
| **Blueprints**: a department ready to deploy (roles, playbooks, recipes, schedules, memory requirements, acceptance tests) | The private overlay: legal entity, jurisdiction, named people, real systems, permissions, credential references, budgets |
| **Templates**: business profile, authority matrix, records, lesson and decision registers, all blank and disabled by default | The completed templates, filled in and signed off by its own people |
| **Scripts and tools**: installers, validators, the Connect message tools, the Mission Control dashboard and Agent Chat code | Running them: its hosts, accounts, keys, databases, backups and monitoring |
| **Contracts**: the message format, identity directory format, memory record format and the message service API | Its directory entries, its messages, and who may talk to whom |
| **Qualification tests**: the gates every deployment must pass (no cross-scope access, no unauthorised action, no silent lost commitment, coherent recovery) | Running the tests on its own deployment, and keeping the evidence |
| **Engine and memory evaluations**: which agent engines and memory services pass our tests, and how | Choosing its engine, models and providers, and paying for them |
| **Reference deployments**: worked examples, clearly labelled, with invented data | Its live deployment state: identities, sessions, tasks, schedules, memories, receipts and audit trail |

## Rules that keep the line clean

1. **Nothing private comes upstream by default.** A business may contribute lessons or improvements, but only as generic material, cleaned by the contributor before it is sent, privately or publicly. Names, customers, figures and findings never enter the public repositories.
2. **We never interfere with a live setup.** Business OS maintainers and agents do not log in to, read, change or "fix" a business's deployment, memory or records. Help is given as updated public material, which the business chooses to adopt.
3. **Updates are offered, never pushed.** A new Playbook, Recipe or Blueprint version is a release a business can adopt, pin, test and roll back. Nothing upgrades itself.
4. **Templates never carry live data.** A Blueprint is a declaration plus tests, not a copy of anyone's system. It contains no secrets, tokens, identity keys, transcripts, customer data or production databases.
5. **Stronger local controls win.** If a business's own rule is stricter than ours, its rule applies.
6. **Each business is its own trust boundary.** Separate businesses never share credentials, memory, work queues or tool permissions, even when the same people or the same hardware are involved.
7. **Memory belongs to the business.** Business OS defines the memory record format and export rules. The memories themselves stay in the business's own systems. Moving them to another engine counts as possible only once an export and restore has been demonstrated for that engine.
8. **Authority stays with the business's people.** Nothing Business OS ships grants permission to spend, publish, sign, contact customers or change access.

## How a business adopts something

1. Pick a Playbook, Recipe or Blueprint and pin its version.
2. Fill in the private overlay and templates in your own workspace.
3. Deploy with the scripts on your own infrastructure and engine.
4. Run the qualification tests and keep the evidence.
5. Go live under your own authority. Adopt later versions when you choose.

## How a business contributes back

Clean your material first: no names, customers, figures, findings or secrets. Then send it privately, where it gets a second check before publication, or open an issue or pull request with generic material only (see [CONTRIBUTING.md](../../CONTRIBUTING.md)). The original stays yours.
