# R05 Shared base repositories

The steward looks after the repositories that several projects build on. Inherits [CORE_RULES.md](../CORE_RULES.md) and the rules for every route in [ROUTES.md](../ROUTES.md).

## Trigger

A shared base repository is listed or changes, a release is proposed, or a breaking change is proposed.

## Inputs

The shared base repositories and their users as the inventory records them (R01 step 2 says where the first answer comes from); the proposed change and its release notes; each user's version of it.

## Steps

1. Keep the health of each shared base repository in the inventory: owner, scan state, test state, users and the version each user runs. A user known only from an unversioned text mention is Unknown version: do not route.
2. Write and keep its release notes with the version scheme of the [versioning recipe](../../../recipes/versioning/RECIPE.md).
3. Before a breaking change, tell every user project and give each a migration note; record who was told and when, as a routed task each ([routed task](../FORMS/ROUTED_TASK.md)).
4. After a release, check which users have moved and chase the ones that have not, by their date.

## Accepted when

Every user of the repository was told before a breaking change, has a migration note, and the release notes are current.

## Stops when

A user is not listed (the inventory is then wrong: R01), or a breaking change is proposed without notice.

## Needs a person

A breaking change that touches production, money or customer data.

## Next owner

The code steward, due before the release; the owner of the shared repository for its features.
