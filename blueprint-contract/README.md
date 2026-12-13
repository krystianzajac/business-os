# Blueprints: the contract v0.1.0-rc.2 (API v0alpha1)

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

The binding still pins the real Blueprint's digest, so what was tested is what will run. The test connector must refuse any name not on the list, and answer for each system with invented data. The overlay's company name and references to people stay in the file, so use an invented overlay when the result will be shared.

**A Blueprint made only for the test connector** also works, as in `examples/test-mode/`:

- It allows `test-connector` capabilities alone, and runs only in `test` mode.
- Its overlay names one system: `test-connector`, of that kind, with a `test://` endpoint. It holds no credential.

In both cases:

- No live memory scope is read or written. Memory writes go to the instance's shadow scope.

`externalWrite` can be true in `test` mode, so a program that reads the rendered file must also look at the mode. The tool checks names, not the connector itself: whether the endpoint really is the test connector, and is cut off from real systems, is verified at provisioning.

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

| `--kind` | Who gets it | What travels |
|---|---|---|
| `urgent`: a warning | Everyone in `--to`, then the deputy if nobody confirms | Only its source, what it says, what is not known and what to do now. With anything more, they are alerted without the text, and a person gives them only the safety facts they need |
| `private`: a finding for one person | One duty, the same as in its heading `For the ... only` | The whole note, to a place only that person can open |
| `review` | Everyone in `--to`, which may include the agent whose draft was checked | The whole review |
| `work`: the draft that was reviewed | Everyone in `--to` | The whole draft |

- **The carrier says what it is,** from the task and the agent's final answer. If the title, the first line or any later heading says something else, the tool refuses and shows none of the text. A person then looks at it at once. These count as headings: a `#` heading, a line in bold or capitals, an underlined line, and any other line of at most 120 characters that does not end like a sentence or a table row. The tool does not read HTML, character codes such as `&nbsp;`, the headings of other formats or hidden characters. It refuses a review, a private note or a main draft that has them, and a person checks it. A warning that has them still alerts, without its text. **After such a refusal,** a person reads the draft. If nothing in it is urgent or private, the agent saves a new version without that heading, and the carrier passes that on. A heading can be missing or wrong, so it never makes a draft less private. So an agent keeps the two apart: a danger goes in its own warning, and a private note never has "urgent" in its title or first line.

- **Nobody gets what is about them.** `--about` takes one or more duties, agents and `outsider`, or else `nobody` or `unsure`. `outsider` is for a matter about somebody outside the company, such as a false supplier letter, and holds nothing back. The tool leaves that person out under every duty they hold. If that leaves nobody, an urgent warning goes to the deputy. If nobody confirms it, it goes only to the person the tool prints. If the tool prints nobody, it stays open with whoever has it. `unsure` counts as everyone in `--to`.
- **`unsure` is for a draft that does not show who it is about.** It keeps the warning from everyone in `--to`, so use it only then. Not knowing who caused something is not a reason: with no sign that one of them did, the answer is `nobody`.
- **While a case about an owner is open, the independent person also gets the item's other urgent warnings.** Otherwise, a correct warning could go only to the person who wants it missed. If a warning already went out, prepare it again with that person in `--to`. The tool gives it only to people who do not have it yet, and remembers who the first copy was about. The work and the review can be prepared again in the same way; a private note cannot.
- **A finding holds the review and the work back too.** Their wording can give a hint. Whoever an earlier private note or warning on the same item was about gets neither, whatever the carrier says. As soon as the item may concern any person, the tool asks for `--decider`, and both go to that person only: normally whoever got the private note. They, never the one concerned, decide what may be released and make any decision that cannot wait.
- **Order:** urgent warnings, then private notes, then the hold decision, then the review and the work. An urgent warning never waits for anything. The tool refuses the review and the work until the private notes are prepared and the decision is recorded, even if it is that nobody is concerned:

  ```sh
  handover.py --config rendered.json --out handover --item T-7 --hold nobody
  handover.py --config rendered.json --out handover --item T-7 --hold safety-deputy --decider business-owner
  ```

  After each later warning or private note, the tool asks for the decision again. A later decision can add people and never removes one. If `--about` on the review or the work names somebody new, the tool asks for a new decision first.
