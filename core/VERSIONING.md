# Versioning

One rule for everything Business OS ships: playbooks, Blueprints, the design kit, recipes, templates, contracts and the core architecture. A business uses the same rule for its own documents, processes and SOPs: see the [versioning recipe](../recipes/versioning/RECIPE.md).

## The number

Every version is **MAJOR.MINOR.PATCH**, always written in full: `6.12.0`, never `6.12`.

| Part | Goes up when | Example |
|---|---|---|
| MAJOR | Adopters must change what they do, or migrate: a rule, route, record, interface or control works differently | `1.4.2` to `2.0.0` |
| MINOR | New capability that is compatible: an adopter who changes nothing keeps working as before | `1.3.0` to `1.4.0` |
| PATCH | Fixes and wording that do not change meaning | `1.3.0` to `1.3.1` |

Raising a part resets the parts to its right to 0. When in doubt between two levels, take the higher one.

## Candidates

A candidate is written **X.Y.Z-rc.N**: the version it is proposed to become, then `-rc.` and a number that rises with each candidate of that version (`1.0.0-rc.1`, `1.0.0-rc.2`). A candidate never takes the released number until the founder releases it. Work published before release with an older numbering is recorded as pre-release history, never renumbered in place.

## Where the version appears

Every package states the same version in:

1. its registry entry (`releases.json` for releases, `packages.json` for every package) and its manifest: the manifest pins the file that carries the version, or states the version itself where its format has a field for it;
2. the first line of its `START_HERE.md` (or `README.md` where there is none);
3. the credit line in its `NOTICE.md`;
4. its `CHANGELOG.md` (or the change list in its `README.md`), newest version first.

## Tags

A release tag is **`<id>-vX.Y.Z`**, for example `coding-v6.12.0`. Tags made before this rule stay as they are and read as the full number: `coding-v6.11` is 6.11.0, `gtm-v1.2` is 1.2.0 and `design-kit-v1.0` is 1.0.0. The release tooling accepts both forms. A tag is never moved or reused.

## Review and evidence records

A package never ships a review or evidence record for a different version. Review records live outside packages, under [`docs/reviews/`](../docs/reviews/README.md), each stating the exact version and date it reviewed. If a package must carry one, its title names the reviewed version, which is the package's own; a candidate's `REVIEW.md` names its own `-rc.N` version or none.

## Checks

`scripts/check_versions.py` runs in the `validate` workflow. It refuses any registered package or candidate whose version is not in this form, a candidate without `-rc.N`, a release with one, an entry file whose first line does not name the version, and any `*REVIEW*.md` file in a package whose title names a different version. `scripts/package_release.py` runs the same review check, so a release fails on it. Releases published before this rule keep their two-part numbers in `releases.json` and `packages.json` until their next release; the check lists them by name and accepts nothing else.

## Pre-release history

- Finance on Hermes Blueprint: builds 1 to 13 ("Version: 13" in the updates feed) are pre-release, recorded as 0.13.0. Its next release will be 1.0.0, known internally as v14 while it is prepared.
- Common architecture v0.2: the candidate published byte for byte is 0.2.0-rc.1. The pinned file itself is never edited; its README states the version.
