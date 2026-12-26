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

A candidate is written **X.Y.Z-rc.N**: the version it is proposed to become, then `-rc.` and a number that rises with each candidate of that version (`1.0.0-rc.1`, `1.0.0-rc.2`). A candidate never takes the released number until it is released under the approval rule in GOVERNANCE.md, "Change control". Work published before release with an older numbering is recorded as pre-release history, never renumbered in place.

**When the candidate number rises.** A candidate's number is fixed once it is handed out: when its tag or its ZIP is published. Until then its files on the main branch may still change under the same number. Each change goes through review and updates the changelog and every pin that the candidate has. After the hand-out, any change makes the next `-rc.N`. A candidate that is published as source and frozen, such as the common architecture ("Pre-release history" below), is never edited.

**What a record covers.** Because the text behind a candidate's number can still change, a field test, a review or an approval of a candidate names what it covers, never the number alone: the full commit, or the SHA-256 of the exact ZIP. A package's manifest hash is enough only for the files that manifest lists; it does not cover the shared recipes that a ZIP adds. The approval of a release names the exact commit, as GOVERNANCE.md says. A record without this covers nothing after its date.

A release candidate of a package that already has a release is written the same way, in the package's own files and in `packages.json`, and is marked "release prepared" in both registries, so that the release tooling can build and check it. `releases.json` may hold such an entry with a `-rc.N` version, never as "released": a version that is published as a release has no `-rc.N`. While the entry is not published it keeps the last published version of the package in a `last_published` record (tag, release URL, date, asset name and SHA-256, copied from the published entry), so that an installation on that version still finds its upgrade path; `scripts/check_versions.py` checks the record, and the entry itself takes its place when the final version is published. The final version is a new release under the approval rule. No plugin is built for a release candidate; the last release's plugin stays.

**Publishing a candidate.** A candidate is handed out as a GitHub pre-release. The tag `<id>-vX.Y.Z-rc.N` (for example `finance-v1.2.0-rc.1`) builds a draft release that is marked as a pre-release and is never "Latest"; an ordinary release tag builds as before. The release workflow accepts such a tag only for a package that both registries mark "release prepared" at exactly that version, that is not published, and whose number has not been handed out; the notes of the release are the file `docs/release-notes/<tag>.md`, which the workflow requires. Any other form (`-rc`, `-rc.0`, `-rc.1.2`, `-beta`, a candidate tag for a released version) is refused. The tag is made and pushed by `scripts/hand_out_candidate.py`, which stops at the first step that is not right (candidates/README.md).

**Recording a hand-out.** When the release is published, the entry in `releases.json` gains a `candidate_release` record: the version, the tag, the release address and date, the full commit the tag points at, and the ZIP's name and SHA-256. The entry stays "release prepared" with `published` false: a candidate is never "released", and an update check that reads `releases.json` never offers it. README.md names the tag. The number is fixed from the moment its tag exists, whatever the registry says: while the tag exists and the version is still the package's current version, `scripts/check_versions.py` fails when any file of the package, of the recipe list and recipes its ZIP carries as the tagged commit holds them, or of the licence files differs from the tag. A tag without its record, a record without its tag, a checkout without tags and a failed Git lookup are errors. The check is offline: it sees the tags of the checkout it runs in, and says so in one printed line. What reads the remote is `scripts/hand_out_candidate.py`, which fetches the tags before it checks, and the hosted jobs, which fetch the full history. The next change makes the next `-rc.N`, whose entry holds no record until it is handed out; the record of the earlier candidate goes when the number rises.

## Where the version appears

Every package states the same version in:

1. its registry entry (`releases.json` for releases, `packages.json` for every package) and its manifest, which pins the file that carries the version;
2. the first line of its entry file: `START_HERE.md` (or `README.md`) for a playbook, Blueprint or contract, `RECIPE.md` for a recipe, `CONTRACT.md` for the recipe contract. A recipe also names it, once, in its "ID, revision, status" row. Where a title carries an API identifier, such as the Blueprint contract's `v0alpha1`, the title keeps it and adds the version;
3. the credit line in its `NOTICE.md`, which every package carries in its own folder;
4. its `CHANGELOG.md` (or the change list in its `README.md`), newest version first. A release does not build while its `CHANGELOG.md` does not name the version being released.

Inside a package, any other file that declares a version (a title such as "Master playbook v1.0.0-rc.1", a configuration file's top-level `"version"`) declares the package's own. A file may still cite another package's version, such as the common architecture it pins, and a change log keeps the versions of its history.

## Tags

A release tag is **`<id>-vX.Y.Z`**, for example `coding-v6.12.0`. Tags made before this rule stay as they are and read as the full number: `coding-v6.11` is 6.11.0, `gtm-v1.2` is 1.2.0 and `design-kit-v1.0` is 1.0.0. The release tooling accepts both forms. A tag is never moved or reused.

## Review and evidence records

A package never ships a review or evidence record for a different version. Review records live outside packages, under [`docs/reviews/`](../docs/reviews/README.md), each stating the exact version and date it reviewed and, for a candidate, the full commit or the ZIP's SHA-256. If a package must carry one (any `.md` file whose name contains REVIEW or EVIDENCE), its title names no version other than the package's own, and if it names any version anywhere it declares, on a line of its own, `Reviewed: <package id> <version>` for this package: so it may cite other packages' versions without being mistaken for their review. A blank form under a `templates/` folder, such as a management review agenda, is not a record.

## Checks

`scripts/check_versions.py` runs in the `validate` workflow. It refuses any registered package or candidate whose version is not in this form; a candidate or draft without `-rc.N`, a published release with one; a status that disagrees with `releases.json` ("released" when published, "release prepared" before); a version missing from any place listed above, or a package file declaring another; a recipe revision row naming a second version; and any review or evidence record inside a package whose title names a version other than the package's own, or that mentions any version without exactly one matching `Reviewed:` line. It checks the `candidate_release` record of a handed-out candidate, and that the files it covers are those of the candidate's tag (this needs the full history and the tags of the checkout; a shallow clone fails with a message that says so; it is offline and does not see a tag that only the remote has). It does not yet check that a record of a candidate names the commit or the ZIP's SHA-256 ("What a record covers"), nor does it read `docs/reviews/`: until a check does, the reviewer of each new record checks that by hand. Records written before that rule keep the evidence they had. `scripts/package_release.py` runs the same record check, so a release fails on it. It also refuses to build a release whose `START_HERE.md` or `NOTICE.md` still says "Candidate: not released". Built from a release tag, it also refuses a package that says "not yet published" or "release prepared" in any file but its change log, and one whose `START_HERE.md` or `NOTICE.md` links to a file or tag of this repository that does not exist at the tagged commit. `scripts/check_updates.py` requires the full form in every new entry of the Blueprint updates feed. Releases published before this rule (Coding 6.11, GTM 1.2, design kit 1.0, core 0.1) keep their two-part numbers until their next release, only while they stay released; nothing else is exempt.

## Pre-release history

- Finance on Hermes Blueprint: builds 1 to 13 ("Version: 13" in the updates feed) are pre-release, recorded as 0.13.0; the repair of the same build's scripts and checks is the patch 0.13.1 (UPD-0004). Its next release will be 1.0.0, known internally as v14 while it is prepared. The same mapping is stated, in the same words, in `blueprints/README.md`, the feed's introduction, `KNOWN_LIMITS.md` and the project `CHANGELOG.md`; no feed entry and no file in the Blueprint folder changes.
- Common architecture v0.2: the candidate published byte for byte is 0.2.0-rc.1. The pinned file itself is never edited; its README states the version.
