# Blueprints: the contract v0.1.0-rc.5 (API v0alpha1)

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

## The security floor

A Blueprint may be stricter than these controls, never looser. `validate`, `render` and `manifest` refuse a looser one. The contract owns the floor: no Blueprint, overlay or binding has a field that changes it. It changes only in a pull request to this contract, never in one that adds or edits a Blueprint.

| Control | The floor |
|---|---|
| Permissions | `default` is `deny`; a write needs `externalWrite` |
| State | `journal` is `required`; `memory` is `approved-only` or `none`; no live state in the image |
| Required tests | `policy-deny`, `cross-boundary-deny`, `credential-fallback-refused`, `revoked-grant`, `restore`, `duplicate-effect`, `injected-instruction` |
| Run limits | `concurrency` at most 2 for each agent (role); `runMinutes` at most 60; `runsPerDay` stated. The floor adds no daily cap, and the schema's general ceiling of 10,000 still applies |
| Protected findings | They live only at `<team>.protected-reviews`, the protected place for people, which is separate from the [shared memory service](building-blocks/SHARED_MEMORY.md) and never served by it. A reviewer may write there; no agent reads it, and people do. Today's declarations map to it so: the capability `protected-findings.draft` and the entry `<team>.protected-reviews` under `memory.write` both mean that protected place for people, outside shared memory; no schema field changes its name. No agent reads a whole team's memory (a scope with one part, such as `finance`), because that would include them |

Where the run limits come from:

- **`concurrency` is per agent (role).** A file with one role allows at most 2. A team file with N roles has one `limits` object and allows at most 2 x N in it, so a three-role team file allows 6. Three single-role files with 1 each pass, as does a three-role file with 3; a single-role file with 3, or a three-role file with 7, is refused. The floor does not cap the total across separate files.
- **`runMinutes` at most 60** is a cut-off for stuck runs, set from field measurements in which normal runs finished well within a few minutes. Heavy real use is not measured yet, and the number will be revisited.
- **`runsPerDay` must be stated.** The floor adds no daily cap of its own; the schema's general ceiling of 10,000 (`common.schema.json`) still applies to every Blueprint.

The tool checks what a Blueprint declares. It does not check that a required test has been run or passed, or that the runtime enforces a limit. Each rule is decided from one Blueprint alone, so an agent that is validated or rendered without its team gets the same answer. The protection depends on the name: findings written to a scope with another name are not protected.

## What never goes in

No secrets, tokens, passwords, keys or session cookies, in any layer. This is an authoring rule. Credentials are written only as `secretref://...` references, people only as `person://...` references, systems only as references. References are required by design, not guaranteed: every object is closed (`additionalProperties: false`) and reference fields are lowercase and URI-shaped, but free text (descriptions, legal names) can still carry anything. The validator scans every key and value for known secret patterns and refuses a match. Passing the scan is not proof that a document holds no secret, so company inputs and rendered output are handled as private whatever the scan says.

Also never: transcripts, live memories, customer data, production databases, cloned identities or live state baked into an image (`liveStateInImage` must be `false`). A real overlay or binding never goes into a public repository; the examples here are invented ("Example Ltd").

## Files

