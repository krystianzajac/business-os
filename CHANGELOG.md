# Changelog

Releases of the packages in this repository. The Coding and GTM playbooks keep their detailed history in their own CHANGELOG.md; the design kit has none, so this file is its release history; [`releases.json`](releases.json) pins each release's version, manifest hash and file count.

## Unreleased - common architecture v0.1.3 (proposed)

Adds [`core/WEEKLY_RETRO.md`](core/WEEKLY_RETRO.md): every agent team that runs a playbook holds a weekly self-improvement retro, where each failure gets a process change, a lesson filed upstream, a metric and a check the week after. Adds the recipe [`weekly-retro`](recipes/weekly-retro/RECIPE.md) with a template, a weekly duty in the Business OS Connect responsibilities format, a checker and invented examples. Every playbook gets a "Weekly self-improvement retro" section with its own failure signals and one metric, and `scripts/validate.py` fails a playbook without one; Coding up to 6.12 and GTM up to 1.3 are exempt, because those releases were finished first. The nine department candidates pin the module by path and SHA-256, in `packages.json` and in their `MASTER_PLAYBOOK.md`, and `scripts/check_candidate.py` checks both. Compatibility and migration: [COMPATIBILITY_MATRIX.md](COMPATIBILITY_MATRIX.md#common-architecture-v013). No package is released by this change; Coding v6.12.0 and GTM v1.3.0 are unchanged.

## 13 December 2026 - Coding playbook v6.12.0

| Package | Version | Tag | Files |
|---|---|---|---|
| Coding playbook | 6.12.0 | [`coding-v6.12.0`](https://github.com/krystianzajac/business-os/releases/tag/coding-v6.12.0) | 106 |

Heavy jobs start in arrival order (`heavy_run.py` queue); synthetic load is a heavy job; one scratch subfolder per concurrent writer, with a complete scratch paths line in every review report; scouting before implementation, as a measured trial; three agent-team conventions. Details: [`playbooks/coding/CHANGELOG.md`](playbooks/coding/CHANGELOG.md). Released 13 December 2026; [`releases.json`](releases.json) records the published ZIP's name and SHA-256. What v6.12.0 left out is in [`candidates/coding-6.13`](candidates/coding-6.13/README.md). Compatibility: [COMPATIBILITY_MATRIX.md](COMPATIBILITY_MATRIX.md#coding-v6120).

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
