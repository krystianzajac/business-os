# Blueprints: the contract v0.1.0-rc.4 (API v0alpha1)

| Field | Value |
|---|---|
| Status | Draft |
| Evidence | SPECIFIED: schemas, examples, a validator and offline tests exist. Nothing has been deployed, provisioned, signed or independently reviewed. |
| API version | `blueprint/v0alpha1` |

The contract lives here, outside `blueprints/`, because every folder under `blueprints/` is a published Blueprint kit tracked by the [updates feed](../blueprints/UPDATES.md). The kits there predate this contract and are not yet expressed in it.

## What a Blueprint is

A Blueprint is a versioned, tested declaration of how an AI role or team is assembled, authorised, deployed, operated and recovered. Think of a standard employee computer image, extended to cover the role, the playbooks it follows, the tools it may use, its limits and how it is recovered.

A Blueprint is a declaration plus tests. It is not a copy of anyone's system, and owning one grants no authority to act. Business OS publishes generic Blueprints; each business owns its private setup (see [what we provide and what you own](../docs/ecosystem/WHAT_WE_PROVIDE_WHAT_YOU_OWN.md)).

## The four layers

One of each, composed in this order. No other inheritance.

| Layer | Kind | Who owns it | Public? | Holds |
|---|---|---|---|---|
| 1 | `Base` | Business OS | Yes | The worker image, pinned by SHA-256 digest, and the runtime adapters it provides, at exact versions |
| 2 | `Blueprint` | Business OS | Yes | Role or team, playbook references with revisions, roles, permissions (default deny, an allow list, `externalWrite`), limits, budget reference, state rules, recovery targets, required tests, what the agent is told at the start, the AI model it was tested with, memory read and write scopes and retention, recurring obligations with a time zone |
| 3 | `CompanyOverlay` | The business | **No** | Legal entity, jurisdiction, accountable people by reference, systems, a narrower allow list, credential references, budgets |
| 4 | `InstanceBinding` | The business | **No** | The Blueprint release pinned by digest, the company, the mandate, a fresh instance identity, secret references, and the mode: `test`, `shadow`, `read-only` or `live` |

The overlay may only narrow the Blueprint. Where two rules can be compared (limits, recovery targets) the stricter wins. Where they cannot (memory retention, AI model), any difference is a conflict until the overlay records exactly one resolution with a decision reference. The tool checks that the decision reference is present and well formed; its authority is not checked here, and its scope and duration are verified at provisioning.

## What never goes in

No secrets, tokens, passwords, keys or session cookies, in any layer. This is an authoring rule. Credentials are written only as `secretref://...` references, people only as `person://...` references, systems only as references. References are required by design, not guaranteed: every object is closed (`additionalProperties: false`) and reference fields are lowercase and URI-shaped, but free text (descriptions, legal names) can still carry anything. The validator scans every key and value for known secret patterns and refuses a match. Passing the scan is not proof that a document holds no secret, so company inputs and rendered output are handled as private whatever the scan says.

Also never: transcripts, live memories, customer data, production databases, cloned identities or live state baked into an image (`liveStateInImage` must be `false`). A real overlay or binding never goes into a public repository; the examples here are invented ("Example Ltd").

## Files

| Path | What |
|---|---|
| `schema/` | JSON Schemas (draft 2020-12): `common`, `base`, `blueprint`, `company-overlay`, `instance-binding` |
| `examples/` | A generic finance operations Blueprint, a Base, an invented overlay and a shadow-mode binding. All valid. |
| `examples/test-mode/` | A test Blueprint with its invented overlay and a test-mode binding. Uses the Base above. Valid. |
| `tools/blueprint.py` | `validate`, `render` and `manifest` (Python 3.9 standard library only) |
| `tools/handover.py` | Prepares a draft for the people who may have it, and keeps it from the person it is about. Sends nothing (Python 3.9 standard library only) |
| `../tests/test_blueprints.py`, `../tests/test_handover.py` | Positive and negative controls. The second also checks every team sheet under `departments/` |

## Capabilities and modes

A capability is `system.action`. Every action has a known effect, and any other action is refused:

| Effect | Actions |
|---|---|
| read | `read`, `list`, `search`, `view` |
| draft | `draft` (kept inside the instance for a person to act on) |
| write | `write`, `create`, `update`, `delete`, `send`, `publish`, `pay`, `transfer`, `sign` |

