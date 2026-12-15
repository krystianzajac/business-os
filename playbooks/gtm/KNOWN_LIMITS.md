# Known limits

Template: KNOWN_LIMITS v2

## What this playbook does not do

Not for use on cases about the business's own people. The agents stop, apart from urgent warnings, and the business handles the matter under its own policy. [AGENTS/README.md](AGENTS/README.md) says how.

- **Not operational authority.** An adoption-ready design, not a grant of authority and not deployed infrastructure. It is a portable Markdown system, not executable agent infrastructure.
- **Not legal, tax or financial advice.** Claims, consent, channel law and jurisdiction need a qualified person.
- **Not product, fulfilment or customer care.** Operations, Quality and Customer experience own those parts.
- **No live accounts.** It holds no credentials and runs nothing by itself.

## What is not proven

- **No live use.** The methods have not been used on live work, and the playbook has not been field-tested.
- **The checks read a record.** The three offline checks and `check_preflight.py` cannot tell whether the record is true.
- **Made-up details.** The tests that run the packaged hand-off check use made-up approval details and check exact wording and qualifiers only.
- **The 76 acceptance scenarios** in [VALIDATION/ACCEPTANCE_TESTS.md](VALIDATION/ACCEPTANCE_TESTS.md) have not been run with real agents or real systems: NOT RUN. See [VALIDATION.md](VALIDATION.md).
- **Numbers.** Any suggested number is a starting point, not a measurement, and the owner decides it.

## What must be in place before live use

- A human accountable owner, a budget owner, a risk and privacy owner and an incident contact, each with a deputy, and an independent person ([AGENTS/README.md](AGENTS/README.md)).
- A real control plane for any unattended live route: an independent gateway, provider-side caps, a stop control and a watchdog ([OPERATIONS/CONTROL_PLANE.md](OPERATIONS/CONTROL_PLANE.md)). Without it, routes stay draft-only or human-executed.
- The business's own systems: CRM, claims register, suppression and consent records, finance figures.
- Qualified legal, privacy and tax advice where the routes touch them.
- A reviewer who did not write the playbook and who is independent of the team that uses it.

## Open proposals

- **Weekly retro.** The shared core rule `core/WEEKLY_RETRO.md` and the shared recipe `weekly-retro` are proposed separately and are not in this release. Until they are approved, the weekly improvement review of [OPERATIONS/QUALITY_AND_LEARNING.md](OPERATIONS/QUALITY_AND_LEARNING.md) holds as written. Owner: the maintainer of the shared rules.
- **One old link.** The shared recipe `brief-and-scope` (file `questions/OTHER_DEPARTMENTS.md`, and its copy in the Coding plugin) still links to `playbooks/gtm/TEMPLATES/RECORDS.md` and `playbooks/gtm/TEMPLATES/CAMPAIGN_BRIEF.md`, which are now in `FORMS/`. The nine department playbooks pin that recipe, so it is corrected together with those pins in the departments' next patch, not in this version. Until then those two links do not open; the files are in [FORMS/](FORMS/README.md). The repository test of links names exactly these two links as an exemption. Owner: the maintainer.
- **Recipes.** The shared recipes listed in [COOKBOOK.md](COOKBOOK.md) are drafts that nobody has checked.
