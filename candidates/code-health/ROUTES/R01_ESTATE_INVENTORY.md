# R01 Estate inventory

The steward keeps one list of the company's code and who is answerable for each part. Inherits [CORE_RULES.md](../CORE_RULES.md) and the rules for every route in [ROUTES.md](../ROUTES.md).

## Trigger

Weekly, and when a repository is created, renamed, archived or moves owner.

## Inputs

The repository host's own list of repositories; ownership records; manifests and lock files for languages and dependencies; the list of shared base repositories and who uses them; last week's inventory.

## Steps

1. Read the host's list of repositories and compare it with last week's inventory; record each new, changed or missing repository.
2. For each repository record the owner, languages, main dependencies, whether it is a shared base repository and which projects use it, using the [estate inventory](../FORMS/ESTATE_INVENTORY.md).
3. Mark any repository with no owner, no protected default branch or no tests as a finding, not as a gap in the list.
4. Write the weekly diff and send a repository with no owner to the human owner (target: none).

## Accepted when

Every repository on the host is in the inventory with an owner, or is a finding; the diff is written; a source that could not be read is shown as Unknown.

## Stops when

The host cannot be read, or the list differs from the inventory by more than the owner's limit without an explanation: report and stop the dependent routes.

## Needs a person

Naming an owner for a repository, and archiving a repository.

## Next owner

The code steward, due the next weekly run; unowned repositories go to the human owner the same day.