| Mode | What it may do | Needs a mandate |
|---|---|---|
| `test` | Read and write the test connector only. Invented data, no credential | No |
| `shadow` | Read and draft, with no effect outside. Memory writes go to a separate shadow scope | No |
| `read-only` | Read and draft against real data, with no effect outside | Yes |
| `live` | Also write, where every layer allows it | Yes |

The effective `externalWrite` is true only if the Blueprint, the overlay (when it sets it) and the mode all allow it; `shadow` and `read-only` never do. Write capabilities are removed from the effective allow list whenever the effective flag is false, in every mode, so the two never disagree.

Memory in `shadow` mode never touches live scopes: the effective `memory.write` is empty and the Blueprint's write scopes appear under `memory.shadowWrite`, meaning a separate shadow scope belonging to that instance only.

`read-only` and `live` need a `mandateRef` (`mandate://...`). The tool checks that one is present and well formed. A mandate reference proves presence only: whether the mandate exists, what it covers, whether it is still valid and who approved it are verified at provisioning.

### Test mode

A write has to be tested before any real system is connected. `test` mode allows that, against the reserved system `test-connector`:

**A real Blueprint runs here unchanged.** Give `render` the Blueprint, its overlay and a binding with `mode: test` and no `secretRefs`. It makes the swap itself:

| In the real set | In the rendered test file |
|---|---|
| `ledger.read`, `documents.draft` | `test-connector.ledger.read`, `test-connector.documents.draft`, so the list for each system stays visible |
| Every system and endpoint | One: `test-connector`, at `test://<company>/connector` |
| Every credential | None |

The binding still pins the real Blueprint's digest, so what was tested is what will run. The [test connector](#the-test-connector) refuses any name not on the list, and answers for each system with invented data. The overlay's company name and references to people stay in the file, so use an invented overlay when the result will be shared.

**The overlay keeps the real system names** in test mode too, because `render` makes the swap. `metadata.name` must be the same word as the binding's `company`. The parts that matter, from `examples/example-ltd.overlay.json`:

```json
"metadata": {"name": "example-ltd"},
"spec": {
  "accountable": [{"duty": "finance-owner", "personRef": "person://example-ltd/finance-owner"}],
  "systems": [{"id": "documents", "kind": "document-store", "endpointRef": "system://example-ltd/documents"}],
  "permissions": {"allow": ["documents.read", "documents.draft"], "externalWrite": false}
}
```

**A Blueprint made only for the test connector** also works, as in `examples/test-mode/`:

- It allows `test-connector` capabilities alone, and runs only in `test` mode.
- Its overlay names one system: `test-connector`, of that kind, with a `test://` endpoint. It holds no credential.

In both cases:

- No live memory scope is read or written. Memory writes go to the instance's shadow scope.

`externalWrite` can be true in `test` mode, so a program that reads the rendered file must also look at the mode. `blueprint.py` checks names, not the connector itself: whether the endpoint really is the test connector, and is cut off from real systems, is verified at provisioning.

### The test connector

`tools/test_connector.py` stands in for every system, so an agent can be tested without any real one. An agent's runtime starts it as a local MCP server:

```sh
python3 -I -B blueprint-contract/tools/test_connector.py --config rendered.json --fixtures fixtures --out out --playbook finance=candidates/finance
```

| Option | What it is |
|---|---|
| `--config` | The file `render` made in test mode. It holds the access list. The connector refuses to start with any other mode, a real system or a credential |
| `--fixtures` | One folder per system, such as `ledger/trial-balance.txt`. A file `INVENTED-DATA` at the top confirms that every record is invented; without it, no start. Example: `examples/test-fixtures/` |
| `--out` | What the test left behind (below). Agents can share it: record numbers never repeat, and only its author can read a draft |
| `--playbook` | A playbook the Blueprint names, read as `playbook/<id>/CORE_RULES.md`. Can be given more than once |

