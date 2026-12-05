# Blueprints: the contract (v0alpha1)

| Field | Value |
|---|---|
| Status | Draft |
| Evidence | SPECIFIED: schemas, examples, a validator and offline tests exist. Nothing has been deployed, provisioned, signed or independently reviewed. |
| API version | `blueprint/v0alpha1` |

The contract lives here, outside `blueprints/`, because every folder under `blueprints/` is a published Blueprint kit tracked by the [updates feed](../blueprints/UPDATES.md). The kits there predate this contract and are not yet expressed in it.

## What a Blueprint is

A Blueprint is a versioned, tested declaration of how an AI role or team is assembled, authorised, deployed, operated and recovered. Think of a standard employee computer image, extended to cover the role, the playbooks it follows, the tools it may use, its limits and how it is recovered.

A Blueprint is a declaration plus tests. It is not a copy of anyone's system, and owning one grants no authority to act. Business OS publishes generic Blueprints; each business owns its private setup (see [what we provide and what you own](../docs/ecosystem/WHAT_WE_PROVIDE_WHAT_YOU_OWN.md) once that page is merged).

## The four layers

One of each, composed in this order. No other inheritance.

| Layer | Kind | Who owns it | Public? | Holds |
|---|---|---|---|---|
| 1 | `Base` | Business OS | Yes | The worker image, pinned by SHA-256 digest, and the runtime adapters it provides, at exact versions |
| 2 | `Blueprint` | Business OS | Yes | Role or team, playbook references with revisions, roles, permissions (default deny, an allow list, `externalWrite`), limits, budget reference, state rules, recovery targets, required tests, memory read and write scopes and retention, recurring obligations with a time zone |
| 3 | `CompanyOverlay` | The business | **No** | Legal entity, jurisdiction, accountable people by reference, systems, a narrower allow list, credential references, budgets |
| 4 | `InstanceBinding` | The business | **No** | The Blueprint release pinned by digest, the company, the mandate, a fresh instance identity, secret references, and the mode: `shadow`, `read-only` or `live` |

The overlay may only narrow the Blueprint. Where two rules can be compared (limits, recovery targets) the stricter wins. Where they cannot (memory retention), a difference is a conflict until the overlay records a resolution with a decision reference.

## What never goes in

No secrets, tokens, passwords, keys or session cookies, in any layer. Credentials appear only as `secretref://...` references, people only as `person://...` references, systems only as references. The schemas make a secret value impossible to express: every field is closed (`additionalProperties: false`), references are lowercase and URI-shaped, and the validator also refuses any key or value anywhere that looks like a secret.

Also never: transcripts, live memories, customer data, production databases, cloned identities or live state baked into an image (`liveStateInImage` must be `false`). A real overlay or binding never goes into a public repository; the examples here are invented ("Example Ltd").

## Files

| Path | What |
|---|---|
| `schema/` | JSON Schemas (draft 2020-12): `common`, `base`, `blueprint`, `company-overlay`, `instance-binding` |
| `examples/` | A generic finance operations Blueprint, a Base, an invented overlay and a shadow-mode binding. All valid. |
| `tools/blueprint.py` | `validate`, `render` and `manifest` (Python 3.9 standard library only) |
| `../tests/test_blueprints.py` | Positive and negative controls |

Documents are JSON. JSON is also valid YAML, but the tool reads JSON only, because the standard library has no YAML parser.

## Validate and render

From the repository root:

```sh
python3 -I blueprint-contract/tools/blueprint.py validate blueprint-contract/examples
python3 -I blueprint-contract/tools/blueprint.py render --check blueprint-contract/examples > effective.json
python3 -I -m unittest discover -s tests
```

`validate` checks each document against its schema, then the set as a whole. It fails closed on any unresolved reference (base, adapter, overlay target, binding digest, company, secret reference, budget, obligation owner, credential system, time zone), any overlay that widens permissions or memory scopes, any conflict, any secret-looking value, and any `read-only` or `live` binding without a `mandateRef`. Mandate, identity, playbook and endpoint references are checked for form only: they resolve at provisioning, which this contract does not yet do.

`render` produces the locked effective configuration for one binding: canonical JSON with sorted keys and lists, no timestamps, the digest of every input, and the SHA-256 of the output on standard error. The same inputs give byte-identical output. `--check` renders twice, with the inputs in opposite orders, and fails if the two differ. In `shadow` and `read-only` modes write capabilities are dropped and `externalWrite` is false. The rendered file is company-private: never commit it here.

The release digest that a binding pins is the SHA-256 of the Blueprint's canonical JSON.

## Release manifest and signing

```sh
python3 -I blueprint-contract/tools/blueprint.py manifest --root . --out manifest.json blueprint-contract/schema blueprint-contract/examples/base.json blueprint-contract/examples/finance-operations.blueprint.json
```

The manifest lists the SHA-256 of every file and the digest of every Base and Blueprint. It refuses overlays and bindings (private documents never go into a release) and refuses an invalid release set.

Signing is a placeholder step. The tool neither creates nor checks signatures. The publisher signs the exact bytes of `manifest.json` with its approved signing tool, producing a detached `manifest.json.sig` next to it, and an adopter verifies that signature before rendering. Until that exists, every release is unsigned, and the manifest says so.

## Limits of this draft

- The JSON Schema support is a deliberate subset of draft 2020-12 (listed in `SUPPORTED_KEYWORDS` in the tool). A schema using anything else is refused, not silently ignored. The schemas also work with a full validator.
- Secret detection is a pattern check. Passing it is not proof that a document holds no secret.
- No signature creation or verification, no capability probe against a real runtime, no provisioning, and no enforcement: an adapter is not an authorisation mechanism, and every side effect must still be checked outside the model.
- Time zones are checked against the host's time-zone database; a host without one fails closed.
