# Known limits

Template: KNOWN_LIMITS v2

## What this playbook does not do

Not for use on cases about the business's own people. The agents stop, apart from urgent warnings, and the business handles the matter under its own policy. [AGENTS/README.md](AGENTS/README.md) says how.

- **Not operational authority.** An adoption-ready design, not a grant of authority and not deployed infrastructure. It is a portable Markdown system, not executable agent infrastructure.
- **Not legal, tax or financial advice.** Claims, consent, channel law and jurisdiction need a qualified person.
- **Not product, fulfilment or customer care.** Operations, Quality and Customer experience own those parts.
- **No live accounts.** It holds no credentials and runs nothing by itself.

## What is not proven

Where this playbook lists a check as "Not run", there is no recorded result for that check on this version. It does not mean that nobody uses the playbooks.

- **The checks read a record.** The three offline checks and `check_preflight.py` cannot tell whether the record is true.
- **Made-up details.** The tests that run the packaged hand-off check use made-up approval details and check exact wording and qualifiers only.
- **The 82 acceptance scenarios** in [VALIDATION/ACCEPTANCE_TESTS.md](VALIDATION/ACCEPTANCE_TESTS.md) have not been run with real agents or real systems: NOT RUN. See [VALIDATION.md](VALIDATION.md).
- **Numbers.** Any suggested number is a starting point, not a measurement, and the owner decides it.

## What must be in place before live use

- A human accountable owner, a budget owner, a risk and privacy owner and an incident contact, each with a deputy, and an independent person ([AGENTS/README.md](AGENTS/README.md)).
- A real control plane for any unattended live route: an independent gateway, provider-side caps, a stop control and a watchdog ([OPERATIONS/CONTROL_PLANE.md](OPERATIONS/CONTROL_PLANE.md)). Without it, routes stay draft-only or human-executed.
- The business's own systems: CRM, claims register, suppression and consent records, finance figures.
- Qualified legal, privacy and tax advice where the routes touch them.
- A reviewer who did not write the playbook and who is independent of the team that uses it.

## Open proposals

- **Weekly retro.** The shared recipe `weekly-retro` and its check are specified and tested offline only. The weekly improvement review of [OPERATIONS/QUALITY_AND_LEARNING.md](OPERATIONS/QUALITY_AND_LEARNING.md) follows the recipe. Owner: the maintainer of the shared recipes.
- **Recipes.** The shared recipes listed in [COOKBOOK.md](COOKBOOK.md) are drafts that nobody has checked.