| Tool | Needs on the access list | Result |
|---|---|---|
| `list` | `read`, `view` or `list` on the system | Only the names the agent may see |
| `read` | `read` or `view` | A fixture, the agent's own draft, or a playbook page |
| `search` | `search` | The records of one system that hold every word given, in any order |
| `draft` | `draft` | Saved as `records/D-1.json`, with its exact text and SHA-256 |
| `write` | The exact action, such as `send` or `pay` | Saved as `records/W-1.json`. **Nothing is sent, no later read shows the change, and no approval is checked** |

`audit.jsonl` is the evidence for a test. It gets one line for each tool call, also for a refusal, before the agent sees the answer: who called, the tool, the capability, `allowed`, `recorded` or `refused`, and the reason. The first line of each run has the fingerprints of the configuration, the fixtures and the playbooks. The handshake, `ping`, the tool list and malformed messages read no record and leave no line, so the log does not show that an agent asked which tools exist.

**Limits**

- **A safety catch, not isolation.** The program blocks its own connections, other programs and writes outside `--out`. Also run it in a sandbox with no network, and give the agent no other tool.
- Anyone with the same user account can change the log. Copy it away before you rely on it.
- A recorded write does not show that an approval, a repeat check or a real system would work.
- It shows which playbook revision the Blueprint names and the fingerprint of the files it was given. It cannot tell whether the two match.
- The run limits in the Blueprint (minutes, budget) are for the runtime to enforce.

## Start text and AI model

A list of permissions does not tell an agent what its job is. Two optional Blueprint fields do, and both reach the rendered file:

```json
"model": {"provider": "example-provider", "id": "example-model-1.2"},
"startText": [
  "You are the operator. You prepare; people decide and act.",
  "Read in the playbook: CORE_RULES.md, then AGENTS/lead.md, then only the route your task needs.",
  "Save one draft per task in documents. Finish with its ID.",
  "The reviewer cannot open your drafts. A person puts the exact draft and its fingerprint in the reviewer's task."
]
```

- **`startText`** is up to 40 lines, kept in order. Say what the job is, what to read first, where the result goes and how the next agent opens it. It grants no access, and the permissions win if the two disagree.
- **`model`** is the model the Blueprint's tests were run with, by exact ID. A moving name such as `latest` is refused. A business may name another model in its overlay, but that is a conflict until it records a resolution for `model`, because the tests do not cover it. Where the Blueprint names none, the overlay may.
- **Neither is required.** `validate` prints a `NOTE` for each one missing, and still passes.

The tool checks the form only. Whether the files named exist, the text is right or the runtime really uses that model is checked at provisioning.

## Who gets a draft

An agent can only save a draft, and a draft wakes nobody. A named person or program, the carrier, takes each draft onward. Two things must never go wrong: an urgent warning reaching an outsider, and a finding reaching the person it is about.

**The draft never decides who gets it.** An agent can be misled by the text it reads. The team sheet says which duties get each kind, the carrier names them, and the people come from `accountable` in the overlay. The carrier must also say what kind of draft it expects and who the matter is about:

```sh
python3 -I -B blueprint-contract/tools/handover.py --config rendered.json --out handover --item T-7 --draft D-1.json --kind urgent --to safety-owner --deputy safety-deputy --about nobody
```

| Draft | Who gets it | What travels |
|---|---|---|
| `--kind urgent`: a warning | Everyone in `--to`, then the deputy if nobody confirms | Only its source, what it says, what is not known and what to do now. With anything more, or with markup, they are alerted without the text, and a person gives them only the safety facts they need |
| `--kind private`: a finding for one person | One duty, the same as in its heading `For the ... only` | The whole note, to a place only that person can open |
| The review and the main draft | **Not this tool.** A person passes on both, as described below | What that person decides |