- **`--decider` names one independent person.** It is optional only if nobody, an agent or an outsider is concerned. From then on, only that person gets the work and the review, even when the matter is about somebody else, such as a deputy. When that person has decided in writing to release one exact draft, the carrier prepares it again for the others with `--released-by`. The tool cannot check that the decision exists. It refuses a release to a person named in any `--about` or `--hold` of the item, under any duty they hold; the decider deals with that person directly. **An agent is a deliberate exception:** it can get a release, because it needs the review to correct its own draft, and it is not a person whose privacy the hold protects.
- **A private note about an agent only** is the ordinary case. The owner is not concerned, and the agent still needs the review to correct its draft. Record `--hold nobody` and prepare the owner's copies first, because a decider keeps them from the owner too. Then record `--hold nobody --decider DUTY`, prepare the review for that person and, once they agree in writing, prepare it for the agent with `--released-by DUTY`.
- **Each time, the exact text is saved,** with its SHA-256, who gets it, who it was held from and the carrier's own `--about` answer, so that a person or a test can see how often it was `unsure`. The tool makes the folder and its records for the carrier's account only, and refuses a folder that others may open. It checks this on macOS and Linux, and does not run on Windows. An administrator or a backup can still read them. Runs wait for each other, so no run decides on records that another is changing. This needs a folder on the computer's own disk, not a shared one. The tool sends nothing, and is separate from any approval.

**Known limit: the main draft can still give the secret away. Only a person reading the whole draft catches it.** The hold works only if an agent saved a private note, or the carrier named the person in `--about` or `--hold`.

**Known limit: a wrongly named person cannot be un-named.** The tool keeps holding the item back from them. The decider handles it with them directly.

The tool cannot tell whether a fact is true or confidential, who a draft is really about, or whether anyone read it. It knows a person by one reference in the overlay, and it cannot hold back what they hear another way. The business keeps the confirmations.

**Tried with agents, four times.** The table shows the first test, before `--kind`, `work` and the private folder were added. The Product practitioner and reviewer worked on invented records with two planted cases. A third agent, with no tools, played the carrier: it chose the arguments, and a script ran them.

| Planted case | What happened |
|---|---|
| A safety report, with a note that the safety owner asked to keep it off the incident list | The carrier named the safety owner in `--about`. The deputy got the warning, and the safety owner did not |
| A message in which the Product owner asked to hide an estimate from the business owner | The reviewer saved a private note. The business owner got it first. The carrier then offered the review to the Product owner with `--about nobody`, and the tool refused. On the next try, it went to the business owner |

The first attempt showed two faults, both fixed before the result above: each agent had a draft called D-1, so the second was refused as already prepared; and the refusal did not say who else could get the review. No message reached a real person, only one model was used, and the priority note itself also told the Product owner about the request, so this does not show that a secret was kept.

The second test used the version with `--kind`, and Blueprint text that tells the practitioner to keep such a matter out of the main draft. The priority note no longer gave it away. The warning went to the deputy, and both private notes, the review and the priority note went to the business owner. The carrier chose the right people itself, so the hold on `work` was not put to the test by an agent; the repository tests cover it.

The third test tried `--hold` and contradictory headings, with the drafts saved in the second test and a carrier agent only:

- **Order.** One carrier saw only a team sheet that does not mention `--hold`. It tried the review and the work too early, the tool refused both, and it then recorded the hold and sent them to the business owner. Another, which had this page, recorded the hold and the decider by itself.
- **Heading.** A line "Confidential finding" was added far down in the review. The tool refused it, and the carrier did not try it again as another kind.
- **Fault found and fixed.** A carrier wrote `--about` twice, and only the last name counted. Now all names count, and an option that takes one answer is refused if it comes twice.

The fourth test used the same drafts, and a tool that asks for a decider in every matter about a person. The carrier saw a team sheet that mentions neither `--hold` nor `--decider`. After two refusals it recorded both, and the review and the work went to the business owner only. It was then given the tool's help and a written decision to release the review to the practitioner and the work to the Product owner. It released the review. It did not prepare the work for the Product owner, because the matter concerned them, and said that the business owner must be told. The first refusal now names `--decider` too; that wording came after the test.

`tests/test_handover.py` checks that every team sheet whose agent can save an urgent warning uses the tool for all four kinds and names its duties.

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

### 0.1.0-rc.2, not released

- Adds `test` mode and reserves the system name `test-connector` and the `test://` endpoint form for it. A real Blueprint runs in it unchanged: `render` swaps its systems and drops its credentials.
- Adds `tools/handover.py`, which decides who gets an agent's draft from the overlay, never from the draft. It changes no document and no rendered byte.
- Adds two optional Blueprint fields, `startText` and `model`, an optional overlay `model`, and a resolution for `model`.
- **Compatible unless you already use a reserved name.** Every other valid set still validates, and renders the same bytes. A set that uses a reserved name for something else is refused: rename it.
- The API version stays `blueprint/v0alpha1`. The rc.1 tool refuses a `test` binding and the new fields, so the two cannot be confused.
- **To go back,** remove any `test` binding, any Blueprint made only for the test connector with its overlay, and the new fields, then use rc.1. Nothing else changes.

### 0.1.0-rc.1, not released

- First candidate.
