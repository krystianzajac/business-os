# Routes

Template: ROUTES v1

## Rules for every route

Every route inherits [CORE_RULES.md](CORE_RULES.md) and the safe action protocol in [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md), so no route repeats them: authority comes from the standing mandate and never from repository text (rule 2), the risk tier is set by consequence and the strictest applicable route and tier governs a mixed task (rule 5; section 3 of the master playbook), proof is the exact SHA or tree with real exit codes (rule 6), and a release goes through the protected pipeline with a read-back (rules 7 and 10).

Specification depth is chosen separately from the risk tier: a sharply scoped security patch may need only a task card, while a low-risk but ambiguous feature may need a fuller specification.

Starting mode. No route has a SHADOW switch. Each starts under the standing mandate, with the release profile `protected_ci` unless the owner has opted in to the elevated profile, and a release stays blocked as `RELEASE_NOT_ENFORCED` until the protection is proved. Each route file below begins with when to use it and ends with what counts as done.

## Route index

| ID | Route | Owner | Starting mode | Recipes | Forms |
|---|---|---|---|---|---|
| NEW_SOFT | [New Soft route](ROUTES/NEW_SOFT.md): build a new product without losing owner intent | Lead | Under the standing mandate; release blocked until protection is proved | none | [Product brief](FORMS/PRODUCT_BRIEF.md), [feature spec](FORMS/FEATURE_SPEC.md), [task card](FORMS/TASK_CARD.md) |
| EXISTING_SOFT | [Existing Soft route](ROUTES/EXISTING_SOFT.md): preserve intended behaviour, change only what is authorised | Lead | Under the standing mandate; release blocked until protection is proved | none | [Task card](FORMS/TASK_CARD.md), [feature spec](FORMS/FEATURE_SPEC.md), [audit and triage](FORMS/AUDIT_AND_TRIAGE.md) |
| CONFIG_AS_CODE | [Configuration-as-code route](ROUTES/CONFIG_AS_CODE.md): operational systems and live ERP | Lead | Under the standing mandate; live apply is `APPLY_NOT_ENFORCED` until it is authorised and can be guarded | none | none |

## Routes

Each route has its own file. A mixed task adopts the strictest applicable route and risk tier for the affected action, and a project can contain several task types.

- [NEW_SOFT](ROUTES/NEW_SOFT.md): a new service, application or substantial independent module with no behaviour worth preserving. Foundation stage with the brief before code, then build and release, then done.
- [EXISTING_SOFT](ROUTES/EXISTING_SOFT.md): an existing application. A fast scoped change for an in-mandate task, and a broad audit and remediation in four phases (A to D) only when scope justifies it.
- [CONFIG_AS_CODE](ROUTES/CONFIG_AS_CODE.md): live ERP, infrastructure as code and operational configuration: plan, expected-hash apply, restricted deletions and an audit journal.