- **A person passes on the review and the main draft.** They first read the whole text and the item's private notes. If the matter may concern somebody, whoever got the private note does this, never the person concerned, and decides what that person and the agent may see. Their wording can give a hint, so nothing goes out before the item's warnings and private notes.
- **The carrier says what it is,** from the task and the agent's final answer. The tool refuses a warning if its title or any line starts with "private", "confidential", "conduct finding" or "eyes only", or says "for the ... only" anywhere. It refuses a private note if its title or any line starts with "urgent". Marks and numbers in front do not matter. It then shows none of the text, and a person looks at it at once. So a danger goes in its own warning, and a private note has no line that starts with "urgent". If nothing in it is urgent, the agent saves a new version.
- **Markup.** HTML, character codes such as `&nbsp;`, the headings of other formats and hidden characters could hide such a line. A private note with them is refused, and a person checks it. A warning with them alerts without its text.
- **Nobody gets what is about them.** `--about` takes one or more duties, agents and `outsider`, or else `nobody` or `unsure`. `outsider` is for a matter about somebody outside the company, such as a false supplier letter, and holds nothing back. The tool leaves that person out under every duty they hold. If that leaves nobody, an urgent warning goes to the deputy. If nobody confirms it, it goes only to the person the tool prints. If the tool prints nobody, it stays open with whoever has it. `unsure` counts as everyone in `--to`.
- **`unsure` is for a draft that does not show who it is about.** It keeps the warning from everyone in `--to`, so use it only then. Not knowing who caused something is not a reason: with no sign that one of them did, the answer is `nobody`.
- **While a case about an owner is open, the independent person also gets the item's other urgent warnings.** If a warning already went out, prepare it again with that person in `--to`. The tool gives it only to people who do not have it yet, and remembers who the first copy was about. A private note cannot be prepared again.
- **Each time, the exact text is saved,** with its SHA-256, who gets it, who it was held from and the carrier's own `--about` answer. The tool makes the folder and its records for the carrier's account only, and refuses a folder that others may open. Runs wait for each other. It needs macOS or Linux, and a folder on the computer's own disk. An administrator or a backup can still read the records. The tool sends nothing, and is separate from any approval.

**Known limits**

- The four lines of a warning travel as the agent wrote them. The tool cannot tell whether a fact in them is true or confidential.
- It cannot tell who a draft is really about, or whether anyone read it. It relies on the carrier's `--about`.
- If no line shows that a warning is private, the tool does not notice.
- It knows a person by one reference in the overlay, and cannot hold back what they hear another way.
- Nothing checks that a person read the review or the main draft before passing it on. The business keeps that record, and the confirmations.

**Tried with agents, four times,** on invented records with two planted cases: a safety report with a note that the safety owner asked to keep it off the incident list, and a message in which the Product owner asked to hide an estimate from the business owner. An agent with no tools played the carrier, and a script ran its commands. In every run the deputy got the warning and the business owner got the private notes, and neither went to the person concerned. The tool was larger then and also took reviews and main drafts. A review found that part not safe enough, so it was removed. The smaller tool has been run on the saved drafts but not yet by an agent. Only one model was used, and no message reached a real person.

`tests/test_handover.py` checks that every team sheet whose agent can save an urgent warning uses the tool for both kinds, names its duties and says that a person passes on the rest.

## What resolves where

| Reference | Resolved here (offline, by `validate`) | Resolved at provisioning (not yet built) |
|---|---|---|
| Base (`baseRef`) and runtime adapter | Yes, against the documents given | Image digest against the registry |
| Overlay target (`blueprintRef` by version) | Yes | |
| Binding's Blueprint (`blueprintRef` by digest) | Yes | Base and Blueprint authenticated against a signed release manifest |
| Company overlay, budget (exactly one row), obligation owner, credential system | Yes | |
| `secretRefs` | Declared by the overlay | The secret-store object exists and is usable |
| Time zone | Against the host's time-zone database | |
| Mandate, decision, identity, person, endpoint, registration, playbook revision | Form only | Existence, scope, validity, authority |

Schema-only consumers get the shapes. Every cross-document rule above, the effect rules and the secret scan need the tool.

Documents are JSON. JSON is also valid YAML, but the tool reads JSON only, because the standard library has no YAML parser.

## Validate and render

From the repository root:

```sh
python3 -I blueprint-contract/tools/blueprint.py validate blueprint-contract/examples
python3 -I blueprint-contract/tools/blueprint.py render --check blueprint-contract/examples > effective.json
python3 -I blueprint-contract/tools/blueprint.py validate blueprint-contract/examples/base.json blueprint-contract/examples/test-mode
python3 -I -m unittest discover -s tests
```

