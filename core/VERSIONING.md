# Versioning

One rule for everything Business OS ships: playbooks, Blueprints, the design kit, recipes, templates, contracts and the core architecture. A business uses the same rule for its own documents, processes and SOPs: see the [versioning recipe](../recipes/versioning/RECIPE.md).

## The number

Every version is **MAJOR.MINOR.PATCH**, always written in full, in ASCII digits with no leading zero: `6.12.0`, never `6.12` or `06.12.0`.

| Part | Goes up when | Example |
|---|---|---|
| MAJOR | Adopters must change what they do, or migrate: a rule, route, record, interface or control works differently | `1.4.2` to `2.0.0` |
| MINOR | New capability that is compatible: an adopter who changes nothing keeps working as before | `1.3.0` to `1.4.0` |
| PATCH | Fixes and wording that do not change meaning | `1.3.0` to `1.3.1` |

Raising a part resets the parts to its right to 0. When in doubt between two levels, take the higher one.

## Candidates

A candidate is written **X.Y.Z-rc.N**: the version it is proposed to become, then `-rc.` and a number that rises with each candidate of that version (`1.0.0-rc.1`, `1.0.0-rc.2`). A candidate never takes the released number until it is released under the [release rule](../GOVERNANCE.md#release-rule). Work published before release with an older numbering is recorded as pre-release history, never renumbered in place.

## Where the version appears

Every package states the same version in these three places, and the checks below refuse it if one is missing or different:

1. its registry entry (`releases.json` for releases, `packages.json` for every package) and its manifest: the manifest pins the file that carries the version, or states the version itself where its format has a field for it;
2. the first line of its entry file: `START_HERE.md` (or `README.md`) for a playbook, Blueprint or contract, `RECIPE.md` for a recipe, `CONTRACT.md` for the recipe contract. A recipe also names it, once, in its "ID, revision, status" row. Where a title carries an API identifier, such as the Blueprint contract's `v0alpha1`, the title keeps it and adds the version;
3. the credit line in its `NOTICE.md`, which every package carries in its own folder.

A playbook, Blueprint or contract that keeps a change history (`CHANGELOG.md`, or the change list in its `README.md`) lists versions newest first. That history is reviewed by people and not checked by the scripts. A recipe keeps no separate change list: its version is in its revision row, and its history is in the repository's history.

Inside a package, any other file that declares a version (a title such as "Master playbook v1.0.0-rc.1", a configuration file's top-level `"version"`) declares the package's own. A file may still cite another package's version, such as the common architecture it pins, and a change log keeps the versions of its history.

## Tags

A release tag is **`<id>-vX.Y.Z`**, for example `coding-v6.12.0`. Tags made before this rule stay as they are and read as the full number: `coding-v6.11` is 6.11.0, `gtm-v1.2` is 1.2.0 and `design-kit-v1.0` is 1.0.0. The release tooling accepts both forms. A tag is never moved or reused.

## Releasing

A release needs a **release-ready** pull request: the independent reviewer approved the exact commit, every check passed on that commit, no finding is open, the version rules on this page are met, and nothing in it is reserved to the owner. The engineering lead then merges, tags and publishes it, and sends the owner a "released" note with the link. The full rule, and what the owner still approves, is in [GOVERNANCE.md](../GOVERNANCE.md#release-rule).

A version number, a tag or a passing check is never an approval by itself.

## Review and evidence records

A package never ships a review or evidence record for a different version. Review records live outside packages, under [`docs/reviews/`](../docs/reviews/README.md), each stating the exact version and date it reviewed. If a package must carry one (any `.md` file whose name contains REVIEW or EVIDENCE, in any folder, `templates/` included), its title names no version other than the package's own. If it names any version anywhere, with or without the `v`, or has any filled-in `Reviewed:` line, it declares exactly once, on a line of its own, `Reviewed: <package id> <version>` for this package: so it may cite other packages' versions without being mistaken for their review. A form under `templates/`, such as a management review agenda, may cite a business's own document versions in its worked examples; its title and any filled-in `Reviewed:` line are still checked, so a completed record for another version is refused there too.

## Checks

`scripts/check_versions.py` runs in the `validate` workflow. It refuses any registered package or candidate whose version is not in this form; a candidate or draft without `-rc.N`, a release with one; a status that disagrees with `releases.json` ("released" when published, "release prepared" before); a version missing from, or different in, any of the three places listed above, or a package file declaring another; a recipe revision row naming a second version, with or without the `v`; and any review or evidence record that breaks the rule above. `scripts/package_release.py` runs the same record check, so a release fails on it, and never leaves a ZIP without its checksum. Change histories are not checked. `scripts/check_updates.py` requires the full form in every new entry of the Blueprint updates feed. Releases published before this rule (Coding 6.11, GTM 1.2, design kit 1.0, core 0.1) keep their two-part numbers until their next release, only while they stay released; nothing else is exempt.

## Pre-release history

- Finance on Hermes Blueprint: builds 1 to 13 ("Version: 13" in the updates feed) are pre-release, recorded as 0.13.0. Its next release will be 1.0.0, known internally as v14 while it is prepared. The same mapping is stated, in the same words, in `blueprints/README.md`, the feed's introduction, `KNOWN_LIMITS.md` and the project `CHANGELOG.md`; no feed entry and no file in the Blueprint folder changes.
- Common architecture v0.2: the candidate published byte for byte is 0.2.0-rc.1. The pinned file itself is never edited; its README states the version.
