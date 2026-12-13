# Changelog

Releases of the packages in this repository. The Coding and GTM playbooks keep their detailed history in their own CHANGELOG.md; the design kit has none, so this file is its release history; [`releases.json`](releases.json) pins each release's version, manifest hash and file count.

## Coding playbook v6.13.0 (prepared, not yet published)

| Package | Version | Tag | Files |
|---|---|---|---|
| Coding playbook | 6.13.0 | `coding-v6.13.0` | 115 |

None of these rules has been tried in a real project for this release. Stricter than v6.12.0: every project keeps its own secret guard and CI secret scan from day one; review rules R1 to R6, with at most two rounds; a guard refusal is a stop; heavy jobs need 10% free memory; every ask to the owner is complete. Also new: rules for shared hosts, machine-wide guards, testing, releases and alerts, a read-only housekeeping probe, and a page on using GitHub. Details and what to do on adoption: [`playbooks/coding/CHANGELOG.md`](playbooks/coding/CHANGELOG.md). Pinned in `releases.json` as release prepared; published only after the maintainer publishes the GitHub release. The folder `candidates/coding-6.13` is gone, because its accepted content is now in the playbook. Not in this release: guard hooks that fail closed, with a settings self-test (a separate proposal, not yet reviewed). Compatibility: [COMPATIBILITY_MATRIX.md](COMPATIBILITY_MATRIX.md#coding-v6130).

## 13 December 2026 - Coding playbook v6.12.0

| Package | Version | Tag | Files |
|---|---|---|---|
| Coding playbook | 6.12.0 | [`coding-v6.12.0`](https://github.com/krystianzajac/business-os/releases/tag/coding-v6.12.0) | 106 |

Heavy jobs start in arrival order (`heavy_run.py` queue); synthetic load is a heavy job; one scratch subfolder per concurrent writer, with a complete scratch paths line in every review report; scouting before implementation, as a measured trial; three agent-team conventions. Details: [`playbooks/coding/CHANGELOG.md`](playbooks/coding/CHANGELOG.md). Released 13 December 2026 as `Coding-Playbook-v6.12.0.zip`, SHA-256 `2be855b5d5da376d658ce5789a786685c47dc15bc59472105382bdf90561e31b`. What v6.12.0 left out became v6.13.0, above. Compatibility: [COMPATIBILITY_MATRIX.md](COMPATIBILITY_MATRIX.md#coding-v6120).

## 13 December 2026 - GTM playbook v1.3.0

| Package | Version | Tag | Files |
|---|---|---|---|
| Universal GTM playbook | 1.3.0 | [`gtm-v1.3.0`](https://github.com/krystianzajac/business-os/releases/tag/gtm-v1.3.0) | 77 |

Adds 17 practitioner templates and their index, `TEMPLATES/README.md`, published as the GTM v1.3 candidate on 5 December 2026, and `NOTICE.md` with the credit line. No rule, route, role, control or common contract pin changed; detail in `playbooks/gtm/CHANGELOG.md`. Released 13 December 2026; [`releases.json`](releases.json) records the published ZIP's name and SHA-256.

## Unreleased - common architecture v0.1.2 (proposed)

Adds [`core/STOPS_AND_GATES.md`](core/STOPS_AND_GATES.md), from adopter feedback: a blocked path is a reported stop, never a quieter workaround; approval gates for wording, publishing and send-or-spend are separate, one gate per request, and no yes carries over to another. Additive; pinned by SHA-256 and required by `scripts/validate.py` for v0.1.2. Compatibility and migration: [COMPATIBILITY_MATRIX.md](COMPATIBILITY_MATRIX.md#common-architecture-v012). No package is released by this change.

## Unreleased - common architecture v0.1.1 (proposed)

Adds [`core/DURABLE_MEMORY.md`](core/DURABLE_MEMORY.md), the durable-memory rule for every department, lifted from Coding v6.11 `OPERATIONS/DURABLE_MEMORY.md`. From adopter feedback, each correction or lesson is classed one-off or durable, with scope, effective date and supersession; the recipe's lesson template gains the same three fields. Additive: `core/COMMON_ARCHITECTURE.md` and its v0.1 pin are unchanged, so GTM v1.2 and the design kit v1.0 need nothing. `releases.json` pins the new module by SHA-256 and `scripts/validate.py` checks it. Compatibility and migration: [COMPATIBILITY_MATRIX.md](COMPATIBILITY_MATRIX.md#common-architecture-v011). No package is released by this change.

## 5 December 2026 - first releases

| Package | Version | Tag | Files |
|---|---|---|---|
| Coding playbook | 6.11 | [`coding-v6.11`](https://github.com/krystianzajac/business-os/releases/tag/coding-v6.11) | 99 |
| Universal GTM playbook | 1.2 | [`gtm-v1.2`](https://github.com/krystianzajac/business-os/releases/tag/gtm-v1.2) | 58 |
| Design kit | 1.0 | [`design-kit-v1.0`](https://github.com/krystianzajac/business-os/releases/tag/design-kit-v1.0) | 16 |

The first releases from this repository. Each is a standalone ZIP of the package folder with its own manifest, the licence texts and a SOURCE.txt naming the tag, repository and commit. Review records and saved run results are not included; see [KNOWN_LIMITS.md](KNOWN_LIMITS.md). The ten candidates are not released.