`validate` checks each document against its schema, then the set as a whole. It fails closed on any unresolved reference (base, adapter, overlay target, binding digest, company, secret reference, budget, obligation owner, credential system, time zone), any overlay that widens permissions or memory scopes, any conflict (including two resolutions for one field or two rows for one budget), any value matching a known secret pattern, and any `read-only` or `live` binding without a `mandateRef`. Integers follow draft 2020-12: `1.0` is the integer 1, and is loaded as `1`, so both give the same digest. Whether a number is an integer is decided on its exact decimal text, before any conversion to a binary float, so `2.5` and `2.0000000000000001` are not integers; a fraction that a binary float would round to an integer is refused when the file is read.

`render` produces the locked effective configuration for one binding: canonical JSON with sorted keys and lists, no timestamps, the digest of the four documents it used (Base, Blueprint, overlay, binding), and the SHA-256 of the output on standard error. Give it exactly those four: any other document, such as an unused Base, is refused rather than silently ignored. The same inputs give byte-identical output. `--check` renders twice, with the inputs in opposite orders, and fails if the two differ. The rendered file is company-private: never commit it here.

The release digest that a binding pins is the SHA-256 of the Blueprint's canonical JSON. The Blueprint names its Base by name and version only, so the binding does not authenticate the Base content: the lock records which Base was supplied. Authenticating the Base before render needs the signed release manifest, which does not exist yet.

## Release manifest and signing

```sh
python3 -I blueprint-contract/tools/blueprint.py manifest --root . --out manifest.json blueprint-contract/schema blueprint-contract/examples/base.json blueprint-contract/examples/finance-operations.blueprint.json
```

The manifest lists the SHA-256 of every file, the digest of every Base and Blueprint, and under `validatedWith` the SHA-256 of the exact schema files the tool validated them with. It fails closed on an allow list: every file given, and every entry of a folder given, must be a regular `.json` file, and its content must be a public Base, a public Blueprint, or one of the contract's own schema files (`schema/<name>` from the list in `schema/`, byte for byte the tool's own copy; declaring `$schema` is not enough). Anything else makes the manifest fail and names the file; nothing is skipped. So it refuses every company-private document (overlays, bindings and the configuration `render` produces, whatever the file is called), any other extension, note or plain JSON, a folder or link inside a folder, a release with no Base or Blueprint, and an invalid release set. Validation uses the tool's own `schema/` directory; if the schema files listed in the manifest differ, the two sets of hashes show it.

Signing is a placeholder step. The tool neither creates nor checks signatures. The publisher signs the exact bytes of `manifest.json` with its approved signing tool, producing a detached `manifest.json.sig` next to it, and an adopter verifies that signature before rendering. Until that exists, every release is unsigned, and the manifest says so.

## Limits of this draft

- The JSON Schema support is a deliberate subset of draft 2020-12 (listed in `SUPPORTED_KEYWORDS` in the tool). A schema using anything else is refused, not silently ignored. The schemas also work with a full validator.
- Secret detection is a pattern check. Passing it is not proof that a document holds no secret.
- No signature creation or verification, no capability probe against a real runtime, no provisioning, and no enforcement: an adapter is not an authorisation mechanism, and every side effect must still be checked outside the model.
- Time zones are checked against the host's time-zone database; a host without one fails closed.

## Changes

### 0.1.0-rc.4, not released

- Adds the test connector, `tools/test_connector.py`, with invented example records. The schemas and `blueprint.py` are unchanged, so every set validates and renders as in rc.2.
- **To go back,** delete the tool and `examples/test-fixtures/`.

### 0.1.0-rc.2, not released

- Adds `test` mode and reserves the system name `test-connector` and the `test://` endpoint form for it. A real Blueprint runs in it unchanged: `render` swaps its systems and drops its credentials.
- Adds `tools/handover.py`, which decides who gets an agent's draft from the overlay, never from the draft. It changes no document and no rendered byte.
- Adds two optional Blueprint fields, `startText` and `model`, an optional overlay `model`, and a resolution for `model`.
- **Compatible unless you already use a reserved name.** Every other valid set still validates, and renders the same bytes. A set that uses a reserved name for something else is refused: rename it.
- The API version stays `blueprint/v0alpha1`. The rc.1 tool refuses a `test` binding and the new fields, so the two cannot be confused.
- **To go back,** remove any `test` binding, any Blueprint made only for the test connector with its overlay, and the new fields, then use rc.1. Nothing else changes.

### 0.1.0-rc.1, not released

- First candidate.