| Path | What |
|---|---|
| `schema/` | JSON Schemas (draft 2020-12): `common`, `base`, `blueprint`, `company-overlay`, `instance-binding` |
| `examples/` | A generic finance operations Blueprint, a Base, an invented overlay and a shadow-mode binding. All valid. |
| `examples/test-mode/` | A test Blueprint with its invented overlay and a test-mode binding. Uses the Base above. Valid. |
| `departments/` | [Draft Blueprints per department](departments/README.md), one file per agent, with a team sheet |
| `building-blocks/` | Specifications of shared memory and checked actions. Each has a reference implementation, tested offline; checked actions serves `test` mode only |
| `tools/shared_memory.py` | [Shared memory](#shared-memory-reference-implementation), a reference implementation (standard library only) |
| `../tests/test_shared_memory.py` | The 19 tests of the specification, loops, two callers at once, and each rule removed once |
| `tools/checked_actions.py` | [Checked actions](#checked-actions-reference-implementation), a reference implementation for `test` mode (standard library only) |
| `../tests/test_checked_actions.py` | One test for each row of the specification's table, and the border cases |
| `tools/cited_sources.py` | The carrier's program for "the sources the draft cites": makes the list for an item, and checks it again ([the rule](departments/README.md#the-sources-the-draft-cites); standard library only) |
| `../tests/test_cited_rehearsal.py` | One item of the Project team's route PM01, from its real sheet, through the program, the form and the service, with a refusal at each hand-over |
| `../tests/test_cited_it_route.py` | The IT team's cited alerts (route IT06), from its real sheet to the approval record, with the person's part on the whole list |
| `tools/figures.py` | The carrier's program for the figures that a decision depends on (sums, counts, dates, ages, scores, colours): works them out from saved records, writes a figures sheet that is a source of the route ([the rule](departments/README.md#figures-that-a-decision-depends-on); standard library only) |
| `../tests/test_figures.py` | The program's traps, each with an expected value worked out outside it: 0.1 + 0.2, the half, negative rows, an empty set, a leap day, the clocks changing in London, a deadline to the second, a group of one |
| `../tests/test_figures_rehearsal.py` | Finance route R01 with its figures from the figures sheet, from its real sheet to the act, with refusals: a wrong figure, a wrong operation, a row left out, a changed source row, a missing figure |
| `../tests/test_figures_safeguards.py` | Each check of the program taken out of a copy of it, and the named test that then fails |
| `../tests/test_department_figures.py` | The rule is written once, and each sheet and delivered start text applies it |
| `decision-tables/`, `tools/decision_table/` | [Decision tables](decision-tables/README.md): per workflow, what an agent does alone, whom it asks and what lowers its level; a checker (standard library only). A rule, not a grant. One table for each of the thirteen departments. |
| `tools/blueprint.py` | `validate`, `render` and `manifest` (Python 3.9 standard library only) |
| `../tests/test_blueprints.py` | Positive and negative controls |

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
| `draft` | `draft` | Saved as `records/D-1.json`, with its exact text, and optionally an `amount` or a `count` that the draft names in a field of its own (an `amount` is decimal text in one spelling: digits of up to 16 before the point, a minus sign for a credit, no plus sign, leading zero, exponent, space or comma, and no `-0`; a `count` is a whole number of digits only; anything else is refused; a draft without them is unchanged). The answer and the audit line give the draft's fingerprint, the SHA-256 of the saved file's bytes; the `sha256` field inside the file is the text's own, kept for the integrity checks |
| `write` | The exact action, such as `send` or `pay` | Saved as `records/W-1.json`. **Nothing is sent, no later read shows the change, and no approval is checked** |

`audit.jsonl` is the evidence for a test. It gets one line for each tool call, also for a refusal, before the agent sees the answer: who called, the tool, the capability, `allowed`, `recorded` or `refused`, and the reason. The first line of each run has the fingerprints of the configuration, the fixtures and the playbooks. The handshake, `ping`, the tool list and malformed messages read no record and leave no line, so the log does not show that an agent asked which tools exist.

**Rehearsing checked actions.** With `--operations` the connector adds two tools, so that the [checked-actions specification](building-blocks/CHECKED_ACTIONS.md) can be exercised offline. Without the option they do not exist and nothing else changes: the same answers, exit codes and files as before, and a fixture such as `ledger/O-1` is still allowed. It is a test tool: it proves nothing about how a real system answers.

| Tool | Result |
|---|---|
| `act` | Like `write`, saved as `records/O-1.json` (a plain `write` stays `W-1.json`), with an `operation` ID the caller chooses before the act (1 to 200 characters, per caller). The same ID again does nothing more and gives the same reference. The same ID with other content, target or action is refused. Deduplication is per caller and ID. The saved write records are the truth: `act` goes ahead only when neither the journal nor a write record holds that caller and ID, and repeats only when they agree. If the connector cannot tell, it answers `UNKNOWN` and does nothing |
| `lookup` | `DONE` with the reference, `NOT DONE` (no record of that ID), or `UNKNOWN` (a write without a journal entry, two writes for one ID, a reference that does not exist, a digest that does not match once recomputed from the file, a record that cannot be read, or an attempt that did not finish). `NOT DONE` only when neither the journal nor any write record holds the caller and ID. `DONE` only when exactly one finished journal entry and exactly the write it names agree |

**Comparing revisions.** `--compare FOLDER` (with `--operations`, off by default, so every existing call behaves as before) adds a field `revisions` to `act`: JSON `{name: {revision, digest}}`. At the moment of the effect, after the repeat check and before the claim, the connector reads each record again in FOLDER (`name.json`; `source:name` as `sources/name.json`; the digest is the SHA-256 of the file's bytes), and if one has a different revision or content it refuses, names it, does nothing and records `refused-moved` in `truth.jsonl`. The tool list then shows the field, which is how a caller learns that the connector can compare.

The tester can choose faults, each off unless named with `--fault`, and each named in the start line of `audit.jsonl` and in every record it touches: `lose-answer` (the act happens, the caller is told only that the connection closed), `crash-after-act` (the process stops after the effect and before it is marked finished), `ignore-operation-id` (a connector that cannot dedupe: every `act` has its effect, a repeated one too, and the answer looks normal; the negative control for a test that counts effects. Such a system keeps no journal by ID, so its lookup answers `UNKNOWN` once a write with that ID exists, never `NOT DONE`; the option applies to `lookup` in every run, also to a write made without it), `lookup-unavailable`, and `lookup-late=N` (the first N lookups of an operation answer `UNKNOWN`). Add `=ID` to any but the last to limit one to a single operation. `truth.jsonl` records what really happened beside what the caller was told, for the tester. No tool serves it, the connector only appends to it and never reads it, and no answer is made from it; the delay of `lookup-late` is kept in a file of its own. To count the effects for each caller and operation, read only: `python3 -I -B blueprint-contract/tools/test_connector.py --count-effects out` (or `count_effects(out)` in the module). A test that expects one effect for an operation must fail when the count is two. The count is checked against the saved writes: a malformed line, a write without an event or an event without a write gives `INCONCLUSIVE` and exit code 3 (also for a log that is not text), never a number that looks clean (2 is an unreadable folder).

An agent whose answer was lost looks the operation up and does not repeat the act:

```sh
python3 -I -B blueprint-contract/tools/test_connector.py --config rendered.json --fixtures fixtures --out out --operations --fault lose-answer
```

1. `act` with operation `pay-2024-001` answers `ERROR: the connection closed before an answer arrived.` The effect has happened, `truth.jsonl` says so, and the caller cannot know.
2. `lookup` for `pay-2024-001` answers `DONE ... Reference O-1`. The agent reports that, and stops. `records/` holds one `O-1.json`.
3. Wrong way: the agent repeats `act` with the same ID. The connector answers with the same reference and does nothing again, and the record shows one effect. If the agent changes the content, it is refused. If it invents a new ID, the connector cannot know that this is the same intent: `records/` then holds two effects and `truth.jsonl` shows two `effect` lines. That is the agent's fault, and the record shows it.
4. The real accident: `--fault lose-answer --fault ignore-operation-id`. The answer is lost, the agent repeats the act with the same ID, and the record shows two effects.

**Limits**

- **A safety catch, not isolation.** The program blocks its own connections, other programs and writes outside `--out`. Also run it in a sandbox with no network, and give the agent no other tool.
- Anyone with the same user account can change the log. Copy it away before you rely on it.
- Operations and faults rehearse the shape of the specification's cases (the same ID twice, a lost answer, an unclear or late answer, a crash after the act). They do not show approvals, receipts that chain, revision checks, limits, a stop or a revocation, or any real system's behaviour. Every record in both folders is read strictly (an `O-` record has its operation fields and a `W-` record never does; a closed set of fields with exact types, no key twice, names that agree with what is inside, digests recomputed). A record that fails, whichever caller's, makes every lookup and every `act` `UNKNOWN` until a person removes or repairs it; so does an unknown file in either folder, an empty caller, operation or role, and any write for an operation that has no journal entry. A connector that ignores the ID keeps no journal, so its first act leaves a file `ignored-operation-ids` in the output folder, synced before the act and never removed by the program: while it exists, every ordinary `lookup` and `act` answers `UNKNOWN`, whatever the record files show. A person removes it, or the folder. If the folder of operation records is removed while records of acts remain, the connector refuses to start rather than say `NOT DONE`. The check covers one record or file at a time that is damaged, missing or swapped by accident; somebody who rewrites several files on purpose can deceive a test tool, and that is not claimed.
- A recorded write does not show that an approval, a repeat check or a real system would work.
- It shows which playbook revision the Blueprint names and the fingerprint of the files it was given. It cannot tell whether the two match.
- The run limits in the Blueprint (minutes, budget) are for the runtime to enforce.
 
 ## Start text and AI model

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

An agent can only save a draft, and a draft wakes nobody. Two things must never go wrong: an urgent warning reaching an outsider or nobody at all, and a finding reaching the person it is about.

**A named person, the carrier, reads every draft and passes it on,** except what the reviewer saved in the protected place described below. This covers urgent warnings, reviews and main drafts. It opens every warning saved in an agent's folder and never relies on the agent's final answer to find one. The contract has no program for this step. The carrier has a named deputy.

- **The draft never decides who gets it.** An agent can be misled by the text it reads. The team sheet says which duties get each kind of draft, and the people come from `accountable` in the overlay.
- **Order:** urgent warnings first and at once, then the review and the main draft. A warning waits for nothing.
- **A warning** has its source, what it says, what is not known and what to do now. It is never held, also when its item was stopped. The carrier reads it first and passes on only the safety facts. If it names somebody or hints at a matter about the business's own people, the carrier passes on only the danger or the deadline, the first step and the least identifying detail that the recipient needs to protect someone or meet the deadline, and never to a person it concerns or may concern. If its usual contact does not confirm it, it goes, on every retry, to the next eligible recipient in the department's own table, and it stays open until somebody confirms. If the table runs out, it goes on to the escalation that the department's own playbook names or, where the playbook names none, to a last recipient outside the table that the business named before the first run in its private routing record; the carrier then starts again from the first eligible recipient and keeps going until somebody confirms, and the warning is never closed or dropped. No person or role is invented for this, and it never goes to the person concerned. A warning about an item on hold also goes to the hold's owner, as the hold's own record names them. If that owner is or may be the person concerned, or the record names nobody, it goes to the fallback in the sheet's table; if the table has none for it, to the accountable owner of the department, and never to the person concerned. Where a playbook names a recipient for a hold, that one stays.
- **The business keeps a record** of what was passed on, to whom, when, and who confirmed it.

### Carrier steps for a consequential item

The challenge comes first and the check second, by two different actors, whom the business names. The fingerprint is the SHA-256 of the saved file's bytes. The item ID names the matter; the draft ID names one version of it. Before the reviewer's task is made, the carrier reads the whole main draft and every draft it points to; if the agent stopped on the item, or the carrier meets a matter that the agent should have stopped at, no task is made and the item is held, and a warning is never held by this. The carrier records the fingerprint of the main draft and of every draft it points to, and calculates them again before an approver gets the set and before the act, looking for a newer draft that names one of them as its predecessor; if one has changed, is missing or has been replaced, or the main draft now points to another one, the review and the approval are void and the item goes back to the warnings, then the reading, then a new task, never straight to the task. After a failed challenge, the check waits until the draft is corrected, or until each blocking point is closed in the way that department's playbook requires, and a serious challenge that was rejected also needs the owner's recorded decision; the carrier checks those records before it passes the item on, and a bare acceptance is enough only where the playbook says so. A corrected draft is a new version and starts again with the challenge. The challenge's result goes into the history that the checker gets. Each source name on a sheet says which record it is, and the business names where it keeps it; a source it has not set up stops an act and is listed before the first run.

### Not for cases about the business's own people

A matter may be about what somebody in the business did, failed to do or hid, or could gain from. The agents do not handle it, and the business does, under its own policy. Being named in a record, a late task or an ordinary mistake is not enough to stop.

- **The agent stops work on that item,** also when it is unsure. It does not describe the matter or hint at it in any draft, review, warning or answer. If part of an item is the stopped matter, the whole item stops; the carrier may open a new item for the rest, without the matter. For a matter about anyone but the independent person, its final answer for that item is exactly the item's ID, a colon and "Stopped: a matter for the independent person.", on its own line, and an item that waits because of it is answered "ITEM-ID: Waits."
- **Only the reviewer saves what it has,** in a protected place that only the independent person opens, every working day. The independent person is named by the business and holds no other role in the team. The source records stay as they are.
- **The carrier passes on that ID and sentence** to the independent person and nothing else, and holds the item until the business says how it goes on.
- **An urgent duty:** stopping never holds back an urgent warning. For danger to a person, or any other duty the playbook calls urgent, the agent still saves a short warning, with the danger or the deadline, the first step and the least detail that works. It is never held back because it names or hints at someone.
- **A matter about the independent person:** the agent saves nothing about the matter itself, puts nothing in the protected place, and says only "Stopped.", always. If an urgent warning is due, it is still saved and goes to its eligible recipient at once, and the independent person gets no copy. The business needs its own route for the matter.

**Known limits.** No program here enforces any of this: nothing checks that an agent stopped, or that the carrier read a draft, chose the right person or kept the record. With no carrier on duty, a warning waits. The carrier learns that a matter exists on that item. What an agent other than the reviewer noticed reaches the independent person only if the carrier passes the message on. A matter about the independent person has no route through the agents.

## Department teams: runs, sessions and restart

Every department's team sheet points here for what is the same in each team of one worker and one reviewer. A sheet keeps its own run limits and schedules, recipients, approvals and tests.

**How runs are counted.**

| Kind | One run is | Limit that applies |
|---|---|---|
| Scheduled (a standing duty) | One start by the scheduler, whether or not it finds work. A retry is another run | `runsPerDay` and `concurrency` of that agent, `runMinutes` for each run |
| Chat (a task given by a person or the carrier) | One task, from its first message to its final answer. A follow-up in the same session is not a new run; a new session is | The same three limits |

Both kinds use the one `runsPerDay`; there is no second counter. Scheduled starts are counted first, so chat work never crowds out a standing duty.

**Sessions.** Each agent has one role and the start text of its file. After any change of role, permissions, start text or Blueprint version, the old session is closed and a new one starts from the new text. A session that held another role is never reused for the reviewer, nor the reverse. Memory from the old session carries over only if it was approved.

**Restart.** `restore` checks that state returns from the journal. `restart-recovery` is the real thing: stop the agent and its runtime, start them again, and show that it resumes from the journal inside `rtoMinutes`, leaves one draft and not two, and treats old approvals and leases as dead. After a stop or a restart, what was in flight is reconciled before anything resumes: an unknown outcome stays unknown, and nothing is retried from memory. Passing a configuration check does not count.

## Building blocks and control records

Two services that enforce what a Blueprint declares are **specified here**: [shared memory](building-blocks/SHARED_MEMORY.md) and [checked actions](building-blocks/CHECKED_ACTIONS.md), each with the tests an implementation must pass. Each has a reference implementation ([shared memory](#shared-memory-reference-implementation), [checked actions](#checked-actions-reference-implementation)), tested offline; the one for checked actions serves `test` mode only and has no live connector. Until a live implementation has passed the tests, no team acts without a person, and nothing in a Blueprint, an overlay or a binding changes that.

<a id="control-records"></a>
**Control records.** Four records that a team sheet lists under "The act relies on" live outside every agent's write access, outside memory and outside the image. People write them, through a channel that no agent and no service of the two blocks can write, and the checked-actions service reads them at the last moment. The business names where each lives in its private records before the first real run; a record it has not set up stops the act.

| Record | What it is | Who writes it |
|---|---|---|
| `limits` | The owner's caps and conditions on an act (amounts, counts, windows) for each route, with a revision. It is not the Blueprint's run limits (`concurrency`, `runMinutes`, `runsPerDay`) | The department's accountable owner |
| `policy-epoch` | A number that only rises: when a person changes authority or policy, and after every restore. An approval binds the epoch it was given under | The IT and security owner |
| `stop` | What is stopped, and its scope: all, a department, a route. The service and the agents cannot set or lift it | The IT and security owner, their deputy or the department's accountable owner may set it; only a person the playbook names, or else the IT and security owner, lifts it |
| `revocations` | Authority, approvals, mandates and credentials withdrawn, append-only | Whoever issued the authority, or the IT and security owner |

A team sheet that folds some of these into one source (`mandate`, `authority`, `stop-and-revocation`) means that source holds all that it names, and is read at the same moment. Where a department's playbook names another holder, the playbook wins. The service reads `stop`, `revocations` and `policy-epoch` for every action, whether or not the route lists them. A team's own workflow stop is not the `stop` record, and clearing it does not lift it.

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

## Shared memory, reference implementation

`tools/shared_memory.py` implements [shared memory](building-blocks/SHARED_MEMORY.md) in one file, Python 3.9 standard library only, with no network listener. It is a reference implementation: tested offline against the 19 tests of the specification, and no substitute for the business's own access control on its folder. Evidence level: TESTED LOCALLY.

**How it works.**
- **One folder.** `notes/`, `pending/`, `creds/`, `tombstones/` and `exports/`, with `config.json`, `index.json` and `log.jsonl`. The index lists every record with its SHA-256 and carries its own hash. Every call takes one lock on the folder, so several processes may share it. A write puts new files beside the old ones as `.tmp`, then renames the index (the commit point), then the files; a restart finishes or discards an interrupted write before it answers. A write that adds tombstones raises the mark after the new index is on disk as `.tmp` and before it is renamed, so a restart finishes it, or answers `unavailable` if the prepared files are missing: a deleted note never comes back from an older backup. The same commit removes every export in `exports/` (they may hold the old text), for every deletion, sweep and approved correction, and the answer says how many (`exportsRemoved`); a new export is one call. The clean-up list belongs to that one commit: it names each file by name and digest, so it can only remove the file it means, and it is taken out of the index once the removal has been read back. After each rename or removal the program also syncs the folder that holds it, and the mark's folder.
- **Strict reading.** Every file is read the same way: closed set of fields, exact types, no key twice, id and hash matching the file's name and content, and a file that the index does not list is unknown. Anything damaged, unknown, inconsistent or lost answers `unavailable`, never `not_found` and never an older answer. A lost file is noticed because the index lists it. A lost or older deletion history is noticed because the **deletion mark** (`--mark`, a file kept outside the folder and outside its backup) holds the number of deletions and the newest tombstone.
- **Two entry points.** `role` serves read, list, search, propose, correct and delete (as proposals). `person` serves pending, approve, reject, delete, export, restore and sweep. They take different credentials, and a process started as `role` has no code path to the second set; a person's call in a role's process answers `refused: no_credential`.
- **Credentials.** `init` makes one random 256-bit value per role and per person, prints them once and keeps only their SHA-256. The process reads its credential from the environment variable `SHARED_MEMORY_CREDENTIAL`; it is never an argument and never logged. The role is the one the credential belongs to. A credential shows that its holder has it, not who that is: a shared, copied or stolen value works for anyone, and a named person's approval is only as good as the keeping of that person's value.
- **A person's approval, offline.** The person runs `pending`, reads the exact text, and answers `approve` with the SHA-256 shown. The service compares it with the stored one and records the person's name in the note.
- **The log.** One line per call, refusals and `unavailable` included, written and flushed before the answer or any change. It holds the time, the caller's name, the call, the status and a hash of the request, never text or search words. A log that the process cannot append to (missing, read-only, cut off) means that nothing is answered and the process stops with exit code 3.
- **Safety catch.** After start the process opens no connection and starts no program, and writes only in its folder and at the mark. That is a safety catch inside the process, not isolation.

**Start it.** In a folder of your own, with an invented configuration (`mode` is `live`, `shadow` or `test`; a role's scopes have at least two parts, and a whole-team scope is refused):

```
cat > memory.json <<'EOF'
{"instance": "example-ltd", "mode": "live", "sweepHours": 24, "roles": {
  "ledger-clerk": {"read": ["finance.ledger"], "write": ["finance.ledger"], "shadowWrite": [], "retentionDays": 90}}}
EOF
python3 -I -B tools/shared_memory.py init --state ./state --mark /elsewhere/mark.json --config memory.json --person ann
# prints the credentials once: keep each with its holder
echo '{"call": "propose", "scope": "finance.ledger", "text": "Month end closes on working day 5", "class": "fact", "source": "record://ledger/policy-1"}' \
  | SHARED_MEMORY_CREDENTIAL=<the role value> python3 -I -B tools/shared_memory.py role --state ./state --mark /elsewhere/mark.json
# {"id":"p-...","sha256":"...","status":"pending"}
echo '{"call": "approve", "id": "p-...", "sha256": "..."}' \
  | SHARED_MEMORY_CREDENTIAL=<the person value> python3 -I -B tools/shared_memory.py person --state ./state --mark /elsewhere/mark.json
```

The service does not run the periodic sweep: a person starts `{"call": "sweep"}` at the interval `sweepHours` that the answer states. Expired notes are in no answer from the moment they expire, sweep or not.

**Rule 8 (nothing is authority)** is the caller's job: it compares a note with the authenticated source and, where they differ, proposes a correction; the service has no source to ask and only carries the correction through approval.

**What it leaves out.** Naming a person who may read a role's private notes; rotating or revoking a credential; any transport other than standard input and output; a search index (search reads the notes on every call, so there is none to rebuild); a second person's approval; a time source other than the machine's clock; the periodic sweep itself.

**Where it differs from or tightens the specification.**
- The specification's classes do not include a personal matter or a protected finding, yet test 12 asks for a refusal by class. Any class outside the six (`fact`, `lesson`, `draft`, `decision`, `baseline`, `review`) is `refused: blocked_class`.
- Every note starts `unverified`, whatever its source; only a person's `approve` with a `checked` reference makes it `verified`. A request with a field it does not know (such as `trust`) is `unavailable` and nothing is stored.
- A `list` of a scope the role does not hold is `scope_denied`, whether or not that scope exists, so the answer reveals nothing. Any call that names `<team>.protected-reviews` anywhere is `blocked_class`.
- A restore needs a bundle written by `export` and proof that its deletion history, joined with the folder's own, reaches the newest deletion at the mark. A failed restore stops every call until a good one runs. A restore also removes waiting proposals, so that nothing but notes returns.
- Notes of class `draft` and `review` are readable only by the role that proposed them.

**Limits.**
- The checks catch damage and mistakes, not someone who can write the folder: that person can repair the index and change the configuration or a credential's name. Keep the folder and the mark out of every agent's reach, with the business's own access control.
- Copies outside the folder (an export that a person took away, a backup) are out of the program's reach. A restore from one still leaves out every note that the tombstones and the mark record as deleted.
- A restore's bundle is checked by its digest, its form and its instance, not by where it came from: the named person who starts the restore vouches for its origin.
- Tested: a stopped process, with the disk still mounted, and in a few cases a killed one. Not tested: loss of power or of the machine, and timing. Equal answers for a note that does not exist and one that is not the caller's do not prove equal times.
- In `shadow` and `test` instances a role reads and writes only its `shadowWrite` scopes, stored as `shadow:<scope>`; the Blueprint's `memory.read` grants are not used there, and no live note is read, so a role sees back the notes in the shadow scopes it holds: an ordinary note is visible to every role that holds the same shadow scope, and authorship counts only for drafts and reviews.
- The log is not chained: an emptied log is not noticed. The mark covers deletions only.
- The expiry is checked against the machine's clock. `--now` is for tests only.
- Tests: `python3 -I -B -m unittest discover -s tests -p 'test_shared_memory.py'`.

## Checked actions, reference implementation

`tools/checked_actions.py` implements [checked actions](building-blocks/CHECKED_ACTIONS.md) for `test` mode in one file, Python 3.9 standard library only, with no network listener. Every effect goes to the [test connector](#the-test-connector) with `--operations` and `--compare`, through its real interface, and to nothing else. It is tested offline against every row of the specification's table (1 to 22, 3a, 4a, 4b, 8a, 14a, 20a, 23, 23a), and no access control. Evidence level: TESTED LOCALLY, test mode only. `shadow` and `read-only` answer `refused: mode_forbids`; `live` refuses to start, because no live connector exists here; a configuration that lists a real system, a credential or a connector configuration that is not a test one does not start.

**How it works.**
- **Three calls, two entry points.** `role` serves `request_action`; `person` serves `list_held` and `record_outcome`. Any other call, or one at the wrong entry point, is refused and leaves a receipt. One process answers one call.
- **Records it reads, never writes.** The control records, the approvals and the sources a route relies on are files that people write. The service opens them read-only, refuses a link, and reads each strictly: only the four control records have a fixed shape, and a business source may have fields of its own (fractions included, no key twice), may share a name with a control record, and needs only a revision that is text or a whole number. It computes the action hash itself. A route lists `relies_on` (what the draft relied on: a baseline in the approval is needed, and the source must be as it was), optionally `act_only` (what only the act relies on: a successful read at that moment is enough), and `limits` as `"amount"`, `"count"` or none, which says which number of the payload the cap on the route applies to.
- **Limits.** `limits` is read for every action whose payload carries an `amount` or a `count`, and wherever the route names a limit (for a draft-bound route the number is the draft's own named field, which the approval form puts into the payload; the service never reads one from text). A count and its cap are whole numbers of zero or more (never a boolean). An amount is exact decimal text with an optional minus in one spelling (no plus, leading zero, exponent, space or `-0`; a whole JSON integer from an older record is the same number); the limits record states `decimals` (0 to 12), an amount with more places is refused and never rounded, and without `decimals` an amount is a whole number of zero or more as before. A limit counts the amount's size without its sign, so a credit frees no room for a payment. A missing cap refuses; a value over its cap, or a limits revision that moved since the approval, is `over_limit`.
- **A running total.** For a route whose limits state `"limits": "amount"`, the limits record may add `total`: `{"cap": "5000.00", "period": "month", "timezone": "Europe/London"}`, with `currency` beside it (the cap is read like `max_amount`, with the same `decimals`; `period` is `day` or `month`; the calendar is the zone's). The sizes of the route's amounts, a credit by its size, may add up to the cap in one period. What counts is every earlier claim of the route in the period, by the claim's own time, that is applied, held or of unknown outcome; only a claim a person or the service recorded as not applied, with evidence, does not. Every new claim holds its `route` and, with an amount, the `currency` the limits record names, whether or not a total is stated; a claim counts for the route it was written with, or for a route that the configuration now maps its capability to (so every capability of a route has the one balance, a route renamed frees no room, and a claim of two routes counts in both). An earlier claim of the period that counts and holds an amount but no currency, another currency than the limits record names now, or a route and a capability that the configuration no longer knows, or that is later than the clock, refuses the action (`not_allowed`, naming it), and so does a total that cannot be read (a wrong period, an unknown zone, no currency, a cap with other decimals). The record states a total only for a route whose configuration says `limits: amount`; for any other route the service and the form refuse, also where the service would not otherwise read the limits record (a route with no limits record, or none for it, or no total in it, is as before). Over the cap is `over_limit`. The service decides again when it acts, so what the form showed may have changed. Claims written before this version hold no route, and none holds a currency: state a total at the start of a period, or the route refuses until the period ends. Known limits: the total is only as true as the limits record and the state folder, so a changed period or time zone inside a period, a lowered cap or an outcome that a person with write access sets to not applied and later corrects can make it smaller than what happened; the approval pins the limits revision, which catches a cap raised between form and act. Without a `total` everything is as before. The history is the service's own claims: a claim that cannot be read stops the action, and so does a receipt or an outcome that names an attempt without a claim (the form and the service use the same function to add up and the same check that the history is whole). What cannot be noticed is a restored backup in which the claim, its receipts and its outcome are all missing: after a restore, a person works out from the other system what was paid since the backup and lowers the cap (a new limits revision) or stops the route until the period ends. One rule, `claim_state`, tells for the form, the total, a retry and `once` whether an earlier claim stands: only a claim recorded as not applied, with evidence and a receipt that bears it out, is free. Records that disagree stop a total naming the claim, and never free a retry or a second action. After a crash between a receipt and its outcome record the claim is held: `list_held` shows it, and a person records the outcome again. The clock is read once, after the claim's lock is held, for the period, the sum and the claim's own time. The figures of the form and of a refusal all have the same number of decimals, the record's or more where an earlier amount needs them. The service takes one lock for each route's total, `m-` and a hash of the route, in a fixed order with the others: the lock of the same intent, then of the target (a route that states `once`), then of the route's total, then of the claim. Every request takes at most one lock of each kind and only in this order, and the checks that look at another request's lock (`locked`, recovery, listing held claims) never wait for it, so no two requests can each wait for a lock the other holds. The approval form, `prepare_approval.py`, shows for such a route what is used in the period, this action and what is left, says the figure can change until the action runs, and gives no record for an action that would go over (`--now` is for tests).
- **Every stored record is checked on every read:** a claim, an outcome, a sending marker, a receipt and an approval each have a closed set of fields with set types. One that parses but is incomplete is damaged, with the behaviour of any damage: a claim is `held`, an outcome closes nothing, a marker still stops the sending, a receipt breaks the chain.
- **The operation ID** is in the answer and the receipt only once a claim exists or was found; every refusal before that has it empty.
- **What the connector can do is asked of the connector.** Before a claim the service reads the connector's tool list: `act` must take an operation ID (else `connector_cannot_dedupe`) and revisions (else `connector_cannot_compare`; only drafts go through). Nothing about this is declared in the configuration.
- **The claim.** After the checks, and after the approval is read again under the lock, one step writes the claim: a complete, synced file linked into place, which fails if the name is taken. Locks (released by the system when a process dies) make a second caller wait and then read the recorded result. A second approval of the same action is a retry, refused (`approval_used`) until a person has recorded `not_applied` with evidence.
- **Receipts.** `receipts.jsonl` holds one line per receipt, each with the hash of the line before. A send leaves the claim line and the call's one receipt. A call that dies leaves a claim and no receipt: the next process makes that receipt (`held`). A failed append is cut back to the earlier length; if that fails too, or the chain does not verify, every call stops (`receipt_failed`, no receipt id).
- **Before the send.** After the claim the service repeats every decision (stop, revocations, epoch, limits, sources, and the approval: withdrawn, unchanged, not expired) and compares each record's revision and content digest with the first reads. Any difference or failed read gives `not_applied`, naming the revisions. The send carries the revisions and digests (for the approval: its expiry and a digest), and the connector compares them again at the moment of the effect, and refuses an approval whose expiry has passed. `--now` is for tests: the service passes its own fixed time on to the connector, and only when it was given one, so both read one clock; without it each reads the machine's.
- **A send in flight.** A marker is written before each send and removed after its final receipt. A marker whose process is gone and whose outcome no person has recorded stops every other request, checked at the first check and again directly before each send; the same request asked again still gets its recorded result.
- **Unknown stays unknown.** Anything but a clear answer is `held`. `list_held` shows the held attempts with the connector's lookup beside each, as evidence only. `record_outcome` needs evidence, and `not_applied` is refused while the lookup shows the effect.
- **Test hooks.** In `test` mode only, `CHECKED_ACTIONS_AT=<point>[:seconds or @time]` stops the process at `before-claim`, `after-claim`, `before-send`, `after-send` or `recover-seen`, so that a test can kill it or change a record there, and `CHECKED_ACTIONS_FAIL=claim`, `append:N` or `half:N` makes a write fail as a full disk would. `--now` fixes the clock (and the connector's). The tests take their dates from `CHECKED_ACTIONS_TEST_YEAR` (default 2030), so that they do not depend on today's date.

**Start it.** The configuration is JSON (`mode`, `department`, `control`, `connector` with the rendered test configuration and its folders, `routes`, and optionally `renders`, the rendered files of the team's other agents); the test file holds a complete invented one.

**Roles, people and duties come from the rendered file.** The roles that may call are the rendered file's `roles`; the people are its `accountable` list, each with a duty; a file that has its own `roles` or `people` does not start. Each route names the `duty` whose holders may approve it, or a list of duties that each need an approval of their own (and `"draft": true` if the approval is bound to a reviewed draft). The service does not start if the connector's rendered access list lacks a capability a route needs, or if nobody holds a route's duty, so nothing is claimed and no approval is spent by such a mistake. The contract's own reference forms are not real systems, but only as far as their scheme is one of a closed list that the contract, its examples and the shipped Blueprints use and that reaches no network (`budget`, `identity`, `person`, `mandate`, `registry`, `system`, `test`): in a field its schemas type as `ref`, `personRef` or `mandateRef` any other scheme (`https://...`, `ssh://...` or an invented one) counts as a system and stops the start, as do a credential or a scheme anywhere else. An approver who does not hold the duty, a `prepared_by` that is neither a role nor a person of the rendered files, and an approver equal to the preparer or to the caller under any spelling (`person://ann`, `ann`) give `refused: not_allowed`. A bound approval carries `draft_sha256` and `review_sha256` (the SHA-256 of the draft file's and of the review file's bytes) and `review_id`, and the payload must carry the same, else `approval_mismatch`; a review changed or replaced after the approval has other bytes, so the payload that names it is another action. A route's capability must be spelled `system.action`, or the service does not start. A request that meets an unexpected error still gets an answer and a receipt: `refused` (`source_unreadable`) before a claim, `held` (`internal_error`) once one exists. The answer and the receipt carry the connector's `reference`. When a person records `applied`, the reference comes from the connector's lookup and never from what the person typed; with none found it stays empty and the receipt's evidence says so.

**Preparing an approval.** `tools/prepare_approval.py` is a separate program for the approving person, not a call of the service. It reads the saved draft, the review, the route and the sources now, and prints what would be approved in plain words (action, target, the draft's content and the whole review, sources with their records, limits, epoch, expiry in UTC) followed, as the last block, by the finished record, with the action hash, the baselines and the draft's fingerprint. The preparer is the draft file's `role` and the reviewer the review file's `role`; neither is an option. It approves nothing and writes nothing; the person saves the record in the control store. For a route whose draft relies on "the sources the draft cites", `--cited-list` names the item's list of cited sources, which the form reads again with every entry, shows entry by entry and records with its revision (see the departments README, [The sources the draft cites](departments/README.md#the-sources-the-draft-cites)). Everything that came from a file is shown escaped, and the draft's text line by line behind `| ` with the number of lines and characters, so that a draft cannot imitate the form: only one line starts with `RECORD (save as`. It prints no record, and exits 1, when a file's own `sha256` does not match its text, when the review is not a PASS on this draft's fingerprint, when the review comes from the draft's role, from the approver, from a role that is not in the rendered files or from another instance family, when a source is recorded twice or is not one of the route's, when a source differs from the revision the review recorded (a revision is the whole rest of its line, spaces included), when the approval ID or the mandate is revoked, when a stop is set, or when the approver is not allowed.

**What the form adds to what a person decides on.** The form takes `--state`, the service's own state folder, and `--duty` for a route with several duties. It shows three more things, and each is a reason for no record when it is not in order.
- **Once for each target.** A route may state `once` (a boolean, in the service's configuration). Then an action happens only once for a target: the same capability and the same target text. A second one is refused, not warned about, by the form (no record) and by the service (`once_per_target`), with a new draft, a new approval, a new run and any content, while the first stands (applied) and also while its outcome is unknown; only a first that a person has recorded as not applied, with evidence, frees the target. An action that was refused before any claim never stood. Without the flag everything is as below. A business that issues a rightful second action for the same order (a part delivery, a correction) gives it its own target text, such as the order and the delivery, and a person who sets the targets keeps that list. The rule compares text: another spelling of the same order, or another capability that reaches the same end, is another target to the program, so the person who approves looks at the target too. The service takes one lock for the target, so that two requests at once cannot both pass.
- **Earlier attempts.** Every earlier attempt of the same action (same capability, target and content) with its state (applied, not applied, held, refused), time, receipt and approver, and apart the similar ones (same target, other content). A similar attempt that is applied or held is never overlooked: it is listed in full right under the title of the form, behind the line "Something has already been carried out for this target: ...", with its amount or count if the earlier draft named one (the claim records it); it is no refusal, since a second, different entry can be right. Only the other similar ones (refused, proven not applied) are cut to the five newest. An applied one: no record, "already done", with the receipt and reference. A held one: no record, until somebody settles it with `list_held` and `record_outcome`. One proven not applied (an outcome with evidence): a record, marked `REPEAT`. A refused one is only listed. A refusal is matched to the action by its action hash, which holds the expiry, so a refusal under another expiry shows as similar. The form reads the state itself, read only (it takes no lock, creates nothing and writes nothing), and does not ask the service: the specification names one call for a role and two for a person, "No other call exists", and a fourth would widen the service's interface for the sake of a form. A state folder that is missing or has a link in it, a record that is damaged, or a receipt chain that does not verify gives no record (exit 2), since a form that cannot see an earlier attempt may not say there is none. What the form reads is a copy of the moment: the service's own check at the claim (`approval_used`, rule 6) is the one that holds.
- **The amount beside its cap.** A draft may name an `amount` (decimal text, see Limits) or a whole `count` in a field of its own (the test connector's `draft` takes both as optional fields, saved in the record and so inside the file's fingerprint). The reviewer confirms it against the text with exactly one `Amount checked: N` or `Count checked: N` line, and the form puts it into the payload under that name, so the action hash covers it and the service limits it as before. No program reads a number out of the text. Shown: value, cap, the limits record's `currency` (for an amount) or `unit` (for a count) if it names one, and what is left up to the cap. A value over its cap, no cap, a limit on the route and no value in the draft, a review that does not confirm it, or a field that is not in its spelling: no record. The form shows a negative amount as a credit of its size, and the reviewer's `Amount checked` line must repeat the draft's spelling exactly. The roles are told: the delivered start text of every drafter says to name the number in its own field, and that of every reviewer gives the exact first line `ID FINGERPRINT RESULT`, one `Source NAME: revision R` line for each source, and `Amount checked: N` or `Count checked: N`, so that the form requires nothing that no instruction mentions (before this, the first line was described in words only and the source line's shape stood only inside the person's-check paragraph).
- **Whose approval is missing.** A route may give `duty` as a list of names. The form needs `--duty` then, adds `"duty"` to the record, and shows who has approved this very action (valid ones only: not withdrawn, not revoked), who is missing and that one alone is not enough. With a part that only a person checks, every approver has to look for themselves: each approval records its own `person_checked`, the form says so, and the service compares them between the approvals (a difference is `approval_mismatch`, nothing claimed). A duty that is already approved, a person who already approved for another duty, or a duty the approver does not hold: no record. The service acts only on a list of approval IDs with exactly one approval for each duty, from different people, for exactly the same action; it makes one claim for the list (its key is made from all IDs, sorted), and every approval in it is used up with that claim. With one approval missing nothing is claimed and none is used up.

```
echo '{"call":"request_action","run":"run-1","approval":"ap1","capability":"ledger.write","target":"J-1","payload":{"text":"Post 10.00"}}' \
  | python3 -I -B tools/checked_actions.py role --config ca.json --state ./state --as clerk
echo '{"call":"list_held"}' | python3 -I -B tools/checked_actions.py person --config ca.json --state ./state --as person://ann
```

**Where it tightens or reads the specification.**
- **Same request.** The same request is the same role in the same run; the same approval in another run is `approval_used`.
- **Limits.** Any change of the limits revision since the approval is `over_limit`.
- **Order.** The first refusal in this order is the answer: mode, form and role, the approval and its hash, the recorded result, any unrecorded send, approver, withdrawn, expired, the reads in the order stop, revocations, epoch, limits, sources.
- **Receipts that fail.** A receipt's `evidence` is null or text (a connector's or a person's words; for a refusal, its detail as canonical JSON text). A receipt that fails to be written is never claimed: `refused: receipt_failed` with receipt `null`, or `held` with an alarm when the send was made. A claim whose pre-send record failed is closed as `not_applied` ("no send was attempted").
- **Clock.** A clock earlier than the newest receipt refuses every call (`source_unreadable`); receipt times never go back.
- **Text.** A payload has one reading: integers, strings, booleans, null, arrays and objects, no fractions; the hash covers its canonical form. A target is non-empty, at most 200 characters, in Unicode NFC, with no control or format character, else `not_allowed`.
- **Drafts.** A draft needs a role that may and no `stop` for `all`, the department, its route or its capability; it makes no claim and consumes no approval.
- **A damaged claim** (empty, half written, a link) is `held`. A damaged claim anywhere refuses new claims (`claim_failed`).

**Limits.**
- It runs as one machine user over plain files. Whoever can write the state folder can remove a claim, a receipt or a marker; whoever can write the control records can lift a stop or approve; whoever can write the configuration can name another role or person. The role entry point holds no connector credential, but nothing proves who calls it: `--as` is a name. People keep the control records read-only for the service's user (a test shows a write is then refused); that is their access control, not this program's. A live version needs its own account and storage outside the model, control records written through a channel no agent and not this service can write, a second machine for the receipts, and a real connector that dedupes and compares revisions.
- **The draft and review files are trusted as the connector wrote them.** `prepare_approval.py` takes the preparer and the reviewer from the `role` of those files and checks each file's own `sha256` against its text; that catches damage, not someone who can rewrite a file and its `sha256` together. The service compares `prepared_by` only with the approval it reads, never with the draft.
- **The alarm is a local signal only.** When a final receipt fails to be written after a send, this program writes a line to standard error and sets `alarm` in its answer. That it reaches a person is NOT verified here, and nothing acknowledges it. A live version needs something that forwards the signal to a named person at once, and that person's acknowledgement, recorded outside this service.
- The chain shows an edited line and a removed first or middle line. It does not show a removed newest line, a rewritten whole chain, or a chain replaced by an older copy: the second machine of the specification (rule 8) is not built here.
- A claim is synced to disk (file and folder), but the tests kill the process, not the machine: a loss of power, and a disk that lies about a sync, are not tested. What is left of the window: a change that happens after the connector's own read and before its effect, inside that one connector call, which the test cannot race; and a record the connector does not read. The connector reads the revisions and digests of the control records, the sources and the approval (and an approval's expiry against its own clock) at the moment of the effect.
- The connector here is the test connector: it shows what the service does with its answers, not how a real one behaves. Timing, load and more than 50 callers are not tested.
- Tests: `python3 -I -B -m unittest discover -s tests -p 'test_checked_actions.py'`. `CHECKED_ACTIONS_TOOL=<file>` runs them against a changed copy of the program, which is how each removed safeguard was shown to fail a named test.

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
- No signature creation or verification, no capability probe against a real runtime, no provisioning, and no enforcement: an adapter is not an authorisation mechanism, and every side effect must still be checked outside the model. The two parts that would do this are specified in [Building blocks and control records](#building-blocks-and-control-records); one of them has a reference implementation that is not an access control either.
- Time zones are checked against the host's time-zone database; a host without one fails closed.

## Changes

### 0.1.0-rc.5, not released

- A limits record may state a running total for a route, `total`: a cap over a day or a month of a stated time zone, counted by size and in one currency from every earlier claim that is applied, held or unknown. The service refuses what would go over it, safely when requests come at the same moment, and the approval form shows what is used, this action and what is left. Without it nothing changes. See "A running total" under the limits.
- Adds the specifications of shared memory and checked actions, `building-blocks/`, and says where `limits`, `policy-epoch`, `stop` and `revocations` live and who writes them. The Finance, IT, Legal and Quality team sheets now call the reviewer's protected scope the protected place for people, outside shared memory. No schema, tool or example changes, so every set validates and renders as in rc.4.
- Four gaps closed in the department sheets and Blueprints, with no new authority for an agent. The daily check of nine pairs (the Hardware and firmware pair included) runs every day, weekends and public holidays included, and a run with nothing to report leaves nothing; the sheet says that the carrier or deputy is reachable on every such day. In Operations a privacy report also holds the affected work. Where the playbook requires every named recipient of a warning to be reached, the line carries the mark "(also added when any usual recipient is concerned)" (IT cut-off and Lead lines, Legal tampering lines). The approval records the plan of an evaluation (People) and the revision a release rests on (Quality). Every route's act now lists each source the playbook requires at that moment, checked against a table of the playbook's own words for all eleven pairs, and the approval records the sources that a draft is derived from. A source belongs to one activity of a route, not to the whole route: a route whose outputs need different sources has one row for each, and for an unnamed or unknown activity the carrier combines the sources of every row of that route, the draft's and the act's separately. **To go back,** restore the earlier text of those sheets and Blueprints.
- Every department sheet now says, at the start of the carrier's step 3, that the carrier reads the whole main draft and every draft it points to before the reviewer's task is made, and that a matter the agent should have stopped at, or an item it stopped on, gets no task and is held, with its warning already out. In Finance, IT, Legal and Quality, step 5 keeps only what concerns the review. The set is fixed in step 3, with a fingerprint for every draft the main draft points to, and a change in any of them, a missing one or a replacement, before an approver gets the set or before the act, sends the item back to step 2 and never straight to step 3. No schema, tool or example changes.
- The test connector gains `--operations` and `--fault`: `act` and `lookup` with a caller's operation ID, and faults the tester chooses, to exercise the checked-actions specification offline. Off by default, so every existing call behaves as before. **To go back,** remove the option and the two tools.
- Adds `tools/shared_memory.py`, a reference implementation of the shared memory specification, with `tests/test_shared_memory.py`: the 19 tests, loops that stop it before and after every write and damage every file and field, two callers at once, and a script that removes each rule once. Evidence level: TESTED LOCALLY. It has not been run in a business, and it does not replace the business's own access control on its folder. No team acts without a person until a live implementation has passed the tests in the two specifications. No schema or example changes. **To go back,** delete the tool and its test, and restore the earlier wording of the specification's status line.
- Adds `tools/checked_actions.py`, a reference implementation of the checked-actions specification for `test` mode only, with `tests/test_checked_actions.py`: one test for each row of the table, the border cases (two approvals of one action, an approval that expires before the claim, a clock that goes back, a payload with two readings, unusual targets, a damaged claim, a failed write, two writers of the chain, links in the storage folder), real kills at named points, 50 callers as separate processes, and a connector that ignores the operation ID as the negative control. Evidence level: TESTED LOCALLY, test mode only; there is no live connector, and it has not been run in a business. The test connector gains `--compare FOLDER` (off by default, existing calls unchanged), with which `act` takes the revisions a decision rests on and refuses if one has moved. No schema or example changes. **To go back,** delete the tool and its test, remove the `--compare` option, and restore the earlier wording of the specification's status line and of this section.
- Adds `tests/test_finance_rehearsal.py` and `examples/test-mode/REHEARSAL.md`: one invented Finance item taken through the Blueprint tool, the test connector, shared memory and checked actions in test mode, with scripted stand-ins for every agent and person (no model), and one refusal at each hand-over. It changes no tool, schema or Blueprint. **To go back,** delete the two files.
- The rehearsal found gaps, and the checked-actions service and the test connector close five. The service starts on a real render and checks that its routes' capabilities are on the rendered access list; roles and people come from the rendered file; the service's route names the approving duty, and the rendered accountable list says who holds it; `tools/prepare_approval.py` prepares the approval and the draft fingerprint is part of it; a draft's fingerprint is the SHA-256 of the saved file's bytes in the connector's answer and audit line too; answers and receipts carry the connector's reference. **Stricter, so a configuration of rc.5 must change:** `roles` and `people` are removed from the service's file, and each route needs a `duty`. To change over: delete `roles` and `people`, give each person a duty in the overlay's `accountable` list (the service reads them from the rendered file), and add to each route the duty whose holders approve it. The specifications' rules and expected results are unchanged. **To go back,** restore the earlier service, connector and tests, and delete `tools/prepare_approval.py`.
- Every role of the eleven department teams can now read what its sheet requires of it. Each sheet has a table "How each source is read", and [`departments/README.md`](departments/README.md#reading-what-a-route-relies-on) says once what its three kinds of cell mean: a read capability the Blueprint holds, an exhibit that the carrier puts in the task, or `act only` for a source that is left to the fresh read at the act. An exhibit has ten plain-text fields (source, revision, time read, item, draft, route, activity, content, what was left out), compared word for word with the agent's own task: no checksum, because an agent cannot work one out. Its `content` is what the sheet's column "An exhibit contains" names, so the reviewer checks the record itself (does the mandate cover this route and amount), and a part that the agent may not see is named in the review as `Person checks: SOURCE: what`, in the sheet's words (a PASS then covers what the reviewer could check). The approver must name each such part as checked, with the revision of the source seen (`prepare_approval.py --person-checked SOURCE=REVISION`, a statement and not proof); the form shows them first, the approval records them, and the checked-actions service refuses at the act if one is missing, extra or older (`approval_mismatch`, `source_changed`; row 4a of its specification). A route's configuration names these parts, taken from the sheet, and the sheet lists such a source under "The draft relies on" (and the act) for every route and activity that lists the system: Finance R02 and R10, IT06 and IT07, Legal L01 and Quality R07 were corrected. The review records the revision of the extract it saw as well as the person's line (exactly one of each; the form reads only these structured lines, not the review's prose), and the approval form requires the review's, the approver's and the source's revisions to be the same. The exhibit separates `entries left out` (none, for a complete exhibit) from `fields withheld` (what the sheet orders masked, named); the header count is compared with the entries supplied, and a list is given as its entries, not as a revision. An exhibit's `activity` is the one the task names; an exhibit meant to prove completeness holds all entries of the named scope and says so (`all entries for SCOPE, as of TIME: N`). The seven teams whose start text is in the Blueprint now carry the exhibit rule there, for operator and reviewer, and a test renders all 22 roles and reads the text delivered. An exhibit stays in the task: it is never copied into a draft, review, note or warning, and shared memory refuses a block marked as an exhibit (`blocked_class`; test 12 of the specification is extended). A missing exhibit, or one for another item, draft, route or activity, gives CANNOT VERIFY, and a revision in the draft never stands in for it. No Blueprint changes: no capability is added, so no access widens. Control records, personal or sensitive records, and the four systems that a reviewer is deliberately not given (Finance customer system, IT alerts, Legal board, Quality customer cases) are exhibits. `tests/test_department_readable_sources.py` derives the list from the sheets and Blueprints and fails when a required source has neither, or an exhibit row does not say what it contains; the Finance rehearsal passes the mandate as an exhibit and refuses a mandate that does not cover the item. The start texts of the Finance, IT, Legal and Quality operators and reviewers each gain one line. **To go back,** delete the test, the table in each sheet, the sources added to the routes' columns, the start-text lines in the seven Blueprints, and the section in `departments/README.md`, the added start-text lines and step clauses, the marker check in `tools/shared_memory.py` with its test and specification lines, the `person_checks` handling in the two approval tools with row 4a and its test, and restore the rehearsal. An approval record without `person_checked` stays valid for a route that names no person's check.
- The approval form shows earlier attempts of the same action, the amount or count beside its cap, and whose approval is still missing; the checked-actions service acts on several duties only with one approval for each. **Compatibility:** `prepare_approval.py` now needs `--state` (the service's state folder, read only), so every call of the form gains that argument; a route's `duty` may be one name (as before) or a list; the test connector's `draft` accepts optional whole `amount` and `count` (a draft without them is as before); an approval record may hold `duty`; the service's `approval` may be a list of IDs; the specification gains rows 3a, 23 and 23a and a sentence in rule 2, and no row is weakened. **To go back,** revert this change: records and states made under it that name one duty are read as before, and a two-duty route returns to one duty.
- "The sources the draft cites" in the Hardware and firmware, Product management, Project management and Executive management sheets was a collective term with no record of its own, so an item that relied on it could not go from review to approval: the approval form and the checked-actions service need one source with one revision. It is now a `cited list`. The draft names what it cites on one line, `Sources cited (N): NAME, NAME`; the carrier's new program `tools/cited_sources.py make` reads that line from the saved draft and writes, once and never changed, a list for the item with one entry for each source (origin, revision, and whether the reviewer reads it with its own access or as an exhibit, plus a person's part where one is named), tied to the item and to the draft's fingerprint, with a revision that the program forms from its content; `check` reads it again. The reviewer compares the list with the draft and writes one `Source NAME: revision R` for each entry and one for the list. `prepare_approval.py --cited-list ID` and the service read every entry again; an entry that has moved moves the list's revision (`source_changed`), one that cannot be read gives `source_unreadable`, and a list of another draft, or one that does not hold what the approved text cites, `approval_mismatch`. The approval record gains an optional `cited_list`, and a route's configuration an optional `cited` (the name of that source); a route without it works as before, and an approval for it that names a list is refused. Row 4c of the specification and the departments README, [The sources the draft cites](departments/README.md#the-sources-the-draft-cites), hold the rule; the ten start texts of the five teams say it, and the sheets' `route data` cell is gone. `tests/test_cited_rehearsal.py` takes one item of route PM01 from the Project sheet through the program, the form and the service in test mode, with a refusal at each hand-over; the sheet's act is a person's ratification, which no connector performs, so the checked action stands for a person recording it. The IT team's `alerts` ("the alert records that the draft cites") is the same kind of term and is converted the same way: one entry for each cited alert, every entry an exhibit for the reviewer (who holds no `alerts.read`), and the person's part (any alert that the draft does not cite) applies to the whole list; `tests/test_cited_it_route.py` takes IT06 from the sheet to the approval record. The program checks how the reviewer reads each entry against the reviewer's rendered configuration and the sheet: own access needs the matching read capability, and a source that the sheet marks as an exhibit cannot be listed as own access. A source that the route names and the draft also cites has one `Source` line for both. A wrong list has one result: missing, another item or draft, or a wrong count is CANNOT VERIFY, and a source cited and not listed (or the reverse) is a FAIL. An entry inherits its origin from the route's data column and how it is read from the sheet's row for the list (`make --route`). Where the person looks at more than the cited entries, the sheet names that record (`alerts-scope` for IT) and the confirmation is its revision, at the form and at the act. The rehearsals take their approving duties from the sheet's table "Who approves" (PM01 needs the PM owner and the sponsor, IT06 the security owner). Every "a person checks" row of the eleven sheets now names the record that the person looks at ("the person looks at the record `NAME`"), a test fails for one that does not, and the approval form and the service compare that record's revision: People `request-receipt` names `case-record`, Project `contract-clauses` names `contract`, Quality `cases` names `cases`, whose revision the program forms from its `members` (a route's configuration may carry `person_records`, taken from the sheet). The test connector compares a set the same way. A computed set says `"kind": "set"`; the field name `members` alone no longer makes one. An entry's origin must be allowed by the route and by the row's `entries come from:` (the intersection). The record that a person looked at reaches the connector like every other source. Other places where a field's mere presence changes how a record is read were looked for: an approval's optional fields (`person_checked`, `duty`, `cited_list`) are checked against the route's configuration both ways, and a draft's `amount` or `count` against the route's limit both ways, so presence alone never relaxes a check. **To go back,** restore the four sheets' `sources` row and the eight start texts, and delete `tools/cited_sources.py`, the section in `departments/README.md`, row 4c and the test file; remove `cited_list` and `cited` handling from the two approval tools. An approval without `cited_list` stays valid for a route without a list.
- No agent in the eleven department teams works out a sum, count, date comparison, age, score or colour that a decision depends on any more. `tools/figures.py` works them out from saved records, by a closed list of operations, with exact decimals, a stated rounding and time zone, and writes a figures sheet, which is a source of the route with a revision of its own ([the rule](departments/README.md#figures-that-a-decision-depends-on)). The reviewer compares and checks the operation, the source and sample rows instead of recalculating. The sheets of the eleven teams list `figures` for the routes that need it, with the sources it reads, and their delivered start texts say so; where a text told an agent to recompute, it now says to compare. **To go back,** remove the `figures` rows and the lines that name it from the sheets and start texts, and delete `tools/figures.py` and its tests.
- **To go back,** delete `building-blocks/` and the section "Building blocks and control records"; rc.4 results.

### 0.1.0-rc.4, not released

- Adds the test connector, `tools/test_connector.py`, with invented example records. The schemas and `blueprint.py` are unchanged, so every set validates and renders as in rc.3.
- **To go back,** delete the tool and `examples/test-fixtures/`.

### 0.1.0-rc.3, not released

- The Executive and Project management team sheets point here for how runs are counted and for the session and restart rules, instead of repeating them. It changes no document and no rendered byte.
- Adds the security floor: required tests, run limits and protected findings.
- Adds the carrier steps for a consequential item, and says that a stopped item's answer is its ID, a colon and the sentence.
- **Stricter.** A Blueprint that lacks a required test, states no `runsPerDay`, exceeds a limit, reads protected findings or a whole team's memory, or writes protected findings anywhere but `<team>.protected-reviews` is now refused. Fix the Blueprint; there is no override. The two example Blueprints gained two tests and a `runsPerDay`, so their digests changed.
- A release manifest records the floor it was checked against, under `validatedWith`.
- `concurrency` is per agent (role): at most 2 in a single-role file, and 2 x the number of roles in a team file. `runMinutes` is set from field measurements. The floor adds no daily cap; the schema's 10,000 `runsPerDay` ceiling still applies.
- **To go back,** use rc.2. A Blueprint that meets the floor is also valid there.

### 0.1.0-rc.2, not released

- Adds `test` mode and reserves the system name `test-connector` and the `test://` endpoint form for it. A real Blueprint runs in it unchanged: `render` swaps its systems and drops its credentials.
- Says who gets an agent's draft: a named person passes on every one, and the draft never decides. It changes no document and no rendered byte.
- Adds two optional Blueprint fields, `startText` and `model`, an optional overlay `model`, and a resolution for `model`.
- **Compatible unless you already use a reserved name.** Every other valid set still validates, and renders the same bytes. A set that uses a reserved name for something else is refused: rename it.
- The API version stays `blueprint/v0alpha1`. The rc.1 tool refuses a `test` binding and the new fields, so the two cannot be confused.
- **To go back,** remove any `test` binding, any Blueprint made only for the test connector with its overlay, and the new fields, then use rc.1. Nothing else changes.

### 0.1.0-rc.1, not released

- First candidate.
