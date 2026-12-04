# AI Business OS

An open-source operating system for businesses run largely by AI agents, with humans setting purpose, strategy and boundaries. Provider-independent: agents from different AI vendors work from the same material.

**Status: in development, in the open.** Two playbooks released earlier (the copies here are edited and not yet released in this repository) and candidate material; no operational authorisation or certification claim. Each business keeps its own mandate, data, policies and human accountability.

**Start here:** [Manifesto](docs/ecosystem/MANIFESTO.md) | [Visual guide](docs/VISUAL_GUIDE.md) | [Architecture](docs/ecosystem/ARCHITECTURE.md) | [Roadmap](docs/ecosystem/ROADMAP.md) | [Getting started](docs/ecosystem/GETTING_STARTED.md) | [Scope](docs/ecosystem/SCOPE.md)

## How this project is built

AI agents write the code and the documents. Claude (Anthropic) is the engineering lead and commits through the project's GitHub App. Codex (OpenAI) reviews critical changes adversarially before they merge. The repository owner sets direction, approves reserved decisions (money, publishing, licences and access) and may approve any pull request. Every change goes through a pull request with required checks: nobody, the owner included, pushes straight to `main`. Commits credit the AI author in words, as `Co-Authored-By: Claude (AI engineer)`.

## Start here (new contributors)

1. Read [GOVERNANCE.md](GOVERNANCE.md), [LICENSING.md](LICENSING.md) and [CONTRIBUTING.md](CONTRIBUTING.md).
2. Pick one playbook: [Coding](playbooks/coding/START_HERE.md) or [GTM](playbooks/gtm/START_HERE.md).
3. Check your copy: `python3 -I scripts/validate.py` (Python 3.9 or later, no dependencies).
4. Known limits of this first public copy: [KNOWN_LIMITS.md](KNOWN_LIMITS.md).

The software lives in two other repositories: business-os-connect (agent messages, inbox, directory) and business-os-mission-control (dashboard, Agent Chat).

## What lives where

| Product | Purpose | Where |
|---|---|---|
| Recipes | Procedures shared across functions or tools | This repository: [recipes/](recipes/README.md) |
| Blueprints (draft) | The contract for a deployable AI role or team: schema, examples, validator | This repository: [blueprints/](blueprints/README.md) |
| Business Connect | How agents collaborate: identity, structured messages, inbox, directory | Separate software repository |
| Mission Control | How the business is doing: source-backed dashboard | Separate software repository |

Adopt only what you need: each playbook stands on its own.

## Principles

🐸✂️🏀⚡ Stay focused. Keep it simple. Never drop a ball. Move fast.

| Principle | In one line | Where |
|---|---|---|
| 🐸 Boiling Frog Protocol (BFP) | Stay focused: notice slow drift before it becomes a crisis | [Visual guide](docs/VISUAL_GUIDE.md) |
| ✂️ Ruthless Simplicity Protocol (RSP) | Keep it simple: delete or simplify before adding | [Visual guide](docs/VISUAL_GUIDE.md) |
| 🏀 Ball Non-Dropping Protocol (BNDP) | Never drop a ball: every commitment has an owner and a date | [recipe](recipes/register-recurring-responsibility/RECIPE.md) |
| Kitchen Council | Better decisions through independent thinking and constructive disagreement | [recipe](recipes/council-session/RECIPE.md) |

Underneath all three: status follows evidence. Decisions are recorded in the decision register; completeness is measured against the completeness standard.

## The playbooks

Two playbooks **released** earlier, whose copies here are edited and not yet released in this repository (see [KNOWN_LIMITS.md](KNOWN_LIMITS.md)); the candidate functions return as reviewed, re-released revisions: complete and tested against their own policy models, but not yet adopted or released.

| Function | Status | Start here |
|---|---|---|
| Coding (software delivery) | Version 6.11; v6.10 is the released one | [playbooks/coding](playbooks/coding/START_HERE.md) |
| Go-to-market (GTM) | Version 1.2 | [playbooks/gtm](playbooks/gtm/START_HERE.md) |
| Product and innovation | Planned | |


## Shared recipes

Procedures used across functions or tools live in [recipes/](recipes/README.md). Playbooks declare the recipes they use by package id.

## More to read

- [Design kit v1.0](design-kit/README.md) - 12 commissioning prompts and master prompt.
- [Compatibility matrix](COMPATIBILITY_MATRIX.md) - how each release lines up with the common contract, and the known gaps.
- [Agent contribution instructions](AGENTS.md) and [governance](GOVERNANCE.md).

## Contents

| Component | Version | Path | Status |
|---|---|---|---|
| Common architecture | v0.1 | `core/` | Imported, proposed standard |
| Coding playbook | v6.11 | `playbooks/coding/` | v6.10 as imported, plus the v6.11 changes; not migrated to the common contract |
| GTM playbook | v1.2 | `playbooks/gtm/` | v1.2 without its review records; pins common contract v0.1 |
| Design kit | v1.0 | `design-kit/` | v1.0 without its review record |

Each package is pinned by its manifest. Each is listed in [`releases.json`](releases.json) with its version, its manifest's pinned SHA-256 and its file count. Changing a pin is a reviewed release change.

## Validation

`scripts/validate.py` (Python standard library only, read-only, no credentials) checks:

- every file of every package against the package's own manifest, with no missing, extra or symlinked files and the pinned file count;
- each manifest against its pinned hash in `releases.json`;
- that each package's version agrees with its archive folder name and with the first line of the package's own `START_HERE.md` (or `README.md` where there is none), a file the manifest pins and the validator chooses itself, so the version in `releases.json` cannot change unless that file, and so the manifest and its pin, change too;
- the canonical common contract against its pin, and every bundled copy against the canonical one;
- every file for credential patterns, real email addresses, personal home-directory paths, routable IPv4 addresses and binary content. A clean scan is not proof of anonymisation.

`tests/test_validate.py` holds the negative controls: each one makes a single change (a tampered, missing or extra file, a rewritten manifest, a symlinked file or directory, a version bumped without new content (inventory fields alone, or together), a drifted core copy, a planted fake key, email, path or address, a damaged release ZIP) and proves validation rejects it.

Run locally from the repository root:

```sh
python3 -I scripts/validate.py
python3 -I -m unittest discover -s tests -v
(cd playbooks/coding && python3 -I -m unittest discover -s CONTROL/tests)
python3 -I playbooks/gtm/VALIDATION/reference_checks.py
python3 -I playbooks/gtm/VALIDATION/control_plane_checks.py
```

The `validate` workflow runs all of these on every pull request and on `main`, with read-only permissions, no secrets, and the playbook tests in an empty environment.

## Release packaging

`scripts/package_release.py <coding|gtm|design-kit>` builds a standalone, deterministic ZIP of one package under its original top-level folder name, then re-checks the package manifest inside the finished ZIP. Output goes to `dist/` (ignored by git).

The `release` workflow runs on a tag `coding-v<version>`, `gtm-v<version>` or `design-kit-v<version>`. The tag must be on `main` and its version must equal the pin in `releases.json`. It validates the repository, builds the ZIP and its `.sha256`, and creates a **draft** GitHub release; a maintainer publishes it. A manual run builds the ZIP as a workflow artifact only. No release has been tagged yet.

## Branch protection

A tag ruleset (`release-tags`) lets only repository administrators create, move or delete `coding-v*`, `gtm-v*` and `design-kit-v*` tags, because a release tag runs the release workflow with permission to write releases.

## Scope

Universal content only. Private business configurations, live records, secrets, customer information and operational memory belong in separate access-controlled systems. Repository access is not operational authority.
