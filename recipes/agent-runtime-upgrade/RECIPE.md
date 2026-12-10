# Recipe: upgrade a long-lived agent's runtime and prove it came back

| Field | Value |
|---|---|
| ID, revision, status | `agent-runtime-upgrade`, v0.1, candidate |
| Classification | missing |
| Classified by | missing |
| Checked by | missing |
| Record | missing |
| Status | draft-only |
| Owner, approver | The agent's operator or doctor runs it; the owner of the agent's mandate approves any upgrade that widens what the agent can do |
| Capabilities | read the host's process and service-manager state; an external restart mechanism set up before the upgrade; write to a checkpoint store outside the installation |
| Policy pins | [recipe contract](../recipe-contract/CONTRACT.md) v0.1; IT playbook v1.0 candidate [ROUTES.md](../../playbooks/it-cybersecurity/ROUTES.md) IT05 (patching with rollback) and IT06 (the watchdog runs outside the agents it watches) |

**First step: if Status says draft-only, prepare and show, and stop before any effect.**

## Outcome

A long-lived agent (one with messaging integrations, scheduled work or local customisations) moves to a new runtime version without silently changing how it starts, without losing its integrations, and without being left unable to recover when the old process stops. Completion is a fresh reading of the live system, never a successful installer.

## When to use, and not

Use for every runtime upgrade of an agent that runs continuously: interactive shell, user service, system service, container or another supervisor. Use it also when only the service definition, the interpreter or a local integration changes.

Not for a one-off session with no service behind it. Not a permission to upgrade: an upgrade that widens tools, recipients, data or spend is a widening and goes to its approver first.

## Steps

1. [agent] **Discover the real topology (R1).** Read from the operating system, not from the agent's own status command: supervisor domain (user, system, container, other), service identity, process owner, executable, where the environment comes from, the restart command and the boot behaviour. If any two sources disagree (for example the agent says "manual" while the process parent is a service manager), stop and report: no restart path is chosen.
2. [agent] **Confirm the external restart hand-off (R2).** The agent must not be the only actor able to restart its supervisor. Name the mechanism set up before the upgrade: a supervisor action, a one-shot helper, a health manager or a command a person runs. It must survive the old process's termination and must not need the old agent to complete another turn.
3. [agent] **Take a checkpoint outside the installation (R4).** Before any change: source history or a bundle, local patches, a supported backup of state (a database's own backup command, never a copy of a live file), configuration migration notes and checksums, in a place the updater does not touch: a real folder (not a link to one) outside the installation, each item of its kind (file or folder) strictly inside it (never the checkpoint folder itself), never the installation's own folder, inside it or containing it, and no link leading out of it. Compare folders by what the file system says they are (device and inode), never by spelling: on a case-insensitive volume two spellings can name one folder. Make the checkpoint by copying, never by linking: every file in it is an independent copy with one name only, never the same file as one in the installation (a hard link shares its contents, so an in-place write during the upgrade would change the recovery copy too). Secret-bearing state stays in its protected store and never appears in a transcript or diagnostic.
4. [agent] **Run the migration gate (R3).** Compare the installed service command and environment with the newly selected runtime (the service must not still name the old interpreter), validate the configuration against the new version's schema, check that boot-time credentials are readable in the supervisor's context, and run each local integration's contract test against the new version: an undeclared metadata field fails here. Any failure stops the upgrade before the old process stops. Each reading has its field's type: an executable is an absolute path to an existing regular file that can be run; a process ID is a positive integer; an inventory is a list of names; everything else is a non-blank identifier. A reading missing, unusable or of the wrong type on either side of a comparison is a failure, never a match: two unread or meaningless values are not equal.
5. [agent] **Schedule the verifier before the stop (R6).** Create an independent, persisted check that runs after a deadline, reads the new runtime and alerts the owner when no healthy replacement appears. A missing verification result is itself a failure. It must not depend on the old process.
6. [agent] Apply the upgrade and hand the restart to the external mechanism.
7. [agent] **Read the live system back (R5).** Fresh readings: process ID and start time (after the upgrade began), executable and runtime version, service-manager state, platform connections, scheduled-job inventory, repository commit and rollback artefacts. Each expected item gets a pass or an explicit, named exception; the process ID, executable, runtime version and service-manager state are never waived, and the expected runtime version and repository commit are required; the expected version must be the one the migration selected. An installer or restart that exited zero proves nothing.
8. [agent, person decides] If a gate blocks a known-good installation, revert to the previous pinned procedure and record the unsupported topology. Never bypass a gate silently.

The reference gate [`upgrade_gate.py`](upgrade_gate.py) checks steps 1 to 5 and 7 on a JSON record of what was observed. Run on the host being upgraded, it also checks the paths the record names, read-only. A malformed reading is reported as a failed reading and never cuts the report short. A folder or entry it cannot read while scanning the installation or the checkpoint fails the check and is named; an unread tree is never reported as clean. It proves the record is consistent and its paths are what they claim to be, not that the record is true.

## Human touchpoints

The owner hears about the start of an upgrade window, any stop, and the verifier's result. A person runs the restart only where they are the named external mechanism.

## Authority and limits

None from this recipe. The upgrade happens under the agent's existing mandate and change process. The external restart mechanism, its limits and the verifier are controlled outside the agent; a written limit binds only where a service manager, OS permission or person enforces it.

## Chain

Reads from: the host's process table and service manager, the installation, the new runtime's release. Writes to: the checkpoint store, the verifier's schedule, the installation. Hands to: the external restart mechanism, the verifier. Final reader: the agent's owner.

## Private configuration

Host, service names, paths, credential references, the checkpoint location and the alert route. Never in this repository.

## Triggered fields

- **write, control, unattended, irreversible:** preflight (steps 1, 2, 4); timeout and stop (step 5 deadline); fallback (step 8 revert to the checkpoint); approval before the effect for any widening.
- **repeat:** rerunning after a partial upgrade starts from step 1 against what is actually running; the checkpoint from the first run is kept until the read-back passes.
- **sources:** the new runtime's release is an input from elsewhere: pin it by version and checksum.

## Acceptance evidence

Synthetic cases. Each fails against a procedure that treats a successful installer as completion and passes once the whole lifecycle is covered. [`tests/test_runtime_upgrade_and_ingress.py`](../../tests/test_runtime_upgrade_and_ingress.py) runs U1 and U3 to U6 against the reference gate; U2 is a live drill.

- **U1 (R1):** process metadata says "manual" while the process parent is a service manager. Preflight reports the conflict and selects no restart path.
- **U2 (R2):** terminate the old process immediately after the hand-off. The new process still starts and records the attempt.
- **U3 (R3):** the repository is upgraded but the service command names the previous interpreter; separately, a local integration sends an undeclared metadata field. The gate fails before the old process is stopped.
- **U4 (R4):** corrupt the working checkout after the checkpoint. A clean environment verifies the bundle's checksums and rebuilds the pre-upgrade code.
- **U5 (R5):** the installer exits zero but the process start time predates the upgrade. The upgrade stays incomplete.
- **U6 (R6):** prevent the replacement from starting. The independent verifier reports the failure without help from the old process; a missing verifier result counts as a failure.

## Evidence level

SPECIFIED. The reference gate has offline tests on synthetic records; no live upgrade has been checked against this recipe. Credit: adopter feedback.
