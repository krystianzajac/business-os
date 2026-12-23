# R01 Estate inventory

The steward keeps one list of the company's code and who is answerable for each part. Inherits [CORE_RULES.md](../CORE_RULES.md) and the rules for every route in [ROUTES.md](../ROUTES.md).

## Trigger

Weekly, and when a repository is created, renamed, archived or moves owner.

## Inputs

The repository host's own list for the scope the owner named (FIRST_HOUR question 2), read from the installation or organisation listing, not the public user listing, which leaves out private repositories; ownership records; manifests and lock files for languages and dependencies; last week's inventory.

## Steps

1. Read the host's list of repositories and compare it with last week's inventory; record each new, changed or missing repository.
2. For each repository record the owner, languages, main dependencies, whether it is a shared base repository and which projects use it (the owner's answer to FIRST_HOUR question 11, or a search of the manifests for references to it; Unknown until verified), using the [estate inventory](../FORMS/ESTATE_INVENTORY.md).
3. Mark any repository with no owner, no protected default branch or no tests as a finding, not as a gap in the list. A protected branch alone is not a pass: record each required check with its source app, and whether the secret scan is among them, and compare them with what the repository's own documents say. Read the workflow as well as the host setting, or the inventory reports a false gap: a check that is not itself required can still block (rule under the severity table in [MASTER_PLAYBOOK.md](../MASTER_PLAYBOOK.md)). A documented check that blocks nowhere is a finding rated by that table, and so is a required check tied to no source app.
4. Write the weekly diff and send a repository with no owner to the human owner (target: none).

## Accepted when

Every repository in the owner's scope is in the inventory with an owner, or is a finding; anything else the host shows is counted and reported, not scanned; the diff is written; a source that could not be read is shown as Unknown.

## Stops when

The host cannot be read, or the list differs from the inventory without an explanation: report and stop the dependent routes.

## Needs a person

Naming an owner for a repository, and archiving a repository.

## Next owner

The code steward, due the next weekly run; unowned repositories go to the human owner the same day.
